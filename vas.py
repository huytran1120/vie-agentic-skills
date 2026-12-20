#!/usr/bin/env python3
"""
Vie Agentic Skill (VAS) - CLI & Antigravity Installer
Author: Huy Tran (https://github.com/huytran1120)
License: MIT

Zero-dependency tool to search, inspect, install, and manage agentic skills
specifically designed for Google Antigravity and AI coding agents. No npm/npx required.
"""

import sys
import os
import json
import shutil
from pathlib import Path

from vas_core.arguments import build_parser
from vas_core.metadata import parse_skill, quoted_description
from vas_core.display import Colors, cmd_antigravity_guide
from vas_core.transactions import (
    LOCK_NAME, MANIFEST_NAME, check_manifest_file, destination_lock, load_manifest,
    manifest_target, remove_installation, save_manifest, target_owners,
    temporary_slot, validate_manifest, validate_target_name,
)

# Base directories
REPO_ROOT = Path(__file__).resolve().parent
SKILLS_DIR = REPO_ROOT / "skills"
INDEX_FILE = REPO_ROOT / "skills_index.json"
HOME = Path.home()

# Multi-Agent target configurations: (workspace_relative_dir, global_home_dir, human_label)
AGENT_TARGET_MAP = {
    "antigravity": (Path(".agents/skills"), HOME / ".gemini" / "antigravity" / "skills", "Google Antigravity"),
    "workspace": (Path(".agents/skills"), HOME / ".agents" / "skills", "Workspace Standard (.agents/skills)"),
    "claude": (Path(".claude/skills"), HOME / ".claude" / "skills", "Claude Code"),
    "cursor": (Path(".cursor/skills"), HOME / ".cursor" / "skills", "Cursor IDE"),
    "windsurf": (Path(".windsurf/skills"), HOME / ".codeium" / "windsurf" / "skills", "Windsurf (Codeium)"),
    "codex": (Path(".codex/skills"), HOME / ".codex" / "skills", "OpenAI Codex"),
    "cline": (Path(".cline/skills"), HOME / ".cline" / "skills", "Cline"),
    "copilot": (Path(".github/skills"), HOME / ".copilot" / "skills", "GitHub Copilot CLI"),
    "gemini": (Path(".gemini/skills"), HOME / ".gemini" / "skills", "Google Gemini CLI"),
    "global": (None, HOME / ".gemini" / "antigravity" / "skills", "Antigravity Global"),
    "global-agents": (None, HOME / ".agents" / "skills", "Global Universal (.agents/skills)"),
}

ALL_WORKSPACE_TARGETS = [
    Path(".agents/skills"),
    Path(".claude/skills"),
    Path(".cursor/skills"),
    Path(".windsurf/skills"),
    Path(".codex/skills"),
    Path(".cline/skills"),
    Path(".github/skills"),
]



def load_aliases():
    """Load alias mappings from data/aliases.json if available."""
    aliases_file = REPO_ROOT / "data" / "aliases.json"
    if aliases_file.exists():
        try:
            with open(aliases_file, "r", encoding="utf-8") as f:
                return json.load(f).get("aliases", {})
        except Exception:
            pass
    return {}


def load_category_overrides():
    """Load maintainer category overrides from data/category-overrides.json."""
    overrides_file = REPO_ROOT / "data" / "category-overrides.json"
    if overrides_file.exists():
        try:
            with open(overrides_file, "r", encoding="utf-8") as f:
                return json.load(f).get("overrides", {})
        except Exception:
            pass
    return {}


def load_source_catalog():
    """Load curated metadata from data/catalog.json if available."""
    catalog_file = REPO_ROOT / "data" / "catalog.json"
    if catalog_file.exists():
        try:
            with open(catalog_file, "r", encoding="utf-8") as f:
                return json.load(f).get("skills", [])
        except Exception:
            pass
    return []


def resolve_skill_id(query_id, skills_by_id=None, aliases=None):
    """Resolve aliases, canonical IDs, or subpaths to the canonical skill ID."""
    if aliases is None:
        aliases = load_aliases()
    clean_id = query_id.strip()

    # 1. Direct match in skills_by_id
    if skills_by_id and clean_id in skills_by_id:
        return clean_id

    # 2. Match in aliases map
    if clean_id in aliases:
        aliased = aliases[clean_id]
        if skills_by_id and aliased in skills_by_id:
            return aliased
        return aliased

    # 3. Match canonical_id or trailing subpath (e.g. 2d-games -> game-development/2d-games)
    if skills_by_id:
        for s_id, s_data in skills_by_id.items():
            if s_data.get("canonical_id") == clean_id or s_id.endswith(f"/{clean_id}"):
                return s_id

    return clean_id


def load_index():
    """Load skills index from skills_index.json with fallback to local scan."""
    if INDEX_FILE.exists():
        try:
            with open(INDEX_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"{Colors.YELLOW}Warning: Failed to read {INDEX_FILE}: {e}{Colors.RESET}", file=sys.stderr)
    return scan_skills_locally()


