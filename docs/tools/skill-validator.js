(function () {
  'use strict';

  const textarea = document.getElementById('skill-md-input');
  const resultsEl = document.getElementById('validator-results');
  const metricsEl = document.getElementById('validator-metrics');
  const agentBodyEl = document.getElementById('validator-agent-rows');
  const copyCmdBtn = document.getElementById('validator-copy-all');
  const statusEl = document.getElementById('validator-status');
  if (!textarea || !resultsEl || !metricsEl || !agentBodyEl) return;

  const isEn = document.documentElement.lang === 'en';

  const AGENTS = [
    { label: 'Claude Code', target: 'claude', folder: '.claude/skills' },
    { label: 'Cursor IDE', target: 'cursor', folder: '.cursor/skills' },
    { label: 'OpenAI Codex', target: 'codex', folder: '.codex/skills' },
    { label: 'Google Antigravity', target: 'antigravity', folder: '.agents/skills' },
    { label: 'Windsurf', target: 'windsurf', folder: '.windsurf/skills' },
    { label: 'Cline', target: 'cline', folder: '.cline/skills' },
    { label: 'GitHub Copilot CLI', target: 'copilot', folder: '.github/skills' }
  ];

  const SAMPLES = {
    valid: `---
name: api-contract-audit
description: >-
  Audit REST and GraphQL API changes against OpenAPI schemas, backward-compatibility rules,
  and integration tests before merging pull requests.
category: backend
license: MIT
tags:
  - api
  - openapi
  - testing
---

# API Contract Audit

## When to use
Use this skill before merging changes that add, modify, or deprecate API endpoints or payloads.

## Checklist
1. Diff modified routes against the committed OpenAPI schema.
2. Flag breaking response field removals or type changes.
3. Run contract tests and report exact failing endpoints.
`,
    issues: `name: My_Bad Skill!
description: Short desc

Run \`npx some-unverified-tool\` from /Users/alex/my-secret-repo to check files.
`,
    minimal: `---
name: my-agent-skill
description: >-
  Describe what this skill does and exactly when an AI coding agent should trigger it.
category: workflow
license: MIT
---

# My Agent Skill

## Workflow
1. Inspect the relevant repository files first.
2. Apply minimal, verified changes.
3. Run tests and report the exact output.
`
  };

  const T = isEn ? {
    pass: 'Pass',
    warn: 'Warn',
    fail: 'Fail',
    passedOf: (ok, total) => `${ok} / ${total} checks passed`,
    fmTokens: 'Frontmatter est. tokens',
    bodyTokens: 'Body est. tokens',
    totalWords: 'Total words',
    checks: {
      frontmatterOk: 'YAML frontmatter delimiters (--- ... ---) detected.',
      frontmatterFail: 'Missing YAML frontmatter block wrapped in opening and closing --- lines.',
      nameOk: (v) => `Valid kebab-case skill name: "${v}".`,
      nameMissing: 'Missing required "name" field in frontmatter.',
      nameBad: (v) => `Invalid name "${v}": use lowercase letters, digits, and hyphens only (2–64 chars, e.g. code-review).`,
      descOk: (n) => `Clear "description" length (${n} chars) for progressive disclosure matching.`,
      descMissing: 'Missing required "description" field — agents rely on it to know when to trigger the skill.',
      descShort: (n) => `"description" is very short (${n} chars). Aim for 40–350 chars explaining both what it does and when to use it.`,
      descLong: (n) => `"description" is long (${n} chars). Trim below 350 chars so frontmatter stays compact across all agents.`,
      h1Ok: 'Top-level Markdown heading (# H1) found in body.',
      h1Warn: 'Add a top-level Markdown heading (# Title) to structure the runbook body.',
      metaOk: 'Includes optional discovery metadata (license/category).',
      metaWarn: 'Consider adding "license" and "category" fields for catalog indexing and team reuse.',
      fmBudgetOk: (n) => `Lean frontmatter (~${n} tokens) keeps always-loaded context small.`,
      fmBudgetWarn: (n) => `Heavy frontmatter (~${n} tokens). Keep under ~180 tokens so discovery stays cheap.`,
      bodyBudgetOk: (n) => `Runbook body (~${n} tokens) fits comfortably in on-demand context.`,
      bodyBudgetWarn: (n) => `Large runbook body (~${n} tokens). Move bulky tables or specs into references/ files.`,
      hygieneOk: 'No npx commands or hardcoded personal file paths detected.',
      hygieneNpx: 'Contains "npx " command — replace with zero-NPX Python/local scripts or ./vas CLI for portability.',
      hygienePath: 'Contains hardcoded local user path (/Users/, C:\\Users\\, or /home/) — use relative workspace paths instead.'
    },
    copied: 'Copied all 7 agent commands.',
    copyFail: 'Copy failed — select commands from the table directly.'
  } : {
    pass: 'Đạt',
    warn: 'Lưu ý',
    fail: 'Lỗi',
    passedOf: (ok, total) => `Đạt ${ok} / ${total} tiêu chí`,
    fmTokens: 'Token frontmatter (ước tính)',
    bodyTokens: 'Token phần thân (ước tính)',
    totalWords: 'Tổng số từ',
    checks: {
      frontmatterOk: 'Đã có khối YAML frontmatter bọc bởi dấu --- hợp lệ.',
      frontmatterFail: 'Thiếu khối YAML frontmatter mở và đóng bằng dòng --- ở đầu tệp.',
      nameOk: (v) => `Tên skill đúng chuẩn kebab-case: "${v}".`,
      nameMissing: 'Thiếu trường bắt buộc "name" trong frontmatter.',
      nameBad: (v) => `Tên "${v}" chưa đúng chuẩn: chỉ dùng chữ thường, số và dấu gạch ngang (2–64 ký tự, vd: code-review).`,
      descOk: (n) => `Độ dài "description" tối ưu (${n} ký tự) giúp agent tự nhận diện đúng lúc.`,
      descMissing: 'Thiếu trường bắt buộc "description" — agent dựa vào đây để biết khi nào cần nạp skill.',
      descShort: (n) => `"description" quá ngắn (${n} ký tự). Nên dài 40–350 ký tự nêu rõ skill làm gì và dùng khi nào.`,
      descLong: (n) => `"description" khá dài (${n} ký tự). Nên rút gọn dưới 350 ký tự để metadata nạp luôn nhẹ.`,
      h1Ok: 'Đã có tiêu đề chính (# H1) trong nội dung hướng dẫn.',
      h1Warn: 'Nên thêm tiêu đề Markdown cấp 1 (# Tên skill) để cấu trúc runbook rõ ràng.',
      metaOk: 'Đã có metadata bổ trợ (license hoặc category).',
      metaWarn: 'Nên bổ sung trường "license" và "category" để dễ phân loại và chia sẻ cho team.',
      fmBudgetOk: (n) => `Frontmatter gọn nhẹ (~${n} token), không làm phình ngữ cảnh khởi tạo.`,
      fmBudgetWarn: (n) => `Frontmatter hơi nặng (~${n} token). Nên giữ dưới ~180 token.`,
      bodyBudgetOk: (n) => `Phần thân runbook (~${n} token) gọn và phù hợp để nạp theo nhu cầu.`,
      bodyBudgetWarn: (n) => `Phần thân khá dài (~${n} token). Nên tách tài liệu chi tiết sang thư mục references/.`,
      hygieneOk: 'Không phát hiện lệnh npx hay đường dẫn máy cá nhân bị cứng hóa.',
      hygieneNpx: 'Phát hiện lệnh "npx " — nên thay bằng lệnh chạy không cần NPX hoặc ./vas CLI để ổn định hơn.',
      hygienePath: 'Phát hiện đường dẫn máy cá nhân (/Users/, C:\\Users\\ hoặc /home/) — hãy đổi sang đường dẫn tương đối.'
    },
    copied: 'Đã sao chép toàn bộ 7 lệnh cài đặt.',
    copyFail: 'Không thể tự động sao chép — hãy bôi đen trực tiếp trong bảng.'
  };

  function escapeHtml(value) {
    return String(value)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function estimateTokens(text) {
    const trimmed = text.trim();
    if (!trimmed) return 0;
    const words = trimmed.split(/\s+/).length;
    return Math.max(1, Math.round(words * 1.33));
  }

  function parseSkillMd(raw) {
    const normalized = raw.replace(/\r\n/g, '\n');
    const fmMatch = normalized.match(/^---\n([\s\S]*?)\n---(?:\n|$)/);
    if (!fmMatch) {
      return { hasFrontmatter: false, fmRaw: '', body: normalized, fields: {} };
    }
    const fmRaw = fmMatch[1];
    const body = normalized.slice(fmMatch[0].length);
    const fields = {};
    const lines = fmRaw.split('\n');
    let currentKey = null;
    let blockMode = false;
    let blockLines = [];

    function flushBlock() {
      if (currentKey && blockMode) {
        fields[currentKey] = blockLines.join(' ').replace(/\s+/g, ' ').trim();
      }
      blockMode = false;
      blockLines = [];
    }

    for (const line of lines) {
      if (blockMode) {
        if (/^\s+/.test(line) || line.trim() === '') {
          blockLines.push(line.trim());
          continue;
        }
        flushBlock();
      }
      const m = line.match(/^([a-zA-Z0-9_-]+):\s*(.*)$/);
      if (!m) continue;
      const key = m[1].toLowerCase();
      const val = m[2].trim();
      currentKey = key;
      if (val === '>' || val === '>-' || val === '|' || val === '|-') {
        blockMode = true;
        blockLines = [];
      } else {
        fields[key] = val.replace(/^['"]|['"]$/g, '').trim();
      }
    }
    flushBlock();
    return { hasFrontmatter: true, fmRaw, body, fields };
  }

  function validate(raw) {
    const parsed = parseSkillMd(raw);
    const checks = [];
    const fields = parsed.fields;

    checks.push({
      level: parsed.hasFrontmatter ? 'pass' : 'fail',
      text: parsed.hasFrontmatter ? T.checks.frontmatterOk : T.checks.frontmatterFail
    });

    const rawName = fields.name || '';
    const validName = /^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(rawName) && rawName.length >= 2 && rawName.length <= 64;
    if (!rawName) {
      checks.push({ level: 'fail', text: T.checks.nameMissing });
    } else if (!validName) {
      checks.push({ level: 'fail', text: T.checks.nameBad(rawName) });
    } else {
      checks.push({ level: 'pass', text: T.checks.nameOk(rawName) });
    }

    const desc = fields.description || '';
    if (!desc) {
      checks.push({ level: 'fail', text: T.checks.descMissing });
    } else if (desc.length < 30) {
      checks.push({ level: 'warn', text: T.checks.descShort(desc.length) });
    } else if (desc.length > 350) {
      checks.push({ level: 'warn', text: T.checks.descLong(desc.length) });
    } else {
      checks.push({ level: 'pass', text: T.checks.descOk(desc.length) });
    }

    const hasH1 = /^#\s+\S+/m.test(parsed.body);
    checks.push({
      level: hasH1 ? 'pass' : 'warn',
      text: hasH1 ? T.checks.h1Ok : T.checks.h1Warn
    });

    const hasMeta = Boolean(fields.license || fields.category);
    checks.push({
      level: hasMeta ? 'pass' : 'warn',
      text: hasMeta ? T.checks.metaOk : T.checks.metaWarn
    });

    const fmTokens = estimateTokens(parsed.fmRaw);
    const bodyTokens = estimateTokens(parsed.body);
    const totalWords = raw.trim() ? raw.trim().split(/\s+/).length : 0;

    checks.push({
      level: fmTokens <= 180 ? 'pass' : 'warn',
      text: fmTokens <= 180 ? T.checks.fmBudgetOk(fmTokens) : T.checks.fmBudgetWarn(fmTokens)
    });

    checks.push({
      level: bodyTokens <= 4500 ? 'pass' : 'warn',
      text: bodyTokens <= 4500 ? T.checks.bodyBudgetOk(bodyTokens) : T.checks.bodyBudgetWarn(bodyTokens)
    });

    const hasNpx = /\bnpx\s+/i.test(raw);
    const hasAbsPath = /(?:\/Users\/|\/home\/|[A-Z]:\\Users\\)/.test(raw);
    if (hasNpx) {
      checks.push({ level: 'warn', text: T.checks.hygieneNpx });
    }
    if (hasAbsPath) {
      checks.push({ level: 'warn', text: T.checks.hygienePath });
    }
    if (!hasNpx && !hasAbsPath) {
      checks.push({ level: 'pass', text: T.checks.hygieneOk });
    }

    const safeSlug = validName ? rawName : 'my-agent-skill';
    return { checks, fmTokens, bodyTokens, totalWords, safeSlug };
  }

  function render() {
    const out = validate(textarea.value);
    const passCount = out.checks.filter((c) => c.level === 'pass').length;

    metricsEl.innerHTML =
      `<div class="validator-metric"><strong>${escapeHtml(T.passedOf(passCount, out.checks.length))}</strong><span>agentskills.io</span></div>` +
      `<div class="validator-metric"><strong>~${out.fmTokens}</strong><span>${escapeHtml(T.fmTokens)}</span></div>` +
      `<div class="validator-metric"><strong>~${out.bodyTokens}</strong><span>${escapeHtml(T.bodyTokens)}</span></div>` +
      `<div class="validator-metric"><strong>${out.totalWords}</strong><span>${escapeHtml(T.totalWords)}</span></div>`;

    resultsEl.innerHTML = out.checks.map((c) => {
      const label = T[c.level];
      return `<li class="validator-item is-${c.level}"><span class="validator-badge">${escapeHtml(label)}</span><span>${escapeHtml(c.text)}</span></li>`;
    }).join('');

    agentBodyEl.innerHTML = AGENTS.map((a) => (
      `<tr><td><strong>${escapeHtml(a.label)}</strong></td>` +
      `<td><code>${escapeHtml(a.folder)}/${escapeHtml(out.safeSlug)}/SKILL.md</code></td>` +
      `<td><code>./vas install ${escapeHtml(out.safeSlug)} --target ${escapeHtml(a.target)} --mode link</code></td></tr>`
    )).join('');

    if (copyCmdBtn) {
      copyCmdBtn.dataset.commands = AGENTS.map((a) => (
        `# ${a.label}\n./vas install ${out.safeSlug} --target ${a.target} --mode link`
      )).join('\n\n');
    }
  }

  document.querySelectorAll('[data-validator-sample]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const key = btn.getAttribute('data-validator-sample');
      if (SAMPLES[key]) {
        textarea.value = SAMPLES[key];
        render();
        if (statusEl) statusEl.textContent = '';
      }
    });
  });

  if (copyCmdBtn) {
    copyCmdBtn.addEventListener('click', async () => {
      const text = copyCmdBtn.dataset.commands || '';
      try {
        await navigator.clipboard.writeText(text);
        if (statusEl) statusEl.textContent = T.copied;
      } catch (_) {
        if (statusEl) statusEl.textContent = T.copyFail;
      }
    });
  }

  textarea.addEventListener('input', render);
  if (!textarea.value.trim()) {
    textarea.value = SAMPLES.valid;
  }
  render();
}());
