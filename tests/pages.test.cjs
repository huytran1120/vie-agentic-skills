const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const catalog = require('../docs/catalog.js');
const i18n = require('../docs/i18n.js');
const summaries = require('../docs/skills.min.json');
const metadata = require('../docs/skills.meta.json');
const skills = summaries.map(row => ({ ...row, ...metadata[row.id] }));

test('initial index remains compact and search hydrates the full metadata only once', async () => {
  assert.deepEqual(skills, require('../skills_index.json'));
  assert.ok(require('node:zlib').gzipSync(JSON.stringify(summaries)).length < 310000);
  for (const row of summaries) {
    assert.deepEqual(Object.keys(row).sort(), ['category', 'description', ...(row.has_scripts ? ['has_scripts'] : []), 'id', 'name', 'risk', 'tags']);
    assert.ok(row.description.length <= 75);
  }
  const calls = [];
  const runtime = browserRuntime(async url => {
    calls.push(url);
    return { ok: true, json: async () => url === './skills.min.json' ? summaries : metadata };
  });
  await new Promise(setImmediate);
  assert.deepEqual(calls, ['./skills.min.json']);
  const input = runtime.elements.get('search-input').listeners.get('input');
  input({ target: { value: 'mattpocock/skills' } });
  input({ target: { value: 'mattpocock/skills' } });
  await new Promise(setImmediate);
  assert.deepEqual(calls, ['./skills.min.json', './skills.meta.json']);
  assert.ok(runtime.elements.get('results-status').textContent.includes('35'));
});
const root = path.resolve(__dirname, '..');

test('agent installation prompts use the main Vercel website for manifests', () => {
  const skill = skills.find(row => row.id === 'webapp-testing');
  assert.equal(catalog.installManifestUrl(skill), 'https://vie-agentic-skills.vercel.app/install-manifests/webapp-testing.json');
  for (const language of ['vi', 'en']) {
    const prompt = catalog.agentInstallPrompt(skill, 'codex', language);
    assert.ok(prompt.includes('https://vie-agentic-skills.vercel.app/install-manifests/webapp-testing.json'));
    assert.ok(!prompt.includes('huytran1120.github.io'));
  }
});

test('GitHub Pages migration links preserve catalog state and runbook fragments on Vercel', () => {
  for (const suffix of ['', '?lang=en&q=docker&agent=codex', '?lang=vi&skill=pdf#runbook-verify-and-report']) {
    const location = new URL('https://huytran1120.github.io/vie-agentic-skills/' + suffix);
    assert.equal(catalog.primaryWebsiteUrl(location), 'https://vie-agentic-skills.vercel.app/' + suffix);
  }
  for (const source of ['https://vie-agentic-skills.vercel.app/', 'http://127.0.0.1:8765/docs/', 'https://huytran1120.github.io/other-project/', 'https://huytran1120.github.io/vie-agentic-skills-other/']) {
    assert.equal(catalog.primaryWebsiteUrl(new URL(source)), null, 'Only this project on GitHub Pages should show the migration notice');
  }
});

test('all real skills remain discoverable without filters', () => {
  assert.equal(catalog.filterSkills(skills).length, skills.length);
  assert.equal(new Set(catalog.filterSkills(skills).map(skill => skill.id)).size, skills.length);
});

test('recommendations are real skills, not fictional popularity rankings', () => {
  const sorted = catalog.filterSkills(skills);
  assert.equal(sorted[0].id, 'ui-ux-pro-max');
  assert.equal(sorted[1].id, 'code-review');
  const html = fs.readFileSync(path.join(root, 'docs/index.html'), 'utf8');
  assert.ok(html.includes('không phải xếp hạng lượt tải'));
  assert.ok(!html.includes('125K'));
});

test('source discovery finds all 35 Matt Pocock skills', () => {
  assert.equal(catalog.filterSkills(skills, { query: 'mattpocock/skills' }).length, 35);
  assert.ok(catalog.filterSkills(skills, { query: 'Matt Pocock' }).some(skill => skill.id === 'code-review'));
});

test('multi-token search matches across fields and ignores diacritics', () => {
  const fixtures = [{ id: 'web-test', category: 'testing', description: 'Kiểm thử giao diện', tags: ['browser'], author: 'Huy Trần' }];
  assert.equal(catalog.filterSkills(fixtures, { query: 'kiem thu browser' }).length, 1);
  assert.equal(catalog.filterSkills(fixtures, { query: 'huy tran' }).length, 1);
  assert.equal(catalog.filterSkills(fixtures, { query: 'browser absent' }).length, 0);
});

test('search discovers the localized summaries displayed on real skill cards', () => {
  for (const query of ['kiểm thử', 'kiem thu']) {
    assert.equal(catalog.filterSkills(skills, { query })[0].id, 'webapp-testing');
  }
  assert.ok(catalog.filterSkills(skills, { query: 'giao diện' }).some(skill => skill.id === 'frontend-design'));
  assert.ok(catalog.filterSkills(skills, { query: 'thiết kế' }).some(skill => skill.id === 'ui-ux-pro-max'));
});

test('Vietnamese task search surfaces relevant skills with or without accents', () => {
  const cases = [
    ['phân tích video', 'watch'],
    ['tom tat video', 'watch'],
    ['Mình muốn tóm tắt video YouTube', 'watch'],
    ['Cách phân tích video bằng FFmpeg?', 'watch'],
    ['kiểm thử web', 'webapp-testing'],
    ['thiết kế frontend', 'frontend-design'],
    ['viết DESIGN.md', 'awesome-design-md'],
    ['thêm hiệu ứng React', 'magic-ui'],
    ['tìm component React bằng MCP', '21st-ui'],
    ['so sanh phuong an giao dien', 'superdesign'],
    ['triển khai Docker', 'docker-expert'],
    ['kiểm tra pull request', 'code-review'],
    ['kiểm tra dữ liệu bảng tính', 'xlsx'],
    ['đánh giá skill', 'skillevaluator'],
    ['tạo video giải thích khoa học', 'research-explainer']
  ];
  for (const [query, expected] of cases) {
    assert.ok(catalog.filterSkills(skills, { query }).slice(0, 3).some(skill => skill.id === expected), query);
  }
  const videoSkill = skills.find(skill => skill.id === 'watch');
  assert.equal(catalog.filterSkills([videoSkill], { query: 'phân tích video bằng Docker' }).length, 0);
  assert.equal(catalog.filterSkills([videoSkill], { query: 'tóm tắt video', category: 'security' }).length, 0);
});

test('group filters use explicit categories and exact category remains available', () => {
  const security = catalog.filterSkills(skills, { group: 'security' });
  assert.equal(security.length, skills.filter(skill => skill.category === 'security').length);
  assert.ok(catalog.filterSkills(skills, { group: 'web' }).some(skill => skill.id === 'frontend-design'));
  for (const category of new Set(skills.map(skill => skill.category))) {
    assert.equal(catalog.filterSkills(skills, { category }).length, skills.filter(skill => skill.category === category).length);
  }
});

test('filter combinations can produce a recoverable empty state', () => {
  assert.equal(catalog.filterSkills(skills, { query: 'impossible-skill-name-8743' }).length, 0);
  assert.equal(catalog.filterSkills(skills, { category: 'security', query: 'mattpocock/skills' }).length, 0);
});

test('sorting is deterministic and does not mutate the catalog', () => {
  const before = skills.map(skill => skill.id);
  const az = catalog.filterSkills(skills, { sort: 'az' });
  const za = catalog.filterSkills(skills, { sort: 'za' });
  assert.deepEqual(az.map(skill => skill.id), za.map(skill => skill.id).reverse());
  assert.deepEqual(before, skills.map(skill => skill.id));
});

test('every agent generates the explicit target and link mode', () => {
  for (const [target] of catalog.agents) {
    assert.equal(catalog.installCommand('code-review', target), `./vas install code-review --target ${target} --mode link`);
  }
  assert.throws(() => catalog.installCommand('code-review', 'invalid'));
  assert.equal(catalog.installCommand("test'; whoami", 'codex'), "./vas install 'test'\\''; whoami' --target codex --mode link");
});

test('project installation points at each agent folder and quotes shell-sensitive paths', () => {
  for (const [target, folder] of Object.entries(catalog.targetFolders)) {
    assert.equal(catalog.installCommand('code-review', target, { scope: 'project', projectPath: '/Projects/my app' }),
      `./vas install code-review --target ${target} --mode link --dest '/Projects/my app/${folder}'`);
  }
  const all = catalog.installCommand('code-review', 'all', { scope: 'project', projectPath: '/Projects/app/' }).split('\n');
  assert.equal(all.length, 7);
  assert.ok(all.every(line => !line.includes('--target all') && line.includes('--dest /Projects/app/')));
  assert.equal(catalog.installCommand('code-review', 'codex', { scope: 'project', projectPath: 'C:\\Projects\\my-app' }),
    "./vas install code-review --target codex --mode link --dest 'C:/Projects/my-app/.codex/skills'");
  const quoted = catalog.installCommand('code-review', 'codex', { scope: 'project', projectPath: "/Projects/it's $(whoami)" });
  assert.ok(quoted.endsWith("--dest '/Projects/it'\\''s $(whoami)/.codex/skills'"));
  for (const projectPath of ['', 'relative/path', '~/app', '/app\nmalicious']) {
    assert.throws(() => catalog.installCommand('code-review', 'codex', { scope: 'project', projectPath }));
  }
});

test('global installation uses supported CLI semantics and rejects global all', () => {
  assert.equal(catalog.installCommand('code-review', 'codex', { scope: 'global' }), './vas install code-review --target codex --mode link --global');
  assert.throws(() => catalog.installCommand('code-review', 'all', { scope: 'global' }));
});

test('installation plans keep install, status, uninstall and prompts on the same destination', () => {
  for (const [target, folder] of Object.entries(catalog.targetFolders)) {
    for (const mode of ['link', 'copy']) {
      const plan = catalog.installationPlan('code-review', target, { scope: 'project', projectPath: '/Projects/my app', mode });
      assert.equal(plan.install, `./vas install code-review --target ${target} --mode ${mode} --dest '/Projects/my app/${folder}'`);
      assert.equal(plan.status, `./vas status --target ${target} --dest '/Projects/my app/${folder}'`);
      assert.equal(plan.uninstall, `./vas uninstall code-review --target ${target} --dest '/Projects/my app/${folder}'`);
      assert.deepEqual(plan.paths, [`/Projects/my app/${folder}/code-review/SKILL.md`]);
      assert.ok(plan.prompt.includes(plan.paths[0]));
    }
    const global = catalog.installationPlan('code-review', target, { scope: 'global', mode: 'copy' });
    assert.equal(global.install, `./vas install code-review --target ${target} --mode copy --global`);
    assert.equal(global.status, `./vas status --target ${target} --global`);
    assert.equal(global.uninstall, `./vas uninstall code-review --target ${target} --global`);
    assert.deepEqual(global.paths, [`${catalog.globalFolders[target]}/code-review/SKILL.md`]);
  }
  assert.throws(() => catalog.installationPlan('code-review', 'codex', { mode: 'invalid' }));
  assert.throws(() => catalog.installationPlan('code-review', 'codex', { scope: 'invalid' }));
});

test('all-agent plans preserve CLI scopes and namespaced skills use the actual installed folder', () => {
  const project = catalog.installationPlan('blender-skills/blender-director', 'all', { scope: 'project', projectPath: '/Projects/app', mode: 'copy' });
  assert.equal(project.install.split('\n').length, 7);
  assert.equal(project.status.split('\n').length, 7);
  assert.equal(project.uninstall.split('\n').length, 7);
  assert.equal(project.paths.length, 7);
  assert.ok(project.paths.every(path => path.endsWith('/blender-director/SKILL.md')));
  const repository = catalog.installationPlan('code-review', 'all');
  assert.equal(repository.install, './vas install code-review --target all --mode link');
  assert.equal(repository.status, './vas status --target all');
  assert.equal(repository.paths.length, 7);
  for (const skill of skills) {
    const plan = catalog.installationPlan(skill.id, 'codex');
    assert.equal(plan.paths[0], `.codex/skills/${path.basename(skill.path)}/SKILL.md`, skill.id);
  }
});

test('getting started has usable CLI examples before a skill is selected', () => {
  const html = fs.readFileSync(path.join(root, 'docs/index.html'), 'utf8');
  assert.ok(html.includes('id="cli-setup"'));
  assert.ok(html.includes('chmod +x vas vas.py'));
  assert.ok(html.includes('./vas search code-review'));
  assert.ok(html.includes('./vas show code-review'));
  assert.ok(html.includes('data-install-skill="code-review"'));
  assert.ok(!html.includes('Chọn một skill trong catalog để tạo lệnh cài.'));
  assert.ok(!/data-copy-element="quickstart-command"[^>]*disabled/.test(html));
});

test('homepage keeps discovery before guides and offers native links to complete articles', () => {
  const html = fs.readFileSync(path.join(root, 'docs/index.html'), 'utf8');
  const order = ['class="intro"', 'id="catalog"', 'id="showcase"', 'id="applications"', 'id="quickstart"', 'id="faq"'];
  let previous = -1;
  for (const marker of order) {
    const position = html.indexOf(marker);
    assert.ok(position > previous, `${marker} must follow the previous homepage step`);
    previous = position;
  }
  for (const [name, region, expected] of [
    ['header', html.match(/<header\b[\s\S]*?<\/header>/)?.[0], 2],
    ['footer', html.match(/<footer\b[\s\S]*?<\/footer>/)?.[0], 1]
  ]) {
    assert.ok(region, `${name} must exist`);
    const links = [...region.matchAll(/<a\b[^>]*>/g)].map(match => match[0])
      .filter(tag => /href="\.\/blog\/(?:\?[^"]*)?"/.test(tag));
    assert.equal(links.length, expected, `${name}: Blog must be a separate page in each navigation surface`);
    for (const link of links) {
      assert.ok(link.includes('data-guide-link'), `${name}: Blog must inherit language and agent`);
      assert.ok(!link.includes('data-library-link') && !link.includes('data-open-cli'), `${name}: Blog navigation must keep native page behavior`);
    }
    assert.ok(!region.includes('href="#applications"'), `${name}: Blog navigation must not jump within the catalog`);
  }
  assert.match(html, /<details\b[^>]*id="source-collections"/);
  for (const group of ['web', 'testing', 'devops', 'security']) {
    assert.match(html, new RegExp(`<a\\b[^>]*data-workflow-group="${group}"[^>]*>`));
  }
  assert.match(html, /<a\b[^>]*data-workflow-category="media"[^>]*>/);
  for (const slug of ['agent-skills-la-gi', 'kiem-thu-web-voi-playwright', 'tao-video-voi-claude-code-remotion']) {
    const anchor = [...html.matchAll(/<a\b[^>]*>/g)].map(match => match[0])
      .find(tag => tag.includes('data-guide-link') && tag.includes(`./blog/${slug}/`));
    assert.ok(anchor, `${slug}: homepage needs a crawlable article link`);
    const article = fs.readFileSync(path.join(root, 'docs/blog', slug, 'index.html'), 'utf8');
    assert.match(article, /<h1\b/);
    assert.match(article, /<meta\b[^>]*name="description"[^>]*content="[^"]+"/);
    assert.match(article, /<link\b[^>]*rel="canonical"[^>]*href="https:\/\/vie-agentic-skills\.vercel\.app\/blog\//);
    assert.ok(!article.includes('npx '), `${slug}: guides must retain the repository zero-NPX rule`);
  }
});

