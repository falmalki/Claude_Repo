"""Build the search index for the Math Department assistant.

يقرأ ملفات المحتوى في content/ ويُنتج site/data/index.json الذي تبحث فيه الصفحة داخل المتصفح.
Reads content/ (Markdown + YAML) and writes site/data/index.json.

Usage:  python scripts/build_index.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
OUT = ROOT / "site" / "data" / "index.json"
ATTACH = "https://www.tu.edu.sa/Attachments/{}_.pdf"
LEVEL_AR = {1: "الأول", 2: "الثاني", 3: "الثالث", 4: "الرابع", 5: "الخامس", 6: "السادس",
            7: "السابع", 8: "الثامن", 9: "التاسع", 10: "العاشر", 11: "الأخير والاختياري"}


def parse_markdown(path: Path) -> tuple[dict, list[dict]]:
    raw = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, flags=re.S)
    if not m:
        raise ValueError(f"{path}: missing front matter")
    meta = yaml.safe_load(m.group(1))
    sections = []
    for block in re.split(r"^## ", m.group(2), flags=re.M)[1:]:
        title, _, body = block.partition("\n")
        source = meta["source"]
        lines = []
        for line in body.strip().splitlines():
            if line.startswith("source: "):
                source = line[len("source: "):].strip()
            else:
                lines.append(line)
        sections.append({"title": title.strip(), "text": "\n".join(lines).strip(), "source": source})
    return meta, sections


def markdown_pages() -> list[dict]:
    """Every Markdown file as a page with its sections, for the in-page reader."""
    pages = []
    for path in sorted(CONTENT.rglob("*.md")):
        meta, sections = parse_markdown(path)
        slug = path.relative_to(CONTENT).with_suffix("").as_posix()
        pages.append({"slug": slug, **{k: str(v) for k, v in meta.items()}, "sections": sections})
    return pages


def markdown_docs() -> list[dict]:
    docs = []
    for path in sorted(CONTENT.rglob("*.md")):
        meta, sections = parse_markdown(path)
        slug = path.relative_to(CONTENT).with_suffix("").as_posix()
        for i, s in enumerate(sections):
            docs.append({
                "id": f"{slug}#{i}",
                "title": s["title"],
                "text": s["text"],
                "keywords": f"{meta['title_ar']} {meta['title_en']}",
                "source": s["source"],
                "checked": str(meta["checked"]),
                "status": meta["status"],
                "type": "page",
            })
    return docs


def hours(code: str) -> int:
    return int(code.rsplit("-", 1)[1])


def plan_docs(plan: dict, syl: dict | None = None) -> tuple[list[dict], list[dict]]:
    meta, courses = plan["meta"], plan["courses"]
    syl = syl or {"meta": {}, "courses": {}}
    default_assess = syl["meta"].get("default_assessment", [])
    by_code = {c["code"]: c for c in courses}
    unlocks: dict[str, list[str]] = {}
    for c in courses:
        for p in c["prereq"]:
            unlocks.setdefault(p, []).append(c["code"])

    common = {"checked": str(meta["checked"]), "status": meta["status"]}
    docs, table = [], []
    for c in courses:
        h = hours(c["code"])
        lvl = LEVEL_AR[c["level"]]
        pre = "، ".join(f"{by_code[p]['ar']} ({p})" for p in c["prereq"]) or "لا يوجد متطلب سابق"
        pre_en = ", ".join(f"{by_code[p]['en']} ({p})" for p in c["prereq"]) or "none"
        after = "، ".join(f"{by_code[n]['ar']} ({n})" for n in unlocks.get(c["code"], []))
        syllabus = ATTACH.format(c["syllabus"]) if c.get("syllabus") else None
        spec = syl["courses"].get(c["code"], {})
        about = ""
        if spec.get("ar"):
            about = f"وصف المقرر: {spec['ar']}\n"
        if spec.get("topics"):
            about += "موضوعات المقرر (Topics): " + "؛ ".join(spec["topics"]) + ".\n"
        if spec.get("books"):
            about += "المراجع الأساسية: " + "؛ ".join(spec["books"]) + ".\n"
        text = (
            f"مقرر {c['ar']} ({c['en']})، رمز المقرر {c['code']}، الساعات المعتمدة {h}، "
            f"يُدرس في المستوى {lvl} (الطبعة {meta['edition']}).\n"
            f"المتطلب السابق: {pre}.\n"
            + (f"هذا المقرر متطلب سابق لـ: {after}.\n" if after else "")
            + about
            + (f"توصيف المقرر: {syllabus}\n" if syllabus else "")
            + f"Course {c['en']} ({c['code']}), {h} credit hours, prerequisite: {pre_en}."
        )
        docs.append({
            "id": f"course:{c['code']}",
            "title": f"{c['ar']} — {c['en']} ({c['code']})",
            "text": text,
            "keywords": "وصف موضوعات محتوى مفردات توصيف مقرر" if spec else "",
            "source": syllabus or meta["source"],
            "type": "course",
            **common,
        })
        table.append({**{k: c[k] for k in ("code", "ar", "en", "level", "kind", "prereq")},
                      "hours": h, "syllabus": syllabus, "unlocks": unlocks.get(c["code"], []),
                      "desc_ar": spec.get("ar", ""), "desc_en": spec.get("en", ""),
                      "topics": spec.get("topics", []), "books": spec.get("books", []),
                      "assessment": spec["assessment"] if "assessment" in spec else (default_assess if spec else [])})

    for lvl in sorted({c["level"] for c in courses}):
        cs = [c for c in courses if c["level"] == lvl]
        total = sum(hours(c["code"]) for c in cs)
        lines = "\n".join(f"- {c['ar']} ({c['code']}) — {hours(c['code'])} ساعات" for c in cs)
        docs.append({
            "id": f"level:{lvl}",
            "title": f"مقررات المستوى {LEVEL_AR[lvl]} — Level {lvl} courses",
            "text": f"مقررات المستوى {LEVEL_AR[lvl]} في خطة بكالوريوس الرياضيات، مجموعها {total} ساعة:\n{lines}",
            "source": meta["source"],
            "type": "level",
            **common,
        })

    math_hours = sum(hours(c["code"]) for c in courses if c["kind"] == "math")
    leveled = sum(hours(c["code"]) for c in courses if c["level"] <= 10)
    rest = meta["total_hours"] - leveled
    docs.append({
        "id": "plan:overview",
        "title": "إجمالي ساعات الخطة الدراسية لبكالوريوس الرياضيات — total credit hours",
        "text": (
            f"إجمالي ساعات خطة بكالوريوس الرياضيات {meta['total_hours']} ساعة معتمدة في الطبعة {meta['edition']}، "
            f"موزعة على عشرة مستويات، ويضم ملف الخطة {len(courses)} مقررًا، منها "
            f"{sum(c['kind'] == 'math' for c in courses)} مقررًا في الرياضيات ({math_hours} ساعة). "
            f"مقررات المستويات من الأول إلى العاشر مجموعها {leveled} ساعة، ويبقى {rest} ساعة تُختار من "
            f"مقررات الصفحة الأخيرة في الملف (المقررات الاختيارية والمستوى الأخير)، وتوزيعها الدقيق يحتاج تأكيدًا من القسم. "
            f"رابط الخطة الدراسية الرسمية: {meta['source']}\n"
            f"Total credit hours: {meta['total_hours']}."
        ),
        "source": meta["source"],
        "type": "plan",
        **common,
    })
    return docs, table


def staff_docs(data: dict) -> list[dict]:
    meta = data["meta"]
    docs = []
    for i, s in enumerate(data.get("staff") or []):
        text = " ".join(f"{k}: {v}" for k, v in s.items() if v)
        docs.append({"id": f"staff:{i}", "title": s.get("name_ar", ""), "text": text,
                     "source": s.get("source", meta["source"]), "checked": str(meta["checked"]),
                     "status": s.get("status", meta["status"]), "type": "staff"})
    return docs


def committee_docs(data: dict) -> tuple[list[dict], dict]:
    meta = data["meta"]
    common = {"checked": str(meta["checked"]), "status": meta["status"], "source": meta["source"]}
    docs, people = [], {}

    def add(name, section, role, committee):
        p = people.setdefault(name, {"name": name, "section": section, "roles": []})
        if p["section"] != section:
            raise ValueError(f"{name} listed in both sections (check committees.yaml)")
        p["roles"].append(f"{role} في {committee}")

    for i, c in enumerate(data["committees"]):
        coord = c.get("coordinator") or {}
        members = c.get("members") or {}
        add(c["chair"], "male", "رئيس", c["name"])
        add(c["vice"], "female", "نائبة الرئيس (شطر الطالبات)", c["name"])
        for sec, n in coord.items():
            add(n, sec, "منسق" if sec == "male" else "منسقة", c["name"])
        for sec, names in members.items():
            for n in names:
                add(n, sec, "عضو" if sec == "male" else "عضوة", c["name"])
        lines = [f"{c['name']} في قسم الرياضيات والإحصاء ({meta['year']}).",
                 f"رئيس اللجنة: {c['chair']}. نائبة الرئيس في شطر الطالبات: {c['vice']}."]
        if coord:
            lines.append("المنسق: " + "، ".join(f"{n} ({'الطلاب' if s == 'male' else 'الطالبات'})" for s, n in coord.items()) + ".")
        for sec, label in (("male", "أعضاء شطر الطلاب"), ("female", "عضوات شطر الطالبات")):
            if members.get(sec):
                lines.append(f"{label}: " + "، ".join(members[sec]) + ".")
        lines.append(f"مهام اللجنة: {c['tasks']}.")
        if c.get("note"):
            lines.append(f"ملاحظة: {c['note']}")
        docs.append({"id": f"committee:{i + 1}", "title": f"{c['name']} — committee",
                     "text": "\n".join(lines), "type": "committee", **common})

    roster = sorted(people.values(), key=lambda p: (p["section"], p["name"]))
    for p in roster:
        sec = "شطر الطلاب" if p["section"] == "male" else "شطر الطالبات"
        docs.append({"id": f"person:{p['name']}", "title": f"{p['name']} — عضو هيئة التدريس ({sec})",
                     "text": f"{p['name']} من منسوبي قسم الرياضيات والإحصاء ({sec}). " + ("مهامه" if p["section"] == "male" else "مهامها") + " في لجان القسم: "
                             + "؛ ".join(p["roles"]) + ".",
                     "type": "person", **common})
    for sec, label in (("male", "شطر الطلاب"), ("female", "شطر الطالبات")):
        names = [p["name"] for p in roster if p["section"] == sec]
        docs.append({"id": f"faculty:{sec}", "title": f"أعضاء هيئة التدريس في {label} — faculty members",
                     "text": f"منسوبو قسم الرياضيات والإحصاء في {label} كما وردوا في ملف لجان القسم "
                             f"({len(names)}): " + "، ".join(names) + f". رئيس القسم: {meta['head']}.",
                     "keywords": "قائمة أعضاء هيئة التدريس منسوبو القسم الدكاترة الأساتذة faculty staff members list",
                     "type": "faculty", **common})
    return docs, {"meta": {k: str(v) for k, v in meta.items()}, "committees": data["committees"],
                  "people": roster}


def msc_docs(data: dict) -> list[dict]:
    meta, docs = data["meta"], []
    for slug, p in data["programs"].items():
        req = [c for lvl in p["levels"].values() for c in lvl if not c[0].startswith("E")]
        n_el = sum(1 for lvl in p["levels"].values() for c in lvl if c[0].startswith("E"))
        total = sum(hours(c[0]) for c in req) + 3 * n_el
        lines = "\n".join(f"- المستوى {lvl}: " + "، ".join(f"{c[1]}" + (f" ({c[0]})" if not c[0].startswith("E") else "") for c in cs)
                          for lvl, cs in p["levels"].items())
        el = "، ".join(f"{c[1]} ({c[0]})" for c in p["electives"])
        docs.append({"id": f"msc:{slug}", "title": f"الخطة الدراسية لبرنامج {p['ar']} — {p['en']} study plan",
                     "text": f"خطة {p['ar']} ({total} ساعة معتمدة تقريبًا منها الرسالة 10 ساعات):\n{lines}\n"
                             f"المقررات الاختيارية: {el}.\nالخطة الرسمية: {p['plan']}",
                     "keywords": f"ماجستير خطة مقررات اختيارية {p['en']} master courses electives",
                     "source": p["plan"], "checked": str(meta["checked"]), "status": "official", "type": "plan"})
    return docs


def source_status() -> dict:
    lock_path = CONTENT / "sources.lock.json"
    if not lock_path.exists():
        return {}
    lock = json.loads(lock_path.read_text(encoding="utf-8"))
    return {"updated": lock.get("updated", ""), "count": len(lock.get("sources", {}))}


def build() -> dict:
    plan = yaml.safe_load((CONTENT / "study-plan-bsc.yaml").read_text(encoding="utf-8"))
    staff = yaml.safe_load((CONTENT / "staff.yaml").read_text(encoding="utf-8"))
    comm = yaml.safe_load((CONTENT / "committees.yaml").read_text(encoding="utf-8"))
    syl = yaml.safe_load((CONTENT / "syllabi.yaml").read_text(encoding="utf-8"))
    msc = yaml.safe_load((CONTENT / "msc-plans.yaml").read_text(encoding="utf-8"))
    for p in msc["programs"].values():
        p["levels"] = {str(k): v for k, v in p["levels"].items()}
    pdocs, table = plan_docs(plan, syl)
    cdocs, people = committee_docs(comm)
    docs = markdown_docs() + pdocs + msc_docs(msc) + cdocs + staff_docs(staff)
    return {"built_from": "math-dept/content", "docs": docs, "courses": table, "dept": people,
            "msc": {"meta": {k: str(v) for k, v in msc["meta"].items()}, "programs": msc["programs"]},
            "pages": markdown_pages(),
            "sources": source_status(),
            "plan": {k: str(v) for k, v in plan["meta"].items()}}


def main() -> int:
    index = build()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}: {len(index['docs'])} docs, {len(index['courses'])} courses")
    return 0


if __name__ == "__main__":
    sys.exit(main())
