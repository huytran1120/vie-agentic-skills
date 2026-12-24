/* A goal can be a complete Remix recipe or one catalog task. Keep the two
   separate so an edited plan never inherits a demo or a benchmark score. */
(function () {
  'use strict';
  const hints = {
    'react-best-practices': 'react|reactjs',
    'supabase': 'supabase',
    'test-driven-development': 'tdd|test driven development',
    'nextjs-best-practices': 'next js|nextjs',
    'nextjs-supabase-auth': 'supabase auth|dang nhap supabase',
    'stripe-integration': 'stripe',
    'paypal-integration': 'paypal',
    'tailwind-design-system': 'tailwind|tailwindcss',
    'webapp-testing': 'test website|test web|kiem thu giao dien|kiem thu website',
    playwright: 'playwright',
    'accessibility-auditor': 'accessibility|wcag|kha nang tiep can',
    'code-review': 'pull request|code review|review code',
    'github-actions': 'github actions|ci cd',
    'docker-expert': 'docker|dockerfile',
    'kubernetes-deployment': 'kubernetes|k8s',
    'terraform-infrastructure': 'terraform',
    'vercel-deploy': 'deploy to vercel|deploy len vercel|trien khai len vercel',
    'postgres-schema-design': 'postgres|postgresql',
    'fastapi-pro': 'fastapi',
    'api-contract-testing': 'api contract|contract testing',
    'graphql-schema': 'graphql schema',
    'python-testing-patterns': 'python testing|python test|test python|kiem thu python|pytest',
    'django-pro': 'django',
    'swiftui-ui-patterns': 'swiftui',
    'react-native': 'react native',
    'flutter-expert': 'flutter',
    'rust-cli-builder': 'rust cli',
    'i18n-localization': 'da ngon ngu|i18n|localization',
    'literature-search-arxiv': 'arxiv',
    'ml-paper-writing': 'viet bai nghien cuu|write a research paper',
    'docx': 'word document|tai lieu word|docx',
    'xlsx': 'excel|xlsx|bang tinh',
    'pdf': 'pdf',
    'watch': 'transcribe video|summarize video|tom tat video',
    'api-design-principles': 'build an api|design an api|thiet ke api|rest api',
    'security-and-hardening': 'kiem tra bao mat|security review|bao mat ung dung|bao mat'
  };
  const clean = s => s.replace(/[^a-z0-9]+/g, ' ').trim();
  const contains = (text, phrase) => (' ' + text + ' ').includes(' ' + phrase + ' ');
  const ignored = new Set(('the a an this for and with my using please create build setup set up make use ' +
    'toi can minh muon dung su dung bang tao viet cho voi lam va tren mot giup de thu hien').split(' '));

  // Match the business deliverable across clauses before ranking individual nouns.
  const productBriefs = [
    {
      domain: /\b(ca phe|cafe|coffee shop|coffeehouse)\b/,
      deliverable: /\b(landing page|website|web site|homepage|trang web|trang dich|trang gioi thieu)\b/,
      features: /\b(menu|thuc don|gia mon|ban do|chi duong|directions|location|maps?|opening hours|gio mo cua)\b/,
      steps: [
        ['html-wireframe','Phác bố cục trang quán với thực đơn, giờ mở cửa và địa chỉ.','Lay out the café menu, opening hours and address.'],
        ['frontend-design','Hiển thị món và giá trên điện thoại, thêm liên kết chỉ đường tới quán.','Build the mobile menu with prices and a directions link to the café.'],
        ['webapp-testing','Kiểm tra giá món và đích đến của liên kết bản đồ trên màn hình nhỏ.','Verify menu prices and the map destination on a small screen.']
      ]
    },
    {
      domain: /\b(tiem nail|salon|tiem lam mong|nail studio|nail bar)\b/,
      deliverable: /\b(dat lich|lich hen|giu cho|booking|book|appointments?|scheduling)\b/,
      features: /\b(chon gio|khung gio|lich|ca trong|chu tiem|slot|slots|time|owner|calendar|schedule|appointments?)\b/,
      steps: [
        ['database-design','Mô hình hóa dịch vụ, khung giờ và lịch hẹn. Ngăn hai khách giữ cùng một chỗ.','Model services, time slots and appointments. Prevent overlapping bookings.'],
        ['frontend-design','Cho khách chọn giờ trống và cho chủ tiệm xem lịch hẹn theo ngày.','Let customers pick a free slot and the owner view the daily schedule.'],
        ['webapp-testing','Đặt thử một lịch hẹn, kiểm tra lịch của chủ tiệm và thử đặt trùng giờ.','Book an appointment, check the owner’s daily schedule and test a conflicting booking.']
      ]
    },
    {
      exportsTransactions: true,
      domain: /\b(thu chi|chi tieu|expenses?|income and spending|income and expenditure|household budget|family budget)\b/,
      deliverable: /\b(quan ly|theo doi|ghi chep|ung dung|tracker|track|tracking|manage|app)\b/,
      features: /\b(thu nhap|chi tieu|chi phi|tong|danh muc|thang|income|spending|categor(y|ies)|monthly|totals?)\b/,
      steps: [
        ['database-design','Lưu khoản thu, khoản chi, ngày, danh mục và số tiền để tổng hợp theo tháng.','Model dated income and expense entries with categories and amounts for monthly totals.'],
        ['frontend-design','Tạo màn hình nhập giao dịch, lọc theo tháng và xem số dư.','Build transaction entry, monthly filters and a balance view.'],
        ['webapp-testing','Nhập một khoản thu và một khoản chi, đối chiếu số dư với phép tính tay.','Enter an income and an expense and reconcile the balance with a manual calculation.']
      ]
    }
  ];
  const spreadsheetExport = ['xlsx','Xuất giao dịch ra Excel và đối chiếu tổng với số dư trong ứng dụng.','Export transactions to Excel and reconcile totals with the app balance.'];

  function create(skills, catalog, templates, packs = [], retrieve = null) {
    const byId = new Map(skills.map(s => [s.id, s]));
    const { normalize, vietnameseTasks, filterSkills } = catalog;
    const preferred = new Set(packs.flatMap(p => p.skills));
    const phrases = [];
    for (const [id, tasks] of vietnameseTasks) {
      for (const {phrase} of tasks) phrases.push([id, clean(phrase)]);
    }
    for (const [id, aliases] of Object.entries(hints)) {
      for (const phrase of aliases.split('|')) phrases.push([id, phrase]);
    }
    phrases.sort((a,b) => b[1].length - a[1].length);
    function rank(input) {
      const query = normalize(input).trim();
      if (!query) return [];
      const terms = [...new Set(clean(query).split(' ').filter(w => w && !ignored.has(w)))].slice(0,12);
      if (!terms.length) return byId.has(query) ? [{id:query, score:100}] : [];
      let candidates;
      if (retrieve) {
        candidates = retrieve(terms);
      } else {
        candidates = filterSkills(skills, { query:terms.join(' ') }).map(s => [s,0]);
      }
      const ranked = candidates.map(([s, relevance]) => {
        const title = clean(normalize(s.id + ' ' + (s.name || '')));
        const tags = clean(normalize([s.category, ...(s.tags || [])].join(' ')));
        const exact = s.id === query || clean(s.id) === clean(query);
        let score = (exact ? 100 : 0) + (preferred.has(s.id) ? 1 : 0) + relevance;
        for (const term of terms) {
          if (contains(title, term)) score += 6;
          if (contains(tags, term)) score += 2;
        }
        return { id:s.id, score };
      });
      if (byId.has(query) && !ranked.some(s => s.id === query)) ranked.push({ id:query, score:100 });
      return ranked.sort((a,b) => b.score-a.score || a.id.localeCompare(b.id));
    }
    function search(input) {
      const query = normalize(input).trim();
      const ranked = rank(query);
      const alias = phrases.find(([id, phrase]) => byId.has(id) && clean(query) === phrase);
      const ids = new Set(ranked.map(s => s.id));
      if (alias && !byId.has(query)) return [...new Set([alias[0], ...ids])].slice(0,8).map(id => byId.get(id));
      return ranked.slice(0,8).map(s => byId.get(s.id));
    }

    function suggest(input) {
      const text = normalize(input).trim().slice(0,1200);
      const steps = [], used = new Set();
      const needsPayment = /\b(thanh toan|payments?|checkout)\b/.test(text) && !/\b(stripe|paypal|payment-integration)\b/.test(text);
      const result = {steps, needsPayment, unresolved:false};
      function add(id, reason, alternatives = []) {
        if (!byId.has(id) || used.has(id)) return;
        used.add(id);
        steps.push({id, reason, alternatives});
      }
      const plain = clean(text);
      if (byId.has(text) && /[-./]/.test(text)) {
        add(text, 'catalog');
        return result;
      }
      if (!plain || /\b(or|hoac)\b/.test(text) || /^(website|web|video) (va|and) (website|web|video)$/.test(plain)) return result;
      const parts = text.split(/[,;\n+]|\b(?:va|roi|sau do|tiep theo|and|then|followed by)\b/).filter(p => p.trim());
      const excluded = /\b(?:khong dung|khong can|khong su dung|without|exclude|excluding)\b/;
      const positive = parts.map(part => part.split(excluded)[0]);
      const requested = clean(positive.join(' '));
      const matches = productBriefs.filter(p => p.domain.test(requested) && p.deliverable.test(requested));
      // A named platform, media task or spreadsheet-only brief keeps its specialist route.
      const otherFormat = /\b(ios|android|swiftui|flutter|react native|video|slides|seo|audit|kiem tra seo)\b/.test(requested)
        && !/\b(landing page|website|trang web)\b/.test(requested);
      const workbook = /\b(excel|xlsx|spreadsheet|bang tinh)\b/.test(requested);
      const isExport = /\b(xuat|export|download)\b/.test(requested);
      const profile = matches.length === 1 && !otherFormat && (!workbook || isExport) ? matches[0] : null;
      if (profile) {
        const rows = profile.steps.slice();
        if (profile.exportsTransactions && workbook && isExport) rows.splice(-1, 0, spreadsheetExport);
        for (const [id, vi, en] of rows) {
          if (!byId.has(id)) continue;
          used.add(id);
          steps.push({id, reason:'intent', alternatives:[], instructions:[vi, en]});
        }
      }
      result.unresolved = parts.length > 12;
      for (const raw of parts.slice(0,12)) {
        const part = raw.split(excluded)[0];
        const clause = clean(part);
        if (!clause) continue;
        const goals = [];
        const capture = (id, phrase) => {
          if (byId.has(id) && !goals.some(g => contains(g.phrase,phrase))) goals.push({id, phrase});
        };
        for (const word of part.match(/[a-z0-9_]+(?:[./-][a-z0-9_]+)+/g) || []) capture(word, clean(word));
        for (const [id, phrase] of phrases) if (contains(clause, phrase)) capture(id, phrase);
        const inProfile = profile && (profile.domain.test(clause) || profile.features.test(clause) || profile.deliverable.test(clause));
        const recipe = !inProfile && (templates.match(clause) ||
          (/\b(trang ban|cua hang online|online store|web shop|e commerce)\b/.test(clause) ? 'frontend' : null));
        const specialist = goals.some(g => ['watch','webapp-testing','frontend-design','research-explainer',
          'claude-awesome-video-creation','i18n-localization','motion-prompt','playwright'].includes(g.id));
        const useRecipe = recipe && !specialist && !goals.some(g => templates.workflows[recipe].steps.some(s => s[0] === g.id));
        if (useRecipe) {
          const [first, ...rest] = templates.workflows[recipe].steps;
          if (parts.length === 1 && raw === part && !goals.length && !needsPayment) {
            for (const [id] of [first,...rest]) add(id,'template');
            if (steps.length === 3) result.template = recipe;
          } else {
            // In multi-goal requests keep the core deliverable of each recipe.
            const core = {frontend:'frontend-design', portfolio:'interactive-portfolio', 'video-creator':'editonny',
              'app-screenshot':'store-screenshots', manim:'manim'};
            add(core[recipe] || first[0], 'template');
          }
        }
        goals.sort((a,b) => clause.indexOf(a.phrase)-clause.indexOf(b.phrase));
        for (const {id} of goals) add(id, 'intent');
        if (inProfile || recipe || goals.length || (needsPayment && /thanh toan|payment|checkout/.test(part))) continue;
        if (part.includes('/')) { result.unresolved = true; continue; }
        const ranked = rank(part);
        const best = ranked[0];
        if (!best || best.score === ranked[1]?.score) { result.unresolved = true; continue; }
        // A lone generic description hit should never choose an install target.
        const tokens = clean(best.id).split(' ');
        const relevant = tokens.some(w => w.length >= 3 && contains(clause,w) && !ignored.has(w));
        if (!relevant || best.score < 6) { result.unresolved = true; continue; }
        add(best.id,'catalog',ranked.slice(1,3).filter(s => clean(s.id).split(' ').some(w => tokens.includes(w))).map(s => s.id));
      }
      return result;
    }
    return { suggest, search };
  }

  const api = { create };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else window.VASRanking = api;
})();