test('search ranks exact names, name prefixes and tags before description matches', () => {
  const fixtures = [
    { id: 'a-description', category: 'general', description: 'docker frontend' },
    { id: 'b-tags', category: 'general', tags: ['docker', 'front-end'] },
    { id: 'docker-expert', category: 'devops' },
    { id: 'docker', category: 'devops' }
  ];
  assert.deepEqual(catalog.filterSkills(fixtures, { query: 'docker' }).map(s => s.id), ['docker', 'docker-expert', 'b-tags', 'a-description']);
  assert.deepEqual(catalog.filterSkills(fixtures, { query: 'front-end' }).map(s => s.id), ['b-tags']);
  assert.deepEqual(catalog.filterSkills(fixtures, { query: 'frontend' }).map(s => s.id), ['a-description']);
  assert.deepEqual(catalog.filterSkills(fixtures, { query: 'docker', sort: 'az' }).map(s => s.id), ['a-description', 'b-tags', 'docker', 'docker-expert']);
});

test('catalog links restore filters and skills without sharing local project paths', () => {
  const state = { query: 'front-end design', selected: 'code-review', target: 'codex', group: 'web', category: 'frontend', sort: 'za', view: 'grid', projectPath: '/private/project', scope: 'project' };
  const params = catalog.catalogParams(state);
  assert.ok(!params.includes('private'));
  const restored = catalog.readCatalogState(params);
  for (const key of ['query', 'selected', 'target', 'group', 'category', 'sort', 'view']) assert.equal(restored[key], state[key]);
  const invalid = catalog.readCatalogState('?agent=oops&group=oops&sort=oops&view=oops');
  assert.equal(invalid.target, 'antigravity');
  assert.equal(invalid.group, 'all');
  assert.equal(invalid.sort, 'recommended');
  assert.equal(invalid.view, 'list');
});

test('all links use actual catalog paths, including nested skills', () => {
  for (const skill of skills) {
    const url = catalog.skillUrl(skill);
    assert.ok(url.startsWith('../skills/'));
    assert.ok(url.endsWith('/SKILL.md'));
    assert.ok(fs.existsSync(path.join(root, skill.path, 'SKILL.md')));
  }
  assert.equal(catalog.skillUrl({ id: 'x', path: 'skills/nested/x' }), '../skills/nested/x/SKILL.md');
  assert.throws(() => catalog.skillUrl({ id: 'x', path: 'skills/../outside' }));
});

test('upstream links cannot be replaced by unrelated or executable URLs', () => {
  assert.equal(catalog.sourceUrl({ source_repo: 'mattpocock/skills', source: 'javascript:alert(1)' }), 'https://github.com/mattpocock/skills');
  assert.equal(catalog.sourceUrl({ source_repo: 'mattpocock/skills', source: 'https://github.com/mattpocock/skills-evil/x' }), 'https://github.com/mattpocock/skills');
  assert.equal(catalog.sourceUrl({ source_repo: 'mattpocock/skills', source: 'https://github.com/mattpocock/skills/tree/main/pr' }), 'https://github.com/mattpocock/skills/tree/main/pr');
  assert.equal(catalog.sourceUrl({}), null);
});

test('local skill links encode filenames and cannot escape the skill tree', () => {
  const url = catalog.skillUrl({ id: 'example', path: 'skills/nested/a b#c' });
  assert.equal(url, '../skills/nested/a%20b%23c/SKILL.md');
  assert.equal(new URL(url, 'http://127.0.0.1:8765/docs/').pathname,
    '/skills/nested/a%20b%23c/SKILL.md');
  for (const path of ['skills/../outside', 'skills/./x', 'skills//x', 'outside/x', 'skills/a\\b']) {
    assert.throws(() => catalog.skillUrl({ id: 'x', path }));
  }
});

test('the public page has its own identity and supports both local and Pages builds', () => {
  const html = fs.readFileSync(path.join(root, 'docs/index.html'), 'utf8');
  assert.ok(html.includes('<title>Vie Agentic Skill'));
  assert.ok(html.includes('Nguồn upstream'));
  assert.ok(html.includes('href="https://github.com/huytran1120/vie-agentic-skills/blob/main/README.md"'));
  assert.ok(html.includes('href="https://github.com/huytran1120/vie-agentic-skills/blob/main/CATALOG.md"'));
  assert.ok(html.includes('https://vie-agentic-skills.vercel.app/'));
  assert.ok(html.includes('git clone https://github.com/huytran1120/vie-agentic-skills.git'));
  assert.ok(html.includes('data-skill-base=".."'));
  assert.ok(html.includes('data-theme="light"'));
  for (const setting of ['noindex', 'google-site-verification', '/_vercel/']) {
    assert.ok(!html.includes(setting), setting);
  }
  for (const id of ['pdf', 'docx', 'pptx', 'xlsx']) {
    const skill = skills.find(row => row.id === id);
    assert.equal(skill.source, 'local-original');
    assert.equal(skill.license, 'MIT');
    assert.equal(catalog.skillUrl(skill), `../skills/${id}/SKILL.md`);
    assert.equal(catalog.sourceUrl(skill), null);
  }
});

test('the Blender collection finds exactly the 94 namespaced skills and retains unrelated Blender skills', () => {
  const blender = catalog.filterSkills(skills, { group: 'blender' });
  assert.equal(blender.length, 94);
  assert.ok(blender.every(skill => skill.id.startsWith('blender-skills/')));
  assert.equal(catalog.readCatalogState('?group=blender').group, 'blender');
  assert.ok(catalog.filterSkills(skills, { query: 'blender-mcp' }).some(skill => skill.id === 'blender-mcp'));
  assert.equal(catalog.filterSkills(skills, { query: 'arjun988/blender-skills' }).length, 94);
  const html = fs.readFileSync(path.join(root, 'docs/index.html'), 'utf8');
  for (const match of html.matchAll(/data-discover="([^"]+)"/g)) {
    assert.ok(skills.some(skill => skill.id === match[1]), match[1]);
  }
});

test('published runbook URLs stay inside the repository prefix, including namespaced skills', () => {
  for (const skill of skills) {
    const url = catalog.skillUrl(skill, '.');
    const published = new URL(url, 'https://huytran1120.github.io/vie-agentic-skills/');
    assert.ok(published.pathname.startsWith('/vie-agentic-skills/skills/'));
  }
  assert.equal(catalog.skillUrl({ path: 'skills/blender-skills/blender-director' }, '.'),
    './skills/blender-skills/blender-director/SKILL.md');
  for (const base of ['../../', 'https://example.com', '/']) {
    assert.throws(() => catalog.skillUrl({ id: 'pdf' }, base));
  }
});

test('the static page ships local assets, structured data and accessible controls', () => {
  const html = fs.readFileSync(path.join(root, 'docs/index.html'), 'utf8');
  assert.ok(!html.includes('cdn.tailwindcss.com'));
  assert.ok(!html.includes('fonts.googleapis.com'));
  for (const match of html.matchAll(/(?:src|href)="\.\/([^"#]+)"/g)) {
    assert.ok(fs.existsSync(path.join(root, 'docs', match[1])), match[1]);
  }
  for (const match of html.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)) {
    assert.doesNotThrow(() => JSON.parse(match[1]));
  }
  assert.ok(html.includes('role="search"'));
  assert.ok(html.includes('aria-live="polite"'));
  assert.ok(html.includes('<noscript>'));
  assert.ok(html.includes('id="retry-load"'));
  assert.ok(html.includes('id="manual-copy"'));
});

function browserRuntime(fetch, window) {
  const elements = new Map();
  const errors = [];
  const warnings = [];
  const document = {
    listeners: new Map(),
    documentElement: { dataset: { theme: 'light' }, lang: 'vi' },
    querySelector: () => null,
    getElementById(id) {
      if (!elements.has(id)) {
        const classes = new Set();
        elements.set(id, {
          hidden: ['error-state', 'empty-state', 'manual-copy', 'toast'].includes(id),
          textContent: '',
          innerHTML: '',
          value: '',
          attributes: new Map(),
          listeners: new Map(),
          addEventListener(name, handler) { this.listeners.set(name, handler); },
          setAttribute(name, value) { this.attributes.set(name, value); },
          focus() { this.focused = true; },
          select() { this.selected = true; },
          scrollIntoView() {},
          closest() { return null; },
          querySelectorAll() { return []; },
          classList: {
            toggle(name, enabled) { if (enabled) classes.add(name); else classes.delete(name); }
          }
        });
      }
      return elements.get(id);
    },
    querySelectorAll: () => [],
    addEventListener(name, handler) { this.listeners.set(name, handler); }
  };
  vm.runInNewContext(fs.readFileSync(path.join(root, 'docs/catalog.js'), 'utf8'), {
    VASRunbook: require('../docs/runbook.js'), VASCatalogData: require('../docs/catalog-data.js'),
    document, fetch, window, navigator: window?.navigator || {}, ClipboardItem: window?.ClipboardItem, Blob, VASI18n: i18n, URLSearchParams, URL,
    console: { error: (...args) => errors.push(args), warn: (...args) => warnings.push(args) },
    setTimeout, clearTimeout
  });
  return { document, elements, errors, warnings };
}

function manifestFixture(skill) {
  const revision = 'a'.repeat(40);
  return {
    schema_version: 1, available: true, repository: 'huytran1120/vie-agentic-skills',
    skill_id: skill.id, source_path: skill.path, revision,
    target_name: path.basename(skill.path),
    files: [{ path: 'SKILL.md', bytes: 3, sha256: 'b'.repeat(64), executable: false,
      url: `https://raw.githubusercontent.com/huytran1120/vie-agentic-skills/${revision}/${skill.path}/SKILL.md` }],
    receipt: { filename: '.vas-manifest.json', key: skill.id,
      entry: { mode: 'copy', target_name: path.basename(skill.path) } }
  };
}

function clickInstallPrompt(runtime, skill) {
  const button = {
    dataset: { copyAgentPrompt: skill.id }, disabled: false, attributes: new Map(),
    hasAttribute() { return false; },
    setAttribute(name, value) { this.attributes.set(name, value); }
  };
  runtime.document.listeners.get('click')({ target: { closest: selector => selector === 'button' ? button : null } });
  return button;
}

test('every skill has a short no-clone prompt using its real canonical identity and target folder', () => {
  for (const skill of skills) {
    const prompt = catalog.agentInstallPrompt(skill, 'codex', 'en');
    assert.ok(prompt.includes(`.codex/skills/${path.basename(skill.path)}/`), skill.id);
    assert.ok(prompt.includes(JSON.stringify(skill.id)), skill.id);
    assert.ok(prompt.includes(catalog.installManifestUrl(skill)), skill.id);
    assert.ok(prompt.length < 2300, skill.id);
    assert.ok(!/\{(?:id|agent|paths|manifest)\}/.test(prompt));
  }
  assert.throws(() => catalog.agentInstallPrompt(skills[0], 'invalid'));
  for (const id of ['../escape', '/absolute', 'x//y', 'x\\y', 'x\ncommand']) {
    assert.throws(() => catalog.installManifestUrl({ id }));
  }
});

test('localized chat installation always uses project copy destinations independently of CLI settings', () => {
  const skill = skills.find(skill => skill.id === 'youtube-agent-skill/yt-audit');
  for (const language of ['vi', 'en']) {
    for (const [agent] of catalog.agents) {
      const prompt = catalog.agentInstallPrompt(skill, agent, language);
      assert.ok(prompt.startsWith(language === 'vi' ? 'Hãy cài đặt skill' : 'Please install'));
      const targets = agent === 'all' ? Object.keys(catalog.targetFolders) : [agent];
      for (const target of targets) assert.ok(prompt.includes(`"${catalog.targetFolders[target]}/yt-audit/"`));
      for (const required of ['SHA-256', 'SKILL.md', 'LICENSE', 'scripts', 'templates', 'references', '.vas-manifest.json', 'receipt', 'available = true']) assert.ok(prompt.includes(required), required);
      for (const forbidden of ['--global', '--mode link', '/Projects/', '~/', 'npx ', 'python3 ']) assert.ok(!prompt.includes(forbidden));
      if (agent === 'all') assert.ok(prompt.includes('7 agent'));
    }
  }
});

test('manifest validation rejects mixed snapshots, unsafe paths, incomplete files and conflicting identities', () => {
  const skill = skills.find(skill => skill.id === 'youtube-agent-skill/yt-audit');
  assert.ok(catalog.validateInstallManifest(manifestFixture(skill), skill));
  for (const edit of [
    m => { m.skill_id = 'other'; }, m => { m.available = false; },
    m => { m.source_path = 'skills/other'; }, m => { m.target_name = '../outside'; },
    m => { m.files = []; }, m => { m.files[0].path = '../outside'; },
    m => { m.files[0].path = '/absolute'; }, m => { m.files[0].path = 'x\\y'; },
    m => { m.files[0].url = m.files[0].url.replace(m.revision, 'main'); },
    m => { m.files[0].url = m.files[0].url.replace('raw.githubusercontent.com', 'example.invalid'); },
    m => { m.files[0].sha256 = 'invalid'; }, m => { m.files[0].bytes = -1; },
    m => { m.files.push({ ...m.files[0] }); }, m => { m.receipt.key = 'other'; },
    m => { m.receipt.filename = '../.vas-manifest.json'; }
  ]) {
    const manifest = manifestFixture(skill);
    edit(manifest);
    assert.throws(() => catalog.validateInstallManifest(manifest, skill));
  }
});

test('copying an installation prompt uses the selected agent and reuses a validated file manifest', async () => {
  const skill = skills.find(skill => skill.id === 'code-review');
  const window = languageWindow('?lang=en&agent=cursor');
  let copied, requests = 0;
  window.navigator = { clipboard: { writeText: async text => { copied = text; } } };
  const runtime = browserRuntime(async url => {
    if (url === './skills.min.json') return { ok: true, json: async () => skills };
    assert.equal(url, 'https://vie-agentic-skills.vercel.app/install-manifests/code-review.json');
    requests++;
    return { ok: true, json: async () => manifestFixture(skill) };
  }, window);
  await new Promise(setImmediate);
  const button = clickInstallPrompt(runtime, skill);
  await new Promise(setImmediate);
  assert.equal(copied, catalog.agentInstallPrompt(skill, 'cursor', 'en'));
  assert.equal(button.disabled, false);
  assert.equal(button.attributes.get('aria-busy'), 'false');
  assert.match(runtime.elements.get('toast').textContent, /Install prompt copied/);
  runtime.document.listeners.get('change')({ target: { id: 'quick-agent-select', value: 'claude' } });
  clickInstallPrompt(runtime, skill);
  await new Promise(setImmediate);
  assert.equal(copied, catalog.agentInstallPrompt(skill, 'claude', 'en'));
  assert.equal(requests, 1);
  assert.equal(runtime.errors.length, 0);
});

