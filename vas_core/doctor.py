"""Read-only workspace diagnostics. Inspect known markers, never execute project code."""
import json
import os
import re
import shlex
import subprocess
import sys

from .transactions import MANIFEST_NAME, load_manifest, manifest_target
from . import trust

# Each match records evidence for a skill and, where relevant, a broader starter pack.
MARKERS = {
    "package.json": ("Node.js", None, None),
    "tsconfig.json": ("TypeScript", "typescript-expert", None),
    "next.config.*": ("Next.js", "nextjs-best-practices", "frontend-ui"),
    "tailwind.config.*": ("Tailwind CSS", "tailwind-design-system", "frontend-ui"),
    "pyproject.toml": ("Python", "python-testing-patterns", None),
    "requirements.txt": ("Python", "python-testing-patterns", None),
    "*.py": ("Python", "python-testing-patterns", None),
    "*.ipynb": ("Jupyter", "data-analysis-global", "data-analytics"),
    "Cargo.toml": ("Rust", "rust-pro", None),
    "go.mod": ("Go", "golang-pro", None),
    "Package.swift": ("Swift", "swift-concurrency-expert", None),
    "Dockerfile": ("Docker", "docker-expert", "devops-cloud"),
    "docker-compose.yml": ("Docker Compose", "docker-expert", "devops-cloud"),
    "compose.yaml": ("Docker Compose", "docker-expert", "devops-cloud"),
    "*.tf": ("Terraform", "terraform-infrastructure", "devops-cloud"),
    "vercel.json": ("Vercel", "vercel-deployment", None),
    "playwright.config.*": ("Playwright", "playwright", None),
    "index.html": ("HTML", "web-design-guidelines", "frontend-ui"),
    "sitemap.xml": ("Sitemap", "seo", "seo-content"),
}
DEPENDENCIES = {
    "next": ("Next.js", "nextjs-best-practices", "frontend-ui"),
    "react": ("React", "react-best-practices", "frontend-ui"),
    "vue": ("Vue", "web-design-guidelines", "frontend-ui"),
    "tailwindcss": ("Tailwind CSS", "tailwind-design-system", "frontend-ui"),
    "typescript": ("TypeScript", "typescript-expert", None),
    "express": ("Express", "nodejs-backend-patterns", "backend-api"),
    "@playwright/test": ("Playwright", "playwright", None),
    "remotion": ("Remotion", "remotion-best-practices", "video-creator"),
}
INSTRUCTIONS = ("AGENTS.md", "CLAUDE.md", "GEMINI.md", ".cursorrules", ".github/copilot-instructions.md")
LIMIT = 1024 * 1024


def regular(path):
    return not path.is_symlink() and path.is_file()


def dependencies(name, content):
    if name == "package.json":
        package = json.loads(content)
        if not isinstance(package, dict):
            raise ValueError("invalid package")
        for section in ("dependencies", "devDependencies", "peerDependencies"):
            items = package.get(section, {})
            if not isinstance(items, dict):
                raise ValueError("invalid dependencies")
            for key, rule in DEPENDENCIES.items():
                if key in items:
                    yield rule, f"{name} → {section}.{key}"
        return

    # Recognize requirement names, quoted TOML arrays and Poetry keys without importing a project.
    start = r"""(?im)(?:^[ \t]*|[\[,]\s*)["']?"""
    end = r"""(?=[\[\s<>=!~"']|$)"""
    for key, skill in (("fastapi", "fastapi-pro"), ("django", "django-pro")):
        if re.search(start + key + end, content):
            yield (key, skill, "backend-api"), f"{name} → {key}"


