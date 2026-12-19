from html import escape

from .config import (
    PRIMARY_ORIGIN,
)


def write_sitemap(output, blog_meta, en_blog_routes, hub_routes, en_hub_routes, skill_routes, tool_routes):

    # 6. List canonical URLs. Include lastmod only where the article supplies a date.
    sitemap_entries = [
        (PRIMARY_ORIGIN, None),
        (f"{PRIMARY_ORIGIN}blog/", None),
        (f"{PRIMARY_ORIGIN}hub/", None),
        (f"{PRIMARY_ORIGIN}en/hub/", None),
    ]
    for slug, info in sorted(blog_meta.items()):
        sitemap_entries.append((f"{PRIMARY_ORIGIN}blog/{slug}/", info["lastmod"]))
    for route, lastmod in en_blog_routes:
        sitemap_entries.append((PRIMARY_ORIGIN + route, lastmod))
    for route in (*hub_routes, *en_hub_routes, *skill_routes, *tool_routes):
        sitemap_entries.append((PRIMARY_ORIGIN + route, None))

    xml_lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    seen_urls = set()
    for loc, lastmod in sitemap_entries:
        if loc in seen_urls:
            continue
        seen_urls.add(loc)
        lastmod_xml = f"<lastmod>{lastmod}</lastmod>" if lastmod else ""
        xml_lines.append(f"  <url><loc>{escape(loc)}</loc>{lastmod_xml}</url>")
    xml_lines.append("</urlset>")
    (output / "sitemap.xml").write_text("\n".join(xml_lines) + "\n", encoding="utf-8")