def scan_skills_locally():
    """Scan skills directory and build an in-memory index, resolving child skills and categories."""
    skills = []
    if not SKILLS_DIR.exists():
        return skills

    overrides = load_category_overrides()
    source_catalog = load_source_catalog()
    catalog_by_key = {}
    for s in source_catalog:
        if s.get("id"):
            catalog_by_key[s["id"]] = s
        if s.get("canonical_id"):
            catalog_by_key[s["canonical_id"]] = s
        if s.get("path"):
            catalog_by_key[s["path"]] = s

    for entry in sorted(SKILLS_DIR.iterdir()):
        if not entry.is_dir():
            continue

        candidates = []
        # Check parent directory
        if (entry / "SKILL.md").exists():
            candidates.append((entry.name, entry / "SKILL.md"))

        # Check subdirectories (child skills) regardless of whether parent has SKILL.md!
        for subentry in sorted(entry.iterdir()):
            if subentry.is_dir() and (subentry / "SKILL.md").exists():
                candidates.append((f"{entry.name}/{subentry.name}", subentry / "SKILL.md"))

        for s_id, smd_path in candidates:
            metadata = extract_skill_metadata(
                smd_path, s_id,
                catalog_by_key=catalog_by_key,
                overrides=overrides
            )
            skills.append(metadata)

    from scripts.skill_reviews import apply_reviews
    apply_reviews(REPO_ROOT, skills)
    return skills


def extract_skill_metadata(skill_md_path, skill_id, catalog_by_key=None, overrides=None):
    """Extract YAML frontmatter name and description harmonized with catalog sources."""
    if overrides is None:
        overrides = load_category_overrides()
    if catalog_by_key is None:
        catalog_by_key = {}
        for s in load_source_catalog():
            if s.get("id"):
                catalog_by_key[s["id"]] = s
            if s.get("canonical_id"):
                catalog_by_key[s["canonical_id"]] = s
            if s.get("path"):
                catalog_by_key[s["path"]] = s

    return parse_skill(skill_md_path, skill_id, catalog_by_key, overrides, REPO_ROOT)


def resolve_target_dirs(target_type, custom_path=None, is_global=False):
    """Determine destination folder(s) across supported AI agents."""
    if target_type == "all" and is_global:
        raise ValueError("--target all cannot be combined with --global; select one agent.")
    if custom_path:
        dest = Path(custom_path).resolve()
        dest.mkdir(parents=True, exist_ok=True)
        return [dest]

    if target_type == "all":
        results = []
        for p in ALL_WORKSPACE_TARGETS:
            res = p.resolve()
            res.mkdir(parents=True, exist_ok=True)
            results.append(res)
        return results

    info = AGENT_TARGET_MAP.get(target_type, AGENT_TARGET_MAP["workspace"])
    ws_dir, glob_dir, _ = info

    if is_global or target_type in ("global", "global-agents"):
        dest = glob_dir
    else:
        dest = (ws_dir or glob_dir).resolve()

    dest.mkdir(parents=True, exist_ok=True)
    return [dest]


def resolve_target_dir(target_type, custom_path=None, is_global=False):
    """Determine the destination folder for skills."""
    return resolve_target_dirs(target_type, custom_path, is_global)[0]


# CLI Subcommands

def cmd_search(args):
    """Search skills by keywords, source repository, or author."""
    query = args.query.lower().strip()
    skills = load_index()
    results = []

    tokens = query.split()
    for s in skills:
        score = 0
        s_id = s.get("id", "").lower()
        s_name = s.get("name", "").lower()
        s_desc = s.get("description", "").lower()
        s_cat = s.get("category", "").lower()
        s_tags = [t.lower() for t in s.get("tags", [])]
        s_source = " ".join(
            s.get(key, "") for key in ("source", "source_repo", "author")
        ).lower()

        if query == s_id:
            score += 100
        elif query in s_id:
            score += 50
        if query in s_name:
            score += 40
        if query == s_cat:
            score += 30
        elif query in s_cat:
            score += 15
        if query in s_tags:
            score += 25
        if query in s_desc:
            score += 10
        if query in s_source:
            score += 20

        # Token matching for multi-word queries
        if len(tokens) > 1:
            token_matches = 0
            for tok in tokens:
                matched_tok = False
                if tok in s_id:
                    score += 25
                    matched_tok = True
                if tok in s_name:
                    score += 15
                    matched_tok = True
                if tok in s_cat:
                    score += 10
                    matched_tok = True
                if any(tok in t for t in s_tags):
                    score += 15
                    matched_tok = True
                if tok in s_desc:
                    score += 5
                    matched_tok = True
                if tok in s_source:
                    score += 10
                    matched_tok = True
                if matched_tok:
                    token_matches += 1
            if token_matches == len(tokens):
                score += 50  # Bonus when all tokens are present

        if score > 0:
            results.append((score, s))

    results.sort(key=lambda x: x[0], reverse=True)
    matched = [s for _, s in results]

    print(f"\n{Colors.BOLD}Found {len(matched)} matching skill(s) for '{query}':{Colors.RESET}\n")

    display_count = min(len(matched), args.limit)
    for i, s in enumerate(matched[:display_count], 1):
        s_id = s.get("id", "unknown")
        s_cat = s.get("category", "general")
        s_desc = s.get("description", "").replace("\n", " ")
        if len(s_desc) > 90:
            s_desc = s_desc[:87] + "..."

        print(f"  {Colors.CYAN}{i:2d}. {Colors.BOLD}{s_id}{Colors.RESET} [{Colors.YELLOW}{s_cat}{Colors.RESET}]")
        print(f"      {Colors.DIM}{s_desc}{Colors.RESET}")

    if len(matched) > display_count:
        print(f"\n  {Colors.DIM}... and {len(matched) - display_count} more. Use --limit to show more.{Colors.RESET}")
    print()


