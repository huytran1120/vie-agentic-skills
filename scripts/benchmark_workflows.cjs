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

if (require.main === module) {
  const flags = process.argv.slice(2);
  const modes = flags.includes('--baseline') ? ['3.0'] : ['3.0', 'catalog', 'bm25'];
  for (const mode of modes) {
    const start = performance.now();
    const engine = mode === '3.0' ? null : require('../docs/workflow-ranking.js').create(skills, catalog, templates, packs, mode);
    const recommend = engine ? q => engine.suggest(q).steps.map(s => [s.id, ...s.alternatives]) : baseline;
    console.log(mode, 'init ms', (performance.now()-start).toFixed(1));
    for (const split of flags.includes('--dev') ? ['dev'] : ['dev','holdout','all']) {
      const rows = fixtures.filter(f => split === 'all' || f.split === split);
      console.log(split, JSON.stringify(evaluate(rows, recommend, flags.includes('--verbose') && split === 'dev')));
    }
  }
}
module.exports = { passes, evaluate, baseline };
