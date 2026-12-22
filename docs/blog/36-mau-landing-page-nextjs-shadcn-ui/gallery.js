(() => {
  const grid = document.querySelector('.lp-grid');
  const tools = document.getElementById('lp-tools');
  const cards = [...grid.querySelectorAll('section')];
  const query = document.getElementById('lp-query');
  const style = document.getElementById('lp-style');
  const count = document.getElementById('lp-count');
  const normalize = text => text.toLowerCase().normalize('NFD')
    .replace(/[\u0300-\u036f]/g,'').replace(/đ/g,'d').replace(/\s+/g,' ').trim();
  function filter() {
    const terms = normalize(query.value).split(' ');
    let total = 0;
    for (const card of cards) {
      const text = normalize(card.textContent + ' ' + card.dataset.group);
      card.hidden = !!(style.value && style.value !== card.dataset.group) ||
        !terms.every(term => text.includes(term));
      if (!card.hidden) total++;
    }
    const en = document.documentElement.lang === 'en';
    style.options[0].textContent = en ? 'All styles' : 'Tất cả phong cách';
    showDeposit();
    count.textContent = total ? total+' / '+cards.length+(en?' templates':' mẫu')
      : en?'No match. Try a different search.':'Chưa có kết quả. Thử từ khóa khác.';
  }
  function clear() {
    query.value = '';
    style.value = '';
    filter();
  }
  function revealTarget() {
    const card = document.getElementById(location.hash.slice(1));
    if (card && grid.contains(card) && card.hidden) {
      clear();
      card.scrollIntoView();
    }
  }
  for (const img of grid.querySelectorAll('img')) {
    img.addEventListener('error', () => { img.hidden = true; });
    if (img.complete && !img.naturalWidth) img.hidden = true;
  }
  query.addEventListener('input',filter);
  style.addEventListener('change',filter);
  document.getElementById('lp-reset').addEventListener('click', () => { clear(); query.focus(); });
  window.addEventListener('hashchange',revealTarget);
  window.addEventListener('pageshow',filter);
  new MutationObserver(filter).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
  const guests = document.getElementById('lp-guests');
  function showDeposit() {
    const n = Number(guests.value);
    const amount = n < 6 ? 0 : n * 10;
    document.getElementById('lp-deposit').textContent = document.documentElement.lang === 'en'
      ? n+(n === 1 ? ' guest' : ' guests')+' · Deposit €'+amount
      : n+' khách · Đặt cọc '+amount+' €';
  }
  guests.addEventListener('input',showDeposit);
  document.getElementById('lp-booking').hidden = false;
  tools.hidden = false;
  filter();
  revealTarget();
})();
