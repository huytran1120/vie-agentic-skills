"""Static bilingual SEO pages for the 36 self-hosted Next.js & shadcn/ui templates."""
from html import escape, unescape
from hashlib import sha256
from zipfile import ZipFile
import json
import subprocess
import re

from .config import PRIMARY_ORIGIN, REPOSITORY
from .flagship_skills import SKILL_AGENT_TARGETS
from .trust import badge


# The public source snapshot is separate from the website deployment commit.
SOURCE_REVISION = "b5b006a95cc78a2e867c4246e520a3edd3a7a020"
ARCHIVES_SHA256 = "400edc2e9707bd006a722b27bb93a32c477e829334bf7a07c2eb2c45bd5e4511"
PUBLIC_SITE = "https://vie-agentic-skills.vercel.app/"
TOPICS = {
    "mesa": "quán cà phê|cà phê|cafe|coffee shop|coffeehouse|nhà hàng|restaurant|bistro|thực đơn|menu|đặt bàn|restaurant bookings",
    "argot": "dịch giao diện|bản địa hóa|localization|translation",
    "larder": "tồn kho|kiểm kê|inventory|stock management",
    "keel": "theo dõi công việc|issue tracker|issue tracking|kanban",
    "redline": "duyệt mã|code review|pull request",
    "tock": "lịch chạy tác vụ|job scheduling|cron",
    "nightshift": "trực vận hành|on call|incident response",
    "knot": "tự động hóa|workflow automation|automation",
    "plumb": "phân tích sản phẩm|product analytics|analytics dashboard",
    "lapse": "thu hồi thanh toán|payment recovery|failed payments",
    "tally": "ghi sổ|thu chi|chi tiêu|kế toán|bookkeeping|expense tracker|expenses",
    "tenth": "tài chính cá nhân|freelance finances|personal finance|ngân sách|budget",
    "kudo": "cửa hàng sáng tạo|bán nội dung số|creator storefront|digital products",
    "hum": "trò chuyện nhóm|team chat|messaging",
    "folio": "tài liệu nội bộ|team documentation|knowledge base",
    "wren": "trợ lý viết|writing assistant|copy editor",
    "vesper": "tổng kết ngày|team digest|daily report",
    "murmur": "lễ tân|trả lời cuộc gọi|virtual receptionist|voice receptionist",
    "offcut": "nội thất|đồ gỗ|furniture|woodworking",
    "oddpress": "xưởng in|in hai màu|print studio|two colour printing",
    "crux": "leo núi|bouldering|climbing",
    "sundaze": "lướt sóng|surf school|surfing",
    "maree": "nhà tắm|spa|bath house|bathhouse",
    "fallow": "vườn thực vật|thực vật|botanical|garden",
    "aero": "máy bay giấy|paper plane|paper flight",
    "umbra": "thiên văn|đài quan sát|observatory|astronomy",
    "tessera": "kiến trúc|architecture|architectural exhibition",
    "tempo": "cờ vua|chess",
    "veillee": "ma sói|social deduction|werewolf",
    "hollow": "truyện tương tác|interactive fiction",
    "ficelle": "giao quà|gift delivery|gift shipment",
    "passeline": "bản đồ minh họa|illustrated map|illustrated delivery route",
    "aparte": "quà tặng|quà biếu|gifting|gift shop",
    "ecrin": "ra mắt sản phẩm|product reveal|product launch",
    "inkling": "nhật ký|journal|diary",
    "lull": "trước giờ ngủ|bedtime|sleep routine",
}


def source_bundle(root, item, tracked):
    folder = root / item["group"] / item["slug"]
    archive = root / "template-sources" / (item["slug"] + ".zip")
    members = {path.relative_to(folder).as_posix(): path for path in tracked if path.is_relative_to(folder)}
    members.setdefault("LICENSE", folder.parent / "LICENSE")
    with ZipFile(archive) as bundle:
        if sorted(bundle.namelist()) != sorted(members) or any(
            bundle.read(name) != path.read_bytes() for name, path in members.items()
        ):
            raise ValueError(f"Source and pinned ZIP differ for {item['slug']}")
    return {
        "demo": f'{PUBLIC_SITE}demos/landing-pages/sites/{item["slug"]}/',
        "source": f'https://github.com/{REPOSITORY}/tree/{SOURCE_REVISION}/{item["group"]}/{item["slug"]}',
        "archive": f"https://raw.githubusercontent.com/{REPOSITORY}/{SOURCE_REVISION}/template-sources/{archive.name}",
        "sha256": sha256(archive.read_bytes()).hexdigest(),
    }


