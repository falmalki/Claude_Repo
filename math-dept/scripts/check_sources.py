"""Watch the official Taif University pages and files the assistant is built from.

يراقب صفحات جامعة الطائف وملفاتها التي بُني منها المحتوى، وينبّه عند تغيّر أي منها.

Every source URL in content/ (pages, plan PDFs, course specifications, regulations)
gets a fingerprint:
  - PDF and other files: SHA-256 of the bytes.
  - HTML pages: SHA-256 of the main article text (div.entry-content, all whitespace
    removed) plus the sorted list of /Attachments/ ids it links to. Menus, dates and
    tokens around the article are ignored, so only real content changes count.

Fingerprints are stored in content/sources.lock.json. The script compares the live
sources with that file and writes a Markdown report.

Usage:
  python scripts/check_sources.py            # compare, print report, exit 1 if anything changed
  python scripts/check_sources.py --update   # accept the current state as the new baseline
  python scripts/check_sources.py --report out.md
Exit codes: 0 unchanged, 1 changed/missing/new, 2 no source was reachable.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
LOCK = CONTENT / "sources.lock.json"
ATTACH = "https://www.tu.edu.sa/Attachments/{}_.pdf"
URL_RE = re.compile(r"https://(?:www\.)?tu\.edu\.sa/[^\s)\"'<>]+")
ATTACH_ID = re.compile(r"Attachments/([0-9a-fA-F-]{36})")
UA = "Mozilla/5.0 (compatible; math-dept-source-check/1.0)"


def canonical(url: str) -> str:
    url = url.rstrip(".,؛،")
    url = url.replace("://tu.edu.sa/", "://www.tu.edu.sa/") if "/Attachments/" in url else url
    return urllib.parse.unquote(url)


def collect_sources() -> dict[str, str]:
    """All official URLs the content cites, mapped to the content file that cites them."""
    found: dict[str, str] = {}
    for path in sorted(CONTENT.rglob("*")):
        if path.suffix not in {".md", ".yaml", ".yml"}:
            continue
        rel = path.relative_to(ROOT).as_posix()
        for m in URL_RE.finditer(path.read_text(encoding="utf-8")):
            found.setdefault(canonical(m.group(0)), rel)
    plan = yaml.safe_load((CONTENT / "study-plan-bsc.yaml").read_text(encoding="utf-8"))
    for c in plan["courses"]:
        if c.get("syllabus"):
            found.setdefault(canonical(ATTACH.format(c["syllabus"])), f"content/study-plan-bsc.yaml ({c['code']})")
    return dict(sorted(found.items()))


def page_fingerprint(html: str) -> str | None:
    """Same result as the browser's div.entry-content textContent (html5lib parses like a browser)."""
    from bs4 import BeautifulSoup  # imported here so the rest of the repo does not need it

    soup = BeautifulSoup(html, "html5lib")
    div = soup.select_one("div.entry-content")
    if div is None:
        return None
    text = re.sub(r"\s+", "", div.get_text())
    ids = {m.group(1).lower() for el in div.select("[href], [src]")
           for v in (el.get("href"), el.get("src")) if v for m in [ATTACH_ID.search(v)] if m}
    return hashlib.sha256((text + "\n" + "\n".join(sorted(ids))).encode("utf-8")).hexdigest()


def fetch(url: str, tries: int = 3) -> bytes:
    quoted = urllib.parse.quote(url, safe=":/?&=%#")
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(quoted, headers={"User-Agent": UA, "Accept-Language": "ar,en"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001 - report any network failure
            last = e
            time.sleep(2 * (i + 1))
    raise RuntimeError(str(last))


def fingerprint(url: str) -> dict:
    body = fetch(url)
    if "/Attachments/" in url or body[:5] == b"%PDF-":
        return {"kind": "file", "sha256": hashlib.sha256(body).hexdigest(), "bytes": len(body)}
    fp = page_fingerprint(body.decode("utf-8", "replace"))
    if fp is None:
        return {"kind": "page", "sha256": None, "note": "no entry-content block found"}
    return {"kind": "page", "sha256": fp}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--update", action="store_true", help="write the current fingerprints as the new baseline")
    ap.add_argument("--report", help="also write the Markdown report to this file")
    ap.add_argument("--list", action="store_true", help="only list the sources")
    args = ap.parse_args()

    sources = collect_sources()
    if args.list:
        print(json.dumps(sources, ensure_ascii=False, indent=1))
        return 0
    lock = json.loads(LOCK.read_text(encoding="utf-8")) if LOCK.exists() else {"sources": {}}
    old = lock.get("sources", {})
    today = date.today().isoformat()
    changed, missing, new, failed, same = [], [], [], [], []
    current = {}
    for url, cited in sources.items():
        try:
            fp = fingerprint(url)
        except Exception as e:  # noqa: BLE001
            failed.append((url, cited, str(e)[:160]))
            if url in old:
                current[url] = old[url]
            continue
        entry = {**fp, "cited_in": cited, "checked": today}
        prev = old.get(url)
        if prev is None:
            new.append((url, cited))
        elif prev.get("sha256") != fp.get("sha256"):
            changed.append((url, cited))
            entry["changed_from"] = prev.get("sha256")
        else:
            same.append(url)
            entry["baseline"] = prev.get("baseline", prev.get("checked"))
        entry.setdefault("baseline", today)
        current[url] = entry
    for url in old:
        if url not in sources:
            missing.append(url)

    lines = [f"# فحص المصادر الرسمية — {today}", "",
             f"- مصادر مفحوصة: {len(sources)}",
             f"- دون تغيير: {len(same)}",
             f"- تغيّرت: {len(changed)}",
             f"- جديدة (لا بصمة سابقة): {len(new)}",
             f"- تعذّر الوصول إليها: {len(failed)}", ""]
    if changed:
        lines += ["## تغيّرت منذ آخر مراجعة", "راجع المحتوى المأخوذ منها ثم شغّل `--update`.", ""]
        lines += [f"- {u}  \n  مستخدم في: `{c}`" for u, c in changed] + [""]
    if new:
        lines += ["## مصادر جديدة بلا بصمة سابقة", ""] + [f"- {u} (`{c}`)" for u, c in new] + [""]
    if missing:
        lines += ["## بصمات لمصادر لم تعد مستخدمة", ""] + [f"- {u}" for u in missing] + [""]
    if failed:
        lines += ["## تعذّر الوصول", "قد يكون الموقع محجوبًا عن هذا الخادم؛ شغّل الفحص من جهاز داخل المملكة.", ""]
        lines += [f"- {u} — {err}" for u, _, err in failed] + [""]
    report = "\n".join(lines)
    print(report)
    if args.report:
        Path(args.report).write_text(report, encoding="utf-8")

    if args.update:
        LOCK.write_text(json.dumps({"updated": today, "sources": current}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {LOCK.relative_to(ROOT)}")
    if failed and len(failed) == len(sources):
        return 2
    return 1 if (changed or new or missing) and not args.update else 0


if __name__ == "__main__":
    sys.exit(main())
