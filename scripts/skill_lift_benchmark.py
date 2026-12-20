"""Paired A/B Skill Lift Benchmark utilities for VAS 4.3 (stdlib only)."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
import math
import os
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
IGNORED_NAMES = {".DS_Store"}
IGNORED_DIRS = {"__pycache__"}


def _sha256_bytes(data: bytes) -> str:
    return sha256(data).hexdigest()


def _skill_dir(root: Path, skill_id: str) -> Path:
    if not skill_id or skill_id.startswith("/") or ".." in Path(skill_id).parts:
        raise ValueError(f"Unsafe skill_id: {skill_id!r}")
    path = (root / "skills" / skill_id).resolve()
    skills_root = (root / "skills").resolve()
    if not path.is_relative_to(skills_root) or not path.is_dir():
        raise ValueError(f"Skill directory not found: {skill_id!r}")
    return path


def skill_fingerprint(root: Path, skill_id: str) -> dict:
    """Compute a deterministic SHA-256 fingerprint for a skill payload."""
    base = _skill_dir(root, skill_id)
    records = []
    skill_md_bytes = 0
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = sorted(d for d in dirnames if d not in IGNORED_DIRS)
        for name in sorted(filenames):
            if name in IGNORED_NAMES:
                continue
            full = Path(dirpath) / name
            if full.is_symlink() or not full.is_file():
                continue
            rel = full.relative_to(base).as_posix()
            raw = full.read_bytes()
            if rel == "SKILL.md":
                skill_md_bytes = len(raw)
            executable = bool(full.stat().st_mode & 0o111)
            records.append([rel, _sha256_bytes(raw), executable])
    if not any(r[0] == "SKILL.md" for r in records):
        raise ValueError(f"SKILL.md missing for skill: {skill_id!r}")
    canonical = json.dumps(records, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    return {
        "skill_id": skill_id,
        "sha256": _sha256_bytes(canonical),
        "file_count": len(records),
        "skill_md_bytes": skill_md_bytes,
    }


def build_pair_prompts(root: Path, skill_id: str, task_brief: str, contract: str) -> dict:
    """Build matched Control (no skill) and Treatment (full SKILL.md) prompts."""
    if not task_brief.strip() or not contract.strip():
        raise ValueError("task_brief and contract must be non-empty")
    base = _skill_dir(root, skill_id)
    skill_md = (base / "SKILL.md").read_text(encoding="utf-8")
    control = (
        "VAS Skill Lift Benchmark (Control — no skill installed).\n"
        f"Task brief:\n{task_brief.strip()}\n"
        f"Submission contract:\n{contract.strip()}\n"
    )
    treatment = (
        "VAS Skill Lift Benchmark (Treatment — full SKILL.md provided).\n"
        f"Installed skill ({skill_id}) SKILL.md:\n"
        "---BEGIN SKILL.MD---\n"
        f"{skill_md.rstrip()}\n"
        "---END SKILL.MD---\n"
        f"Task brief:\n{task_brief.strip()}\n"
        f"Submission contract:\n{contract.strip()}\n"
    )
    control_bytes = control.encode("utf-8")
    treatment_bytes = treatment.encode("utf-8")
    return {
        "skill_id": skill_id,
        "control": control,
        "treatment": treatment,
        "control_sha256": _sha256_bytes(control_bytes),
        "treatment_sha256": _sha256_bytes(treatment_bytes),
        "prompt_overhead_bytes": len(treatment_bytes) - len(control_bytes),
        "fingerprint": skill_fingerprint(root, skill_id),
    }


def _validate_runs(label: str, runs: list[dict]) -> tuple[list[float], list[float], int]:
    if not isinstance(runs, list) or len(runs) < 3:
        raise ValueError(f"{label} must contain at least 3 attempts")
    rates: list[float] = []
    timings: list[float] = []
    timeouts = 0
    for idx, run in enumerate(runs):
        if not isinstance(run, dict):
            raise ValueError(f"{label}[{idx}] must be an object")
        seconds = run.get("seconds")
        if type(seconds) not in (int, float) or not math.isfinite(seconds) or seconds < 0:
            raise ValueError(f"{label}[{idx}].seconds must be a finite non-negative number")
        status = run.get("status", "scored")
        if status == "timeout":
            timeouts += 1
            rates.append(0.0)
            timings.append(float(seconds))
            continue
        if status != "scored":
            raise ValueError(f"{label}[{idx}].status must be 'scored' or 'timeout'")
        checks = run.get("checks")
        if not isinstance(checks, list) or not checks or not all(type(v) is int and v in (0, 1) for v in checks):
            raise ValueError(f"{label}[{idx}].checks must be a non-empty list of 0/1 ints")
        rates.append(sum(checks) / len(checks))
        timings.append(float(seconds))
    return rates, timings, timeouts


def compute_lift(control_runs: list[dict], treatment_runs: list[dict]) -> dict:
    """Compute paired Skill Lift metrics, ceiling warnings, and latency deltas."""
    c_rates, c_times, c_timeouts = _validate_runs("control_runs", control_runs)
    t_rates, t_times, t_timeouts = _validate_runs("treatment_runs", treatment_runs)
    c_pass = round(sum(c_rates) / len(c_rates), 4)
    t_pass = round(sum(t_rates) / len(t_rates), 4)
    lift_pct = round((t_pass - c_pass) * 100.0, 2)
    c_med = round(float(median(c_times)), 3)
    t_med = round(float(median(t_times)), 3)
    return {
        "control_attempts": len(c_rates),
        "treatment_attempts": len(t_rates),
        "control_pass_rate": c_pass,
        "treatment_pass_rate": t_pass,
        "skill_lift_pct": lift_pct,
        "control_median_seconds": c_med,
        "treatment_median_seconds": t_med,
        "latency_delta_seconds": round(t_med - c_med, 3),
        "negative_lift": t_pass < c_pass,
        "ceiling_warning": c_pass >= 0.95,
        "control_timeouts": c_timeouts,
        "treatment_timeouts": t_timeouts,
    }


def validate_report(root: Path, report: dict) -> list[str]:
    """Validate a VAS 4.3 Skill Lift report and return any stale skill IDs."""
    if not isinstance(report, dict) or report.get("schema") != 1:
        raise ValueError("Report must be a JSON object with schema == 1")
    attempts = report.get("attempts")
    if type(attempts) is not int or attempts < 3:
        raise ValueError("Report attempts must be an integer >= 3")
    pairs = report.get("pairs")
    if not isinstance(pairs, list) or not pairs:
        raise ValueError("Report must contain a non-empty 'pairs' list")

    stale_skills: list[str] = []
    seen = set()
    for idx, pair in enumerate(pairs):
        if not isinstance(pair, dict):
            raise ValueError(f"pairs[{idx}] must be an object")
        skill_id = pair.get("skill_id")
        task_id = pair.get("task_id")
        if not isinstance(skill_id, str) or not isinstance(task_id, str) or not skill_id or not task_id:
            raise ValueError(f"pairs[{idx}] requires non-empty skill_id and task_id")
        key = (skill_id, task_id)
        if key in seen:
            raise ValueError(f"Duplicate pair entry: {key}")
        seen.add(key)

        c_model = pair.get("control_model")
        t_model = pair.get("treatment_model")
        if not isinstance(c_model, str) or not c_model.strip() or c_model != t_model:
            raise ValueError(f"pairs[{idx}] must lock identical control_model and treatment_model")

        for field in ("control_sha256", "treatment_sha256", "skill_sha256"):
            digest = pair.get(field)
            if not isinstance(digest, str) or len(digest) != 64:
                raise ValueError(f"pairs[{idx}].{field} must be a 64-char SHA-256 hex digest")

        if pair["control_sha256"] == pair["treatment_sha256"]:
            raise ValueError(f"pairs[{idx}] control and treatment prompt hashes must differ")

        control_runs = pair.get("control_runs")
        treatment_runs = pair.get("treatment_runs")
        if len(control_runs or []) != attempts or len(treatment_runs or []) != attempts:
            raise ValueError(f"pairs[{idx}] run counts must equal report attempts ({attempts})")
        compute_lift(control_runs, treatment_runs)

        live = skill_fingerprint(root, skill_id)
        if live["sha256"] != pair["skill_sha256"] and skill_id not in stale_skills:
            stale_skills.append(skill_id)
    return stale_skills


def _safe_external_output(path: Path) -> Path:
    dest = path.resolve()
    if dest.is_relative_to(ROOT.resolve()):
        raise ValueError("Refusing to write private benchmark logs inside the repository")
    return dest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    prep = sub.add_parser("prepare", help="Write paired Control and Treatment prompts outside the repo")
    prep.add_argument("skill_id")
    prep.add_argument("output", type=Path)
    prep.add_argument("--brief", required=True)
    prep.add_argument("--contract", required=True)

    val = sub.add_parser("validate", help="Validate a report JSON and list stale skill IDs")
    val.add_argument("report", type=Path)

    summ = sub.add_parser("summarize", help="Print Skill Lift summary metrics from a report JSON")
    summ.add_argument("report", type=Path)

    args = parser.parse_args(argv)
    if args.command == "prepare":
        dest = _safe_external_output(args.output)
        dest.mkdir(parents=True, exist_ok=True)
        bundle = build_pair_prompts(ROOT, args.skill_id, args.brief, args.contract)
        (dest / "control.txt").write_text(bundle["control"], encoding="utf-8")
        (dest / "treatment.txt").write_text(bundle["treatment"], encoding="utf-8")
        meta = {k: v for k, v in bundle.items() if k not in ("control", "treatment")}
        (dest / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
        print(json.dumps(meta, indent=2))
        return 0

    report = json.loads(args.report.read_text(encoding="utf-8"))
    stale = validate_report(ROOT, report)
    if args.command == "validate":
        print(json.dumps({"valid": True, "stale_skills": stale}, indent=2))
        return 0

    rows = []
    for pair in report["pairs"]:
        metrics = compute_lift(pair["control_runs"], pair["treatment_runs"])
        rows.append({
            "skill_id": pair["skill_id"],
            "task_id": pair["task_id"],
            "stale": pair["skill_id"] in stale,
            **metrics,
        })
    print(json.dumps({"pairs": rows, "stale_skills": stale}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
