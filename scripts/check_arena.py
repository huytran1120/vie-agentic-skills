"""Reproduce Arena installation checks locally. No models or skill scripts run."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from site_builder.arena import AGENTS, WORKFLOWS, evidence_matches

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "data/arena-setup.json"


def check_install(slug, skills, target, folder):
    with TemporaryDirectory(prefix="vas-arena-") as tmp:
        subprocess.run([sys.executable, str(ROOT / "vas.py"), "install", *skills,
                        "--target", target, "--mode", "link"], cwd=tmp, check=True,
                       stdout=subprocess.DEVNULL, timeout=60)
        dest = Path(tmp) / folder
        receipt = json.loads((dest / ".vas-manifest.json").read_text())
        if set(receipt) != set(skills):
            raise ValueError(f"{slug}/{target}: unexpected receipt keys")
        verified = []
        for sid in skills:
            link = dest / sid
            source = (ROOT / "skills" / sid).resolve()
            if (not link.is_symlink() or link.resolve(strict=True) != source
                    or not (link / "SKILL.md").is_file() or receipt[sid]["mode"] != "link"
                    or receipt[sid]["target_name"] != sid or Path(receipt[sid]["source"]).resolve() != source):
                raise ValueError(f"{slug}/{target}: installation mismatch for {sid}")
            verified.append(sid)
        return {"workflow": slug, "target": target, "folder": folder, "linked": verified}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Update the portable installation report")
    args = parser.parse_args()
    results = {"mode": "link", "checks": [
        check_install(slug, task["skills"], target, folder)
        for slug, task in WORKFLOWS.items() for _, target, folder in AGENTS
    ]}
    if not evidence_matches(results):
        raise SystemExit("Incomplete Arena results")
    if args.write:
        REPORT.write_text(json.dumps(results, indent=2) + "\n")
    elif json.loads(REPORT.read_text()) != results:
        raise SystemExit("Arena setup report differs. Review the change before regenerating.")
    print(f'{len(results["checks"])} VAS link installs verified. No agent outputs evaluated.')


if __name__ == "__main__":
    main()
