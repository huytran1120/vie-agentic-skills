const test = require('node:test');
const assert = require('node:assert/strict');
const studio = require('../docs/studio/store.js');
const flow = {schema:'vas-workflow', version:1, title:'Manim', language:'vi', target:'codex',
  steps:[{skill:'manim',task:'Render a scene'}]};
const catalog = new Set(['manim']);
const create = () => studio.create(flow, 'test-id', catalog);

test('agent handoff preserves steps and progress and includes only selected context', () => {
  const project = create();
  project.progress[0] = {done:true, note:'Checked the draft', result:'scene.mp4'};
  project.flow.target = 'claude';
  const out = studio.handoff(project, ['Use Vietnamese captions'], catalog);
  assert.match(out.command, /--target claude/);
  assert.match(out.prompt, /Use Vietnamese captions/);
  assert.match(out.prompt, /Checked the draft/);
  assert.deepEqual(project.flow.steps, flow.steps);
});
test('backup round trip preserves progress and rejects malformed files', () => {
  const project = create();
  const backup = studio.backup(project);
  assert.deepEqual(studio.importBackup(backup, 'test-id', catalog), project);
  assert.throws(() => studio.importBackup(backup.replace('"done":false','"done":"true"'), 'test-id', catalog));
  assert.throws(() => studio.importBackup('{', 'test-id', catalog));
});
test('Memory bundle requires explicit rule selection and hides disabled rules', () => {
  const file = JSON.stringify({schema:'vas-context',version:1,rules:[
    {id:'a',source:'review',text:'Keep',active:true,expires:null},
    {id:'b',source:'review',text:'Skip',active:false,expires:null},
    {id:'c',source:'review',text:'Expired',active:true,expires:'2000-01-01'},
  ]});
  assert.deepEqual(studio.readMemory(file).map(r=>r.text), ['Keep']);
  assert.throws(() => studio.readMemory('{"rules":[]}'));
});
