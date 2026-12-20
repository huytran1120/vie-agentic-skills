/* Short-lived, immutable edits. Changing language or target is not a step edit. */
(function () {
  'use strict';
  const format = typeof module !== 'undefined' && module.exports ? require('./workflow-format.js') : window.VASWorkflowFormat;
  function create(initial, catalog) {
    let value = initial;
    const history = [];
    function check(steps) {
      if (steps.length > format.limit || steps.some(s => !catalog.has(s.id)) ||
          new Set(steps.map(s => s.id)).size !== steps.length) throw new Error('Invalid skill selection');
    }
    check(value.steps);
    function update(steps, needsPayment = value.needsPayment) {
      check(steps);
      history.push(value);
      if (history.length > 32) history.shift();
      value = {steps, needsPayment, unresolved:value.unresolved};
    }
    function index(at) {
      if (!Number.isInteger(at) || at < 0 || at >= value.steps.length) throw new RangeError('Invalid step');
      return at;
    }
    const manual = id => ({id,reason:'manual',alternatives:[]});
    return {
      get value() { return value; },
      get canUndo() { return !!history.length; },
      undo() {
        if (!history.length) return false;
        value = history.pop();
        return true;
      },
      add(id) { update([...value.steps,manual(id)]); },
      remove(at) { const steps = value.steps.slice(); steps.splice(index(at),1); update(steps); },
      replace(at,id) { const steps = value.steps.slice(); steps[index(at)] = manual(id); update(steps); },
      move(from,to) {
        const steps = value.steps.slice();
        const [item] = steps.splice(index(from),1);
        steps.splice(index(to),0,item);
        update(steps);
      },
      payment(id, at = value.steps.length) {
        const steps = value.steps.slice();
        if (id) steps.splice(at,0,manual(id));
        update(steps,false);
      }
    };
  }
  const api = { create };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else window.VASWorkflowBuilder = api;
})();
