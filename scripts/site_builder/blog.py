from datetime import datetime
from datetime import timezone
from email.utils import format_datetime
from html import escape
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote
import json
import re
import struct

from .config import (
    PRIMARY_ORIGIN,
)


def _rss_links_html(lang="vi"):
    vi_link = (
        '<link rel="alternate" type="application/rss+xml" '
        'title="Vie Agentic Skill Blog (Tiếng Việt)" '
        f'href="{PRIMARY_ORIGIN}feed.xml">'
    )
    en_link = (
        '<link rel="alternate" type="application/rss+xml" '
        'title="Vie Agentic Skill Blog (English)" '
        f'href="{PRIMARY_ORIGIN}en/feed.xml">'
    )
    return f"{en_link}\n{vi_link}" if lang == "en" else f"{vi_link}\n{en_link}"


def _image_dimensions_and_mime(path):
    suffix = path.suffix.lower()
    if suffix == ".png":
        mime = "image/png"
    elif suffix in (".jpg", ".jpeg"):
        mime = "image/jpeg"
    else:
        return None, 1200, 675
    try:
        data = path.read_bytes()
    except OSError:
        return mime, 1200, 675
    if mime == "image/png" and len(data) >= 24 and data[:8] == b"\x89PNG\r\n\x1a\n":
        w, h = struct.unpack(">II", data[16:24])
        if w > 0 and h > 0:
            return mime, w, h
    elif mime == "image/jpeg" and len(data) >= 4 and data[:2] == b"\xff\xd8":
        i = 2
        while i + 4 <= len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            while i < len(data) and data[i] == 0xFF:
                i += 1
            if i >= len(data):
                break
            marker = data[i]
            i += 1
            if marker in (0xD8, 0xD9) or (0xD0 <= marker <= 0xD7):
                continue
            if i + 2 > len(data):
                break
            seg_len = struct.unpack(">H", data[i : i + 2])[0]
            if seg_len < 2 or i + seg_len > len(data):
                break
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                if seg_len >= 7:
                    h, w = struct.unpack(">HH", data[i + 3 : i + 7])
                    if w > 0 and h > 0:
                        return mime, w, h
                break
            i += seg_len
    return mime, 1200, 675


def _blog_index_metadata(output):
    """Collect blog metadata (titles, descriptions, dates, author, image) from built blog pages."""
    entries = {}
    blog_root = output / "blog"
    if not blog_root.is_dir():
        return entries
    today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    for page in sorted(blog_root.glob("*/index.html")):
        slug = page.parent.name
        txt = page.read_text(encoding="utf-8", errors="ignore")

        tm = re.search(r"<title>(.*?)</title>", txt, re.S | re.I)
        raw_title = unescape(tm.group(1)).strip() if tm else slug
        title = re.sub(r"\s+—\s+VAS$", "", raw_title)

        title_en = title
        ptm = re.search(r"data-page-titles='([^']+)'", txt) or re.search(r'data-page-titles="([^"]+)"', txt)
        if ptm:
            try:
                parsed_t = json.loads(unescape(ptm.group(1)))
                if isinstance(parsed_t, dict) and parsed_t.get("en"):
                    title_en = re.sub(r"\s+—\s+VAS$", "", unescape(str(parsed_t["en"])).strip())
            except json.JSONDecodeError:
                pass

        blog_posting = {}
        for ld_match in re.finditer(r'<script\s+type="application/ld\+json"[^>]*>(.*?)</script>', txt, re.S | re.I):
            try:
                obj = json.loads(ld_match.group(1))
            except json.JSONDecodeError:
                continue
            if isinstance(obj, dict) and obj.get("@type") == "BlogPosting":
                blog_posting = obj
                break

        dm_meta = (
            re.search(r'<meta\b[^>]*\bname=["\']description["\'][^>]*\bcontent=["\']([^"\']*)["\']', txt, re.I)
            or re.search(r'<meta\b[^>]*\bcontent=["\']([^"\']*)["\'][^>]*\bname=["\']description["\']', txt, re.I)
        )
        desc_vi = unescape(dm_meta.group(1)).strip() if dm_meta else ""
        if not desc_vi and blog_posting.get("description"):
            desc_vi = unescape(str(blog_posting["description"])).strip()

        desc_en = desc_vi
        pdm = re.search(r"data-page-descriptions='([^']+)'", txt) or re.search(r'data-page-descriptions="([^"]+)"', txt)
        if pdm:
            try:
                parsed_d = json.loads(unescape(pdm.group(1)))
                if isinstance(parsed_d, dict) and parsed_d.get("en"):
                    desc_en = unescape(str(parsed_d["en"])).strip()
            except json.JSONDecodeError:
                pass

        ogm = (
            re.search(r'<meta\b[^>]*\bproperty=["\']og:image["\'][^>]*\bcontent=["\']([^"\']*)["\']', txt, re.I)
            or re.search(r'<meta\b[^>]*\bcontent=["\']([^"\']*)["\'][^>]*\bproperty=["\']og:image["\']', txt, re.I)
        )
        og_image = unescape(ogm.group(1)).strip() if ogm else ""
        if not og_image and isinstance(blog_posting.get("image"), str):
            og_image = unescape(blog_posting["image"]).strip()

        raw_pub = str(blog_posting.get("datePublished") or "").strip()
        raw_mod = str(blog_posting.get("dateModified") or "").strip()
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", raw_pub):
            raw_pub = ""
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", raw_mod):
            raw_mod = ""
        date_published = raw_pub or raw_mod or today_str
        date_modified = raw_mod or raw_pub or today_str
        lastmod = raw_mod or raw_pub or None

        author_obj = blog_posting.get("author")
        author_name = ""
        if isinstance(author_obj, dict):
            author_name = unescape(str(author_obj.get("name") or "")).strip()
        elif isinstance(author_obj, str):
            author_name = unescape(author_obj).strip()
        if not author_name:
            author_name = "Huy Tran"

        entries[slug] = {
            "slug": slug,
            "title": title,
            "title_en": title_en,
            "desc_vi": desc_vi,
            "desc_en": desc_en,
            "date_published": date_published,
            "date_modified": date_modified,
            "lastmod": lastmod,
            "og_image": og_image,
            "author_name": author_name,
        }
    return entries