test('manifest failure does not copy an unsafe prompt and retry supports manual clipboard fallback', async () => {
  const skill = skills.find(skill => skill.id === 'code-review');
  const window = languageWindow('?lang=en&agent=codex');
  let fail = true;
  window.navigator = { clipboard: { writeText: async () => { throw new Error('Clipboard blocked'); } } };
  const runtime = browserRuntime(async url => {
    if (url === './skills.min.json') return { ok: true, json: async () => skills };
    if (fail) return { ok: false, status: 404 };
    return { ok: true, json: async () => manifestFixture(skill) };
  }, window);
  await new Promise(setImmediate);
  const button = clickInstallPrompt(runtime, skill);
  await new Promise(setImmediate);
  assert.equal(button.disabled, false);
  assert.equal(runtime.document.getElementById('manual-copy').hidden, true);
  assert.match(runtime.elements.get('toast').textContent, /No valid local manifest/);
  assert.equal(runtime.errors.length, 1);
  fail = false;
  clickInstallPrompt(runtime, skill);
  await new Promise(setImmediate);
  assert.equal(runtime.document.getElementById('manual-copy').hidden, false);
  const field = runtime.document.getElementById('manual-copy-text');
  assert.equal(field.value, catalog.agentInstallPrompt(skill, 'codex', 'en'));
  assert.ok(field.focused && field.selected);
});

test('WebKit clipboard writes begin in the click gesture and wait for validated manifest data', async () => {
  const skill = skills.find(skill => skill.id === 'code-review');
  const window = languageWindow('?lang=en&agent=cursor');
  let release, copied, started = false;
  window.ClipboardItem = class { constructor(data) { this.data = data; } };
  window.navigator = { clipboard: { write(items) {
    started = true;
    return items[0].data['text/plain'].then(blob => blob.text()).then(text => { copied = text; });
  } } };
  const runtime = browserRuntime(url => url === './skills.min.json'
    ? Promise.resolve({ ok: true, json: async () => skills })
    : new Promise(resolve => { release = resolve; }), window);
  await new Promise(setImmediate);
  const button = clickInstallPrompt(runtime, skill);
  assert.ok(started, 'Clipboard API must start before awaiting network, as required by WebKit');
  assert.equal(copied, undefined, 'Unverified contents must not be copied');
  release({ ok: true, json: async () => manifestFixture(skill) });
  await new Promise(setImmediate);
  assert.equal(copied, catalog.agentInstallPrompt(skill, 'cursor', 'en'));
  assert.equal(button.disabled, false);
  assert.equal(runtime.errors.length, 0);
});

test('a pending copy retains the agent and language chosen at click time', async () => {
  const skill = skills.find(skill => skill.id === 'code-review');
  const window = languageWindow('?lang=en&agent=codex');
  let release, copied;
  window.navigator = { clipboard: { writeText: async text => { copied = text; } } };
  const runtime = browserRuntime(url => url === './skills.min.json'
    ? Promise.resolve({ ok: true, json: async () => skills })
    : new Promise(resolve => { release = resolve; }), window);
  await new Promise(setImmediate);
  clickInstallPrompt(runtime, skill);
  runtime.document.listeners.get('change')({ target: { id: 'quick-agent-select', value: 'claude' } });
  runtime.elements.get('language-toggle').listeners.get('click')();
  release({ ok: true, json: async () => manifestFixture(skill) });
  await new Promise(setImmediate);
  assert.equal(copied, catalog.agentInstallPrompt(skill, 'codex', 'en'));
  assert.match(runtime.elements.get('toast').textContent, /Install prompt copied/);
  clickInstallPrompt(runtime, skill);
  await new Promise(setImmediate);
  assert.equal(copied, catalog.agentInstallPrompt(skill, 'claude', 'vi'));
});

test('complete Bash metadata is searchable on the website', () => {
  assert.ok(catalog.filterSkills(skills, { query: 'safe portable testable shell scripts' }).some(skill => skill.id === 'bash-pro'));
});

function renderedLocalLinks(markdown, source) {
  const base = new URL(source, 'https://catalog.invalid/');
  return [...catalog.renderMarkdown(markdown, base.href).html.matchAll(/<a href="([^"]+)"/g)]
    .map(match => new URL(match[1].replaceAll('&amp;', '&'), base))
    .filter(url => url.origin === base.origin && url.pathname !== base.pathname);
}

test('internal references in the two repaired runbooks point to real files', () => {
  for (const id of ['opentargets-database', 'agency-agentic-identity-trust-architect']) {
    const source = `skills/${id}/SKILL.md`;
    const links = renderedLocalLinks(fs.readFileSync(path.join(root, source), 'utf8'), source);
    assert.ok(links.length, `${id} must expose references`);
    for (const url of links) assert.ok(fs.existsSync(path.join(root, decodeURIComponent(url.pathname))), `${source}: missing ${url.pathname}`);
  }
});

test('internal reference checks ignore Markdown examples in code blocks and inline code', () => {
  const markdown = '[Real](references/guide.md)\n\n```md\n[Example](missing.md)\n```\n\n~~~md\n[Example](also-missing.md)\n~~~\n\n`[Example](inline-missing.md)`';
  assert.deepEqual(renderedLocalLinks(markdown, 'skills/example/SKILL.md').map(url => url.pathname), ['/skills/example/references/guide.md']);
});

test('an initial HTTP failure shows an explicit error and retry recovers', async () => {
  let requests = 0;
  const runtime = browserRuntime(async () => {
    requests++;
    return requests === 1 ? { ok: false, status: 503 } : { ok: true, json: async () => skills };
  });
  await new Promise(setImmediate);
  assert.equal(runtime.elements.get('error-state').hidden, false);
  assert.equal(runtime.elements.get('empty-state').hidden, true);
  assert.equal(runtime.elements.get('skills-results').attributes.get('aria-busy'), 'false');
  assert.equal(runtime.errors.length, 1);
  await runtime.elements.get('retry-load').listeners.get('click')();
  assert.equal(runtime.elements.get('error-state').hidden, true);
  assert.ok(runtime.elements.get('results-status').textContent.includes(skills.length.toLocaleString('vi-VN')));
});

test('search typed while loading is applied once the catalog arrives', async () => {
  let release;
  const runtime = browserRuntime(() => new Promise(resolve => { release = resolve; }));
  const input = runtime.elements.get('search-input');
  input.listeners.get('input')({ target: { value: 'mattpocock/skills' } });
  assert.equal(runtime.elements.get('empty-state').hidden, true);
  assert.equal(runtime.elements.get('skills-results').attributes.get('aria-busy'), 'true');
  release({ ok: true, json: async () => skills });
  await new Promise(setImmediate);
  assert.ok(runtime.elements.get('results-status').textContent.includes('35'));
  assert.equal(runtime.elements.get('loading-state').hidden, true);
});

test('an open mobile filter refreshes after loading without losing its draft selection', async () => {
  let release;
  const runtime = browserRuntime(() => new Promise(resolve => { release = resolve; }));
  const dialog = runtime.elements.get('filters-dialog');
  dialog.showModal = () => { dialog.open = true; };
  runtime.elements.get('open-filters').listeners.get('click')();
  const button = { dataset: { draftGroup: 'testing' }, hasAttribute: () => false };
  runtime.document.listeners.get('click')({ target: { closest: selector => selector === 'button' ? button : null } });
  const before = runtime.elements.get('mobile-filter-content').innerHTML;
  assert.ok(before.includes('<span>0</span>'));
  release({ ok: true, json: async () => skills });
  await new Promise(setImmediate);
  const after = runtime.elements.get('mobile-filter-content').innerHTML;
  assert.equal(dialog.open, true);
  assert.notEqual(after, before);
  assert.ok(after.includes(`data-draft-group="testing" aria-pressed="true"`));
  assert.ok(after.includes(`<span>${skills.length.toLocaleString('vi-VN')}</span>`));
  assert.ok(after.includes('<option value="front-end">'));
});

test('malformed catalog data never turns into a success-shaped empty state', async () => {
  for (const data of [{ invalid: true }, [], [{ id: 'bad', category: 'test', tags: 'not-an-array' }]]) {
    const runtime = browserRuntime(async () => ({ ok: true, json: async () => data }));
    await new Promise(setImmediate);
    assert.equal(runtime.elements.get('error-state').hidden, false);
    assert.equal(runtime.elements.get('empty-state').hidden, true);
    assert.equal(runtime.errors.length, 1);
  }
});

test('source filters combine as a union and intersect with search and categories', () => {
  assert.equal(catalog.filterSkills(skills, { sources: ['mattpocock'] }).length, 35);
  assert.equal(catalog.filterSkills(skills, { sources: ['addy'] }).length, 25);
  assert.equal(catalog.filterSkills(skills, { sources: ['blender'] }).length, 94);
  assert.equal(catalog.filterSkills(skills, { sources: ['youtube'] }).length, 11);
  assert.equal(catalog.filterSkills(skills, { sources: ['hallmark'] }).length, 1);
  assert.equal(catalog.filterSkills(skills, { sources: ['typesafe'] }).length, 1);
  assert.equal(catalog.filterSkills(skills, { sources: ['android'] }).length, 35);
  assert.equal(catalog.filterSkills(skills, { sources: ['gamedev'] }).length, 78);
  assert.equal(catalog.filterSkills(skills, { sources: ['typesafe', 'hallmark'] }).length, 2);
  assert.equal(catalog.filterSkills(skills, { sources: ['hallmark', 'youtube'] }).length, 12);
  assert.equal(catalog.filterSkills(skills, { sources: ['youtube', 'blender'] }).length, 105);
  assert.equal(catalog.filterSkills(skills, { sources: ['mattpocock', 'blender'] }).length, 129);
  const filtered = catalog.filterSkills(skills, { sources: ['mattpocock'], query: 'review' });
  assert.ok(filtered.length > 0);
  assert.ok(filtered.every(skill => skill.source_repo === 'mattpocock/skills'));
  assert.equal(catalog.filterSkills(skills, { sources: ['blender'], category: 'security' }).length, 0);
});

test('YouTube collection retains its pinned source, standalone install paths and bilingual links', () => {
  const youtube = catalog.filterSkills(skills, { sources: ['youtube'] });
  assert.equal(youtube.length, 11);
  assert.equal(catalog.filterSkills(skills, { query: 'youtube-agent-skill' }).length, 11);
  for (const skill of youtube) {
    assert.ok(skill.id.startsWith('youtube-agent-skill/'));
    assert.equal(skill.source_repo, 'Jakeschincariol/youtube-agent-skill');
    assert.ok(catalog.sourceUrl(skill).includes('/a2feb2104981a375ffd4f87ee04f4f5344ac43c6/'));
    const plan = catalog.installationPlan(skill.id, 'claude', { mode: 'copy' });
    assert.deepEqual(plan.paths, [`.claude/skills/${skill.name}/SKILL.md`]);
    assert.ok(plan.install.includes(`install ${skill.id} --target claude --mode copy`));
  }
  for (const language of ['vi', 'en']) {
    const state = catalog.readCatalogState(catalog.catalogParams({ language, sources: ['youtube'], selected: youtube[0].id }));
    assert.equal(state.language, language);
    assert.deepEqual(state.sources, ['youtube']);
    assert.equal(state.selected, youtube[0].id);
    assert.ok(i18n.translate('collections.youtube', language).startsWith('11 '));
  }
  assert.equal(catalog.filterSkills(skills, { sources: ['youtube'], category: 'security' }).length, 0);
  const html = fs.readFileSync(path.join(root, 'docs/index.html'), 'utf8');
  assert.ok(html.includes('name="source" value="youtube"'));
  assert.ok(html.includes('id="youtube-collection"'));
});

test('Hallmark retains its pinned source and complete no-clone prompts for every agent and language', () => {
  const [skill] = catalog.filterSkills(skills, { sources: ['hallmark'] });
  assert.equal(skill.id, 'hallmark');
  assert.equal(skill.source_repo, 'Nutlope/hallmark');
  assert.equal(skill.license, 'MIT');
  assert.deepEqual(catalog.filterSkills(skills, { query: 'Nutlope' }).map(skill => skill.id), ['hallmark']);
  assert.ok(catalog.sourceUrl(skill).includes('/8f6969f8922caabde9de1784959eae11ddf68073/'));
  for (const language of ['vi', 'en']) {
    for (const [agent] of catalog.agents) {
      const state = catalog.readCatalogState(catalog.catalogParams({
        language, sources: ['hallmark'], selected: skill.id, target: agent
      }));
      assert.equal(state.language, language);
      assert.equal(state.target, agent);
      assert.equal(state.selected, 'hallmark');
      assert.deepEqual(state.sources, ['hallmark']);
      const prompt = catalog.agentInstallPrompt(skill, agent, language);
      assert.ok(prompt.startsWith(language === 'vi' ? 'Hãy cài đặt skill' : 'Please install'));
      assert.ok(prompt.includes('/install-manifests/hallmark.json'));
      assert.ok(prompt.includes('SHA-256') && prompt.includes('.vas-manifest.json'));
      assert.ok(!prompt.includes('8f6969f8922caabde9de1784959eae11ddf68073'));
      const targets = agent === 'all' ? Object.keys(catalog.targetFolders) : [agent];
      for (const target of targets) {
        assert.ok(prompt.includes(`"${catalog.targetFolders[target]}/hallmark/"`));
        const plan = catalog.installationPlan('hallmark', target, { mode: 'copy' });
        assert.deepEqual(plan.paths, [`${catalog.targetFolders[target]}/hallmark/SKILL.md`]);
      }
    }
  }
  const html = fs.readFileSync(path.join(root, 'docs/index.html'), 'utf8');
  assert.ok(html.includes('name="source" value="hallmark"'));
  assert.ok(html.includes('data-source-count="hallmark">1<'));
  assert.ok(html.includes('data-discover="hallmark"'));
});

test('TypeSafe source, search and localized install plans preserve its canonical identity', () => {
  const [skill] = catalog.filterSkills(skills, { sources: ['typesafe'] });
  assert.equal(skill.id, 'typesafe-ai');
  assert.equal(skill.license, 'MIT');
  assert.equal(skill.source_repo, 'typesafe-ai/skills');
  assert.ok(catalog.filterSkills(skills, { query: 'Jev' }).some(skill => skill.id === 'typesafe-ai'));
  assert.deepEqual(catalog.filterSkills(skills, { query: 'Jev', sources: ['typesafe'] }).map(skill => skill.id), ['typesafe-ai']);
  assert.deepEqual(catalog.filterSkills(skills, { sources: ['typesafe'], group: 'data-ai' }), [skill]);
  assert.equal(catalog.filterSkills(skills, { sources: ['typesafe'], category: 'security' }).length, 0);
  assert.ok(catalog.sourceUrl(skill).includes('/302eea662c54bca6730873fe245bec1d69ebc23d/'));
  for (const language of ['vi', 'en']) {
    assert.ok(i18n.translate('collections.typesafe', language).startsWith('1 skill'));
    for (const [agent] of catalog.agents) {
      const state = catalog.readCatalogState(catalog.catalogParams({
        language, sources: ['typesafe'], selected: skill.id, target: agent
      }));
      assert.equal(state.language, language);
      assert.equal(state.target, agent);
      assert.equal(state.selected, 'typesafe-ai');
      assert.deepEqual(state.sources, ['typesafe']);
      const prompt = catalog.agentInstallPrompt(skill, agent, language);
      assert.ok(prompt.startsWith(language === 'vi' ? 'Hãy cài đặt skill' : 'Please install'));
      for (const required of ['/install-manifests/typesafe-ai.json', 'SHA-256', 'LICENSE', '.vas-manifest.json']) assert.ok(prompt.includes(required));
      assert.ok(!prompt.includes('302eea662c54bca6730873fe245bec1d69ebc23d'));
      const targets = agent === 'all' ? Object.keys(catalog.targetFolders) : [agent];
      for (const target of targets) {
        assert.ok(prompt.includes(`"${catalog.targetFolders[target]}/typesafe-ai/"`));
        for (const mode of ['link', 'copy']) {
          const plan = catalog.installationPlan(skill.id, target, { mode });
          assert.deepEqual(plan.paths, [`${catalog.targetFolders[target]}/typesafe-ai/SKILL.md`]);
          assert.ok(plan.install.includes(`--target ${target} --mode ${mode}`));
          assert.ok(plan.status.includes(`--target ${target}`));
          assert.ok(plan.uninstall.includes(`uninstall typesafe-ai --target ${target}`));
        }
      }
    }
  }
  const html = fs.readFileSync(path.join(root, 'docs/index.html'), 'utf8');
  assert.ok(html.includes('name="source" value="typesafe"'));
  assert.ok(html.includes('data-source-count="typesafe">1<'));
  assert.ok(html.includes('id="typesafe-collection"'));
});

