(() => {
  'use strict';
  const studio = document.getElementById('remix-studio');
  const api = globalThis.VASCatalog;
  const lang = document.documentElement.lang;
  const skills = Array.from(studio.querySelectorAll('[data-catalog-skill]'), a => ({ id: a.dataset.catalogSkill }));
  const picker = document.getElementById('remix-agent');
  const install = document.getElementById('remix-install');
  const prompt = document.getElementById('remix-prompt');
  const copy = document.getElementById('remix-copy');
  const status = document.getElementById('remix-status');
  const manual = document.getElementById('remix-manual');
  const label = (vi, en) => lang === 'en' ? en : vi;

  function update() {
    document.getElementById('remix-cli').textContent =
      './vas install ' + skills.map(s => s.id).join(' ') + ' --target ' + picker.value + ' --mode link';
    manual.hidden = true;
    status.textContent = '';
    copy.disabled = !prompt.value.trim();
  }
  async function installation(target) {
    const parts = await Promise.all(skills.map(async skill => {
      const response = await fetch(api.installManifestUrl(skill, studio.dataset.root.slice(0, -1)));
      if (!response.ok) throw new Error('Manifest HTTP ' + response.status);
      api.validateInstallManifest(await response.json(), skill);
      return api.agentInstallPrompt(skill, target, lang);
    }));
    return parts.join('\n\n');
  }
  async function transfer(button) {
    install.disabled = copy.disabled = picker.disabled = true;
    manual.hidden = true;
    const isInstall = button === install;
    const content = isInstall ? installation(picker.value) : Promise.resolve(prompt.value);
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
      copy.disabled = !prompt.value.trim();
    }
  }
  picker.addEventListener('change', update);
  window.addEventListener('pageshow', update);
  prompt.addEventListener('input', () => { if (!install.disabled) update(); });
  install.addEventListener('click', () => transfer(install));
  copy.addEventListener('click', () => transfer(copy));
  update();
  install.disabled = false;
})();
