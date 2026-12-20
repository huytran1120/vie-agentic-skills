(function () {
  'use strict';
  const main = document.getElementById('guide-main');
  const search = document.getElementById('trust-search');
  if (search) {
    const rows = Array.from(main.querySelectorAll('.trust-entry'));
    const state = document.getElementById('trust-filter');
    function filter() {
      let count = 0;
      const term = search.value.trim().toLowerCase();
      for (const row of rows) {
        row.hidden = !row.id.slice(6).toLowerCase().includes(term) || !!state.value && row.dataset.status!==state.value;
        if (!row.hidden) count++;
      }
      document.getElementById('trust-count').textContent = count + ' / ' + rows.length;
    }
    search.addEventListener('input', filter);
    state.addEventListener('change', filter);
    window.addEventListener('hashchange', () => { search.value = ''; state.value = ''; filter(); });
  }
  const toggle = document.getElementById('blog-language');
  const theme = document.getElementById('blog-theme');
  const cleanGuide = main.hasAttribute('data-clean-guide-url');
  const cleanLink = '[data-clean-guide-link]';
  const contextKey = 'vas-guide-context';
  const agents = ['antigravity', 'codex', 'claude', 'cursor', 'windsurf', 'cline', 'copilot', 'all'];
  const params = new URLSearchParams(location.search);
  function savedContext() {
    if (history.state?.vasGuide) return history.state.vasGuide;
    for (const storage of ['sessionStorage', 'localStorage']) {
      try {
        const context = window[storage].getItem(contextKey);
        if (context) return JSON.parse(context);
      } catch (_) { /* Storage can be unavailable. */ }
    }
    return null;
  }
  const singleLang = main.dataset.singleLang === 'en' ? 'en' : (main.dataset.singleLang === 'vi' ? 'vi' : null);
  const isNavToggle = toggle && toggle.tagName === 'A';
  const context = (cleanGuide || singleLang) ? savedContext() : null;
  let saved;
  try { saved = localStorage.getItem('vas-language'); } catch (_) { /* Private storage can be unavailable. */ }
  const defaultLang = singleLang || (main.dataset.defaultLang === 'en' ? 'en' : null);
  let language = singleLang || params.get('lang') || defaultLang || context?.language || saved;
  language = language === 'en' ? 'en' : 'vi';
  const picker = document.getElementById('remix-agent');
  let agent = [params.get('agent'), context?.agent].find(value => agents.includes(value));
  if (picker) {
    agent = agent || 'antigravity';
    picker.value = agent;
    picker.addEventListener('change', () => {
      agent = picker.value;
      applyLanguage();
    });
  }
  document.querySelectorAll('a[data-feedback]').forEach(link => {
    const url = new URL(link.href);
    url.searchParams.set('body', [
      'skill_id: ' + link.dataset.feedback,
      'target_agent: ' + (agent || 'antigravity'),
      '', '## Expected behavior or proposed change', '', '## Steps and actual result',
      '', '<!-- Remove secrets and personal data. Report security issues privately. -->'
    ].join('\n'));
    link.href = url.href;
  });
  function rememberGuideContext(overrideLang) {
    if (!cleanGuide && !singleLang && !document.querySelector(cleanLink)) return;
    const current = { language: typeof overrideLang === 'string' ? overrideLang : language, agent };
    for (const storage of ['sessionStorage', 'localStorage']) {
      try { window[storage].setItem(contextKey, JSON.stringify(current)); }
      catch (_) { /* Explicit URL context still works without storage. */ }
    }
    if (cleanGuide || singleLang) {
      const url = new URL(location.href);
      url.searchParams.delete('lang');
      url.searchParams.delete('agent');
      const previous = history.state?.vasGuide;
      if (url.href !== location.href || previous?.language !== current.language || previous?.agent !== current.agent) {
        history.replaceState({ ...history.state, vasGuide: current }, '', url);
      }
    }
  }
  if (isNavToggle && document.querySelector('[data-arena-report]')) {
    const syncTask = () => {
      const alt = new URL(toggle.href);
      alt.hash = location.hash;
      toggle.href = alt.href;
    };
    syncTask();
    window.addEventListener('hashchange', syncTask);
  }
  function applyLanguage() {
    if (isNavToggle && agent && document.querySelector('[data-remix], [data-arena], [data-arena-report]')) {
      const alt = new URL(toggle.href);
      alt.searchParams.set('agent', agent);
      toggle.href = alt.href;
    }
    document.documentElement.lang = language;
    document.querySelectorAll('[data-language]').forEach(node => { node.hidden = node.dataset.language !== language; });
    const titles = JSON.parse(main.dataset.pageTitles);
    const descriptions = JSON.parse(main.dataset.pageDescriptions);
    document.title = titles[language];
    for (const selector of ['meta[name="description"]', 'meta[property="og:description"]', 'meta[name="twitter:description"]']) document.querySelector(selector).content = descriptions[language];
    for (const selector of ['meta[property="og:title"]', 'meta[name="twitter:title"]']) document.querySelector(selector).content = titles[language].replace(/ — VAS$/, '');
    toggle.textContent = language === 'vi' ? 'EN' : 'VI';
    toggle.lang = language === 'vi' ? 'en' : 'vi';
    toggle.setAttribute('aria-label', language === 'vi' ? 'Switch to English' : 'Chuyển sang tiếng Việt');
    document.querySelector('.guide-nav').setAttribute('aria-label', language === 'vi' ? 'Điều hướng' : 'Navigation');
    const companion = document.querySelector('.guide-companion');
    if (companion) companion.setAttribute('aria-label', language === 'vi' ? 'Skill liên quan' : 'Related skill');
    theme.setAttribute('aria-label', language === 'vi' ? (document.documentElement.dataset.theme === 'dark' ? 'Bật giao diện sáng' : 'Bật giao diện tối') : (document.documentElement.dataset.theme === 'dark' ? 'Switch to light theme' : 'Switch to dark theme'));
    document.querySelectorAll('[data-home], [data-catalog-skill], [data-blog], [data-guide-link]').forEach(link => {
      if (link.matches(cleanLink)) return;
      const url = new URL(link.getAttribute('href'), location.href);
      url.searchParams.set('lang', language);
      if (agent) url.searchParams.set('agent', agent);
      link.href = url.href;
    });
    rememberGuideContext();
  }
  toggle.addEventListener('click', () => {
    const nextLang = language === 'vi' ? 'en' : 'vi';
    try { localStorage.setItem('vas-language', nextLang); } catch (_) { /* Keep in-page switching available. */ }
    if (isNavToggle) {
      rememberGuideContext(nextLang);
      return;
    }
    language = nextLang;
    if (!cleanGuide) {
      const url = new URL(location.href);
      url.searchParams.set('lang', language);
      history.replaceState(history.state, '', url);
    }
    applyLanguage();
  });
  theme.addEventListener('click', () => {
    const dark = document.documentElement.dataset.theme !== 'dark';
    document.documentElement.dataset.theme = dark ? 'dark' : 'light';
    theme.setAttribute('aria-pressed', String(dark));
    applyLanguage();
  });
  window.addEventListener('pageshow', rememberGuideContext);
  applyLanguage();
}());
