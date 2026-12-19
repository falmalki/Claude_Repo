// محرك البحث: BM25 مع تطبيع للعربية، يعمل داخل المتصفح وفي Node للاختبارات.
// Search engine: BM25 with Arabic normalisation. Runs in the browser and in Node (tests).
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.MathSearch = factory();
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  const STOP = new Set((
    // Arabic question words / particles
    "ما ماهو ماهي هو هي ماذا كم متى هل من في عن على الى إلى او أو و ثم لماذا كيف اين أين اي أي اريد أريد " +
    "هذا هذه ذلك تلك التي الذي الذين مع عند لدى كل بعض ان أن إن لا نعم يا لو قد " +
    "عدد اعرف أعرف ابغى ابي ممكن معرفه معرفة اعطني أعطني " +
    // English
    "what is are the a an of for to in on at by and or which who whom how when where does do did " +
    "i me my you your can could please tell about with from this that it its"
  ).split(/\s+/).map(normalize));

  function normalize(s) {
    return String(s)
      .replace(/[\u064B-\u065F\u0670\u0640]/g, "")      // تشكيل وتطويل
      .replace(/[إأآٱ]/g, "ا")
      .replace(/ى/g, "ي")
      .replace(/ة/g, "ه")
      .replace(/ؤ/g, "و").replace(/ئ/g, "ي")
      .replace(/[٠-٩]/g, d => String(d.charCodeAt(0) - 0x0660))
      .toLowerCase();
  }

  function stem(t) {
    if (/^[0-9-]+$/.test(t) || /^[a-z]/.test(t)) {
      if (t.length > 4 && t.endsWith("s")) t = t.slice(0, -1);
      return t;
    }
    for (const p of ["وال", "بال", "كال", "فال", "لل", "ال"]) {
      if (t.startsWith(p) && t.length - p.length >= 3) { t = t.slice(p.length); break; }
    }
    if (t.length > 4 && t.startsWith("و")) t = t.slice(1);
    // مصدر على وزن افتعال/انفعال/استفعال → الفعل: اعتذار ← اعتذر، انسحاب ← انسحب
    if (t.length >= 6 && t[0] === "ا" && t[t.length - 2] === "ا") t = t.slice(0, -2) + t[t.length - 1];
    for (const suf of ["ات", "ين", "ون", "ه"]) {
      if (t.endsWith(suf) && t.length - suf.length >= 3) { t = t.slice(0, -suf.length); break; }
    }
    return t;
  }

  function tokenize(text) {
    const toks = normalize(text).match(/[0-9]+(?:-[0-9]+)?|[a-z]+|[\u0621-\u064A]+/g) || [];
    const out = [];
    for (const t of toks) {
      if (STOP.has(t) || (t.length < 2 && !/^[0-9]$/.test(t))) continue;
      out.push(stem(t));
      // رمز مقرر مثل 2022104-4 يُفهرس كاملًا وبدون الساعات
      if (/^[0-9]+-[0-9]+$/.test(t)) out.push(t.split("-")[0]);
    }
    return out;
  }

  function buildIndex(docs, k1 = 1.4, b = 0.75) {
    const tf = [], df = new Map();
    let total = 0;
    for (const d of docs) {
      // العنوان يُكرر ثلاث مرات لزيادة وزنه
      const toks = tokenize(d.title + " " + d.title + " " + d.title + " " + (d.keywords || "") + " " + d.text);
      const counts = new Map();
      for (const t of toks) counts.set(t, (counts.get(t) || 0) + 1);
      for (const t of counts.keys()) df.set(t, (df.get(t) || 0) + 1);
      tf.push({ counts, len: toks.length });
      total += toks.length;
    }
    return { docs, tf, df, avg: total / Math.max(docs.length, 1), k1, b, N: docs.length };
  }

  function idf(index, t) {
    const n = index.df.get(t) || 0;
    return Math.log(1 + (index.N - n + 0.5) / (n + 0.5));
  }

  function search(index, query, k = 5) {
    const q = [...new Set(tokenize(query))];
    if (!q.length) return [];
    const res = [];
    index.tf.forEach((d, i) => {
      let score = 0, hits = 0;
      for (const t of q) {
        const f = d.counts.get(t);
        if (!f) continue;
        hits++;
        score += idf(index, t) * (f * (index.k1 + 1)) /
          (f + index.k1 * (1 - index.b + index.b * d.len / index.avg));
      }
      // نكافئ المستند الذي يغطي كلمات السؤال كلها، لا كلمة واحدة متكررة
      const coverage = hits / q.length;
      if (score > 0) res.push({ doc: index.docs[i], score: score * (0.5 + 0.5 * coverage), coverage });
    });
    res.sort((a, b) => b.score - a.score);
    return res.slice(0, k);
  }

  // يرفض الإجابة إذا لم يجد مصدرًا كافيًا. Refuses when no source covers the question well enough.
  function answer(index, query, opts = {}) {
    const minCoverage = opts.minCoverage ?? 0.5;
    const minScore = opts.minScore ?? 2.0;
    const hits = search(index, query, 5);
    const top = hits[0];
    if (!top || top.coverage < minCoverage || top.score < minScore) {
      return { ok: false, hits };
    }
    const related = hits.slice(1).filter(h => h.score >= top.score * 0.6).slice(0, 2);
    return { ok: true, top, related, hits };
  }

  return { normalize, tokenize, buildIndex, search, answer };
});