test('TypeSafe invalid snapshots never copy and clipboard rejection provides the localized manual prompt', async () => {
  const skill = skills.find(skill => skill.id === 'typesafe-ai');
  for (const language of ['vi', 'en']) {
    const window = languageWindow(`?lang=${language}&agent=copilot`);
    window.navigator = { clipboard: { writeText: async () => { throw new Error('Clipboard blocked'); } } };
    let available = false;
    const runtime = browserRuntime(async url => {
      if (url === './skills.min.json') return { ok: true, json: async () => skills };
      assert.equal(url, 'https://vie-agentic-skills.vercel.app/install-manifests/typesafe-ai.json');
      return { ok: true, json: async () => ({ ...manifestFixture(skill), available }) };
    }, window);
    await new Promise(setImmediate);
    clickInstallPrompt(runtime, skill);
    await new Promise(setImmediate);
    assert.equal(runtime.document.getElementById('manual-copy').hidden, true);
    assert.equal(runtime.errors.length, 1);
    available = true;
    const button = clickInstallPrompt(runtime, skill);
    await new Promise(setImmediate);
    assert.equal(button.disabled, false);
    assert.equal(runtime.document.getElementById('manual-copy').hidden, false);
    const field = runtime.document.getElementById('manual-copy-text');
    assert.equal(field.value, catalog.agentInstallPrompt(skill, 'copilot', language));
    assert.ok(field.focused && field.selected);
  }
});

test('all 35 Android skills retain exact source filtering, Apache notices and every localized agent prompt', () => {
  const android = catalog.filterSkills(skills, { sources: ['android'] });
  assert.equal(android.length, 35);
  assert.ok(!android.some(skill => skill.id === 'android-cli'));
  assert.deepEqual(catalog.filterSkills(skills, { query: 'android/skills' }), android);
  assert.equal(catalog.filterSkills(skills, { sources: ['android'], category: 'mobile' }).length, 35);
  assert.equal(catalog.filterSkills(skills, { sources: ['android'], category: 'security' }).length, 0);
  for (const skill of android) {
    assert.equal(skill.source_repo, 'android/skills');
    assert.equal(skill.license, 'Apache-2.0');
    assert.equal(skill.id, path.basename(skill.path));
    assert.ok(catalog.sourceUrl(skill).includes('/6daa53ef27fa2aa87827d183a85c06cedceca833/'));
    for (const language of ['vi', 'en']) {
      assert.ok(i18n.translate('collections.android', language).startsWith('35 '));
      for (const [agent] of catalog.agents) {
        const state = catalog.readCatalogState(catalog.catalogParams({
          language, sources: ['android'], selected: skill.id, target: agent
        }));
        assert.equal(state.language, language);
        assert.equal(state.target, agent);
        assert.equal(state.selected, skill.id);
        assert.deepEqual(state.sources, ['android']);
        const prompt = catalog.agentInstallPrompt(skill, agent, language);
        assert.ok(prompt.startsWith(language === 'vi' ? 'Hãy cài đặt skill' : 'Please install'));
        for (const required of [`/install-manifests/${skill.id}.json`, 'SHA-256', 'LICENSE', '.vas-manifest.json']) assert.ok(prompt.includes(required));
        assert.ok(!prompt.includes('6daa53ef27fa2aa87827d183a85c06cedceca833'));
        const targets = agent === 'all' ? Object.keys(catalog.targetFolders) : [agent];
        for (const target of targets) {
          assert.ok(prompt.includes(`"${catalog.targetFolders[target]}/${skill.id}/"`));
          for (const mode of ['link', 'copy']) {
            const plan = catalog.installationPlan(skill.id, target, { mode });
            assert.deepEqual(plan.paths, [`${catalog.targetFolders[target]}/${skill.id}/SKILL.md`]);
            assert.ok(plan.install.includes(`--target ${target} --mode ${mode}`));
            assert.ok(plan.status.includes(`--target ${target}`));
            assert.ok(plan.uninstall.includes(`uninstall ${skill.id} --target ${target}`));
          }
        }
      }
    }
  }
  const html = fs.readFileSync(path.join(root, 'docs/index.html'), 'utf8');
  assert.ok(html.includes('name="source" value="android"'));
  assert.ok(html.includes('data-source-count="android">35<'));
  assert.ok(html.includes('id="android-collection"'));
});

test('Android snapshots must be available before copying and clipboard failure retains safe manual recovery', async () => {
  const skill = skills.find(skill => skill.id === 'play-policy-insights');
  for (const language of ['vi', 'en']) {
    const window = languageWindow(`?lang=${language}&agent=cursor`);
    window.navigator = { clipboard: { writeText: async () => { throw new Error('Clipboard blocked'); } } };
    let available = false;
    const runtime = browserRuntime(async url => {
      if (url === './skills.min.json') return { ok: true, json: async () => skills };
      assert.equal(url, 'https://vie-agentic-skills.vercel.app/install-manifests/play-policy-insights.json');
      return { ok: true, json: async () => ({ ...manifestFixture(skill), available }) };
    }, window);
    await new Promise(setImmediate);
    clickInstallPrompt(runtime, skill);
    await new Promise(setImmediate);
    assert.equal(runtime.document.getElementById('manual-copy').hidden, true);
    assert.equal(runtime.errors.length, 1);
    available = true;
    const button = clickInstallPrompt(runtime, skill);
    await new Promise(setImmediate);
    assert.equal(button.disabled, false);
    assert.equal(runtime.document.getElementById('manual-copy').hidden, false);
    assert.equal(runtime.document.getElementById('manual-copy-text').value,
      catalog.agentInstallPrompt(skill, 'cursor', language));
  }
});

test('all GameDev workflows retain source identity, distinct names and every bilingual agent destination', () => {
  const gamedev = catalog.filterSkills(skills, { sources: ['gamedev'] });
  assert.equal(gamedev.length, 78);
  assert.deepEqual(catalog.filterSkills(skills, { query: 'gamedev-skills/awesome-gamedev-agent-skills' }), gamedev);
  assert.equal(catalog.filterSkills(skills, { sources: ['gamedev'], category: 'game-development' }).length, 78);
  assert.equal(catalog.filterSkills(skills, { sources: ['gamedev'], category: 'development' }).length, 0);
  for (const id of ['router', 'ebitengine-game', 'gamedev-performance-optimization', 'gamedev-godot-export']) assert.ok(gamedev.some(skill => skill.id === id));
  assert.ok(!gamedev.some(skill => skill.id === 'performance-optimization' || skill.id === 'blender-skills/godot-export'));
  for (const skill of gamedev) {
    assert.equal(skill.license, 'Apache-2.0');
    assert.equal(skill.id, path.basename(skill.path));
    assert.ok(catalog.sourceUrl(skill).includes('/19d93f97c9c1ea0f8b306e77aa81e0d3e352d3e9/'));
    for (const language of ['vi', 'en']) {
      assert.ok(i18n.translate('collections.gamedev', language).startsWith('78 '));
      for (const [agent] of catalog.agents) {
        const state = catalog.readCatalogState(catalog.catalogParams({ language, sources: ['gamedev'], selected: skill.id, target: agent }));
        assert.equal(state.language, language);
        assert.equal(state.selected, skill.id);
        assert.equal(state.target, agent);
        assert.deepEqual(state.sources, ['gamedev']);
        const prompt = catalog.agentInstallPrompt(skill, agent, language);
        assert.ok(prompt.startsWith(language === 'vi' ? 'Hãy cài đặt skill' : 'Please install'));
        for (const required of [`/install-manifests/${skill.id}.json`, 'SHA-256', 'LICENSE', '.vas-manifest.json']) assert.ok(prompt.includes(required));
        assert.ok(!prompt.includes('19d93f97c9c1ea0f8b306e77aa81e0d3e352d3e9'));
        for (const target of agent === 'all' ? Object.keys(catalog.targetFolders) : [agent]) {
          assert.ok(prompt.includes(`"${catalog.targetFolders[target]}/${skill.id}/"`));
          for (const mode of ['link', 'copy']) {
            const plan = catalog.installationPlan(skill.id, target, { mode });
            assert.deepEqual(plan.paths, [`${catalog.targetFolders[target]}/${skill.id}/SKILL.md`]);
            assert.ok(plan.install.includes(`--target ${target} --mode ${mode}`));
            assert.ok(plan.uninstall.includes(`uninstall ${skill.id} --target ${target}`));
          }
        }
      }
    }
  }
  const html = fs.readFileSync(path.join(root, 'docs/index.html'), 'utf8');
  for (const required of ['name="source" value="gamedev"', 'data-source-count="gamedev">78<', 'id="gamedev-collection"']) assert.ok(html.includes(required));
});

test('GameDev refuses unpublished manifests and recovers from clipboard errors in both languages', async () => {
  const skill = skills.find(skill => skill.id === 'router');
  for (const language of ['vi', 'en']) {
    const window = languageWindow(`?lang=${language}&agent=copilot`);
    window.navigator = { clipboard: { writeText: async () => { throw new Error('Clipboard blocked'); } } };
    let available = false;
    const runtime = browserRuntime(async url => {
      if (url === './skills.min.json') return { ok: true, json: async () => skills };
      assert.equal(url, 'https://vie-agentic-skills.vercel.app/install-manifests/router.json');
      return { ok: true, json: async () => ({ ...manifestFixture(skill), available }) };
    }, window);
    await new Promise(setImmediate);
    clickInstallPrompt(runtime, skill);
    await new Promise(setImmediate);
    assert.equal(runtime.document.getElementById('manual-copy').hidden, true);
    assert.equal(runtime.errors.length, 1);
    available = true;
    clickInstallPrompt(runtime, skill);
    await new Promise(setImmediate);
    assert.equal(runtime.document.getElementById('manual-copy').hidden, false);
    assert.equal(runtime.document.getElementById('manual-copy-text').value, catalog.agentInstallPrompt(skill, 'copilot', language));
  }
});

test('shared links retain selected sources and reject unknown source keys', () => {
  const params = catalog.catalogParams({ sources: ['blender', 'mattpocock'], projectPath: '/private/project' });
  assert.deepEqual(catalog.readCatalogState(params).sources, ['blender', 'mattpocock']);
  assert.deepEqual(catalog.readCatalogState('?sources=blender,unknown,constructor,toString,blender').sources, ['blender']);
  assert.ok(!params.includes('private'));
});

test('runbook rendering preserves code verbatim and strips YAML frontmatter', () => {
  const md = '---\nname: example\ndescription: Hidden metadata\n---\n# Runbook\n\n```sh\n./vas install code-review --target codex\necho "<script>"\n```';
  const result = catalog.renderMarkdown(md);
  assert.ok(!result.html.includes('Hidden metadata'));
  assert.ok(result.html.includes('./vas install code-review --target codex'));
  assert.ok(result.html.includes('&lt;script&gt;'));
  assert.equal(result.headings[0].text, 'Runbook');
});

test('untrusted Markdown cannot inject HTML or executable link protocols', () => {
  const result = catalog.renderMarkdown('<img src=x onerror=alert(1)>\n\n[Bad](javascript:alert) [Data](data:text/html,test) [File](file:///etc/passwd)\n\n[Guide](references/guide.md)', 'https://example.com/skills/example/SKILL.md');
  assert.ok(!result.html.includes('<img'));
  assert.ok(!result.html.includes('href="javascript:'));
  assert.ok(!result.html.includes('href="data:'));
  assert.ok(!result.html.includes('href="file:'));
  assert.ok(result.html.includes('href="https://example.com/skills/example/references/guide.md"'));
});

test('real runbooks retain bold links and reference-style links', () => {
  const content = catalog.renderMarkdown(fs.readFileSync(path.join(root, 'skills/content-strategy/SKILL.md'), 'utf8'), 'https://example.com/skills/content-strategy/SKILL.md');
  assert.match(content.html, /<strong><a href="https:\/\/example.com\/skills\/content-strategy\/references\/headless-cms.md"[^>]*>Headless CMS Guide<\/a><\/strong>/);
  const dataflow = catalog.renderMarkdown(fs.readFileSync(path.join(root, 'skills/gcp-dataflow/SKILL.md'), 'utf8'), 'https://example.com/skills/gcp-dataflow/SKILL.md');
  assert.ok(dataflow.html.includes('href="https://example.com/skills/gcp-dataflow/references/python_flex_template_reference.md"'));
  assert.ok(!dataflow.html.includes('[py-flex-ref]:'));
});

test('nested formatting and references retain protocol filtering and literal code', () => {
  const md = '**[Unsafe][bad]** __[Guide][]__ [Guide] [Missing][unknown]\n\n[bad]: javascript:alert\n[guide]: <references/guide.md> "Guide"\n\n```md\n[inside]: references/hidden.md\n```\n\n[inside]';
  const result = catalog.renderMarkdown(md, 'https://example.com/skills/test/SKILL.md');
  assert.ok(!result.html.includes('href="javascript:'));
  assert.ok(result.html.includes('<strong>[Unsafe][bad]</strong>'));
  assert.equal((result.html.match(/href="https:\/\/example.com\/skills\/test\/references\/guide.md"/g) || []).length, 2);
  assert.ok(result.html.includes('[Missing][unknown]'));
  assert.ok(result.html.includes('[inside]: references/hidden.md'));
  assert.ok(!result.html.includes('href="https://example.com/skills/test/references/hidden.md"'));
});

test('runbook headings have stable unique anchors and tables remain structured', () => {
  const result = catalog.renderMarkdown('## Cài đặt\n\nFirst\n\n## Cài đặt\n\n| Tool | Required |\n| --- | --- |\n| Python | Yes |');
  assert.equal(new Set(result.headings.map(h => h.id)).size, 2);
  assert.ok(result.html.includes('<table>'));
  assert.ok(result.html.includes('<th>Tool</th>'));
  assert.ok(result.html.includes('<td>Python</td>'));
});