def cmd_list(args):
    """List skills with optional category or tag filtering."""
    skills = load_index()
    filtered = skills

    if args.category:
        cat = args.category.lower()
        filtered = [s for s in filtered if s.get("category", "").lower() == cat]

    if args.tag:
        tag = args.tag.lower()
        filtered = [s for s in filtered if tag in [t.lower() for t in s.get("tags", [])]]

    print(f"\n{Colors.BOLD}Listing skills ({len(filtered)} total){Colors.RESET}")
    if args.category:
        print(f"  Category: {Colors.YELLOW}{args.category}{Colors.RESET}")
    if args.tag:
        print(f"  Tag: {Colors.YELLOW}{args.tag}{Colors.RESET}")
    print()

    limit = args.limit if args.limit > 0 else len(filtered)
    for i, s in enumerate(filtered[:limit], 1):
        s_id = s.get("id", "unknown")
        s_cat = s.get("category", "general")
        s_desc = s.get("description", "").replace("\n", " ")
        if len(s_desc) > 80:
            s_desc = s_desc[:77] + "..."
        print(f"  {Colors.CYAN}{i:3d}. {Colors.BOLD}{s_id:<32}{Colors.RESET} [{Colors.YELLOW}{s_cat:<16}{Colors.RESET}] {Colors.DIM}{s_desc}{Colors.RESET}")

    if len(filtered) > limit:
        print(f"\n  {Colors.DIM}... and {len(filtered) - limit} more. Use --limit {len(filtered)} to show all.{Colors.RESET}")
    print()


def cmd_show(args):
    """Show detailed metadata and preview SKILL.md of a skill."""
    raw_id = args.skill_id.strip()
    skills = load_index()
    skills_by_id = {s.get("id"): s for s in skills}
    aliases = load_aliases()

    resolved_id = resolve_skill_id(raw_id, skills_by_id, aliases)
    skill = skills_by_id.get(resolved_id)

    # Fallback to local directory check
    if not skill:
        for cand in [SKILLS_DIR / resolved_id, SKILLS_DIR / raw_id]:
            if cand.is_dir() and (cand / "SKILL.md").exists():
                skill = extract_skill_metadata(cand / "SKILL.md", resolved_id)
                break

    if not skill:
        print(f"{Colors.RED}Skill '{raw_id}' not found.{Colors.RESET}", file=sys.stderr)
        sys.exit(1)

    print(f"\n{Colors.HEADER}======================================================================{Colors.RESET}")
    print(f"{Colors.BOLD}Skill:{Colors.RESET}        {Colors.GREEN}{skill.get('id')}{Colors.RESET}")
    print(f"{Colors.BOLD}Name:{Colors.RESET}         {skill.get('name', 'N/A')}")
    print(f"{Colors.BOLD}Category:{Colors.RESET}     {Colors.YELLOW}{skill.get('category', 'N/A')}{Colors.RESET}")
    print(f"{Colors.BOLD}Risk Level:{Colors.RESET}   {skill.get('risk', 'unknown')} (metadata only)")
    print(f"{Colors.BOLD}VAS review:{Colors.RESET}   {skill.get('review_status', 'unreviewed')}")
    if skill.get("last_reviewed"):
        print(f"Reviewed:     {skill['last_reviewed']} ({skill['reviewed_revision']})")
    print(f"{Colors.BOLD}Source:{Colors.RESET}       {skill.get('source_repo') or skill.get('source', 'personal/community')}")
    if skill.get("author"):
        print(f"{Colors.BOLD}Author:{Colors.RESET}       {skill['author']}")
    if skill.get("license"):
        print(f"{Colors.BOLD}License:{Colors.RESET}      {skill['license']}")
    print(f"{Colors.BOLD}Tags:{Colors.RESET}         {', '.join(skill.get('tags', [])) or 'None'}")
    print(f"{Colors.BOLD}Path:{Colors.RESET}         {skill.get('path', 'N/A')}")
    print(f"{Colors.BOLD}Description:{Colors.RESET}  {skill.get('description', 'N/A')}")
    print(f"{Colors.HEADER}======================================================================{Colors.RESET}\n")

    # Read SKILL.md preview
    skill_path = REPO_ROOT / skill.get("path", f"skills/{resolved_id}")
    skill_md = skill_path / "SKILL.md" if skill_path.is_dir() else skill_path
    if not skill_md.exists() and (SKILLS_DIR / resolved_id / "SKILL.md").exists():
        skill_md = SKILLS_DIR / resolved_id / "SKILL.md"

    if skill_md.exists():
        print(f"{Colors.BOLD}Preview of {skill_md.name}:{Colors.RESET}\n")
        try:
            with open(skill_md, "r", encoding="utf-8", errors="ignore") as f:
                lines = f.readlines()
                preview_lines = lines[:40]
                for line in preview_lines:
                    print(f"  {line.rstrip()}")
                if len(lines) > 40:
                    print(f"\n  {Colors.DIM}... ({len(lines) - 40} lines remaining in full file) ...{Colors.RESET}")
        except Exception as e:
            print(f"  {Colors.RED}Could not read SKILL.md: {e}{Colors.RESET}")
    print()


