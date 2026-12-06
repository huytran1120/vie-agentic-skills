# 4-Article Mega SEO & GEO Batch (Articles 55-58) Implementation Plan

> **Execution:** Follow this plan task-by-task within the user-authorized scope. Built under Jesse Vincent's Superpowers methodology.

**Goal:** Author and integrate a 4-article mega SEO batch covering Superpowers methodology, Flat Editorial SVG diagramming, AI Search (GEO/AEO) optimization, and Vercel cloud cost optimization.

**Architecture:** Static HTML bilingual articles (VI/EN) conforming to VAS design standards, Schema.org BlogPosting metadata, internal link mesh across relevant catalog skills, and automated regression verification.

**Tech Stack:** Semantic HTML5, CSS3 Custom Properties, SVG Vector Infographics, Schema.org JSON-LD, Node.js test runner, Python unittest.

---

### Task 1: Article 55 — Phương pháp luận Superpowers cho AI Coding Agent
- Directory: `docs/blog/phuong-phap-luan-superpowers-cho-ai-coding-agent/`
- Slug: `phuong-phap-luan-superpowers-cho-ai-coding-agent`
- Associated Skill: `superpowers`
- Focus: Jesse Vincent's v7.0.2 software engineering methodology: Brainstorming, TDD, systematic debugging, subagents, and verification before completion.

### Task 2: Article 56 — Sơ đồ kiến trúc Flat Editorial SVG với diagram-design
- Directory: `docs/blog/ve-so-do-kien-truc-flat-editorial-svg-diagram-design/`
- Slug: `ve-so-do-kien-truc-flat-editorial-svg-diagram-design`
- Associated Skill: `diagram-design`
- Focus: Cathryn Lavery's 79.3k-star skill, "No Mermaid Slop", Flat Editorial SVG independent documents, Coral Accent nodes, golden 4/10 density.

### Task 3: Article 57 — Đón đầu AI Search (GEO / AEO): Perplexity & ChatGPT
- Directory: `docs/blog/toi-uu-hoa-ai-search-perplexity-chatgpt-geo-aeo/`
- Slug: `toi-uu-hoa-ai-search-perplexity-chatgpt-geo-aeo`
- Associated Skill: `ai-search-optimization`
- Focus: Generative Engine Optimization (GEO), Answer-First structure, source citation tables, Schema FAQ, beating traditional Google SEO.

### Task 4: Article 58 — Cắt giảm 40% chi phí Cloud và tối ưu hóa Vercel
- Directory: `docs/blog/cat-giam-chi-phi-cloud-va-toi-uu-vercel/`
- Slug: `cat-giam-chi-phi-cloud-va-toi-uu-vercel`
- Associated Skill: `vercel-optimize`
- Focus: Preventing Vercel Bill Shock, reducing Function Invocations, optimizing Fast Data Transfer, fluid compute, and ISR edge caching.

### Task 5: System Integration & Metadata Updates
- Modify: `docs/blog/index.html` (Add Article 55, 56, 57, 58 cards)
- Modify: `docs/sitemap.xml` (Add 4 new canonical URLs)
- Modify: `tests/test_blog_pages.py` (Add 4 slugs to `SLUGS`)

### Task 6: Comprehensive Verification & Publication
- Run `node --test tests/*.test.cjs`
- Run `python3 -m unittest discover -s tests -p "test_blog_pages.py"`
- Run `python3 -m unittest discover -s tests -p "test_pages_build.py"`
- Run `python3 scripts/verify_vercel_ui.py` (Headless Chrome layout test)
- Check Vercel publication budget (< 1.5GB)
- Git commit and push (Author `huytran1120`, zero bot co-authors)