test('the PDF runbook retains all four extraction steps and their wrapped prerequisites', () => {
  const source = fs.readFileSync(path.join(root, 'skills/pdf/SKILL.md'), 'utf8');
  const extraction = source.split('## Extract selectable text')[1].split('```')[0];
  const result = catalog.renderMarkdown(extraction);
  const lists = [...result.html.matchAll(/<ol(?: [^>]*)?>[\s\S]*?<\/ol>/g)];
  assert.equal(lists.length, 1, 'Wrapped step text must not restart the list');
  assert.equal([...lists[0][0].matchAll(/<li>/g)].length, 4);
  assert.match(lists[0][0], /<li>Read the page count\.[\s\S]*workflow has been agreed; do not attempt password recovery\.<\/li>/);
  assert.match(lists[0][0], /<li>If pages contain no selectable text,[\s\S]*do not present empty extraction as successful document understanding\.<\/li>/);
});

test('ordered lists preserve their start and nested list/code content stays in its parent item', () => {
  const markdown = '3. Parent step\n   wrapped prerequisite\n   - Child task\n     1. Deep task\n     2. Another deep task\n   - Second child\n4. Next step\n\nOutside paragraph.\n\n7. Resumed step\n   ```sh\n   echo "<script>"\n     indented command\n   ```';
  const result = catalog.renderMarkdown(markdown);
  assert.match(result.html, /^<ol start="3"><li><p>Parent step wrapped prerequisite<\/p>\n<ul><li><p>Child task<\/p>\n<ol><li>Deep task<\/li><li>Another deep task<\/li><\/ol><\/li><li>Second child<\/li><\/ul><\/li><li>Next step<\/li><\/ol>/);
  assert.match(result.html, /<p>Outside paragraph\.<\/p>\n<ol start="7"><li>/);
  assert.ok(result.html.includes('echo &quot;&lt;script&gt;&quot;\n  indented command'));
  assert.ok(!result.html.includes('<script>'));
});

test('the senior-frontend table of contents navigates rendered headings in the same reader', () => {
  const source = fs.readFileSync(path.join(root, 'skills/senior-frontend/SKILL.md'), 'utf8');
  const base = 'https://huytran1120.github.io/vie-agentic-skills/skills/senior-frontend/SKILL.md';
  const result = catalog.renderMarkdown(source, base);
  assert.ok(result.headings.some(heading => heading.id === 'runbook-project-scaffolding'));
  assert.ok(result.html.includes('<a href="#runbook-project-scaffolding">Project Scaffolding</a>'));
  assert.ok(!result.html.includes(`${base}#project-scaffolding`));
  assert.ok(!result.html.includes('data-runbook-fragment='));
  const aliases = catalog.renderMarkdown('[First](#setup) [Second](#setup-1) [Unicode](#c%C3%A0i-%C4%91%E1%BA%B7t)\n\n## Setup\n\n## Setup\n\n## Cài đặt');
  for (const href of ['#runbook-setup', '#runbook-setup-2', '#runbook-cai-dat']) assert.ok(aliases.html.includes(`href="${href}"`), href);
  const unsafe = catalog.renderMarkdown('[Local](#%22onfocus=alert) [Unsafe](javascript:alert)');
  assert.ok(!unsafe.html.includes(' onfocus='));
  assert.ok(!unsafe.html.includes('href="javascript:'));
});

test('every interface message and static translation binding supports both languages', () => {
  for (const [key, pair] of Object.entries(i18n.messages)) {
    assert.equal(pair.length, 2, key);
    const values = Object.fromEntries([...pair.join('').matchAll(/\{(\w+)\}/g)].map(match => [match[1], 'example']));
    for (const language of ['vi', 'en']) {
      assert.ok(i18n.translate(key, language, values).trim(), `${language}: ${key}`);
    }
  }
  const html = fs.readFileSync(path.join(root, 'docs/index.html'), 'utf8');
  for (const [, key] of html.matchAll(/data-i18n(?:-(?:aria-label|title|placeholder|content|copy-message))?="([^"]+)"/g)) {
    assert.ok(Object.hasOwn(i18n.messages, key), key);
    assert.doesNotThrow(() => i18n.translate(key, 'en'), key);
  }
  for (const [, key] of html.matchAll(/data-i18n-catalog="([^"]+)"/g)) {
    assert.ok(i18n.catalogText(key, 'vi', 1234).includes('1.234'), key);
    assert.ok(i18n.catalogText(key, 'en', 1234).includes('1,234'), key);
    assert.doesNotThrow(() => i18n.catalogText(key, 'vi', 0), key);
  }
  assert.ok(html.indexOf('src="./i18n.js"') < html.indexOf('src="./catalog.js"'));
  assert.ok(html.includes('id="language-toggle"'));
  assert.throws(() => i18n.translate('missing'), /Missing translation/);
  assert.throws(() => i18n.translate('library', 'invalid'), /Unsupported interface language/);
  assert.throws(() => i18n.translate('hero.agent', 'en'), /Missing translation value/);
});

test('explicit language links override preferences and only known languages are accepted', () => {
  assert.equal(i18n.resolveLanguage('', null), 'vi');
  assert.equal(i18n.resolveLanguage('', 'en'), 'en');
  assert.equal(i18n.resolveLanguage('?lang=vi', 'en'), 'vi');
  assert.equal(i18n.resolveLanguage('?lang=en', 'vi'), 'en');
  for (const invalid of ['constructor', 'toString', 'fr', '<script>']) {
    assert.equal(i18n.resolveLanguage(`?lang=${encodeURIComponent(invalid)}`), 'vi');
  }
  const state = { language: 'en', selected: 'code-review', target: 'codex', query: 'docker', sources: ['blender'], view: 'grid', projectPath: '/private/project', scope: 'project', mode: 'copy' };
  const params = catalog.catalogParams(state);
  assert.equal(catalog.readCatalogState(params).language, 'en');
  assert.equal(catalog.readCatalogState('', 'en').language, 'en');
  assert.equal(catalog.readCatalogState('?lang=vi', 'en').language, 'vi');
  for (const forbidden of ['private', 'projectPath', 'scope', 'mode']) assert.ok(!params.includes(forbidden));
});

test('language changes prompts and validation, never executable commands or installed paths', () => {
  for (const [target] of catalog.agents) {
    for (const mode of ['link', 'copy']) {
      for (const scope of ['repository', 'project', ...(target === 'all' ? [] : ['global'])]) {
        const options = { scope, projectPath: '/Projects/my app', mode };
        const vi = catalog.installationPlan('blender-skills/blender-director', target, options);
        const en = catalog.installationPlan('blender-skills/blender-director', target, { ...options, language: 'en' });
        for (const key of ['install', 'status', 'uninstall', 'paths']) assert.deepEqual(en[key], vi[key]);
        assert.ok(en.prompt.startsWith('Read the runbook'));
        assert.ok(vi.prompt.startsWith('Hãy đọc runbook'));
        assert.ok(en.paths.every(path => en.prompt.includes(JSON.stringify(path))));
      }
    }
  }
  assert.throws(() => catalog.installationPlan('code-review', 'codex', { scope: 'project', language: 'en' }), /Enter an absolute project path/);
  assert.throws(() => catalog.installationPlan('code-review', 'all', { scope: 'global', language: 'en' }), /Choose one agent/);
});

test('localized Markdown controls preserve source text, code and safe links', () => {
  const md = '# Hướng dẫn\n\nGiữ nguyên nội dung.\n\n```sh\necho \"Tiếng Việt & English\"\n```\n\n[Guide](references/guide.md)';
  const vi = catalog.renderMarkdown(md);
  const en = catalog.renderMarkdown(md, 'https://example.invalid/skills/', 'en');
  assert.deepEqual(en.headings, vi.headings);
  assert.equal(en.html.replace('Copy code', 'Sao chép mã'), vi.html);
});

function languageWindow(search = '', saved = null, blocked = false) {
  const location = new URL(`https://example.com/docs/${search}`);
  const storage = new Map(saved ? [['vas-language', saved]] : []);
  const listeners = new Map();
  return {
    location, storage, listeners,
    scrollY: 0,
    scrollTo({ top }) { this.scrollY = top; },
    localStorage: {
      getItem(key) { if (blocked) throw new Error('Storage blocked'); return storage.get(key) || null; },
      setItem(key, value) { if (blocked) throw new Error('Storage blocked'); storage.set(key, value); }
    },
    history: {
      state: null,
      replaceState(state, _title, url) { this.state = state; location.href = new URL(url, location).href; },
      pushState(state, _title, url) { this.state = state; location.href = new URL(url, location).href; }
    },
    addEventListener(name, handler) { listeners.set(name, handler); }
  };
}

test('the GitHub Pages notice tracks filter, agent, language and fragment changes without redirecting', async () => {
  const window = languageWindow();
  window.location.href = 'https://huytran1120.github.io/vie-agentic-skills/?lang=vi&q=docker';
  const runtime = browserRuntime(async () => ({ ok: true, json: async () => skills }), window);
  await new Promise(setImmediate);
  const notice = runtime.elements.get('website-notice'), links = [{}, {}];
  assert.equal(notice.hidden, false);
  notice.querySelectorAll = () => links;
  runtime.document.listeners.get('change')({ target: { id: 'quick-agent-select', value: 'codex' } });
  runtime.elements.get('language-toggle').listeners.get('click')();
  window.location.hash = '#catalog';
  window.listeners.get('hashchange')();
  for (const link of links) {
    const destination = new URL(link.href);
    assert.equal(destination.origin, 'https://vie-agentic-skills.vercel.app');
    assert.equal(destination.searchParams.get('agent'), 'codex');
    assert.equal(destination.searchParams.get('lang'), 'en');
    assert.equal(destination.searchParams.get('q'), 'docker');
    assert.equal(destination.hash, '#catalog');
  }
  assert.equal(window.location.hostname, 'huytran1120.github.io');
});

test('direct links and reloads scroll to a runbook heading after delayed Markdown arrives', async () => {
  for (const fragment of ['#runbook-verify-and-report', '#runbook-%76erify-and-report', '#unknown', '#%invalid']) {
    for (let reload = 0; reload < 2; reload++) {
      const window = languageWindow(`?lang=vi&skill=pdf${fragment}`);
      let release, scrolled = 0;
      const runtime = browserRuntime(url => url === './skills.min.json'
        ? Promise.resolve({ ok: true, json: async () => skills })
        : new Promise(resolve => { release = resolve; }), window);
      await new Promise(setImmediate);
      runtime.document.getElementById('runbook-verify-and-report').scrollIntoView = () => { scrolled++; };
      assert.equal(scrolled, 0);
      release({ ok: true, text: async () => '# PDF\n\n## Verify and report\n\nDone.' });
      await new Promise(setImmediate);
      assert.equal(scrolled, fragment.includes('verify') || fragment.includes('%76erify') ? 1 : 0);
      assert.equal(runtime.errors.length, 0);
    }
  }
});

test('cached reader history restores saved scroll or the destination fragment', async () => {
  const window = languageWindow('?skill=pdf');
  const runtime = browserRuntime(async url => url === './skills.min.json'
    ? { ok: true, json: async () => skills }
    : { ok: true, text: async () => '# PDF\n\n## Verify and report\n\nDone.' }, window);
  await new Promise(setImmediate);
  let headingScrolls = 0, headerScrolls = 0;
  runtime.document.getElementById('runbook-verify-and-report').scrollIntoView = () => { headingScrolls++; };
  runtime.document.getElementById('detail-view').scrollIntoView = () => { headerScrolls++; };
  for (const scroll of [null, 1850]) {
    window.location.search = '?lang=en';
    window.listeners.get('popstate')({ state: null });
    window.location.href = 'https://example.com/docs/?skill=pdf#runbook-verify-and-report';
    window.listeners.get('popstate')({ state: scroll === null ? null : { vas: { scroll } } });
    assert.equal(headerScrolls, 0, 'Cached fragment restoration must not be overwritten by a jump to the reader header');
    if (scroll !== null) assert.equal(window.scrollY, scroll);
  }
  assert.equal(headingScrolls, 1);
});

test('returning to the library restores keyboard focus with a search fallback', async () => {
  for (const visible of [true, false]) {
    const window = languageWindow('?skill=code-review');
    const runtime = browserRuntime(async url => url === './skills.min.json'
      ? { ok: true, json: async () => skills } : { ok: true, text: async () => '# Runbook' }, window);
    await new Promise(setImmediate);
    const result = { dataset: { openSkill: 'code-review' }, focus(options) { this.focused = true; assert.equal(options.preventScroll, true); } };
    runtime.elements.get('skills-results').querySelectorAll = () => visible ? [result] : [];
    const button = { dataset: {}, disabled: false, hasAttribute: name => name === 'data-back-library' };
    runtime.document.listeners.get('click')({ target: { closest: selector => selector === 'button' ? button : null } });
    assert.equal(visible ? result.focused : runtime.elements.get('search-input').focused, true);
  }
});

test('Back reapplies the opened result focus after native fragment restoration', async () => {
  const window = languageWindow('?lang=en&skill=code-review#catalog');
  const runtime = browserRuntime(async url => url === './skills.min.json'
    ? { ok: true, json: async () => skills } : { ok: true, text: async () => '# Runbook' }, window);
  await new Promise(setImmediate);
  const result = { dataset: { openSkill: 'code-review' }, focused: false,
    focus(options) { this.focused = true; assert.equal(options.preventScroll, true); } };
  runtime.elements.get('skills-results').querySelectorAll = () => [result];
  const destination = new URL(window.location.href);
  destination.searchParams.delete('skill');
  window.location.href = destination.href;
  window.listeners.get('popstate')({ state: { vas: { page: 1, scroll: 900, libraryScroll: 900 } } });
  assert.equal(result.focused, true, 'Focus must return immediately while restoring the catalog');
  result.focused = false; // Model native fragment focus moving away after popstate.
  await new Promise(resolve => setTimeout(resolve, 5));
  assert.equal(result.focused, true, 'Native fragment focus must not leave keyboard users on BODY');
  assert.equal(window.scrollY, 900);
});

test('Back restores the loaded result pages and list scroll without sharing installation settings', async () => {
  const window = languageWindow('?lang=en&agent=codex');
  window.scrollY = 1800;
  window.scrollTo = ({ top }) => { window.scrollY = top; };
  const runtime = browserRuntime(async url => url === './skills.min.json'
    ? { ok: true, json: async () => skills } : { ok: true, text: async () => '# Runbook' }, window);
  await new Promise(setImmediate);
  const result = catalog.filterSkills(skills)[8];
  assert.ok(!runtime.elements.get('skills-results').innerHTML.includes(`data-skill="${result.id}"`));
  runtime.elements.get('load-more').listeners.get('click')();
  assert.equal(runtime.elements.get('pagination-status').textContent, `Showing 12 / ${skills.length.toLocaleString('en-US')} runbooks`);
  runtime.document.listeners.get('input')({ target: { id: 'project-path', value: '/private/project' } });
  let previous;
  const push = window.history.pushState.bind(window.history);
  window.history.pushState = (state, title, url) => {
    previous = { state: window.history.state, href: window.location.href };
    push(state, title, url);
  };
  const button = { dataset: { openSkill: result.id }, disabled: false, hasAttribute: () => false };
  runtime.document.listeners.get('click')({ target: { closest: selector => selector === 'button' ? button : null } });
  assert.equal(new URL(window.location.href).searchParams.get('skill'), result.id);
  assert.ok(!JSON.stringify(previous.state).includes('private'));
  assert.ok(!previous.href.includes('page=') && !previous.href.includes('scroll='));
  window.scrollY = 0;
  window.location.href = previous.href;
  window.listeners.get('popstate')({ state: previous.state });
  assert.equal(runtime.elements.get('pagination-status').textContent, `Showing 12 / ${skills.length.toLocaleString('en-US')} runbooks`);
  assert.ok(runtime.elements.get('skills-results').innerHTML.includes(`data-skill="${result.id}"`));
  assert.equal(window.scrollY, 1800);
  assert.equal(runtime.elements.get('library-view').hidden, false);
  assert.equal(runtime.elements.get('search-input').focused, true, 'Back must focus search if the original result is unavailable');
});

