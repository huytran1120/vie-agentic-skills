"""Only VAS-maintained reviews of an exact local tree can produce review badges."""
from datetime import date
import hashlib
import json
import re


def tree_revision(directory):
    digest = hashlib.sha256()
    for path in sorted(directory.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"Cannot bind a review to a symbolic link: {path}")
        if path.is_dir():
            continue
        if not path.is_file():
            raise ValueError(f"Unexpected file type: {path}")
        digest.update(path.relative_to(directory).as_posix().encode() + b"\0")
        with path.open("rb") as stream:
            content = hashlib.sha256()
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                content.update(block)
            digest.update(content.digest())
    return digest.hexdigest()


def complete_provenance(root, skills):
    # Use only recorded import evidence, never today's branch head.
    manifest = root / "data" / "glorious-skills-import.json"
    batch = json.loads(manifest.read_text(encoding="utf-8")) if manifest.exists() else {}
    imported = set(batch.get("imported_skills", []))
    pin = "f50704da7f6f3fd4018f0afbd9d158de7b7170f6"
    for row in skills:
        if row.get("source_revision"):
            continue
        repo = row.get("source_repo", "").removeprefix("https://github.com/").rstrip("/")
        if (repo == batch.get("upstream_repo") == "SDF-01/GloriousAgentSkills"
                and batch.get("revision") == pin[:8] and row["id"] in imported):
            row["source_revision"] = pin
            continue
        match = re.fullmatch(r"https://github.com/([\w.-]+/[\w.-]+)/(?:tree|blob)/([0-9a-f]{40})(?:/.*)?",
                             row.get("source", ""))
        if match and (not repo or match[1].lower() == repo.lower()):
            row.setdefault("source_repo", match[1])
            row["source_revision"] = match[2]


def apply_reviews(root, skills):
    complete_provenance(root, skills)
    ledger = root / "data" / "skill-reviews.json"
    if not ledger.is_file():
        return
    rows = json.loads(ledger.read_text(encoding="utf-8"))
    by_id = {s["id"]: s for s in skills}
    if not isinstance(rows, dict) or set(rows) - by_id.keys():
        raise ValueError("Invalid VAS review ledger or unknown skill ID")
    for sid, review in rows.items():
        if not isinstance(review, dict) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(review.get("last_reviewed"))):
            raise ValueError(f"Invalid review date for {sid}")
        day = date.fromisoformat(review["last_reviewed"])
        revision = str(review.get("reviewed_revision", ""))
        if not re.fullmatch("[a-f0-9]{64}", revision) or day > date.today():
            raise ValueError(f"Invalid VAS review for {sid}")
        skill = by_id[sid]
        if revision == tree_revision(root / skill["path"]):
            skill.update(review_status="reviewed", last_reviewed=day.isoformat(),
                         reviewed_revision=revision)
