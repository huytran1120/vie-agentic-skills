#!/usr/bin/env python3
"""Stage the Vercel website with content-versioned CSS and script URLs."""

from datetime import datetime
from datetime import timezone
from hashlib import sha256
from html import escape
from pathlib import Path
from urllib.parse import quote
from urllib.parse import urlsplit
import json
import os
import re
import shutil
import sys

# Support both script execution and importlib-based test runners.
if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from site_builder import trust
from site_builder.skill_directory import directory_html, extend_directory
from site_builder.packs import generate_packs
from site_builder.remix import generate_remix
from site_builder.remix_data import WORKFLOWS
from site_builder.arena import generate_arena
from site_builder.catalog_data import publish_catalog_data
from site_builder.assets import publish_skills, publish_registry
from site_builder.templates import generate_templates
from site_builder.config import (
    EXCLUDED,
    PAGES_LIMIT_BYTES,
    PRIMARY_ORIGIN,
    REPOSITORY,
)
from site_builder.catalog import (
    AGENT_HUB_DEEP_GUIDES,
    SEO_HUBS,
    _clip,
    _hub_skills,
    _skill_headings_and_intro,
    render_catalog_counts,
)
from site_builder.flagship_skills import (
    FLAGSHIP_SKILL_IDS,
    SKILL_DEEP_GUIDES,
    SKILL_SNIPPETS,
    _render_skill_7agent_install_html,
)
from site_builder.manifests import (
    installation_manifests,
)
from site_builder.blog import (
    _add_nofollow_to_param_skill_links,
    _blog_index_metadata,
    _build_english_blog_html,
    _flip_html_language_to_en,
    _inject_blog_breadcrumb,
    _inject_blog_static_skill_links,
    _inject_hreflang,
    _localize_single_language_html,
    _rss_links_html,
    generate_rss_feeds,
)
from site_builder.sitemap import (
    write_sitemap,
)


ROOT = Path(__file__).resolve().parents[1]

def web_analytics_snippet(root):
    """Use Vercel's client routes without adding tracking to local previews."""
    if os.environ.get("VERCEL") != "1":
        return ""
    config = json.loads(os.environ.get("VERCEL_OBSERVABILITY_CLIENT_CONFIG") or "{}")
    analytics = config.get("analytics", {}) if isinstance(config, dict) else None
    if not isinstance(analytics, dict):
        raise ValueError("Invalid Vercel Web Analytics client configuration")
    attributes = {"src": analytics.get("scriptSrc") or "/_vercel/insights/script.js"}
    for key, attribute in (("viewEndpoint", "data-view-endpoint"),
                           ("eventEndpoint", "data-event-endpoint"),
                           ("sessionEndpoint", "data-session-endpoint")):
        if analytics.get(key):
            attributes[attribute] = analytics[key]
    for key, value in attributes.items():
        if (not isinstance(value, str) or value.startswith("//")
                or any(char.isspace() or ord(char) < 32 or ord(char) == 127 for char in value)
                or any(char in value for char in '\\"\'<>')):
            raise ValueError(f"Invalid Vercel Web Analytics route: {key}")
        url = urlsplit(value)
        if url.scheme:
            if url.scheme not in ("http", "https") or not url.netloc or url.username or url.password:
                raise ValueError(f"Invalid Vercel Web Analytics URL: {key}")
        else:
            # Match the official SDK's makeAbsolute(): Vercel may provide paths
            # without a leading slash, as well as fully qualified intake URLs.
            attributes[key] = value if value.startswith("/") else "/" + value
    version = sha256((root / "docs/analytics.js").read_bytes()).hexdigest()[:12]
    routes = " ".join(f'{key}="{escape(value, quote=True)}"' for key, value in attributes.items())
    return (f'<script id="vas-analytics-bootstrap" defer src="/analytics.js?v={version}"></script>\n'
            f'<script id="vas-web-analytics" defer {routes}></script>')


def inject_web_analytics(source, snippet):
    if not snippet:
        return source
    if 'id="vas-web-analytics"' in source or 'id="vas-analytics-bootstrap"' in source:
        raise ValueError("Web Analytics must be injected once by the Vercel build")
    if len(re.findall(r"</head\s*>", source, flags=re.I)) != 1:
        raise ValueError("Web Analytics requires one closing head element")
    return re.sub(r"</head\s*>", lambda match: snippet + "\n" + match.group(0), source, count=1, flags=re.I)


def load_size_budget(root, target="vercel"):
    if target not in ("vercel", "pages"):
        raise ValueError(f"Unknown publication target: {target}")
    filename = f"{target}-budget.json"
    budget = json.loads((root / filename).read_text())
    if (not isinstance(budget, dict)
            or set(budget) != {"warning_bytes", "max_bytes"}
            or any(type(budget[key]) is not int for key in budget)
            or not 0 < budget["warning_bytes"] < budget["max_bytes"]):
        raise ValueError(f"Invalid {filename}: require integer bytes with "
                         "0 < warning_bytes < max_bytes")
    # The retained legacy configuration is never used by the Vercel build.
    if target == "pages" and budget["max_bytes"] >= PAGES_LIMIT_BYTES:
        raise ValueError("Invalid pages-budget.json: require max_bytes < 1,000,000,000")
    return budget


def enforce_size_budget(output, budget, report=False):
    total, directories = 0, {}
    for path in output.rglob("*"):
        if path.is_symlink():
            raise ValueError(f"Vercel artifact must not contain symlinks: {path}")
        if not path.is_file():
            continue
        size = path.stat().st_size
        total += size
        parts = path.relative_to(output).parts
        if parts[0] == "skills" and len(parts) > 2:
            directory = "/".join(parts[:2])
        else:
            directory = parts[0] if len(parts) > 1 else "(root files)"
        directories[directory] = directories.get(directory, 0) + size
    largest = sorted(directories.items(), key=lambda item: (-item[1], item[0]))[:5]
    details = (f"Vercel size: {total:,} bytes ({total / 1_000_000:.1f} MB; "
               f"{total / 2**20:.1f} MiB)\n"
               f"Warning: {budget['warning_bytes']:,} bytes; "
               f"limit: {budget['max_bytes']:,} bytes\n"
               "Largest directories:\n" + "\n".join(
                   f"  {name}: {size:,} bytes ({size / 1_000_000:.1f} MB)"
                   for name, size in largest))
    if total > budget["max_bytes"]:
        raise ValueError(f"Vercel size budget exceeded by {total - budget['max_bytes']:,} bytes.\n"
                         f"{details}\nReduce the publication payload before deploying.")
    if report or total >= budget["warning_bytes"]:
        print(details)
    if total >= budget["warning_bytes"]:
        prefix = "::warning::" if os.environ.get("GITHUB_ACTIONS") == "true" else "WARNING: "
        print(f"{prefix}Vercel is approaching its size budget: "
              f"{total:,} / {budget['max_bytes']:,} bytes.")
    return total