test('runbook fragment history leaves native anchor scrolling and the current reader intact', async () => {
  const window = languageWindow('?lang=en&skill=code-review');
  const runtime = browserRuntime(async url => url === './skills.min.json'
    ? { ok: true, json: async () => skills } : { ok: true, text: async () => '# Runbook' }, window);
  await new Promise(setImmediate);
  let scrolled = false;
  runtime.elements.get('detail-view').scrollIntoView = () => { scrolled = true; };
  const content = runtime.elements.get('skill-detail').innerHTML;
  window.location.hash = '#runbook-runbook';
  window.listeners.get('popstate')({ state: null });
  assert.equal(scrolled, false, 'A hash history entry must not jump back to the detail header');
  assert.equal(runtime.elements.get('skill-detail').innerHTML, content);
});

test('header navigation makes one history entry and saves the outgoing reader scroll', async () => {
  for (const fragment of ['#catalog', '#showcase', '#quickstart']) {
    const window = languageWindow('?skill=code-review');
    const runtime = browserRuntime(async url => url === './skills.min.json'
      ? { ok: true, json: async () => skills } : { ok: true, text: async () => '# Runbook' }, window);
    await new Promise(setImmediate);
    window.scrollY = 2800;
    Object.defineProperty(runtime.elements.get('detail-view'), 'hidden', {
      set(value) { if (value) window.scrollY = 0; }, get() { return false; }, configurable: true
    });
    let previous, pushes = 0, prevented = false;
    const push = window.history.pushState.bind(window.history);
    window.history.pushState = (state, title, url) => {
      pushes++; previous = { state: window.history.state, href: window.location.href };
      push(state, title, url);
    };
    const link = { getAttribute: () => fragment };
    runtime.document.listeners.get('click')({
      target: { closest: selector => selector === '[data-library-link]' ? link : null },
      preventDefault() { prevented = true; }
    });
    assert.equal(prevented, true);
    assert.equal(pushes, 1);
    assert.equal(window.location.hash, fragment);
    assert.equal(window.location.search.includes('skill='), false);
    assert.equal(previous.state.vas.scroll, 2800);
    window.location.href = previous.href;
    window.listeners.get('popstate')({ state: previous.state });
    assert.equal(window.scrollY, 2800);
    assert.equal(runtime.elements.get('library-view').hidden, true);
  }
});

test('separate Blog links leave navigation to the browser without opening CLI or changing the reader', async () => {
  const window = languageWindow('?lang=en&agent=claude&skill=code-review');
  const runtime = browserRuntime(async url => url === './skills.min.json'
    ? { ok: true, json: async () => skills } : { ok: true, text: async () => '# Runbook' }, window);
  await new Promise(setImmediate);
  runtime.document.getElementById('cli-setup').open = false;
  const initial = window.location.href;
  const blog = { getAttribute: () => './blog/?lang=en&agent=claude', dataset: { guideLink: '' } };
  runtime.document.listeners.get('click')({
    target: { closest: selector => selector === '[data-guide-link]' ? blog : null },
    preventDefault() { assert.fail('Blog must use native navigation to its separate page'); }
  });
  assert.equal(runtime.elements.get('cli-setup').open, false);
  assert.equal(runtime.elements.get('library-view').hidden, true);
  assert.equal(window.location.href, initial, 'Catalog code must not rewrite the outgoing reader URL');
});

test('modified header clicks retain the browser new-tab behavior and the current reader', async () => {
  const window = languageWindow('?skill=code-review');
  const runtime = browserRuntime(async url => url === './skills.min.json'
    ? { ok: true, json: async () => skills } : { ok: true, text: async () => '# Runbook' }, window);
  await new Promise(setImmediate);
  const link = { getAttribute: () => '#catalog' };
  for (const modifier of [{ metaKey: true }, { ctrlKey: true }, { shiftKey: true }, { button: 1 }]) {
    runtime.document.listeners.get('click')({
      ...modifier,
      target: { closest: selector => selector === '[data-library-link]' ? link : null },
      preventDefault() { assert.fail('A modified link click must retain native browser behavior'); }
    });
    assert.equal(window.location.search.includes('skill=code-review'), true);
    assert.equal(runtime.elements.get('library-view').hidden, true);
  }
});

test('language switching works during loading and preserves query, agent and privacy', async () => {
  let release;
  const window = languageWindow('?q=docker&agent=codex&sources=blender');
  const runtime = browserRuntime(() => new Promise(resolve => { release = resolve; }), window);
  runtime.elements.get('language-toggle').listeners.get('click')();
  assert.equal(runtime.document.documentElement.lang, 'en');
  assert.equal(window.storage.get('vas-language'), 'en');
  assert.deepEqual([...window.storage.keys()], ['vas-language']);
  assert.equal(window.location.search, '?lang=en&q=docker&agent=codex&sources=blender');
  release({ ok: true, json: async () => skills });
  await new Promise(setImmediate);
  assert.ok(runtime.elements.get('results-status').textContent.endsWith(' for “docker”'));
  assert.equal(runtime.elements.get('search-input').value, 'docker');
  assert.equal(runtime.elements.get('language-toggle').textContent, 'VI');
});

test('both interface languages link to the same Vietnamese guide without changing interface localization', async () => {
  for (const language of ['vi', 'en']) {
    const window = languageWindow(`?lang=${language}`);
    const runtime = browserRuntime(async () => ({ ok: true, json: async () => skills }), window);
    await new Promise(setImmediate);
    assert.equal(runtime.document.documentElement.lang, language);
    assert.equal(runtime.elements.get('readme-link').attributes.get('href'), 'https://github.com/huytran1120/vie-agentic-skills/blob/main/README.md');
    runtime.elements.get('language-toggle').listeners.get('click')();
    assert.equal(runtime.document.documentElement.lang, language === 'vi' ? 'en' : 'vi');
    assert.equal(runtime.elements.get('readme-link').attributes.get('href'), 'https://github.com/huytran1120/vie-agentic-skills/blob/main/README.md');
  }
});

test('English loading failures remain actionable and unavailable storage is reported', async () => {
  const window = languageWindow('?lang=en', 'vi', true);
  const runtime = browserRuntime(async () => ({ ok: false, status: 503 }), window);
  await new Promise(setImmediate);
  assert.equal(runtime.elements.get('error-state').hidden, false);
  assert.equal(runtime.elements.get('results-status').textContent, 'Unable to load the catalog. Please try again.');
  assert.equal(runtime.warnings.length, 1);
  runtime.elements.get('language-toggle').listeners.get('click')();
  assert.equal(runtime.document.documentElement.lang, 'vi');
  assert.ok(window.location.search.includes('lang=vi'));
  assert.equal(runtime.elements.get('toast').hidden, false);
  assert.equal(runtime.warnings.length, 2);
});

test('language changes retain theme state and history still reports missing skills', async () => {
  const window = languageWindow('?lang=en');
  const runtime = browserRuntime(async () => ({ ok: true, json: async () => skills }), window);
  await new Promise(setImmediate);
  runtime.elements.get('theme-toggle').listeners.get('click')({});
  assert.equal(runtime.document.documentElement.dataset.theme, 'dark');
  assert.equal(runtime.elements.get('theme-toggle').attributes.get('aria-label'), 'Switch to light theme');
  runtime.elements.get('language-toggle').listeners.get('click')();
  assert.equal(runtime.document.documentElement.dataset.theme, 'dark');
  assert.equal(runtime.elements.get('theme-toggle').attributes.get('aria-label'), 'Bật giao diện sáng');
  window.location.search = '?lang=en&skill=missing-skill';
  window.listeners.get('popstate')();
  assert.equal(runtime.elements.get('toast').hidden, false);
  assert.equal(runtime.elements.get('toast').textContent, 'This skill is no longer in the catalog. Search for another one below.');
});

test('Video Editor DaVinci Resolve skills retain exact source filtering, CC-BY-NC license and agent prompts', () => {
  const videoSkills = catalog.filterSkills(skills, { sources: ['videoeditor'] });
  assert.equal(videoSkills.length, 12);
  const expectedIds = [
    'broll', 'captions', 'edit-video', 'figma-roundtrip',
    'motion-overlays', 'music-and-sound', 'resolve-scripting',
    'rough-cut', 'video-editor-setup', 'vlog-pacing',
    'voice-and-audio', 'youtube-export'
  ];
  assert.deepEqual(videoSkills.map(s => s.id).sort(), expectedIds.sort());

  for (const s of videoSkills) {
    assert.equal(s.source_repo, 'appariciojunior/video-editor-skills');
    assert.equal(s.author, 'appariciojunior');
    assert.equal(s.license, 'CC-BY-NC-4.0');
    assert.equal(s.category, 'media');
  }

  for (const language of ['vi', 'en']) {
    assert.ok(i18n.translate('collections.videoeditor', language).startsWith('12 '));
    for (const [agent] of catalog.agents.filter(([key]) => key !== 'all')) {
      const prompt = catalog.agentInstallPrompt(videoSkills[0], agent, language);
      assert.ok(prompt.includes(`/install-manifests/${videoSkills[0].id}.json`));
      assert.ok(prompt.includes(catalog.targetFolders[agent]));
      assert.ok(prompt.includes('SHA-256'));
      assert.ok(prompt.includes('.vas-manifest.json'));
    }
  }

  const html = fs.readFileSync(path.join(root, 'docs/index.html'), 'utf8');
  assert.ok(html.includes('name="source" value="videoeditor"'));
  assert.ok(html.includes('data-source-count="videoeditor">12<'));
  assert.ok(html.includes('id="videoeditor-collection"'));
});

test('editonny retains exact source filtering, MIT license and agent prompts', () => {
  const editonnySkills = catalog.filterSkills(skills, { sources: ['editonny'] });
  assert.equal(editonnySkills.length, 1);
  const skill = editonnySkills[0];
  assert.equal(skill.id, 'editonny');
  assert.equal(skill.source_repo, 'soumatheusgomes/editonny');
  assert.equal(skill.author, 'Matheus Gomes');
  assert.equal(skill.license, 'MIT');
  assert.equal(skill.category, 'media');
  assert.equal(skill.risk, 'safe');

  for (const language of ['vi', 'en']) {
    assert.ok(i18n.translate('collections.editonny', language).startsWith('1 '));
    for (const [agent] of catalog.agents.filter(([key]) => key !== 'all')) {
      const prompt = catalog.agentInstallPrompt(skill, agent, language);
      assert.ok(prompt.includes(`/install-manifests/editonny.json`));
      assert.ok(prompt.includes(catalog.targetFolders[agent]));
      assert.ok(prompt.includes('SHA-256'));
      assert.ok(prompt.includes('.vas-manifest.json'));
    }
  }

  const html = fs.readFileSync(path.join(root, 'docs/index.html'), 'utf8');
  assert.ok(html.includes('name="source" value="editonny"'));
  assert.ok(html.includes('data-source-count="editonny">1<'));
  assert.ok(html.includes('id="editonny-collection"'));
});

test('teardown retains exact source filtering, MIT license and agent prompts', () => {
  const teardownSkills = catalog.filterSkills(skills, { sources: ['teardown'] });
  assert.equal(teardownSkills.length, 1);
  const skill = teardownSkills[0];
  assert.equal(skill.id, 'teardown');
  assert.equal(skill.source_repo, 'elvarofficial/teardown');
  assert.equal(skill.author, 'Elvar');
  assert.equal(skill.license, 'MIT');
  assert.equal(skill.category, 'media');
  assert.equal(skill.risk, 'safe');

  for (const language of ['vi', 'en']) {
    assert.ok(i18n.translate('collections.teardown', language).startsWith('1 '));
    for (const [agent] of catalog.agents.filter(([key]) => key !== 'all')) {
      const prompt = catalog.agentInstallPrompt(skill, agent, language);
      assert.ok(prompt.includes(`/install-manifests/teardown.json`));
      assert.ok(prompt.includes(catalog.targetFolders[agent]));
      assert.ok(prompt.includes('SHA-256'));
      assert.ok(prompt.includes('.vas-manifest.json'));
    }
  }

  const html = fs.readFileSync(path.join(root, 'docs/index.html'), 'utf8');
  assert.ok(html.includes('name="source" value="teardown"'));
  assert.ok(html.includes('data-source-count="teardown">1<'));
  assert.ok(html.includes('id="teardown-collection"'));
});

test('scenario retains exact source filtering, MIT license and agent prompts', () => {
  const scenarioSkills = catalog.filterSkills(skills, { sources: ['scenario'] });
  assert.equal(scenarioSkills.length, 167);
  assert.equal(catalog.filterSkills(skills, { query: 'scenario-labs/skills' }).length, 167);
  for (const skill of scenarioSkills) {
    assert.equal(skill.source_repo, 'scenario-labs/skills');
    assert.equal(skill.author, 'Scenario Inc.');
    assert.equal(skill.license, 'MIT');
    assert.ok(['media', 'blender', 'game-development'].includes(skill.category));
    assert.equal(skill.risk, 'safe');
  }

  const sample = scenarioSkills.find(s => s.id === 'scenario-blender-expert') || scenarioSkills[0];
  for (const language of ['vi', 'en']) {
    assert.ok(i18n.translate('collections.scenario', language).startsWith('167 '));
    for (const [agent] of catalog.agents.filter(([key]) => key !== 'all')) {
      const prompt = catalog.agentInstallPrompt(sample, agent, language);
      assert.ok(prompt.includes(`/install-manifests/${sample.id}.json`));
      assert.ok(prompt.includes(catalog.targetFolders[agent]));
      assert.ok(prompt.includes('SHA-256'));
      assert.ok(prompt.includes('.vas-manifest.json'));
    }
  }

  const html = fs.readFileSync(path.join(root, 'docs/index.html'), 'utf8');
  assert.ok(html.includes('name="source" value="scenario"'));
  assert.ok(html.includes('data-source-count="scenario">167<'));
  assert.ok(html.includes('id="scenario-collection"'));
});

test('stageshow retains exact source filtering, MIT license and agent prompts', () => {
  const stageshowSkills = catalog.filterSkills(skills, { sources: ['stageshow'] });
  assert.equal(stageshowSkills.length, 1);
  assert.equal(catalog.filterSkills(skills, { query: 'benjitaylor/skills' }).length, 1);
  for (const skill of stageshowSkills) {
    assert.equal(skill.source_repo, 'benjitaylor/skills');
    assert.equal(skill.author, 'Benji Taylor');
    assert.equal(skill.license, 'MIT');
    assert.equal(skill.category, 'frontend');
    assert.equal(skill.risk, 'safe');
  }

  const sample = stageshowSkills[0];
  for (const language of ['vi', 'en']) {
    assert.ok(i18n.translate('collections.stageshow', language).startsWith('1 '));
    for (const [agent] of catalog.agents.filter(([key]) => key !== 'all')) {
      const prompt = catalog.agentInstallPrompt(sample, agent, language);
      assert.ok(prompt.includes(`/install-manifests/${sample.id}.json`));
      assert.ok(prompt.includes(catalog.targetFolders[agent]));
      assert.ok(prompt.includes('SHA-256'));
      assert.ok(prompt.includes('.vas-manifest.json'));
    }
  }

  const html = fs.readFileSync(path.join(root, 'docs/index.html'), 'utf8');
  assert.ok(html.includes('name="source" value="stageshow"'));
  assert.ok(html.includes('data-source-count="stageshow">1<'));
  assert.ok(html.includes('id="stageshow-collection"'));
});