def _xml_clean(value):
    return re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", value or "")


def _rfc822_utc(date_str, fallback_date):
    candidate = (date_str or "").strip()
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", candidate):
        candidate = fallback_date
    y, m, d = (int(part) for part in candidate.split("-"))
    return format_datetime(datetime(y, m, d, 0, 0, 0, tzinfo=timezone.utc), usegmt=False)


def generate_rss_feeds(output, blog_meta, today=None):
    """Generate UTF-8 RSS 2.0 feeds at /feed.xml (VI) and /en/feed.xml (EN)."""
    output = Path(output)
    today_str = today or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    sorted_items = sorted(
        blog_meta.items(),
        key=lambda item: (
            item[1].get("date_published") or today_str,
            item[1].get("date_modified") or item[1].get("date_published") or today_str,
            item[0],
        ),
        reverse=True,
    )

    feeds = (
        {
            "lang": "vi",
            "dest": output / "feed.xml",
            "self_url": f"{PRIMARY_ORIGIN}feed.xml",
            "channel_link": f"{PRIMARY_ORIGIN}blog/",
            "channel_title": "Vie Agentic Skill — Blog & Hướng dẫn AI Agent",
            "channel_desc": "Hướng dẫn thực hành, kiến trúc và đánh giá AI Agent Skills từ Vie Agentic Skill (VAS).",
            "items": sorted_items,
        },
        {
            "lang": "en",
            "dest": output / "en" / "feed.xml",
            "self_url": f"{PRIMARY_ORIGIN}en/feed.xml",
            "channel_link": f"{PRIMARY_ORIGIN}en/blog/",
            "channel_title": "Vie Agentic Skill — AI Agent Guides & Blog",
            "channel_desc": "Practical guides, architectures, and benchmarks for AI Agent Skills from Vie Agentic Skill (VAS).",
            "items": [
                (slug, info)
                for slug, info in sorted_items
                if (output / "en" / "blog" / slug / "index.html").is_file()
            ],
        },
    )

    resolved_output = output.resolve()
    for spec in feeds:
        items = spec["items"]
        last_build = _rfc822_utc(items[0][1].get("date_published") if items else today_str, today_str)
        lines = [
            '<?xml version="1.0" encoding="UTF-8"?>',
            '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:media="http://search.yahoo.com/mrss/">',
            "  <channel>",
            f"    <title>{escape(_xml_clean(spec['channel_title']), quote=False)}</title>",
            f"    <link>{escape(spec['channel_link'], quote=False)}</link>",
            f"    <description>{escape(_xml_clean(spec['channel_desc']), quote=False)}</description>",
            f"    <language>{spec['lang']}</language>",
            f'    <atom:link href="{escape(spec["self_url"], quote=True)}" rel="self" type="application/rss+xml"/>',
            f"    <lastBuildDate>{last_build}</lastBuildDate>",
        ]
        for slug, info in items:
            is_en = spec["lang"] == "en"
            item_link = f"{PRIMARY_ORIGIN}{'en/' if is_en else ''}blog/{slug}/"
            item_title = (info.get("title_en") if is_en else info.get("title")) or info.get("title") or slug
            item_desc = (info.get("desc_en") if is_en else info.get("desc_vi")) or info.get("desc_vi") or item_title
            pub_date = _rfc822_utc(info.get("date_published"), today_str)
            creator = info.get("author_name") or "Huy Tran"
            lines.extend([
                "    <item>",
                f"      <title>{escape(_xml_clean(item_title), quote=False)}</title>",
                f"      <link>{escape(item_link, quote=False)}</link>",
                f'      <guid isPermaLink="true">{escape(item_link, quote=False)}</guid>',
                f"      <pubDate>{pub_date}</pubDate>",
                f"      <description>{escape(_xml_clean(item_desc), quote=False)}</description>",
                f"      <dc:creator>{escape(_xml_clean(creator), quote=False)}</dc:creator>",
            ])
            og_image = (info.get("og_image") or "").strip()
            if og_image.startswith(PRIMARY_ORIGIN):
                rel = og_image[len(PRIMARY_ORIGIN):].lstrip("/")
                if rel:
                    asset_path = (output / rel).resolve()
                    if asset_path.is_relative_to(resolved_output) and asset_path.is_file():
                        mime, width, height = _image_dimensions_and_mime(asset_path)
                        if mime:
                            img_url = escape(og_image, quote=True)
                            lines.append(
                                f'      <media:content url="{img_url}" medium="image" width="{width}" height="{height}"/>'
                            )
                            lines.append(
                                f'      <enclosure url="{img_url}" length="{asset_path.stat().st_size}" type="{mime}"/>'
                            )
            lines.append("    </item>")
        lines.extend(["  </channel>", "</rss>", ""])
        spec["dest"].parent.mkdir(parents=True, exist_ok=True)
        spec["dest"].write_text("\n".join(lines), encoding="utf-8")


