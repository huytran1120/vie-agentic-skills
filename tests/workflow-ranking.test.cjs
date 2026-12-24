const test = require('node:test');
const assert = require('node:assert/strict');
const skills = require('../docs/skills.min.json');
const catalog = require('../docs/catalog.js');
const templates = require('../docs/workflows.js');
const packs = require('../docs/packs.json');
const {create} = require('../docs/workflow-ranking.js');
const engine = create(skills,catalog,templates,packs);
const ids = query => engine.suggest(query).steps.map(s => s.id);

test('intents preserve specialist templates and compose new goals', () => {
  assert.equal(engine.suggest('video toán học').template,'manim');
  assert.equal(engine.suggest('Cắt video du lịch').template,'video-creator');
  assert.equal(engine.suggest('SEO cho website').template,'seo');
  const site = engine.suggest('Xây website Next.js bán hàng, tích hợp Stripe rồi kiểm tra SEO');
  assert.ok(!site.template);
  for (const id of ['frontend-design','nextjs-best-practices','stripe-integration','seo'])
    assert.ok(site.steps.some(s => s.id===id && s.reason), id);
  assert.ok(ids('xây website rồi kiểm tra SEO').includes('frontend-design'));
  assert.deepEqual(ids('website và video'),[]);
  assert.deepEqual(ids('unknown project private-brief-739'),[]);
  assert.deepEqual(ids('tóm tắt video'),['watch']);
  assert.ok(engine.suggest('Tạo website bán hàng và tích hợp thanh toán').needsPayment);
});
test('arbitrary catalog IDs, ambiguous matches, duplicate goals and limits', () => {
  assert.deepEqual(ids('agent-squad/alex'),['agent-squad/alex']);
  assert.deepEqual(ids('docker-expert, docker-expert'),['docker-expert']);
  assert.deepEqual(ids('zzzzz'),[]);
  const custom = create([{id:'abc-one',tags:['foobarbaz']},{id:'abc-two',tags:['foobarbaz']}],catalog,templates,[]);
  assert.deepEqual(custom.suggest('foobarbaz').steps,[]);
  assert.equal(custom.search('foobarbaz').length,2);
  assert.deepEqual(custom.suggest('manim').steps,[]);
  for (const item of engine.search('terraform')) assert.ok(skills.some(s=>s.id===item.id));
});
test('keep the store brief actionable while clarifying payment and competing providers', () => {
  const result=engine.suggest('Làm trang bán cà phê bằng Next.js, cho khách thanh toán và kiểm tra SEO');
  assert.deepEqual(result.steps.map(s => s.id),['frontend-design','nextjs-best-practices','seo']);
  assert.ok(result.needsPayment);
  assert.deepEqual(ids('Website with React and Tailwind, then test with Playwright'),
    ['frontend-design','react-best-practices','tailwind-design-system','playwright']);
  assert.deepEqual(ids('my-brand/site'),[]);
  assert.deepEqual(ids('website không dùng Stripe'),['frontend-design']);
  assert.ok(engine.search('tóm tắt video')[0].id==='watch');
  assert.deepEqual(ids('triển khai Docker và CI/CD'),['docker-expert','github-actions']);
});
test('partial and long briefs are marked for review rather than silently truncated', () => {
  assert.ok(engine.suggest('Tạo website rồi xyznotatask').unresolved);
  assert.equal(engine.suggest('SEO cho website').unresolved,false);
  assert.ok(engine.suggest('website, '.repeat(18)).unresolved);
  assert.deepEqual(ids('docker-expert và code-review'),['docker-expert','code-review']);
});

test('product briefs compose domain tasks in Vietnamese and English', () => {
  for (const row of require('./fixtures/product-briefs.json')) {
    for (const brief of [row.vi, row.en]) {
      const plan = engine.suggest(brief);
      assert.deepEqual(plan.steps.map(step => step.id), row.skills, brief);
      assert.equal(plan.unresolved, false, brief);
    }
  }
  assert.ok(!ids('Tạo bảng tính quản lý thu chi trên Excel').includes('frontend-design'));
  assert.ok(!ids('Tạo ứng dụng quản lý thu chi, không cần xuất Excel').includes('xlsx'));
  assert.ok(!ids('Dựng video quán cà phê').includes('html-wireframe'));
  assert.ok(ids('Build a coffee shop website with Stripe').includes('stripe-integration'));
});
