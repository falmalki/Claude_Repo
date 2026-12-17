{
  "use strict";
  const T = {
    ar: {
      brand: "قسم الرياضيات والإحصاء", brandSub: "كلية العلوم · جامعة الطائف · مساعد غير رسمي",
      title: "اسأل عن خطتك ومقرراتك ولوائح الدراسة",
      lede: "إجابات من المصادر الرسمية لجامعة الطائف، ومع كل إجابة رابط المصدر وتاريخ آخر مراجعة.",
      placeholder: "مثال: ما المتطلب السابق لنظرية الحلقات؟", send: "اسأل",
      tabAsk: "الإجابات", tabPlan: "الخطة الدراسية", tabDept: "أعضاء هيئة التدريس واللجان",
      planTitle: "خطة بكالوريوس الرياضيات",
      filter: "تصفية بالاسم أو الرمز", deptFilter: "ابحث باسم عضو أو لجنة",
      disclaimer: "مشروع مجاني غير رسمي. المعلومات منقولة من موقع جامعة الطائف مع تاريخ آخر مراجعة، فارجع دائمًا إلى المصدر الرسمي قبل أي قرار أكاديمي.",
      stats: ["ساعة في الخطة", "مقررًا", "عضو هيئة تدريس", "لجنة في القسم"],
      source: "المصدر", officialPdf: "الملف الرسمي (PDF)", officialPage: "الصفحة الرسمية", checked: "آخر مراجعة",
      draft: "يحتاج تحقق", related: "قد يفيدك أيضًا", topicsTitle: "ابدأ من هنا",
      refuseTitle: "لم أجد هذه المعلومة في المصادر الرسمية المتاحة",
      refuse: "لن أخمّن الإجابة. جرّب صياغة أخرى، أو راجع موقع القسم:", deptSite: "موقع قسم الرياضيات والإحصاء",
      types: { course: "مقرر", level: "مستوى", plan: "الخطة الدراسية", page: "معلومات القسم", committee: "لجنة", person: "عضو هيئة تدريس", faculty: "أعضاء هيئة التدريس", staff: "عضو هيئة تدريس" },
      code: "الرمز", course: "المقرر", hours: "الساعات", prereq: "المتطلب السابق", syllabus: "التوصيف", open: "عرض",
      level: n => n === 11 ? "الاختيارية والمستوى الأخير" : `المستوى ${n}`,
      levelShort: n => n === 11 ? "الاختيارية" : `م${n}`,
      levelHours: h => `${h} ساعة`,
      kinds: { math: "رياضيات", science: "علوم أساسية", university: "متطلب جامعة", english: "لغة إنجليزية" },
      planNote: p => `الطبعة ${p.edition} · ${p.total_hours} ساعة معتمدة · آخر مراجعة ${p.checked} · `,
      lastNote: "الصفحة الأخيرة في ملف الخطة لا تذكر رقم المستوى، والساعات مأخوذة من رمز المقرر.",
      deptNote: m => `من ملف اللجان الأكاديمية للقسم (${m.year}) · رئيس القسم ${m.head} · آخر مراجعة ${m.checked}. صفحة «منسوبو القسم» الرسمية فارغة، لذلك لا تتوفر الرتب والتخصصات بعد. `,
      faculty: "أعضاء هيئة التدريس", committees: "اللجان", male: "شطر الطلاب", female: "شطر الطالبات",
      chair: "الرئيس", vice: "نائبة الرئيس", coord: "المنسق", members: "الأعضاء", roles: n => n === 1 ? "مهمة واحدة في اللجان" : n === 2 ? "مهمتان في اللجان" : `${n} ${n < 11 ? "مهام" : "مهمة"} في اللجان`,
      tabPath: "مخطط المسار", tabGpa: "حاسبة المعدل", tabDeptShort: "الأعضاء واللجان",
      pathTitle: "مخطط المسار الدراسي", pathLede: "حدّد المقررات التي اجتزتها، وسيقترح المساعد ما يمكنك تسجيله الفصل القادم بحسب المتطلبات السابقة.",
      uptoLabel: "اجتزت حتى", loadLabel: "ساعات الفصل القادم", clear: "مسح التحديد", none: "—", uptoOpt: n => n === 0 ? "اختر مستوى" : `نهاية المستوى ${n}`,
      progress: "التقدم نحو التخرج", of: n => `من ${n} ساعة`, doneHrs: "ساعات مجتازة", leftHrs: "ساعات متبقية", openCount: "مقررات متاحة الآن",
      suggestTitle: "اقتراح للفصل القادم", suggestNone: "لا توجد مقررات متاحة. حدّد المقررات التي اجتزتها أولًا.",
      expected: "متبقٍ لك 24 ساعة أو أقل، فأنت طالب متوقع تخرجه ويجوز أن يصل عبؤك إلى 24 ساعة (المادة 8).",
      loadRule: "العبء الدراسي بين 12 و24 ساعة حسب المستوى (المادة 8). تأكد من الجدول المتاح مع مرشدك الأكاديمي.",
      poolNote: "من مقررات المستوى الأخير والاختيارية يكفي 16 ساعة لإكمال 138، فتأكد من الاختيار مع المرشد.",
      selectAll: "تحديد الكل", unlocks: n => !n ? "" : n === 1 ? "يفتح مقررًا واحدًا" : n === 2 ? "يفتح مقررين" : `يفتح ${n} ${n < 11 ? "مقررات" : "مقررًا"}`, needs: "يتطلب: ",
      curGpa: "المعدل التراكمي الحالي", curHrs: "الساعات المجتازة", target: "المعدل المستهدف", course: "المقرر", hours: "الساعات", grade: "التقدير المتوقع", remove: "حذف",
      addRow: "إضافة مقرر", fromPath: "استيراد مقترح مخطط المسار", coursePh: "اسم المقرر",
      gpaTitle: "حاسبة المعدل", gpaLede: "المعدل من 4 حسب المادة 28 من لائحة الدراسة والاختبارات بجامعة الطائف. أدخل معدلك الحالي ومقررات هذا الفصل وتقديراتها المتوقعة.",
      semGpa: "المعدل الفصلي", newGpa: "المعدل التراكمي الجديد", semHrs: "ساعات الفصل", totHrs: "إجمالي الساعات",
      standing: "التقدير العام", hon: ["لا تنطبق مرتبة الشرف", "ضمن نطاق مرتبة الشرف الأولى", "ضمن نطاق مرتبة الشرف الثانية"],
      honNote: "تشترط مرتبة الشرف أيضًا عدم الرسوب في أي مقرر وإنهاء المتطلبات في المدة المحددة (المادة 30).",
      need: (r, t) => `لتصل إلى ${t} تحتاج معدلًا فصليًا قدره ${r} في هذه الساعات.`,
      needImpossible: t => `لا يمكن الوصول إلى ${t} هذا الفصل حتى بتقدير أ+ في كل المقررات، فخطط له على أكثر من فصل.`,
      needDone: t => `ستصل إلى ${t} أو أكثر حتى بأدنى تقدير ناجح.`,
      warnNote: "المعدل التراكمي أقل من 1.00 يعني إنذارًا أكاديميًا، وثلاثة إنذارات متتالية قد تؤدي إلى الفصل (المادة 20).",
      emptyGpa: "أضف مقررًا واحدًا على الأقل مع ساعاته وتقديره.", scaleTitle: "سلم التقديرات (من 4)", pct: "الدرجة", weightL: "الوزن",
      repeatNote: "لا تحتسب الحاسبة حالات إعادة المقرر؛ راجع سجلك الأكاديمي للتفاصيل.",
      topics: [
        ["المتطلبات السابقة", "ما المتطلب السابق لنظرية الحلقات؟"],
        ["الحضور والحرمان", "كم نسبة الحضور المطلوبة حتى لا أحرم من الاختبار؟"],
        ["الاعتذار عن مقرر", "كم مقرر أقدر أعتذر عنه؟"],
        ["مرتبة الشرف", "مرتبة الشرف الأولى"],
        ["الاعتراض على الدرجة", "الاعتراض على درجة الاختبار النهائي"],
        ["الإرشاد الأكاديمي", "من رئيس لجنة الإرشاد الأكاديمي؟"],
        ["ساعات الخطة", "كم ساعات خطة البكالوريوس؟"],
        ["برامج الماجستير", "برامج الماجستير في القسم"],
      ],
      chips: ["مقررات المستوى السابع", "تأجيل الدراسة", "رؤية القسم", "نموذج رفع حرمان"],
    },
    en: {
      brand: "Mathematics & Statistics", brandSub: "College of Science · Taif University · unofficial helper",
      title: "Ask about your study plan, courses and regulations",
      lede: "Answers from Taif University's official sources, each with its source link and last-checked date.",
      placeholder: "e.g. What is the prerequisite of Complex Analysis?", send: "Ask",
      tabAsk: "Answers", tabPlan: "Study plan", tabDept: "Faculty & committees",
      planTitle: "B.Sc. Mathematics study plan",
      filter: "Filter by name or code", deptFilter: "Search a member or committee",
      disclaimer: "A free, unofficial project. Information is copied from Taif University's website with a last-checked date; always confirm with the official source before any academic decision.",
      stats: ["credit hours", "courses", "faculty members", "committees"],
      source: "Source", officialPdf: "Official file (PDF)", officialPage: "Official page", checked: "Last checked",
      draft: "Needs verification", related: "Also relevant", topicsTitle: "Start here",
      refuseTitle: "I could not find this in the official sources available",
      refuse: "I won't guess. Try rephrasing, or check the department site:", deptSite: "Department website",
      types: { course: "Course", level: "Level", plan: "Study plan", page: "Department", committee: "Committee", person: "Faculty member", faculty: "Faculty", staff: "Faculty member" },
      code: "Code", course: "Course", hours: "Hours", prereq: "Prerequisite", syllabus: "Syllabus", open: "View",
      level: n => n === 11 ? "Electives and final level" : `Level ${n}`,
      levelShort: n => n === 11 ? "Electives" : `L${n}`,
      levelHours: h => `${h} credit hours`,
      kinds: { math: "Mathematics", science: "Basic science", university: "University requirement", english: "English" },
      planNote: p => `Edition ${p.edition} · ${p.total_hours} credit hours · last checked ${p.checked} · `,
      lastNote: "The last page of the plan file has no level number; hours are read from the course code.",
      deptNote: m => `From the department's academic committees file (${m.year}) · head ${m.head} · last checked ${m.checked}. The official staff page is empty, so ranks and specialties are not available yet. `,
      faculty: "Faculty members", committees: "Committees", male: "Male section", female: "Female section",
      chair: "Chair", vice: "Vice chair", coord: "Coordinator", members: "Members", roles: n => `${n} committee role${n === 1 ? "" : "s"}`,
      tabPath: "Path planner", tabGpa: "GPA calculator", tabDeptShort: "Faculty & committees",
      pathTitle: "Study path planner", pathLede: "Tick the courses you have passed and the assistant suggests what you can register next semester, based on prerequisites.",
      uptoLabel: "Passed up to", loadLabel: "Next semester hours", clear: "Clear", none: "—", uptoOpt: n => n === 0 ? "Pick a level" : `End of level ${n}`,
      progress: "Progress to graduation", of: n => `of ${n} hours`, doneHrs: "Hours passed", leftHrs: "Hours left", openCount: "Courses open now",
      suggestTitle: "Suggested for next semester", suggestNone: "No courses are open. Tick the courses you have passed first.",
      expected: "You have 24 hours or fewer left, so as an expected graduate your load may reach 24 hours (Article 8).",
      loadRule: "Course load is 12 to 24 hours depending on level (Article 8). Confirm the timetable with your academic advisor.",
      poolNote: "From the final-level and elective courses, 16 hours complete the 138; confirm your choice with your advisor.",
      selectAll: "Select all", unlocks: n => n ? `unlocks ${n}` : "", needs: "Needs: ",
      curGpa: "Current cumulative GPA", curHrs: "Hours completed", target: "Target GPA", course: "Course", hours: "Hours", grade: "Expected grade", remove: "Remove",
      addRow: "Add course", fromPath: "Import planner suggestion", coursePh: "Course name",
      gpaTitle: "GPA calculator", gpaLede: "GPA out of 4 per Article 28 of Taif University's study and exam regulation. Enter your current GPA and this semester's courses with expected grades.",
      semGpa: "Semester GPA", newGpa: "New cumulative GPA", semHrs: "Semester hours", totHrs: "Total hours",
      standing: "Standing", hon: ["No honours", "Within first-class honours range", "Within second-class honours range"],
      honNote: "Honours also require no failed course and finishing on time (Article 30).",
      need: (r, t) => `To reach ${t} you need a semester GPA of ${r} on these hours.`,
      needImpossible: t => `${t} is out of reach this semester even with A+ in every course; plan it over more semesters.`,
      needDone: t => `You will reach ${t} or more even with the lowest passing grade.`,
      warnNote: "A cumulative GPA below 1.00 means an academic warning; three in a row can lead to dismissal (Article 20).",
      emptyGpa: "Add at least one course with its hours and grade.", scaleTitle: "Grade scale (out of 4)", pct: "Mark", weightL: "Weight",
      repeatNote: "The calculator does not handle repeated courses; check your academic record for those.",
      topics: [
        ["Prerequisites", "What is the prerequisite of Complex Analysis?"],
        ["Attendance", "attendance 75% barred"],
        ["Honours", "first class honours GPA"],
        ["Credit hours", "Total credit hours of the plan"],
        ["Master programs", "Applied mathematics master courses"],
        ["Vision", "Department vision"],
      ],
      chips: ["Linear Algebra credit hours", "Department vision"],
    },
  };
  const DEPT = "https://tu.edu.sa/Ar/قسم-الرياضيات-والاحصاء/247/Pages/21979/كلمة-رئيس-القسم";
  const $ = id => document.getElementById(id);
  let lang = "ar", data = null, index = null, lastQ = "";
  const KEY = "math-dept-tools-v1";
  let state = { done: [], load: 18, cur: "", hrs: "", target: "", rows: [] };
  try { Object.assign(state, JSON.parse(localStorage.getItem(KEY) || "{}")); } catch (e) { /* ignore */ }
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) { /* ignore */ } };
  window.claude?.hot?.snapshot?.(() => state);
  try { lang = localStorage.getItem("lang") || "ar"; } catch (e) { /* storage unavailable */ }

  const esc = s => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const bidi = s => s.replace(/\b\d{6,7}-\d\b/g, c => `<bdi class="code">${c}</bdi>`);
  const linkify = s => bidi(esc(s).replace(/https:\/\/[^\s<]+/g, u => `\u0000${u}\u0001`))
    .replace(/\u0000([^\u0001]+)\u0001/g, (_, u) => `<a href="${u}" target="_blank" rel="noopener">${u.includes("/Attachments/") ? T[lang].officialPdf + " ↗" : T[lang].officialPage + " ↗"}</a>`);
  const isEn = l => /^[\x00-\x7F]+$/.test(l.replace(/[–—’]/g, ""));
  const paras = s => s.split("\n").filter(Boolean).map(l => `<p class="${isEn(l) ? "en" : ""}" dir="auto">${linkify(l)}</p>`).join("");
  const initials = n => n.replace(/^(أ\.د\.|د\.|أ\.)\s*/, "").trim().charAt(0);

  function source(d) {
    const t = T[lang], pdf = d.source.includes("/Attachments/");
    return `<div class="src"><span>${t.source}: <a href="${esc(d.source)}" target="_blank" rel="noopener">${pdf ? t.officialPdf : t.officialPage} ↗</a></span><span>${t.checked}: <bdi>${esc(d.checked)}</bdi></span></div>`;
  }

  function card(hit, full) {
    const t = T[lang], d = hit.doc;
    return `<article class="answer"><div class="kicker"><span class="tag">${t.types[d.type] || t.types.page}</span>${d.status === "draft" ? `<span class="tag warn">${t.draft}</span>` : ""}</div>
      <h3 dir="auto">${bidi(esc(d.title))}</h3>${full ? `<div class="body">${paras(d.text)}</div>` : ""}${source(d)}</article>`;
  }

  function topics() {
    const t = T[lang];
    $("topics").innerHTML = `<div class="topics-wrap"><h4 class="topics-title">${t.topicsTitle}</h4><div class="topics">` +
      t.topics.map(([title, q]) => `<button type="button" class="topic" data-q="${esc(q)}"><b>${esc(title)}</b><span>${esc(q)}</span></button>`).join("") + `</div></div>`;
  }

  function ask(q) {
    if (!index || !q.trim()) return;
    lastQ = q;
    const t = T[lang], a = MathSearch.answer(index, q);
    selectTab("ask");
    $("topics").hidden = true;
    if (!a.ok) {
      $("result").innerHTML = `<article class="answer refuse"><h3>${t.refuseTitle}</h3><div class="body"><p>${t.refuse} <a href="${DEPT}" target="_blank" rel="noopener">${t.deptSite} ↗</a></p></div></article>`;
      $("topics").hidden = false;
      return;
    }
    $("result").innerHTML = card(a.top, true) +
      (a.related.length ? `<div class="related"><h4>${t.related}</h4>${a.related.map(h => card(h, true)).join("")}</div>` : "");
  }

  function renderStats() {
    const t = T[lang], n = [data.plan.total_hours, data.courses.length, data.dept.people.length, data.dept.committees.length];
    $("stats").innerHTML = n.map((v, i) => `<div><dd>${esc(v)}</dd><dt>${t.stats[i]}</dt></div>`).join("");
  }

  function renderPlan() {
    const t = T[lang], f = MathSearch.normalize($("filter").value.trim());
    const byCode = Object.fromEntries(data.courses.map(c => [c.code, c]));
    const name = c => lang === "ar" ? c.ar : c.en;
    $("planNote").innerHTML = esc(t.planNote(data.plan)) + `<a href="${esc(data.plan.source)}" target="_blank" rel="noopener">${t.officialPdf} ↗</a>`;
    const levels = [...new Set(data.courses.map(c => c.level))].sort((a, b) => a - b);
    $("levels").innerHTML = levels.map(l => `<a href="#lv-${l}">${esc(t.levelShort(l))}</a>`).join("");
    const legend = `<div class="legend">${Object.entries(t.kinds).map(([k, v]) => `<span><i class="kind k-${k}"></i>${v}</span>`).join("")}</div>`;
    $("planBody").innerHTML = legend + levels.map(l => {
      const all = data.courses.filter(c => c.level === l);
      const rows = all.filter(c => !f || MathSearch.normalize(c.ar + " " + c.en + " " + c.code).includes(f));
      if (!rows.length) return "";
      const hrs = all.reduce((s, c) => s + c.hours, 0);
      return `<section class="level" id="lv-${l}"><header><h3>${esc(t.level(l))}</h3><span>${l === 11 ? esc(t.lastNote) : esc(t.levelHours(hrs))}</span></header>
        <div class="scroll"><table class="stack"><thead><tr><th>${t.course}</th><th>${t.code}</th><th>${t.hours}</th><th>${t.prereq}</th><th>${t.syllabus}</th></tr></thead><tbody>` +
        rows.map(c => `<tr><td><i class="kind k-${c.kind}" title="${esc(t.kinds[c.kind])}"></i>${esc(name(c))}</td><td><bdi class="code">${esc(c.code)}</bdi></td><td class="num">${c.hours}</td>
          <td>${c.prereq.map(p => esc(byCode[p] ? name(byCode[p]) : p)).join("، ")}</td>
          <td>${c.syllabus ? `<a href="${esc(c.syllabus)}" target="_blank" rel="noopener">${t.open} ↗</a>` : ""}</td></tr>`).join("") +
        `</tbody></table></div></section>`;
    }).join("");
  }

  function renderDept() {
    const t = T[lang], d = data.dept, f = MathSearch.normalize($("deptFilter").value.trim());
    const hit = s => !f || MathSearch.normalize(s).includes(f);
    $("deptNote").innerHTML = esc(t.deptNote(d.meta)) + `<a href="${esc(d.meta.source)}" target="_blank" rel="noopener">${t.officialPdf} ↗</a>`;
    const col = sec => {
      const ps = d.people.filter(p => p.section === sec && hit(p.name + " " + p.roles.join(" ")));
      return `<div><h3 class="subhead">${t[sec]}<span>${ps.length}</span></h3><div class="people">` +
        ps.map(p => `<div class="person" title="${esc(p.roles.join("\n"))}"><span class="avatar">${esc(initials(p.name))}</span><div><b>${esc(p.name)}</b><small>${esc(t.roles(p.roles.length))}</small></div></div>`).join("") + `</div></div>`;
    };
    const comms = d.committees.filter(c => hit(c.name + " " + c.chair + " " + c.vice + " " + JSON.stringify(c.members || {}) + JSON.stringify(c.coordinator || {})));
    const coord = c => Object.values(c.coordinator || {}).join("، ");
    const mem = c => [...((c.members || {}).male || []), ...((c.members || {}).female || [])].join("، ");
    $("deptBody").innerHTML = `<h2>${t.faculty}</h2><div class="cols">${col("male")}${col("female")}</div>` +
      `<h2>${t.committees} <span class="note">(${comms.length})</span></h2><div class="comms">` +
      comms.map(c => `<article class="comm"><h3>${esc(c.name)}</h3><dl>
        <dt>${t.chair}</dt><dd>${esc(c.chair)}</dd><dt>${t.vice}</dt><dd>${esc(c.vice)}</dd>
        ${coord(c) ? `<dt>${t.coord}</dt><dd>${esc(coord(c))}</dd>` : ""}${mem(c) ? `<dt>${t.members}</dt><dd>${esc(mem(c))}</dd>` : ""}</dl>
        <p>${esc(c.tasks)}</p>${c.note ? `<span class="tag warn">${t.draft}</span><p>${esc(c.note)}</p>` : ""}</article>`).join("") + `</div>`;
  }


  /* ---------- Study path planner ---------- */
  const fmt = (x, d = 2) => x == null || !isFinite(x) ? "—" : Number(x).toFixed(d);
  const cname = c => lang === "ar" ? c.ar : c.en;

  function renderPath() {
    const t = T[lang], C = data.courses, done = new Set(state.done.filter(c => C.some(x => x.code === c)));
    const total = Number(data.plan.total_hours);
    const doneHrs = C.filter(c => done.has(c.code)).reduce((s, c) => s + c.hours, 0);
    const left = Math.max(total - doneHrs, 0);
    const open = MathTools.available(C, [...done]);
    const openSet = new Set(open.map(c => c.code));
    const maxLoad = Math.min(Math.max(Number(state.load) || 18, 12), 24);
    const sug = MathTools.suggest(C, [...done], maxLoad);
    const byCode = Object.fromEntries(C.map(c => [c.code, c]));
    const levels = [...new Set(C.map(c => c.level))].sort((a, b) => a - b);
    $("upto").innerHTML = [0, ...levels.filter(l => l < 11)].map(l => `<option value="${l}">${esc(t.uptoOpt(l))}</option>`).join("");
    $("load").value = maxLoad;
    $("pathSummary").innerHTML = `<h3>${t.progress}</h3>
      <div class="big">${doneHrs}<small>${t.of(total)}</small></div>
      <div class="meter" role="img" aria-label="${Math.round(doneHrs / total * 100)}%"><i style="width:${Math.min(doneHrs / total * 100, 100)}%"></i></div>
      <dl class="kv"><dt>${t.leftHrs}</dt><dd>${left}</dd><dt>${t.openCount}</dt><dd>${open.length}</dd></dl>
      <h3>${t.suggestTitle}</h3>` +
      (sug.courses.length ? `<ul class="sugg">${sug.courses.map(c => `<li><b>${esc(cname(c))}</b><span>${c.hours} · ${esc(t.levelShort(c.level))}</span></li>`).join("")}</ul>
        <dl class="kv"><dt>${t.semHrs}</dt><dd>${sug.hours}</dd></dl>` : `<p class="callout">${t.suggestNone}</p>`) +
      (left > 0 && left <= 24 ? `<p class="callout warn">${t.expected}</p>` : "") +
      `<p class="callout">${t.loadRule}</p>`;
    $("pathCourses").innerHTML = levels.map(l => {
      const cs = C.filter(c => c.level === l);
      return `<section class="lvl"><h3>${esc(t.level(l))}<button type="button" data-all="${l}">${t.selectAll}</button></h3>
        ${l === 11 ? `<p class="callout">${t.poolNote}</p>` : ""}<div class="checks">` +
        cs.map(c => {
          const st = done.has(c.code) ? "done" : openSet.has(c.code) ? "open" : "locked";
          const miss = c.prereq.filter(p => !done.has(p)).map(p => byCode[p] ? cname(byCode[p]) : p);
          const sub = st === "locked" && miss.length ? t.needs + miss.join("، ") : t.unlocks(open.find(o => o.code === c.code)?.unlocks || 0);
          return `<label class="chk ${st}"><input type="checkbox" data-code="${esc(c.code)}" ${done.has(c.code) ? "checked" : ""}><div>${esc(cname(c))}<small>${esc([lang === "ar" ? `${c.hours} ساعات` : `${c.hours} h`, sub].filter(Boolean).join(" · "))}</small></div></label>`;
        }).join("") + `</div></section>`;
    }).join("");
  }

  $("pathCourses").addEventListener("change", e => {
    const code = e.target.dataset.code; if (!code) return;
    const set = new Set(state.done);
    e.target.checked ? set.add(code) : set.delete(code);
    state.done = [...set]; save(); renderPath();
  });
  $("pathCourses").addEventListener("click", e => {
    const l = e.target.dataset?.all; if (!l) return;
    const set = new Set(state.done);
    data.courses.filter(c => c.level === Number(l)).forEach(c => set.add(c.code));
    state.done = [...set]; save(); renderPath();
  });
  $("upto").addEventListener("change", e => {
    const n = Number(e.target.value); if (!n) return;
    state.done = data.courses.filter(c => c.level <= n).map(c => c.code); save(); renderPath();
  });
  $("load").addEventListener("change", e => { state.load = Number(e.target.value) || 18; save(); renderPath(); });
  $("clearDone").addEventListener("click", () => { state.done = []; save(); renderPath(); });

  /* ---------- GPA calculator ---------- */
  function gradeOpts(sel) {
    return MathTools.GRADES.map(g => `<option value="${g.g}" ${g.g === sel ? "selected" : ""}>${lang === "ar" ? g.ar : g.g} · ${g.w.toFixed(2)}</option>`).join("");
  }
  function renderRows() {
    const t = T[lang];
    $("courseList").innerHTML = data.courses.map(c => `<option value="${esc(cname(c))}">`).join("");
    if (!state.rows.length) state.rows = [{ name: "", hours: 3, grade: "A" }];
    $("gRows").innerHTML = state.rows.map((r, i) => `<tr data-i="${i}">
      <td><input list="courseList" data-k="name" value="${esc(r.name)}" placeholder="${t.coursePh}" aria-label="${t.course}"></td>
      <td><input type="number" min="1" max="6" step="1" data-k="hours" value="${esc(r.hours)}" inputmode="numeric" aria-label="${t.hours}"></td>
      <td><select data-k="grade" aria-label="${t.grade}">${gradeOpts(r.grade)}</select></td>
      <td><button type="button" class="btn-x" data-del="${i}" aria-label="${t.remove}">×</button></td></tr>`).join("");
    $("curGpa").value = state.cur; $("curHrs").value = state.hrs; $("target").value = state.target;
    renderGpa();
  }
  function renderGpa() {
    const t = T[lang], sem = MathTools.semester(state.rows);
    const cum = MathTools.cumulative(state.cur, state.hrs, sem);
    const totHrs = (Number(state.hrs) || 0) + sem.hours;
    const cls = MathTools.classify(cum), hon = MathTools.honours(cum);
    let need = "";
    if (state.target !== "" && sem.hours) {
      const r = MathTools.required(state.cur, state.hrs, sem.hours, state.target), tg = fmt(Number(state.target));
      need = r > 4 ? `<p class="callout warn">${t.needImpossible(tg)}</p>` : r <= 1 ? `<p class="callout">${t.needDone(tg)}</p>` : `<p class="callout">${t.need(fmt(r), tg)}</p>`;
    }
    $("gpaOut").innerHTML = !sem.hours ? `<h3>${t.semGpa}</h3><p class="callout">${t.emptyGpa}</p>` :
      `<div class="res"><div><b>${fmt(sem.gpa)}</b><span>${t.semGpa}</span></div><div><b>${fmt(cum)}</b><span>${t.newGpa}</span></div>
        <div><b>${sem.hours}</b><span>${t.semHrs}</span></div><div><b>${totHrs}</b><span>${t.totHrs}</span></div></div>
      <dl class="kv"><dt>${t.standing}</dt><dd>${esc(cls ? cls[lang] : "—")}</dd></dl>
      <p class="callout">${t.hon[hon || 0]}. ${t.honNote}</p>${need}
      ${cum != null && cum < 1 ? `<p class="callout warn">${t.warnNote}</p>` : ""}` +
      `<details class="scale"><summary>${t.scaleTitle}</summary><table><thead><tr><th>${t.grade}</th><th>${t.pct}</th><th>${t.weightL}</th></tr></thead><tbody>` +
      MathTools.GRADES.map(g => `<tr><td>${lang === "ar" ? g.ar : g.g}</td><td class="num">${g.min === 0 ? "< 60" : g.min + "+"}</td><td class="num">${g.w.toFixed(2)}</td></tr>`).join("") +
      `</tbody></table></details><p class="callout">${t.repeatNote}</p>`;
  }
  $("gRows").addEventListener("input", e => {
    const tr = e.target.closest("tr"), k = e.target.dataset.k; if (!tr || !k) return;
    const r = state.rows[Number(tr.dataset.i)];
    r[k] = k === "hours" ? e.target.value : e.target.value;
    if (k === "name") { const c = data.courses.find(x => x.ar === r.name || x.en === r.name); if (c) { r.hours = c.hours; tr.querySelector('[data-k="hours"]').value = c.hours; } }
    save(); renderGpa();
  });
  $("gRows").addEventListener("click", e => {
    const i = e.target.dataset?.del; if (i == null) return;
    state.rows.splice(Number(i), 1); save(); renderRows();
  });
  for (const id of ["curGpa", "curHrs", "target"]) $(id).addEventListener("input", e => {
    state[{ curGpa: "cur", curHrs: "hrs", target: "target" }[id]] = e.target.value; save(); renderGpa();
  });
  $("addRow").addEventListener("click", () => { state.rows.push({ name: "", hours: 3, grade: "A" }); save(); renderRows(); });
  $("fromPath").addEventListener("click", () => {
    const sug = MathTools.suggest(data.courses, state.done, Math.min(Math.max(Number(state.load) || 18, 12), 24)).courses;
    if (!sug.length) { selectTab("path"); return; }
    state.rows = sug.map(c => ({ name: cname(c), hours: c.hours, grade: "A" }));
    const doneHrs = data.courses.filter(c => state.done.includes(c.code)).reduce((s, c) => s + c.hours, 0);
    if (state.hrs === "" && doneHrs) state.hrs = String(doneHrs);
    save(); renderRows();
  });

  function selectTab(id) {
    document.querySelectorAll("[data-tab]").forEach(x => x.setAttribute("aria-selected", x.dataset.tab === id));
    document.querySelectorAll(".panel").forEach(p => { p.hidden = p.id !== id; });
  }

  function applyLang() {
    const t = T[lang];
    document.documentElement.lang = lang;
    document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";
    document.querySelectorAll("[data-i18n]").forEach(el => { el.textContent = t[el.dataset.i18n]; });
    document.querySelectorAll("[data-i18n-ph]").forEach(el => { el.placeholder = t[el.dataset.i18nPh]; });
    document.title = lang === "ar" ? "مساعد قسم الرياضيات والإحصاء — جامعة الطائف" : "Mathematics & Statistics Department Assistant — Taif University";
    $("lang").textContent = lang === "ar" ? "English" : "العربية";
    $("chips").innerHTML = t.chips.map(q => `<button type="button">${esc(q)}</button>`).join("");
    topics();
    if (data) { renderStats(); renderPlan(); renderDept(); renderPath(); renderRows(); if (lastQ) ask(lastQ); }
  }

  $("form").addEventListener("submit", e => { e.preventDefault(); ask($("q").value); });
  $("chips").addEventListener("click", e => { const b = e.target.closest("button"); if (b) { $("q").value = b.textContent; ask(b.textContent); } });
  $("topics").addEventListener("click", e => { const b = e.target.closest(".topic"); if (b) { $("q").value = b.dataset.q; ask(b.dataset.q); } });
  $("lang").addEventListener("click", () => { lang = lang === "ar" ? "en" : "ar"; try { localStorage.setItem("lang", lang); } catch (e) { /* ignore */ } applyLang(); });
  $("filter").addEventListener("input", renderPlan);
  $("deptFilter").addEventListener("input", renderDept);
  document.querySelectorAll("[data-tab]").forEach(b => b.addEventListener("click", () => {
    selectTab(b.dataset.tab);
    const nav = document.querySelector(".tabs");
    if (nav.getBoundingClientRect().top > 0) nav.scrollIntoView({ block: "start" });
  }));

  applyLang();
  fetch("data/index.json").then(r => r.json()).then(j => {
    data = j; index = MathSearch.buildIndex(j.docs); renderStats(); renderPlan(); renderDept(); renderPath(); renderRows();
    const q = new URLSearchParams(location.search).get("q");
    if (q) { $("q").value = q; ask(q); }
  });
}