def cmd_categories(args):
    """List all categories with skill counts."""
    skills = load_index()
    cats = {}
    for s in skills:
        c = s.get("category", "uncategorized")
        cats[c] = cats.get(c, 0) + 1

    sorted_cats = sorted(cats.items(), key=lambda x: x[1], reverse=True)
    print(f"\n{Colors.BOLD}Vie Agentic Skill Categories ({len(sorted_cats)} total):{Colors.RESET}\n")
    for cat, count in sorted_cats:
        print(f"  - {Colors.YELLOW}{cat:<24}{Colors.RESET} ({count:3d} skills)")
    print(f"\n{Colors.DIM}Filter with: ./vas list --category <name>{Colors.RESET}\n")


def cmd_tags(args):
    """List popular tags with skill counts."""
    skills = load_index()
    tags = {}
    for s in skills:
        for t in s.get("tags", []):
            tags[t] = tags.get(t, 0) + 1

    sorted_tags = sorted(tags.items(), key=lambda x: x[1], reverse=True)
    limit = args.limit if args.limit > 0 else 50
    print(f"\n{Colors.BOLD}Top Tags in Vie Agentic Skill (showing {min(limit, len(sorted_tags))} of {len(tags)}):{Colors.RESET}\n")
    for tag, count in sorted_tags[:limit]:
        print(f"  - {Colors.CYAN}{tag:<24}{Colors.RESET} ({count:3d} skills)")
    print(f"\n{Colors.DIM}Filter with: ./vas list --tag <tag>{Colors.RESET}\n")


def load_packs():
    try:
        packs = json.loads((REPO_ROOT / "docs" / "packs.json").read_text(encoding="utf-8"))
        choices = {}
        for pack in packs:
            pack_id = pack["id"]
            if not isinstance(pack_id, str) or not pack_id or pack_id in choices:
                raise ValueError("Invalid pack IDs")
            members = pack["skills"]
            if (not isinstance(members, list) or not members or
                    any(not isinstance(sid, str) for sid in members)
                    or len(set(members)) != len(members)):
                raise ValueError(f"Invalid skills for pack '{pack_id}'")
            choices[pack_id] = pack
        return choices
    except (OSError, ValueError, KeyError, TypeError) as exc:
        sys.exit(f"Cannot load skill pack: {exc}")


def cmd_packs(args):
    for pack_id, pack in load_packs().items():
        print(f"{pack_id:<22} {pack.get('description_' + args.lang, '')}")


