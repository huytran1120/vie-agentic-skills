const { test } = require('node:test');
const assert = require('node:assert/strict');
const { mkdtempSync, copyFileSync, readFileSync, rmSync } = require('node:fs');
const { join } = require('node:path');
const { gzipSync } = require('node:zlib');
const { execFileSync } = require('node:child_process');
const createLoader = require('../docs/catalog-data.js');
const summaries = require('../docs/skills.min.json');
const metadata = require('../docs/skills.meta.json');

test('published catalog fetches one small detail shard and preserves all searchable fields', async t => {
  const root = mkdtempSync(join(require('node:os').tmpdir(), 'catalog-data-'));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  for (const name of ['skills.min.json', 'skills.meta.json']) copyFileSync(join(__dirname, '../docs', name), join(root, name));
  execFileSync('python3', ['-B', '-c', 'import sys,pathlib;from site_builder.catalog_data import publish_catalog_data;publish_catalog_data(pathlib.Path(sys.argv[1]))', root],
    { cwd: join(__dirname, '../scripts') });
  const requests = [];
  const loader = createLoader(async url => {
    requests.push(url);
    const bytes = readFileSync(join(root, url));
    assert.ok(gzipSync(bytes).length < (url.includes('search') ? 650000 : 32000));
    return JSON.parse(bytes);
  }, true);
  for (const i of [0, 64]) {
    const row = summaries[i];
    assert.deepEqual(await loader.detail(summaries, row.id), { ...row, ...metadata[row.id] });
  }
  assert.deepEqual(requests, ['./catalog-data/0.json']);
  const apply = await loader.search();
  const enriched = apply(summaries);
  for (const row of enriched) {
    for (const key of ['description', 'author', 'source_repo', 'source', 'license']) {
      assert.equal(row[key], metadata[row.id][key] ?? null, row.id);
    }
  }
  const selected = await loader.detail(enriched, enriched[0].id);
  assert.equal(apply([selected])[0], selected);
  assert.deepEqual(requests, ['./catalog-data/0.json', './catalog-data/search.json']);
});

test('a failed detail transfer can be retried independently', async () => {
  let attempts = 0;
  const loader = createLoader(async () => {
    if (!attempts++) throw Error('offline');
    return metadata;
  }, true);
  await assert.rejects(loader.detail(summaries, summaries[0].id), /offline/);
  assert.equal((await loader.detail(summaries, summaries[0].id)).id, summaries[0].id);
});
