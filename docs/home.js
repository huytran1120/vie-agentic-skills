/* Wire the planner into the catalog's existing language, agent and clipboard state. */
(function () {
  'use strict';
  function mount({ state, agents, agentLabel, t, copy, copySkillBatch, focusSearch, skillBase, catalog, openSkill, loadCatalog, loader, restoreContext }) {
    const { workflows } = window.VASWorkflows;
    const byId = id => document.getElementById(id);
    const brief = byId('workflow-brief'), picker = byId('workflow-agent');
    const templates = byId('workflow-templates'), panel = byId('library-panel');
    const result = byId('workflow-result'), heading = byId('workflow-heading'), body = byId('workflow-body');
    const search = byId('search-input');
    const locale = () => Number(state.language === 'en');
    const context = () => '?lang=' + state.language + '&agent=' + state.target;
    const path = route => (skillBase === '..' ? '../_site/' : './') + (locale() ? 'en/' : '') + route + context();
    const studioPath = () => (skillBase === '..' ? '../_site/' : './') + 'studio/' + context();
    let example = null, active = null;
    const norm = s => (s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/g, 'd');
    const words = value => ' ' + norm(value).replace(/[^a-z0-9]+/g,' ').trim() + ' ';
    function templateScore(item, query) {
      if (query.includes(words(item.slug))) return 100;
      return Math.max(0, ...item.topics.filter(topic => query.includes(words(topic)))
        .map(topic => words(topic).trim().split(' ').length + 1));
    }
    const isTemplateRelevant = (template, brief) =>
      ['frontend','portfolio','saas-mvp','design-system'].includes(template) ||
      /\b(landing page|website|web|trang dich|trang web|ung dung|app|dashboard|giao dien)\b/.test(words(brief)) ||
      matchTemplates(brief).length > 0;

    function hideResult() {
      returnSkill = null;
      selectedTemplate = null;
      request++;
      result.hidden = true;
      body.replaceChildren();
    }
    function openLibrary() {
      panel.hidden = false;
      hideResult();
    }
    // Re-open for incoming filters and history changes, but keep a manual
    // collapse across language switches, agent changes and metadata refreshes.
    let filters;
    function updateLibrary() {
      const next = JSON.stringify([state.query, state.category, state.group, state.sources, state.page, state.sort]);
      const filtered = state.query || state.category !== 'all' || state.group !== 'all' ||
        state.sources.length || state.page > 1 || state.sort !== 'recommended';
      if ((state.selected && !returnSkill) || (filters !== next && filtered) || location.hash.startsWith('#collection=')) {
        panel.hidden = false;
      }
      filters = next;
    }
    search.addEventListener('focus', openLibrary);
    search.addEventListener('input', openLibrary);
    byId('close-library').addEventListener('click', () => {
      panel.hidden = true;
      if (location.hash === '#catalog') history.replaceState(history.state, '', location.pathname + location.search);
      brief.focus();
    });
    byId('close-workflow').addEventListener('click', () => {
      hideResult();
      brief.focus();
    });

    const label = (key, values) => t('builder.' + key, values);
    const format = window.VASWorkflowFormat;
    const targets = agents.map(([id]) => id);
    let editor, engine, rows, packs = [], siteTemplates = [], selectedTemplate = null, failed = false, returnSkill, request = 0;
    function matchTemplates(rawBrief) {
      const query = words(rawBrief);
      return siteTemplates.map(item => ({item,score:templateScore(item,query)}))
        .filter(hit => hit.score > 0)
        .sort((a,b) => b.score - a.score)
        .slice(0,4).map(hit => hit.item);
    }
    function buildBrief() {
      return [brief.value.trim(), selectedTemplate?.handoff[state.language]].filter(Boolean).join('\n\n');
    }
    function restoreTemplate() {
      if (!active || active.brief !== brief.value) return;
      for (const item of siteTemplates) {
        const context = item.handoff[active.flow.language];
        if (context && brief.value.endsWith('\n\n' + context)) {
          brief.value = brief.value.slice(0, -(context.length + 2));
          selectedTemplate = item;
          return;
        }
      }
    }
    function prepare() {
      if (rows) return;
      rows = new Map(state.skills.map(skill => [skill.id, skill]));
      engine = window.VASRanking.create(state.skills, catalog, window.VASWorkflows);
      // Optional pack hints must never block a local plan or the first page.
      fetch('./packs.json').then(response => response.ok ? response.json() : []).then(data => {
        if (!Array.isArray(data)) return;
        packs = data;
        engine = window.VASRanking.create(state.skills, catalog, window.VASWorkflows, packs);
      }).catch(() => { /* The compact catalog is sufficient offline. */ });
      const tplUrl = (skillBase === '..' ? '../_site/' : './') + 'templates.json';
      fetch(tplUrl).then(response => response.ok ? response.json() : []).then(data => {
        if (!Array.isArray(data)) return;
        siteTemplates = data.filter(item => item && typeof item.slug === 'string' && typeof item.name === 'string' && Array.isArray(item.topics) && item.handoff);
        restoreTemplate();
        if (!result.hidden && editor && isTemplateRelevant(editor.value.template, brief.value) &&
            !body.querySelector('button[aria-busy="true"]')) render();
      }).catch(() => { /* Templates remain optional offline or in unit tests. */ });
    }
    function element(tag, className, text) {
      const node = document.createElement(tag);
      if (className) node.className = className;
      if (text !== undefined) node.textContent = text;
      return node;
    }
    function button(parent, text, action, style = 'button secondary') {
      const node = element('button', style, text);
      node.type = 'button';
      node.addEventListener('click', () => action(node));
      parent.append(node);
      return node;
    }
    function control(parent, key, action, text, id) {
      const node = button(parent, text || label(key), action, 'step-control');
      node.dataset.edit = key;
      if (id) {
        node.title = label(key) + ' · ' + id;
        node.setAttribute('aria-label', node.title);
      }
      return node;
    }
    const taskKeys = {
      'nextjs-best-practices':'next', 'stripe-integration':'checkout', 'paypal-integration':'checkout',
      'payment-integration':'checkout', 'postgres-schema-design':'db', 'fastapi-pro':'api',
      playwright:'test', 'webapp-testing':'test', 'docker-expert':'container', 'github-actions':'ci'
    };
    const instructions = new Map(Object.values(workflows).flatMap(flow => flow.steps.map(row => [row[0], row])));
    function task(id, template) {
      const entry = workflows[template]?.steps.find(row => row[0] === id);
      if (entry) return entry[locale()+1];
      if (taskKeys[id]) return label(taskKeys[id]);
      // Some skills (e.g. HTML) belong to several unrelated templates.
      if (id !== 'html' && instructions.has(id)) return instructions.get(id)[locale()+1];
      return label('apply');
    }
    function edit(change, index, key = 'replace') {
      workspace.close();
      change();
      failed = false;
      render();
      const item = body.querySelectorAll('li')[index];
      const focus = item?.querySelector('[data-edit="'+key+'"]:enabled') || item?.querySelector('a') ||
        body.querySelector('[data-edit="add"]') || heading;
      focus.focus();
    }
    function openSearch(trigger, at) {
      body.querySelector('.step-picker')?.remove();
      const box = element('div','step-picker');
      const input = element('input');
      input.id = 'step-search';
      input.type = 'search';
      input.autocomplete = 'off';
      input.maxLength = 120;
      input.placeholder = label('search');
      input.setAttribute('aria-label', label('search'));
      const matches = element('div','step-matches');
      const close = () => { box.remove(); trigger.focus(); };
      box.append(input);
      button(box,label('cancel'),close,'text-button');
      box.append(matches);
      const { steps } = editor.value;
      const selected = new Set(steps.map(s=>s.id));
      const current = steps[at];
      const suggested = new Set(current?.alternatives || []);
      const related = packs.filter(p => current ? p.skills.includes(current.id) : p.skills.some(id => selected.has(id)));
      for (const pack of related) for (const id of pack.skills) suggested.add(id);
      if (current) {
        for (const skill of engine.search(current.id.split('-')[0])) suggested.add(skill.id);
      }
      for (const id of ['webapp-testing','code-review','seo','frontend-design','docker-expert']) suggested.add(id);
      function show() {
        const options = input.value.trim() ? engine.search(input.value) : [...suggested].map(id => rows.get(id));
        matches.replaceChildren();
        for (const s of options.filter(s=>s && !selected.has(s.id)).slice(0,6)) {
          const pick = button(matches, s.id, () => edit(() => current ?
            editor.replace(at,s.id) : editor.add(s.id),at), 'pick-skill');
          pick.dataset.pick = s.id;
          pick.append(element('small','',s.description));
        }
        if (!matches.childElementCount) matches.append(element('p','',label('empty')));
      }
      input.addEventListener('input',show);
      box.addEventListener('keydown', event => {
        if (event.key === 'Escape') { event.preventDefault(); close(); }
        if (event.key === 'Enter' && event.target === input && !event.isComposing) {
          event.preventDefault(); matches.querySelector('button')?.click();
        }
      });
      if (current) trigger.closest('li').append(box);
      else trigger.parentElement.after(box);
      show();
      input.focus();
    }
    function stepItem(step, index, spec) {
      const {id,reason} = step;
      const item = element('li'), main = element('div','step-main');
      const link = element('a','',id);
      link.href = './' + context() + '&skill=' + encodeURIComponent(id);
      link.addEventListener('click', event => {
        if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || event.button) return;
        event.preventDefault();
        returnSkill = id;
        openSkill(id);
      });
      const detail = element('details','step-detail');
      detail.append(element('summary','',label('why')));
      const source = element('p','',label('requirements'));
      detail.append(element('p','',label(reason)),source);
      detail.addEventListener('toggle',async () => {
        if (!detail.open) return;
        let skill = rows.get(id);
        try { skill = await loader.detail(state.skills,id) || state.skills.find(s=>s.id===id) || skill; }
        catch { /* Retain the catalog summary and link to the local runbook. */ }
        const provenance = [skill.source_repo || skill.source || 'VAS',skill.author,skill.license].filter(Boolean);
        source.textContent = label('source') + ' · ' + provenance.join(' · ') + '. ' + label('requirements');
      });
      const available = rows.has(id);
      main.append(available ? link : element('strong','',id), element('p','',spec.steps[index].task));
      if (available) main.append(detail);
      const tools = element('div','step-tools');
      const move = (delta,key) => edit(()=>editor.move(index,index+delta),index+delta,key);
      control(tools,'up',()=>move(-1,'up'),'↑',id).disabled = index === 0;
      control(tools,'down',()=>move(1,'down'),'↓',id).disabled = index === spec.steps.length-1;
      control(tools,'replace',node=>openSearch(node,index),null,id);
      control(tools,'remove',()=>edit(()=>editor.remove(index),index),'×',id);
      item.append(main, tools);
      return item;
    }
    function payment(steps) {
      const box = element('div','payment-choice');
      box.append(element('p','',label('payment')));
      const actions = element('div','plan-actions');
      const position = steps.findIndex(step => ['seo','webapp-testing','playwright'].includes(step.id));
      for (const [id,text] of [['stripe-integration','Stripe'],['paypal-integration','PayPal'],['payment-integration',label('other')],['',label('later')]]) {
        if (id && (steps.length >= format.limit || !rows.has(id) || steps.some(s=>s.id===id))) continue;
        const at = position < 0 ? steps.length : position;
        button(actions,text,()=>edit(()=>editor.payment(id,at),at)).dataset.payment = id;
      }
      box.append(actions); body.append(box);
    }
    function outputs(spec, template) {
      const effectiveBrief = buildBrief();
      const { command, prompt } = format.compile(spec,effectiveBrief,rows,targets);
      const selected = spec.steps.map(s=>rows.get(s.skill));
      const onFailure = () => { failed = true; render(); };
      const relevantTemplates = isTemplateRelevant(template, brief.value);
      const matches = relevantTemplates ? matchTemplates(brief.value) : [];
      if (matches.length) {
        const section = element('section','tpl-suggest');
        section.setAttribute('aria-label',t('home.templatesHeading'));
        const head = element('div','tpl-suggest-head');
        head.append(element('strong','',t('home.templatesHeading')));
        const allLink = element('a','text-link',t('home.browseTemplates'));
        allLink.href = path('templates/');
        head.append(allLink);
        const hint = element('p','tpl-suggest-hint',selectedTemplate
          ? t('home.templatePicked',{name:selectedTemplate.name})
          : t('home.templatesHint'));
        const grid = element('div','tpl-suggest-grid');
        for (const item of matches) {
          const card = element('div','tpl-suggest-card');
          const activePick = selectedTemplate?.slug === item.slug;
          const pick = element('button','tpl-suggest-pick');
          pick.type = 'button';
          pick.dataset.templatePick = item.slug;
          pick.setAttribute('aria-pressed',String(activePick));
          const rowTop = element('span','tpl-suggest-title',item.name);
          rowTop.append(element('span','tpl-suggest-style',item.style));
          const rawDesc = (locale() ? item.en : item.vi) || '';
          const shortDesc = rawDesc.length > 74 ? rawDesc.slice(0,73).trimEnd() + '…' : rawDesc;
          const image = element('img','tpl-suggest-preview');
          image.src = (skillBase === '..' ? '../_site/' : './') + item.preview_img;
          image.alt = '';
          image.loading = 'lazy';
          pick.append(image,rowTop,element('small','',shortDesc));
          pick.addEventListener('click',()=>{
            selectedTemplate = activePick ? null : item;
            render();
            body.querySelector(`[data-template-pick="${item.slug}"]`)?.focus({preventScroll:true});
          });
          const detail = element('a','tpl-suggest-link',t('home.templateDemo'));
          detail.href = path('templates/' + item.slug + '/');
          card.append(pick,detail);
          grid.append(card);
        }
        section.append(head,hint,grid);
        body.append(section);
      }
      const cli = element('div','plan-command');
      cli.append(element('code','',command));
      button(cli,t('home.install'),node=>copySkillBatch(selected,node,'',{command,onFailure})).disabled = failed;
      const actions = element('div','plan-actions');
      const agent = agentLabel(agents.find(([id]) => id === state.target));
      button(actions,t('home.combined',{agent}),node=>copySkillBatch(selected,node,prompt,{onFailure}),'button primary').disabled = failed;
      button(actions,t('home.task'),node=>copy(prompt,node,t('copy.prompt')));
      if (template) {
        const demo = element('a','text-link',t('home.demo'));
        demo.href = path('remix/' + template + '/');
        actions.append(demo);
      }
      if (relevantTemplates && !matches.length) {
        const tplLink = element('a','text-link',t('home.browseTemplates'));
        tplLink.href = path('templates/');
        actions.append(tplLink);
      }
      const openStudio = element('a','text-link',locale() ? 'Open in Studio →' : 'Mở trong Studio →');
      openStudio.href = studioPath() + '&handoff=1';
      openStudio.addEventListener('click', event => {
        try {
          sessionStorage.setItem('vas-studio-handoff-v1', JSON.stringify({flow:spec, goal:effectiveBrief}));
        } catch {
          event.preventDefault();
          heading.textContent = locale() ? 'Enable session storage to open this workflow in Studio.' : 'Bật lưu trữ phiên để mở quy trình này trong Studio.';
        }
      });
      actions.append(openStudio);
      const note = element('p','',failed ? label('blocked') : label('prompt',{count:selected.length}));
      if (failed) {
        note.setAttribute('role','alert');
        button(note,label('retry'),()=>{ failed=false; render(); body.querySelector('.plan-actions .primary').focus(); },'text-button');
      }
      body.append(cli,actions,note);
    }
    function render() {
      body.replaceChildren();
      if (!editor) return;
      const {template,steps,needsPayment} = editor.value;
      heading.textContent = active?.flow.title || (template ? workflows[template].name[locale()] : label('custom'));
      if (!steps.length && !needsPayment && !editor.canUndo) {
        heading.textContent = t(brief.value.trim() ? 'home.nomatch' : 'home.choose');
        body.append(element('p','',t('home.help')));
        const choices = element('div','plan-actions');
        for (const [id, flow] of Object.entries(workflows)) button(choices, flow.name[locale()], () => choose(id));
        button(choices, t('search.action'), focusSearch);
        body.append(choices);
      }
      const spec = { schema:'vas-workflow',version:1,title:heading.textContent,language:state.language,target:state.target,
        steps:steps.map(s=>({skill:s.id, task:s.task || s.instructions?.[locale()] || task(s.id,s.origin)})) };
      if (steps.length && editor.value.unresolved) body.append(element('p','',label('partial')));
      if (steps.length) {
        const list = element('ol','step-list');
        steps.forEach((step,index)=>list.append(stepItem(step,index,spec)));
        body.append(list);
      }
      if (needsPayment) payment(steps);
      const bar = element('div','edit-bar');
      control(bar,'add',node=>openSearch(node,steps.length),'+ ' + label('add')).disabled =
        steps.length >= format.limit || needsPayment;
      if (editor.canUndo) control(bar,'undo',()=>edit(()=>editor.undo(),0));
      body.append(bar);
      if (!steps.length || needsPayment) return;
      control(bar,'save',()=>workspace.save(spec,active,buildBrief()),locale()?'Save to Workspace':'Lưu vào Workspace');
      if (steps.some(step=>!rows.has(step.id))) {
        body.append(element('p','',locale()?'Draft only. Replace or remove unavailable skills before copying.':
          'Bản nháp. Hãy thay hoặc xóa skill không còn trong thư viện trước khi sao chép.'));
        return;
      }
      if (!failed) control(bar,'export',()=>{
        const link = element('a');
        const blob = new Blob([JSON.stringify(spec,null,2)],{type:'application/json'});
        link.href = URL.createObjectURL(blob);
        link.download = 'vas-workflow.json';
        link.click();
        setTimeout(()=>URL.revokeObjectURL(link.href),1000);
      });
      outputs(spec,template);
    }
    async function choose(id) {
      workspace.close();
      active = null;
      selectedTemplate = null;
      const token = ++request;
      if (!state.loaded) {
        result.hidden = false;
        heading.textContent = label('loading');
        body.replaceChildren();
        const ready = await loadCatalog();
        if (token !== request || !ready) return;
      }
      prepare();
      if (id && (example || !brief.value.trim())) {
        example = id;
        brief.value = workflows[id].example[locale()];
      }
      const plan = id ? {template:id,steps:workflows[id].steps.map(([id])=>({id,reason:'template'}))} : engine.suggest(brief.value);
      if (plan.steps.length > format.limit || plan.steps.some(s=>!rows.has(s.id))) {
        editor = null;
        result.hidden = false;
        heading.textContent = t('home.nomatch');
        body.replaceChildren(element('p','',label('limit')));
        button(body,t('search.action'),focusSearch);
        return;
      }
      failed = false;
      if (plan.template) {
        plan.steps = plan.steps.map(step => ({...step, origin:plan.template}));
      }
      editor = window.VASWorkflowBuilder.create(plan,rows);
      render();
      result.hidden = false;
      heading.focus({ preventScroll: true });
      result.scrollIntoView({block:result.offsetHeight > window.innerHeight - 100 ? 'start' : 'nearest'});
    }
    function generate() {
      if (!brief.value.trim() && state.query) return focusSearch();
      if (editor) {
        result.hidden = false;
        render();
        heading.focus();
      } else choose(null);
    }
    function restoreFocus(id) {
      if (returnSkill !== id || result.hidden) return false;
      const link = [...body.querySelectorAll('li a')].find(item=>item.textContent===id);
      link?.focus({preventScroll:true});
      return !!link;
    }
    brief.addEventListener('input', () => {
      editor = example = active = selectedTemplate = null;
      workspace.close();
      hideResult();
    });
    brief.addEventListener('keydown', event => {
      if (event.key === 'Enter' && !event.isComposing && !event.shiftKey) {
        event.preventDefault();
        generate();
      }
    });
    document.querySelectorAll('[data-example]').forEach(node => {
      node.addEventListener('click', () => choose(node.dataset.example));
    });
    templates.addEventListener('change', () => {
      if (templates.value) choose(templates.value);
      templates.value = '';
    });
    const workspace = window.VASWorkspace.mount({
      state,targets,path,studioPath,openSkill,element,button,loadCatalog,
      saved(item) { active=item; render(); },
      removed(item) {
        if (active?.id===item.id) active=null;
      },
      restore(item) {
        hideResult();
        example = null;
        failed = false;
        active = item;
        prepare();
        const {flow} = item;
        restoreContext(flow.language,flow.target);
        brief.value = item.brief;
        restoreTemplate();
        const steps = flow.steps.map(({skill,task})=>({id:skill,task,reason:'manual'}));
        // Retired IDs are editable drafts. Only live catalog IDs reach outputs().
        const allowed = new Set([...rows.keys(),...steps.map(step=>step.id)]);
        editor = window.VASWorkflowBuilder.create({steps},allowed);
        result.hidden = false;
        render();
        heading.focus();
        result.scrollIntoView({block:'start'});
      }
    });
    function sync() {
      workspace.sync();
      picker.replaceChildren(...agents.map(agent => new Option(agentLabel(agent), agent[0])));
      picker.value = state.target;
      templates.replaceChildren(new Option(t('home.choose'), ''),
        ...Object.entries(workflows).map(([id, flow]) => new Option(flow.name[locale()], id)));
      document.querySelectorAll('[data-home-path]').forEach(link => { link.href = path(link.dataset.homePath); });
      document.querySelectorAll('[data-studio-link]').forEach(link => { link.href = studioPath(); });
      if (example) brief.value = workflows[example].example[locale()];
      if (!result.hidden) render();
    }
    updateLibrary();
    return { sync, openLibrary, updateLibrary, generate, restoreFocus };
  }
  window.VASHome = { mount };
})();