def cmd_install(args):
    """Install skill(s) into workspace or global configuration across AI agents."""
    dest_dirs = resolve_target_dirs(args.target, args.dest, getattr(args, 'is_global', False))
    skills = load_index()
    skills_by_id = {s.get("id"): s for s in skills}
    aliases = load_aliases()

    targets_to_install = []

    pack_id = getattr(args, "pack", None)
    if pack_id is not None:
        if args.all or args.category or args.tag or args.skill_ids:
            sys.exit("Choose --pack alone, without skill IDs, --category, --tag or --all.")
        choices = load_packs()
        if pack_id not in choices:
            sys.exit(f"Unknown pack '{pack_id}'. Available packs: {', '.join(sorted(choices))}")
        members = choices[pack_id]["skills"]
        if any(sid not in skills_by_id for sid in members):
            sys.exit(f"Invalid skills for pack '{pack_id}'")
        targets_to_install.extend(members)
    elif args.all:
        target_names = ", ".join(str(d) for d in dest_dirs)
        confirm = input(f"{Colors.RED}{Colors.BOLD}WARNING:{Colors.RESET} Installing all {len(skills)} skills into {target_names}? [y/N]: ")
        if confirm.lower() != 'y':
            print("Aborted.")
            sys.exit(1)
        targets_to_install = list(skills_by_id.keys())
    elif args.category:
        cat = args.category.lower()
        matched = [s.get("id") for s in skills if s.get("category", "").lower() == cat]
        if not matched:
            print(f"{Colors.RED}No skills found in category '{args.category}'.{Colors.RESET}")
            sys.exit(1)
        print(f"Selected {len(matched)} skill(s) in category '{args.category}'.")
        targets_to_install.extend(matched)
    elif args.tag:
        tag = args.tag.lower()
        matched = [s.get("id") for s in skills if tag in [t.lower() for t in s.get("tags", [])]]
        if not matched:
            print(f"{Colors.RED}No skills found with tag '{args.tag}'.{Colors.RESET}")
            sys.exit(1)
        print(f"Selected {len(matched)} skill(s) with tag '{args.tag}'.")
        targets_to_install.extend(matched)
    elif args.skill_ids:
        targets_to_install.extend(args.skill_ids)
    else:
        print(f"{Colors.RED}Error: Provide skill ID(s), --pack, --category, --tag, or --all.{Colors.RESET}")
        sys.exit(1)

    # Warn once per selection, before modifying any target (including --target all).
    scripted = []
    for raw_id in targets_to_install:
        sid = resolve_skill_id(raw_id, skills_by_id, aliases)
        row = skills_by_id.get(sid, {})
        if row.get("has_scripts") or (row and (SKILLS_DIR / sid / "scripts").is_dir()):
            scripted.append(sid)
    if scripted:
        preview = ", ".join(scripted[:5])
        if len(scripted) > 5:
            preview += f" and {len(scripted) - 5} more"
        print(f"Warning: scripts included in {preview}. Inspect code and permissions before use. "
              "Installation does not execute these scripts.", file=sys.stderr)

    total_installed = 0
    total_failed = 0

    for dest_dir in dest_dirs:
        dest_dir = dest_dir.resolve()
        dest_dir.mkdir(parents=True, exist_ok=True)
        with destination_lock(dest_dir):
            manifest = load_manifest(dest_dir)
            print(f"\n{Colors.BOLD}Installing {len(targets_to_install)} skill(s) for target:{Colors.RESET}")
            print(f"  Destination: {Colors.CYAN}{dest_dir}{Colors.RESET}")
            print(f"  Mode:        {Colors.YELLOW}{args.mode}{Colors.RESET}\n")

            installed_count = 0
            for raw_id in targets_to_install:
                raw_id = raw_id.strip()
                s_id = resolve_skill_id(raw_id, skills_by_id, aliases)

                # Locate source skill directory
                source_dir = None
                if s_id in skills_by_id:
                    rel_path = skills_by_id[s_id].get("path", f"skills/{s_id}")
                    candidate = REPO_ROOT / rel_path
                    if candidate.is_dir():
                        source_dir = candidate

                if not source_dir:
                    for cand in [SKILLS_DIR / s_id, SKILLS_DIR / raw_id]:
                        if cand.is_dir() and (cand / "SKILL.md").exists():
                            source_dir = cand
                            break

                if not source_dir or not (source_dir / "SKILL.md").exists():
                    print(f"  {Colors.RED}✗{Colors.RESET} Skill '{raw_id}' not found or missing SKILL.md. Skipped.")
                    total_failed += 1
                    continue

                target_name = validate_target_name(source_dir.name)
                target_skill_dir = dest_dir / target_name
                owners = target_owners(manifest, target_name)
                if any(owner != s_id for owner in owners):
                    print(f"  {Colors.RED}✗{Colors.RESET} Conflict: '{target_name}' belongs to another skill: {', '.join(owners)}. Skipped.")
                    total_failed += 1
                    continue
                if s_id in manifest and manifest_target(s_id, manifest[s_id]) != target_name:
                    print(f"  {Colors.RED}✗{Colors.RESET} Conflict: {s_id} is recorded at a different destination. Skipped.")
                    total_failed += 1
                    continue
                if (target_skill_dir.exists() or target_skill_dir.is_symlink()) and s_id not in manifest:
                    print(f"  {Colors.RED}✗{Colors.RESET} Conflict: '{target_name}' is not managed by VAS. Existing contents preserved.")
                    total_failed += 1
                    continue

                # Staging below the source would recursively copy its own output.
                source_resolved = source_dir.resolve()
                if dest_dir.is_relative_to(source_resolved):
                    print(f"  {Colors.RED}✗{Colors.RESET} Destination overlaps source directory in catalog. Skipped.")
                    total_failed += 1
                    continue
                if target_skill_dir.exists() and not target_skill_dir.is_symlink():
                    existing = target_skill_dir.resolve()
                    if existing == source_resolved or source_resolved.is_relative_to(existing):
                        print(f"  {Colors.RED}✗{Colors.RESET} Destination overlaps or matches source directory in catalog. Skipped.")
                        total_failed += 1
                        continue

                staging_dir = temporary_slot(dest_dir, target_name, "tmp")
                backup_dir = None
                replacement_ready = False
                try:
                    if args.mode == "link":
                        try:
                            rel_target = os.path.relpath(source_resolved, dest_dir)
                            os.symlink(rel_target, staging_dir)
                        except ValueError:
                            os.symlink(source_resolved, staging_dir)
                        mode_label = "linked"
                    else:
                        shutil.copytree(source_resolved, staging_dir)
                        mode_label = "copied"

                    if target_skill_dir.exists() or target_skill_dir.is_symlink():
                        backup_dir = temporary_slot(dest_dir, target_name, "bak")
                        target_skill_dir.rename(backup_dir)

                    staging_dir.rename(target_skill_dir)
                    replacement_ready = True

                    updated = dict(manifest)
                    updated[s_id] = {
                        "installed_at": target_skill_dir.stat().st_mtime,
                        "mode": args.mode,
                        "source": str(source_resolved),
                        "target_name": target_name,
                        "category": skills_by_id.get(s_id, {}).get("category", "general")
                    }
                    # Keep the old payload until its replacement receipt is durable.
                    save_manifest(dest_dir, updated)
                except Exception as e:
                    total_failed += 1
                    recovery_error = None
                    try:
                        remove_installation(staging_dir)
                        if replacement_ready:
                            remove_installation(target_skill_dir)
                        if backup_dir and (backup_dir.exists() or backup_dir.is_symlink()):
                            backup_dir.rename(target_skill_dir)
                    except OSError as error:
                        recovery_error = error
                    # Recovery must not depend on an available/Unicode-capable terminal.
                    print(f"  {Colors.RED}✗{Colors.RESET} Failed to install {s_id}: {e}")
                    if recovery_error is not None:
                        print(f"  Recovery needs attention; original backup: {backup_dir}. {recovery_error}", file=sys.stderr)
                    continue

                manifest = updated
                installed_count += 1
                total_installed += 1
                if backup_dir:
                    try:
                        remove_installation(backup_dir)
                    except OSError as cleanup_error:
                        print(f"  Warning: installation saved; old backup retained at {backup_dir}: {cleanup_error}", file=sys.stderr)
                print(f"  {Colors.GREEN}✓{Colors.RESET} {s_id} ({mode_label})")

            print(f"\n{Colors.GREEN}{Colors.BOLD}✓ Successfully installed {installed_count} skill(s) into {dest_dir}.{Colors.RESET}")

    if total_installed == 0 or total_failed > 0:
        sys.exit(1)