def _inject_blog_breadcrumb(source, slug, title):
    if '"BreadcrumbList"' in source or len(re.findall(r"</head\s*>", source, flags=re.I)) != 1:
        return source
    schema = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Vie Agentic Skill", "item": PRIMARY_ORIGIN},
            {"@type": "ListItem", "position": 2, "name": "Blog / Hướng dẫn", "item": f"{PRIMARY_ORIGIN}blog/"},
            {"@type": "ListItem", "position": 3, "name": title, "item": f"{PRIMARY_ORIGIN}blog/{slug}/"},
        ],
    }
    tag = f'<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>'
    return re.sub(r"</head\s*>", lambda m: tag + "\n" + m.group(0), source, count=1, flags=re.I)


def _inject_hreflang(source, vi_url, en_url):
    if 'hreflang="en"' in source:
        return source
    links = (
        f'\n<link rel="alternate" hreflang="vi" href="{vi_url}">'
        f'\n<link rel="alternate" hreflang="en" href="{en_url}">'
        f'\n<link rel="alternate" hreflang="x-default" href="{vi_url}">'
    )
    return re.sub(
        r'(<link\s+rel="canonical"\s+href="[^"]+">)',
        lambda m: m.group(1) + links,
        source,
        count=1,
        flags=re.I,
    )


