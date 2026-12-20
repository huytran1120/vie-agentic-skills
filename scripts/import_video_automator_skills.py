#!/usr/bin/env python3
"""
Import 14 short-form video automation skills from VagabondKingsman/video-automator-skills
at pinned revision feec5e62a220fa5e3e86de34c4912cc184bc7406 under PolyForm-Noncommercial-1.0.0.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
UPSTREAM_REPO = "VagabondKingsman/video-automator-skills"
UPSTREAM_REV = "feec5e62a220fa5e3e86de34c4912cc184bc7406"
AUTHOR = "bachdyon (VagabondKingsman)"
AUTHOR_URL = "https://github.com/bachdyon"
LICENSE_NAME = "PolyForm-Noncommercial-1.0.0"
LICENSE_URL = f"https://github.com/{UPSTREAM_REPO}/blob/{UPSTREAM_REV}/LICENSE"
REQUIRED_NOTICE = "Required Notice: Copyright (c) 2026 bachdyon (https://github.com/bachdyon)"

DEFAULT_UPSTREAM_DIR = Path(
    os.environ.get(
        "VAS_VIDEO_AUTOMATOR_SRC",
        "/Users/huytran/.gemini/antigravity/brain/22476aa7-ad68-4405-9c81-a0132981a31d/scratch/video-automator-skills",
    )
)

# Map (upstream_folder, canonical_id, category, extra_tags)
SKILLS_MAP = [
    ("video_production_orchestrator", "video-production-orchestrator", "video", ["short-form", "orchestrator", "remotion", "ffmpeg"]),
    ("video_job_manager", "video-job-manager", "video", ["job-manager", "pipeline", "toml", "artifacts"]),
    ("video_design_spec_builder", "video-design-spec-builder", "video", ["design-spec", "vds", "gemini", "tiktok", "reels"]),
    ("video_creative_planner", "video-creative-planner", "video", ["creative-plan", "scriptwriting", "storyboard", "short-form"]),
    ("asset_semantic_extractor", "asset-semantic-extractor", "video", ["semantic-index", "gemini", "b-roll", "toml"]),
    ("semantic_asset_mapper", "semantic-asset-mapper", "video", ["timeline-mapping", "semantic-search", "b-roll", "toml"]),
    ("shot_coverage_planner", "shot-coverage-planner", "video", ["shot-coverage", "b-roll", "ken-burns", "cutaway"]),
    ("fal_image_generator", "fal-image-generator", "media", ["fal-ai", "flux", "image-generation", "character-consistency"]),
    ("ausynclab_voice", "ausynclab-voice", "media", ["tts", "voiceover", "narration", "ausynclab", "audio"]),
    ("word_timestamps_extractor", "word-timestamps-extractor", "media", ["whisper", "timestamps", "transcription", "captions"]),
    ("audio-deduplicate", "audio-deduplicate", "media", ["audio-cleanup", "faster-whisper", "deduplicate", "voiceover"]),
    ("video_render_plan_builder", "video-render-plan-builder", "video", ["render-plan", "edl", "toml", "subtitles"]),
    ("video_renderer", "video-renderer", "video", ["remotion", "ffmpeg", "video-rendering", "short-form"]),
    ("video_downloader", "tiktok-video-downloader", "video", ["tiktok", "tikwm", "asset-ingestion", "short-form"]),
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def parse_upstream_description(raw_md: str) -> str:
    if not raw_md.startswith("---"):
        return ""
    parts = raw_md.split("---", 2)
    if len(parts) < 3:
        return ""
    for line in parts[1].splitlines():
        if line.startswith("description:"):
            return line.split(":", 1)[1].strip().strip("\"'")
    return ""


def strip_frontmatter(raw_md: str) -> str:
    if not raw_md.startswith("---"):
        return raw_md
    parts = raw_md.split("---", 2)
    return parts[2].lstrip("\n") if len(parts) >= 3 else raw_md


def patch_pipeline_utils_import(py_text: str, depth_to_scripts: int) -> str:
    """Allow standalone skill installs (link or copy) to resolve bundled scripts/pipeline_utils.py."""
    if "from pipeline_utils import" not in py_text:
        return py_text
    if depth_to_scripts == 0:
        inject = "sys.path.insert(0, str(Path(__file__).resolve().parent))\n"
    else:
        inject = f"sys.path.insert(0, str(Path(__file__).resolve().parents[{depth_to_scripts}]))\n"
    return py_text.replace("from pipeline_utils import", inject + "from pipeline_utils import", 1)


def main() -> None:
    if not DEFAULT_UPSTREAM_DIR.is_dir():
        raise RuntimeError(f"Upstream clone not found at {DEFAULT_UPSTREAM_DIR}")

    license_src = DEFAULT_UPSTREAM_DIR / "LICENSE"
    license_text = license_src.read_text(encoding="utf-8")
    if REQUIRED_NOTICE not in license_text:
        raise RuntimeError("Upstream LICENSE missing Required Notice line")

    shared_utils_src = DEFAULT_UPSTREAM_DIR / "skills" / "_shared" / "pipeline_utils.py"
    shared_utils_text = shared_utils_src.read_text(encoding="utf-8")

    # Build folder path replacement map inside SKILL.md snippets
    folder_replacements = {
        f"skills/{up_dir}/": f"skills/{cid}/"
        for up_dir, cid, _, _ in SKILLS_MAP
        if up_dir != cid
    }

    imported_skills = []
    file_records = []

    for up_dir, cid, category, extra_tags in SKILLS_MAP:
        src_dir = DEFAULT_UPSTREAM_DIR / "skills" / up_dir
        if not (src_dir / "SKILL.md").is_file():
            raise RuntimeError(f"Missing SKILL.md in {src_dir}")

        dst_dir = REPO_ROOT / "skills" / cid
        if dst_dir.exists():
            shutil.rmtree(dst_dir)
        dst_dir.mkdir(parents=True, exist_ok=True)

        # 1. Bundle exact PolyForm Noncommercial 1.0.0 LICENSE
        lic_dst = dst_dir / "LICENSE"
        lic_dst.write_text(license_text, encoding="utf-8")
        lic_dst.chmod(0o644)
        file_records.append({
            "source_path": "LICENSE",
            "path": f"skills/{cid}/LICENSE",
            "source_sha256": sha256_file(license_src),
            "sha256": sha256_file(lic_dst),
            "executable": False,
        })

        # 2. Bundle NOTICE.md with Required Notice and PolyForm URL
        rename_note = (
            "\n- Renamed from upstream `video-downloader` (`skills/video_downloader`) to `tiktok-video-downloader` in VAS to avoid colliding with existing `skills/video-downloader`.\n"
            if cid == "tiktok-video-downloader"
            else ""
        )
        notice_text = f"""# Notice for {cid}