def cmd_uninstall(args):
    """Uninstall skill(s) from workspace or global configuration across AI agents."""
    dest_dirs = resolve_target_dirs(args.target, args.dest, getattr(args, 'is_global', False))
    to_remove = args.skill_ids
    if not to_remove:
        print(f"{Colors.RED}Specify skill ID(s) to uninstall.{Colors.RESET}")
        sys.exit(1)

    aliases = load_aliases()
    skills = load_index()
    skills_by_id = {s.get("id"): s for s in skills}

    total_removed = 0
    total_failed = 0

    for dest_dir in dest_dirs:
        dest_dir = dest_dir.resolve()
        with destination_lock(dest_dir):
            manifest = load_manifest(dest_dir)
            print(f"\n{Colors.BOLD}Uninstalling from {dest_dir}:{Colors.RESET}\n")
            removed_count = 0
            for raw_id in to_remove:
                clean_id = raw_id.strip()
                s_id = resolve_skill_id(clean_id, skills_by_id, aliases)

                receipt_key = None
                if s_id in manifest:
                    receipt_key = s_id
                elif clean_id in manifest:
                    receipt_key = clean_id
                elif s_id not in skills_by_id and clean_id not in skills_by_id:
                    # Legacy/removed catalog IDs may be addressed by a unique basename.
                    matches = [key for key, entry in manifest.items()
                               if manifest_target(key, entry) == clean_id or key.rsplit("/", 1)[-1] == clean_id]
                    if len(matches) == 1:
                        receipt_key = matches[0]

                if receipt_key is None:
                    print(f"  {Colors.RED}✗{Colors.RESET} {clean_id} has no matching VAS receipt; existing contents preserved.")
                    total_failed += 1
                    continue

                target_name = manifest_target(receipt_key, manifest[receipt_key])
                owners = target_owners(manifest, target_name)
                if owners != [receipt_key]:
                    print(f"  {Colors.RED}✗{Colors.RESET} Conflict: '{target_name}' has multiple recorded owners; nothing removed.")
                    total_failed += 1
                    continue
                target_skill_dir = dest_dir / target_name
                updated = {key: entry for key, entry in manifest.items() if key != receipt_key}

                if target_skill_dir.exists() or target_skill_dir.is_symlink():
                    backup_dir = temporary_slot(dest_dir, target_name, "remove")
                    moved = False
                    try:
                        # With a validated single-component name, only the last child
                        # can be a symlink. Rename/unlink never follow that link.
                        target_skill_dir.rename(backup_dir)
                        moved = True
                        save_manifest(dest_dir, updated)
                    except Exception as e:
                        if moved:
                            backup_dir.rename(target_skill_dir)
                        print(f"  {Colors.RED}✗{Colors.RESET} Error removing {clean_id}: {e}")
                        total_failed += 1
                        continue
                    manifest = updated
                    removed_count += 1
                    total_removed += 1
                    try:
                        remove_installation(backup_dir)
                    except OSError as cleanup_error:
                        print(f"  Warning: removed receipt; retained payload at {backup_dir}: {cleanup_error}", file=sys.stderr)
                        total_failed += 1
                    print(f"  {Colors.GREEN}✓{Colors.RESET} Removed {clean_id}")
                else:
                    save_manifest(dest_dir, updated)
                    manifest = updated
                    print(f"  {Colors.YELLOW}-{Colors.RESET} {clean_id} is not installed in {dest_dir}")
                    total_failed += 1

            print(f"\n{Colors.GREEN}Removed {removed_count} skill(s) from {dest_dir}.{Colors.RESET}\n")

    if total_removed == 0 or total_failed > 0:
        sys.exit(1)


