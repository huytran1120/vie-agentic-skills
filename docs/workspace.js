/* A local, explicitly saved library. Only the editor builds commands. */
(function () {
  'use strict';
  const storage = window.VASWorkspaceStore;
  function mount({state,targets,path,studioPath,openSkill,element,button,loadCatalog,saved,restore,removed}) {
    const panel = document.getElementById('workspace');
    const toggle = document.getElementById('workspace-toggle');
    const text = (vi,en) => state.language==='en' ? en : vi;
    const el = element;
    const title = () => text('Không gian của tôi','My Workspace');
    const cancel = () => text('Hủy','Cancel');
    const unavailable = () => text('Không thể ghi dữ liệu. Hãy tải bản sao trước khi đóng trang.',
      'Storage unavailable. Download a copy before closing this page.');
    let db, catalog, generation=0, language, rows=[], folder='', status;
    function close() {
      generation++;
      panel.hidden=true;
      panel.replaceChildren();
      toggle.setAttribute('aria-expanded','false');
    }
    function action(parent,key,label,run,style='step-control') {
      const b=button(parent,label,async node=>{
        if (node.disabled) return;
        const token=generation;
        const focused=document.activeElement===node;
        node.disabled=true;
        try { await run(node); }
        catch { if (generation===token) status.textContent=unavailable(); }
        finally {
          node.disabled=false;
          if (focused && node.isConnected && document.activeElement===document.body) node.focus();
        }
      },style);
      b.dataset.ws=key;
      return b;
    }
    function focus(node) {
      node.focus({preventScroll:true});
      panel.scrollIntoView({block:'nearest'});
    }
    function layout(name) {
      generation++;
      language=state.language;
      panel.hidden=false;
      toggle.setAttribute('aria-expanded','true');
      const top=el('div','plan-heading');
      const heading=el('h2','',name);
      heading.id='ws-heading';
      heading.tabIndex=-1;
      top.append(heading);
      action(top,'close',text('Đóng','Close'),()=>{close();toggle.focus();});
      status=el('p','ws-status');
      status.setAttribute('role','status');
      panel.replaceChildren(top,status);
      showTemporary();
      return heading;
    }
    function showTemporary() {
      if (db?.temporary && !panel.querySelector('.ws-warning')) panel.append(el('p','ws-warning',text(
        'Phiên tạm. Tải bản sao trước khi tải lại hoặc đóng trang.',
        'Temporary session. Back up before reloading or closing this page.')));
    }
    async function ready() {
      db=await storage.shared();
      if (!state.loaded && !await loadCatalog()) throw new Error('catalog');
      catalog ||= new Set(state.skills.map(s=>s.id));
    }
    function download(data,name) {
      const file = new Blob([JSON.stringify(data)],{type:'application/json'});
      if (file.size>storage.maxBytes) {
        status.textContent=text('Bản sao vượt quá 8 MB. Hãy xuất từng quy trình.','Backup exceeds 8 MB. Export individual workflows.');
        return;
      }
      const link=el('a');
      link.href=URL.createObjectURL(file);
      link.download=name+'.json';
      link.click();
      setTimeout(()=>URL.revokeObjectURL(link.href),1500);
    }
    function checkbox(parent,label,description) {
      const wrap=el('label','ws-check');
      const input=el('input');
      input.type='checkbox';
      input.id='ws-brief';
      const preview=el('p','ws-preview',description);
      preview.hidden=true;
      input.onchange=()=>{preview.hidden=!input.checked;};
      wrap.append(input,label);
      parent.append(wrap,preview);
      return input;
    }
    function preview(items) {
      const heading=layout(text('Sao lưu cá nhân','Private backup'));
      panel.append(el('p','',text('Tệp gồm tên, thư mục, agent, ngôn ngữ và nội dung từng bước.',
        'Includes names, folders, agents, languages and step instructions.')));
      const list=el('div','ws-preview');
      for (const {flow} of items) {
        list.append(el('strong','',flow.title));
        for (const step of flow.steps) list.append(el('div','',step.skill+' · '+step.task));
      }
      panel.append(list);
      const notes=items.filter(i=>i.brief);
      const option=notes.length && checkbox(panel,text('Kèm mô tả ban đầu','Include original descriptions'),
        notes.map(i=>i.flow.title+'\n'+i.brief).join('\n\n'));
      const bar=el('div','ws-actions');
      action(bar,'download',text('Tải bản sao','Download backup'),()=>
        download(storage.backup(items,!!option?.checked),'vas-workspace'),'button primary');
      action(bar,'cancel',cancel(),()=>library());
      panel.append(bar);
      focus(heading);
    }
    async function save(spec,current,brief) {
      layout(text('Lưu quy trình','Save workflow'));
      const token=generation;
      try {
        await ready();
        rows=await db.list();
      } catch {
        if (token!==generation) return;
        status.textContent=unavailable();
        action(panel,'download',text('Tải JSON','Download JSON'),()=>download(spec,'vas-workflow'));
        return;
      }
      if (token!==generation) return;
      showTemporary();
      const form=el('form','ws-form');
      form.autocomplete='off';
      function field(id,label,value,length) {
        const group=el('label','',label);
        const input=el('input');
        input.id=id;
        input.value=value;
        input.maxLength=length;
        group.append(input);
        form.append(group);
        return input;
      }
      const name=field('ws-title',text('Tên quy trình','Workflow name'),spec.title,160);
      name.required=true;
      const dir=field('ws-folder',text('Thư mục (tùy chọn)','Folder (optional)'),current?.folder||'',80);
      const options=el('datalist');
      options.id='ws-folders';
      for(const value of new Set(rows.map(i=>i.folder).filter(Boolean))) options.append(new Option(value,value));
      dir.setAttribute('list',options.id);
      form.append(options);
      const include=checkbox(form,text('Lưu mô tả ban đầu','Save original description'),brief);
      include.disabled=!brief;
      include.checked=!!current?.brief && current.brief===brief;
      include.dispatchEvent(new Event('change'));
      const bar=el('div','ws-actions');
      const submit=el('button','button primary',current?text('Cập nhật','Update'):text('Lưu','Save'));
      submit.id='ws-commit';
      bar.append(submit);
      let busy=false;
      const write=async copy=>{
        if (busy) return;
        if (!name.value.trim()) {name.focus();return;}
        const item={flow:{...spec,title:name.value.trim()},folder:dir.value.trim(),brief:include.checked?brief:''};
        if (current && !copy) Object.assign(item,{id:current.id,rev:current.rev});
        busy=true;
        submit.disabled=true;
        try {
          const [row]=await db.save([item]);
          if (token!==generation) return;
          saved(row);
          folder='';
          await library(text('Đã lưu','Saved')+' · '+row.flow.title);
        } catch (err) {
          if (token!==generation) return;
          status.textContent=err.message==='conflict' ?
            text('Bản này đã thay đổi ở tab khác. Hãy lưu thành bản sao hoặc mở lại.',
              'Another tab changed this workflow. Save a copy or reopen it.') : unavailable();
          if (!bar.querySelector('[data-ws=download]')) action(bar,'download',text('Sao lưu','Back up'),()=>preview([item]));
        } finally {busy=false;submit.disabled=false;}
      };
      form.onsubmit=e=>{e.preventDefault();write(false);};
      if (current) action(bar,'copy',text('Lưu bản sao','Save a copy'),()=>write(true));
      action(bar,'cancel',cancel(),()=>{close();document.querySelector('[data-edit=save]')?.focus();});
      form.append(bar);
      panel.append(form);
      focus(name);
      name.select();
    }

    function renderRows(list) {
      list.replaceChildren();
      const visible=rows.filter(row=>!folder || row.folder===folder);
      if (!visible.length) list.append(el('p','ws-empty',text(
        'Tạo quy trình rồi chọn “Lưu vào Workspace”, hoặc nhập tệp JSON đã có.',
        'Generate a workflow and choose “Save to Workspace”, or import a JSON file.')));
      for (const row of visible) {
        const {flow}=row;
        const line=el('div','ws-row');
        const open=action(line,'open',flow.title,()=>{
          close();
          restore(row);
          db.touch(row.id).catch(()=>{});
        },'ws-open');
        const missing=flow.steps.filter(s=>!catalog.has(s.skill));
        open.append(el('small','',[row.folder,flow.target,flow.language.toUpperCase(),
          flow.steps.length+text(' bước',' steps')].filter(Boolean).join(' · ')));
        if (missing.length) open.append(el('small','ws-warning',text('Thiếu skill','Missing skills')+' · '+missing.map(s=>s.skill).join(', ')));
        const actions=el('div','ws-actions');
        action(actions,'duplicate',text('Nhân bản','Duplicate'),async()=>{
          const suffix=text(' (bản sao)',' (copy)');
          const copy={...flow,title:[...flow.title].slice(0,160-suffix.length).join('')+suffix};
          await db.save([{flow:copy,brief:row.brief,folder:row.folder}]);
          await library(text('Đã nhân bản','Duplicated')+' · '+flow.title);
        });
        const workflow = action(actions,'workflow-export',text('Xuất workflow','Export workflow'),
          ()=>download(flow,'vas-workflow'));
        workflow.disabled=!!missing.length;
        action(actions,'backup',text('Sao lưu','Back up'),()=>preview([row]));
        const share=action(actions,'share',text('Chia sẻ ID','Share IDs'),()=>download(storage.share(flow,catalog),'vas-skill-ids'));
        share.disabled=!!missing.length;
        action(actions,'delete',text('Xóa','Delete'),()=>{
          actions.replaceChildren(el('span','',text('Xóa quy trình này?','Delete this workflow?')));
          action(actions,'cancel',cancel(),()=>{renderRows(list);list.querySelector('[data-ws=open]')?.focus();}).focus();
          action(actions,'confirm',text('Xác nhận xóa','Confirm delete'),async()=>{
            try {await db.remove(row);}
            catch (e) {
              if(e.message!=='conflict') throw e;
              return library(text('Bản đã thay đổi. Chưa xóa.','Workflow changed. Nothing deleted.'));
            }
            folder='';
            removed(row);
            await library(text('Đã xóa quy trình.','Workflow deleted.'));
          });
        });
        line.append(actions);
        list.append(line);
      }
    }

    function importButton(bar) {
      const input=el('input');
      input.type='file';
      input.accept='.json,application/json';
      input.hidden=true;
      input.id='ws-file';
      const trigger=action(bar,'import',text('Nhập JSON','Import JSON'),()=>input.click(),'button secondary');
      bar.append(input);
      input.onchange=async()=>{
        const file=input.files[0];
        if (!file) return;
        const token=generation;
        input.value='';
        trigger.disabled=true;
        try {
          if (file.size>storage.maxBytes) throw new Error('size');
          const items=storage.parse(await file.text(),targets,state.language,state.target);
          if (token!==generation) return;
          await db.save(items);
          folder='';
          if(token===generation) await library(text('Đã nhập bản mới','Imported as new')+' · '+items.length);
        } catch (e) {
          if(token===generation) status.textContent=e.name==='QuotaExceededError'?unavailable():
            text('Không thể nhập. Kiểm tra định dạng JSON và giới hạn 8 MB. Dữ liệu cũ vẫn nguyên vẹn.',
              'Import failed. Check the JSON format and 8 MB limit. Existing data is unchanged.');
        } finally {trigger.disabled=false;}
      };
    }
    async function library(message='') {
      layout(title());
      const token=generation;
      status.textContent=text('Đang mở…','Opening…');
      try {
        await ready();
        // A failed bookmark migration must not prevent reading or exporting workflows.
        const bookmarks = key => db.bookmarks(key).catch(()=>[...(storage.read(key)||[])]);
        const [items,skills,remix]=await Promise.all([db.list(),bookmarks('skills'),bookmarks('remix')]);
        if(token!==generation) return;
        rows=items;
        showTemporary();
        status.textContent=message;
        const bar=el('div','ws-actions');
        const folders=[...new Set(rows.map(i=>i.folder).filter(Boolean))];
        const list=el('div','ws-list');
        if (folders.length) {
          const select=el('select');
          const all=text('Tất cả thư mục','All folders');
          select.setAttribute('aria-label',all);
          select.add(new Option(all,''));
          folders.forEach(f=>select.add(new Option(f,f)));
          select.value=folders.includes(folder)?folder:'';
          folder=select.value;
          select.onchange=()=>{folder=select.value;renderRows(list);};
          bar.append(select);
        } else folder='';
        importButton(bar);
        const studioLink=el('a','text-link','VAS Studio →');
        studioLink.href = studioPath ? studioPath() : path('studio/').replace('/en/studio/', '/studio/');
        bar.append(studioLink);

        const contextFile=el('input');
        contextFile.id='ws-memory-file';
        contextFile.type='file';
        contextFile.accept='.md,text/markdown';
        contextFile.hidden=true;
        action(bar,'memory-context',text('Mở ngữ cảnh Memory','Open Memory context'),()=>contextFile.click());
        contextFile.onchange=async()=>{
          const file=contextFile.files[0];
          contextFile.value='';
          if (!file || file.size>256000) {
            status.textContent=text('Chọn tệp Markdown dưới 256 KB.','Choose a Markdown file under 256 KB.');
            return;
          }
          try {
            const markdown=await file.text();
            if (token!==generation) return;
            const heading=layout(text('Ngữ cảnh Memory tạm thời','Temporary Memory context'));
            const area=el('textarea','ws-memory-context');
            area.readOnly=true;
            area.rows=10;
            area.value=markdown;
            area.setAttribute('aria-label',heading.textContent);
            panel.append(area);
            action(panel,'memory-copy',text('Chọn nội dung','Select context'),()=>{area.focus();area.select();});
            action(panel,'memory-back',text('Quay lại Workspace','Back to Workspace'),()=>library());
            focus(heading);
          } catch {
            status.textContent=text('Không đọc được tệp.','Could not read file.');
          }
        };
        bar.append(contextFile);

        if (rows.length) action(bar,'backup-all',text('Sao lưu tất cả','Back up all'),()=>preview(rows),'button secondary');
        panel.append(bar,list);
        renderRows(list);
        const links=el('div','ws-actions');
        for(const [ids,kind] of [[skills,'Skill'],[remix,'Remix']]) {
          if (!ids.length) continue;
          const group=el('details');
          group.append(el('summary','',kind+' · '+ids.length));
          for(const id of ids) {
            if(kind==='Skill' && catalog.has(id)) action(group,'skill',id,()=>{close();openSkill(id);});
            else if(kind==='Remix' && Object.hasOwn(window.VASWorkflows.workflows,id)){
              const link=el('a','text-link',id);
              link.href=path('remix/'+id+'/');
              group.append(link);
            } else group.append(el('span','',id));
          }
          links.append(group);
        }
        panel.append(links,el('p','ws-info',text(
          'Quy trình chỉ lưu trong trình duyệt này. Xóa dữ liệu trang sẽ xóa bản lưu. Tệp chia sẻ chỉ có ID skill theo thứ tự.',
          'Workflows stay in this browser. Clearing site data deletes them. Shared files contain only ordered skill IDs.')));
        focus(panel.querySelector('h2'));
      } catch {
        if (token===generation) status.textContent=text('Chưa mở được Workspace. Hãy thử lại.','Could not open Workspace. Please retry.');
      }
    }
    toggle.onclick=()=>panel.hidden?library():close();
    panel.onkeydown=e=>{
      if(e.key==='Escape') {close();toggle.focus();}
    };
    return {save,close,sync(){
      toggle.setAttribute('aria-label',text('Workspace · Không gian của tôi','My Workspace'));
      if (!panel.hidden && language!==state.language) library();
    }};
  }
  window.VASWorkspace={mount};
})();
