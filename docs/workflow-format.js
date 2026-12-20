/* v1 stores instructions, never a shell command or a local installation path. */
(function () {
  'use strict';
  const limit = 24;
  const exact = (obj, keys) => obj && typeof obj === 'object' && !Array.isArray(obj) &&
    Object.keys(obj).length === keys.length && keys.every(key => Object.hasOwn(obj, key));
  const text = (s, max) => typeof s === 'string' && s.trim() && !s.includes('\0') && [...s].length <= max;
  function validate(flow, skills, targets) {
    if (!exact(flow, ['schema','version','title','language','target','steps']) ||
        flow.schema !== 'vas-workflow' || flow.version !== 1 || !text(flow.title, 160) ||
        !['vi','en'].includes(flow.language) || !targets.includes(flow.target) ||
        !Array.isArray(flow.steps) || !flow.steps.length || flow.steps.length > limit) {
      throw new Error('Invalid workflow');
    }
    const used = new Set();
    for (const step of flow.steps) {
      if (!exact(step, ['skill','task']) || !text(step.task, 1200) || !skills.has(step.skill) ||
          !/^\w[\w.-]*(?:\/\w[\w.-]*)*$/.test(step.skill) || used.has(step.skill)) {
        throw new Error('Invalid workflow step');
      }
      used.add(step.skill);
    }
    return flow;
  }

  function compile(flow, brief, skills, targets) {
    validate(flow, skills, targets);
    const en = flow.language === 'en';
    const prompt = [
      brief.trim() || flow.title,
      en ? 'Ask for missing inputs before starting. Use these skills in order.' :
        'Hỏi lại nếu thiếu đầu vào. Dùng lần lượt các skill sau.',
      ...flow.steps.map(({skill,task},i) => (i+1) + '. ' + skill + ' — ' + task),
      en ? 'Report the output files, checks performed and any unresolved issues.' :
        'Báo lại tệp đầu ra, các kiểm tra đã chạy và vấn đề còn lại.'
    ].join('\n');
    const command = './vas install ' + flow.steps.map(s => s.skill).join(' ') + ' --target ' + flow.target + ' --mode link';
    return { command, prompt };
  }
  const api = { limit, validate, compile };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else window.VASWorkflowFormat = api;
})();
