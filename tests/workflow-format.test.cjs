const {test} = require('node:test');
const assert = require('node:assert/strict');
const {validate, compile} = require('../docs/workflow-format.js');
const flow = require('./fixtures/workflow-v1/landing.json');
const skills = new Set(require('../docs/skills.min.json').map(s=>s.id));
const targets = require('../docs/catalog.js').agents.map(([id])=>id);

test('v1 is portable and free text is never compiled as a CLI argument', () => {
  const result = compile(flow, '<img src=x> $(touch bad)', skills, targets);
  assert.equal(result.command,'./vas install html-wireframe frontend-design web-design-guidelines --target codex --mode link');
  assert.ok(result.prompt.includes('$(touch bad)'));
  assert.deepEqual(validate(JSON.parse(JSON.stringify(flow)),skills,targets),flow);
  for (const id of skills) assert.doesNotThrow(()=>validate({...flow,steps:[{skill:id,task:'Test'}]},skills,targets));
});
test('block unknown skills, extra executable fields, malformed and oversized plans', () => {
  for (const patch of [require('./fixtures/workflow-v1/invalid.json'),{steps:[]},{version:2},{target:'codex;id'},{language:'xx'},
    {command:'evil'},{steps:[{skill:'fabricated-id',task:'n'}]},{steps:[...flow.steps,...flow.steps]},
    {steps:[{skill:'pdf',task:'x'.repeat(1201)}]}]) assert.throws(()=>validate({...flow,...patch},skills,targets));
});
