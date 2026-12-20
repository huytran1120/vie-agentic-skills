(() => {
  'use strict';
  const stacks = {
    'Next.js': ['nextjs-best-practices', 'nextjs-app-router-patterns', 'nextjs-seo-indexing', 'nextjs-supabase-auth', 'react-nextjs-development'],
    Python: ['python-patterns', 'python-testing-patterns', 'python-performance-optimization', 'python-packaging', 'async-python-patterns'],
    Tailwind: ['tailwind-design-system', 'tailwind-patterns', 'gas-design-tailwind-responsive', 'gas-design-tailwind-theme-tokens', 'gas-design-tailwind-typography'],
    Postgres: ['postgres-schema-design', 'postgres-best-practices', 'postgres-readonly-queries', 'postgresql-optimization', 'postgresql-cli']
  };
  function match(keys) {
    return [0,1,2,3,4].flatMap(i => keys.map(key => stacks[key][i])).slice(0, 5);
  }
  function shared(hash, ids) {
    if (!hash.startsWith('#collection=')) return [];
    const result = new Set();
    for (const raw of hash.slice(12).split(',').slice(0, 100)) {
      try {
        const id = decodeURIComponent(raw);
        if (ids.has(id)) result.add(id);
      } catch { /* Ignore malformed fragments. */ }
    }
    return [...result];
  }
  function changes(previous, current) {
    if (!previous) return [];
    return Object.keys(current).filter(id => current[id] !== previous[id])
      .map(id => [id, Object.hasOwn(previous, id) ? 'changed' : 'new']);
  }
  if (typeof module !== 'undefined') module.exports = { stacks, match, shared, changes };
  if (typeof document === 'undefined') return;

  function mount({ state, hydrateCatalog, skillManifest, targetFolders, skillBase, escapeHtml: esc, copy, copySkillBatch, toast, openSkill }) {
    const box = document.getElementById('discovery');
    if (!box) return;
    const body = box.querySelector('#discovery-body');
    const label = (vi, en) => state.language === 'vi' ? vi : en;
    const read = key => {
      try { return JSON.parse(localStorage.getItem(key)); } catch { return null; }
    };
    const write = (key, value) => {
      try { localStorage.setItem(key, JSON.stringify(value)); }
      catch { toast(label('Không thể lưu trên trình duyệt này.', 'Browser storage unavailable.')); }
    };
    const saved = new Set(), selected = new Set(), filters = new Set();
    const inventories = new Map();
    let returnTo;
    let index, incoming = [], updates, baseline, page = 1, context;
    const saveButton = id => '<button class="text-button save-skill" data-save-id="' + esc(id) +
      '" aria-pressed="' + saved.has(id) + '" aria-label="' + label('Lưu ', 'Save ') + esc(id) + '">' +
      (saved.has(id) ? label('★ Đã lưu','★ Saved') : label('☆ Lưu','☆ Save')) + '</button>';
    const item = id => '<button class="text-link" data-inspect="' + esc(id) + '">' + esc(id) + '</button>';
    const row = id => '<div class="discover-row">' + item(id) + saveButton(id) + '</div>';
    const button = (id, title) => '<button class="button secondary" id="disc-' + id + '">' + title + '</button>';
    const heading = title => '<h3>' + title + '</h3>';
    function readBookmarks() {
      const ids = globalThis.VASWorkspaceStore.read('skills') || [];
      saved.clear();
      [...ids].filter(id => index.has(id)).slice(0,100).forEach(id => saved.add(id));
    }
    window.addEventListener('storage', event => {
      if (!index || (event.key && event.key !== 'vas-saved')) return;
      readBookmarks();
      render(true);
      for (const el of document.querySelectorAll('#skills-results [data-save-id]')) {
        const active = saved.has(el.dataset.saveId);
        el.setAttribute('aria-pressed',String(active));
        el.textContent = active ? label('★ Đã lưu','★ Saved') : label('☆ Lưu','☆ Save');
      }
    });
    function render(force = false) {
      if (!index) {
        index = new Map(state.skills.map(skill => [skill.id, skill]));
        readBookmarks();
        incoming = shared(location.hash, index);
        box.hidden = false;
        if (incoming.length) {
          box.open = true;
          requestAnimationFrame(() => box.scrollIntoView({block:'start'}));
        }
      }
      const key = state.language + ':' + state.target;
      if (!force && context === key) return;
      context = key;
      const active = document.activeElement;
      const focus = body.contains(active) ? active.id : '';
      box.querySelector('summary').textContent = label('Gợi ý theo công nghệ · Đã lưu ', 'Stack picks · Saved ') + saved.size;
      const packs = (skillBase === '..' ? '../_site/' : './') + (state.language === 'en' ? 'en/packs/' : 'packs/');
      const picks = match([...filters]);
      let html = '<a class="text-link" href="' + packs + '?lang=' + state.language + '&amp;agent=' + state.target + '">' +
        label('Xem các bộ skill theo vai trò →','Browse role-based packs →') + '</a>';
      if (incoming.length) html += heading(label('Bộ được chia sẻ','Shared collection')) + incoming.map(row).join('');
      html += heading(label('Bạn đang dùng công nghệ nào?', 'What are you building with?')) +
        '<div class="discover-row">' + Object.keys(stacks).map((k,i) =>
          '<label><input id="stack-' + i + '" type="checkbox" data-stack="' + k + '" ' +
          (filters.has(k) ? 'checked' : '') + '> ' + k + '</label>').join('') + '</div>' +
        '<div aria-live="polite">' + picks.map(row).join('') + '</div>';
      if (picks.length) html += button('prompt',label('Sao chép prompt cài 5 skill', 'Copy prompt for 5 skills'));
      html += heading(label('Bộ sưu tập trên thiết bị này', 'Saved on this device')) +
        '<p>' + label('Lưu tối đa 100 skill. Chọn 2–3 mục để so sánh.', 'Save up to 100 skills. Select 2–3 to compare.') + '</p>';
      for (const id of saved) {
        html += '<div class="discover-row"><input type="checkbox" aria-label="' + label('So sánh ', 'Compare ') +
          esc(id) + '" id="compare-' + esc(id) + '" data-compare="' + esc(id) + '" ' + (selected.has(id) ? 'checked' : selected.size >= 3 ? 'disabled' : '') +
          '>' + item(id) + saveButton(id) + '</div>';
      }
      if (saved.size) html += '<div class="discover-row">' + button('share', label('Chia sẻ liên kết', 'Share link')) +
        button('export', label('Xuất JSON', 'Export JSON')) + '</div>';
      html += '<div id="disc-compare" aria-live="polite"></div>';
      body.innerHTML = html + '<div id="disc-updates" aria-live="polite"></div>';
      renderComparison();
      renderUpdates();
      if (focus) document.getElementById(focus)?.focus({preventScroll:true});
    }
    function renderComparison() {
      const area = body.querySelector('#disc-compare');
      if (selected.size < 2) { area.innerHTML = ''; return; }
      const folder = state.target === 'all' ? label('7 agent', '7 agents') : targetFolders[state.target];
      area.innerHTML = '<p>' + label('Đích cài đặt', 'Install target') + ' · ' + esc(folder) + '</p><p>' +
        label('Kiểm tra yêu cầu môi trường và agent trong từng runbook.', 'Check runtime and agent requirements in each runbook.') +
        '</p><div class="discover-compare">' + [...selected].map(id => {
          const skill = index.get(id);
          const files = inventories.get(id);
          const deps = files?.filter(path => /(^|\/)(requirements[^/]*\.txt|pyproject\.toml|package\.json|Cargo\.toml|go\.mod|Gemfile|composer\.json)$/i.test(path));
          return '<article>' + item(id) + '<p>' + esc(skill.category) + ' · ' + label('Rủi ro', 'Risk') + ' ' +
            esc(skill.risk || '?') + '</p><p>' + esc(skill.description) + '</p><small>' + esc((skill.tags || []).slice(0,5).join(' · ')) +
            '</small><p>' + label('Giấy phép', 'License') + ' · ' + esc(skill.license || '—') +
            '</p><p>' + label('Quy mô gói', 'Package size') + ' · ' +
            (files ? files.length + label(' tệp', ' files') + ' / ' + files.filter(path => /\.(py|sh|mjs|js|ts|ps1)$/i.test(path)).length + ' scripts' : '…') +
            '</p><p>' + label('Tệp khai báo phụ thuộc', 'Dependency files') + ' · ' +
            (files === undefined ? '…' : files === null ? label('Chưa xác minh', 'Unverified') :
              esc(deps.slice(0,3).join(', ') || label('Không tìm thấy', 'None detected'))) + '</p></article>';
        }).join('') + '</div>';
    }
    function renderUpdates() {
      let html = heading(label('Từ lần mở mục này trước', 'Since you last opened this panel'));
      if (!updates) html += updates === null ? button('retry',label('Thử tải lại','Retry updates')) : '…';
      else if (!updates.length) html += baseline ? label('Chưa có thay đổi.', 'No changes yet.') :
        label('Đã ghi nhận phiên bản hiện tại để so sánh lần tới.', 'Current versions recorded for your next visit.');
      else {
        for (const [id,type] of updates.slice(0,page*10)) html += '<div class="discover-row">' +
          (type === 'new' ? label('Mới','New') : label('Cập nhật','Updated')) + item(id) + '</div>';
        if (updates.length > page*10) html += button('more',label('Xem tiếp','Show more'));
      }
      body.querySelector('#disc-updates').innerHTML = html;
    }
    let loading = false;
    async function revisions() {
      if (!index || !box.open || updates || loading) return;
      loading = true;
      try {
        const response = await fetch((skillBase === '..' ? '../_site' : '.') + '/api/revisions.json');
        if (!response.ok) throw Error();
        const data = await response.json();
        if (!Object.keys(data).length || !Object.values(data).every(v => /^[0-9a-f]{64}$/.test(v))) throw Error();
        baseline = read('vas-revisions');
        updates = changes(baseline, data).filter(([id]) => index.has(id));
        write('vas-revisions', data);
      } catch { updates = null; }
      finally { loading = false; renderUpdates(); }
    }
    box.addEventListener('toggle', revisions);
    window.addEventListener('hashchange', () => {
      if (!index) return;
      incoming = shared(location.hash, index);
      if (incoming.length) { box.open = true; box.scrollIntoView(); }
      render(true);
    });
    body.addEventListener('change', e => {
      const {stack,compare} = e.target.dataset;
      const set = stack ? filters : selected;
      if (e.target.checked) set.add(stack || compare); else set.delete(stack || compare);
      render(true);
      if (compare && selected.size >= 2 && hydrateCatalog) {
        const ids = [...selected];
        const inventoriesLoaded = Promise.all(ids.map(async id => {
          if (inventories.has(id)) return;
          try {
            const manifest = await skillManifest(index.get(id));
            inventories.set(id, manifest.files.map(f => f.path));
          } catch { inventories.set(id, null); }
        }));
        inventoriesLoaded.then(renderComparison);
        hydrateCatalog().then(ok => {
          if (!ok) return;
          index = new Map(state.skills.map(skill => [skill.id, skill]));
          renderComparison();
        });
      }
    });
    document.addEventListener('click', e => {
      const btn = e.target.closest('button');
      if (!btn || !index) return;
      const id = btn.dataset.saveId;
      if (id && index.has(id)) {
        if (!saved.has(id) && saved.size >= 100) return toast(label('Đã lưu 100 skill.', '100 skills already saved.'));
        try { globalThis.VASWorkspaceStore.mark('skills',id,!saved.has(id)); }
        catch { return toast(label('Không thể lưu trên trình duyệt này.', 'Browser storage unavailable.')); }
        readBookmarks();
        if (!saved.has(id)) selected.delete(id);
        const inside = body.contains(btn);
        render(true);
        for (const el of document.querySelectorAll('#skills-results [data-save-id]')) {
          if (el.dataset.saveId !== id) continue;
          el.setAttribute('aria-pressed', String(saved.has(id)));
          el.textContent = saved.has(id) ? label('★ Đã lưu','★ Saved') : label('☆ Lưu','☆ Save');
        }
        if (inside) box.querySelector('summary').focus({preventScroll:true});
        return;
      }
      if (!body.contains(btn)) return;
      if (btn.dataset.inspect) {
        returnTo = btn;
        openSkill(btn.dataset.inspect);
      }
      if (btn.id === 'disc-more') { page++; render(true); }
      if (btn.id === 'disc-retry') revisions();
      if (btn.id === 'disc-prompt') copySkillBatch(match([...filters]).map(id => index.get(id)), btn);
      if (btn.id === 'disc-share') {
        const url = new URL('./', location.href);
        url.searchParams.set('lang', state.language);
        url.searchParams.set('agent', state.target);
        url.hash = 'collection=' + [...saved].map(encodeURIComponent).join(',');
        copy(url.href, btn, label('Đã sao chép liên kết', 'Link copied'));
      }
      if (btn.id === 'disc-export') {
        const a = document.createElement('a');
        a.href = URL.createObjectURL(new Blob([JSON.stringify({agent: state.target, skills: [...saved]}, null, 2)], {type:'application/json'}));
        a.download = 'vas-skills.json';
        a.click();
        setTimeout(() => URL.revokeObjectURL(a.href), 1000);
      }
    });
    function restoreFocus(id) {
      if (returnTo?.dataset.inspect !== id || !box.open) return false;
      const target = returnTo.isConnected ? returnTo : box.querySelector('summary');
      returnTo = null;
      target.focus({preventScroll:true});
      return true;
    }
    return {render, saveButton, restoreFocus};
  }
  globalThis.VASDiscovery = {mount};
})();
