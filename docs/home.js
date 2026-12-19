/* Wire the planner into the catalog's existing language, agent and clipboard state. */
(function () {
  'use strict';
  function mount({ state, agents, agentLabel, t, copy, copySkillBatch, focusSearch, skillBase }) {
    const { workflows, match, plan } = window.VASWorkflows;
    const byId = id => document.getElementById(id);
    const brief = byId('workflow-brief'), picker = byId('workflow-agent');
    const templates = byId('workflow-templates'), panel = byId('library-panel');
    const result = byId('workflow-result'), heading = byId('workflow-heading'), body = byId('workflow-body');
    const search = byId('search-input');
    const locale = () => Number(state.language === 'en');
    const context = () => '?lang=' + state.language + '&agent=' + state.target;
    const path = route => (skillBase === '..' ? '../_site/' : './') + (locale() ? 'en/' : '') + route + context();
    let active = null;
    let example = null;

    function hideResult() {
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
      if (state.selected || (filters !== next && filtered) || location.hash.startsWith('#collection=')) {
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

    function button(parent, label, action, primary = false) {
      const node = document.createElement('button');
      node.type = 'button';
      node.className = primary ? 'button primary' : 'button secondary';
      node.textContent = label;
      node.addEventListener('click', () => action(node));
      parent.append(node);
    }
    function render() {
      // Replace pending copy buttons too, so the manifest check can reject stale selections.
      body.replaceChildren();
      if (!active) {
        heading.textContent = t(brief.value.trim() ? 'home.nomatch' : 'home.choose');
        const help = document.createElement('p');
        help.textContent = t('home.help');
        body.append(help);
        const choices = document.createElement('div');
        choices.className = 'plan-actions';
        for (const [id, flow] of Object.entries(workflows)) {
          button(choices, flow.name[locale()], () => choose(id));
        }
        button(choices, t('search.action'), focusSearch);
        body.append(choices);
        return;
      }

      const { name, steps, prompt, command } = plan(active, brief.value, state.target, state.language);
      heading.textContent = name;
      const list = document.createElement('ol');
      for (const { id, text } of steps) {
        const item = document.createElement('li'), link = document.createElement('a');
        link.href = './' + context() + '&skill=' + encodeURIComponent(id);
        link.textContent = id;
        const description = document.createElement('p');
        description.textContent = text;
        item.append(link, description);
        list.append(item);
      }
      const cli = document.createElement('div'), code = document.createElement('code');
      cli.className = 'plan-command';
      code.textContent = command;
      cli.append(code);
      button(cli, t('home.install'), node => copy(command, node));
      const actions = document.createElement('div'), demo = document.createElement('a');
      actions.className = 'plan-actions';
      const agent = agentLabel(agents.find(([id]) => id === state.target));
      button(actions, t('home.combined', { agent }), node => copySkillBatch(steps, node, prompt), true);
      button(actions, t('home.task'), node => copy(prompt, node, t('copy.prompt')));
      demo.href = path('remix/' + active + '/');
      demo.textContent = t('home.demo');
      demo.className = 'text-link';
      actions.append(demo);
      const note = document.createElement('p');
      note.textContent = t('home.note');
      body.append(list, cli, actions, note);
    }
    function choose(id) {
      active = id;
      if (id && (example || !brief.value.trim())) {
        example = id;
        brief.value = workflows[id].example[locale()];
      }
      render();
      result.hidden = false;
      heading.focus({ preventScroll: true });
      result.scrollIntoView({ block: 'nearest' });
    }
    function generate() {
      if (!brief.value.trim() && state.query) return focusSearch();
      choose(active || match(brief.value));
    }
    brief.addEventListener('input', () => {
      active = example = null;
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
    function sync() {
      picker.replaceChildren(...agents.map(agent => new Option(agentLabel(agent), agent[0])));
      picker.value = state.target;
      templates.replaceChildren(new Option(t('home.choose'), ''),
        ...Object.entries(workflows).map(([id, flow]) => new Option(flow.name[locale()], id)));
      document.querySelectorAll('[data-home-path]').forEach(link => { link.href = path(link.dataset.homePath); });
      if (example) brief.value = workflows[example].example[locale()];
      if (!result.hidden) render();
    }
    updateLibrary();
    return { sync, openLibrary, updateLibrary, generate };
  }
  window.VASHome = { mount };
})();
