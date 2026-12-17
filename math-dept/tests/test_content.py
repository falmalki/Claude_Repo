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
