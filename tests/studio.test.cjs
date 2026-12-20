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

const verify = require('../docs/studio/verification.js');
const rubric = {criteria:['Render','Duration','Projection','Height'].map(x=>[x,x])};
test('legacy backups work and review follows a saved project, not the current agent', () => {
  const project = create();
  assert.equal(studio.importBackup(studio.backup(project),'old',catalog).review,undefined);
  project.review = verify.empty();
  project.review[0].state='pass';
  project.review[1]={state:'fail',note:'12s > 8s'};
  const restored=studio.importBackup(studio.backup(project),'new',catalog);
  restored.flow.target='claude';
  const output=studio.handoff(restored,['Session only'],catalog,rubric);
  assert.match(output.prompt,/claude/);
  assert.match(output.prompt,/12s > 8s/);
  assert.match(output.prompt,/Giữ nguyên các mục đã đạt/);
  assert.match(output.prompt,/Cần xác minh/);
  assert.doesNotMatch(studio.backup(restored),/Session only/);
  assert.deepEqual(project.review,restored.review);
  assert.deepEqual(project.progress,restored.progress);
  assert.match(verify.feedback(project.review,rubric.criteria,true),/Fix these issues/);
});
test('unknown states, missing criteria and extra data are rejected',()=>{
  const project=create();
  for (const change of [r=>r.pop(),r=>r[0].state='ok',r=>r[0].note='x'.repeat(501),r=>r[1].file='raw']) {
    project.review=verify.empty();
    change(project.review);
    assert.throws(()=>studio.importBackup(studio.backup(project),'copy',catalog));
  }
  assert.throws(()=>verify.measurements([0,-2,0],false));
  assert.match(verify.measurements([54,31,0],false),/320 px → 54 px, 390 px → 31 px/);
});
test('additional layout measurements survive backup without deciding unrelated criteria',()=>{
  const project=create();
  project.overflow=[54,0,0];
  const restored=studio.importBackup(studio.backup(project),'new',catalog);
  assert.equal(restored.review,undefined);
  assert.match(studio.handoff(restored,[],catalog,rubric).prompt,/320 px → 54 px/);
  project.overflow=['file',0,0];
  assert.throws(()=>studio.importBackup(studio.backup(project),'copy',catalog));
});