def _seo_page_shell(*, depth, route, title_vi, title_en, desc_vi, desc_en, og_path,
                    json_ld_list, body_html, total, versions, analytics,
                    lang="vi", hreflang_pair=None, alt_lang_href=None, alt_lang_nofollow=False,
                    extra_scripts=(), extra_styles=(), og_size=(1280, 640)):
    prefix = "../" * depth
    canonical = PRIMARY_ORIGIN + route
    og_url = PRIMARY_ORIGIN + og_path
    is_en = lang == "en"
    active_title = title_en if is_en else title_vi
    active_desc = desc_en if is_en else desc_vi
    titles_attr = escape(json.dumps({"vi": title_vi, "en": title_en}, ensure_ascii=False), quote=True)
    descs_attr = escape(json.dumps({"vi": desc_vi, "en": desc_en}, ensure_ascii=False), quote=True)
    vi_count = f"{total:,}".replace(",", ".")
    en_count = f"{total:,}"
    hub_href = f"{prefix}en/hub/" if is_en else f"{prefix}hub/"
    blog_href = f"{prefix}en/blog/" if is_en else f"{prefix}blog/"
    validator_href = f"{prefix}en/tools/skill-validator/" if is_en else f"{prefix}tools/skill-validator/"
    home_catalog_href = f"{prefix}?lang=en#catalog" if is_en else f"{prefix}#catalog"
    home_href = f"{prefix}?lang=en" if is_en else prefix
    nav_label = "Navigation" if is_en else "Điều hướng"
    main_extra = ' data-default-lang="en"' if is_en else ""
    hreflang_tags = ""
    if hreflang_pair:
        vi_alt, en_alt = hreflang_pair
        hreflang_tags = (
            f'\n<link rel="alternate" hreflang="vi" href="{vi_alt}">'
            f'\n<link rel="alternate" hreflang="en" href="{en_alt}">'
            f'\n<link rel="alternate" hreflang="x-default" href="{vi_alt}">'
        )
    schemas = "\n".join(
        f'<script type="application/ld+json">{json.dumps(item, ensure_ascii=False)}</script>'
        for item in json_ld_list
    )
    extra_script_tags = "".join(
        f'\n<script src="{prefix}{src}?v={versions[src]}" defer></script>'
        for src in extra_scripts
        if src in versions
    )
    extra_style_tags = "".join(
        f'\n<link rel="stylesheet" href="{prefix}{src}?v={versions[src]}">' for src in extra_styles
    )
    html = f'''<!doctype html>
<html lang="{lang}" data-theme="light">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{escape(active_title)}</title>
<meta name="description" content="{escape(active_desc, quote=True)}">
<meta name="robots" content="index, follow, max-image-preview:large"><meta name="theme-color" content="#f3efea">
<link rel="canonical" href="{canonical}">{hreflang_tags}
{_rss_links_html(lang)}
<link rel="icon" href="{prefix}assets/brand/vas-icon.png">
<link rel="stylesheet" href="{prefix}catalog.css?v={versions["catalog.css"]}">
<link rel="stylesheet" href="{prefix}blog/blog.css?v={versions["blog/blog.css"]}">{extra_style_tags}
<meta property="og:type" content="website"><meta property="og:site_name" content="Vie Agentic Skill">
<meta property="og:title" content="{escape(active_title.replace(" — VAS", ""), quote=True)}">
<meta property="og:description" content="{escape(active_desc, quote=True)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{og_url}"><meta property="og:image:width" content="{og_size[0]}"><meta property="og:image:height" content="{og_size[1]}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{escape(active_title.replace(" — VAS", ""), quote=True)}">
<meta name="twitter:description" content="{escape(active_desc, quote=True)}">
<meta name="twitter:image" content="{og_url}">
{schemas}
<script src="{prefix}blog/blog.js?v={versions["blog/blog.js"]}" defer></script>{extra_script_tags}
</head>
<body>
<a class="skip-link" href="#guide-main"><span data-language="vi">Đến nội dung chính</span><span data-language="en" hidden>Skip to content</span></a>
<header class="site-header guide-header"><div class="shell header-inner">
<a class="brand" href="{home_href}" data-home><span class="brand-mark" aria-hidden="true">&gt;_</span><span class="brand-short">VAS</span></a>
<nav class="guide-nav" aria-label="{nav_label}">
<a class="guide-library-return" href="{home_catalog_href}" data-home data-library-return><span data-language="vi">← Về thư viện <span data-catalog-count="vi">{vi_count}</span> skill</span><span data-language="en" hidden>← Back to <span data-catalog-count="en">{en_count}</span> skills</span></a>
<a href="{hub_href}" data-guide-link><span data-language="vi">Chuyên đề</span><span data-language="en" hidden>Topic Hubs</span></a>
<a href="{blog_href}" data-blog><span data-language="vi">Blog / Hướng dẫn</span><span data-language="en" hidden>Blog / Guides</span></a>
</nav>
<div class="header-actions"><button id="blog-language" class="icon-button" type="button" aria-label="Switch to English" lang="en">EN</button><button id="blog-theme" class="icon-button" type="button" aria-label="Bật giao diện tối" aria-pressed="false">◐</button></div>
</div></header>
<main id="guide-main" class="shell guide-main" tabindex="-1"{main_extra} data-page-titles='{titles_attr}' data-page-descriptions='{descs_attr}'>
{body_html}
</main>
<footer class="site-footer"><div class="shell footer-inner"><strong>VAS / Vie Agentic Skill</strong><p><span data-language="vi">Thư viện skill AI mã nguồn mở. Quy trình rõ ràng, không cần NPX.</span><span data-language="en" hidden>Open-source AI agent skills. Clear playbooks, zero NPX.</span></p><div><a href="{home_href}" data-home><span data-language="vi">Thư viện skill</span><span data-language="en" hidden>Skill library</span></a><a href="{hub_href}" data-guide-link><span data-language="vi">Chuyên đề</span><span data-language="en" hidden>Topic hubs</span></a><a href="{blog_href}" data-blog><span data-language="vi">Blog / Hướng dẫn</span><span data-language="en" hidden>Blog / Guides</span></a><a href="{validator_href}" data-clean-guide-link><span data-language="vi">Kiểm tra SKILL.md</span><span data-language="en" hidden>SKILL.md Validator</span></a><a href="https://github.com/huytran1120/vie-agentic-skills">GitHub ↗</a></div></div></footer>
</body></html>
'''
    if alt_lang_href:
        html = _localize_single_language_html(html, lang, alt_lang_href, alt_nofollow=alt_lang_nofollow)
    elif is_en:
        html = _add_nofollow_to_param_skill_links(_flip_html_language_to_en(html))
    else:
        html = _add_nofollow_to_param_skill_links(html)
    return inject_web_analytics(html, analytics)


