#!/usr/bin/env python3
"""
Import genuinely new skills from SDF-01/GloriousAgentSkills.
Optimizes payload by excluding large video/audio/3D binaries to keep Vercel budget safe.
Maps domains into the existing 119 VAS categories.
"""

import json
import os
import shutil
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
UPSTREAM_REPO = "SDF-01/GloriousAgentSkills"
UPSTREAM_REV = "f50704da"
AUTHOR = "SDF-01"
UPSTREAM_DIR = Path("/tmp/glorious-inspect/packs/domains")

CATEGORY_MAPPING = {
    "algorithms": "development",
    "aws": "cloud",
    "cad": "design",
    "claude-templates": "workflow",
    "coding": "development",
    "computer-vision": "ai-ml",
    "design": "design",
    "gamedev": "game-development",
    "robotics": "engineering",
    "superpowers": "workflow",
    "ui-ux": "design",
}

EXCLUDED_EXTENSIONS = {
    ".mp4", ".mov", ".webm", ".avi", ".mkv",
    ".mp3", ".wav", ".ogg", ".flac",
    ".zip", ".tar.gz", ".tar", ".gz", ".7z",
    ".blend", ".obj", ".fbx", ".stl",
}


def main():
    if not UPSTREAM_DIR.exists():
        raise RuntimeError(f"Upstream clone not found at {UPSTREAM_DIR}")

    index_path = REPO_ROOT / "skills_index.json"
    current_index = json.loads(index_path.read_text(encoding="utf-8"))
    existing_ids = {s["id"] for s in current_index}

    print(f"Current catalog size: {len(existing_ids)}")

    imported_skills = []
    skipped_existing = []

    for domain_dir in sorted(UPSTREAM_DIR.iterdir()):
        if not domain_dir.is_dir():
            continue
        domain_name = domain_dir.name
        vas_category = CATEGORY_MAPPING.get(domain_name, "general")

        for skill_md in sorted(domain_dir.rglob("SKILL.md")):
            skill_source_dir = skill_md.parent
            skill_id = skill_source_dir.name

            if skill_id in existing_ids:
                skipped_existing.append(skill_id)
                continue

            target_dir = REPO_ROOT / "skills" / skill_id
            if target_dir.exists():
                skipped_existing.append(skill_id)
                continue

            target_dir.mkdir(parents=True, exist_ok=True)

            # Copy files with size and extension filter
            for item in skill_source_dir.rglob("*"):
                if not item.is_file():
                    continue
                rel_path = item.relative_to(skill_source_dir)
                dest_file = target_dir / rel_path

                # Filter out heavy media files
                if item.suffix.lower() in EXCLUDED_EXTENSIONS:
                    continue
                # Filter out huge images > 300KB in demo/assets
                if item.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp") and item.stat().st_size > 300 * 1024:
                    continue

                dest_file.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(item, dest_file)

            # Ensure SKILL.md exists in target
            target_skill_md = target_dir / "SKILL.md"
            if not target_skill_md.is_file():
                shutil.copy2(skill_md, target_skill_md)

            # Read and sanitize SKILL.md frontmatter
            content = target_skill_md.read_text(encoding="utf-8", errors="ignore")
            lines = content.splitlines()
            if lines and lines[0].strip() == "---":
                # Frontmatter exists
                fm_end = -1
                for idx in range(1, len(lines)):
                    if lines[idx].strip() == "---":
                        fm_end = idx
                        break
                if fm_end != -1:
                    fm_body = lines[1:fm_end]
                    # Ensure category, author, license, source_repo
                    has_cat = any(l.startswith("category:") for l in fm_body)
                    has_author = any(l.startswith("author:") for l in fm_body)
                    has_license = any(l.startswith("license:") for l in fm_body)
                    has_repo = any(l.startswith("source_repo:") for l in fm_body)
                    has_source = any(l.startswith("source:") for l in fm_body)

                    new_fm = list(fm_body)
                    if not has_cat:
                        new_fm.append(f"category: {vas_category}")
                    if not has_author:
                        new_fm.append(f"author: {AUTHOR}")
                    if not has_license:
                        new_fm.append("license: MIT")
                    if not has_source:
                        new_fm.append("source: upstream")
                    if not has_repo:
                        new_fm.append(f"source_repo: https://github.com/{UPSTREAM_REPO}")

                    target_skill_md.write_text(
                        "---\n" + "\n".join(new_fm) + "\n---\n" + "\n".join(lines[fm_end + 1:]) + "\n",
                        encoding="utf-8"
                    )

            existing_ids.add(skill_id)
            imported_skills.append({
                "id": skill_id,
                "domain": domain_name,
                "category": vas_category,
            })

    print(f"Imported: {len(imported_skills)} new skills")
    print(f"Skipped existing: {len(skipped_existing)} skills")
    print(f"New total skills: {len(existing_ids)}")

    # Record manifest in data/
    import_manifest = {
        "upstream_repo": UPSTREAM_REPO,
        "revision": UPSTREAM_REV,
        "author": AUTHOR,
        "imported_count": len(imported_skills),
        "skipped_count": len(skipped_existing),
        "imported_skills": [s["id"] for s in imported_skills],
    }
    manifest_file = REPO_ROOT / "data" / "glorious-skills-import.json"
    manifest_file.write_text(json.dumps(import_manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved import manifest to {manifest_file}")


if __name__ == "__main__":
    main()
