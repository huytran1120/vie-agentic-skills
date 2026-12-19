const test = require('node:test');
const assert = require('node:assert/strict');
const { stacks, match, shared, changes } = require('../docs/discovery.js');
const ids = new Set(require('../docs/skills.min.json').map(s => s.id));

test('each stack contributes a real skill in all 15 combinations', () => {
  for (let mask = 1; mask < 16; mask++) {
    const keys = Object.keys(stacks).filter((_, i) => mask & (1 << i));
    const results = match(keys);
    assert.equal(new Set(results).size, 5);
    assert.ok(results.every(id => ids.has(id)));
    for (const k of keys) assert.ok(results.includes(stacks[k][0]));
  }
});
test('shared collections only accept known IDs and preserve ordering', () => {
  assert.deepEqual(shared('#collection=watch,unknown,%ZZ,watch,frontend-design', ids), ['watch', 'frontend-design']);
  assert.deepEqual(shared('#catalog', ids), []);
});
test('a first visit establishes a baseline, subsequent visits distinguish updates', () => {
  const current = {a:'1', b:'2', c:'3'};
  assert.deepEqual(changes(null, current), []);
  assert.deepEqual(changes({a:'1',b:'1'}, current), [['b', 'changed'], ['c', 'new']]);
});
