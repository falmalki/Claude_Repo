// اختبارات حاسبة المعدل ومخطط المسار (المادتان 28 و29 من اللائحة)
const test = require("node:test");
const assert = require("node:assert");
const M = require("../site/tools.js");
const data = require("../site/data/index.json");

test("grade weights out of 4 (Article 28)", () => {
  assert.strictEqual(M.weight("A+"), 4);
  assert.strictEqual(M.weight("B"), 3);
  assert.strictEqual(M.weight("D"), 1);
  assert.strictEqual(M.weight("F"), 0);
});

test("semester and cumulative GPA", () => {
  const sem = M.semester([{ hours: 3, grade: "A+" }, { hours: 4, grade: "B" }, { hours: 3, grade: "C" }]);
  assert.strictEqual(sem.hours, 10);
  assert.strictEqual(M.round2(sem.gpa), 3.0); // (12 + 12 + 6) / 10
  assert.strictEqual(M.round2(M.cumulative(2.5, 30, sem)), 2.63); // (75 + 30) / 40
  assert.strictEqual(M.cumulative("", "", sem), sem.gpa);
});

test("required semester GPA to reach a target", () => {
  assert.strictEqual(M.round2(M.required(2.5, 30, 10, 2.75)), 3.5);
  assert.ok(M.required(1.0, 100, 12, 3.5) > 4);
});

test("classification and honours (Articles 29-30)", () => {
  assert.strictEqual(M.classify(3.5).ar, "ممتاز");
  assert.strictEqual(M.classify(2.75).ar, "جيد جدًا");
  assert.strictEqual(M.classify(1.0).ar, "مقبول");
  assert.match(M.classify(0.9).ar, /إنذار/);
  assert.strictEqual(M.honours(3.8), 1);
  assert.strictEqual(M.honours(3.3), 2);
  assert.strictEqual(M.honours(3.0), 0);
});

test("available courses follow prerequisites", () => {
  const C = data.courses;
  const first = M.available(C, []).map(c => c.code);
  assert.ok(first.includes("202112-3"), "Introduction to Mathematics has no prerequisite");
  assert.ok(!first.includes("2021204-4"), "Calculus (1) needs Introduction to Mathematics");
  assert.ok(M.available(C, ["202112-3"]).some(c => c.code === "2021204-4"));
  const upto6 = C.filter(c => c.level <= 6).map(c => c.code);
  const open = M.available(C, upto6).map(c => c.code);
  assert.ok(open.includes("2023106-3") && open.includes("2023103-4"));
  assert.ok(!open.includes("2023203-3"), "Ring Theory needs Group Theory");
});

test("suggestion respects the hour limit", () => {
  const upto6 = data.courses.filter(c => c.level <= 6).map(c => c.code);
  const s = M.suggest(data.courses, upto6, 18);
  assert.ok(s.hours <= 18 && s.hours >= 12);
});

test("downstream chain of Calculus (1)", () => {
  const d = M.downstream(data.courses, "2021204-4");
  assert.ok(d.includes("2022104-4") && d.includes("2024102-3"));
});
