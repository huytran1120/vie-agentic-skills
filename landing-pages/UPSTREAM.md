# Upstream Landing Pages Source

All 36 Next.js landing-page templates under `landing-pages/` (34 templates) and
`community/` (`inkling`, `lull`) are imported from:

- Repository: https://github.com/ln-dev7/landing-pages
- Pinned commit: `d02b9877e9a98d4b8f2a6957c9a1c037e46d560a`
- License: MIT (see `LICENSE` — Copyright (c) 2026 LN, https://lndev.me)

Static exports for self-hosted VAS demos are built into
`docs/demos/landing-pages/sites/<slug>/` via:

```bash
node scripts/build_landing_page_demos.mjs
```

The build runs in isolated temporary directories so the upstream source in
`landing-pages/` and `community/` remains unmodified.
