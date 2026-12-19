const test = require('node:test');
const assert = require('node:assert/strict');
const { match, workflows, plan } = require('../docs/workflows.js');
test('match specific intents before generic words in English and Vietnamese', () => {
  for (const [input, expected] of [
    ['Tôi muốn tạo video giải thích định lý Pythagoras', 'manim'],
    ['video giai thich toan hoc theo 3Blue1Brown', 'manim'],
    ['cut three travel videos', 'video-creator'], ['Dựng video Đà Lạt','video-creator'],
    ['Build a product website','frontend'], ['Làm website portfolio cá nhân','portfolio'],
    ['Phân tích SEO cho website','seo'], ['Thiết kế dashboard doanh thu','dashboard'],
    ['slide thuyết trình','presentation'], ['animate my logo','motion-graphics'],
    ['Vẽ biểu đồ dữ liệu','data-visualization'], ['Design App Store screenshots','app-screenshot']
  ]) assert.equal(match(input), expected, input);
  for (const input of [' ', 'docker', 'notebook', 'website và video', 'làm gì đó']) assert.equal(match(input), null, input);
});
test('every recipe uses three steps, the actual user request and safe canonical CLI arguments', () => {
  assert.equal(Object.keys(workflows).length,10);
  for(const id of Object.keys(workflows)) {
    for (const lang of ['vi','en']) {
      const result=plan(id,'<img onerror=alert(1)> $HOME','codex',lang);
      assert.equal(result.steps.length,3);
      assert.ok(result.prompt.includes('$HOME'));
      assert.match(result.command,/^\.\/vas install [a-z0-9-]+ [a-z0-9-]+ [a-z0-9-]+ --target codex --mode link$/);
      for(const step of result.steps) assert.ok(result.prompt.includes(step.id) && step.text.length>12);
    }
  }
});

test('workflow skill IDs and order match the published Arena setup for Remix', () => {
  const { checks } = require('../data/arena-setup.json');
  const recipes = Object.fromEntries(checks.map(check => [check.workflow, check.linked]));
  assert.deepEqual(Object.keys(workflows).sort(), Object.keys(recipes).sort());
  for (const [id, expected] of Object.entries(recipes)) {
    assert.deepEqual(plan(id, '', 'claude', 'vi').steps.map(step => step.id), expected);
  }
  assert.throws(() => plan('seo', '', 'codex; echo hi', 'en'));
  assert.throws(() => plan('__proto__', '', 'codex', 'vi'));
});
