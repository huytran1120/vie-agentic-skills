# VAS 4.3 — Skill Lift Benchmark

## Purpose

`VAS Arena Benchmark` (`data/arena-benchmark/results.json`) compared **three different CLI/model setups** using one-shot attempts (`attempts = 1`) and short 3-line skill descriptions. On the 10 Remix tasks, frontier setups hit a **ceiling effect** (`codex: 40/40`, `antigravity: 39/40`), which measures model capability rather than the incremental value of installing a `SKILL.md` runbook.

**VAS 4.3 — Skill Lift Benchmark** introduces a **paired A/B evaluation protocol** on a **single locked model/CLI** per experiment:

$$\text{Skill Lift} = \text{PassRate}_{\text{treatment (full SKILL.md)}} - \text{PassRate}_{\text{control (no skill)}}$$

## Core Design

1. **Paired A/B Isolation (`scripts/skill_lift_benchmark.py`):**
   - **Control:** Task brief + exact submission contract, zero skill instructions.
   - **Treatment:** Identical task brief + identical submission contract + full `skills/<skill_id>/SKILL.md` body.
   - Tracks `control_sha256`, `treatment_sha256`, and `prompt_overhead_bytes`.
2. **Repeated Trials (`attempts >= 3`):**
   - Eliminates single-shot noise and tracks timeouts separately.
   - Computes `control_pass_rate`, `treatment_pass_rate`, `skill_lift_pct`, and `latency_delta_seconds`.
3. **Explicit Guardrails Against Bad Benchmarks:**
   - **`ceiling_warning`:** Automatically flags any task where `control_pass_rate >= 0.95` (task too easy to measure lift meaningfully).
   - **`negative_lift`:** Explicitly flags when adding a `SKILL.md` hurts pass rate relative to baseline (bloated or distracting context).
4. **Staleness Fingerprinting (Consistent with VAS 4.1 Trust):**
   - Computes a deterministic SHA-256 fingerprint across every file in `skills/<skill_id>/` (relative path, file SHA-256, executable flag — excluding `.DS_Store` and `__pycache__`).
   - Whenever any skill file changes after a benchmark run, `validate_report()` flags the skill ID in `stale_skills` rather than silently publishing outdated scores.
5. **Zero External Dependencies & Privacy:**
   - Python 3.11+ standard library only.
   - Refuses to write raw private CLI logs inside the repository.

## Usage

```bash
# Prepare paired Control vs Treatment prompts outside the repo
python3 scripts/skill_lift_benchmark.py prepare <skill_id> /tmp/lift-run \
  --brief "Task description..." \
  --contract "Output contract..."

# Validate a completed report and detect stale skill fingerprints
python3 scripts/skill_lift_benchmark.py validate /tmp/lift-run/report.json

# Print a concise Skill Lift summary table
python3 scripts/skill_lift_benchmark.py summarize /tmp/lift-run/report.json
```

## Release Boundaries

- This MVP ships the **auditable runner, fingerprint validator, and unit tests** with **zero fabricated benchmark scores**.
- Publish static `/arena/skill-lift/` pages only after capturing real paired runs (`attempts >= 3` on a locked model) and reviewing all outputs independently.
- Never claim a skill improves performance without a current, non-stale fingerprint matching the installed payload.