{REQUIRED_NOTICE}

License: [PolyForm Noncommercial License 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0) (see bundled `LICENSE`).
For commercial licensing, contact the author at {AUTHOR_URL}.

## Provenance

- Upstream repository: [`{UPSTREAM_REPO}`](https://github.com/{UPSTREAM_REPO})
- Pinned commit revision: `{UPSTREAM_REV}`
- Upstream path: `skills/{up_dir}`
- Author: {AUTHOR}

## VAS Adaptation Notes

- Standardized directory name to kebab-case (`skills/{cid}`) per the Open Agent Skills (`agentskills.io`) specification.{rename_note}- Colocated upstream `skills/_shared/pipeline_utils.py` into `scripts/pipeline_utils.py` where scripts import `pipeline_utils`, enabling standalone `--mode link` and `--mode copy` installations.
- Installation via `./vas install` only links or copies static files and writes `.vas-manifest.json`; no scripts, package installs, or network requests run during installation.
"""
        notice_dst = dst_dir / "NOTICE.md"
        notice_dst.write_text(notice_text, encoding="utf-8")
        notice_dst.chmod(0o644)
        file_records.append({
            "source_path": f"skills/{up_dir} (VAS NOTICE.md)",
            "path": f"skills/{cid}/NOTICE.md",
            "sha256": sha256_file(notice_dst),
            "executable": False,
        })

        # 3. Copy agents/ metadata if present
        src_agents = src_dir / "agents"
        if src_agents.is_dir():
            for p in sorted(src_agents.rglob("*")):
                if p.is_file():
                    rel = p.relative_to(src_dir)
                    out_p = dst_dir / rel
                    out_p.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(p, out_p)
                    out_p.chmod(0o644)
                    file_records.append({
                        "source_path": f"skills/{up_dir}/{rel.as_posix()}",
                        "path": f"skills/{cid}/{rel.as_posix()}",
                        "source_sha256": sha256_file(p),
                        "sha256": sha256_file(out_p),
                        "executable": False,
                    })

        # 4. Copy scripts/ if present, bundling pipeline_utils.py when needed
        src_scripts = src_dir / "scripts"
        needs_shared = False
        if src_scripts.is_dir():
            for p in sorted(src_scripts.rglob("*")):
                if not p.is_file():
                    continue
                rel = p.relative_to(src_scripts)
                out_p = dst_dir / "scripts" / rel
                out_p.parent.mkdir(parents=True, exist_ok=True)
                if p.suffix == ".py":
                    raw_py = p.read_text(encoding="utf-8")
                    if "from pipeline_utils import" in raw_py:
                        needs_shared = True
                        depth = len(rel.parts) - 1
                        raw_py = patch_pipeline_utils_import(raw_py, depth)
                    out_p.write_text(raw_py, encoding="utf-8")
                else:
                    shutil.copy2(p, out_p)
                exec_bit = os.access(p, os.X_OK) or p.suffix in (".py", ".sh")
                out_p.chmod(0o755 if exec_bit else 0o644)
                file_records.append({
                    "source_path": f"skills/{up_dir}/scripts/{rel.as_posix()}",
                    "path": f"skills/{cid}/scripts/{rel.as_posix()}",
                    "source_sha256": sha256_file(p),
                    "sha256": sha256_file(out_p),
                    "executable": bool(exec_bit),
                })
            if needs_shared:
                pu_dst = dst_dir / "scripts" / "pipeline_utils.py"
                pu_dst.write_text(shared_utils_text, encoding="utf-8")
                pu_dst.chmod(0o644)
                file_records.append({
                    "source_path": "skills/_shared/pipeline_utils.py",
                    "path": f"skills/{cid}/scripts/pipeline_utils.py",
                    "source_sha256": sha256_file(shared_utils_src),
                    "sha256": sha256_file(pu_dst),
                    "executable": False,
                })

        # 5. Build standardized SKILL.md with full provenance frontmatter & Required Notice
        raw_md_path = src_dir / "SKILL.md"
        raw_md = raw_md_path.read_text(encoding="utf-8")
        desc = parse_upstream_description(raw_md)
        body = strip_frontmatter(raw_md)
        for old_ref, new_ref in folder_replacements.items():
            body = body.replace(old_ref, new_ref)
        if cid == "tiktok-video-downloader":
            body = body.replace("$video-downloader", "$tiktok-video-downloader")

        tags = ["video-automator-skills", *extra_tags]
        source_url = f"https://github.com/{UPSTREAM_REPO}/tree/{UPSTREAM_REV}/skills/{up_dir}"
        tags_yaml = "\n".join(f"  - {t}" for t in tags)
        escaped_desc = json.dumps(desc, ensure_ascii=False)

        frontmatter = f"""---
name: {cid}
description: {escaped_desc}
category: {category}
tags:
{tags_yaml}
author: "{AUTHOR}"
license: {LICENSE_NAME}
license_source: {LICENSE_URL}
source: {source_url}
source_repo: {UPSTREAM_REPO}
source_revision: {UPSTREAM_REV}
source_path: skills/{up_dir}
---

"""
        vas_footer = f"""

## VAS Installation & License Notice

- **Canonical ID**: `{cid}`
- **Install (Zero NPX)**: `./vas install {cid} --target <agent> --mode link`
- **Source**: [`{UPSTREAM_REPO}`]({source_url}) (commit `{UPSTREAM_REV}`)
- **{REQUIRED_NOTICE}**
- **License**: [PolyForm Noncommercial License 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0) (personal, educational, research, and noncommercial use permitted; contact [{AUTHOR}]({AUTHOR_URL}) for commercial licensing; see bundled `LICENSE` and `NOTICE.md`).
- **Safety**: `./vas install` only links or copies static files. Review helper scripts and required environment variables (`GEMINI_API_KEY`, `FAL_API_KEY`, `AUSYNCLAB_API_KEY`, `OPENAI_API_KEY`, local `ffmpeg`/`ffprobe`) before executing them.
"""
        smd_dst = dst_dir / "SKILL.md"
        smd_dst.write_text(frontmatter + body.rstrip() + vas_footer, encoding="utf-8")
        smd_dst.chmod(0o644)
        file_records.append({
            "source_path": f"skills/{up_dir}/SKILL.md",
            "path": f"skills/{cid}/SKILL.md",
            "source_sha256": sha256_file(raw_md_path),
            "sha256": sha256_file(smd_dst),
            "executable": False,
        })

        imported_skills.append({
            "id": cid,
            "canonical_id": cid,
            "name": cid,
            "description": desc,
            "category": category,
            "risk": "unknown",
            "tags": tags,
            "source": source_url,
            "source_repo": UPSTREAM_REPO,
            "source_revision": UPSTREAM_REV,
            "source_path": f"skills/{up_dir}",
            "author": AUTHOR,
            "license": LICENSE_NAME,
            "license_source": LICENSE_URL,
            "path": f"skills/{cid}",
        })

    imported_skills.sort(key=lambda s: s["id"])
    file_records.sort(key=lambda r: r["path"])

    # Save provenance manifest
    manifest_out = REPO_ROOT / "data" / "video-automator-import.json"
    manifest_out.write_text(
        json.dumps(
            {
                "source_repo": UPSTREAM_REPO,
                "revision": UPSTREAM_REV,
                "license": LICENSE_NAME,
                "required_notice": REQUIRED_NOTICE,
                "skill_count": len(imported_skills),
                "skills": imported_skills,
                "files": file_records,
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )

    # Update data/source-credits.json
    credits_file = REPO_ROOT / "data" / "source-credits.json"
    if credits_file.is_file():
        credits = json.loads(credits_file.read_text(encoding="utf-8"))
        credits.setdefault("sections", {})["videoautomator"] = [
            f"- **[{UPSTREAM_REPO}](https://github.com/{UPSTREAM_REPO}/tree/{UPSTREAM_REV})**: 14 short-form AI video production pipeline skills by [@bachdyon]({AUTHOR_URL}) at revision `{UPSTREAM_REV}` under `PolyForm-Noncommercial-1.0.0`.",
            f"- {REQUIRED_NOTICE}. Permitted for personal, research, educational, and noncommercial use; commercial use requires permission from the upstream author.",
            "- Covers end-to-end short-form video orchestration, job state management, Video Design Specification (VDS) extraction, creative planning, Gemini semantic asset indexing, timeline mapping, shot coverage repair, fal.ai image generation, AusyncLab TTS, word timestamps, 2-phase semantic audio deduplication, TOML render plans, and Remotion/FFmpeg rendering.",
        ]
        credits_file.write_text(json.dumps(credits, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Update data/catalog.json if present
    catalog_file = REPO_ROOT / "data" / "catalog.json"
    if catalog_file.is_file():
        catalog_data = json.loads(catalog_file.read_text(encoding="utf-8"))
        new_ids = {s["id"] for s in imported_skills}
        kept = [
            s for s in catalog_data.get("skills", [])
            if s.get("id") not in new_ids and s.get("canonical_id") not in new_ids
        ]
        kept.extend(imported_skills)
        kept.sort(key=lambda s: s.get("id", ""))
        catalog_data["skills"] = kept
        catalog_data["total"] = len(kept)
        catalog_file.write_text(json.dumps(catalog_data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"Imported {len(imported_skills)} skills ({len(file_records)} files) from {UPSTREAM_REPO}@{UPSTREAM_REV[:12]}.")


if __name__ == "__main__":
    main()
