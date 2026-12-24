// Exercise the same manifests that Copy Agent Prompt gives to a fresh project.
const assert = require('node:assert/strict');
const {createHash} = require('node:crypto');
const {readFile} = require('node:fs/promises');
const path = require('node:path');
const catalog = require('../docs/catalog.js');
const cases = require('../tests/fixtures/product-briefs.json');
const skills = require('../docs/skills.min.json');

async function download(url) {
  const response = await fetch(url, {signal:AbortSignal.timeout(30000)});
  if (!response.ok) throw Error('HTTP '+response.status+' '+url);
  return Buffer.from(await response.arrayBuffer());
}

async function verify() {
  const build = process.argv.includes('--production-build');
  if (build && process.env.VERCEL_ENV !== 'production') return;
  const ids = new Set(cases.flatMap(row => row.skills));
  for (const id of ids) {
    const skill = skills.find(row => row.id === id);
    const url = catalog.installManifestUrl(skill);
    const raw = build ? await readFile(path.join(__dirname,'../_site/install-manifests',id+'.json')) : await download(url);
    const manifest = catalog.validateInstallManifest(JSON.parse(raw),skill);
    const revision = process.env.VERCEL_GIT_COMMIT_SHA;
    if (build && revision) assert.equal(manifest.revision,revision);
    for (const file of manifest.files) {
      const bytes = await download(file.url);
      assert.equal(bytes.length,file.bytes,file.url);
      assert.equal(createHash('sha256').update(bytes).digest('hex'),file.sha256,file.url);
    }
    console.log(id, manifest.revision, manifest.files.length+' verified files');
  }
}
verify().catch(error => { console.error(error.message); process.exitCode = 1; });
