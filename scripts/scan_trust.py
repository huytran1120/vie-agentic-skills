"""Refresh public Trust summaries. Run separately from the stdlib-only site build."""
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
from datetime import datetime
from pathlib import Path
import argparse
import json
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.site_builder.flagship_skills import FLAGSHIP_SKILL_IDS
from scripts.site_builder.remix_data import WORKFLOWS
from scripts.site_builder.manifests import installation_manifests
from vas_core.trust import VERSION, digest, installed_digest, status


def scope():
    packs = json.loads((ROOT / "docs/packs.json").read_text())
    return sorted(set(FLAGSHIP_SKILL_IDS).union(
        *(entry["skills"] for entry in [*packs, *WORKFLOWS.values()])))


def scan(sid, manifest, folder):
    # Only publish summaries for exactly the bytes VAS distributes.
    with tempfile.TemporaryDirectory() as temp:
        dest = Path(temp) / sid
        for item in manifest["files"]:
            src = ROOT / manifest["source_path"] / item["path"]
            copy = dest / item["path"]
            copy.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, copy)
        fingerprint = digest(manifest["files"])
        if installed_digest(dest) != fingerprint:
            raise ValueError(f"The installation payload changed while staging {sid}")
        path = folder / (sid + ".json")
        path.parent.mkdir(parents=True, exist_ok=True)
        result = subprocess.run(["skillspector", "scan", str(dest), "--no-llm", "--format", "json",
                                 "--output", str(path)], timeout=1800, cwd=temp,
                                stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        # Exit 1 is a valid alert or inspection gap. Exit 2 is a failed scan.
        if result.returncode not in (0, 1):
            raise RuntimeError(f"Scan failed for {sid} (exit {result.returncode})")
        raw = json.loads(path.read_text())
        if Path(raw["skill"]["source"]).resolve() != dest.resolve():
            raise ValueError(f"Unexpected scan target for {sid}")
        raw["vas_digest"] = fingerprint
        path.write_text(json.dumps(raw))
        print(sid, raw["analysis_completeness"]["status"], len(raw["issues"]), flush=True)


def summarize(raw):
    meta = raw["metadata"]
    risk = raw["risk_assessment"]
    coverage = raw["analysis_completeness"]
    if (raw["execution_successful"] is not True or meta["skillspector_version"] != VERSION
            or meta["llm_requested"] is not False or meta["inference_usage"] or raw["suppressed_count"]):
        raise ValueError("Expected a successful, unsuppressed static scan with the pinned scanner")
    counts = Counter(item["severity"] for item in raw["issues"])
    if set(counts) - {"CRITICAL", "HIGH", "MEDIUM", "LOW", "INFO"}:
        raise ValueError("Unknown severity")
    return {
        "digest": raw["vas_digest"],
        "date": datetime.fromisoformat(raw["skill"]["scanned_at"]).date().isoformat(),
        "score": risk["score"], "recommendation": risk["recommendation"],
        "coverage": coverage["status"] if coverage["is_complete"] is True else "partial",
        "inspected": coverage["fully_inspected_files"], "total": coverage["total_components"],
        "scripts": meta["has_executable_scripts"],
        "findings": dict(sorted(counts.items())),
        "categories": sorted(set(item["category"] for item in raw["issues"])),
        "rules": sorted(set(item["id"] for item in raw["issues"])),
        "limits": sorted(set(item["reason_code"] for item in coverage["ledger_exceptions"])),
    }


def publish(folder, ids, output):
    entries = {sid: summarize(json.loads((folder / (sid + ".json")).read_text())) for sid in ids}
    print(dict(Counter(status(r) for r in entries.values())))
    doc = {"schema": 1, "scanner": VERSION, "skills": entries}
    output.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=3)
    parser.add_argument("--output", type=Path, default=ROOT / "data/trust.json")
    args = parser.parse_args()
    manifests = installation_manifests(ROOT)
    ids = scope()
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            list(pool.map(lambda sid: scan(sid, manifests[sid], folder), ids))
        publish(folder, ids, args.output)


if __name__ == "__main__":
    main()
