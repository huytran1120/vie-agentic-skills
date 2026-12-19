# VAS growth implementation plan

> **Execution:** Follow this plan task-by-task within the user-authorized scope.

**Goal:** Help visitors choose, install and revisit trusted skills while keeping the static artifact below 600 MB.

**Architecture:** Share curated JSON between CLI and the static generator. Keep GitHub commit-pinned manifests authoritative and all personal selections local.

**Tech Stack:** Python standard library, native JS, HTML, CSS, GitHub Actions, Vercel Git integration.

---

## 1. Publication and maintenance
- Measure _site and team Storage separately. Inventory retained deployments and protect production and rollback. Confirm before irreversible cleanup.
- Test scripts/build_pages.py against fixtures with large binary assets and unpublished changes. Keep local demos usable, preserve full manifests and SHA-256, route heavy media through revision-pinned URLs. Run python3 scripts/build_pages.py and check total bytes under 600000000.
- Extract catalog, blog, flagship_skills, manifests and sitemap modules under scripts. Keep public helpers and direct CLI invocation working.
- Update README.md and AGENTS.md counts. Add CI checks in .github/workflows/test.yml against new large media and stale counts.
## 2. Discovery
- Add 10 packs in docs/packs.json, test ./vas install --pack frontend-ui --dest in a temporary directory, retain transaction safety. Generate bilingual pages with canonicals, sitemap and internal links.
- Add stack matcher, local favorites, share/export, revision changes, comparison and per-agent GitHub feedback via docs/index.html, docs/catalog.js and generated skill pages. Test language, agent, links and keyboard.
- Slim docs/skills.min.json, retain search quality and deferred runbooks. Generate api/categories/*.json and registry links in llms.txt. Compare transfer sizes.
## 3. Acquisition and retention
- Export GSC queries/pages, select high-impression CTR <2% pages in positions 8–20, review titles, descriptions and internal links. Track clicks and CTR after 28 days.
- Publish a reproducible Skill Showdown with disclosed evaluator scope and weekly picks through docs/blog/index.html and both feeds. Draft community posts with disclosure.
- Keep the existing Vercel domain. Local commits and draft outreach only.
## 4. Verification
Run python3 -m unittest discover -s tests and python3 scripts/verify_vercel_ui.py sequentially, review mobile/desktop, check git diff --cached --check. Commit scoped files. For authorized releases verify GitHub SHA, Vercel alias, public pages, registry, runbook and install manifest.
