/* Studio project format. Private prompts and selected Memory rules stay in the view. */
(function () {
  'use strict';
  const node = typeof module !== 'undefined' && module.exports;
  const format = node ? require('../workflow-format.js') : globalThis.VASWorkflowFormat;
  const verification = node ? require('./verification.js') : globalThis.VASVerification;
  const targets = ['codex','claude','antigravity','cursor','windsurf','cline','copilot','all'];
  const prefix = 'vas-studio-project-v1:';
  const validText = (value, limit) => typeof value === 'string' && value.length <= limit && !value.includes('\0');
  const validId = value => typeof value === 'string' && /^[a-z0-9-]{1,64}$/.test(value);
  function validate(project, catalog) {
    if (!project || project.schema !== 'vas-studio' || project.version !== 1 || !validId(project.id)
        || !validText(project.goal, 4000) || !Array.isArray(project.progress)) throw Error('Invalid Studio project');
    format.validate(project.flow, catalog, targets);
    if (Object.hasOwn(project,'review')) verification.validate(project.review);
    if (Object.hasOwn(project,'overflow')) verification.measurements(project.overflow,false);
    if (project.progress.length !== project.flow.steps.length || project.progress.some(step =>
      !step || typeof step.done !== 'boolean' || !validText(step.note, 2000) || !validText(step.result, 1000))) {
      throw Error('Invalid Studio progress');
    }
    return project;
  }
  function create(flow, id, catalog) {
    return validate({schema:'vas-studio',version:1,id,goal:'',flow:structuredClone(flow),
      progress:flow.steps.map(()=>({done:false,note:'',result:''}))},catalog);
  }
  const backup = project => JSON.stringify(project);
  function importBackup(text, id, catalog) {
    if (!validText(text, 256000)) throw Error('Invalid backup');
    const source = validate(JSON.parse(text), catalog);
    return { ...create(source.flow,id,catalog), goal:source.goal,
      ...(source.review ? {review:source.review} : {}),
      ...(source.overflow ? {overflow:source.overflow} : {}),
      progress:source.progress.map(({done,note,result})=>({done,note,result})) };
  }
  function readMemory(text) {
    if (!validText(text, 256000)) throw Error('Invalid Memory file');
    const data = JSON.parse(text);
    if (data?.schema !== 'vas-context' || data.version !== 1 || !Array.isArray(data.rules)
        || data.rules.length > 100) throw Error('Invalid Memory file');
    const ids = new Set();
    for (const rule of data.rules) {
      if (!rule || !validId(rule.id) || ids.has(rule.id) || !validText(rule.source,64)
          || !validText(rule.text,4000) || !rule.text.trim() || typeof rule.active !== 'boolean'
          || (rule.expires !== null && !/^\d{4}-\d{2}-\d{2}$/.test(rule.expires))) throw Error('Invalid Memory rule');
      ids.add(rule.id);
    }
    const now = new Date();
    const today = [now.getFullYear(),now.getMonth()+1,now.getDate()].map(x=>String(x).padStart(2,'0')).join('-');
    return data.rules.filter(r=>r.active && (!r.expires || r.expires >= today));
  }
  function handoff(project, selected, catalog, rubric) {
    validate(project,catalog);
    const result = format.compile(project.flow,project.goal,catalog,targets);
    const en = project.flow.language === 'en';
    const progress = project.progress.flatMap(({done,note,result},i)=>
      done || note || result ? [String(i+1)+'. '+[done?(en?'Done':'Đã xong'):(en?'Pending':'Chưa xong'),note,result].filter(Boolean).join(' | ')] : []);
    if (progress.length) result.prompt += '\n\n'+(en?'Project progress':'Tiến độ dự án')+'\n'+progress.join('\n');
    if (project.overflow) result.prompt += '\n\n'+verification.measurements(project.overflow,en);
    if (rubric && project.review?.some(item=>item.state!=='pending'||item.note.trim())) {
      result.prompt += '\n\n'+(en?'Verification':'Kiểm tra kết quả')+' · '+project.flow.target+'\n'+
        verification.feedback(project.review,rubric.criteria,en);
      if (project.review.some(item=>item.state==='fail')) {
        result.prompt = (en?'Update the existing output. Ask for the file if it is missing. Follow the verification notes below.':
          'Sửa trên sản phẩm hiện có. Nếu thiếu tệp, hãy hỏi tôi. Ưu tiên các lỗi trong phần kiểm tra bên dưới.')+'\n\n'+result.prompt;
      }
    }
    if (selected.length) result.prompt += '\n\n'+(en?'Selected context':'Ngữ cảnh đã chọn')+'\n'+selected.map(item=>'- '+item).join('\n');
    return result;
  }
  function list(storage,catalog) {
    return Object.keys(storage).filter(k=>k.startsWith(prefix)).flatMap(key=>{
      try {
        const record = JSON.parse(storage.getItem(key));
        validate(record.current,catalog);
        return [{...record,key}];
      } catch { return []; }
    }).sort((a,b)=>b.updated-a.updated);
  }
  function save(storage,project,catalog,expected) {
    validate(project,catalog);
    const key = prefix + project.id;
    const raw = storage.getItem(key);
    if (raw !== expected) throw Error('Project changed in another tab');
    const old = raw ? JSON.parse(raw) : null;
    if (old && backup(old.current) === backup(project)) return raw;
    const next = JSON.stringify({current:project,previous:old?.current||null,updated:Date.now()});
    storage.setItem(key,next);
    return next;
  }
  const api = {targets,prefix,create,validate,backup,importBackup,readMemory,handoff,list,save};
  if (node) module.exports = api;
  else globalThis.VASStudio = api;
})();
