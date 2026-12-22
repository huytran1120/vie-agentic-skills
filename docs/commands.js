/* Homepage navigation and local command search. Reuse the catalog's loaded index. */
window.VASCommands = function ({ state, normalize, openSkill, focusSearch, skillBase }) {
  const get = id => document.getElementById(id);
  const rail = get('rail'), dialog = get('commands'), input = get('cmd-query');
  const list = get('cmd-list'), menu = get('mobile-menu'), toggle = get('menu-toggle');
  const label = (vi, en) => state.language === 'en' ? en : vi;
  const key = /Mac|iPhone|iPad/.test(navigator.platform) ? '⌘ K' : 'Ctrl K';
  const icons = {
    home:'M3 10 12 3l9 7v11h-6v-7H9v7H3Z',
    library:'M4 4v16M9 4v16m5-15 6 14',
    pack:'M12 2 2 7v10l10 5 10-5V7ZM2 7l10 5 10-5M12 12v10',
    remix:'M4 7h15l-4-4m5 14H5l4 4M20 7v4M4 17v-4',
    arena:'M4 3h5v18H4zm11 0h5v18h-5z',
    shield:'M12 2 3 6v5q0 7 9 11 9-4 9-11V6ZM8 11l3 3 5-5',
    studio:'M3 5h18v14H3ZM3 10h18M9 10v9',
    folder:'M2 6h8l2 2h10v12H2Z',
    book:'M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14',
    grid:'M3 3h7v7H3zm11 0h7v7h-7zM3 14h7v7H3zm11 0h7v7h-7z',
    seek:'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0Zm-2 5 6 6',
    fold:'M2 4h20v16H2ZM9 4v16m8-11-3 3 3 3',
    code:'M4 6l6 6-6 6m9-1h7'
  };
  function icon(name) {
    const svg = document.createElementNS('http://www.w3.org/2000/svg','svg');
    svg.setAttribute('viewBox','0 0 24 24');
    svg.setAttribute('class','icon');
    svg.setAttribute('aria-hidden','true');
    const path = document.createElementNS(svg.namespaceURI,'path');
    path.setAttribute('d',icons[name]);
    svg.append(path);
    return svg;
  }
  function closeMenu() {
    if (!menu.hidden) toggle.click();
  }
  function workspace() {
    if (state.selected) focusSearch();
    const button = get('workspace-toggle');
    if (button.getAttribute('aria-expanded') !== 'true') button.click();
    button.focus();
    button.scrollIntoView({block:'center'});
  }
  function actions() {
    const en = state.language === 'en';
    const base = skillBase === '..' ? '../_site/' : './';
    const url = page => base + (en && page !== 'studio' ? 'en/' : '') + page + '/?lang=' + state.language + '&agent=' + state.target;
    return [
      ['home',label('Trang chủ','Home'),'#main-content'],
      ['library',label('Thư viện skill','Skill library'),'#catalog'],
      ['pack',label('Bộ skill','Starter packs'),url('packs')],
      ['remix','Remix',url('remix')],
      ['arena','Arena',url('arena')],
      ['shield','Trust',url('trust')],
      ['studio','VAS Studio',url('studio')],
      ['folder',label('Góc cá nhân','My Workspace'),workspace],
      ['grid','Showcase','#showcase'],
      ['book','Blog',url('blog')],
      ['code',label('Cài đặt','Quickstart'),'#quickstart']
    ];
  }
  const shortcut = document.createElement('button');
  shortcut.id = 'cmd-open';
  shortcut.setAttribute('aria-haspopup','dialog');
  shortcut.setAttribute('aria-keyshortcuts','Control+k Meta+k');
  shortcut.onclick = open;
  get('language-toggle').before(shortcut);
  let folded = false;
  try { folded = localStorage.getItem('vas-rail') === 'compact'; } catch {}
  const fold = document.createElement('button');
  fold.append(icon('fold'));
  function layout() {
    document.body.classList.toggle('compact-rail', folded);
    fold.title = folded ? label('Mở rộng','Expand sidebar') : label('Thu gọn','Collapse sidebar');
    fold.setAttribute('aria-label',fold.title);
    fold.setAttribute('aria-expanded',String(!folded));
  }
  fold.onclick = () => {
    folded = !folded;
    layout();
    try { localStorage.setItem('vas-rail',folded ? 'compact' : 'full'); } catch {}
  };
  function entry([name, title, target]) {
    const el = document.createElement(typeof target === 'string' ? 'a' : 'button');
    el.title = title;
    el.setAttribute('aria-label',title);
    el.append(icon(name),document.createTextNode(title));
    if (typeof target === 'string') {
      el.href = target;
      if (target.startsWith('#')) {
        el.dataset.libraryLink = '';
        if ((state.selected ? '#catalog' : location.hash || '#main-content') === target) el.setAttribute('aria-current','location');
      }
    } else el.onclick = () => { closeMenu(); target(); };
    return el;
  }
  function render() {
    const title = label('Tìm skill hoặc lệnh','Search skills or commands');
    get('cmd-title').textContent = title;
    input.placeholder = title + '…';
    shortcut.title = title;
    shortcut.setAttribute('aria-label',title);
    const hint = document.createElement('kbd');
    hint.textContent = key;
    shortcut.replaceChildren(icon('seek'),document.createTextNode(title),hint);
    const items = actions();
    const nav = document.createElement('nav');
    nav.setAttribute('aria-label',label('Thanh bên','Sidebar'));
    const head = document.createElement('div');
    head.append('VAS / 4.3',fold);
    nav.append(head);
    items.forEach((action,i) => {
      if (i === 6 || i === 8) {
        const group = document.createElement('small');
        group.textContent = i === 6 ? label('Làm việc','Workspace') : label('Tài nguyên','Resources');
        nav.append(group);
      }
      nav.append(entry(action));
    });
    rail.replaceChildren(nav);
    menu.querySelector('.rail-extra')?.remove();
    const extra = document.createElement('div');
    extra.className = 'rail-extra';
    for (const i of [2,5,6,7]) extra.append(entry(items[i]));
    menu.append(extra);
    layout();
  }
  let selected, results;
  function highlight(index) {
    if (!results.length) return;
    list.children[selected]?.setAttribute('aria-selected','false');
    selected = (index + results.length) % results.length;
    const active = list.children[selected];
    active.setAttribute('aria-selected','true');
    input.setAttribute('aria-activedescendant',active.id);
    active.scrollIntoView({block:'nearest'});
  }
  let index;
  function search() {
    const q = normalize(input.value.trim());
    const items = actions().filter(([,name]) => normalize(name).includes(q));
    if (!q || normalize(label('Tìm trong thư viện','Search library')).includes(q)) {
      items.push(['seek',label('Tìm trong thư viện','Search library'),focusSearch]);
    }
    if (q && state.loaded) {
      index ||= state.skills.map(s => [s.id, normalize([s.id,s.name,s.category,...(s.tags || [])].join(' '))]);
      const words = q.split(/\s+/);
      const rank = id => id === q ? 0 : id.startsWith(q) ? 1 : 2;
      for (const [id] of index.filter(([,text]) => words.every(w => text.includes(w)))
        .sort(([a],[b]) => rank(a)-rank(b)).slice(0,12)) {
        items.push(['code',id,() => openSkill(id)]);
      }
    }
    results = items;
    selected = 0;
    input.removeAttribute('aria-activedescendant');
    list.replaceChildren(...items.map((item,i) => {
      const node = entry(item);
      node.id = 'option-' + i;
      node.tabIndex = -1;
      node.setAttribute('role','option');
      node.addEventListener('click',() => dialog.close(),true);
      return node;
    }));
    get('cmd-info').textContent = items.length ? label('↑ ↓ Chọn   ·   Enter Mở','↑ ↓ Select   ·   Enter Open') :
      label('Không có kết quả. Thử tên skill khác.','No matches. Try another skill name.');
    highlight(0);
  }
  function open() {
    if (document.querySelector('dialog[open]') || !get('manual-copy').hidden) return;
    closeMenu();
    input.value = '';
    dialog.showModal();
    search();
  }
  input.oninput = search;
  input.onkeydown = event => {
    if (event.isComposing) return;
    if (['ArrowUp','ArrowDown'].includes(event.key)) {
      event.preventDefault();
      highlight(selected + (event.key === 'ArrowDown' ? 1 : -1));
    }
  };
  dialog.querySelector('form').onsubmit = event => {
    event.preventDefault();
    list.children[selected]?.click();
  };
  get('cmd-close').onclick = () => dialog.close();
  dialog.onclick = event => { if (event.target === dialog) dialog.close(); };
  document.addEventListener('click', e => {
    if (!menu.hidden && !menu.contains(e.target) && !toggle.contains(e.target)) closeMenu();
  });
  window.addEventListener('hashchange',render);
  window.addEventListener('popstate',render);
  new MutationObserver(render).observe(get('detail-view'), {attributes:true, attributeFilter:['hidden']});
  document.body.classList.add('has-rail');
  rail.hidden = false;
  render();
  return { open, render, refresh() { index = null; if (dialog.open) search(); } };
};
