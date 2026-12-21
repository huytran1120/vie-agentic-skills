#!/usr/bin/env python3
"""Import genuinely new skills from julianromli/ai-skills into VAS.

Preserves all existing VAS skills (never overwrites pdf or existing catalog entries),
keeps upstream licenses/attributions intact, and omits large reference MP4 videos
(~29 MB in faiz-editorial-film-edit/references/videos/) to protect Vercel budget.
"""

import json
import os
import shutil
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
UPSTREAM_REPO = "julianromli/ai-skills"
UPSTREAM_REV = "98e0b9e705419b684748b8931ea55d66c3d0374d"
AUTHOR = "julianromli"
UPSTREAM_DIR = Path(
    os.environ.get(
        "VAS_JULIANROMLI_SRC",
        str(REPO_ROOT / ".tmp/julianromli-ai-skills/skills"),
    )
)

SKILL_CATEGORIES = {
    "agent-browser": "automation",
    "agent-qa-testing": "testing",
    "clone-website": "frontend",
    "collapsible-sidebar": "design",
    "convex-best-practices": "database",
    "design-engineer-router": "design",
    "design-process": "design",
    "design-system-from-codebase": "design",
    "faiz-editorial-film-edit": "video",
    "flat-isometric-motion": "design",
    "frontend-skill": "frontend",
    "gpt-tasteskill": "design",
    "grainy-gradient": "design",
    "hermes-wag-summarizer": "automation",
    "landing-page-copywriter": "marketing",
    "morphing-avatar-menu": "design",
    "prd": "product",
    "refactor-clean": "development",
    "scrollbar-gutter": "frontend",
    "sidebar-polish": "design",
    "skeleton-dither": "design",
    "yt-tutor-video-edit": "video",
}

SKILL_LICENSES = {
    "flat-isometric-motion": "MIT",
    "frontend-skill": "Apache-2.0",
    "prd": "MIT",
}

EXCLUDED_EXTENSIONS = {".mp4", ".mov", ".webm", ".avi", ".mkv"}


def main():
    if not UPSTREAM_DIR.is_dir():
        raise RuntimeError(f"Upstream clone not found at {UPSTREAM_DIR}")

    index_path = REPO_ROOT / "skills_index.json"
    current_index = json.loads(index_path.read_text(encoding="utf-8"))
    existing_ids = {s["id"] for s in current_index}
    existing_names = {s["name"] for s in current_index}

    imported = []
    skipped = []
    omitted_media = []

    for skill_dir in sorted(p for p in UPSTREAM_DIR.iterdir() if p.is_dir()):
        sid = skill_dir.name
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.is_file():
            continue
        target_dir = REPO_ROOT / "skills" / sid
        if sid in existing_ids or sid in existing_names or target_dir.exists():
            skipped.append(sid)
            continue

        vas_category = SKILL_CATEGORIES.get(sid, "general")
        vas_license = SKILL_LICENSES.get(sid, "see-upstream")
        target_dir.mkdir(parents=True, exist_ok=True)

        copied_files = 0
        for item in sorted(skill_dir.rglob("*")):
            if not item.is_file():
                continue
            rel = item.relative_to(skill_dir)
            if item.name == ".DS_Store" or "__pycache__" in rel.parts:
                continue
            if item.suffix.lower() in EXCLUDED_EXTENSIONS:
                omitted_media.append(f"skills/{sid}/{rel.as_posix()}")
                continue
            dest = target_dir / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, dest)
            copied_files += 1

        # Enrich SKILL.md frontmatter cleanly without disturbing existing folded scalars
        target_md = target_dir / "SKILL.md"
        content = target_md.read_text(encoding="utf-8", errors="ignore")
        lines = content.splitlines()
        if lines and lines[0].strip() == "---":
            fm_end = -1
            for idx in range(1, len(lines)):
                if lines[idx].strip() == "---":
                    fm_end = idx
                    break
            if fm_end != -1:
                fm_body = list(lines[1:fm_end])
                keys = {l.split(":", 1)[0].strip() for l in fm_body if ":" in l and not l.startswith((" ", "\t", "-"))}
                if "category" not in keys:
                    fm_body.append(f"category: {vas_category}")
                if "author" not in keys:
                    fm_body.append(f"author: {AUTHOR}")
                if "license" not in keys:
                    fm_body.append(f"license: {vas_license}")
                if "source" not in keys:
                    fm_body.append("source: julianromli")
                if "source_repo" not in keys:
                    fm_body.append(f"source_repo: https://github.com/{UPSTREAM_REPO}")
                if "source_revision" not in keys:
                    fm_body.append(f"source_revision: {UPSTREAM_REV}")
                target_md.write_text(
                    "---\n" + "\n".join(fm_body) + "\n---\n" + "\n".join(lines[fm_end + 1:]) + "\n",
                    encoding="utf-8",
                )

        existing_ids.add(sid)
        imported.append({
            "id": sid,
            "category": vas_category,
            "license": vas_license,
            "files": copied_files,
        })

    manifest = {
        "upstream_repo": UPSTREAM_REPO,
        "revision": UPSTREAM_REV,
        "author": AUTHOR,
        "imported_count": len(imported),
        "skipped_existing_count": len(skipped),
        "skipped_existing": skipped,
        "omitted_media": omitted_media,
        "imported_skills": imported,
    }
    manifest_path = REPO_ROOT / "data" / "julianromli-ai-skills-import.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Imported {len(imported)} new skills; skipped {len(skipped)} existing; omitted {len(omitted_media)} MP4s.")
    print(f"Manifest saved to {manifest_path}")


if __name__ == "__main__":
    main()
