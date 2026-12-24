/* Studio uses public catalog data and browser-local project files. */
(async function () {
  'use strict';
  const studio = globalThis.VASStudio;
  const verification = globalThis.VASVerification;
  let rubrics = {};
  const params = new URLSearchParams(location.search);
  const en = params.get('lang') === 'en';
  const t = (vi, english) => en ? english : vi;
  const byId = id => document.getElementById(id);
  const status = byId('studio-status');
  const editor = byId('studio-editor');
  const side = byId('studio-projects');
  const handoff = byId('studio-handoff');
  const activeKey = 'vas-studio-active-v1';
  let storage;
  let catalog, project, expected = null, memory = [], selected = new Set(), confirmRestore = false;
  const names = {codex:'Codex',claude:'Claude Code',antigravity:'Antigravity',cursor:'Cursor',
    windsurf:'Windsurf',cline:'Cline',copilot:'Copilot',all:t('Cả 7 agent','All seven agents')};
  function element(tag, text, attrs = {}) {
    const node = document.createElement(tag);
    node.textContent = text;
    for (const [key,value] of Object.entries(attrs)) node.setAttribute(key,value);
    return node;
  }
  function button(parent, label, click, id, primary = false) {
    const node = element('button',label,{type:'button',class:'button '+(primary?'primary':'secondary')});
    if (id) node.id = id;
    node.addEventListener('click',click);
    parent.append(node);
    return node;
  }
  function field(parent,label,node) {
    const wrap = element('label',label,{class:'studio-field'});
    wrap.append(node);
    parent.append(wrap);
    return node;
  }
  function fieldValue(parent,label,id,value,max,rows) {
    const node = element(rows?'textarea':'input','',{id,maxlength:max,...(rows?{rows}:{type:'text'})});
    node.value = value;
    return field(parent,label,node);
  }
  function report(message) { status.textContent = message; }
  function attempt(fn, fallback) {
    return async () => {
      try { await fn(); }
      catch { report(fallback || t('Chưa lưu được. Kiểm tra dung lượng hoặc mở lại dự án nếu đã sửa ở tab khác.',
        'Could not save. Check available storage or reopen the project if edited in another tab.')); }
    };
  }
  function download(text) {
    const url = URL.createObjectURL(new Blob([text],{type:'application/json'}));
    const link = element('a','',{href:url,download:'vas-studio-project.json'});
    link.click();
    setTimeout(()=>URL.revokeObjectURL(url),1500);
  }
  function fileInput(parent,label,id,read,invalid) {
    const input = element('input','',{id,type:'file',accept:'.json,application/json'});
    field(parent,label,input);
    input.addEventListener('change',attempt(async()=>{
      const file = input.files[0];
      input.value = '';
      if (!file) return;
      if (file.size>256000) throw Error('File too large');
      await read(await file.text());
    },invalid));
  }
  function open(record) {
    project = structuredClone(record.current);
    expected = storage.getItem(record.key);
    storage.setItem(activeKey,project.id);
    memory = [];
    selected.clear();
    confirmRestore = false;
    render();
  }
  function storeProject(next) {
    const same = project?.id===next.id;
    const saved = studio.save(storage,next,catalog,same?expected:null);
    storage.setItem(activeKey,next.id);
    expected = saved;
    project = next;
    if (params.has('remix') || params.has('template') || params.has('handoff')) {
      params.delete('template');
      params.delete('handoff');
      params.delete('remix');
      params.delete('agent');
      history.replaceState(null,'',location.pathname+'?'+params.toString());
      const alternate = new URL(location.href);
      alternate.searchParams.set('lang',en?'vi':'en');
      byId('studio-language').href = alternate.href;
    }
  }
  function currentDraft() {
    const next = structuredClone(project);
    next.flow.title = byId('studio-title').value.trim();
    next.flow.target = byId('studio-agent').value;
    next.goal = byId('studio-goal').value;
    if (byId('studio-verification')) {
      const review = readReview();
      if (review.some(item=>item.state!=='pending'||item.note)) next.review=review;
      else delete next.review;
      const overflow=byId('studio-verification').dataset.overflow;
      if (overflow) next.overflow=JSON.parse(overflow);
      else delete next.overflow;
    }
    for (const [i,progress] of next.progress.entries()) {
      progress.done = byId('studio-done-'+i).checked;
      progress.note = byId('studio-note-'+i).value;
      progress.result = byId('studio-result-'+i).value;
    }
    return next;
  }
  function updateHandoff() {
    const prompt = byId('studio-prompt');
    const command = byId('studio-command');
    if (!prompt || !command) return;
    try {
      const output = studio.handoff(currentDraft(),memory.filter(rule=>selected.has(rule.id)).map(rule=>rule.text),catalog,
        rubrics[verification.projectKey(project.flow)]);
      prompt.value = output.prompt;
      command.value = output.command;
    } catch {
      prompt.value = '';
      command.value = '';
    }
  }
  function renderProjects() {
    side.replaceChildren(element('h2',t('Dự án','Projects')));
    const entries = studio.list(storage,catalog);
    for (const record of entries) {
      const openProject = button(side,record.current.flow.title,attempt(()=>{open(record);byId('studio-editor-title').focus();}));
      openProject.classList.add('studio-project');
      openProject.setAttribute('aria-current',String(record.current.id===project?.id));
    }
    if (!entries.length) side.append(element('p',t('Chưa có dự án đã lưu.','No saved projects.'),{class:'studio-note'}));
    side.append(element('a',t('Chọn mẫu Remix →','Choose a Remix template →'),{href:byId('studio-remix').href}));
    fileInput(side,t('Nhập bản sao dự án','Import project backup'),'studio-import',raw=>{
      const restored = studio.importBackup(raw,crypto.randomUUID(),catalog);
      storeProject(restored);
      memory = [];
      selected.clear();
      render();
      report(t('Đã mở bản sao thành dự án mới.','Backup opened as a new project.'));
    },t('Không đọc được bản sao. Dữ liệu đã lưu vẫn nguyên vẹn.','Could not read the backup. Saved data was preserved.'));
    side.append(element('p',t('Dữ liệu nằm trong trình duyệt này. Tải bản sao để chuyển máy hoặc khôi phục sau khi xóa dữ liệu trang.',
      'Projects stay in this browser. Download a backup to move computers or recover after clearing site data.'),{class:'studio-note'}));
  }
  function readReview() {
    return verification.empty().map((_,i)=>({
      state:byId('studio-check-'+i).value, note:byId('studio-evidence-'+i).value
    }));
  }
  function summarizeReview() {
    const review=readReview();
    const passed=review.filter(item=>item.state==='pass').length;
    const failed=review.filter(item=>item.state==='fail').length;
    byId('studio-score').textContent=t(passed+'/4 đạt · '+failed+' cần sửa · '+(4-passed-failed)+' chưa kiểm tra',
      passed+'/4 passed · '+failed+' to fix · '+(4-passed-failed)+' pending');
    byId('studio-review-next').textContent=failed?t('Xem prompt sửa lỗi →','View fix prompt →'):
      t('Xem prompt bàn giao →','View handoff prompt →');
  }
  function renderReview(form) {
    const rubric=rubrics[verification.projectKey(project.flow)];
    if (!rubric) return;
    const {slug,criteria}=rubric;
    const panel=element('details','',{id:'studio-verification'});
    panel.open=!!(project.review || project.overflow);
    const summary=element('summary',t('Kiểm tra kết quả','Verify output'));
    summary.append(element('span','',{id:'studio-score',role:'status'}));
    panel.append(summary);
    const video=['manim','video-creator'].includes(slug);
    const png=slug==='app-screenshot';
    const file=element('input','',{id:'studio-artifact',type:'file',
      accept:video?'.mp4,video/mp4':png?'.png,image/png':'.html,.htm,text/html'});
    file.multiple=png;
    panel.append(element('p',t('Bốn tiêu chí của mẫu Remix gốc. Chỉ lưu đánh giá và ghi chú khi bạn lưu dự án. Tệp ở lại trên máy.',
      'Four checks for the original Remix brief. Ratings and notes persist when you save. Files stay on this device.'),{class:'studio-note'}));
    field(panel,video?t('Đo video MP4','Inspect MP4'):png?t('Kiểm tra ba ảnh PNG','Check three PNGs'):
      t('Đo bố cục HTML','Measure HTML layout'),file);
    panel.append(element('p',video?t('Đo kích thước và thời lượng. Tự kiểm tra nội dung, thời điểm chuyển cảnh và tốc độ khung hình.',
      'Measures dimensions and duration. Review the content, timing and frame rate yourself.'):
      png?t('Chọn đúng ba ảnh, mỗi ảnh tối đa 20 MB.','Select three images up to 20 MB each.'):
      t('Tối đa 2 MB. Chỉ đo bố cục tĩnh với CSS nội tuyến. Không chạy JavaScript hoặc tải tài nguyên ngoài. Kiểm tra lại trên trang thật.',
      'Up to 2 MB. Measures static layout with inline CSS only. Scripts and external assets are disabled. Confirm on the actual page.'),{class:'studio-note'}));
    const result=element('p','',{id:'studio-measurement',role:'status'});
    if (project.overflow) {
      panel.dataset.overflow=JSON.stringify(project.overflow);
      result.textContent=verification.measurements(project.overflow,en);
    }
    panel.append(result);
    let sequence=0;
    file.onchange=async()=>{
      const files=Array.from(file.files);
      file.value='';
      if (!files.length) return;
      const token=++sequence;
      const snapshot=JSON.stringify(readReview());
      result.textContent=t('Đang đo trên máy…','Measuring locally…');
      try {
        const measured=await verification.inspect(slug,files,en);
        if (!panel.isConnected || token!==sequence) return;
        if (JSON.stringify(readReview())!==snapshot) {
          result.textContent=t('Đánh giá đã thay đổi. Vui lòng chọn lại tệp.','Review changed. Select the file again.');
          return;
        }
        function apply() {
          if (measured.overflow) panel.dataset.overflow=JSON.stringify(measured.overflow);
          else delete panel.dataset.overflow;
          for (const [i,item] of measured.review.entries()) {
            byId('studio-check-'+i).value=item.state;
            byId('studio-evidence-'+i).value=item.note;
          }
          result.textContent=measured.message;
          summarizeReview();
          updateHandoff();
        }
        if (panel.dataset.overflow || readReview().some(item=>item.state!=='pending'||item.note)) {
          result.textContent=measured.message;
          button(result,t('Thay đánh giá cũ bằng lần đo này','Replace previous review with this measurement'),apply,'studio-remeasure');
        } else apply();
      } catch {
        if (token===sequence) result.textContent=t('Không đọc được tệp. Đánh giá cũ vẫn còn.',
          'Could not read the file. Previous review preserved.');
      }
    };
    const rows=element('div','',{class:'studio-review-list'});
    for (const [i,criterion] of criteria.entries()) {
      const item=project.review?.[i]||{state:'pending',note:''};
      const card=element('div','',{class:'studio-criterion'});
      const state=field(card,(i+1)+'. '+criterion[Number(en)],element('select','',{id:'studio-check-'+i}));
      const labels=[t('Chưa kiểm tra','Pending'),t('Đạt','Passed'),t('Cần sửa','Needs work')];
      verification.reviewStates.forEach((value,n)=>state.add(new Option(labels[n],value)));
      state.value=item.state;
      fieldValue(card,t('Ghi nhận','Evidence')+' '+(i+1),'studio-evidence-'+i,item.note,500,2);
      rows.append(card);
    }
    panel.append(rows);
    for (const type of ['input','change']) rows.addEventListener(type,summarizeReview);
    button(panel,'',()=>{byId('studio-prompt').focus();byId('studio-prompt').select();},'studio-review-next');
    form.append(panel);
  }
  function renderEditor() {
    editor.replaceChildren(element('h2',t('Quy trình và tiến độ','Workflow and progress'),{id:'studio-editor-title',tabindex:'-1'}));
    if (!project) {
      editor.append(element('p',t('Mở một mẫu Remix để bắt đầu, hoặc nhập bản sao dự án.',
        'Open a Remix template to start, or import a project backup.')));
      return;
    }
    const form = element('form','');
    fieldValue(form,t('Tên dự án','Project name'),'studio-title',project.flow.title,160).required = true;
    fieldValue(form,t('Mục tiêu','Goal'),'studio-goal',project.goal,4000,3);
    const agent = field(form,t('Agent bàn giao','Handoff agent'),element('select','',{id:'studio-agent'}));
    for (const target of studio.targets) agent.add(new Option(names[target],target));
    agent.value = project.flow.target;
    const steps = element('ol','');
    for (const [i,step] of project.flow.steps.entries()) {
      const item = element('li','',{class:'studio-step'});
      item.append(element('h3',step.skill),element('p',step.task));
      const progress = project.progress[i];
      const label = element('label',t('Đã hoàn thành','Completed'),{class:'studio-check'});
      const toggle = element('input','',{type:'checkbox',id:'studio-done-'+i});
      toggle.checked = progress.done;
      label.prepend(toggle);
      item.append(label);
      fieldValue(item,t('Ghi chú','Notes'),'studio-note-'+i,progress.note,2000,2);
      fieldValue(item,t('Đường dẫn hoặc tên tệp kết quả','Result link or file'),
        'studio-result-'+i,progress.result,1000);
      steps.append(item);
    }
    const actions = element('div','',{class:'studio-actions'});
    const save = element('button',expected?t('Lưu tiến độ','Save progress'):t('Lưu dự án','Save project'),
      {type:'submit',id:'studio-save',class:'button primary'});
    actions.append(save);
    if (expected) {
      button(actions,t('Tải bản sao','Download backup'),attempt(()=>{
        const saved = JSON.parse(expected).current;
        download(studio.backup(saved));
      }),'studio-backup');
      if (JSON.parse(expected).previous) button(actions,confirmRestore?t('Xác nhận khôi phục','Confirm restore'):
        t('Khôi phục lần lưu trước','Restore previous save'),attempt(()=>{
        if (!confirmRestore) {
          confirmRestore = true;
          report(t('Xác nhận để thay nội dung hiện tại bằng lần lưu trước.','Confirm to replace the current project with its previous save.'));
          byId('studio-restore').textContent=t('Xác nhận khôi phục','Confirm restore');
          return;
        }
        storeProject(JSON.parse(expected).previous);
        confirmRestore = false;
        render();
        report(t('Đã khôi phục lần lưu trước.','Previous save restored.'));
      }),'studio-restore');
    }
    form.append(actions);
    renderReview(form);
    form.append(steps);
    form.onsubmit = event=>{
      event.preventDefault();
      void attempt(()=>{
        storeProject(currentDraft());
        confirmRestore = false;
        render();
        byId('studio-save').focus();
        report(t('Đã lưu trên trình duyệt này.','Saved in this browser.'));
      })();
    };
    form.addEventListener('input',updateHandoff);
    form.addEventListener('change',updateHandoff);
    editor.append(form);
    if (byId('studio-verification')) summarizeReview();
  }
  function renderHandoff() {
    handoff.replaceChildren(element('h2',t('Memory và bàn giao','Memory and handoff'),{id:'studio-handoff-title'}));
    handoff.hidden = !project;
    if (!project) return;
    const held=rubrics[verification.projectKey(project.flow)]?.held||[];
    if (held.length) {
      handoff.append(element('p',t('SkillSpector khuyến cáo không cài các skill sau. Xem báo cáo trước khi dùng.',
        'SkillSpector advises against installing these skills. Review the reports first.'),{class:'studio-note'}));
      for (const sid of held) {
        handoff.append(element('a',sid+' ↗',{class:'trust-badge','data-status':'hold',target:'_blank',rel:'noopener noreferrer',
          href:(en?'../en/trust/':'../trust/')+'#skill-'+encodeURIComponent(sid)}));
      }
    }
    handoff.append(element('p',t('Mở tệp JSON từ VAS Memory và chọn quy tắc cho phiên này.',
      'Open a VAS Memory JSON export and select rules for this session.'),{class:'studio-note'}));
    fileInput(handoff,t('Gói ngữ cảnh Memory','Memory context bundle'),'studio-memory',raw=>{
      const rules = studio.readMemory(raw);
      memory = rules;
      selected.clear();
      renderHandoff();
      updateHandoff();
      report(rules.length?t('Chọn quy tắc muốn đưa vào prompt.','Select the rules to include in the prompt.'):
        t('Gói không có quy tắc còn hiệu lực.','The bundle has no active rules.'));
    },t('Tệp Memory không hợp lệ.','Invalid Memory file.'));
    for (const rule of memory) {
      const label = element('label','',{class:'studio-check'});
      const checkbox = element('input','',{type:'checkbox'});
      checkbox.checked = selected.has(rule.id);
      checkbox.onchange = ()=>{
        if (checkbox.checked) selected.add(rule.id);
        else selected.delete(rule.id);
        updateHandoff();
      };
      label.append(checkbox,element('span',rule.id+' ('+rule.source+')\n'+rule.text,{class:'studio-memory-text'}));
      handoff.append(label);
    }
    if (memory.length) button(handoff,t('Bỏ ngữ cảnh','Clear context'),()=>{
      memory = [];
      selected.clear();
      renderHandoff();
      updateHandoff();
      report(t('Đã bỏ ngữ cảnh phiên này.','Session context cleared.'));
    });
    for (const [id,label,rows] of [['studio-prompt','Prompt',8],['studio-command',t('Lệnh cài qua VAS','VAS install command'),3]]) {
      const area = fieldValue(handoff,label,id,'',65536,rows);
      area.readOnly = true;
      button(handoff,t('Sao chép ','Copy ')+label,async()=>{
        if (!area.value) return;
        try {
          await navigator.clipboard.writeText(area.value);
          report(t('Đã sao chép.','Copied.'));
        } catch {
          area.focus();
          area.select();
          report(t('Nội dung đã được chọn để sao chép.','Text selected for copying.'));
        }
      });
    }
  }
  function render() {
    byId('studio-sections').hidden = !project;
    renderProjects();
    renderEditor();
    renderHandoff();
    updateHandoff();
  }
  try {
    storage = localStorage;
    document.documentElement.lang = en?'en':'vi';
    const langLink = byId('studio-language');
    const alternate = new URL(location.href);
    alternate.searchParams.set('lang',en?'vi':'en');
    langLink.href = alternate.href;
    langLink.textContent = en?'VI':'EN';
    langLink.hreflang = en?'vi':'en';
    for (const [target, label] of [['studio-projects',t('Dự án','Projects')],
      ['studio-editor',t('Tiến độ','Progress')],['studio-handoff',t('Bàn giao','Handoff')]]) {
      byId('studio-sections').append(element('a',label,{href:'#'+target}));
    }
    byId('studio-remix').href = en?'../en/remix/':'../remix/';
    const theme = byId('studio-theme');
    theme.setAttribute('aria-label',t('Đổi giao diện','Toggle theme'));
    function applyTheme(value) {
      document.documentElement.dataset.theme = value;
      theme.setAttribute('aria-pressed',String(value==='dark'));
    }
    applyTheme(storage.getItem('vas-theme')==='dark'?'dark':'light');
    theme.onclick = ()=>applyTheme(document.documentElement.dataset.theme==='dark'?'light':'dark');
    const response = await fetch('../skills.min.json');
    if (!response.ok) throw Error('Catalog unavailable');
    catalog = new Set((await response.json()).map(skill=>skill.id));
    try {
      const checks = await fetch('./checks.json',{cache:'no-cache'});
      if (checks.ok) rubrics = await checks.json();
    } catch { /* Older builds can still open existing projects. */ }
    const remix = params.get('remix');
    if (params.get('handoff') === '1') {
      const raw = sessionStorage.getItem('vas-studio-handoff-v1');
      if (!raw) throw Error('Workflow transfer unavailable');
      const {flow,goal} = JSON.parse(raw);
      project = studio.create(flow,crypto.randomUUID(),catalog);
      project.goal = typeof goal === 'string' ? goal.slice(0,4000) : '';
      sessionStorage.removeItem('vas-studio-handoff-v1');
      report(t('Quy trình đã được chuyển vào Studio. Chọn Lưu dự án để lưu trên máy.',
        'Workflow loaded in Studio. Select Save project to keep it locally.'));
    } else if (params.has('template')) {
      const response = await fetch('./template-workflows.json');
      if (!response.ok) throw Error('Template workflows unavailable');
      const templates = await response.json();
      const slug = params.get('template');
      if (!Object.hasOwn(templates,slug)) throw Error('Unknown template');
      const entry = templates[slug][en?'en':'vi'];
      const target = params.get('agent');
      const flow = {...entry.flow,target:studio.targets.includes(target)?target:entry.flow.target};
      project = studio.create(flow,crypto.randomUUID(),catalog);
      project.goal = entry.goal;
      report(t('Mẫu giao diện đã sẵn sàng trong Studio.', 'Template ready in Studio.'));
    } else if (remix !== null) {
      const data = await fetch('./remix-workflows.json');
      if (!data.ok) throw Error('Remix templates unavailable');
      const templates = await data.json();
      if (!Object.hasOwn(templates,remix)) throw Error('Unknown Remix template');
      const template = templates[remix][en?'en':'vi'];
      const target = params.get('agent');
      const flow = {...template.flow,target:studio.targets.includes(target)?target:'antigravity'};
      project = studio.create(flow,crypto.randomUUID(),catalog);
      project.goal = template.goal.slice(0,4000);
      try {
        const transfer = JSON.parse(sessionStorage.getItem('vas-studio-remix-v1'));
        if (transfer?.slug === remix && transfer.lang === template.flow.language && typeof transfer.goal === 'string') {
          project.goal = transfer.goal.slice(0,4000);
          sessionStorage.removeItem('vas-studio-remix-v1');
        }
      } catch { /* Use the public template if the browser blocks session storage. */ }

      report(t('Mẫu Remix đã sẵn sàng. Chọn Lưu dự án để lưu trên máy.',
        'Remix template ready. Select Save project to keep it locally.'));
    } else {
      const entries = studio.list(storage,catalog);
      const recent = entries.find(item=>item.current.id===storage.getItem(activeKey)) || entries[0];
      if (recent) open(recent);
    }
    render();
    byId('studio-body').hidden = false;
  } catch {
    report(t('Chưa mở được Studio. Kiểm tra kết nối hoặc quyền lưu dữ liệu của trình duyệt.',
      'Studio could not open. Check connectivity or browser storage access.'));
  }
})();