def cmd_status(args):
    """Show currently installed skills across target AI agents."""
    dest_dirs = resolve_target_dirs(args.target, args.dest, getattr(args, 'is_global', False))

    for dest_dir in dest_dirs:
        dest_dir = dest_dir.resolve()
        manifest = load_manifest(dest_dir)
        print(f"\n{Colors.BOLD}Skills Status in:{Colors.RESET} {Colors.CYAN}{dest_dir}{Colors.RESET}\n")

        entries = [(key, manifest_target(key, entry), entry) for key, entry in manifest.items()]
        managed_names = {name for key, name, entry in entries}
        if dest_dir.exists():
            for item in sorted(dest_dir.iterdir()):
                if item.name.startswith("."):
                    continue
                if item.name not in managed_names and (item / "SKILL.md").is_file():
                    entries.append((item.name, item.name, {}))

        if not entries:
            print(f"  {Colors.YELLOW}No skills currently installed.{Colors.RESET}")
            print(f"  Install some with: ./vas install <skill_id> --target {args.target}")
        else:
            rows, counts = [], {"installed": 0, "missing": 0, "broken-link": 0}
            for skill_id, name, entry in sorted(entries, key=lambda row: (row[0], row[1])):
                target = dest_dir / name
                state = ("broken-link" if target.is_symlink() and not target.exists()
                         else "installed" if (target / "SKILL.md").is_file() else "missing")
                counts[state] += 1
                rows.append((skill_id, name, entry, target.is_symlink(), state))
            print(f"  Total installed: {Colors.GREEN}{counts['installed']}{Colors.RESET}; "
                  f"missing: {counts['missing']}; broken-link: {counts['broken-link']}\n")
            for skill_id, name, entry, is_link, state in rows:
                mode = "symlink" if is_link or entry.get("mode") == "link" else "copied"
                tag = f"[{state}] [{mode}]"
                cat = entry.get("category", "")
                cat_label = f"[{cat}]" if cat else ""
                print(f"  - {Colors.BOLD}{skill_id:<32}{Colors.RESET} {tag} "
                      f"{Colors.DIM}{cat_label} ({name}){Colors.RESET}")
        print()


def cmd_doctor(args):
    from vas_core.doctor import diagnose, display
    from vas_core.trust import load

    root = Path(args.path).expanduser().resolve()
    if not root.is_dir():
        raise ValueError(f"Not a project directory: {root}")
    targets = {key: path for key, (path, _, _) in AGENT_TARGET_MAP.items() if path}
    catalog = {skill["id"]: REPO_ROOT / skill["path"] for skill in load_index()}
    report = diagnose(root, targets, args.target, catalog, load_packs(), load(REPO_ROOT))
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        display(report, args.lang, args.explain)
    if args.strict and report["issues"]:
        sys.exit(1)


def cmd_init(args):
    """Initialize the current working directory as an Antigravity workspace with .agents/skills."""
    target_dir = Path(".agents/skills").resolve()
    target_dir.mkdir(parents=True, exist_ok=True)
    meta_skill_dir = target_dir / "vie-agentic-skill"

    # Avoid writing through symlinks into catalog repository
    if meta_skill_dir.is_symlink():
        meta_skill_dir.unlink()
    meta_skill_dir.mkdir(parents=True, exist_ok=True)

    meta_skill_md = meta_skill_dir / "SKILL.md"
    if meta_skill_md.is_symlink():
        meta_skill_md.unlink()

    # Space-safe quoting for REPO_ROOT / vas.py
    vas_path = REPO_ROOT / "vas.py"
    vas_cmd = f'"{vas_path}"'

    content = f"""---
name: vie-agentic-skill
description: >-
  Use this skill to search, inspect, and install curated agentic skills from the
  Vie Agentic Skill (VAS) catalog into this Antigravity project.
---

# Vie Agentic Skill (VAS)

This workspace is enabled with Vie Agentic Skill catalog.

## Commands

Search skills:
`python3 {vas_cmd} search <keyword>`

Install a skill to this workspace:
`python3 {vas_cmd} install <skill_id> --target workspace`

List categories:
`python3 {vas_cmd} categories`
"""
    with open(meta_skill_md, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"\n{Colors.GREEN}{Colors.BOLD}✓ Antigravity workspace initialized!{Colors.RESET}")
    print(f"  Created: {Colors.CYAN}{target_dir}{Colors.RESET}")
    print(f"  Installed meta-skill: {Colors.BOLD}vie-agentic-skill{Colors.RESET}\n")