def _inject_blog_static_skill_links(source, flagship_set, root_rel, lang="vi"):
    """Inject clean, query-free /skill/<slug>/ links into built blog pages for top flagship skills."""
    if not flagship_set or f'href="{root_rel}skill/' in source:
        return source
    found = []
    seen = set()
    for m in re.finditer(r'data-catalog-skill="([^"]+)"', source):
        sid = m.group(1).strip()
        if sid in flagship_set and sid not in seen:
            found.append(sid)
            seen.add(sid)
    if not found:
        return source
    vi_attr = 'data-language="vi" hidden' if lang == "en" else 'data-language="vi"'
    en_attr = 'data-language="en"' if lang == "en" else 'data-language="en" hidden'
    out = source
    # 1. Add clean static /skill/<sid>/ link inside .guide-companion for its primary skill
    comp_match = re.search(r'<aside\s+class="guide-companion"[^>]*>.*?</aside>', out, flags=re.S)
    if comp_match:
        comp_block = comp_match.group(0)
        comp_sid_m = re.search(r'data-catalog-skill="([^"]+)"', comp_block)
        if comp_sid_m and comp_sid_m.group(1) in flagship_set:
            csid = comp_sid_m.group(1)
            clean_link = (
                f'\n      <a class="text-link" href="{root_rel}skill/{quote(csid, safe="")}/">'
                f'<span {vi_attr}>Trang tĩnh skill: {escape(csid)} ↗</span>'
                f'<span {en_attr}>Static skill page: {escape(csid)} ↗</span></a>'
            )
            out = out[:comp_match.end() - len("</aside>")] + clean_link + "\n    </aside>" + out[comp_match.end():]
    # 2. If article references 2+ flagship skills, add a compact clean /skill/ reference section before </main>
    if len(found) >= 2:
        pills = "".join(
            f'<a href="{root_rel}skill/{quote(sid, safe="")}/">'
            f'<span {vi_attr}>Skill {escape(sid)} →</span>'
            f'<span {en_attr}>{escape(sid)} skill page →</span></a>'
            for sid in found[:6]
        )
        section = (
            '\n  <section class="guide-related" aria-label="Skill tĩnh liên quan">'
            f'<h2><span {vi_attr}>Trang skill tĩnh được nhắc trong bài</span>'
            f'<span {en_attr}>Static skill pages referenced in this guide</span></h2>'
            f'<div class="guide-related-links">{pills}</div></section>\n'
        )
        out = out.replace("</main>", section + "</main>", 1)
    return out


VOID_HTML_TAGS = frozenset({
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
})


class _SingleLanguagePruner(HTMLParser):
    """Strip elements belonging to the inactive language while preserving all other markup verbatim."""

    def __init__(self, keep_lang):
        super().__init__(convert_charrefs=False)
        self.keep_lang = keep_lang
        self.drop_lang = "en" if keep_lang == "vi" else "vi"
        self.skip_depth = 0
        self.parts = []
        self.open_case = []

    def _strip_hidden(self, raw_tag):
        return re.sub(
            r'\s+hidden(?:\s*=\s*(?:"[^"]*"|\'[^\']*\'|[^\s>]+))?(?=[\s/>])',
            "",
            raw_tag,
            flags=re.I,
        )

    def handle_starttag(self, tag, attrs):
        raw = self.get_starttag_text() or f"<{tag}>"
        is_void = tag in VOID_HTML_TAGS
        if self.skip_depth > 0:
            if not is_void:
                self.skip_depth += 1
            return
        attr_map = dict(attrs)
        if attr_map.get("data-language") == self.drop_lang:
            if not is_void:
                self.skip_depth = 1
            return
        if attr_map.get("data-language") == self.keep_lang and any(k == "hidden" for k, _ in attrs):
            raw = self._strip_hidden(raw)
        if not is_void:
            m = re.match(r"<\s*([^\s/>]+)", raw)
            self.open_case.append((tag, m.group(1) if m else tag))
        self.parts.append(raw)

    def handle_startendtag(self, tag, attrs):
        if self.skip_depth > 0:
            return
        attr_map = dict(attrs)
        if attr_map.get("data-language") == self.drop_lang:
            return
        raw = self.get_starttag_text() or f"<{tag}/>"
        if attr_map.get("data-language") == self.keep_lang and any(k == "hidden" for k, _ in attrs):
            raw = self._strip_hidden(raw)
        self.parts.append(raw)

    def handle_endtag(self, tag):
        if self.skip_depth > 0:
            if tag not in VOID_HTML_TAGS:
                self.skip_depth -= 1
            return
        out_name = tag
        for idx in range(len(self.open_case) - 1, -1, -1):
            if self.open_case[idx][0] == tag:
                out_name = self.open_case.pop(idx)[1]
                break
        self.parts.append(f"</{out_name}>")

    def handle_data(self, data):
        if self.skip_depth == 0:
            self.parts.append(data)

    def handle_entityref(self, name):
        if self.skip_depth == 0:
            self.parts.append(f"&{name};")

    def handle_charref(self, name):
        if self.skip_depth == 0:
            self.parts.append(f"&#{name};")

    def handle_comment(self, data):
        if self.skip_depth == 0:
            self.parts.append(f"<!--{data}-->")

    def handle_decl(self, decl):
        if self.skip_depth == 0:
            self.parts.append(f"<!{decl}>")

    def handle_pi(self, data):
        if self.skip_depth == 0:
            self.parts.append(f"<?{data}>")


