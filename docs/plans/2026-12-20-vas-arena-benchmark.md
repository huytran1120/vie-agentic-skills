# VAS Arena Benchmark Implementation Plan

> **Execution:** Follow this plan task-by-task within the user-authorized scope. If the installed environment provides an executing-plans skill, read it before use. This catalog entry does not bundle that dependency.

**Goal:** Publish an auditable first sample for 10 Remix briefs × Claude Code, Codex and Antigravity without metered API calls.

**Architecture:** Run three installed CLIs outside the repository. Use the same English briefs, skill descriptions, file contracts and deadlines. Capture the first outputs as inert source, test separately and publish receipts and observations. Build bilingual static pages on the existing Vercel deployment, separate from private scores.

**Tech Stack:** Python standard library, local CLI processes, Chrome, FFmpeg, Manim CE and the existing static site builder.

---

### 1. Freeze the experiment
- Add tests in `tests/test_arena_benchmark.py` for 30 unique cases, shared prompt hashes and a video fixture. Start with a missing-module failure.
- Implement `scripts/arena_benchmark.py` with offline prompt preparation, explicit CLI choices, bounded subprocesses and local-only Claude endpoint. Use ChatGPT login for Codex and quota-only mode for Antigravity. No automatic cloud fallback.
- Run each case once after confirming CLI availability. Keep raw logs, auth, paths and private IDs outside Git. Keep the identical response contract explicit. Distinguish infrastructure errors from evaluated outputs.

### 2. Review and publish
- Save public source, timing, model and checks under `data/arena-benchmark/`. Inspect every file before execution or publication. Isolate output execution. Record failures and avoid extrapolating from one sample.
- Generate bilingual results with `scripts/site_builder/benchmark.py`, link from `scripts/site_builder/arena.py`, and extend `docs/arena.css` and `README.md`. Include source links, scores, exact briefs, protocol and limitations. Avoid executable user content on the VAS origin.
- Validate all IDs, prompt and artifact integrity, score evidence and summary arithmetic in tests. Keep static budget and existing personal scores intact.

### 3. Release
- Run `python3 scripts/check_publication.py --write`, `python3 scripts/build_pages.py`, Node and Python checks and `python3 scripts/verify_vercel_ui.py` on the staged release. Review both languages, themes and mobile widths. Inspect the scoped diff.
- Commit as huytran1120, push main, check Git SHA and production deployment, then verify live pages and published evidence.