def cmd_sync(args):
    """Rebuild skills_index.json and docs/skills.min.json from the skills directory."""
    print(f"\n{Colors.BOLD}Scanning skills directory to rebuild index...{Colors.RESET}")
    scanned = scan_skills_locally()
    print(f"Scanned {len(scanned)} skills.")

    try:
        with open(INDEX_FILE, "w", encoding="utf-8") as f:
            json.dump(scanned, f, indent=2, ensure_ascii=False)
        print(f"{Colors.GREEN}✓ Successfully saved {INDEX_FILE}{Colors.RESET}")
    except Exception as e:
        print(f"{Colors.RED}✗ Error writing index: {e}{Colors.RESET}")
        sys.exit(1)

    min_file = REPO_ROOT / "docs" / "skills.min.json"
    if min_file.parent.exists():
        summaries, metadata = [], {}
        for skill in scanned:
            summary = {key: skill[key] for key in ("id", "name", "category", "tags", "risk", "has_scripts") if key in skill}
            text = skill["description"]
            summary["description"] = text if len(text) <= 72 else (text[:72].rsplit(" ", 1)[0] + "…")
            summaries.append(summary)
            metadata[skill["id"]] = {key: value for key, value in skill.items()
                                     if key not in summary or key == "description"}
        for output, rows in ((min_file, summaries), (min_file.with_name("skills.meta.json"), metadata)):
            with output.open("w", encoding="utf-8") as f:
                json.dump(rows, f, separators=(",", ":"), ensure_ascii=False)
            print(f"{Colors.GREEN}✓ Successfully saved {output}{Colors.RESET}")

    # Update CATALOG.md
    catalog_md = REPO_ROOT / "CATALOG.md"
    try:
        categories = {}
        for s in scanned:
            cat = s.get("category", "general")
            categories.setdefault(cat, []).append(s)

        lines = [
            "# Vie Agentic Skill (VAS) - Catalog",
            "",
            f"Tổng hợp **{len(scanned):,}** kỹ năng Agentic tiêu chuẩn hóa, chia theo **{len(categories)}** danh mục chuyên biệt.",
            "",
            "| Danh mục | Số lượng | Lệnh cài đặt nhanh |",
            "| :--- | :---: | :--- |",
        ]
        for cat in sorted(categories.keys()):
            cnt = len(categories[cat])
            lines.append(f"| **{cat}** | {cnt} skills | `./vas install --category {cat} --target codex` |")

        lines.extend([
            "",
            "---",
            "",
            "## Chi Tiết Các Kỹ Năng",
            "",
        ])
        for cat in sorted(categories.keys()):
            lines.append(f"### {cat.upper()} ({len(categories[cat])} skills)")
            lines.append("")
            lines.append("| Skill ID | Rủi ro | Mô tả tóm tắt |")
            lines.append("| :--- | :---: | :--- |")
            for s in sorted(categories[cat], key=lambda x: x.get("id", "")):
                s_id = s.get("id")
                risk = s.get("risk", "safe")
                desc = s.get("description", "").replace("\n", " ")
                if len(desc) > 80:
                    desc = desc[:77] + "..."
                lines.append(f"| `{s_id}` | `{risk}` | {desc} |")
            lines.append("")

        with open(catalog_md, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        print(f"{Colors.GREEN}✓ Successfully generated {catalog_md}{Colors.RESET}\n")
    except Exception as e:
        print(f"{Colors.YELLOW}Warning: Could not update CATALOG.md: {e}{Colors.RESET}\n")


def main():
    parser = build_parser({
        "search": cmd_search,
        "list": cmd_list,
        "show": cmd_show,
        "categories": cmd_categories,
        "tags": cmd_tags,
        "packs": cmd_packs,
        "install": cmd_install,
        "uninstall": cmd_uninstall,
        "status": cmd_status,
        "doctor": cmd_doctor,
        "init": cmd_init,
        "sync": cmd_sync,
        "antigravity_guide": cmd_antigravity_guide,
    })
    args = parser.parse_args()
    if hasattr(args, "func"):
        try:
            args.func(args)
        except (ValueError, OSError) as error:
            parser.exit(1, f"Error: {error}\n")
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