def detect(root, issues):
    evidence = {}

    def add(rule, reason):
        evidence.setdefault(rule, []).append(reason)

    for name, label in ((".git", "Git"), ("tests", "tests/")):
        path = root / name
        if not path.is_symlink() and (path.is_dir() or (name == ".git" and path.is_file())):
            add((label, None, None), name)
    for path in sorted(root.glob("*.xcodeproj")):
        if not path.is_symlink() and path.is_dir():
            add(("Xcode", "ios-developer", "mobile-ios"), path.name)
            break
    for pattern, rule in MARKERS.items():
        for path in sorted(root.glob(pattern)):
            if regular(path):
                add(rule, path.name)
                break

    for name in ("package.json", "requirements.txt", "pyproject.toml"):
        path = root / name
        if not regular(path):
            continue
        try:
            if path.stat().st_size > LIMIT:
                raise ValueError("oversize")
            content = path.read_text(encoding="utf-8-sig")
            for rule, reason in dependencies(name, content):
                add(rule, reason)
        except (OSError, ValueError, RecursionError):
            issues.append({"code": "unreadable-config", "path": name})

    github = root / ".github"
    workflows = github / "workflows"
    if not github.is_symlink() and not workflows.is_symlink() and workflows.is_dir():
        if any(regular(p) and p.suffix in (".yml", ".yaml") for p in workflows.iterdir()):
            add(("GitHub Actions", "github-actions", "devops-cloud"), ".github/workflows")
    for folder in (root, root / "docs"):
        if folder.is_symlink():
            continue
        blog = folder / "blog"
        if not blog.is_symlink() and regular(blog / "index.html"):
            add(("Blog", "seo", "seo-content"), str(blog.relative_to(root)))
    return evidence


def check_installation(path, mode, source):
    if not path.exists():
        return "broken-link" if path.is_symlink() else "missing-skill"
    if path.is_symlink() != (mode == "link"):
        return "mode-mismatch"
    if source is None or not regular(source / "SKILL.md"):
        return "unknown-skill"
    if path.is_symlink() and not path.samefile(source):
        return "wrong-link"
    local = path / "SKILL.md"
    if not regular(local):
        return "missing-runbook"
    if mode == "copy":
        original = source / "SKILL.md"
        if local.stat().st_size != original.stat().st_size or local.read_bytes() != original.read_bytes():
            return "copy-differs"
    return None


def inspect_skills(root, directory, catalog, issues, reports, scans):
    """Use receipt IDs for namespaced skills. Never trust receipt source paths."""
    try:
        manifest = load_manifest(directory)
    except (OSError, ValueError, RecursionError):
        issues.append({"code": "invalid-manifest", "path": str(directory.relative_to(root) / MANIFEST_NAME)})
        return None
    installed = set()
    owners = set()
    for sid, entry in manifest.items():
        name = manifest_target(sid, entry)
        path = directory / name
        if name in owners:
            code = "duplicate-owner"
        else:
            code = check_installation(path, entry["mode"], catalog.get(sid))
        owners.add(name)
        if code:
            issues.append({"code": code, "path": str(path.relative_to(root)), "skill": sid})
        if sid in reports:
            try:
                fingerprint = None if code else trust.installed_digest(path)
            except OSError:
                fingerprint = None
            scans[str(path.relative_to(root))] = trust.current(reports[sid], fingerprint)
        # Reserve occupied names even on errors. Never advise overwriting local changes.
        installed.add(sid)

    for path in sorted(directory.iterdir()):
        if path.name.startswith(".") or path.name in owners:
            continue
        if path.is_symlink() and not path.exists():
            issues.append({"code": "broken-link", "path": str(path.relative_to(root))})
            installed.add(path.name)
        elif path.is_symlink() or regular(path / "SKILL.md"):
            installed.add(path.name)
    return sorted(installed)


def diagnose(root, targets, target, catalog, packs, reports=None):
    issues = []
    scans = {}
    evidence = detect(root, issues)
    instructions = []
    for name in INSTRUCTIONS:
        path = root / name
        if not path.parent.is_symlink() and regular(path):
            instructions.append(name)
            if path.stat().st_size == 0:
                issues.append({"code": "empty-instructions", "path": name})

    folders = {}
    for relative in dict.fromkeys(targets.values()):
        directory = root / relative
        if directory.parent.is_symlink() or directory.is_symlink():
            issues.append({"code": "linked-directory", "path": str(relative)})
            folders[str(relative)] = None
        elif directory.is_dir():
            folders[str(relative)] = inspect_skills(root, directory, catalog, issues, reports or {}, scans)
        elif directory.exists():
            issues.append({"code": "invalid-directory", "path": str(relative)})
            folders[str(relative)] = None

    destination = str(targets[target])
    present = folders.get(destination, [])
    skills, bundles = {}, {}
    if present is not None:
        def available(sid):
            if sid not in catalog or sid in present:
                return False
            slot = root / destination / catalog[sid].name
            return not slot.is_symlink() and not slot.exists()

        for (_, skill, pack), reasons in evidence.items():
            if available(skill):
                skills.setdefault(skill, []).extend(reasons)
            if pack in bundles:
                bundles[pack]["evidence"].extend(reasons)
            elif pack in packs:
                members = packs[pack]["skills"]
                missing = [sid for sid in members if available(sid)]
                if missing and all(sid in catalog for sid in members):
                    bundles[pack] = {"missing": missing, "evidence": list(reasons)}
    return {
        "root": str(root), "target": target, "destination": destination,
        "stack": sorted({label for label, _, _ in evidence}),
        "instructions": instructions, "folders": folders,
        "trust": scans,
        "issues": issues, "skills": skills, "packs": bundles,
    }