def _add_nofollow_to_param_skill_links(html_text):
    """Mark parameterized ?skill=... interactive app links as rel=nofollow so Googlebot focuses crawl budget on clean /skill/ pages."""
    def _patch(match):
        tag = match.group(0)
        if "?" not in tag:
            return tag
        if re.search(r'\brel="[^"]*"', tag):
            if "nofollow" in re.search(r'\brel="([^"]*)"', tag).group(1).split():
                return tag
            return re.sub(r'\brel="([^"]*)"', r'rel="\1 nofollow"', tag, count=1)
        return tag[:-1] + ' rel="nofollow">'
    return re.sub(r'<a\b[^>]*\bdata-catalog-skill="[^"]*"[^>]*>', _patch, html_text)


def _localize_single_language_html(html_text, keep_lang, alt_href, alt_nofollow=False):
    """Produce pure single-language HTML and convert #blog-language into a real VI <-> EN link."""
    pruner = _SingleLanguagePruner(keep_lang)
    pruner.feed(html_text)
    pruner.close()
    if pruner.skip_depth != 0:
        raise ValueError(f"Unbalanced data-language markup while building {keep_lang} page (skip_depth={pruner.skip_depth})")
    out = "".join(pruner.parts)
    out = re.sub(
        r'(<main\s+id="guide-main")(?![^>]*\bdata-single-lang=)',
        rf'\1 data-single-lang="{keep_lang}"',
        out,
        count=1,
    )
    if alt_href:
        rel_attr = ' rel="nofollow"' if alt_nofollow else f' hreflang="{"vi" if keep_lang == "en" else "en"}"'
        if keep_lang == "en":
            anchor = (
                f'<a id="blog-language" class="icon-button" href="{escape(alt_href, quote=True)}"'
                f'{rel_attr} lang="vi" aria-label="Chuyển sang tiếng Việt">VI</a>'
            )
        else:
            anchor = (
                f'<a id="blog-language" class="icon-button" href="{escape(alt_href, quote=True)}"'
                f'{rel_attr} lang="en" aria-label="Switch to English">EN</a>'
            )
        out = re.sub(
            r'<button\s+id="blog-language"[^>]*>.*?</button>',
            lambda _: anchor,
            out,
            count=1,
            flags=re.S,
        )
    return _add_nofollow_to_param_skill_links(out)


def _flip_html_language_to_en(html_text):
    html_text = re.sub(r'data-language="vi"(?!\s+hidden\b)', 'data-language="vi" hidden', html_text)
    html_text = re.sub(r'data-language="en"\s+hidden\b', 'data-language="en"', html_text)
    html_text = html_text.replace(
        'aria-label="Switch to English" lang="en">EN</button>',
        'aria-label="Chuyển sang tiếng Việt" lang="vi">VI</button>',
    )
    return html_text


