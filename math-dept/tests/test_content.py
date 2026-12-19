"""فحوص سلامة المحتوى — تمنع نشر معلومة بلا مصدر أو بمتطلب سابق غير موجود."""
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import build_index  # noqa: E402

OFFICIAL = re.compile(r"^https://(www\.)?tu\.edu\.sa/")
PLAN = yaml.safe_load((ROOT / "content" / "study-plan-bsc.yaml").read_text(encoding="utf-8"))


def test_every_doc_has_official_source_and_date():
    index = build_index.build()
    assert len(index["docs"]) > 50
    for d in index["docs"]:
        assert OFFICIAL.match(d["source"]), d["id"]
        assert re.match(r"^\d{4}-\d{2}-\d{2}$", d["checked"]), d["id"]
        assert d["status"] in {"official", "draft"}, d["id"]
        assert d["text"].strip(), d["id"]


def test_course_codes_unique_and_well_formed():
    codes = [c["code"] for c in PLAN["courses"]]
    assert len(codes) == len(set(codes))
    for c in codes:
        assert re.match(r"^\d{6,7}-[1-6]$", c), c


def test_prerequisites_exist_and_come_earlier():
    by_code = {c["code"]: c for c in PLAN["courses"]}
    for c in PLAN["courses"]:
        for p in c["prereq"]:
            assert p in by_code, f"{c['code']} needs unknown {p}"
            assert by_code[p]["level"] < c["level"], f"{c['code']} before its prerequisite {p}"


def test_hours_fit_total():
    leveled = sum(int(c["code"].split("-")[1]) for c in PLAN["courses"] if c["level"] <= 10)
    assert leveled <= PLAN["meta"]["total_hours"]


def test_every_math_course_has_syllabus():
    for c in PLAN["courses"]:
        if c["kind"] == "math":
            assert c.get("syllabus"), c["code"]


COMMITTEES = yaml.safe_load((ROOT / "content" / "committees.yaml").read_text(encoding="utf-8"))


def test_committees_well_formed():
    assert len(COMMITTEES["committees"]) == 25
    for c in COMMITTEES["committees"]:
        assert c["name"] and c["chair"] and c["vice"] and c["tasks"], c["name"]
        for sec in (c.get("members") or {}):
            assert sec in {"male", "female"}, c["name"]


def test_every_person_in_one_section_only():
    index = build_index.build()
    people = index["dept"]["people"]
    names = [p["name"] for p in people]
    assert len(names) == len(set(names))
    for p in people:
        assert re.match(r"^(د\.|أ\.د\.|أ\.) ", p["name"]), p["name"]


SYL = yaml.safe_load((ROOT / "content" / "syllabi.yaml").read_text(encoding="utf-8"))
MSC = yaml.safe_load((ROOT / "content" / "msc-plans.yaml").read_text(encoding="utf-8"))


def test_every_math_course_has_specification_summary():
    for c in PLAN["courses"]:
        if c["kind"] == "math":
            s = SYL["courses"].get(c["code"])
            assert s and s["ar"] and s["en"], c["code"]
            if c["code"] != "2023205-2":  # scanned PDF, no extractable text
                assert len(s["topics"]) >= 5 and s["books"], c["code"]
    for code, s in SYL["courses"].items():
        assert sum(v for _, v in (s.get("assessment", SYL["meta"]["default_assessment"]) or [["x", 100]])) == 100, code


def test_master_plans_well_formed():
    assert set(MSC["programs"]) == {"msc-pure", "msc-applied", "msc-stats"}
    for slug, p in MSC["programs"].items():
        assert OFFICIAL.match(p["plan"]) and OFFICIAL.match(p["page"]), slug
        codes = [c[0] for lvl in p["levels"].values() for c in lvl] + [c[0] for c in p["electives"]]
        assert "202699-10" in codes, slug
        for code in codes:
            assert re.match(r"^(\d{6}-\d{1,2}|E\d)$", code), code


def test_every_cited_source_has_a_baseline_fingerprint():
    import check_sources
    import json
    lock = json.loads((ROOT / "content" / "sources.lock.json").read_text(encoding="utf-8"))["sources"]
    missing = [u for u in check_sources.collect_sources() if u not in lock]
    assert not missing, f"run scripts/check_sources.py --update after adding sources: {missing}"


def test_page_fingerprint_ignores_markup_outside_article():
    import check_sources
    a = '<div class="menu">x</div><div class="post entry-content"><p>نص  المادة<p><a href="/Attachments/3500F925-3aaf-4716-947d-59966970c902_.pdf">ملف</a></div>'
    b = '<div class="menu">y 2026</div><div class="entry-content post"><p>نص المادة</p><a href="https://www.tu.edu.sa/Attachments/3500f925-3aaf-4716-947d-59966970c902_.pdf">ملف</a></div>'
    assert check_sources.page_fingerprint(a) == check_sources.page_fingerprint(b)
    assert check_sources.page_fingerprint(a) != check_sources.page_fingerprint(a.replace("المادة", "المواد"))
