/* Search and runbook metadata are independent. Keep summaries usable while loading. */
(function () {
  'use strict';
  function createLoader(fetchJson, published) {
    const requests = new Map();
    function get(key) {
      const url = published ? `./catalog-data/${key}.json` : './skills.meta.json';
      if (!requests.has(url)) {
        requests.set(url, fetchJson(url).catch(error => { requests.delete(url); throw error; }));
      }
      return requests.get(url);
    }
    function merge(skill, row) {
      if (row?.path !== `skills/${skill.id}` || typeof row.description !== 'string') {
        throw new Error('Inconsistent skill metadata');
      }
      return { ...row, ...skill, description: row.description };
    }
    async function search() {
      const data = await get('search');
      return skills => skills.map(skill => {
        if (skill.path) return skill;
        const row = data[skill.id];
        if (!published) return merge(skill, row);
        if (!Array.isArray(row) || typeof row[0] !== 'string') throw new Error('Missing search row');
        const [tail, source, source_repo, author, license] = row;
        const description = skill.description.replace(/…$/, '') + tail;
        return { ...skill, description, source, source_repo, author, license };
      });
    }
    async function detail(skills, id) {
      const index = skills.findIndex(skill => skill.id === id);
      if (index < 0 || skills[index].path) return null;
      const data = await get(index % 64);
      return merge(skills[index], data[id]);
    }
    return { search, detail };
  }
  if (typeof module !== 'undefined' && module.exports) module.exports = createLoader;
  else globalThis.VASCatalogData = createLoader;
}());
