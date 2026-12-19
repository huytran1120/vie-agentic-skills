"""Select additional indexable runbooks without retiring existing public URLs."""
from collections import defaultdict
from html import escape
from urllib.parse import quote

from .catalog import _skill_headings_and_intro


def extend_directory(root, published, by_id, manifests, categories, limit=500):
    """Prefer documented tasks with evidence of origin and distinct descriptions."""
    seen = {by_id[sid]["description"].casefold() for sid in published}
    groups = defaultdict(list)
    for sid, row in sorted(by_id.items()):
        if sid in published or sid not in manifests or "/" in sid:
            continue
        category = row.get("category")
        description = row.get("description", "").strip().casefold()
        if category not in categories or len(description) < 120 or description in seen:
            continue
        if not row.get("license") or not row.get("source_repo"):
            continue
        if row.get("risk") in {"critical", "offensive"}:
            continue
        headings, intro = _skill_headings_and_intro(root / row["path"] / "SKILL.md")
        if len(set(headings)) < 3 or len(intro) < 50:
            continue
        groups[category].append(sid)
        seen.add(description)
    for index in range(max(map(len, groups.values()), default=0)):
        for category in categories:
            if len(published) >= limit:
                return
            if index < len(groups[category]):
                published.append(groups[category][index])


def directory_html(ids, by_id, depth):
    """Include crawlable links even for skills outside each hub's shortlist."""
    groups = defaultdict(list)
    for sid in sorted(ids):
        href = "../" * depth + "skill/" + quote(sid, safe="") + "/"
        groups[by_id[sid].get("category", "general")].append(
            f'<a href="{href}">{escape(sid)}</a>'
        )
    sections = "".join(
        f'<details style="padding-block:.5rem"><summary style="cursor:pointer">{escape(category)} ({len(links)})</summary>'
        f'<p>{" · ".join(links)}</p></details>'
        for category, links in sorted(groups.items())
    )
    return ('<section class="guide-prose" style="overflow-wrap:anywhere;margin-top:3rem">'
            '<h2><span data-language="vi">Hướng dẫn skill theo nhóm (EN)</span>'
            '<span data-language="en" hidden>Skill guides by category</span></h2>'
            + sections + '</section>')