def generate_seo_pages(root, output, manifests, analytics):
    """Generate static Hub pages (/hub/), flagship Skill pages (/skill/), llms.txt, and sitemap.xml."""
    index_list = json.loads((root / "skills_index.json").read_text(encoding="utf-8"))
    by_id = {skill["id"]: skill for skill in index_list}
    total = len(manifests)
    scans = trust.reports(root, manifests)
    vi_total = f"{total:,}".replace(",", ".")
    en_total = f"{total:,}"
    versions = {
        rel: sha256((output / rel).read_bytes()).hexdigest()[:12]
        for rel in ("catalog.css", "blog/blog.css", "blog/blog.js", "tools/skill-validator.js")
        if (output / rel).is_file()
    }
    if not all(k in versions for k in ("catalog.css", "blog/blog.css", "blog/blog.js")):
        return [], []
    blog_meta = _blog_index_metadata(output)
    default_og = "assets/social-preview.png"
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    # 1. Pick flagship single-segment skill pages (curated + hub & top-category expansion up to 351)
    flagship_limit = 351
    flagship_ids = []
    seen_flag = set()

    def _add_flagship(sid):
        if len(flagship_ids) >= flagship_limit:
            return
        if sid in by_id and sid in manifests and "/" not in sid and sid not in seen_flag:
            flagship_ids.append(sid)
            seen_flag.add(sid)

    for sid in FLAGSHIP_SKILL_IDS:
        _add_flagship(sid)
    # Include all single-segment skills featured across the 16 SEO hubs
    for hub in SEO_HUBS:
        for s in _hub_skills(hub, index_list, by_id):
            _add_flagship(s["id"])
    # Fill remaining slots deterministically across high-intent categories (round-robin)
    priority_cats = (
        "ai-ml", "development", "design", "frontend", "video", "blender",
        "testing", "security", "devops", "cloud", "content", "data",
        "marketing", "documentation", "mobile", "gamedev",
    )
    by_cat = {c: [] for c in priority_cats}
    for s in index_list:
        sid = s["id"]
        cat = s.get("category", "")
        if cat in by_cat and "/" not in sid and sid not in seen_flag and sid in manifests:
            desc_len = len(s.get("description") or "")
            if desc_len >= 60:
                by_cat[cat].append((-min(desc_len, 240), sid))
    for cat in priority_cats:
        by_cat[cat].sort()
    idx_cat = 0
    while len(flagship_ids) < flagship_limit:
        added_any = False
        for cat in priority_cats:
            bucket = by_cat[cat]
            if idx_cat < len(bucket):
                _add_flagship(bucket[idx_cat][1])
                added_any = True
                if len(flagship_ids) >= flagship_limit:
                    break
        if not added_any:
            break
        idx_cat += 1
    extend_directory(root, flagship_ids, by_id, manifests, priority_cats)
    # Publish all 26 Remix/Arena workflow skills without retiring any existing /skill/ URLs.
    for wf in WORKFLOWS.values():
        for sid in wf["skills"]:
            if sid in by_id and sid in manifests and "/" not in sid and sid not in flagship_ids:
                flagship_ids.append(sid)
    flagship_set = set(flagship_ids)

    # Map skill_id -> matching domain hubs & blogs for internal cross-linking
    skill_to_hubs = {sid: [] for sid in flagship_ids}
    hub_routes = []
    en_hub_routes = []
    hub_cards = []
    en_hub_cards = []

    # 2. Generate individual Hub pages (both VI /hub/<slug>/ and EN /en/hub/<en_slug>/)
    for idx_num, hub in enumerate(SEO_HUBS, start=1):
        skills = _hub_skills(hub, index_list, by_id)
        if not skills:
            continue
        slug = hub["slug"]
        en_slug = hub.get("en_slug", slug)
        route = f"hub/{slug}/"
        en_route = f"en/hub/{en_slug}/"
        hub_routes.append(route)
        en_hub_routes.append(en_route)
        hub_hreflang = (PRIMARY_ORIGIN + route, PRIMARY_ORIGIN + en_route)
        for s in skills:
            if s["id"] in skill_to_hubs and hub["kind"] == "domain":
                skill_to_hubs[s["id"]].append(hub)
        og_path = hub["og"] if (output / hub["og"]).is_file() else default_og
        agent_param = hub.get("agent_key", "codex")
        valid_blogs = [blog_meta[b] for b in hub.get("blogs", ()) if b in blog_meta]

        agent_cli_note = ""
        agent_faq_html = ""
        agent_deep = AGENT_HUB_DEEP_GUIDES.get(slug) if hub["kind"] == "agent" else None
        if hub["kind"] == "agent":
            target = hub["agent_key"]
            folder = hub["agent_dir"]
            extra_setup = ""
            if agent_deep:
                extra_setup = (
                    f'<h2><span data-language="vi">{escape(agent_deep["setup_title_vi"])}</span>'
                    f'<span data-language="en" hidden>{escape(agent_deep["setup_title_en"])}</span></h2>'
                    f'<div data-language="vi">{agent_deep["setup_body_vi"]}</div>'
                    f'<div data-language="en" hidden>{agent_deep["setup_body_en"]}</div>'
                )
                faq_items_html = "".join(
                    f'<details><summary><span data-language="vi">{escape(q_vi)}</span><span data-language="en" hidden>{escape(q_en)}</span></summary>'
                    f'<p><span data-language="vi">{escape(a_vi)}</span><span data-language="en" hidden>{escape(a_en)}</span></p></details>'
                    for q_vi, a_vi, q_en, a_en in agent_deep["faqs"]
                )
                agent_faq_html = (
                    '<section class="guide-related"><h2><span data-language="vi">Câu hỏi thường gặp</span>'
                    '<span data-language="en" hidden>Frequently Asked Questions</span></h2>'
                    f'<div class="guide-prose">{faq_items_html}</div></section>'
                )
            agent_cli_note = (
                f'<div class="guide-prose"><p><span data-language="vi">Cài đặt chuẩn cho thư mục <code>{escape(folder)}</code> không cần NPX: chọn bất kỳ skill nào bên dưới để bấm <strong>Copy Agent Prompt</strong> hoặc chạy CLI:</span>'
                f'<span data-language="en" hidden>Zero-NPX install into <code>{escape(folder)}</code>: open any skill below to use <strong>Copy Agent Prompt</strong> or run the Python 3 CLI:</span></p>'
                f'<pre><code>./vas install &lt;skill-id&gt; --target {escape(target)} --mode link</code></pre>'
                f'{extra_setup}</div>'
            )

        eyebrow_vi = "Chuyên đề theo AI Agent" if hub["kind"] == "agent" else "Chuyên đề kỹ năng"
        eyebrow_en = "Skills by AI Agent" if hub["kind"] == "agent" else "Domain Topic Hub"

        for lang_code, cur_depth, cur_route, cur_out in (
            ("vi", 2, route, output / "hub" / slug / "index.html"),
            ("en", 3, en_route, output / "en" / "hub" / en_slug / "index.html"),
        ):
            root_rel = "../" * cur_depth
            items_html = []
            item_list_elements = []
            for pos, s in enumerate(skills, start=1):
                sid = s["id"]
                desc = _clip(s.get("description", ""), 180)
                cat = s.get("category", "general")
                lic = s.get("license", "")
                detail_href = (
                    f"{root_rel}skill/{quote(sid, safe='')}/"
                    if sid in flagship_set
                    else f"{root_rel}?lang={lang_code}&amp;skill={quote(sid, safe='')}&amp;agent={agent_param}"
                )
                open_href = f"{root_rel}?lang={lang_code}&amp;skill={quote(sid, safe='')}&amp;agent={agent_param}"
                item_url = f"{PRIMARY_ORIGIN}skill/{quote(sid, safe='')}/" if sid in flagship_set else f"{PRIMARY_ORIGIN}?skill={quote(sid, safe='')}"
                item_list_elements.append({"@type": "ListItem", "position": pos, "name": sid, "url": item_url})
                badge = f"{cat} · {lic}" if lic else cat
                items_html.append(
                    f'<article class="guide-list-item"><span class="guide-list-number">{pos:02d}</span><div>'
                    f'<p class="guide-eyebrow">{escape(badge)}</p>'
                    f'<h2><a href="{detail_href}">{escape(sid)}</a></h2>'
                    f'<p>{escape(desc)}</p>'
                    f'<a class="text-link" data-catalog-skill="{escape(sid, quote=True)}" href="{open_href}"><span data-language="vi">Mở runbook &amp; Copy Prompt →</span><span data-language="en" hidden>Open runbook &amp; Copy Prompt →</span></a>'
                    f'</div><code>./vas install {escape(sid)} --target {agent_param} --mode link</code></article>'
                )

            related_blogs_html = ""
            if valid_blogs:
                blog_base = f"{root_rel}en/blog/" if lang_code == "en" else f"{root_rel}blog/"
                links = "".join(
                    f'<a href="{blog_base}{b["slug"]}/" data-guide-link data-clean-guide-link>{escape(b["title_en"] if lang_code == "en" else b["title"])} →</a>'
                    for b in valid_blogs
                )
                related_blogs_html = (
                    '<section class="guide-related"><h2><span data-language="vi">Bài hướng dẫn thực chiến liên quan</span>'
                    '<span data-language="en" hidden>Related practical guides</span></h2>'
                    f'<div class="guide-related-links">{links}</div></section>'
                )

            home_link = f"{root_rel}?lang=en" if lang_code == "en" else root_rel
            catalog_link = f"{root_rel}?lang=en#catalog" if lang_code == "en" else f"{root_rel}#catalog"
            body_html = (
                f'<nav class="guide-breadcrumb" aria-label="Breadcrumb"><a href="{home_link}" data-home>VAS</a><span>/</span>'
                f'<a href="../" data-guide-link><span data-language="vi">Chuyên đề</span><span data-language="en" hidden>Topic Hubs</span></a><span>/</span>'
                f'<span><span data-language="vi">{escape(hub["h1_vi"])}</span><span data-language="en" hidden>{escape(hub["h1_en"])}</span></span></nav>'
                f'<section class="guide-heading"><p class="guide-eyebrow"><span data-language="vi">{eyebrow_vi} · {len(skills)} skill nổi bật</span><span data-language="en" hidden>{eyebrow_en} · {len(skills)} featured skills</span></p>'
                f'<h1><span data-language="vi">{escape(hub["h1_vi"])}</span><span data-language="en" hidden>{escape(hub["h1_en"])}</span></h1>'
                f'<p class="guide-index-intro"><span data-language="vi">{escape(hub["desc_vi"])}</span><span data-language="en" hidden>{escape(hub["desc_en"])}</span></p></section>'
                f'{agent_cli_note}'
                f'<div class="guide-list">{"".join(items_html)}</div>'
                f'{agent_faq_html}'
                f'{related_blogs_html}'
                f'<section class="guide-index-outro"><h2><span data-language="vi">Tìm kiếm toàn bộ {vi_total} skill trên VAS</span><span data-language="en" hidden>Search all {en_total} skills on VAS</span></h2>'
                f'<a class="button primary" href="{catalog_link}" data-home><span data-language="vi">Mở thư viện đầy đủ →</span><span data-language="en" hidden>Open full library →</span></a></section>'
            )
            json_ld = [
                {
                    "@context": "https://schema.org",
                    "@type": "CollectionPage",
                    "name": hub["h1_en"] if lang_code == "en" else hub["h1_vi"],
                    "description": hub["desc_en"] if lang_code == "en" else hub["desc_vi"],
                    "url": PRIMARY_ORIGIN + cur_route,
                    "inLanguage": "en" if lang_code == "en" else "vi-VN",
                    "mainEntity": {"@type": "ItemList", "numberOfItems": len(item_list_elements), "itemListElement": item_list_elements},
                },
                {
                    "@context": "https://schema.org",
                    "@type": "BreadcrumbList",
                    "itemListElement": [
                        {"@type": "ListItem", "position": 1, "name": "Vie Agentic Skill", "item": PRIMARY_ORIGIN},
                        {
                            "@type": "ListItem",
                            "position": 2,
                            "name": "Topic Hubs" if lang_code == "en" else "Chuyên đề",
                            "item": f"{PRIMARY_ORIGIN}{'en/hub/' if lang_code == 'en' else 'hub/'}",
                        },
                        {
                            "@type": "ListItem",
                            "position": 3,
                            "name": hub["h1_en"] if lang_code == "en" else hub["h1_vi"],
                            "item": PRIMARY_ORIGIN + cur_route,
                        },
                    ],
                },
            ]
            if agent_deep:
                json_ld.append({
                    "@context": "https://schema.org",
                    "@type": "FAQPage",
                    "mainEntity": [
                        {
                            "@type": "Question",
                            "name": q_en if lang_code == "en" else q_vi,
                            "acceptedAnswer": {"@type": "Answer", "text": a_en if lang_code == "en" else a_vi},
                        }
                        for q_vi, a_vi, q_en, a_en in agent_deep["faqs"]
                    ],
                })
            cur_out.parent.mkdir(parents=True, exist_ok=True)
            hub_alt_href = f"../../../hub/{slug}/" if lang_code == "en" else f"../../en/hub/{en_slug}/"
            cur_out.write_text(_seo_page_shell(
                depth=cur_depth, route=cur_route, title_vi=hub["title_vi"], title_en=hub["title_en"],
                desc_vi=hub["desc_vi"], desc_en=hub["desc_en"], og_path=og_path,
                json_ld_list=json_ld, body_html=body_html, total=total, versions=versions,
                analytics=analytics, lang=lang_code, hreflang_pair=hub_hreflang,
                alt_lang_href=hub_alt_href,
            ), encoding="utf-8")

        hub_cards.append(
            f'<article class="guide-list-item"><span class="guide-list-number">{idx_num:02d}</span><div>'
            f'<p class="guide-eyebrow"><span data-language="vi">{eyebrow_vi}</span><span data-language="en" hidden>{eyebrow_en}</span></p>'
            f'<h2><a href="./{slug}/" data-guide-link><span data-language="vi">{escape(hub["h1_vi"])}</span><span data-language="en" hidden>{escape(hub["h1_en"])}</span></a></h2>'
            f'<p><span data-language="vi">{escape(hub["desc_vi"])}</span><span data-language="en" hidden>{escape(hub["desc_en"])}</span></p>'
            f'<a class="text-link" href="./{slug}/" data-guide-link><span data-language="vi">Xem {len(skills)} skill chọn lọc →</span><span data-language="en" hidden>Explore {len(skills)} curated skills →</span></a>'
            f'</div><code>/hub/{slug}/</code></article>'
        )
        en_hub_cards.append(
            f'<article class="guide-list-item"><span class="guide-list-number">{idx_num:02d}</span><div>'
            f'<p class="guide-eyebrow"><span data-language="vi">{eyebrow_vi}</span><span data-language="en" hidden>{eyebrow_en}</span></p>'
            f'<h2><a href="./{en_slug}/" data-guide-link><span data-language="vi">{escape(hub["h1_vi"])}</span><span data-language="en" hidden>{escape(hub["h1_en"])}</span></a></h2>'
            f'<p><span data-language="vi">{escape(hub["desc_vi"])}</span><span data-language="en" hidden>{escape(hub["desc_en"])}</span></p>'
            f'<a class="text-link" href="./{en_slug}/" data-guide-link><span data-language="vi">Xem {len(skills)} skill chọn lọc →</span><span data-language="en" hidden>Explore {len(skills)} curated skills →</span></a>'
            f'</div><code>/en/hub/{en_slug}/</code></article>'
        )

    # 3. Generate /hub/index.html and /en/hub/index.html
    hub_index_hreflang = (f"{PRIMARY_ORIGIN}hub/", f"{PRIMARY_ORIGIN}en/hub/")
    for lang_code, cur_depth, cur_route, cur_out, cards, cat_href in (
        ("vi", 1, "hub/", output / "hub/index.html", hub_cards, "../#catalog"),
        ("en", 2, "en/hub/", output / "en/hub/index.html", en_hub_cards, "../../?lang=en#catalog"),
    ):
        hub_index_body = (
            '<section class="guide-index"><p class="guide-eyebrow"><span data-language="vi">Danh mục chuyên đề &amp; AI Agent</span><span data-language="en" hidden>Topic &amp; Agent Hubs</span></p>'
            '<h1><span data-language="vi">Khám phá AI Agent Skills theo Chuyên môn &amp; Công cụ</span><span data-language="en" hidden>Explore AI Agent Skills by Domain &amp; Agent</span></h1>'
            f'<p class="guide-index-intro"><span data-language="vi">16 trang chuyên đề tổng hợp các nhóm kỹ năng quan trọng nhất từ kho {vi_total} skill của Vie Agentic Skill, kèm hướng dẫn cài đặt chuẩn cho Claude Code, Cursor, Codex, Antigravity, Windsurf và Cline.</span>'
            f'<span data-language="en" hidden>16 curated topic and agent hubs indexing the most practical workflows from Vie Agentic Skill’s {en_total}-skill catalog for Claude Code, Cursor, Codex, Antigravity, Windsurf and Cline.</span></p></section>'
            f'<div class="guide-list">{"".join(cards)}</div>'
            + directory_html(flagship_ids, by_id, cur_depth)
            + '<section class="guide-index-outro"><h2><span data-language="vi">Cần tìm kiếm nhanh toàn bộ kho skill?</span><span data-language="en" hidden>Need full-catalog instant search?</span></h2>'
            f'<a class="button primary" href="{cat_href}" data-home><span data-language="vi">Về thư viện skill →</span><span data-language="en" hidden>Browse the skill library →</span></a></section>'
        )
        hub_index_json = [
            {
                "@context": "https://schema.org",
                "@type": "CollectionPage",
                "name": "AI Agent Skills Topic & Agent Hubs — Vie Agentic Skill" if lang_code == "en" else "Danh mục chuyên đề AI Agent Skills — Vie Agentic Skill",
                "description": (
                    "Browse 16 curated AI Agent Skill hubs across UI/UX, Video AI, Playwright QA, LLM, DevOps, Security, SEO/AEO, Blender 3D and top AI coding agents."
                    if lang_code == "en"
                    else "Khám phá 16 trang chuyên đề AI Agent Skills theo lĩnh vực (UI/UX, Video, QA, AI/ML, DevOps, Security, SEO, Blender 3D) và theo từng AI Agent."
                ),
                "url": PRIMARY_ORIGIN + cur_route,
                "inLanguage": "en" if lang_code == "en" else "vi-VN",
            },
            {
                "@context": "https://schema.org",
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Vie Agentic Skill", "item": PRIMARY_ORIGIN},
                    {
                        "@type": "ListItem",
                        "position": 2,
                        "name": "Topic Hubs" if lang_code == "en" else "Chuyên đề",
                        "item": PRIMARY_ORIGIN + cur_route,
                    },
                ],
            },
        ]
        cur_out.parent.mkdir(parents=True, exist_ok=True)
        hub_index_alt = "../../hub/" if lang_code == "en" else "../en/hub/"
        cur_out.write_text(_seo_page_shell(
            depth=cur_depth, route=cur_route,
            title_vi="Chuyên đề AI Agent Skills theo Lĩnh vực & Agent — VAS",
            title_en="AI Agent Skills Topic & Agent Hubs — VAS",
            desc_vi="Khám phá 16 chuyên đề AI Agent Skills chuẩn hóa: UI/UX, Video AI, Playwright QA, LLM, DevOps, Bảo mật, SEO/AEO, Blender 3D và hướng dẫn cho từng Agent.",
            desc_en="Browse 16 curated AI Agent Skill hubs across UI/UX, Video AI, Playwright QA, LLM, DevOps, Security, SEO/AEO, Blender 3D and top AI coding agents.",
            og_path=default_og, json_ld_list=hub_index_json, body_html=hub_index_body,
            total=total, versions=versions, analytics=analytics, lang=lang_code,
            hreflang_pair=hub_index_hreflang, alt_lang_href=hub_index_alt,
        ), encoding="utf-8")

    # 3b. Generate static single-language VI & EN Blog pages (/blog/, /en/blog/, /blog/<slug>/, /en/blog/<slug>/)
    en_blog_routes = []
    blog_index_file = output / "blog/index.html"
    if blog_index_file.is_file():
        vi_src = blog_index_file.read_text(encoding="utf-8")
        en_html = _build_english_blog_html(vi_src, slug=None)
        if en_html:
            vi_idx_out = _inject_hreflang(vi_src, f"{PRIMARY_ORIGIN}blog/", f"{PRIMARY_ORIGIN}en/blog/")
            vi_idx_out = _localize_single_language_html(vi_idx_out, "vi", "../en/blog/")
            blog_index_file.write_text(vi_idx_out, encoding="utf-8")
            en_idx_out = _localize_single_language_html(en_html, "en", "../../blog/")
            en_idx = output / "en/blog/index.html"
            en_idx.parent.mkdir(parents=True, exist_ok=True)
            en_idx.write_text(en_idx_out, encoding="utf-8")
            en_blog_routes.append(("en/blog/", None))
    for slug, info in sorted(blog_meta.items()):
        vi_article = output / "blog" / slug / "index.html"
        if not vi_article.is_file():
            continue
        vi_src = vi_article.read_text(encoding="utf-8")
        en_html = _build_english_blog_html(vi_src, slug=slug)
        if en_html:
            vi_out = _inject_hreflang(vi_src, f"{PRIMARY_ORIGIN}blog/{slug}/", f"{PRIMARY_ORIGIN}en/blog/{slug}/")
            vi_out = _inject_blog_static_skill_links(vi_out, flagship_set, "../../", lang="vi")
            vi_out = _localize_single_language_html(vi_out, "vi", f"../../en/blog/{slug}/")
            vi_article.write_text(vi_out, encoding="utf-8")
            en_out = _inject_blog_static_skill_links(en_html, flagship_set, "../../../", lang="en")
            en_out = _localize_single_language_html(en_out, "en", f"../../../blog/{slug}/")
            en_article = output / "en/blog" / slug / "index.html"
            en_article.parent.mkdir(parents=True, exist_ok=True)
            en_article.write_text(en_out, encoding="utf-8")
            en_blog_routes.append((f"en/blog/{slug}/", info["lastmod"]))

    # 3c. Generate VI (/feed.xml) and EN (/en/feed.xml) RSS 2.0 feeds
    generate_rss_feeds(output, blog_meta, today=today)

    # 4. Generate Top Flagship Static Skill Pages (/skill/<id>/index.html)
    skill_routes = []
    for sid in flagship_ids:
        skill = by_id[sid]
        manifest = manifests[sid]
        route = f"skill/{sid}/"
        skill_routes.append(route)
        deep_guide = SKILL_DEEP_GUIDES.get(sid)
        cat = skill.get("category", "general")
        author = skill.get("author") or "VAS Community"
        lic = skill.get("license") or "License not specified"
        desc_raw = skill.get("description") or f"Agent skill {sid} runbook and workflow for AI coding agents."
        if deep_guide:
            desc_seo = deep_guide["desc_en"]
        else:
            base_desc = desc_raw.rstrip(".")
            if len(base_desc) < 115:
                base_desc = f"{base_desc}. Install SKILL.md via VAS CLI (Zero NPX) for Claude Code, Codex, Cursor & Antigravity."
            desc_seo = _clip(base_desc, 154)
        headings, intro = _skill_headings_and_intro(root / skill["path"] / "SKILL.md")
        file_count = len(manifest.get("files", []))
        matched_hubs = skill_to_hubs.get(sid) or []
        og_path = matched_hubs[0]["og"] if matched_hubs and (output / matched_hubs[0]["og"]).is_file() else default_og
        title_en = deep_guide["title_en"] if deep_guide else _clip(f"{sid} — AI Agent Skill ({cat}) — VAS", 60)
        if sid in SKILL_SNIPPETS:
            title_en, desc_seo = SKILL_SNIPPETS[sid]
        title_vi = title_en
        h1_text = deep_guide["h1_en"] if deep_guide else sid

        headings_html = ""
        if headings:
            lis = "".join(f"<li>{escape(h)}</li>" for h in headings)
            headings_html = (
                '<h2><span data-language="vi">Nội dung chính trong SKILL.md</span>'
                '<span data-language="en" hidden>Inside SKILL.md</span></h2>'
                f"<ul>{lis}</ul>"
            )

        related_hubs_html = ""
        if matched_hubs:
            hlinks = "".join(
                f'<a href="../../en/hub/{h.get("en_slug", h["slug"])}/" data-guide-link><span data-language="vi">{escape(h["h1_vi"])} →</span><span data-language="en" hidden>{escape(h["h1_en"])} →</span></a>'
                for h in matched_hubs[:4]
            )
            related_hubs_html = (
                '<section class="guide-related"><h2><span data-language="vi">Chuyên đề liên quan</span>'
                '<span data-language="en" hidden>Related topic hubs</span></h2>'
                f'<div class="guide-related-links">{hlinks}</div></section>'
            )

        deep_sections_html = ""
        faq_section_html = ""
        faq_schema = None
        if deep_guide:
            prompts_lis = "".join(f"<li><code>{escape(p)}</code></li>" for p in deep_guide["prompts"])
            rel_links = []
            for rsid, rlabel in deep_guide.get("related_skills", ()):
                if rsid in flagship_set:
                    rel_links.append(f'<a href="../{quote(rsid, safe="")}/">{escape(rlabel)} →</a>')
            if deep_guide.get("related_blog"):
                bslug, blabel = deep_guide["related_blog"]
                rel_links.append(f'<a href="../../en/blog/{quote(bslug, safe="")}/" data-guide-link>{escape(blabel)} →</a>')
            rel_skills_html = (
                f'<h2>Related skills &amp; guides</h2><div class="guide-related-links">{"".join(rel_links)}</div>'
                if rel_links else ""
            )
            deep_sections_html = (
                f'<h2>What this skill changes in real output</h2>{deep_guide["what_it_changes"]}'
                f'{_render_skill_7agent_install_html(sid)}'
                f'<h2>Starter prompt examples</h2><ul>{prompts_lis}</ul>'
                f'{rel_skills_html}'
            )
            faq_items = "".join(
                f'<details class="guide-faq"><summary>{escape(q)}</summary><p>{escape(a)}</p></details>'
                for q, a in deep_guide["faqs"]
            )
            faq_section_html = (
                '<section class="guide-related"><h2>Frequently Asked Questions</h2>'
                f'<div class="guide-faq-list">{faq_items}</div></section>'
            )
            faq_schema = {
                "@context": "https://schema.org",
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a},
                    }
                    for q, a in deep_guide["faqs"]
                ],
            }

        open_url = f"../../?lang=en&amp;skill={quote(sid, safe='')}&amp;agent=codex"
        vi_library_url = f"../../?lang=vi&skill={quote(sid, safe='')}&agent=codex"
        review = "No VAS review recorded for this version."
        if skill.get("review_status") == "reviewed":
            review = f'VAS reviewed this version on {skill["last_reviewed"]} ({skill["reviewed_revision"][:12]}).'
        if skill.get("has_scripts"):
            review += " Inspect the included scripts and their permissions before use."
        manifest_url = f"../../install-manifests/{quote(sid, safe='')}.json"
        install_block_html = (
            ""
            if deep_guide else
            f'<h2><span data-language="vi">Cài đặt nhanh bằng VAS CLI (Zero NPX)</span><span data-language="en" hidden>Quick install via VAS CLI (Zero NPX)</span></h2>'
            f'<pre><code># Claude Code\n./vas install {escape(sid)} --target claude --mode link\n\n# Cursor\n./vas install {escape(sid)} --target cursor --mode link\n\n# OpenAI Codex / Google Antigravity\n./vas install {escape(sid)} --target antigravity --mode link</code></pre>'
        )
        body_html = (
            f'<nav class="guide-breadcrumb" aria-label="Breadcrumb"><a href="../../?lang=en" data-home>VAS</a><span>/</span>'
            f'<a href="../../en/hub/" data-guide-link><span data-language="vi">Chuyên đề</span><span data-language="en" hidden>Topic Hubs</span></a><span>/</span>'
            f'<span>{escape(sid)}</span></nav>'
            f'<header class="guide-heading"><p class="guide-eyebrow">{escape(cat)} · {escape(lic)} · {file_count} files</p>'
            f'<h1>{escape(h1_text)}</h1>'
            f'<p class="guide-byline"><span data-language="vi">Tác giả / Nguồn: {escape(author)} · Chuẩn SKILL.md cho Claude Code, Cursor, Codex, Antigravity</span>'
            f'<span data-language="en" hidden>Author / Source: {escape(author)} · Standard SKILL.md for Claude Code, Cursor, Codex, Antigravity, Windsurf, Cline &amp; Copilot CLI</span></p></header>'
            f'<div class="guide-layout"><article class="guide-prose">'
            f'<p class="guide-lead">{escape(desc_raw)}</p>'
            + (f'<span data-language="vi">{trust.badge(sid, scans, "../../", False)}</span>'
               f'<span data-language="en" hidden>{trust.badge(sid, scans, "../../", True)}</span>' if sid in scans else "")
            + (f'<p>{escape(intro)}</p>' if intro and intro not in desc_raw else "")
            + f'<p class="skill-review">{escape(review)}</p>'
            + f'{deep_sections_html}'
            + f'{headings_html}'
            + f'{install_block_html}'
            f'<p><span data-language="vi">Muốn cài không cần clone repo? Mở runbook trực tiếp trên thư viện VAS để bấm <strong>Copy Agent Prompt</strong> (tự động kiểm tra SHA-256 theo <a href="{manifest_url}">install manifest</a>).</span>'
            f'<span data-language="en" hidden>Prefer zero-clone install? Open the live runbook in the VAS library and click <strong>Copy Agent Prompt</strong> (verified via SHA-256 against the <a href="{manifest_url}">install manifest</a>).</span></p>'
            f'</article>'
            f'<aside class="guide-companion" aria-label="Related skill"><p class="guide-eyebrow">SKILL.MD RUNBOOK</p>'
            f'<h2>{escape(sid)}</h2>'
            f'<p><span data-language="vi">Danh mục: <strong>{escape(cat)}</strong><br>Giấy phép: <strong>{escape(lic)}</strong><br>Gói tệp: <strong>{file_count} files</strong></span>'
            f'<span data-language="en" hidden>Category: <strong>{escape(cat)}</strong><br>License: <strong>{escape(lic)}</strong><br>Payload: <strong>{file_count} files</strong></span></p>'
            f'<a class="button primary" data-catalog-skill="{escape(sid, quote=True)}" href="{open_url}" rel="nofollow"><span data-language="vi">Mở Runbook &amp; Copy Prompt →</span><span data-language="en" hidden>Open Runbook &amp; Copy Prompt →</span></a>'
            f'<a class="text-link" href="../../skills/{quote(sid, safe="")}/SKILL.md"><span data-language="vi">Xem tệp SKILL.md gốc ↗</span><span data-language="en" hidden>View raw SKILL.md ↗</span></a></aside></div>'
            f'{faq_section_html}'
            f'{related_hubs_html}'
        )
        feedback = (
            f'<p><a class="text-link" data-feedback="{escape(sid)}" rel="nofollow" '
            f'href="https://github.com/{REPOSITORY}/issues/new?template=runbook.md&amp;title='
            f'{quote("[Runbook] " + sid)}&amp;body=skill_id%3A%20{quote(sid)}%0Atarget_agent%3A%20antigravity">'
            'Report a runbook issue or suggest an improvement ↗</a></p>'
        )
        body_html = body_html.replace('</aside>', feedback + '</aside>', 1)
        json_ld = [
            {
                "@context": "https://schema.org",
                "@type": "SoftwareSourceCode",
                "name": sid,
                "description": desc_seo,
                "url": PRIMARY_ORIGIN + route,
                "inLanguage": "en",
                "codeRepository": f"https://github.com/{REPOSITORY}/tree/main/{skill['path']}",
                "programmingLanguage": "Markdown",
                "author": {"@type": "Organization", "name": author},
                "license": lic,
            },
            {
                "@context": "https://schema.org",
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Vie Agentic Skill", "item": PRIMARY_ORIGIN},
                    {"@type": "ListItem", "position": 2, "name": "Topic Hubs", "item": f"{PRIMARY_ORIGIN}en/hub/"},
                    {"@type": "ListItem", "position": 3, "name": sid, "item": PRIMARY_ORIGIN + route},
                ],
            },
        ]
        if faq_schema:
            json_ld.append(faq_schema)
        sp = output / "skill" / sid / "index.html"
        sp.parent.mkdir(parents=True, exist_ok=True)
        sp.write_text(_seo_page_shell(
            depth=2, route=route, title_vi=title_vi, title_en=title_en,
            desc_vi=desc_seo, desc_en=desc_seo, og_path=og_path,
            json_ld_list=json_ld, body_html=body_html, total=total, versions=versions, analytics=analytics,
            lang="en", alt_lang_href=vi_library_url, alt_lang_nofollow=True,
        ), encoding="utf-8")

    # 4b. Generate Free Client-Side SKILL.md Validator pages (/tools/skill-validator/ & /en/tools/skill-validator/)
    tool_routes = []
    if "tools/skill-validator.js" in versions:
        val_hreflang = (
            f"{PRIMARY_ORIGIN}tools/skill-validator/",
            f"{PRIMARY_ORIGIN}en/tools/skill-validator/",
        )
        val_faqs = (
            (
                "Công cụ kiểm tra SKILL.md này có gửi nội dung của tôi lên máy chủ không?",
                "Không. Toàn bộ quá trình phân tích YAML frontmatter, ước tính token và tạo lệnh chạy hoàn toàn trên trình duyệt của bạn (client-side), không gửi dữ liệu về máy chủ hay công cụ phân tích nào.",
                "Does the SKILL.md Validator send my pasted file to any server?",
                "No. YAML frontmatter checks, token estimation, and 7-agent install command generation run 100% locally in your browser with zero server uploads or form telemetry.",
            ),
            (
                "Chuẩn SKILL.md yêu cầu những trường bắt buộc nào?",
                "Theo đặc tả mở agentskills.io, mỗi tệp SKILL.md cần khối YAML frontmatter nằm giữa hai dòng --- với tối thiểu hai trường bắt buộc: name (chữ thường dạng kebab-case) và description (mô tả rõ chức năng và thời điểm kích hoạt).",
                "Which fields are required in an agentskills.io SKILL.md file?",
                "Every SKILL.md requires a YAML frontmatter block wrapped in --- lines with two required fields: a lowercase kebab-case name and a clear description explaining what the skill does and when agents should trigger it.",
            ),
            (
                "Tại sao cần kiểm tra ngân sách token cho frontmatter và phần thân?",
                "AI coding agent áp dụng Progressive Disclosure: luôn nạp phần frontmatter (name + description) để quyết định kích hoạt và chỉ đọc toàn văn phần thân khi cần. Giữ frontmatter gọn (~dưới 180 token) và tách tài liệu lớn sang references/ giúp tiết kiệm ngữ cảnh.",
                "Why check frontmatter and body token budgets?",
                "Coding agents use Progressive Disclosure: frontmatter loads in every session while the body loads only on demand. Keeping frontmatter under ~180 tokens and moving bulky reference tables into references/ keeps context lean.",
            ),
        )
        for lang_code, cur_depth, cur_route, cur_out, alt_href in (
            ("vi", 2, "tools/skill-validator/", output / "tools/skill-validator/index.html", "../../en/tools/skill-validator/"),
            ("en", 3, "en/tools/skill-validator/", output / "en/tools/skill-validator/index.html", "../../../tools/skill-validator/"),
        ):
            root_rel = "../" * cur_depth
            home_link = f"{root_rel}?lang=en" if lang_code == "en" else root_rel
            hub_link = f"{root_rel}en/hub/" if lang_code == "en" else f"{root_rel}hub/"
            tool_routes.append(cur_route)
            val_faq_html = "".join(
                f'<details><summary><span data-language="vi">{escape(q_vi)}</span><span data-language="en" hidden>{escape(q_en)}</span></summary>'
                f'<p><span data-language="vi">{escape(a_vi)}</span><span data-language="en" hidden>{escape(a_en)}</span></p></details>'
                for q_vi, a_vi, q_en, a_en in val_faqs
            )
            val_body = (
                f'<nav class="guide-breadcrumb" aria-label="Breadcrumb"><a href="{home_link}" data-home>VAS</a><span>/</span>'
                f'<a href="{hub_link}" data-guide-link><span data-language="vi">Chuyên đề</span><span data-language="en" hidden>Topic Hubs</span></a><span>/</span>'
                f'<span><span data-language="vi">Kiểm tra SKILL.md</span><span data-language="en" hidden>SKILL.md Validator</span></span></nav>'
                '<section class="guide-heading">'
                '<p class="guide-eyebrow"><span data-language="vi">Công cụ miễn phí trên trình duyệt · Không gửi dữ liệu ra ngoài</span><span data-language="en" hidden>Free browser-only tool · Zero server uploads</span></p>'
                '<h1><span data-language="vi">Kiểm tra chuẩn SKILL.md &amp; Tạo lệnh cài 7 AI Agent</span><span data-language="en" hidden>SKILL.md Validator &amp; 7-Agent Command Generator</span></h1>'
                '<p class="guide-index-intro"><span data-language="vi">Dán tệp <code>SKILL.md</code> của bạn để kiểm tra tức thì chuẩn YAML frontmatter <code>agentskills.io</code>, ước tính số token Progressive Disclosure, rà lỗi đường dẫn/NPX và tạo sẵn lệnh cài cho Claude Code, Cursor, Codex, Antigravity, Windsurf, Cline và GitHub Copilot CLI.</span>'
                '<span data-language="en" hidden>Paste any <code>SKILL.md</code> file to validate <code>agentskills.io</code> YAML frontmatter, estimate Progressive Disclosure token budgets, catch hardcoded paths or NPX commands, and generate ready-to-run install paths for Claude Code, Cursor, Codex, Antigravity, Windsurf, Cline, and GitHub Copilot CLI.</span></p>'
                '</section>'
                '<article class="guide-prose">'
                '<div class="validator-actions">'
                '<button class="button" type="button" data-validator-sample="valid"><span data-language="vi">Mẫu đạt chuẩn</span><span data-language="en" hidden>Load valid sample</span></button>'
                '<button class="button" type="button" data-validator-sample="issues"><span data-language="vi">Mẫu có lỗi</span><span data-language="en" hidden>Load sample with issues</span></button>'
                '<button class="button" type="button" data-validator-sample="minimal"><span data-language="vi">Khung tối giản</span><span data-language="en" hidden>Load starter template</span></button>'
                '</div>'
                '<label for="skill-md-input"><strong><span data-language="vi">Nội dung tệp SKILL.md</span><span data-language="en" hidden>Paste SKILL.md contents</span></strong></label>'
                '<textarea id="skill-md-input" class="validator-input" spellcheck="false" aria-label="SKILL.md content"></textarea>'
                '<div id="validator-metrics" class="validator-metrics" aria-live="polite"></div>'
                '<h2><span data-language="vi">Kết quả kiểm tra chuẩn agentskills.io</span><span data-language="en" hidden>agentskills.io Spec &amp; Hygiene Checks</span></h2>'
                '<ul id="validator-results" class="validator-results" aria-live="polite"></ul>'
                '<h2><span data-language="vi">Thư mục &amp; lệnh cài đặt Zero-NPX cho 7 AI Agent</span><span data-language="en" hidden>Target Paths &amp; Zero-NPX Commands for 7 AI Agents</span></h2>'
                '<div class="validator-actions">'
                '<button id="validator-copy-all" class="button primary" type="button"><span data-language="vi">Sao chép cả 7 lệnh cài</span><span data-language="en" hidden>Copy all 7 install commands</span></button>'
                '<span id="validator-status" class="validator-status" role="status" aria-live="polite"></span>'
                '</div>'
                '<div class="guide-table-wrap"><table><thead><tr>'
                '<th><span data-language="vi">AI Coding Agent</span><span data-language="en" hidden>AI Coding Agent</span></th>'
                '<th><span data-language="vi">Đường dẫn tệp</span><span data-language="en" hidden>Target Path</span></th>'
                '<th><span data-language="vi">Lệnh cài VAS CLI</span><span data-language="en" hidden>VAS CLI Command</span></th>'
                '</tr></thead><tbody id="validator-agent-rows"></tbody></table></div>'
                '</article>'
                '<section class="guide-related"><h2><span data-language="vi">Câu hỏi thường gặp</span><span data-language="en" hidden>Frequently Asked Questions</span></h2>'
                f'<div class="guide-prose">{val_faq_html}</div></section>'
            )
            val_json = [
                {
                    "@context": "https://schema.org",
                    "@type": "WebApplication",
                    "name": "SKILL.md Validator & 7-Agent Command Generator" if lang_code == "en" else "Công cụ kiểm tra SKILL.md & Tạo lệnh 7 AI Agent",
                    "description": (
                        "Free browser-based validator for agentskills.io SKILL.md frontmatter, Progressive Disclosure token budgets, and zero-NPX install commands for 7 AI coding agents."
                        if lang_code == "en"
                        else "Công cụ trực tuyến miễn phí kiểm tra chuẩn YAML frontmatter SKILL.md (agentskills.io), ước tính token và tạo lệnh cài không cần NPX cho 7 AI coding agent."
                    ),
                    "url": PRIMARY_ORIGIN + cur_route,
                    "applicationCategory": "DeveloperApplication",
                    "operatingSystem": "Any",
                    "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
                    "inLanguage": "en" if lang_code == "en" else "vi-VN",
                },
                {
                    "@context": "https://schema.org",
                    "@type": "FAQPage",
                    "mainEntity": [
                        {
                            "@type": "Question",
                            "name": q_en if lang_code == "en" else q_vi,
                            "acceptedAnswer": {"@type": "Answer", "text": a_en if lang_code == "en" else a_vi},
                        }
                        for q_vi, a_vi, q_en, a_en in val_faqs
                    ],
                },
                {
                    "@context": "https://schema.org",
                    "@type": "BreadcrumbList",
                    "itemListElement": [
                        {"@type": "ListItem", "position": 1, "name": "Vie Agentic Skill", "item": PRIMARY_ORIGIN},
                        {"@type": "ListItem", "position": 2, "name": "SKILL.md Validator" if lang_code == "en" else "Kiểm tra SKILL.md", "item": PRIMARY_ORIGIN + cur_route},
                    ],
                },
            ]
            cur_out.parent.mkdir(parents=True, exist_ok=True)
            cur_out.write_text(_seo_page_shell(
                depth=cur_depth, route=cur_route,
                title_vi="Kiểm tra SKILL.md Online & Tạo Lệnh 7 AI Agent — VAS",
                title_en="SKILL.md Validator & 7-Agent Command Generator — VAS",
                desc_vi="Kiểm tra chuẩn YAML frontmatter agentskills.io, ước tính token Progressive Disclosure và tạo lệnh cài Zero-NPX cho Claude Code, Cursor, Codex, Antigravity.",
                desc_en="Free browser SKILL.md validator: check agentskills.io YAML frontmatter, estimate token budgets, and generate zero-NPX install commands for 7 AI agents.",
                og_path=default_og, json_ld_list=val_json, body_html=val_body,
                total=total, versions=versions, analytics=analytics, lang=lang_code,
                hreflang_pair=val_hreflang, alt_lang_href=alt_href,
                extra_scripts=("tools/skill-validator.js",),
            ), encoding="utf-8")

    # 5. Generate _site/llms.txt for AEO / GEO (AI Search citation)
    llms_lines = [
        "# Vie Agentic Skill (VAS)",
        "",
        f"> Open-source catalog of {total:,} modular AI Agent Skills (`SKILL.md`) for Claude Code, Cursor, OpenAI Codex, Google Antigravity, Windsurf, Cline, and GitHub Copilot CLI. Zero NPX; managed via Python 3 CLI (`./vas`) or no-clone SHA-256 verified Copy Agent Prompt.",
        "",
        f"- Primary Website: {PRIMARY_ORIGIN}",
        f"- GitHub Repository: https://github.com/{REPOSITORY}",
        f"- Sitemap: {PRIMARY_ORIGIN}sitemap.xml",
        f"- Topic & Agent Hubs (EN): {PRIMARY_ORIGIN}en/hub/",
        f"- Topic & Agent Hubs (VI): {PRIMARY_ORIGIN}hub/",
        f"- Practical Guides (EN): {PRIMARY_ORIGIN}en/blog/",
        f"- Practical Guides (VI): {PRIMARY_ORIGIN}blog/",
        f"- Free SKILL.md Validator (EN): {PRIMARY_ORIGIN}en/tools/skill-validator/",
        f"- Free SKILL.md Validator (VI): {PRIMARY_ORIGIN}tools/skill-validator/",
        "",
        "## Topic & Agent Hubs (English)",
        "",
    ]
    for hub in SEO_HUBS:
        en_slug = hub.get("en_slug", hub["slug"])
        if f"en/hub/{en_slug}/" in en_hub_routes:
            llms_lines.append(f"- [{hub['h1_en']}]({PRIMARY_ORIGIN}en/hub/{en_slug}/): {hub['desc_en']}")
    llms_lines.extend(["", "## Flagship Skills", ""])
    for sid in flagship_ids[:50]:
        llms_lines.append(f"- [{sid}]({PRIMARY_ORIGIN}skill/{sid}/): {_clip(by_id[sid].get('description', ''), 140)}")
    llms_lines.extend(["", "## Practical Guides (English)", ""])
    for slug, info in sorted(blog_meta.items()):
        llms_lines.append(f"- [{info['title_en']}]({PRIMARY_ORIGIN}en/blog/{slug}/)")
    trust_routes = trust.publish(output, scans, total, versions, analytics, _seo_page_shell, flagship_set=flagship_set)
    tool_routes.extend(trust_routes)
    pack_routes = generate_packs(output, by_id, total, versions, analytics, _seo_page_shell,
                                flagship_set=flagship_set, scans=scans)
    tool_routes.extend(pack_routes)
    remix_routes = generate_remix(output, by_id, total, versions, analytics, _seo_page_shell, scans=scans)
    tool_routes.extend(remix_routes)
    arena_routes = generate_arena(root, output, total, versions, analytics, _seo_page_shell)
    tool_routes.extend(arena_routes)
    template_routes = generate_templates(root, output, by_id, total, versions, analytics, _seo_page_shell,
                                         flagship_set=flagship_set, scans=scans)
    tool_routes.extend(template_routes)
    if template_routes:
        llms_lines.extend([
            "", "## Landing Page Templates (Self-Hosted Live Demos)",
            f"- [36 Templates (EN)]({PRIMARY_ORIGIN}en/templates/)",
            f"- [36 Templates (VI)]({PRIMARY_ORIGIN}templates/)",
        ])
    if trust_routes:
        llms_lines.extend(["", "## VAS Trust", *(
            f"- [{route}]({PRIMARY_ORIGIN}{route})" for route in trust_routes if route.startswith("en/")
        ), f"- [Trust summary JSON]({PRIMARY_ORIGIN}api/trust.json) — static SkillSpector risk scores and coverage."])
    if arena_routes:
        llms_lines.extend(["", "## VAS Arena", *(
            f"- [{route}]({PRIMARY_ORIGIN}{route})" for route in arena_routes if route.startswith("en/")
        )])
    if remix_routes:
        llms_lines.extend(["", "## Remix", *(
            f"- [{route}]({PRIMARY_ORIGIN}{route})" for route in remix_routes if route.startswith("en/")
        )])
    llms_lines.extend(["", "## Starter packs", *(
        f"- [{route}]({PRIMARY_ORIGIN}{route})" for route in pack_routes if route.startswith("en/")
    )])
    publish_registry(output, index_list, manifests)
    llms_lines.extend(["", "## Machine-readable registry",
        f"- [Categories]({PRIMARY_ORIGIN}api/categories.json) — follow each url relative to the site origin.",
        f"- [Security skills]({PRIMARY_ORIGIN}api/categories/security.json) — id, name, description, tags and manifest.",
        "- Fetch the selected manifest. Check availability, pinned revision, file sizes and SHA-256 before installing.",
    ])
    (output / "llms.txt").write_text("\n".join(llms_lines) + "\n", encoding="utf-8")
    write_sitemap(output, blog_meta, en_blog_routes, hub_routes, en_hub_routes, skill_routes, tool_routes)

    return hub_routes, skill_routes