def handoff(item, links, en):
    intro = f'VAS template: {item["name"]}' if en else f'Mẫu VAS: {item["name"]}'
    source = "Pinned source" if en else "Mã nguồn ghim commit"
    setup = ("Extract the verified ZIP into the empty project "
             "so package.json is at the project root. Keep LICENSE and font notices. "
             "Run pnpm install --frozen-lockfile, then pnpm build."
             if en else "Trong repo trống, giải nén ZIP sau khi đối chiếu SHA-256 để package.json nằm ở gốc dự án. "
             "Giữ LICENSE và giấy phép font. Chạy pnpm install --frozen-lockfile rồi pnpm build.")
    return "\n".join([intro, "Demo: " + links["demo"], source + ": " + links["source"],
                      "ZIP: " + links["archive"], "SHA-256: " + links["sha256"], setup])


STYLE_LABELS = {
    "editorial": ("Editorial", "Editorial"),
    "playful": ("Playful", "Playful"),
    "immersive": ("Immersive", "Immersive"),
    "community": ("Cộng đồng", "Community"),
}

STYLE_SKILLS = {
    "editorial": ("extract-design-md", "landing-page", "web-design-guidelines"),
    "playful": ("landing-page", "ui-motion", "make-interfaces-feel-better"),
    "immersive": ("nextjs-best-practices", "ui-motion", "web-design-guidelines"),
    "community": ("manage-design-system", "nextjs-best-practices", "web-design-guidelines"),
}

FALLBACK_SKILLS = (
    "landing-page",
    "web-design-guidelines",
    "nextjs-best-practices",
    "ui-motion",
    "make-interfaces-feel-better",
)

CARD_RE = re.compile(
    r'<section\s+id="sample-([^"]+)"\s+data-group="([^"]+)"[^>]*>([\s\S]*?)</section>',
    re.I,
)


def _strip_tags(text):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text)).strip()


def _clip(text, limit=155):
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    return text[: limit - 1].rsplit(" ", 1)[0].rstrip(",;:") + "…"


def _extract_demo_details(root, output, slug, name, group):
    demo_html_path = output / "demos/landing-pages/sites" / slug / "index.html"
    txt = demo_html_path.read_text(encoding="utf-8", errors="ignore") if demo_html_path.is_file() else ""
    tagline = ""
    title_m = re.search(r"<title[^>]*>([\s\S]*?)</title>", txt, re.I)
    if title_m:
        raw_title = unescape(_strip_tags(title_m.group(1)))
        for sep in (f"{name} — ", f"{name} - ", f"{name} | ", f"{name} · "):
            if raw_title.lower().startswith(sep.lower()):
                raw_title = raw_title[len(sep):].strip()
                break
        tagline = raw_title
    meta_desc = ""
    desc_m = re.search(r'<meta[^>]+name="description"[^>]+content="([^"]*)"', txt, re.I)
    if not desc_m:
        desc_m = re.search(r'<meta[^>]+content="([^"]*)"[^>]+name="description"', txt, re.I)
    if desc_m:
        meta_desc = re.sub(r"\s+", " ", unescape(desc_m.group(1))).strip()
    sections = []
    seen = set()
    for raw_h2 in re.findall(r"<h2[^>]*>([\s\S]*?)</h2>", txt, re.I):
        h = unescape(_strip_tags(raw_h2))
        if not (6 <= len(h) <= 110):
            continue
        if not re.search(r"[A-Za-zÀ-ỹ]", h):
            continue
        key = h.lower()
        if key in seen:
            continue
        seen.add(key)
        sections.append(h)
        if len(sections) >= 5:
            break
    src_dir = root / group / slug
    comp_dir = src_dir / "components"
    components = sorted(p.name for p in comp_dir.glob("*.tsx")) if comp_dir.is_dir() else []
    has_globals = (src_dir / "app/globals.css").is_file()
    rel_preview = f"assets/templates/{slug}.webp"
    preview_img = rel_preview if (root / "docs" / rel_preview).is_file() else "assets/social-preview.png"
    return {
        "tagline": tagline,
        "meta_desc": meta_desc,
        "sections": sections,
        "components": components,
        "has_globals": has_globals,
        "preview_img": preview_img,
    }


