/* The renderer accepts only escaped Markdown and safe links. */
(function () {
  'use strict';
  function createRenderer({ escapeHtml, normalize, i18n }) {
    // Render repository Markdown as text and a small, explicit set of safe elements.
    // Raw HTML is always escaped; link destinations must use an approved protocol.
    function renderMarkdown(markdown, baseUrl = 'https://example.invalid/skills/', language = 'vi') {
      const lines = String(markdown).replace(/^\uFEFF/, '').replace(/^---\s*\r?\n[\s\S]*?\r?\n---\s*(?:\r?\n|$)/, '').replace(/\r\n?/g, '\n').split('\n');
      const headings = [], ids = new Map(), aliases = new Map(), sourceIds = new Map(), fragments = [];
      const references = new Map();
      const referenceKey = label => label.trim().replace(/\s+/g, ' ').toLowerCase();
      let referenceFence = null;
      for (let i = 0; i < lines.length; i++) {
        const fence = lines[i].match(/^\s*(`{3,}|~{3,})/);
        if (fence) {
          if (!referenceFence) referenceFence = fence[1];
          else if (fence[1][0] === referenceFence[0] && fence[1].length >= referenceFence.length) referenceFence = null;
          continue;
        }
        if (referenceFence) continue;
        const definition = lines[i].match(/^ {0,3}\[([^\]]+)\]:\s*(?:<([^<>]+)>|(\S+))(?:\s+(?:"[^"]*"|'[^']*'|\([^)]*\)))?\s*$/);
        if (definition) {
          const key = referenceKey(definition[1]);
          if (!references.has(key)) references.set(key, definition[2] || definition[3]);
          lines[i] = '';
        }
      }
      function inline(value, depth = 0) {
        if (depth > 16) return escapeHtml(value);
        const tokens = String(value).split(/(`[^`]+`|!?\[[^\]]*\]\([^\s)]+\)|\*\*[^*]+\*\*|__[^_]+__|!?\[[^\]]+\](?:\[[^\]]*\])?)/g);
        return tokens.map(token => {
          if (token.startsWith('`') && token.endsWith('`')) return `<code>${escapeHtml(token.slice(1, -1))}</code>`;
          if ((token.startsWith('**') && token.endsWith('**')) || (token.startsWith('__') && token.endsWith('__'))) return `<strong>${inline(token.slice(2, -2), depth + 1)}</strong>`;
          let link = token.match(/^!?\[([^\]]*)\]\(([^\s)]+)\)$/);
          if (!link) {
            const reference = token.match(/^!?\[([^\]]+)\](?:\[([^\]]*)\])?$/);
            const destination = reference && references.get(referenceKey(reference[2] || reference[1]));
            if (destination) link = [token, reference[1], destination];
          }
          if (link) {
            try {
              if (link[2].startsWith('#')) {
                const position = fragments.push(link[2].slice(1)) - 1;
                return `<a data-runbook-fragment="${position}" href="#">${escapeHtml(link[1] || link[2])}</a>`;
              }
              const url = new URL(link[2], baseUrl);
              if (['https:', 'http:', 'mailto:'].includes(url.protocol)) return `<a href="${escapeHtml(url.href)}" target="_blank" rel="noopener noreferrer">${escapeHtml(link[1] || link[2])}</a>`;
            } catch (_) { /* Invalid destinations remain plain text. */ }
          }
          return escapeHtml(token);
        }).join('');
      }
      const cells = line => line.trim().replace(/^\||\|$/g, '').split('|').map(cell => cell.trim());
      const tableRule = line => /^\s*\|?\s*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)+\|?\s*$/.test(line || '');
      const indentation = line => line.match(/^[ \t]*/)[0].replace(/\t/g, '    ').length;
      function listItem(line) {
        const match = line.match(/^([ \t]*)([-+*]|\d{1,9}[.)])([ \t]+)(.*)$/);
        return match ? { indent: indentation(match[1]), ordered: /^\d/.test(match[2]), number: parseInt(match[2], 10), content: match[4], contentIndent: indentation(match[1]) + match[2].length + match[3].replace(/\t/g, '    ').length } : null;
      }
      const blockStart = line => /^(?:#{1,6}\s|`{3,}|~{3,}|>|(?:[-*_]\s*){3,}$)/.test(line.trim());
      function renderList(input, start) {
        const first = listItem(input[start]), items = [];
        let i = start;
        while (i < input.length) {
          const marker = listItem(input[i]);
          if (!marker || marker.indent !== first.indent || marker.ordered !== first.ordered) break;
          const body = [marker.content]; i++;
          while (i < input.length) {
            if (!input[i].trim()) {
              let next = i + 1;
              while (next < input.length && !input[next].trim()) next++;
              if (next === input.length || indentation(input[next]) <= first.indent) break;
              body.push(''); i++; continue;
            }
            const nested = listItem(input[i]), indent = indentation(input[i]);
            if (nested && nested.indent <= first.indent) break;
            if (indent <= first.indent && blockStart(input[i])) break;
            // Continuation text stays in the current item; deeper markers become nested lists.
            const expanded = input[i].replace(/\t/g, '    ');
            body.push(expanded.slice(Math.min(indent, marker.contentIndent))); i++;
          }
          let html = renderBlocks(body);
          if (html.startsWith('<p>') && html.indexOf('</p>') === html.length - 4) html = html.slice(3, -4);
          items.push(`<li>${html}</li>`);
          // A blank line between sibling markers makes one list, rather than restarting at 1.
          let next = i;
          while (next < input.length && !input[next].trim()) next++;
          const sibling = listItem(input[next] || '');
          if (!sibling || sibling.indent !== first.indent || sibling.ordered !== first.ordered) break;
          i = next;
        }
        const tag = first.ordered ? 'ol' : 'ul';
        return { html: `<${tag}${first.ordered && first.number !== 1 ? ` start="${first.number}"` : ''}>${items.join('')}</${tag}>`, next: i };
      }
      function renderBlocks(input) {
        const parts = [];
        for (let i = 0; i < input.length;) {
          const line = input[i];
          if (!line.trim()) { i++; continue; }
          const fence = line.match(/^\s*(`{3,}|~{3,})([^\s]*)/);
          if (fence) {
            const code = []; i++;
            while (i < input.length && !input[i].trim().startsWith(fence[1])) code.push(input[i++]);
            if (i < input.length) i++;
            parts.push(`<div class="code-block"><div class="code-heading"><span>${escapeHtml(fence[2] || 'TEXT')}</span><button class="text-button" data-copy-code>${i18n.translate('copy.codeButton', language)}</button></div><pre><code>${escapeHtml(code.join('\n'))}</code></pre></div>`); continue;
          }
          const heading = line.match(/^(#{1,6})\s+(.+?)\s*#*$/);
          if (heading) {
            const text = heading[2].replace(/[*`]/g, ''), slug = 'runbook-' + (normalize(text).replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'section');
            const suffix = ids.get(slug) || 0; ids.set(slug, suffix + 1); const id = slug + (suffix ? `-${suffix + 1}` : '');
            const sourceSlug = text.toLowerCase().replace(/[^\p{L}\p{N}_ -]/gu, '').replace(/ /g, '-');
            const sourceSuffix = sourceIds.get(sourceSlug) || 0; sourceIds.set(sourceSlug, sourceSuffix + 1);
            aliases.set(sourceSlug + (sourceSuffix ? `-${sourceSuffix}` : ''), id);
            const normalizedAlias = slug.slice('runbook-'.length) + (suffix ? `-${suffix}` : '');
            if (!aliases.has(normalizedAlias)) aliases.set(normalizedAlias, id);
            aliases.set(id, id);
            const level = Math.max(2, Math.min(6, heading[1].length + 1));
            parts.push(`<h${level} id="${id}">${inline(heading[2])}</h${level}>`); headings.push({ id, text, level }); i++; continue;
          }
          if (tableRule(input[i + 1])) {
            const header = cells(line); i += 2; const rows = [];
            while (i < input.length && input[i].includes('|') && input[i].trim()) rows.push(cells(input[i++]));
            parts.push(`<div class="table-scroll"><table><thead><tr>${header.map(cell => `<th>${inline(cell)}</th>`).join('')}</tr></thead><tbody>${rows.map(row => `<tr>${header.map((_, index) => `<td>${inline(row[index] || '')}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`); continue;
          }
          if (/^\s*(?:[-*_]\s*){3,}$/.test(line)) { parts.push('<hr>'); i++; continue; }
          if (/^\s*>/.test(line)) {
            const quote = []; while (i < input.length && /^\s*>/.test(input[i])) quote.push(input[i++].replace(/^\s*>\s?/, ''));
            parts.push(`<blockquote>${inline(quote.join(' '))}</blockquote>`); continue;
          }
          const list = listItem(line);
          if (list) {
            const rendered = renderList(input, i); parts.push(rendered.html); i = rendered.next; continue;
          }
          const paragraph = [line]; i++;
          while (i < input.length && input[i].trim() && !blockStart(input[i]) && !listItem(input[i]) && !tableRule(input[i + 1])) paragraph.push(input[i++]);
          parts.push(`<p>${inline(paragraph.join(' '))}</p>`);
        }
        return parts.join('\n');
      }
      const html = renderBlocks(lines).replace(/ data-runbook-fragment="(\d+)" href="#"/g, (_, index) => {
        const fragment = fragments[Number(index)];
        let decoded = fragment;
        try { decoded = decodeURIComponent(fragment); } catch (_) { /* Keep malformed escapes as a harmless local fragment. */ }
        return ` href="#${escapeHtml(aliases.get(decoded) || fragment)}"`;
      });
      return { html, headings };
    }

    return renderMarkdown;
  }
  if (typeof module !== 'undefined' && module.exports) module.exports = createRenderer;
  else globalThis.VASRunbook = createRenderer;
}());