ADVICE = {
    "invalid-manifest": ("Review the installation receipt", "Kiểm tra biên nhận cài đặt"),
    "unreadable-config": ("Check format, encoding and size (1 MiB max)", "Kiểm tra định dạng, mã hóa và kích thước (tối đa 1 MiB)"),
    "empty-instructions": ("Check empty instructions", "Kiểm tra tệp hướng dẫn trống"),
    "linked-directory": ("Skipped linked skills directory", "Bỏ qua thư mục skill qua liên kết"),
    "invalid-directory": ("Expected a directory", "Đường dẫn cần là thư mục"),
    "copy-differs": ("Compare local edits before updating", "So sánh thay đổi cục bộ trước khi cập nhật"),
    "unknown-skill": ("ID absent from local catalog", "ID chưa có trong thư viện local"),
    "duplicate-owner": ("Multiple IDs claim one folder", "Nhiều ID cùng trỏ vào một thư mục"),
    "mode-mismatch": ("Check recorded installation mode", "Kiểm tra chế độ cài trong biên nhận"),
    "wrong-link": ("Check link against this catalog", "Kiểm tra đích liên kết với kho hiện tại"),
    "broken-link": ("Check broken link", "Kiểm tra liên kết hỏng"),
    "missing-runbook": ("Check missing SKILL.md", "Kiểm tra tệp SKILL.md bị thiếu"),
    "missing-skill": ("Check missing installation", "Kiểm tra thư mục skill bị thiếu"),
}


def display(report, lang, explain):
    def label(en, vi):
        return vi if lang == "vi" else en

    print(f"VAS Doctor · {report['root']}")
    print(label("Detected", "Nhận diện"), "·", ", ".join(report["stack"]) or "—")
    print(label("Instructions", "Hướng dẫn"), "·", ", ".join(report["instructions"]) or "—")
    for path, entries in report["folders"].items():
        if entries:
            print(f"  {path} · {len(entries)} " + label("entries", "mục"))
    for path, scan in report["trust"].items():
        risk = f' · {label("Risk", "Rủi ro")} {scan["score"]}/100 · {scan["date"]}' if "score" in scan else ""
        print(f'  VAS Trust · {path} · {label(*trust.LABELS[scan["status"]])}{risk}')
    print(label("Issues", "Vấn đề"), "·", len(report["issues"]))
    for issue in report["issues"]:
        code = issue["code"]
        print(f"  [{code}] {issue['path']} · {label(*ADVICE[code])}")
    print(label("Recommendations", "Gợi ý"), "·", report["target"], "→", report["destination"])
    for skill, reasons in report["skills"].items():
        print("  " + skill + (" ← " + ", ".join(reasons) if explain else ""))
    for pack, info in report["packs"].items():
        print("  Pack " + pack + (" ← " + ", ".join(info["evidence"]) if explain else ""))
        if explain:
            print("    " + label("Missing", "Chưa cài") + " · " + ", ".join(info["missing"]))
    if report["skills"]:
        skill = next(iter(report["skills"]))
        command = [sys.executable, sys.argv[0], "show", skill]
        example = subprocess.list2cmdline(command) if os.name == "nt" else shlex.join(command)
        print(label("Inspect", "Xem chi tiết"), "·", example)
    elif not report["packs"]:
        print("  —")