test('stackdiagram retains exact source filtering, MIT license and agent prompts', () => {
  const stackSkills = catalog.filterSkills(skills, { sources: ['stackdiagram'] });
  assert.equal(stackSkills.length, 1);
  assert.equal(catalog.filterSkills(skills, { query: 'caru-ini/stack-diagram' }).length, 1);
  for (const skill of stackSkills) {
    assert.equal(skill.source_repo, 'caru-ini/stack-diagram');
    assert.equal(skill.author, 'caru-ini');
    assert.ok(skill.license.includes('MIT'));
    assert.equal(skill.category, 'architecture');
    assert.equal(skill.risk, 'safe');
  }

  const sample = stackSkills[0];
  for (const language of ['vi', 'en']) {
    assert.ok(i18n.translate('collections.stackdiagram', language).startsWith('1 '));
    for (const [agent] of catalog.agents.filter(([key]) => key !== 'all')) {
      const prompt = catalog.agentInstallPrompt(sample, agent, language);
      assert.ok(prompt.includes(`/install-manifests/${sample.id}.json`));
      assert.ok(prompt.includes(catalog.targetFolders[agent]));
      assert.ok(prompt.includes('SHA-256'));
      assert.ok(prompt.includes('.vas-manifest.json'));
    }
  }

  const html = fs.readFileSync(path.join(root, 'docs/index.html'), 'utf8');
  assert.ok(html.includes('name="source" value="stackdiagram"'));
  assert.ok(html.includes('data-source-count="stackdiagram">1<'));
  assert.ok(html.includes('id="stackdiagram-collection"'));
});

test('gamestudios retains exact source filtering, MIT license and agent prompts', () => {
  const gameStudioSkills = catalog.filterSkills(skills, { sources: ['gamestudios'] });
  assert.equal(gameStudioSkills.length, 74);
  assert.equal(catalog.filterSkills(skills, { query: 'Donchitos/Claude-Code-Game-Studios' }).length, 74);
  for (const skill of gameStudioSkills) {
    assert.equal(skill.source_repo, 'Donchitos/Claude-Code-Game-Studios');
    assert.equal(skill.author, 'Donchitos');
    assert.ok(skill.license.includes('MIT'));
    assert.equal(skill.category, 'game-development');
    assert.equal(skill.risk, 'safe');
  }

  const sample = gameStudioSkills.find(s => s.id === 'setup-engine') || gameStudioSkills[0];
  for (const language of ['vi', 'en']) {
    assert.ok(i18n.translate('collections.gamestudios', language).startsWith('74 '));
    for (const [agent] of catalog.agents.filter(([key]) => key !== 'all')) {
      const prompt = catalog.agentInstallPrompt(sample, agent, language);
      assert.ok(prompt.includes(`/install-manifests/${sample.id}.json`));
      assert.ok(prompt.includes(catalog.targetFolders[agent]));
      assert.ok(prompt.includes('SHA-256'));
      assert.ok(prompt.includes('.vas-manifest.json'));
    }
  }

  const html = fs.readFileSync(path.join(root, 'docs/index.html'), 'utf8');
  assert.ok(html.includes('name="source" value="gamestudios"'));
  assert.ok(html.includes('data-source-count="gamestudios">74<'));
  assert.ok(html.includes('id="gamestudios-collection"'));
});

test('aibusiness retains exact source filtering, MIT license and agent prompts', () => {
  const aiBizSkills = catalog.filterSkills(skills, { sources: ['aibusiness'] });
  assert.equal(aiBizSkills.length, 147);
  assert.equal(catalog.filterSkills(skills, { query: 'minhnv0807/ai-business-skills' }).length, 147);
  for (const skill of aiBizSkills) {
    assert.equal(skill.source_repo, 'minhnv0807/ai-business-skills');
    assert.equal(skill.author, 'AI Business Skills');
    assert.ok(skill.license.includes('MIT'));
    assert.equal(skill.category, 'marketing');
    assert.equal(skill.risk, 'safe');
  }

  const sample = aiBizSkills.find(s => s.id === 'ke-hoach-mkt') || aiBizSkills[0];
  for (const language of ['vi', 'en']) {
    assert.ok(i18n.translate('collections.aibusiness', language).startsWith('147 '));
    for (const [agent] of catalog.agents.filter(([key]) => key !== 'all')) {
      const prompt = catalog.agentInstallPrompt(sample, agent, language);
      assert.ok(prompt.includes(`/install-manifests/${sample.id}.json`));
      assert.ok(prompt.includes(catalog.targetFolders[agent]));
      assert.ok(prompt.includes('SHA-256'));
      assert.ok(prompt.includes('.vas-manifest.json'));
    }
  }

  const html = fs.readFileSync(path.join(root, 'docs/index.html'), 'utf8');
  assert.ok(html.includes('name="source" value="aibusiness"'));
  assert.ok(html.includes('data-source-count="aibusiness">147<'));
  assert.ok(html.includes('id="aibusiness-collection"'));
});

test('agency retains exact source filtering, MIT license and agent prompts', () => {
  const agencySkills = catalog.filterSkills(skills, { sources: ['agency'] });
  assert.equal(agencySkills.length, 283);
  assert.equal(catalog.filterSkills(skills, { query: 'msitarzewski/agency-agents' }).length, 283);
  for (const skill of agencySkills) {
    assert.equal(skill.source_repo, 'msitarzewski/agency-agents');
    assert.equal(skill.author, 'AgentLand Contributors');
    assert.ok(skill.license.includes('MIT'));
    assert.equal(skill.risk, 'safe');
    assert.ok(skill.id.startsWith('agency-'));
  }

  const sample = agencySkills.find(s => s.id === 'agency-software-architect') || agencySkills[0];
  for (const language of ['vi', 'en']) {
    assert.ok(i18n.translate('collections.agency', language).startsWith('283 '));
    for (const [agent] of catalog.agents.filter(([key]) => key !== 'all')) {
      const prompt = catalog.agentInstallPrompt(sample, agent, language);
      assert.ok(prompt.includes(`/install-manifests/${sample.id}.json`));
      assert.ok(prompt.includes(catalog.targetFolders[agent]));
      assert.ok(prompt.includes('SHA-256'));
      assert.ok(prompt.includes('.vas-manifest.json'));
    }
  }

  const html = fs.readFileSync(path.join(root, 'docs/index.html'), 'utf8');
  assert.ok(html.includes('name="source" value="agency"'));
  assert.ok(html.includes('data-source-count="agency">283<'));
  assert.ok(html.includes('id="agency-collection"'));
});

test('scrapecreators retains exact source filtering, MIT license and agent prompts', () => {
  const scSkills = catalog.filterSkills(skills, { sources: ['scrapecreators'] });
  assert.equal(scSkills.length, 13);
  assert.equal(catalog.filterSkills(skills, { query: 'ScrapeCreators/social-media-research-skills' }).length, 13);
  for (const skill of scSkills) {
    assert.equal(skill.source_repo, 'ScrapeCreators/social-media-research-skills');
    assert.equal(skill.author, 'ScrapeCreators');
    assert.ok(skill.license.includes('MIT'));
    assert.equal(skill.risk, 'safe');
  }

  const sample = scSkills.find(s => s.id === 'ad-library-teardown') || scSkills[0];
  for (const language of ['vi', 'en']) {
    assert.ok(i18n.translate('collections.scrapecreators', language).startsWith('13 '));
    for (const [agent] of catalog.agents.filter(([key]) => key !== 'all')) {
      const prompt = catalog.agentInstallPrompt(sample, agent, language);
      assert.ok(prompt.includes(`/install-manifests/${sample.id}.json`));
      assert.ok(prompt.includes(catalog.targetFolders[agent]));
      assert.ok(prompt.includes('SHA-256'));
      assert.ok(prompt.includes('.vas-manifest.json'));
    }
  }

  const html = fs.readFileSync(path.join(root, 'docs/index.html'), 'utf8');
  assert.ok(html.includes('name="source" value="scrapecreators"'));
  assert.ok(html.includes('data-source-count="scrapecreators">13<'));
  assert.ok(html.includes('id="scrapecreators-collection"'));
});

test('n8nmcp retains exact source filtering, MIT license and agent prompts', () => {
  const n8nSkills = catalog.filterSkills(skills, { sources: ['n8nmcp'] });
  assert.equal(n8nSkills.length, 1);
  assert.equal(catalog.filterSkills(skills, { query: 'czlonkowski/n8n-mcp' }).length, 1);
  const [sample] = n8nSkills;
  assert.equal(sample.id, 'n8n-self-hosting');
  assert.equal(sample.source_repo, 'czlonkowski/n8n-mcp');
  assert.equal(sample.author, 'Romuald Czlonkowski');
  assert.equal(sample.license, 'MIT');
  assert.equal(sample.category, 'automation');
  assert.equal(sample.risk, 'safe');

  for (const language of ['vi', 'en']) {
    assert.ok(i18n.translate('collections.n8nmcp', language).startsWith('1 '));
    for (const [agent] of catalog.agents.filter(([key]) => key !== 'all')) {
      const prompt = catalog.agentInstallPrompt(sample, agent, language);
      assert.ok(prompt.includes(`/install-manifests/${sample.id}.json`));
      assert.ok(prompt.includes(catalog.targetFolders[agent]));
      assert.ok(prompt.includes('SHA-256'));
      assert.ok(prompt.includes('.vas-manifest.json'));
    }
  }

  const html = fs.readFileSync(path.join(root, 'docs/index.html'), 'utf8');
  assert.ok(html.includes('name="source" value="n8nmcp"'));
  assert.ok(html.includes('data-source-count="n8nmcp">1<'));
  assert.ok(html.includes('id="n8nmcp-collection"'));
});

test('appllama retains exact source filtering, MIT license and agent prompts', () => {
  const appllamaSkills = catalog.filterSkills(skills, { sources: ['appllama'] });
  assert.equal(appllamaSkills.length, 2);
  assert.equal(catalog.filterSkills(skills, { query: 'Appllama/appllama-skills' }).length, 2);
  for (const skill of appllamaSkills) {
    assert.equal(skill.source_repo, 'Appllama/appllama-skills');
    assert.equal(skill.author, 'Appllama');
    assert.ok(skill.license.includes('MIT'));
    assert.equal(skill.risk, 'safe');
    assert.equal(skill.category, 'mobile');
  }

  const sample = appllamaSkills.find(s => s.id === 'appllama-app-design-skill') || appllamaSkills[0];
  for (const language of ['vi', 'en']) {
    assert.ok(i18n.translate('collections.appllama', language).startsWith('2 '));
    for (const [agent] of catalog.agents.filter(([key]) => key !== 'all')) {
      const prompt = catalog.agentInstallPrompt(sample, agent, language);
      assert.ok(prompt.includes(`/install-manifests/${sample.id}.json`));
      assert.ok(prompt.includes(catalog.targetFolders[agent]));
      assert.ok(prompt.includes('SHA-256'));
      assert.ok(prompt.includes('.vas-manifest.json'));
    }
  }

  const html = fs.readFileSync(path.join(root, 'docs/index.html'), 'utf8');
  assert.ok(html.includes('name="source" value="appllama"'));
  assert.ok(html.includes('data-source-count="appllama">2<'));
  assert.ok(html.includes('id="appllama-collection"'));
});

test('storescreenshots retains exact source filtering, MIT license and agent prompts', () => {
  const storeSkills = catalog.filterSkills(skills, { sources: ['storescreenshots'] });
  assert.equal(storeSkills.length, 1);
  assert.equal(catalog.filterSkills(skills, { query: 'thearkxd/store-screenshots-skill' }).length, 1);
  for (const skill of storeSkills) {
    assert.equal(skill.source_repo, 'thearkxd/store-screenshots-skill');
    assert.ok(skill.license.includes('MIT'));
    assert.equal(skill.category, 'design');
  }

  const sample = storeSkills[0];
  for (const language of ['vi', 'en']) {
    assert.ok(i18n.translate('collections.storescreenshots', language).startsWith('1 '));
    for (const [agent] of catalog.agents.filter(([key]) => key !== 'all')) {
      const prompt = catalog.agentInstallPrompt(sample, agent, language);
      assert.ok(prompt.includes(`/install-manifests/${sample.id}.json`));
      assert.ok(prompt.includes(catalog.targetFolders[agent]));
      assert.ok(prompt.includes('SHA-256'));
      assert.ok(prompt.includes('.vas-manifest.json'));
    }
  }

  const html = fs.readFileSync(path.join(root, 'docs/index.html'), 'utf8');
  assert.ok(html.includes('name="source" value="storescreenshots"'));
  assert.ok(html.includes('data-source-count="storescreenshots">1<'));
  assert.ok(html.includes('id="storescreenshots-collection"'));
});

test('effectivehtml retains exact source filtering, MIT license and agent prompts', () => {
  const effectiveSkills = catalog.filterSkills(skills, { sources: ['effectivehtml'] });
  assert.equal(effectiveSkills.length, 8);
  assert.equal(catalog.filterSkills(skills, { query: 'plannotator/effective-html' }).length, 8);
  for (const skill of effectiveSkills) {
    assert.equal(skill.source_repo, 'plannotator/effective-html');
    assert.ok(skill.license.includes('MIT'));
    assert.equal(skill.category, 'design');
  }

  const sample = effectiveSkills[0];
  for (const language of ['vi', 'en']) {
    assert.ok(i18n.translate('collections.effectivehtml', language).startsWith('8 '));
    for (const [agent] of catalog.agents.filter(([key]) => key !== 'all')) {
      const prompt = catalog.agentInstallPrompt(sample, agent, language);
      assert.ok(prompt.includes(`/install-manifests/${sample.id}.json`));
      assert.ok(prompt.includes(catalog.targetFolders[agent]));
      assert.ok(prompt.includes('SHA-256'));
      assert.ok(prompt.includes('.vas-manifest.json'));
    }
  }

  const html = fs.readFileSync(path.join(root, 'docs/index.html'), 'utf8');
  assert.ok(html.includes('name="source" value="effectivehtml"'));
  assert.ok(html.includes('data-source-count="effectivehtml">8<'));
  assert.ok(html.includes('id="effectivehtml-collection"'));
});

