const { test } = require('node:test');
const assert = require('node:assert/strict');
const { parseCard, compare } = require('../docs/arena.js');

function fixture() {
  const run = () => ({model:'test', proof:'observed', ratings:['1','0','1','1']});
  return {schema:'vas-arena-v1', version:'v1', runs:{claude:run(), codex:run(), antigravity:run()}};
}

test('Incomplete comparisons have no winner, even with two complete runs', () => {
  for (const change of [{model:' '}, {proof:''}, {ratings:['1','1','1','']}]) {
    const card = fixture();
    Object.assign(card.runs.codex, change);
    assert.deepEqual(compare(card), {scores:[3,null,3], complete:2, leaders:[]});
  }
});
test('Preserve zero scores, ties and single winners on round trip', () => {
  const card = fixture();
  card.runs.codex.ratings.fill('0');
  assert.deepEqual(compare(parseCard(JSON.stringify(card),'v1')),
    {scores:[3,0,3], complete:3, leaders:['claude','antigravity']});
  card.runs.antigravity.ratings.fill('1');
  assert.deepEqual(compare(card).leaders,['antigravity']);
});
test('Reject stale cards, missing agents, bad ratings and oversized fields', () => {
  const card = fixture();
  assert.throws(() => parseCard(JSON.stringify(card),'v2'));
  for (const change of [{model:0},{proof:'x'.repeat(1201)},{ratings:['1','0']},{ratings:['0','0','0','2']}]) {
    card.runs.claude = {...fixture().runs.claude,...change};
    assert.throws(() => parseCard(JSON.stringify(card),'v1'));
  }
  delete card.runs.claude;
  assert.throws(() => parseCard(JSON.stringify(card),'v1'));
});
