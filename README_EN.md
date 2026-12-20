# Vie Agentic Skill (VAS) — English Overview

> Full primary documentation is maintained in [README.md](README.md). Browse the English web interface at [vie-agentic-skills.vercel.app/?lang=en](https://vie-agentic-skills.vercel.app/?lang=en).

**Vie Agentic Skill (VAS)** is an open-source, zero-NPX catalog of modular `SKILL.md` playbooks (`agentskills.io` format) for **Claude Code, OpenAI Codex, Google Antigravity, Cursor, Windsurf, Cline, and GitHub Copilot CLI**.

## Key Features & English Entry Points

- **[VAS 3.0 Workflow Planner](https://vie-agentic-skills.vercel.app/?lang=en)** — Describe what you want to build locally in your browser to get a matched 3-skill recipe, CLI command, and SHA-256 verified agent setup prompt.
- **[VAS Remix (10 Interactive Workflows)](https://vie-agentic-skills.vercel.app/en/remix/)** — Live offline demos, downloadable starter files, before/after drafts, and one-click prompts across Manim, Frontend, Video Editing, Dashboard, Presentation, Motion Graphics, SEO Audit, Data Visualization, Portfolio, and App Store Screenshots.
- **[VAS Arena](https://vie-agentic-skills.vercel.app/en/arena/)** — Side-by-side local evaluation scorecards comparing Claude Code, Codex, and Antigravity on 10 shared Remix briefs with JSON export/import.
- **[VAS Arena Benchmark (30 First-Answer Trials)](https://vie-agentic-skills.vercel.app/en/arena/benchmark/)** — Auditable prompts, inert source outputs, generation times, and 4-criteria observations across 10 tasks ([reproduction protocol](docs/arena-benchmark.md)).
- **[10 Role-Based Starter Packs](https://vie-agentic-skills.vercel.app/en/packs/)** — Install five curated skills per role (`frontend-ui`, `backend-api`, `devops-cloud`, `security-audit`, `seo-content`, `video-creator`, `indie-saas`, `mobile-ios`, `data-analytics`, `ai-research`) in one command.
- **[Topic & Agent Hubs](https://vie-agentic-skills.vercel.app/en/hub/)** · **[SKILL.md Validator](https://vie-agentic-skills.vercel.app/en/tools/skill-validator/)** · **[English Engineering Guides](https://vie-agentic-skills.vercel.app/en/blog/)**

## Quickstart (Zero NPX — Python 3 Only)

```bash
git clone https://github.com/huytran1120/vie-agentic-skills.git
cd vie-agentic-skills

# Search and inspect skills
./vas search playwright
./vas show webapp-testing

# Install a skill or a 5-skill starter pack (symlink mode)
./vas install webapp-testing --target codex --mode link
./vas install --pack frontend-ui --target claude --mode link

# Diagnose an external project (read-only) and get stack-matched skill recommendations
./vas doctor "/path/to/your-project" --target antigravity --lang en --explain
```

See [README.md](README.md) and [CATALOG.md](CATALOG.md) for complete CLI options, license attribution, and security review guidelines.

### Try VAS Studio

Open a Remix template in Studio and save it as a project. Change the handoff
agent, record progress and download a JSON backup. Open a Memory export from
`./vas memory export --format json --output context.json` to select rules for
this session. Projects stay in the browser for each site address. Preview data is separate.
