(function () {
  "use strict";
  const T = {
    ar: {
      title: "مساعد قسم الرياضيات والإحصاء",
      subtitle: "مساعد غير رسمي لطلاب كلية العلوم بجامعة الطائف · إجابات من المصادر الرسمية مع رابط كل مصدر",
      tabAsk: "اسأل", tabPlan: "الخطة الدراسية", tabDept: "أعضاء هيئة التدريس واللجان", send: "اسأل",
      deptFilter: "ابحث باسم عضو أو لجنة",
      deptNote: m => `من ملف اللجان الأكاديمية للقسم (${m.year}) · رئيس القسم ${m.head} · آخر مراجعة ${m.checked} · صفحة «منسوبو القسم» الرسمية فارغة، لذلك لا تتوفر الرتب والتخصصات بعد · `,
      faculty: "أعضاء هيئة التدريس", committees: "اللجان", male: "شطر الطلاب", female: "شطر الطالبات",
      chair: "الرئيس", vice: "نائبة الرئيس", coord: "المنسق", members: "الأعضاء", tasks: "المهام",
      placeholder: "اكتب سؤالك… مثال: ما المتطلب السابق لنظرية الحلقات؟",
      filter: "تصفية المقررات بالاسم أو الرمز",
      disclaimer: "هذا المساعد مشروع مجاني غير رسمي. المعلومات منقولة من موقع جامعة الطائف مع تاريخ آخر مراجعة؛ ارجع دائمًا إلى المصدر الرسمي قبل أي قرار أكاديمي.",
      source: "المصدر", checked: "آخر مراجعة", draft: "يحتاج تحقق", related: "قد يفيدك أيضًا",
      refuse: "لم أجد هذه المعلومة في المصادر المتاحة لدي، لذلك لن أخمّن الإجابة. جرّب صياغة أخرى أو راجع موقع القسم:",
      deptSite: "موقع قسم الرياضيات والإحصاء",
      code: "الرمز", course: "المقرر", hours: "الساعات", prereq: "المتطلب السابق", syllabus: "التوصيف", open: "فتح",
      level: n => n === 11 ? "المقررات الاختيارية والمستوى الأخير (يحتاج تحقق)" : `المستوى ${n}`,
      planNote: (p) => `${p.title_ar} · المجموع ${p.total_hours} ساعة · آخر مراجعة ${p.checked} · `,
      examples: ["ما المتطلب السابق لنظرية الحلقات؟", "كم ساعات خطة البكالوريوس؟", "كم نسبة الحضور المطلوبة؟", "مرتبة الشرف الأولى", "من رئيس لجنة الإرشاد الأكاديمي؟", "توصيف مقرر التحليل العددي"],
    },
    en: {
      title: "Math & Statistics Department Assistant",
      subtitle: "Unofficial helper for Taif University College of Science students · answers from official sources, each with its link",
      tabAsk: "Ask", tabPlan: "Study plan", tabDept: "Faculty & committees", send: "Ask",
      deptFilter: "Search by member or committee name",
      deptNote: m => `From the department's academic committees file (${m.year}) · head of department ${m.head} · last checked ${m.checked} · the official staff page is empty, so ranks and specialties are not available yet · `,
      faculty: "Faculty members", committees: "Committees", male: "Male section", female: "Female section",
      chair: "Chair", vice: "Vice chair", coord: "Coordinator", members: "Members", tasks: "Tasks",
      placeholder: "Ask a question… e.g. What is the prerequisite of Complex Analysis?",
      filter: "Filter courses by name or code",
      disclaimer: "A free, unofficial assistant. Information is copied from Taif University's website with a last-checked date; always confirm with the official source before any academic decision.",
      source: "Source", checked: "Last checked", draft: "Needs verification", related: "Also relevant",
      refuse: "I could not find this in my sources, so I won't guess. Try rephrasing, or check the department site:",
      deptSite: "Department of Mathematics and Statistics website",
      code: "Code", course: "Course", hours: "Hours", prereq: "Prerequisite", syllabus: "Syllabus", open: "Open",
      level: n => n === 11 ? "Electives and final level (needs verification)" : `Level ${n}`,
      planNote: (p) => `${p.title_en} · ${p.total_hours} credit hours · last checked ${p.checked} · `,
      examples: ["What is the prerequisite of Complex Analysis?", "Total credit hours of the plan", "Linear Algebra credit hours", "Department vision", "Applied mathematics master courses"],
    },
  };
  const DEPT = "https://tu.edu.sa/Ar/قسم-الرياضيات-والاحصاء/247/Pages/21979/كلمة-رئيس-القسم";
  let lang = "ar";
  try { lang = localStorage.getItem("lang") || "ar"; } catch (e) { /* storage unavailable */ }
  let data = null, index = null;
  const $ = id => document.getElementById(id);

  const esc = s => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const linkify = s => esc(s)
    .replace(/https:\/\/[^\s<]+/g, u => `<a href="${u}" target="_blank" rel="noopener">${u.includes("/Attachments/") ? "PDF ↗" : u}</a>`)
    .replace(/\b\d{6,7}-\d\b/g, c => `<bdi dir="ltr">${c}</bdi>`);
  // كل سطر باتجاهه الخاص حتى لا تنقلب الأسطر الإنجليزية داخل الصفحة العربية
  const lines = s => s.split("\n").map(l => `<div dir="auto">${linkify(l)}</div>`).join("");

  function applyLang() {
    const t = T[lang];
    document.documentElement.lang = lang;
    document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";
    document.querySelectorAll("[data-i18n]").forEach(el => { el.textContent = t[el.dataset.i18n]; });
    document.querySelectorAll("[data-i18n-ph]").forEach(el => { el.placeholder = t[el.dataset.i18nPh]; });
    document.title = t.title;
    $("lang").textContent = lang === "ar" ? "English" : "العربية";
    $("chips").innerHTML = t.examples.map(q => `<button type="button">${esc(q)}</button>`).join("");
    if (data) { renderPlan(); renderDept(); }
  }

  function card(hit, main) {
    const t = T[lang], d = hit.doc;
    return `<article class="card">
      <h2 dir="auto">${esc(d.title).replace(/\b\d{6,7}-\d\b/g, c => `<bdi dir="ltr">${c}</bdi>`)} ${d.status === "draft" ? `<span class="badge">${t.draft}</span>` : ""}</h2>
      ${main ? `<div class="body">${lines(d.text)}</div>` : ""}
      <div class="meta"><span>${t.source}: <a href="${esc(d.source)}" target="_blank" rel="noopener">${d.source.includes("/Attachments/") ? "PDF ↗" : "tu.edu.sa ↗"}</a></span>
      <span>${t.checked}: ${esc(d.checked)}</span></div></article>`;
  }

  function ask(q) {
    if (!index || !q.trim()) return;
    const t = T[lang], a = MathSearch.answer(index, q);
    if (!a.ok) {
      $("result").innerHTML = `<article class="card refuse"><div class="body">${t.refuse} <a href="${DEPT}" target="_blank" rel="noopener">${t.deptSite} ↗</a></div></article>`;
      return;
    }
    $("result").innerHTML = card(a.top, true) +
      (a.related.length ? `<div class="related"><h3>${t.related}</h3>${a.related.map(h => card(h, true)).join("")}</div>` : "");
  }

  function renderPlan() {
    const t = T[lang], f = MathSearch.normalize($("filter").value.trim());
    const byCode = Object.fromEntries(data.courses.map(c => [c.code, c]));
    const name = c => lang === "ar" ? c.ar : c.en;
    $("planNote").innerHTML = esc(t.planNote(data.plan)) + `<a href="${esc(data.plan.source)}" target="_blank" rel="noopener">PDF ↗</a>`;
    const levels = [...new Set(data.courses.map(c => c.level))].sort((a, b) => a - b);
    $("planBody").innerHTML = levels.map(l => {
      const rows = data.courses.filter(c => c.level === l &&
        (!f || MathSearch.normalize(c.ar + " " + c.en + " " + c.code).includes(f)));
      if (!rows.length) return "";
      return `<h3 class="level">${esc(t.level(l))}</h3><table><thead><tr><th>${t.code}</th><th>${t.course}</th><th>${t.hours}</th><th>${t.prereq}</th><th>${t.syllabus}</th></tr></thead><tbody>` +
        rows.map(c => `<tr><td><code dir="ltr">${esc(c.code)}</code></td><td>${esc(name(c))}</td><td>${c.hours}</td>
          <td>${c.prereq.map(p => esc(byCode[p] ? name(byCode[p]) : p)).join("<br>") || "—"}</td>
          <td>${c.syllabus ? `<a href="${esc(c.syllabus)}" target="_blank" rel="noopener">${t.open} ↗</a>` : "—"}</td></tr>`).join("") +
        `</tbody></table>`;
    }).join("");
  }

  function renderDept() {
    const t = T[lang], d = data.dept, f = MathSearch.normalize($("deptFilter").value.trim());
    const hit = s => !f || MathSearch.normalize(s).includes(f);
    $("deptNote").innerHTML = esc(t.deptNote(d.meta)) + `<a href="${esc(d.meta.source)}" target="_blank" rel="noopener">PDF ↗</a>`;
    const people = sec => d.people.filter(p => p.section === sec && hit(p.name + " " + p.roles.join(" ")));
    const list = sec => `<h3 class="level">${t[sec]} (${people(sec).length})</h3><div class="people">` +
      people(sec).map(p => `<details><summary>${esc(p.name)}</summary><ul>${p.roles.map(r => `<li>${esc(r)}</li>`).join("")}</ul></details>`).join("") + `</div>`;
    const comms = d.committees.filter(c => hit(c.name + " " + c.chair + " " + c.vice + " " + JSON.stringify(c.members || {}) + JSON.stringify(c.coordinator || {})));
    const coord = c => Object.values(c.coordinator || {}).join("، ") || "—";
    const mem = c => [...((c.members || {}).male || []), ...((c.members || {}).female || [])].join("، ") || "—";
    $("deptBody").innerHTML = `<h2 class="section">${t.faculty}</h2>` + list("male") + list("female") +
      `<h2 class="section">${t.committees} (${comms.length})</h2>` +
      comms.map(c => `<article class="card"><h2>${esc(c.name)}</h2><div class="body">
        <div><b>${t.chair}:</b> ${esc(c.chair)} · <b>${t.vice}:</b> ${esc(c.vice)} · <b>${t.coord}:</b> ${esc(coord(c))}</div>
        <div><b>${t.members}:</b> ${esc(mem(c))}</div><div><b>${t.tasks}:</b> ${esc(c.tasks)}</div>
        ${c.note ? `<div><span class="badge">${t.draft}</span> ${esc(c.note)}</div>` : ""}</div></article>`).join("");
  }

  $("form").addEventListener("submit", e => { e.preventDefault(); ask($("q").value); });
  $("chips").addEventListener("click", e => { if (e.target.tagName === "BUTTON") { $("q").value = e.target.textContent; ask(e.target.textContent); } });
  $("lang").addEventListener("click", () => { lang = lang === "ar" ? "en" : "ar"; try { localStorage.setItem("lang", lang); } catch (e) { /* ignore */ } applyLang(); });
  $("filter").addEventListener("input", renderPlan);
  $("deptFilter").addEventListener("input", renderDept);
  document.querySelectorAll("[data-tab]").forEach(b => b.addEventListener("click", () => {
    document.querySelectorAll("[data-tab]").forEach(x => x.setAttribute("aria-selected", x === b));
    document.querySelectorAll(".panel").forEach(p => { p.hidden = p.id !== b.dataset.tab; });
  }));

  applyLang();
  fetch("data/index.json").then(r => r.json()).then(j => {
    data = j; index = MathSearch.buildIndex(j.docs); renderPlan(); renderDept();
    const q = new URLSearchParams(location.search).get("q");
    if (q) { $("q").value = q; ask(q); }
  });
})();