test('videocreation retains exact source filtering, MIT license and agent prompts', () => {
  const videoSkills = catalog.filterSkills(skills, { sources: ['videocreation'] });
  assert.equal(videoSkills.length, 1);
  assert.equal(catalog.filterSkills(skills, { query: 'HaochenSHI66/claude-awesome-video-creation' }).length, 1);
  const [sample] = videoSkills;
  assert.equal(sample.id, 'claude-awesome-video-creation');
  assert.equal(sample.source_repo, 'HaochenSHI66/claude-awesome-video-creation');
  assert.equal(sample.author, 'SHI Haochen (HaochenSHI66)');
  assert.ok(sample.license.includes('MIT'));
  assert.equal(sample.category, 'media');
  assert.equal(sample.risk, 'safe');

  for (const language of ['vi', 'en']) {
    assert.ok(i18n.translate('collections.videocreation', language).startsWith('1 '));
    for (const [agent] of catalog.agents.filter(([key]) => key !== 'all')) {
      const prompt = catalog.agentInstallPrompt(sample, agent, language);
      assert.ok(prompt.includes(`/install-manifests/${sample.id}.json`));
      assert.ok(prompt.includes(catalog.targetFolders[agent]));
      assert.ok(prompt.includes('SHA-256'));
      assert.ok(prompt.includes('.vas-manifest.json'));
    }
  }

  const html = fs.readFileSync(path.join(root, 'docs/index.html'), 'utf8');
  assert.ok(html.includes('name="source" value="videocreation"'));
  assert.ok(html.includes('data-source-count="videocreation">1<'));
  assert.ok(html.includes('id="videocreation-collection"'));
});

test('researchexplainer retains exact source filtering, MIT / CC licenses and agent prompts', () => {
  const reSkills = catalog.filterSkills(skills, { sources: ['researchexplainer'] });
  assert.equal(reSkills.length, 4);
  assert.equal(catalog.filterSkills(skills, { query: 'sepi2p/research-explainer-skill' }).length, 4);
  const reSkill = reSkills.find(s => s.id === 'research-explainer');
  assert.ok(reSkill);
  assert.equal(reSkill.source_repo, 'sepi2p/research-explainer-skill');
  assert.equal(reSkill.author, 'sepi2p');
  assert.ok(reSkill.license.includes('MIT'));
  assert.equal(reSkill.category, 'media');
  assert.equal(reSkill.risk, 'safe');

  for (const language of ['vi', 'en']) {
    assert.ok(i18n.translate('collections.researchexplainer', language).startsWith('4 '));
    for (const [agent] of catalog.agents.filter(([key]) => key !== 'all')) {
      const prompt = catalog.agentInstallPrompt(reSkill, agent, language);
      assert.ok(prompt.includes(`/install-manifests/${reSkill.id}.json`));
      assert.ok(prompt.includes(catalog.targetFolders[agent]));
      assert.ok(prompt.includes('SHA-256'));
      assert.ok(prompt.includes('.vas-manifest.json'));
    }
  }

  const html = fs.readFileSync(path.join(root, 'docs/index.html'), 'utf8');
  assert.ok(html.includes('name="source" value="researchexplainer"'));
  assert.ok(html.includes('data-source-count="researchexplainer">4<'));
  assert.ok(html.includes('id="researchexplainer-collection"'));
});

test('googleskills retains exact source filtering, Apache-2.0 license and agent prompts', () => {
  const gSkills = catalog.filterSkills(skills, { sources: ['googleskills'] });
  assert.equal(gSkills.length, 219);
  assert.equal(catalog.filterSkills(skills, { query: 'google/skills' }).length, 219);
  const gcloudSkill = gSkills.find(s => s.id === 'gcloud');
  assert.ok(gcloudSkill);
  assert.equal(gcloudSkill.source_repo, 'google/skills');
  assert.equal(gcloudSkill.author, 'Google');
  assert.equal(gcloudSkill.license, 'Apache-2.0');
  assert.equal(gcloudSkill.category, 'cloud');
  assert.equal(gcloudSkill.risk, 'safe');

  for (const language of ['vi', 'en']) {
    assert.ok(i18n.translate('collections.googleskills', language).startsWith('219 '));
    for (const [agent] of catalog.agents.filter(([key]) => key !== 'all')) {
      const prompt = catalog.agentInstallPrompt(gcloudSkill, agent, language);
      assert.ok(prompt.includes(`/install-manifests/${gcloudSkill.id}.json`));
      assert.ok(prompt.includes(catalog.targetFolders[agent]));
      assert.ok(prompt.includes('SHA-256'));
      assert.ok(prompt.includes('.vas-manifest.json'));
    }
  }

  const html = fs.readFileSync(path.join(root, 'docs/index.html'), 'utf8');
  assert.ok(html.includes('name="source" value="googleskills"'));
  assert.ok(html.includes('data-source-count="googleskills">219<'));
  assert.ok(html.includes('id="googleskills-collection"'));
});

test('headless retains exact source filtering, MIT license and agent prompts', () => {
  const hSkills = catalog.filterSkills(skills, { sources: ['headless'] });
  assert.equal(hSkills.length, 1);
  assert.equal(catalog.filterSkills(skills, { query: 'kunchenguid/headless' }).length, 1);
  const [headlessSkill] = hSkills;
  assert.ok(headlessSkill);
  assert.equal(headlessSkill.id, 'headless');
  assert.equal(headlessSkill.source_repo, 'kunchenguid/headless');
  assert.equal(headlessSkill.author, 'Kun Chen (kunchenguid)');
  assert.equal(headlessSkill.license, 'MIT');
  assert.equal(headlessSkill.category, 'devops');
  assert.equal(headlessSkill.risk, 'safe');

  for (const language of ['vi', 'en']) {
    assert.ok(i18n.translate('collections.headless', language).startsWith('1 '));
    for (const [agent] of catalog.agents.filter(([key]) => key !== 'all')) {
      const prompt = catalog.agentInstallPrompt(headlessSkill, agent, language);
      assert.ok(prompt.includes(`/install-manifests/${headlessSkill.id}.json`));
      assert.ok(prompt.includes(catalog.targetFolders[agent]));
      assert.ok(prompt.includes('SHA-256'));
      assert.ok(prompt.includes('.vas-manifest.json'));
    }
  }

  const html = fs.readFileSync(path.join(root, 'docs/index.html'), 'utf8');
  assert.ok(html.includes('name="source" value="headless"'));
  assert.ok(html.includes('data-source-count="headless">1<'));
  assert.ok(html.includes('id="headless-collection"'));
});

test('motionprompt retains exact source filtering, MIT license and agent prompts', () => {
  const mpSkills = catalog.filterSkills(skills, { sources: ['motionprompt'] });
  assert.equal(mpSkills.length, 1);
  assert.equal(catalog.filterSkills(skills, { query: 'showheyohtaki/motion-prompt' }).length, 1);
  const [motionSkill] = mpSkills;
  assert.ok(motionSkill);
  assert.equal(motionSkill.id, 'motion-prompt');
  assert.equal(motionSkill.source_repo, 'showheyohtaki/motion-prompt');
  assert.equal(motionSkill.author, 'Shohei Ohtaki (showheyohtaki)');
  assert.equal(motionSkill.license, 'MIT');
  assert.equal(motionSkill.category, 'design');
  assert.equal(motionSkill.risk, 'safe');

  for (const language of ['vi', 'en']) {
    assert.ok(i18n.translate('collections.motionprompt', language).startsWith('1 '));
    for (const [agent] of catalog.agents.filter(([key]) => key !== 'all')) {
      const prompt = catalog.agentInstallPrompt(motionSkill, agent, language);
      assert.ok(prompt.includes(`/install-manifests/${motionSkill.id}.json`));
      assert.ok(prompt.includes(catalog.targetFolders[agent]));
      assert.ok(prompt.includes('SHA-256'));
      assert.ok(prompt.includes('.vas-manifest.json'));
    }
  }

  const html = fs.readFileSync(path.join(root, 'docs/index.html'), 'utf8');
  assert.ok(html.includes('name="source" value="motionprompt"'));
  assert.ok(html.includes('data-source-count="motionprompt">1<'));
  assert.ok(html.includes('id="motionprompt-collection"'));
});





test('janestreet retains exact source filtering, MIT license and agent prompts', () => {
  const jsSkills = catalog.filterSkills(skills, { sources: ['janestreet'] });
  assert.equal(jsSkills.length, 1);
  assert.equal(catalog.filterSkills(skills, { query: 'janestreet/agent_skills' }).length, 1);
  const [socraticSkill] = jsSkills;
  assert.ok(socraticSkill);
  assert.equal(socraticSkill.id, 'socratic-tutor');
  assert.equal(socraticSkill.source_repo, 'janestreet/agent_skills');
  assert.equal(socraticSkill.author, 'Jane Street Group, LLC');
  assert.equal(socraticSkill.license, 'MIT');
  assert.equal(socraticSkill.category, 'education');
  assert.equal(socraticSkill.risk, 'safe');

  for (const language of ['vi', 'en']) {
    assert.ok(i18n.translate('collections.janestreet', language).startsWith('1 '));
    for (const [agent] of catalog.agents.filter(([key]) => key !== 'all')) {
      const prompt = catalog.agentInstallPrompt(socraticSkill, agent, language);
      assert.ok(prompt.includes(`/install-manifests/${socraticSkill.id}.json`));
      assert.ok(prompt.includes(catalog.targetFolders[agent]));
      assert.ok(prompt.includes('SHA-256'));
      assert.ok(prompt.includes('.vas-manifest.json'));
    }
  }

  const html = fs.readFileSync(path.join(root, 'docs/index.html'), 'utf8');
  assert.ok(html.includes('name="source" value="janestreet"'));
  assert.ok(html.includes('data-source-count="janestreet">1<'));
  assert.ok(html.includes('id="janestreet-collection"'));
});

test('claudevideo retains exact source filtering, MIT license and agent prompts', () => {
  const cvSkills = catalog.filterSkills(skills, { sources: ['claudevideo'] });
  assert.equal(cvSkills.length, 1);
  assert.equal(catalog.filterSkills(skills, { query: 'bradautomates/claude-video' }).length, 1);
  const [watchSkill] = cvSkills;
  assert.ok(watchSkill);
  assert.equal(watchSkill.id, 'watch');
  assert.equal(watchSkill.source_repo, 'bradautomates/claude-video');
  assert.equal(watchSkill.author, 'Bradley Bonanno');
  assert.equal(watchSkill.license, 'MIT');
  assert.equal(watchSkill.category, 'media');
  assert.equal(watchSkill.risk, 'safe');

  for (const language of ['vi', 'en']) {
    assert.ok(i18n.translate('collections.claudevideo', language).startsWith('1 '));
    for (const [agent] of catalog.agents.filter(([key]) => key !== 'all')) {
      const prompt = catalog.agentInstallPrompt(watchSkill, agent, language);
      assert.ok(prompt.includes(`/install-manifests/${watchSkill.id}.json`));
      assert.ok(prompt.includes(catalog.targetFolders[agent]));
      assert.ok(prompt.includes('SHA-256'));
      assert.ok(prompt.includes('.vas-manifest.json'));
    }
  }

  const html = fs.readFileSync(path.join(root, 'docs/index.html'), 'utf8');
  assert.ok(html.includes('name="source" value="claudevideo"'));
  assert.ok(html.includes('data-source-count="claudevideo">1<'));
  assert.ok(html.includes('id="claudevideo-collection"'));
});

test('skillevaluator retains exact source filtering, Apache-2.0 license and agent prompts', () => {
  const seSkills = catalog.filterSkills(skills, { sources: ['skillevaluator'] });
  assert.equal(seSkills.length, 1);
  assert.equal(catalog.filterSkills(skills, { query: 'NVIDIA/SkillEvaluator' }).length, 1);
  const [evalSkill] = seSkills;
  assert.ok(evalSkill);
  assert.equal(evalSkill.id, 'skillevaluator');
  assert.equal(evalSkill.canonical_id, 'skillevaluator');
  assert.equal(evalSkill.source_repo, 'NVIDIA/SkillEvaluator');
  assert.equal(evalSkill.license, 'Apache-2.0');
  assert.equal(evalSkill.category, 'agent-evaluation');
  assert.equal(evalSkill.risk, 'safe');

  for (const language of ['vi', 'en']) {
    assert.ok(i18n.translate('collections.skillevaluator', language).startsWith('1 '));
    for (const [agent] of catalog.agents.filter(([key]) => key !== 'all')) {
      const prompt = catalog.agentInstallPrompt(evalSkill, agent, language);
      assert.ok(prompt.includes(`/install-manifests/${evalSkill.id}.json`));
      assert.ok(prompt.includes(catalog.targetFolders[agent]));
      assert.ok(prompt.includes('SHA-256'));
      assert.ok(prompt.includes('.vas-manifest.json'));
    }
  }

  const html = fs.readFileSync(path.join(root, 'docs/index.html'), 'utf8');
  assert.ok(html.includes('name="source" value="skillevaluator"'));
  assert.ok(html.includes('data-source-count="skillevaluator">1<'));
  assert.ok(html.includes('id="skillevaluator-collection"'));
});

test('motion graphics and Blender 5.x batch retains exact source filtering, licenses and agent prompts', () => {
  const html = fs.readFileSync(path.join(root, 'docs/index.html'), 'utf8');
  const checks = [
    { source: 'reanimate', repo: 'NiazMorshed2007/reanimate', count: 1, sampleId: 'reanimate', license: 'MIT', category: 'media' },
    { source: 'huashuartmotion', repo: 'alchaincyf/huashu-art-motion', count: 1, sampleId: 'huashu-art-motion', license: 'MIT', category: 'media' },
    { source: 'anidoodle', repo: 'alexgreensh/anidoodle', count: 1, sampleId: 'anidoodle', license: 'Apache-2.0', category: 'media' },
    { source: 'cinetic', repo: 'Leonxlnx/cinetic', count: 1, sampleId: 'cinetic', license: 'MIT', category: 'media' },
    { source: 'el4cteoblender', repo: 'EL4CTEO/blender-skills', count: 31, sampleId: 'blender-core', license: 'MIT', category: 'graphics-processing' },
  ];

  for (const item of checks) {
    const filtered = catalog.filterSkills(skills, { sources: [item.source] });
    assert.equal(filtered.length, item.count, item.source);
    assert.equal(catalog.filterSkills(skills, { query: item.repo }).length, item.count, item.repo);
    const sample = filtered.find(s => s.id === item.sampleId);
    assert.ok(sample, item.sampleId);
    assert.equal(sample.canonical_id, item.sampleId);
    assert.equal(sample.source_repo, item.repo);
    assert.equal(sample.license, item.license);
    assert.equal(sample.category, item.category);

    for (const language of ['vi', 'en']) {
      assert.ok(i18n.translate(`collections.${item.source}`, language).startsWith(`${item.count} `));
      for (const [agent] of catalog.agents.filter(([key]) => key !== 'all')) {
        const prompt = catalog.agentInstallPrompt(sample, agent, language);
        assert.ok(prompt.includes(`/install-manifests/${sample.id}.json`));
        assert.ok(prompt.includes(catalog.targetFolders[agent]));
        assert.ok(prompt.includes('SHA-256'));
        assert.ok(prompt.includes('.vas-manifest.json'));
      }
    }

    assert.ok(html.includes(`name="source" value="${item.source}"`));
    assert.ok(html.includes(`data-source-count="${item.source}">${item.count}<`));
    assert.ok(html.includes(`id="${item.source}-collection"`));
  }
});

test('public copy validates the manifest URL included in the prompt', () => {
  const skill = {id:'frontend-design'};
  for (const hostname of ['vie-agentic-skills.vercel.app','vas-brown-eight.vercel.app']) {
    assert.equal(catalog.manifestFetchUrl(skill,'.',{hostname}), catalog.installManifestUrl(skill));
  }
  assert.equal(catalog.manifestFetchUrl(skill,'../_site',{hostname:'127.0.0.1'}),'../_site/install-manifests/frontend-design.json');
});