def _parse_templates(root, output):
    source = root / "docs/blog/36-mau-landing-page-nextjs-shadcn-ui/index.html"
    if not source.is_file():
        return []
    html = source.read_text(encoding="utf-8")
    templates = []
    for slug, style, body in CARD_RE.findall(html):
        if not (output / "demos/landing-pages/sites" / slug / "index.html").is_file():
            continue
        title_m = re.search(r"<h3[^>]*>([\s\S]*?)</h3>", body, re.I)
        name = _strip_tags(title_m.group(1)) if title_m else slug.title()
        vi_m = re.search(r'<span\s+data-language="vi">([\s\S]*?)</span>', body, re.I)
        en_m = re.search(r'<span\s+data-language="en"[^>]*>([\s\S]*?)</span>', body, re.I)
        vi_desc = _strip_tags(vi_m.group(1)) if vi_m else name
        en_desc = _strip_tags(en_m.group(1)) if en_m else name
        group = "community" if style == "community" else "landing-pages"
        details = _extract_demo_details(root, output, slug, name, group)
        templates.append({
            "slug": slug,
            "name": name,
            "style": style,
            "group": group,
            "vi": vi_desc,
            "en": en_desc,
            **details,
        })
    return templates


def _pick_skills(style, by_id):
    chosen = []
    for sid in (*STYLE_SKILLS.get(style, ()), *FALLBACK_SKILLS):
        if sid in by_id and sid not in chosen:
            chosen.append(sid)
        if len(chosen) == 3:
            break
    return chosen


def _skill_link(sid, prefix, en, flagship_set):
    lang = "en" if en else "vi"
    if sid in flagship_set:
        return f'<a data-catalog-skill="{escape(sid)}" data-clean-guide-link href="{prefix}skill/{escape(sid)}/">{escape(sid)}</a>'
    return f'<a data-catalog-skill="{escape(sid)}" href="{prefix}?lang={lang}&amp;skill={escape(sid)}">{escape(sid)}</a>'


def _filter_script():
    return """<script>
(() => {
  const input = document.getElementById('tpl-search');
  const count = document.getElementById('tpl-count');
  const buttons = Array.from(document.querySelectorAll('#tpl-topics .blog-topic'));
  const cards = Array.from(document.querySelectorAll('.tpl-card'));
  const empty = document.getElementById('tpl-empty');
  if (!input || !cards.length) return;
  const isEn = document.documentElement.lang === 'en';
  let style = 'all';
  const norm = s => (s || '').toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g, '').replace(/đ/g, 'd');
  function apply() {
    const tokens = norm(input.value.trim()).split(/\\s+/).filter(Boolean);
    let shown = 0;
    for (const card of cards) {
      const okStyle = style === 'all' || card.dataset.style === style;
      const text = norm(card.dataset.search || card.textContent);
      const okText = !tokens.length || tokens.every(t => text.includes(t));
      card.hidden = !(okStyle && okText);
      if (!card.hidden) shown++;
    }
    if (count) count.textContent = isEn ? `${shown} / ${cards.length} templates` : `${shown} / ${cards.length} mẫu`;
    if (empty) empty.hidden = shown > 0;
  }
  input.addEventListener('input', apply);
  for (const btn of buttons) {
    btn.addEventListener('click', () => {
      style = btn.dataset.style || 'all';
      for (const other of buttons) other.setAttribute('aria-pressed', String(other === btn));
      apply();
    });
  }
  apply();
})();
</script>"""


