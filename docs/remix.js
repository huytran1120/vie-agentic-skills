(() => {
  'use strict';
  const studio = document.getElementById('remix-studio');
  const api = globalThis.VASCatalog;
  const lang = document.documentElement.lang;
  const label = (vi, en) => lang === 'en' ? en : vi;
  const notice = document.getElementById('remix-notice');
  const saveButtons = document.querySelectorAll('[data-save]');
  const savedFilter = document.getElementById('remix-saved');
  const allFilter = document.getElementById('remix-all');
  const storageKey = 'vas-remix-saved-v1';

  function readSaved() {
    return globalThis.VASWorkspaceStore.read('remix') || new Set();
  }
  function refresh() {
    const saved = readSaved();
    saveButtons.forEach(button => {
      button.hidden = false;
      button.setAttribute('aria-pressed', saved.has(button.dataset.save));
    });
    if (!savedFilter) return;
    const onlySaved = savedFilter.getAttribute('aria-pressed') === 'true';
    document.querySelector('.remix-grid').classList.toggle('filtered', onlySaved);
    let count = 0;
    document.querySelectorAll('[data-item]').forEach(card => {
      const marked = saved.has(card.dataset.item);
      if (marked) count++;
      card.hidden = onlySaved && !marked;
    });
    savedFilter.querySelector('span').textContent = count;
    document.getElementById('remix-empty').hidden = !onlySaved || count > 0;
  }
  saveButtons.forEach(button => button.addEventListener('click', () => {
    const saved = readSaved();
    const id = button.dataset.save;
    const remove = saved.has(id);
    try {
      globalThis.VASWorkspaceStore.mark('remix',id,!remove);
    } catch (_) {
      notice.textContent = label('Trình duyệt đang chặn lưu mẫu.', 'Browser storage is unavailable.');
      return;
    }
    notice.textContent = remove ? label('Đã bỏ lưu.', 'Bookmark removed.') : label('Đã lưu trong trình duyệt này.', 'Saved in this browser.');
    refresh();
    if (button.closest('[hidden]')) savedFilter?.focus();
  }));
  window.addEventListener('pageshow', refresh);
  window.addEventListener('storage', e => { if (!e.key || e.key === storageKey) refresh(); });
  refresh();
  if (!studio) {
    document.querySelector('.remix-bar').hidden = false;
    for (const filter of [allFilter, savedFilter]) {
      filter.addEventListener('click', () => {
        allFilter.setAttribute('aria-pressed', filter === allFilter);
        savedFilter.setAttribute('aria-pressed', filter === savedFilter);
        notice.textContent = '';
        refresh();
      });
    }
    return;
  }

  const share = document.getElementById('remix-share');
  const urlField = document.getElementById('remix-url');
  share.hidden = false;
  share.addEventListener('click', async () => {
    const url = document.querySelector('link[rel="canonical"]').href;
    urlField.hidden = true;
    notice.textContent = '';
    if (navigator.share) {
      try {
        await navigator.share({ title: document.title, url });
        return;
      } catch (error) { if (error.name === 'AbortError') return; }
    }
    try {
      await navigator.clipboard.writeText(url);
      notice.textContent = label('Đã sao chép liên kết.', 'Link copied.');
    } catch (_) {
      urlField.hidden = false;
      urlField.value = url;
      urlField.select();
      notice.textContent = label('Sao chép liên kết bên dưới.', 'Copy the link below.');
    }
  });

  const views = studio.querySelectorAll('.remix-switch button');
  studio.querySelector('.remix-switch').hidden = false;
  views.forEach(view => view.addEventListener('click', () => {
    views.forEach(button => {
      const panel = document.getElementById(button.getAttribute('aria-controls'));
      button.setAttribute('aria-pressed', button === view);
      panel.hidden = button !== view;
      if (panel.hidden) panel.querySelector('video')?.pause();
    });
  }));

  const combined = document.getElementById('remix-combined');
  const skills = Array.from(studio.querySelectorAll('[data-catalog-skill]'), a => ({ id: a.dataset.catalogSkill }));
  const picker = document.getElementById('remix-agent');
  const install = document.getElementById('remix-install');
  const prompt = document.getElementById('remix-prompt');
  const copy = document.getElementById('remix-copy');
  const status = document.getElementById('remix-status');
  const manual = document.getElementById('remix-manual');

  function update() {
    document.getElementById('remix-cli').textContent =
      './vas install ' + skills.map(s => s.id).join(' ') + ' --target ' + picker.value + ' --mode link';
    manual.hidden = true;
    status.textContent = '';
    copy.disabled = combined.disabled = !prompt.value.trim();
  }
  async function installation(target) {
    const parts = await Promise.all(skills.map(async skill => {
      const response = await fetch(api.manifestFetchUrl(skill, studio.dataset.root.slice(0, -1), window.location));
      if (!response.ok) throw new Error('Manifest HTTP ' + response.status);
      api.validateInstallManifest(await response.json(), skill);
      return api.agentInstallPrompt(skill, target, lang);
    }));
    return parts.join('\n\n');
  }
  async function transfer(button) {
    const target = picker.value;
    const task = prompt.value;
    install.disabled = copy.disabled = combined.disabled = picker.disabled = true;
    manual.hidden = true;
    const isInstall = button !== copy;
    const content = isInstall ? installation(target).then(setup => {
      if (button === install) return setup;
      const next = label(
        'Chỉ thực hiện yêu cầu sau khi đã xác minh và nạp đủ cả 3 skill. Nếu cần khởi động lại, hãy dừng và hướng dẫn tôi.',
        'Start the task only after verifying and loading all three skills. If a restart is needed, stop and tell me how.'
      );
      return [setup, next, task].join('\n\n');
    }) : Promise.resolve(task);
    status.textContent = isInstall ? label('Đang kiểm tra 3 manifest…', 'Checking 3 manifests…') : '';
    try {
      // Start the clipboard operation during the click for browsers with transient user activation.
      if (navigator.clipboard?.write && window.ClipboardItem) {
        const data = content.then(text => new Blob([text], { type: 'text/plain' }));
        await navigator.clipboard.write([new ClipboardItem({ 'text/plain': data })]);
      } else {
        await navigator.clipboard.writeText(await content);
      }
      status.textContent = label('Đã sao chép. Dán vào agent của bạn.', 'Copied. Paste into your agent.');
    } catch (_) {
      try {
        manual.value = await content;
        manual.hidden = false;
        manual.focus();
        manual.select();
        status.textContent = label('Sao chép phần đã chọn bên dưới.', 'Copy the selected text below.');
      } catch (_) {
        status.textContent = label('Chưa xác minh được manifest. Thử lại hoặc xem lệnh CLI.',
                                   'Could not verify the manifests. Retry or use the CLI instructions.');
      }
    } finally {
      install.disabled = picker.disabled = false;
      copy.disabled = combined.disabled = !prompt.value.trim();
    }
  }
  const studioLink = document.getElementById('remix-to-studio');
  if (studioLink) {
    const updateStudioLink = () => {
      const url = new URL(studioLink.href);
      url.searchParams.set('agent',picker.value);
      studioLink.href = url.href;
    };
    picker.addEventListener('change',updateStudioLink);
    updateStudioLink();
    studioLink.addEventListener('click',()=>{
      try {
        const slug = new URL(studioLink.href).searchParams.get('remix');
        sessionStorage.setItem('vas-studio-remix-v1',JSON.stringify({slug,lang,goal:prompt.value.slice(0,4000)}));
      } catch { /* Studio can still open the public template. */ }
    });
  }
  picker.addEventListener('change', update);
  // A slow embedded preview can finish after a copy. Keep the fallback visible.
  window.addEventListener('pageshow', event => { if (event.persisted) update(); });
  prompt.addEventListener('input', () => { if (!install.disabled) update(); });
  install.addEventListener('click', () => transfer(install));
  combined.addEventListener('click', () => transfer(combined));
  copy.addEventListener('click', () => transfer(copy));
  update();
  install.disabled = false;
})();
