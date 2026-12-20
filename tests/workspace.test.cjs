const {test} = require('node:test');
const assert = require('node:assert/strict');
const ws = require('../docs/workspace-store.js');
const flow = require('./fixtures/workflow-v1/landing.json');
const catalog = new Set(flow.steps.map(s=>s.skill));
const parse = value => ws.parse(JSON.stringify(value),['codex'],'vi','codex');
const item = {flow,folder:'Site',brief:'private'};

test('private backup roundtrips, v1 and public imports contain no private metadata',()=>{
  assert.deepEqual(parse(ws.backup([item],true)),[item]);
  assert.equal(parse(ws.backup([item],false))[0].brief,'');
  assert.deepEqual(parse(flow)[0].flow,flow);
  const ids = ws.share(flow,catalog);
  assert.deepEqual(ids,flow.steps.map(s=>s.skill));
  assert.deepEqual(parse(ids)[0].flow.steps.map(s=>s.skill),ids);
});
test('validate the whole import before writing, retain removed IDs as drafts only',()=>{
  for(const bad of [{...flow,target:'bad'}, {...flow,command:'bad'}, {...flow,version:2}, {...flow,steps:[]},
    {...flow,steps:[{task:'task',skill:'bad;cmd'}]}, {...flow,steps:[{task:'task',skill:123}]}]){
    assert.throws(()=>parse(ws.backup([item,{...item,flow:bad}],true)));
  }
  for(const bad of [[],['seo','seo'],['../bad'],[null],{},'x'.repeat(ws.maxBytes+1)]) assert.throws(()=>parse(bad));
  const draft=parse(['removed-id'])[0].flow;
  assert.throws(()=>ws.share(draft,catalog));
  assert.equal(draft.steps[0].skill,'removed-id');
});
test('temporary store is isolated, atomic, conflict-aware and supports backup after deletion',async()=>{
  const db=await ws.connect(()=>{throw new Error('blocked')});
  assert.ok(db.temporary);
  const [one,two]=await db.save([item,item]);
  assert.notEqual(one.id,two.id);
  const [next]=await db.save([{...one,folder:'New'}]);
  assert.equal(next.rev,2);
  await assert.rejects(db.save([item,one]),/conflict/);
  await assert.rejects(db.remove(one),/conflict/);
  assert.equal((await db.list()).length,2);
  await db.remove(next);
  assert.equal((await db.list())[0].folder,'Site');
});

test('legacy bookmark migration is repeatable, keeps original keys and ignores Arena',async t=>{
  const keys=new Map([['vas-saved','["seo","seo"]'],['vas-remix-saved-v1','["frontend"]'],['vas-arena','untouched']]);
  Object.defineProperty(globalThis,'localStorage',{configurable:true,value:{
    getItem:k=>keys.get(k)??null,setItem:(k,v)=>keys.set(k,v)
  }});
  t.after(()=>delete globalThis.localStorage);
  const db=await ws.connect(()=>{throw new Error('blocked')});
  for(let i=0;i<2;i++) assert.deepEqual(await db.bookmarks('skills'),['seo']);
  assert.deepEqual(await db.bookmarks('remix'),['frontend']);
  assert.equal(keys.get('vas-saved'),'["seo","seo"]');
  keys.set('vas-saved','not-json');
  assert.deepEqual(await db.bookmarks('skills'),['seo']);
  assert.throws(()=>ws.mark('skills','frontend-design',true));
  assert.equal(keys.get('vas-saved'),'not-json');
  assert.equal(keys.get('vas-arena'),'untouched');
});