def _build_english_blog_html(source, slug):
    tm = re.search(r"data-page-titles='([^']+)'", source) or re.search(r'data-page-titles="([^"]+)"', source)
    dm = re.search(r"data-page-descriptions='([^']+)'", source) or re.search(r'data-page-descriptions="([^"]+)"', source)
    if not tm or not dm:
        return None
    titles = json.loads(unescape(tm.group(1)))
    descs = json.loads(unescape(dm.group(1)))
    en_title = (titles.get("en") or "").strip()
    en_desc = (descs.get("en") or "").strip()
    if not en_title or not en_desc:
        return None
    en_title_short = re.sub(r"\s+—\s+VAS$", "", en_title)
    vi_url = PRIMARY_ORIGIN + ("blog/" if slug is None else f"blog/{slug}/")
    en_url = PRIMARY_ORIGIN + ("en/blog/" if slug is None else f"en/blog/{slug}/")

    out = re.sub(r'<html\s+lang="vi"', '<html lang="en"', source, count=1, flags=re.I)
    out = re.sub(r'<main\s+id="guide-main"', '<main id="guide-main" data-default-lang="en"', out, count=1)
    out = re.sub(r"<title>.*?</title>", lambda _: f"<title>{escape(en_title)}</title>", out, count=1, flags=re.S)
    out = re.sub(
        r'<meta\s+name="description"\s+content="[^"]*">',
        lambda _: f'<meta name="description" content="{escape(en_desc, quote=True)}">',
        out,
        count=1,
    )
    out = re.sub(
        r'<link\s+rel="canonical"\s+href="[^"]*">',
        lambda _: f'<link rel="canonical" href="{en_url}">',
        out,
        count=1,
    )
    out = _inject_hreflang(out, vi_url, en_url)
    out, robots_count = re.subn(
        r'<meta\s+name="robots"\s+content="[^"]*">',
        '<meta name="robots" content="index, follow, max-image-preview:large">',
        out,
        count=1,
        flags=re.I,
    )
    if robots_count == 0:
        out = re.sub(
            r'(<link\s+rel="canonical"\s+href="[^"]*">)',
            lambda m: '<meta name="robots" content="index, follow, max-image-preview:large">\n' + m.group(1),
            out,
            count=1,
            flags=re.I,
        )
    out = re.sub(r'<link\b[^>]*\btype="application/rss\+xml"[^>]*>\s*', "", out, flags=re.I)
    en_rss = _rss_links_html("en")
    if re.search(r'<link\s+rel="alternate"\s+hreflang="x-default"[^>]*>', out, flags=re.I):
        out = re.sub(
            r'(<link\s+rel="alternate"\s+hreflang="x-default"[^>]*>)',
            lambda m: m.group(1) + "\n" + en_rss,
            out,
            count=1,
            flags=re.I,
        )
    else:
        out = re.sub(
            r'(<link\s+rel="canonical"\s+href="[^"]*">)',
            lambda m: m.group(1) + "\n" + en_rss,
            out,
            count=1,
            flags=re.I,
        )
    for attr_name, attr_val, new_val in (
        ("property", "og:title", en_title_short),
        ("property", "og:description", en_desc),
        ("property", "og:url", en_url),
        ("name", "twitter:title", en_title_short),
        ("name", "twitter:description", en_desc),
    ):
        out = re.sub(
            rf'<meta\s+{attr_name}="{attr_val}"\s+content="[^"]*">',
            lambda _, an=attr_name, av=attr_val, nv=new_val: f'<meta {an}="{av}" content="{escape(nv, quote=True)}">',
            out,
            count=1,
        )

    def _rewrite_ld(match):
        try:
            obj = json.loads(match.group(1))
        except json.JSONDecodeError:
            return match.group(0)
        kind = obj.get("@type")
        if kind in ("BlogPosting", "CollectionPage"):
            obj["inLanguage"] = "en"
            obj["name"] = en_title_short
            if "headline" in obj:
                obj["headline"] = en_title_short
            obj["description"] = en_desc
            obj["url"] = en_url
            if "mainEntityOfPage" in obj:
                obj["mainEntityOfPage"] = en_url
        elif kind == "BreadcrumbList":
            items = obj.get("itemListElement") or []
            if len(items) >= 2:
                items[1]["name"] = "Blog / Guides"
                items[1]["item"] = f"{PRIMARY_ORIGIN}en/blog/"
            if len(items) >= 3:
                items[2]["name"] = en_title_short
                items[2]["item"] = en_url
        return f'<script type="application/ld+json">{json.dumps(obj, ensure_ascii=False)}</script>'

    out = re.sub(r'<script\s+type="application/ld\+json">(.*?)</script>', _rewrite_ld, out, flags=re.S)

    def _rewrite_rel(match):
        attr, val = match.group(1), match.group(2)
        if val.startswith(("http://", "https://", "//", "/", "#", "mailto:", "data:")):
            return match.group(0)
        new_val = val
        if slug is None:
            if val.startswith("../"):
                new_val = "../" + val
            elif val.startswith("./blog.css") or val.startswith("./blog.js"):
                new_val = "../../blog/" + val[2:]
        else:
            if val.startswith("../../"):
                new_val = "../" + val
            elif val.startswith("../blog.css") or val.startswith("../blog.js"):
                new_val = "../../../blog/" + val[3:]
            elif val.startswith("./") and len(val) > 2:
                new_val = f"../../../blog/{slug}/" + val[2:]
        if "lang=vi" in new_val:
            new_val = new_val.replace("lang=vi", "lang=en")
        return f'{attr}="{new_val}"'

    out = re.sub(r'\b(href|src)="([^"]+)"', _rewrite_rel, out)
    out = _flip_html_language_to_en(out)
    return out
