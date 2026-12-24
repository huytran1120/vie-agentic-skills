/* Browser-only storage. Never persist generated prompts, commands or install paths. */
(function () {
  'use strict';
  const node = typeof module !== 'undefined' && module.exports;
  const format = node ? require('./workflow-format.js') : globalThis.VASWorkflowFormat;
  const maxBytes = 8 * 1024 * 1024;
  const legacy = {skills:'vas-saved', remix:'vas-remix-saved-v1'};
  const names = ['flows','folders','recent',...Object.keys(legacy)];
  const fail = () => { throw new Error('invalid'); };
  const fields = (o,keys) => o && typeof o==='object' && !Array.isArray(o) &&
    Object.keys(o).length===keys.length && keys.every(k=>Object.hasOwn(o,k));
  function backup(items, include) {
    return {schema:'vas-workspace',version:1,items:items.map(({flow,folder,brief}) =>
      ({flow,folder,brief:include ? brief : ''}))};
  }
  function share(flow, catalog) {
    return flow.steps.map(({skill}) => catalog.has(skill) ? skill : fail());
  }
  function parse(text, targets, language, target) {
    if (typeof text !== 'string' || text.length > maxBytes || new TextEncoder().encode(text).length > maxBytes) fail();
    const data = JSON.parse(text);
    let items;
    if (Array.isArray(data)) {
      const en = language === 'en';
      const steps = data.map(skill => ({skill,task:en ? 'Apply this skill to the project.' : 'Áp dụng skill này cho dự án.'}));
      items = [{flow:{schema:'vas-workflow',version:1,title:en?'Shared workflow':'Quy trình được chia sẻ',
        language,target,steps},folder:'',brief:''}];
    } else if (data?.schema === 'vas-workflow') {
      items = [{flow:data,folder:'',brief:''}];
    } else {
      if (!fields(data,['schema','version','items']) || data.schema!=='vas-workspace' || data.version!==1) fail();
      items = data.items;
    }
    if (!Array.isArray(items) || !items.length) fail();
    for (const item of items) {
      if (!fields(item,['flow','folder','brief']) || typeof item.folder!=='string' || item.folder.length>80 ||
          typeof item.brief!=='string' || item.brief.length>4000 || (item.brief+item.folder).includes('\0')) fail();
      // Validate structure even for retired IDs. The editor rechecks membership before any handoff.
      format.validate(item.flow,{has:id=>typeof id==='string' && id.length<=256},targets);
    }
    return items;
  }

  function open() {
    return new Promise((resolve,reject) => {
      const request = indexedDB.open('vas-workspace',1);
      request.onupgradeneeded = () => {
        for (const name of names) request.result.createObjectStore(name,{keyPath:'id'});
      };
      request.onerror = () => reject(request.error);
      request.onblocked = () => reject(new Error('blocked'));
      request.onsuccess = () => {
        const db = request.result;
        db.onversionchange = () => db.close();
        resolve(db);
      };
    });
  }

  // Compare revisions and apply all writes inside the same transaction, even across tabs.
  async function connect(opener=open) {
    let db;
    try { db = await opener(); } catch { /* session-only fallback */ }
    const memory = new Map(names.map(name=>[name,new Map()]));
    function transaction(stores,write,apply) {
      if (!db) {
        const copy = new Map(stores.map(name=>[name,structuredClone(memory.get(name))]));
        const result = apply(copy);
        if (write) for (const name of stores) memory.set(name,structuredClone(copy.get(name)));
        return Promise.resolve(structuredClone(result));
      }
      return new Promise((resolve,reject) => {
        const tx = db.transaction(stores,write?'readwrite':'readonly');
        const snapshot = new Map(), original = new Map();
        let result;
        tx.oncomplete = () => resolve(result);
        tx.onabort = () => reject(tx.error || new Error('aborted'));
        for (const name of stores) {
          const store = tx.objectStore(name);
          const request = store.getAll();
          request.onsuccess = () => {
            const map = new Map(request.result.map(row=>[row.id,row]));
            original.set(name,map);
            snapshot.set(name,write ? new Map(map) : map);
            if (snapshot.size !== stores.length) return;
            try {
              result = apply(snapshot);
              // Records are immutable. Flush only additions, replacements and deletions.
              if (write) for (const [key,rows] of snapshot) {
                const table = tx.objectStore(key), before = original.get(key);
                for (const id of before.keys()) if (!rows.has(id)) table.delete(id);
                for (const [id,row] of rows) if (before.get(id)!==row) table.put(row);
              }
            } catch (error) { reject(error); tx.abort(); }
          };
        }
      });
    }
    const tables = ['flows','folders','recent'];
    const list = () => transaction(['flows','recent'],false,s => [...s.get('flows').values()]
      .sort((a,b)=>(s.get('recent').get(b.id)?.time||0)-(s.get('recent').get(a.id)?.time||0)));
    function mutate(items, remove) {
      return transaction(tables,true,s=>{
        const flows = s.get('flows'), folders = s.get('folders'), recent = s.get('recent');
        const result = [];
        for (const item of items) {
          const id = item.id || crypto.randomUUID();
          const previous = flows.get(id);
          if (item.id ? !previous || previous.rev!==item.rev : previous) throw new Error('conflict');
          if (remove) { flows.delete(id); recent.delete(id); continue; }
          const {flow,brief,folder} = item;
          const row = {id,rev:(previous?.rev||0)+1,flow,brief,folder};
          flows.set(id,row);
          recent.set(id,{id,time:Date.now()});
          if (folder && !folders.has(folder)) folders.set(folder,{id:folder});
          result.push(row);
        }
        const used = new Set([...flows.values()].map(row=>row.folder));
        for (const id of folders.keys()) if (!used.has(id)) folders.delete(id);
        return result;
      });
    }
    const touch = id => transaction(['flows','recent'],true,s=>{
      if (s.get('flows').has(id)) s.get('recent').set(id,{id,time:Date.now()});
    });
    // The legacy keys stay readable by older tabs. Mirror only these two collections.
    const bookmarks = name => transaction([name],true,s=>{
      const rows = s.get(name), ids = read(name);
      if (ids) {
        for (const id of rows.keys()) if (!ids.has(id)) rows.delete(id);
        for (const id of ids) if (!rows.has(id)) rows.set(id,{id});
      }
      return [...rows.keys()];
    });
    return {temporary:!db,list,touch,bookmarks,save:async items=>mutate(items,false),remove:async item=>mutate([item],true)};
  }
  let pending;
  const shared = () => pending ||= connect();
  function read(name) {
    try {
      const ids = JSON.parse(localStorage.getItem(legacy[name]));
      if (Array.isArray(ids) && ids.every(id=>typeof id==='string')) return new Set(ids);
    } catch { /* Leave the original and IndexedDB copy intact. */ }
    return null;
  }
  function mark(name,id,active) {
    const ids = localStorage.getItem(legacy[name])===null ? new Set() : read(name);
    if (!ids) throw new Error('invalid bookmarks');
    if (active) ids.add(id); else ids.delete(id);
    localStorage.setItem(legacy[name],JSON.stringify([...ids]));
    shared().then(db=>db.bookmarks(name)).catch(()=>{}); // retried when Workspace opens
  }
  const api = {connect,shared,mark,read,backup,share,parse,maxBytes};
  if (node) module.exports=api;
  else globalThis.VASWorkspaceStore=api;
})();
