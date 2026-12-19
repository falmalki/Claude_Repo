// أدوات التخطيط: حساب المعدل والمقررات المتاحة. تعمل في المتصفح وفي Node للاختبارات.
// Planning helpers: GPA maths and course availability. Browser + Node (tests).
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.MathTools = factory();
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  // لائحة الدراسة والاختبارات، المادة 28 (الأوزان من 4 في جامعة الطائف)
  const GRADES = [
    { g: "A+", ar: "أ+", min: 95, w: 4.0 },
    { g: "A", ar: "أ", min: 90, w: 3.75 },
    { g: "B+", ar: "ب+", min: 85, w: 3.5 },
    { g: "B", ar: "ب", min: 80, w: 3.0 },
    { g: "C+", ar: "ج+", min: 75, w: 2.5 },
    { g: "C", ar: "ج", min: 70, w: 2.0 },
    { g: "D+", ar: "د+", min: 65, w: 1.5 },
    { g: "D", ar: "د", min: 60, w: 1.0 },
    { g: "F", ar: "هـ", min: 0, w: 0 },
  ];
  const weight = g => (GRADES.find(x => x.g === g) || { w: NaN }).w;
  const round2 = x => Math.round(x * 100) / 100;

  function semester(rows) {
    let pts = 0, hrs = 0;
    for (const r of rows) {
      const h = Number(r.hours), w = weight(r.grade);
      if (!(h > 0) || Number.isNaN(w)) continue;
      pts += h * w; hrs += h;
    }
    return { hours: hrs, points: pts, gpa: hrs ? pts / hrs : null };
  }

  function cumulative(prevGpa, prevHours, sem) {
    const H = Number(prevHours) || 0, g = Number(prevGpa) || 0;
    const hrs = H + sem.hours;
    return hrs ? (g * H + sem.points) / hrs : null;
  }

  // المعدل الفصلي اللازم للوصول إلى معدل تراكمي مستهدف
  function required(prevGpa, prevHours, semHours, target) {
    const H = Number(prevHours) || 0, h = Number(semHours) || 0;
    if (!(h > 0)) return null;
    return (Number(target) * (H + h) - (Number(prevGpa) || 0) * H) / h;
  }

  // المادة 29: التقدير العام (من 4)
  function classify(gpa) {
    if (gpa == null) return null;
    if (gpa >= 3.5) return { ar: "ممتاز", en: "Excellent" };
    if (gpa >= 2.75) return { ar: "جيد جدًا", en: "Very good" };
    if (gpa >= 1.75) return { ar: "جيد", en: "Good" };
    if (gpa >= 1.0) return { ar: "مقبول", en: "Pass" };
    return { ar: "دون الحد الأدنى للتخرج (إنذار أكاديمي)", en: "Below the graduation minimum (academic warning)" };
  }

  // المادة 30: مرتبة الشرف (من 4)
  function honours(gpa) {
    if (gpa == null) return null;
    if (gpa >= 3.75) return 1;
    if (gpa >= 3.25) return 2;
    return 0;
  }

  // المقررات المتاحة: غير منجزة، وكل متطلباتها منجزة
  function available(courses, done) {
    const has = new Set(done);
    const unlocks = {};
    for (const c of courses) for (const p of c.prereq) unlocks[p] = (unlocks[p] || 0) + 1;
    return courses
      .filter(c => !has.has(c.code) && c.prereq.every(p => has.has(p)))
      .map(c => ({ ...c, unlocks: unlocks[c.code] || 0 }))
      .sort((a, b) => a.level - b.level || b.unlocks - a.unlocks);
  }

  // اقتراح جدول: بالأولوية حتى الحد المختار من الساعات
  function suggest(courses, done, maxHours) {
    const out = [];
    let h = 0;
    for (const c of available(courses, done)) {
      if (h + c.hours > maxHours) continue;
      out.push(c); h += c.hours;
    }
    return { courses: out, hours: h };
  }

  // كل المقررات التي تتأخر إذا تأخر هذا المقرر
  function downstream(courses, code) {
    const seen = new Set(), queue = [code];
    while (queue.length) {
      const x = queue.shift();
      for (const c of courses) if (c.prereq.includes(x) && !seen.has(c.code)) { seen.add(c.code); queue.push(c.code); }
    }
    return [...seen];
  }

  return { GRADES, weight, round2, semester, cumulative, required, classify, honours, available, suggest, downstream };
});
