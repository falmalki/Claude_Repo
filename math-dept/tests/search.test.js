// node --test tests/*.test.js   (يتطلب تشغيل scripts/build_index.py أولًا)
const test = require("node:test");
const assert = require("node:assert");
const path = require("node:path");
const S = require("../site/search.js");
const data = require("../site/data/index.json");
const golden = require("./golden.json");

const index = S.buildIndex(data.docs);

test("arabic normalisation", () => {
  assert.strictEqual(S.normalize("إحصاءٌ"), "احصاء");
  assert.deepStrictEqual(S.tokenize("الرياضيات"), S.tokenize("رياضيات"));
  assert.deepStrictEqual(S.tokenize("٢٠٢٢١٠٤"), ["2022104"]);
});

for (const g of golden) {
  test(`golden: ${g.q}`, () => {
    const a = S.answer(index, g.q);
    if (g.expect === null) {
      assert.strictEqual(a.ok, false, `should refuse, got ${a.top && a.top.doc.id}`);
    } else {
      assert.ok(a.ok, `refused: ${JSON.stringify(a.hits.slice(0, 2).map(h => [h.doc.id, h.score.toFixed(2), h.coverage]))}`);
      const ok = [].concat(g.expect);
      assert.ok(ok.includes(a.top.doc.id),
        `top 3: ${a.hits.slice(0, 3).map(h => h.doc.id + ":" + h.score.toFixed(2)).join(", ")}`);
      assert.match(a.top.doc.source, /^https:\/\/(www\.)?tu\.edu\.sa\//, "answer must cite an official source");
    }
  });
}