def generate_templates(root, output, by_id, total, versions, analytics, shell, flagship_set=(), scans=None):
    """Generate /templates/, /en/templates/ and 36 bilingual template detail SEO pages."""
    templates = _parse_templates(root, output)
    if not templates:
        return []
    if len(templates) != len(TOPICS) or {item["slug"] for item in templates} != TOPICS.keys():
        raise ValueError("Template list and self-hosted demos must cover all 36 topics")
    digest = sha256()
    for archive in sorted((root / "template-sources").glob("*.zip")):
        digest.update(archive.name.encode() + b"\0" + sha256(archive.read_bytes()).digest())
    if digest.hexdigest() != ARCHIVES_SHA256:
        raise ValueError("Template archives changed. Update the public source revision and archive checksum together.")
    tracked = [root / path for path in subprocess.check_output(
        ["git", "ls-files", "-z", "--", "landing-pages", "community"], cwd=root, text=True
    ).split("\0") if path]
    scans = scans or {}
    routes = []
    counts = {}
    for item in templates:
        counts[item["style"]] = counts.get(item["style"], 0) + 1

    # 1. Index pages (/templates/ and /en/templates/)
    idx_pair = (f"{PRIMARY_ORIGIN}templates/", f"{PRIMARY_ORIGIN}en/templates/")
    for en, route, alt_href in (
        (0, "templates/", "../en/templates/"),
        (1, "en/templates/", "../../templates/"),
    ):
        lang = "en" if en else "vi"
        prefix = "../" * route.count("/")
        def t(vi_txt, en_txt):
            return en_txt if en else vi_txt

        style_pills = (
            f'<button type="button" class="blog-topic" data-style="all" aria-pressed="true">{t("Tất cả", "All")} ({len(templates)})</button>'
            + "".join(
                f'<button type="button" class="blog-topic" data-style="{key}" aria-pressed="false">{STYLE_LABELS[key][en]} ({counts[key]})</button>'
                for key in ("editorial", "playful", "immersive", "community")
                if counts.get(key)
            )
        )
        cards_html = []
        for item in templates:
            slug = item["slug"]
            desc = item["en"] if en else item["vi"]
            style_label = STYLE_LABELS[item["style"]][en]
            search_blob = escape(f"{item['name']} {slug} {item['style']} {item.get('tagline', '')} {desc} {TOPICS[slug]}", quote=True)
            demo_href = f"{prefix}demos/landing-pages/?ui={lang}#{slug}"
            thumb_html = (
                f'<a class="tpl-thumb" data-guide-link data-clean-guide-link href="./{escape(slug)}/">'
                f'<img src="{prefix}{escape(item["preview_img"])}" '
                f'alt="{escape(item["name"])} — {escape(style_label)} landing page preview" '
                f'width="1200" height="630" loading="lazy" decoding="async"></a>'
            )
            cards_html.append(
                f'<article class="tpl-card" data-style="{escape(item["style"])}" data-search="{search_blob}">'
                f'{thumb_html}'
                f'<div class="tpl-card-head"><span class="tpl-style-badge">{escape(style_label)}</span>'
                f'<code>{escape(item["group"])}/{escape(slug)}</code></div>'
                f'<h2><a data-guide-link data-clean-guide-link href="./{escape(slug)}/">{escape(item["name"])}</a></h2>'
                f'<p>{escape(desc)}</p>'
                f'<div class="tpl-card-actions">'
                f'<a class="button primary" data-guide-link data-clean-guide-link href="./{escape(slug)}/">{t("Xem chi tiết & skill →", "Details & skills →")}</a>'
                f'<a class="text-link" href="{demo_href}">{t("Demo live ↗", "Live demo ↗")}</a>'
                f'</div></article>'
            )

        title_vi = "36 mẫu Landing Page Next.js & shadcn/ui (Demo tự host) — VAS"
        title_en = "36 Free Next.js & shadcn/ui Landing Page Templates (Live Demos) — VAS"
        desc_vi = "Khám phá 36 mẫu landing page Next.js & shadcn/ui tự host trên VAS. Xem trước trực tiếp, lọc theo phong cách và cài bộ skill tùy biến bằng AI agent không cần NPX."
        desc_en = "Browse 36 self-hosted Next.js and shadcn/ui landing page templates on VAS. Preview each live demo, pick your style, and adapt it with Zero-NPX AI agent skills."
        active_title = title_en if en else title_vi
        active_desc = desc_en if en else desc_vi
        canonical = PRIMARY_ORIGIN + route
        collection_schema = {
            "@context": "https://schema.org",
            "@type": "CollectionPage",
            "name": active_title,
            "description": active_desc,
            "url": canonical,
            "inLanguage": lang,
            "hasPart": [
                {"@type": "WebPage", "url": f"{canonical}{item['slug']}/", "name": item["name"]}
                for item in templates
            ],
        }
        crumb_schema = {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Vie Agentic Skill", "item": PRIMARY_ORIGIN},
                {"@type": "ListItem", "position": 2, "name": t("36 mẫu Landing Page", "36 Templates"), "item": canonical},
            ],
        }
        body = (
            f'<nav class="guide-breadcrumb" aria-label="Breadcrumb"><a href="{prefix}{"?lang=en" if en else ""}" data-home>VAS</a>'
            f'<span aria-hidden="true">/</span><span>{t("36 mẫu Landing Page", "36 Templates")}</span></nav>'
            f'<section class="guide-heading">'
            f'<p class="guide-eyebrow">{t("Next.js 16 · React 19 · shadcn/ui · Tự host trên VAS · MIT", "Next.js 16 · React 19 · shadcn/ui · Self-hosted on VAS · MIT")}</p>'
            f'<h1>{t("36 mẫu Landing Page Next.js & shadcn/ui", "36 Next.js & shadcn/ui Landing Page Templates")}</h1>'
            f'<p class="guide-index-intro">{t("Mô tả điều bạn muốn làm, chọn một mẫu sống làm điểm xuất phát rồi chép bộ skill VAS để AI agent tùy biến theo sản phẩm của bạn.", "Describe what you want to build, pick a live template as your starting point, and copy VAS skills so your AI agent adapts it to your product.")}</p>'
            f'<div class="tpl-actions">'
            f'<a class="button primary" href="{prefix}demos/landing-pages/?ui={lang}#mesa">{t("Mở trình xem cả 36 mẫu ↗", "Open full 36-demo viewer ↗")}</a>'
            f'<a class="button secondary" href="{prefix}{"en/" if en else ""}remix/frontend/" data-guide-link>{t("Mở quy trình Website Remix →", "Open Website Remix workflow →")}</a>'
            f'</div></section>'
            f'<div class="blog-toolbar">'
            f'<div class="blog-search-row">'
            f'<input id="tpl-search" class="blog-search-input" type="search" autocomplete="off" placeholder="{t("Tìm mẫu theo tên, ngành hoặc phong cách (vd: mesa, restaurant, 3d, editorial)…", "Search by name, use case or style (e.g., mesa, restaurant, 3d, editorial)…")}">'
            f'<span id="tpl-count" class="blog-count">{len(templates)} {t("mẫu", "templates")}</span></div>'
            f'<div id="tpl-topics" class="blog-topics" role="group" aria-label="{t("Lọc theo phong cách", "Filter by style")}">{style_pills}</div></div>'
            f'<p id="tpl-empty" class="blog-empty" hidden>{t("Không tìm thấy mẫu phù hợp. Hãy thử từ khóa ngắn hơn.", "No matching templates. Try a shorter keyword.")}</p>'
            f'<div class="tpl-grid">{"".join(cards_html)}</div>'
            + _filter_script()
        )
        page = output / route / "index.html"
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(
            shell(
                depth=route.count("/"),
                route=route,
                title_vi=title_vi,
                title_en=title_en,
                desc_vi=desc_vi,
                desc_en=desc_en,
                og_path="assets/social-preview.png",
                json_ld_list=[collection_schema, crumb_schema],
                body_html=body,
                total=total,
                versions=versions,
                analytics=analytics,
                lang=lang,
                hreflang_pair=idx_pair,
                alt_lang_href=alt_href,
            ),
            encoding="utf-8",
        )
        routes.append(route)

    # 2. Detail pages (/templates/<slug>/ and /en/templates/<slug>/)
    template_index = []
    studio_workflows = {}
    for item in templates:
        slug = item["slug"]
        name = item["name"]
        style = item["style"]
        group = item["group"]
        skills = _pick_skills(style, by_id)
        links = source_bundle(root, item, tracked)
        references = {lang: handoff(item, links, lang == "en") for lang in ("vi", "en")}
        template_index.append({
            "topics": TOPICS[slug].split("|"),
            "handoff": references,
            **links,
            "slug": slug,
            "name": name,
            "style": style,
            "group": group,
            "vi": item["vi"],
            "en": item["en"],
            "skills": skills,
            "preview_img": item["preview_img"],
        })
        studio_workflows[slug] = {}
        siblings = [other for other in templates if other["style"] == style and other["slug"] != slug][:3]
        if len(siblings) < 3:
            for other in templates:
                if other["slug"] != slug and other not in siblings:
                    siblings.append(other)
                if len(siblings) == 3:
                    break
        detail_pair = (f"{PRIMARY_ORIGIN}templates/{slug}/", f"{PRIMARY_ORIGIN}en/templates/{slug}/")

        for en, route, alt_href in (
            (0, f"templates/{slug}/", f"../../en/templates/{slug}/"),
            (1, f"en/templates/{slug}/", f"../../../templates/{slug}/"),
        ):
            lang = "en" if en else "vi"
            prefix = "../" * route.count("/")
            def t(vi_txt, en_txt):
                return en_txt if en else vi_txt

            desc_raw = item["en"] if en else item["vi"]
            style_label = STYLE_LABELS[style][en]
            title_vi = f"{name} — Mẫu Landing Page Next.js & shadcn/ui (Demo trực tiếp) — VAS"
            title_en = f"{name} — Free Next.js & shadcn/ui Landing Page Template & Live Demo — VAS"
            desc_vi = _clip(f"{desc_raw} Xem trước mẫu {name} tự host trên VAS và cài bộ 3 skill AI agent để tùy biến không cần NPX.")
            desc_en = _clip(f"{desc_raw} Preview {name} live on VAS and customize it with 3 Zero-NPX AI agent skills.")
            canonical = PRIMARY_ORIGIN + route
            install_cmd_all = f'./vas install {" ".join(skills)} --target <agent> --mode link'
            skill_items_html = "".join(
                f'<li>{_skill_link(sid, prefix, en, flagship_set)} {badge(sid, scans, prefix, en)}</li>'
                for sid in skills
            )
            agent_rows_html = "".join(
                f'<tr><th scope="row">{escape(label)}</th><td><code>{escape(folder)}/</code></td>'
                f'<td><code>./vas install {" ".join(skills)} --target {escape(target)} --mode link</code></td></tr>'
                for label, target, folder in SKILL_AGENT_TARGETS
            )
            tagline = item.get("tagline", "")
            meta_desc = item.get("meta_desc", "")
            sections = item.get("sections", [])
            components = item.get("components", [])
            has_globals = item.get("has_globals", False)
            preview_img = item["preview_img"]

            tagline_note = f" — {tagline}" if tagline and tagline.lower() != name.lower() else ""
            prompt_text = (
                f"Adapt the {name}{tagline_note} Next.js + shadcn/ui template in my project.\n"
                f"First load these VAS skills: {', '.join(skills)}.\n"
                f"Keep the responsive layout, keyboard accessibility, and reduced-motion support, "
                f"then replace the copy, color tokens, and call-to-action for: [describe your product]."
                if en
                else
                f"Tùy biến mẫu {name}{tagline_note} Next.js + shadcn/ui cho dự án của tôi.\n"
                f"Hãy nạp trước 3 skill VAS: {', '.join(skills)}.\n"
                f"Giữ nguyên bố cục responsive, điều hướng bàn phím và hỗ trợ reduced-motion, "
                f"rồi thay nội dung, bảng màu và CTA theo sản phẩm: [mô tả ý tưởng của bạn]."
            )
            prompt_text += "\n\n" + references[lang]
            related_html = "".join(
                f'<a data-guide-link data-clean-guide-link href="../{escape(sib["slug"])}/">'
                f'{escape(sib["name"])} · {escape(STYLE_LABELS[sib["style"]][en])} ↗</a>'
                for sib in siblings
            )
            sec_summary = ", ".join(sections[:4]) if sections else ""
            comp_summary = ", ".join(components) if components else ""
            details_answer_vi = (
                f"Mẫu {name} ({style_label}) nằm trong thư mục {group}/{slug}/."
                + (f" Các section chính gồm: {sec_summary}." if sec_summary else "")
                + (f" Các tệp component nổi bật: {comp_summary}" + (" cùng app/globals.css." if has_globals else ".") if comp_summary else "")
            )
            details_answer_en = (
                f"{name} ({style_label}) lives in {group}/{slug}/."
                + (f" Key sections include: {sec_summary}." if sec_summary else "")
                + (f" Source components: {comp_summary}" + (" plus app/globals.css." if has_globals else ".") if comp_summary else "")
            )
            faq_pairs = (
                (
                    f"What sections and components are included in the {name} template?" if en else f"Mẫu {name} gồm những section và thành phần mã nguồn nào?",
                    details_answer_en if en else details_answer_vi,
                ),
                (
                    f"How do I customize {name} with Claude Code, Codex, Cursor or Antigravity?" if en else f"Làm sao tùy biến mẫu {name} bằng Claude Code, Codex, Cursor hoặc Antigravity?",
                    f"Install {', '.join(skills)} via VAS Zero-NPX CLI ({install_cmd_all}) or copy the prompt above so your agent adapts {group}/{slug} step by step."
                    if en
                    else f"Cài bộ 3 skill {', '.join(skills)} bằng VAS CLI không cần NPX ({install_cmd_all}), hoặc chép prompt mẫu bên trên để AI agent tùy biến thư mục {group}/{slug} theo từng bước.",
                ),
                (
                    f"What license does the {name} template use?" if en else f"Mẫu {name} sử dụng giấy phép gì?",
                    f"MIT License. Adapted for VAS by Huy Tran (https://github.com/{REPOSITORY}); upstream copyright and LICENSE notices are preserved inside the repository."
                    if en
                    else f"Giấy phép MIT. Đã được tùy biến cho VAS bởi Huy Tran (https://github.com/{REPOSITORY}) và giữ nguyên tệp LICENSE cùng thông báo bản quyền gốc trong kho mã nguồn.",
                ),
            )
            faq_html = "".join(
                f"<details><summary>{escape(q)}</summary><p>{escape(a)}</p></details>"
                for q, a in faq_pairs
            )
            source_schema = {
                "@context": "https://schema.org",
                "@type": "SoftwareSourceCode",
                "name": f"{name} Landing Page Template",
                "description": desc_en if en else desc_vi,
                "url": canonical,
                "image": PRIMARY_ORIGIN + preview_img,
                "codeRepository": links["source"],
                "programmingLanguage": ["TypeScript", "TSX", "CSS"],
                "runtimePlatform": "Next.js 16 / React 19 / shadcn/ui",
                "license": "https://opensource.org/licenses/MIT",
                "inLanguage": lang,
            }
            faq_schema = {
                "@context": "https://schema.org",
                "@type": "FAQPage",
                "mainEntity": [
                    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                    for q, a in faq_pairs
                ],
            }
            crumb_schema = {
                "@context": "https://schema.org",
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Vie Agentic Skill", "item": PRIMARY_ORIGIN},
                    {"@type": "ListItem", "position": 2, "name": t("36 mẫu Landing Page", "36 Templates"), "item": idx_pair[en]},
                    {"@type": "ListItem", "position": 3, "name": name, "item": canonical},
                ],
            }
            step_tasks = (
                (
                    f"Adapt the {name} layout structure, section cadence, and color tokens for your product.",
                    f"Customize interactive components, typography, and reduced-motion animations from {group}/{slug}.",
                    f"Verify responsive layout (320–1440 px), keyboard navigation, accessibility, and SEO metadata for {name}.",
                )
                if en
                else (
                    f"Tùy biến bố cục, nhịp section và bảng màu của mẫu {name} theo sản phẩm.",
                    f"Chỉnh sửa component tương tác, typography và chuyển động (reduced-motion) từ {group}/{slug}.",
                    f"Kiểm tra responsive (320–1440 px), điều hướng bàn phím, accessibility và SEO cho {name}.",
                )
            )
            studio_workflows[slug][lang] = {
                "goal": prompt_text,
                "flow": {
                    "schema": "vas-workflow",
                    "version": 1,
                    "title": f"{name} — {t('Mẫu Landing Page', 'Landing Page Template')}",
                    "language": lang,
                    "target": "antigravity",
                    "steps": [
                        {"skill": sid, "task": step_tasks[i]}
                        for i, sid in enumerate(skills)
                    ],
                },
            }
            overview_items = []
            if tagline and tagline.lower() != name.lower():
                overview_items.append(f'<p><strong>{t("Thông điệp chính:", "Tagline:")}</strong> {escape(tagline)}</p>')
            if meta_desc and meta_desc.lower() != desc_raw.lower() and meta_desc.lower() != tagline.lower():
                overview_items.append(f'<p>{escape(meta_desc)}</p>')
            overview_items.append(f'<p><strong>{t("Điểm tương tác nổi bật:", "Interactive highlight:")}</strong> {escape(desc_raw)}</p>')
            overview_items.append(
                f'<p><strong>{t("Phong cách & ngăn xếp:", "Style & stack:")}</strong> '
                f'{escape(style_label)} · Next.js 16, React 19, TypeScript, shadcn/ui · MIT</p>'
            )
            sections_html = (
                f'<h2>{t("Các khu vực (sections) có sẵn trong mẫu", f"Sections included in {name}")}</h2>'
                f'<ul>{"".join(f"<li>{escape(sec)}</li>" for sec in sections)}</ul>'
                if sections
                else ""
            )
            comp_items = [f'<li><code>components/{escape(c)}</code></li>' for c in components]
            if has_globals:
                comp_items.append('<li><code>app/globals.css</code></li>')
            arch_html = (
                f'<h2>{t("Thành phần mã nguồn", "Source components & files")}</h2>'
                f'<p><a href="{escape(links["source"])}">{t("Mở mã nguồn ghim commit", "View pinned source")}</a> · '
                f'<a href="{escape(links["archive"])}" download>{t("Tải mã mẫu (ZIP)", "Download template (ZIP)")}</a></p>'
                f'<p>{t("Thư mục mã nguồn của mẫu:", "Template source directory:")} <code>{escape(group)}/{escape(slug)}/</code></p>'
                f'<ul class="tpl-meta-list">{"".join(comp_items)}</ul>'
                if comp_items
                else ""
            )
            body = (
                f'<nav class="guide-breadcrumb" aria-label="Breadcrumb">'
                f'<a href="{prefix}{"?lang=en" if en else ""}" data-home>VAS</a><span aria-hidden="true">/</span>'
                f'<a href="../" data-guide-link data-clean-guide-link>{t("36 mẫu Landing Page", "36 Templates")}</a><span aria-hidden="true">/</span>'
                f'<span>{escape(name)}</span></nav>'
                f'<header class="guide-heading">'
                f'<p class="guide-eyebrow">{escape(style_label)} · <code>{escape(group)}/{escape(slug)}</code> · MIT</p>'
                f'<h1>{escape(name)} — {t("Mẫu Landing Page Next.js & shadcn/ui", "Next.js & shadcn/ui Landing Page Template")}</h1>'
                f'<p class="guide-index-intro">{escape(desc_raw)}</p>'
                f'<div class="tpl-actions">'
                f'<a class="button primary" href="{prefix}demos/landing-pages/?ui={lang}#{escape(slug)}">{t("Mở khung thử 320–1440 px ↗", "Open responsive viewer (320–1440 px) ↗")}</a>'
                f'<a class="button secondary" data-guide-link href="{prefix}studio/?template={escape(slug)}&amp;lang={lang}">{t("Mở trong VAS Studio →", "Open in VAS Studio →")}</a>'
                f'<a class="text-link" href="../" data-guide-link data-clean-guide-link>← {t("Tất cả 36 mẫu", "All 36 templates")}</a>'
                f'</div></header>'
                f'<section class="tpl-stage" aria-label="{escape(name)} live preview">'
                f'<iframe class="tpl-iframe" loading="lazy" title="{escape(name)} live demo" sandbox="allow-scripts allow-same-origin" src="{prefix}demos/landing-pages/sites/{escape(slug)}/"></iframe>'
                f'</section>'
                f'<article class="guide-prose tpl-detail-prose">'
                f'<h2>{t("Tổng quan & điểm nổi bật", "Overview & standout details")}</h2>'
                f'{"".join(overview_items)}'
                f'{sections_html}'
                f'{arch_html}'
                f'<h2>{t("3 skill VAS để tùy biến mẫu này", "3 VAS skills to customize this template")}</h2>'
                f'<ol>{skill_items_html}</ol>'
                f'<h2>{t("Prompt tùy biến sẵn sàng sao chép", "Ready-to-copy adaptation prompt")}</h2>'
                f'<pre><code>{escape(prompt_text)}</code></pre>'
                f'<h2>{t("Cài đặt Zero-NPX cho 7 AI coding agent", "Zero-NPX installation for 7 AI coding agents")}</h2>'
                f'<div class="guide-table-wrap"><table><thead><tr>'
                f'<th>AI Coding Agent</th><th>{t("Thư mục đích", "Target Path")}</th><th>{t("Lệnh cài VAS CLI", "VAS CLI Command")}</th>'
                f'</tr></thead><tbody>{agent_rows_html}</tbody></table></div>'
                f'<h2>{t("Câu hỏi thường gặp", "Frequently asked questions")}</h2>'
                f'{faq_html}'
                f'</article>'
                f'<section class="guide-related"><h2>{t("Mẫu tương tự cùng bộ sưu tập", "More templates to explore")}</h2>'
                f'<div class="guide-related-links">{related_html}'
                f'<a data-guide-link href="{prefix}{"en/" if en else ""}blog/36-mau-landing-page-nextjs-shadcn-ui/">{t("Đọc bài phân tích cả 36 mẫu ↗", "Read the full 36-template guide ↗")}</a>'
                f'</div></section>'
            )
            page = output / route / "index.html"
            page.parent.mkdir(parents=True, exist_ok=True)
            page.write_text(
                shell(
                    depth=route.count("/"),
                    route=route,
                    title_vi=title_vi,
                    title_en=title_en,
                    desc_vi=desc_vi,
                    desc_en=desc_en,
                    og_path=preview_img,
                    json_ld_list=[source_schema, faq_schema, crumb_schema],
                    body_html=body,
                    total=total,
                    versions=versions,
                    analytics=analytics,
                    lang=lang,
                    hreflang_pair=detail_pair,
                    alt_lang_href=alt_href,
                ),
                encoding="utf-8",
            )
            routes.append(route)
    (output / "templates.json").write_text(
        json.dumps(template_index, separators=(",", ":"), ensure_ascii=False),
        encoding="utf-8",
    )
    if (output / "studio/index.html").is_file():
        (output / "studio/template-workflows.json").write_text(
            json.dumps(studio_workflows, separators=(",", ":"), ensure_ascii=False),
            encoding="utf-8",
        )
    return routes