def build(root=ROOT, revision=None, report=False):
    budget = load_size_budget(root)
    analytics = web_analytics_snippet(root)
    output = root / "_site"
    sources = (root / "docs", root / "skills")
    for source in sources:
        if source.is_symlink():
            raise ValueError(f"Website sources must not contain symlinks: {source}")
        for path in source.rglob("*"):
            if path.is_symlink():
                raise ValueError(f"Website sources must not contain symlinks: {path}")
    manifests = installation_manifests(root, revision)
    html = (root / "docs/index.html").read_text()
    if html.count('data-skill-base=".."') != 1:
        raise ValueError("Missing or ambiguous local skill-root marker")
    html = html.replace('data-skill-base=".."', 'data-skill-base="."')
    html = render_catalog_counts(html, len(manifests))
    if (root / "data/trust.json").is_file():
        html = html.replace('<nav class="guide-highlights" aria-label="VAS">',
                            '<nav class="guide-highlights" aria-label="VAS"><a class="text-link" data-trust-link href="./trust/">VAS Trust ↗</a>')
    # Static links for crawlers and readers without JS. Local docs have no /en tree.
    html = html.replace('href="./blog/thiet-ke-ui-voi-ai-10-repo-github/" data-i18n="highlights.design"',
                        'href="./en/blog/thiet-ke-ui-voi-ai-10-repo-github/" data-i18n="highlights.design"')
    html = html.replace('href="./blog/phuong-phap-socratic-cho-ai-agent-gia-su-hoc-tap/" data-i18n="highlights.study"',
                        'href="./en/blog/phuong-phap-socratic-cho-ai-agent-gia-su-hoc-tap/" data-i18n="highlights.study"')
    if (root / "docs/packs.json").is_file():
        html = html.replace('<nav class="guide-highlights" aria-label="VAS">',
                            '<nav class="guide-highlights" aria-label="VAS"><a class="text-link" href="./packs/" data-pack-link>Starter packs</a>')
    if (root / "docs/remix.js").is_file():
        html = html.replace('href="/remix/', 'href="./remix/')
        html = html.replace('<nav class="guide-highlights" aria-label="VAS">',
                            '<nav class="guide-highlights" aria-label="VAS"><a class="text-link" href="./remix/" data-remix-link>VAS Remix ↗</a>')
    if (root / "docs/arena.js").is_file():
        html = html.replace('href="/arena/', 'href="./arena/')
        html = html.replace('<nav class="guide-highlights" aria-label="VAS">',
                            '<nav class="guide-highlights" aria-label="VAS"><a class="text-link" href="./arena/" data-arena-link>VAS Arena ↗</a>')
    documents = ("README.md", "README_EN.md", "CATALOG.md", "LICENSE")
    for name in documents:
        html = html.replace(f'href="../{name}"', f'href="./{name}"')
    for asset in sorted((root / "docs").iterdir()):
        if asset.suffix not in (".css", ".js") or not asset.is_file():
            continue
        attribute = "href" if asset.suffix == ".css" else "src"
        version = sha256(asset.read_bytes()).hexdigest()[:12]
        for prefix in ("", "./"):
            html = html.replace(
                f'{attribute}="{prefix}{asset.name}"',
                f'{attribute}="{prefix}{asset.name}?v={version}"',
            )
    if output.is_symlink():
        raise ValueError(f"Refusing to replace a symlink: {output}")
    if output.exists():
        shutil.rmtree(output)
    shutil.copytree(root / "docs", output, ignore=shutil.ignore_patterns("plans"))
    publish_catalog_data(output)
    studio = output / "studio/index.html"
    if studio.is_file():
        page = studio.read_text(encoding="utf-8")
        for relative in ("../catalog.css", "../workflow-format.js", "./studio.css", "./verification.js", "./store.js", "./studio.js"):
            asset = (studio.parent / relative).resolve()
            version = sha256(asset.read_bytes()).hexdigest()[:12]
            page = page.replace(f'"{relative}"', f'"{relative}?v={version}"')
        studio.write_text(page, encoding="utf-8")
    remote = publish_skills(root, output, manifests)
    if remote:
        html = html.replace('data-skill-base="."', 'data-skill-base="." data-media-map="./media-links.json"')
    for name in documents:
        shutil.copy2(root / name, output / name)
    (output / "index.html").write_text(inject_web_analytics(html, analytics))
    # Static guides share catalog and media assets; version them so CDN/browser caches refresh on edits.
    for page in (output / "blog").rglob("*.html"):
        def version_guide_asset(match):
            value = match.group(2)
            if re.match(r"^[a-zA-Z][\w+.-]*:|^//", value):
                return match.group(0)
            asset = (page.parent / value).resolve()
            if not asset.is_relative_to(output.resolve()) or not asset.is_file():
                raise ValueError(f"Missing or invalid guide asset: {page}: {value}")
            version = sha256(asset.read_bytes()).hexdigest()[:12]
            return f'{match.group(1)}="{value}?v={version}"'
        source = render_catalog_counts(page.read_text(), len(manifests))
        source = re.sub(
            r'(href|src)="([^"?#]+\.(?:css|js|png|jpe?g|webp|svg|ico))"',
            version_guide_asset,
            source,
            flags=re.IGNORECASE,
        )
        if page.parent != (output / "blog") and page.name == "index.html":
            tm = re.search(r"<title>(.*?)</title>", source, re.S)
            page_title = re.sub(r"\s+—\s+VAS$", "", tm.group(1).strip()) if tm else page.parent.name
            source = _inject_blog_breadcrumb(source, page.parent.name, page_title)
        page.write_text(inject_web_analytics(source, analytics))

    if len(manifests) >= 20:
        generate_seo_pages(root, output, manifests, analytics)

    for skill_id, manifest in manifests.items():
        destination = output / "install-manifests" / f"{skill_id}.json"
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(json.dumps(manifest, ensure_ascii=False, separators=(",", ":")) + "\n")
    (output / ".nojekyll").touch()
    enforce_size_budget(output, budget, report=report)
    return output


if __name__ == "__main__":
    try:
        print(f"Vercel artifact: {build(report=True)}")
    except ValueError as error:
        raise SystemExit(str(error))
