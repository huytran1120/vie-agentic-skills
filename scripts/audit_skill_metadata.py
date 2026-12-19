"""Print provenance gaps and reject incomplete additions since a Git base."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def gaps(row):
    missing = []
    repo = row.get("source_repo", "").removeprefix("https://github.com/").rstrip("/")
    local = row.get("source") in ("local", "self") and not repo
    if local:
        if not row.get("author", "").strip():
            missing.append("author")
    else:
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", repo):
            missing.append("source_repo")
        if not re.fullmatch("[a-f0-9]{40}", row.get("source_revision", "")):
            missing.append("source_revision")
    if row.get("license", "").strip().lower() in ("", "unknown", "none", "null", "noassertion"):
        missing.append("license")
    return missing


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", help="Enforce on newly added IDs vs this commit")
    parser.add_argument("--details", action="store_true", help="Print unresolved IDs as JSON lines")
    args = parser.parse_args()
    rows = json.loads((ROOT / "skills_index.json").read_text(encoding="utf-8"))
    previous = None
    if args.base and args.base != "0" * 40:
        if not re.fullmatch("[a-f0-9]{40}", args.base):
            parser.error("Expected a full Git commit SHA")
        previous = {s["id"] for s in json.loads(subprocess.check_output(
            ["git", "show", args.base + ":skills_index.json"], cwd=ROOT))}
    failed = False
    counts = {}
    for row in rows:
        missing = gaps(row)
        for key in missing:
            counts[key] = counts.get(key, 0) + 1
        if missing and args.details:
            print(json.dumps(dict(id=row["id"], missing=missing,
                                  license_source=row.get("license_source"))))
        if missing and previous is not None and row["id"] not in previous:
            print(f"New skill {row['id']} missing {', '.join(missing)}", file=sys.stderr)
            failed = True
    print(f"{len(rows)} skills. Metadata gaps: {counts}", file=sys.stderr)
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
