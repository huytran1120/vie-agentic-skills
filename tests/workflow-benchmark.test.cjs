const test = require('node:test');
const assert = require('node:assert/strict');
const rows = require('./fixtures/workflow-intents.json');
const { passes, baseline } = require('../scripts/benchmark_workflows.cjs');

test('pre-labelled workflow evaluation set is balanced and uses real IDs', () => {
  const ids = new Set(require('../docs/skills.min.json').map(s => s.id));
  assert.equal(new Set(rows.map(r => r.query)).size, 100);
  for (const [lang, count] of Object.entries({vi:30, ascii:20, en:30, unclear:20})) {
    const group = rows.filter(r => r.lang === lang);
    assert.equal(group.length, count);
    assert.equal(group.filter(r=>r.split==='holdout').length, count/5);
    for (const r of group) {
      assert.equal(r.clarify, lang==='unclear');
      assert.equal(r.clarify, !r.required.length);
      for (const id of r.required.flat().concat(r.exclude)) assert.ok(ids.has(id), id);
    }
  }
});
test('missing, duplicate or forbidden steps do not get credit', () => {
  const row = { required:[['manim'],['html']], exclude:['seo'] };
  assert.ok(!passes(row,[['manim','html']]));
  assert.ok(!passes(row,[['manim'],['html'],['seo']]));
  assert.ok(passes(row,[['pdf','manim'],['html']]));
  assert.deepEqual(baseline('website và video'), []);
});
