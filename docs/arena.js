(() => {
  'use strict';
  const agents = ['claude', 'codex', 'antigravity'];
  const names = { claude: 'Claude Code', codex: 'Codex', antigravity: 'Antigravity' };
  const schema = 'vas-arena-v1';
  const key = version => schema + ':' + version;

  function parseCard(raw, version) {
    const card = JSON.parse(raw);
    if (card?.schema !== schema || card.version !== version || !card.runs ||
        Object.keys(card.runs).length !== agents.length) throw new Error('Wrong challenge');
    for (const id of agents) {
      const run = card.runs[id];
      if (!run || typeof run.model !== 'string' || run.model.length > 100 ||
          typeof run.proof !== 'string' || run.proof.length > 1200 ||
          !Array.isArray(run.ratings) || run.ratings.length !== 4 ||
          !run.ratings.every(value => ['', '0', '1'].includes(value))) throw new Error('Invalid run');
    }
    return card;
  }

  function points(run) {
    if (!run.model.trim() || !run.proof.trim() || run.ratings.includes('')) return null;
    return run.ratings.filter(value => value === '1').length;
  }

  function compare(card) {
    const scores = agents.map(id => points(card.runs[id]));
    const complete = scores.filter(score => score !== null).length;
    const leaders = complete === agents.length ? agents.filter((_, i) => scores[i] === Math.max(...scores)) : [];
    return { scores, complete, leaders };
  }

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = { parseCard, compare };
    return;
  }
  const root = document.querySelector('[data-arena]');
  if (!root) return;
  const byId = id => document.getElementById(id);
  const language = document.documentElement.lang;
  const t = (vi, en) => language === 'en' ? en : vi;
  const { slug, version } = root.dataset;

  function renderBoard() {
    let count = 0, blocked = false;
    const totals = [0, 0, 0];
    for (const link of root.querySelectorAll('[data-task]')) {
      const tag = link.querySelector('.arena-progress');
      tag.textContent = t('Bắt đầu so sánh', 'Start comparison');
      try {
        const raw = localStorage.getItem(key(link.dataset.version));
        if (!raw) continue;
        const result = compare(parseCard(raw, link.dataset.version));
        tag.textContent = result.complete + t('/3 đã chấm', '/3 scored');
        if (!result.leaders.length) continue;
        tag.textContent += ' · ' + (result.leaders.length > 1 ? t('Đồng điểm', 'Tie') : names[result.leaders[0]]);
        count++;
        result.scores.forEach((score, i) => { totals[i] += score; });
      } catch (_) { blocked = true; }
    }
    agents.forEach((agent, i) => {
      root.querySelector('[data-total="'+agent+'"]').textContent = count ? totals[i]+' / '+(4*count) : '—';
    });
    const info = count
      ? t('Tổng điểm trên '+count+' đề tiếng Việt đã chấm đủ.', 'Total across '+count+' fully scored English challenges.')
      : t('Chỉ tính đề đã lưu và chấm đủ ba agent. Chưa có điểm công khai.', 'Only saved tasks with all three agents count. No public scores.');
    byId('board-status').textContent = info + (blocked ? t(' Không đọc được một số phiếu.', ' Some scorecards are unavailable.') : '');
  }

  if (!slug) {
    window.addEventListener('pageshow', renderBoard);
    window.addEventListener('storage', renderBoard);
    renderBoard();
    return;
  }

  const boxes = agents.map(id => root.querySelector('[data-agent="'+id+'"]'));
  const status = byId('arena-status');
  const form = byId('arena-form');
  const manual = byId('arena-manual');
  const toggle = root.querySelector('[aria-controls="arena-prompt"]');
  toggle.onclick = () => {
    const panel = byId('arena-prompt');
    panel.hidden = !panel.hidden;
    toggle.setAttribute('aria-expanded', !panel.hidden);
    toggle.querySelector('span').textContent = panel.hidden ? t('Xem đề', 'View prompt') : t('Ẩn đề', 'Hide prompt');
  };
  root.querySelectorAll('[data-copy]').forEach(button => {
    button.onclick = async () => {
      const text = button.dataset.copy === 'cli'
        ? button.closest('details').querySelector('code.arena-cmd').textContent
        : byId('arena-prompt').textContent;
      manual.hidden = true;
      const message = byId('copy-status');
      // Keep feedback near the originating control, including on narrow screens.
      (button.dataset.copy === "cli" ? button : button.parentElement).after(message, manual);
      try {
        await navigator.clipboard.writeText(text);
        message.textContent = t('Đã sao chép.', 'Copied.');
      } catch (_) {
        manual.value = text;
        manual.hidden = false;
        manual.focus();
        manual.select();
        message.textContent = t('Sao chép phần đã chọn.', 'Copy the selected text.');
      }
    };
  });

  function readForm() {
    const runs = {};
    boxes.forEach(box => {
      runs[box.dataset.agent] = {
        model: box.querySelector('[data-model]').value,
        proof: box.querySelector('[data-proof]').value,
        ratings: Array.from(box.querySelectorAll('[data-check]'), select => select.value)
      };
    });
    return { schema, version, slug, language, runs };
  }

  function renderScores() {
    const { scores, complete, leaders } = compare(readForm());
    boxes.forEach((box, i) => {
      const rated = scores[i] !== null;
      box.querySelector('.arena-score').textContent = rated ? scores[i]+'/4' : '—';
      const top = leaders.includes(agents[i]);
      box.classList.toggle('arena-top', top);
      box.querySelector('.arena-status').textContent = top ? t('Điểm cao nhất', 'Top score') :
        rated ? t('Đã chấm đủ', 'Scored') : t('Chưa chấm đủ', 'Incomplete');
    });
    const result = byId('arena-verdict');
    if (!leaders.length) {
      result.textContent = complete + t('/3 kết quả đã chấm đủ', '/3 complete results');
    } else {
      const label = leaders.length > 1 ? t('Đồng điểm cao nhất', 'Tied for first') : t('Điểm cao nhất', 'Highest score');
      result.textContent = label + ' · ' + leaders.map(id => names[id]).join(' & ') + ' · ' + Math.max(...scores) + '/4';
    }
  }

  // Only display decoded media or plain text. Never load supplied HTML as a document.
  const previews = boxes.map(box => {
    const input = box.querySelector('input[type=file]');
    const preview = box.querySelector('.arena-preview');
    const empty = preview.firstElementChild;
    const remove = box.querySelector('.arena-remove');
    const error = box.querySelector('.arena-error');
    let url, generation = 0;
    function clear() {
      generation++;
      if (url) URL.revokeObjectURL(url);
      url = null;
      input.value = '';
      preview.replaceChildren(empty);
      remove.hidden = true;
      error.textContent = '';
    }
    remove.onclick = () => { clear(); input.focus(); };
    input.onchange = async () => {
      const file = input.files[0];
      if (!file) return;
      clear();
      const ticket = generation;
      const video = ['video/mp4','video/webm'].includes(file.type);
      const image = ['image/png','image/jpeg','image/webp'].includes(file.type);
      const source = /\.(html|txt|py|md|srt)$/i.test(file.name);
      if ((!video && !image && !source) || file.size > (video ? 100 : image ? 10 : 1) * 1024 * 1024) {
        error.textContent = t('Chọn ảnh ≤10 MB, video ≤100 MB hoặc mã dạng chữ ≤1 MB.',
                              'Choose an image ≤10 MB, video ≤100 MB or text source ≤1 MB.');
        return;
      }
      function fail() {
        if (generation !== ticket) return;
        clear();
        error.textContent = t('Không đọc được tệp.', 'Cannot read this file.');
      }
      if (video || image) {
        const el = document.createElement(video ? 'video' : 'img');
        if (video) { el.controls = true; el.playsInline = true; }
        else el.alt = file.name;
        el.onerror = fail;
        url = URL.createObjectURL(file);
        el.src = url;
        preview.replaceChildren(el);
      } else {
        const text = document.createElement('pre');
        try { text.textContent = await file.text(); } catch (_) { fail(); return; }
        if (generation !== ticket) return;
        text.tabIndex = 0;
        preview.replaceChildren(text);
      }
      remove.hidden = false;
    };
    return clear;
  });

  function fill(card) {
    boxes.forEach((box, i) => {
      const run = card.runs[agents[i]];
      box.querySelector('[data-model]').value = run.model;
      box.querySelector('[data-proof]').value = run.proof;
      box.querySelectorAll('[data-check]').forEach((field, j) => { field.value = run.ratings[j]; });
      previews[i]();
    });
    renderScores();
  }
  form.addEventListener('submit', event => event.preventDefault());
  form.addEventListener('input', event => {
    if (event.target.type === 'file') return;
    status.textContent = t('Có thay đổi chưa lưu.', 'Unsaved changes.');
    renderScores();
  });
  const unavailable = t('Không thể lưu trên máy. Hãy xuất JSON.', 'Storage unavailable. Export JSON instead.');
  byId('arena-save').onclick = () => {
    try {
      localStorage.setItem(key(version), JSON.stringify(readForm()));
      status.textContent = t('Đã lưu phiếu trên trình duyệt này.', 'Saved in this browser.');
    } catch (_) { status.textContent = unavailable; }
  };
  byId('arena-export').onclick = () => {
    const file = new Blob([JSON.stringify(readForm(), null, 2)], { type: 'application/json' });
    const link = document.createElement('a');
    link.href = URL.createObjectURL(file);
    link.download = 'vas-arena-'+slug+'-'+language+'.json';
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 1000);
  };
  byId('arena-import').onchange = async event => {
    const file = event.target.files[0];
    event.target.value = '';
    if (!file) return;
    try {
      if (file.size > 65536) throw new Error('Oversize file');
      const card = parseCard(await file.text(), version);
      if (card.slug !== slug || card.language !== language) throw new Error('Mismatched task');
      if (!confirm(t('Thay nội dung đang xem bằng phiếu nhập? Bản lưu vẫn giữ nguyên.',
                     'Replace the current form? Your saved copy will stay unchanged.'))) return;
      fill(card);
      status.textContent = t('Đã nhập. Chọn Lưu trên máy để giữ phiếu.', 'Imported. Save locally to keep it.');
    } catch (_) { status.textContent = t('JSON không hợp lệ, khác đề hoặc khác ngôn ngữ.', 'Invalid JSON, task or language.'); }
  };
  byId('arena-reset').onclick = () => {
    if (!confirm(t('Xóa phiếu hiện tại và bản lưu của đề này?', 'Clear this form and its saved copy?'))) return;
    form.reset();
    previews.forEach(clear => clear());
    renderScores();
    try {
      localStorage.removeItem(key(version));
      status.textContent = t('Đã xóa phiếu.', 'Scorecard cleared.');
    } catch (_) { status.textContent = unavailable; }
  };
  try {
    const raw = localStorage.getItem(key(version));
    if (raw) fill(parseCard(raw, version));
  } catch (_) { status.textContent = t('Không đọc được phiếu trên máy.', 'Unable to read local scorecard.'); }
  renderScores();
})();
