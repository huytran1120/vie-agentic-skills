# UI/UX & Design Engineering Blog Series Implementation Plan

> **Execution:** Follow this plan task-by-task within the user-authorized scope. Built under Jesse Vincent's Superpowers methodology.

**Goal:** Author and integrate a 3-article high-impact SEO & GEO blog series (Articles 52, 53, 54) covering the core pillars of Design Engineering: `design-taste-frontend`, `apple-design`, and `react-view-transitions`.

**Architecture:** Static HTML bilingual articles (VI/EN) conforming to VAS design standards, Schema.org BlogPosting metadata, internal link mesh across relevant catalog skills, and automated regression verification.

**Tech Stack:** Semantic HTML5, CSS3 Custom Properties, SVG Vector Infographics, Schema.org JSON-LD, Node.js test runner, Python unittest.

---

### Task 1: Article 52 — Design Taste & Chống "AI Slop"
**Files:**
- Create: `docs/blog/nang-tam-gu-tham-my-ui-ux-design-taste-frontend/index.html`
- Slug: `nang-tam-gu-tham-my-ui-ux-design-taste-frontend`
- Associated Skill: `design-taste-frontend`
- Focus: 1 section per screen 1440x900, asymmetric editorial layout, equal gutters, eliminating purple generic gradients and 3D clip-art.

### Task 2: Article 53 — Chuẩn hóa Apple Human Interface Guidelines 123-Page
**Files:**
- Create: `docs/blog/chuan-hoa-giao-dien-mobile-apple-hig/index.html`
- Slug: `chuan-hoa-giao-dien-mobile-apple-hig`
- Associated Skill: `apple-design`
- Focus: Ergonomic touch target >= 44x44pt, Safe Area insets (`env(safe-area-inset-*)`), Dynamic Island & Home Bar clearance, continuous curvature (Squircle) and Dynamic Type.

### Task 3: Article 54 — Vi tương tác & Hoạt họa React View Transitions
**Files:**
- Create: `docs/blog/hoat-hoa-vi-tuong-tac-react-view-transitions/index.html`
- Slug: `hoat-hoa-vi-tuong-tac-react-view-transitions`
- Associated Skill: `react-view-transitions`
- Focus: Native browser View Transitions API, 0 byte bundle size, interruptible spring physics, shared element transitions, avoiding sluggish 300ms+ linear CSS animations.

### Task 4: System Integration & Metadata Updates
**Files:**
- Modify: `docs/blog/index.html` (Add Article 52, 53, 54 cards)
- Modify: `docs/sitemap.xml` (Add 3 new canonical URLs)
- Modify: `tests/test_blog_pages.py` (Add 3 slugs to `SLUGS`, add skills to `LINKED_SKILLS`)

### Task 5: Comprehensive Verification
- Run `node --test tests/*.test.cjs`
- Run `python3 -m unittest discover -s tests -p "test_blog_pages.py"`
- Run `python3 -m unittest discover -s tests -p "test_pages_build.py"`
- Run `python3 scripts/verify_vercel_ui.py` (Headless Chrome layout test)
- Check Vercel publication budget (< 1.5GB)

### Task 6: Production Git Commit & Push
- Run `git add .`
- Commit with author `huytran1120` (Zero bot co-authors)
- Push to GitHub `main`
