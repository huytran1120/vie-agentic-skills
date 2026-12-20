/* Run on the same compact catalog that ships to browsers. No network or model calls. */
const { performance } = require('node:perf_hooks');
const catalog = require('../docs/catalog.js');
const templates = require('../docs/workflows.js');
const skills = require('../docs/skills.min.json');
const packs = require('../docs/packs.json');
const fixtures = require('../tests/fixtures/workflow-intents.json');
const ids = new Set(skills.map(s => s.id));

function baseline(query) {
  const flow = templates.workflows[templates.match(query)];
  return flow ? flow.steps.map(([id]) => [id]) : [];
}

// One distinct suggestion per required step. Extra steps cannot hide forbidden IDs.
function passes(row, steps) {
  if (row.clarify) return steps.length === 0;
  if (steps.flat().some(id => !ids.has(id) || row.exclude.includes(id))) return false;
  const used = new Set();
  return row.required.every(choices => {
    const at = steps.findIndex((options, i) => !used.has(i) && options.slice(0, 3).some(id => choices.includes(id)));
    if (at < 0) return false;
    used.add(at);
    return true;
  });
}

function evaluate(rows, recommend, verbose = false) {
  const times = [];
  let matched = 0, abstained = 0, total = 0, ambiguous = 0, first = 0;
  for (const row of rows) {
    const begin = performance.now();
    const steps = recommend(row.query);
    times.push(performance.now() - begin);
    const ok = passes(row, steps);
    if (row.clarify) { ambiguous++; abstained += Number(ok); }
    else {
      total++; matched += Number(ok);
      first += Number(passes(row, steps.map(ids => ids.slice(0, 1))));
    }
    if (!ok && verbose) console.log(row.query, JSON.stringify(steps));
  }
  times.sort((a,b) => a-b);
  return { first, matched, total, abstained, ambiguous, p95ms: +times[Math.ceil(times.length*.95)-1].toFixed(2) };
}

// Keep the experimental index out of the production payload.
function bm25(skills, normalize) {
  const index = new Map(), lengths = new Map();
  let mean = 0;
  for (const skill of skills) {
    const fields = [skill.id, skill.name, skill.category, ...(skill.tags || []), skill.description];
    const words = normalize(fields.join(' ')).replace(/[^a-z0-9]+/g,' ').trim().split(' ');
    mean += words.length;
    lengths.set(skill, words.length);
    for (const word of words) {
      if (!index.has(word)) index.set(word, new Map());
      const posting = index.get(word);
      posting.set(skill, (posting.get(skill) || 0) + 1);
    }
  }
  mean /= skills.length;
  return terms => {
    const scores = new Map();
    for (const term of terms) {
      const posting = index.get(term);
      if (!posting) continue;
      const weight = Math.log(1 + (skills.length - posting.size + .5) / (posting.size + .5));
      for (const [s, count] of posting) {
        const saturation = count * 2.2 / (count + 1.2 * (.25 + .75 * lengths.get(s) / mean));
        scores.set(s, (scores.get(s) || 0) + weight * saturation);
      }
    }
    return [...scores];
  };
}

if (require.main === module) {
  const flags = process.argv.slice(2);
  const modes = flags.includes('--baseline') ? ['3.0'] : ['3.0', 'catalog', 'bm25'];
  for (const mode of modes) {
    const start = performance.now();
    const engine = mode === '3.0' ? null : require('../docs/workflow-ranking.js').create(skills, catalog, templates, packs, mode === 'bm25' ? bm25(skills, catalog.normalize) : null);
    const recommend = engine ? q => engine.suggest(q).steps.map(s => [s.id, ...s.alternatives]) : baseline;
    console.log(mode, 'init ms', (performance.now()-start).toFixed(1));
    for (const split of flags.includes('--dev') ? ['dev'] : ['dev','holdout','all']) {
      const rows = fixtures.filter(f => split === 'all' || f.split === split);
      console.log(split, JSON.stringify(evaluate(rows, recommend, flags.includes('--verbose') && split === 'dev')));
    }
  }
}
module.exports = { passes, evaluate, baseline };
