#!/usr/bin/env python3
"""Stage the Vercel website with content-versioned CSS and script URLs."""

from datetime import datetime, timezone
from email.utils import format_datetime
from hashlib import sha256
from html import escape, unescape
from html.parser import HTMLParser
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import struct
import subprocess
from urllib.parse import quote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = "huytran1120/vie-agentic-skills"
PRIMARY_ORIGIN = "https://vie-agentic-skills.vercel.app/"
EXCLUDED = {"__pycache__", ".DS_Store"}
PAGES_LIMIT_BYTES = 1_000_000_000

SEO_HUBS = (
    {
        "slug": "thiet-ke-ui-ux",
        "en_slug": "ui-ux-design",
        "kind": "domain",
        "og": "assets/og/og-ui-design.png",
        "title_vi": "AI Agent Skills Thiết kế UI/UX & Frontend — VAS",
        "title_en": "UI/UX & Frontend Design AI Agent Skills — VAS",
        "h1_vi": "AI Agent Skills cho Thiết kế UI/UX & Frontend",
        "h1_en": "AI Agent Skills for UI/UX & Frontend Design",
        "desc_vi": "Tổng hợp skill thiết kế giao diện chuẩn chuyên nghiệp cho Claude Code, Cursor, Codex: Refactoring UI, Apple HIG, Logo SVG, Stitch và Micro-Interactions.",
        "desc_en": "Curated UI/UX and design-system agent skills for Claude Code, Cursor and Codex: Refactoring UI, Apple HIG, SVG logo craft, Stitch and micro-interactions.",
        "categories": {"design", "frontend", "web-development", "ui-ux", "mobile"},
        "featured_ids": ("refactoring-ui", "apple-design", "logo-design", "make-interfaces-feel-better", "diagram-design", "frontend-design", "senior-frontend", "ui-ux-pro-max", "impeccable", "generate-design", "shadcn-ui", "extract-design-md", "taste-design", "heydamir-unslop", "animate", "choreograph", "gestures", "hairline-create", "anatomy", "anatomy-reveal", "motion-design"),
        "blogs": ("top-ai-agent-skills-cho-thiet-ke-ui-ux-chuyen-nghiep", "thiet-ke-ui-ux-chuan-apple-hig-voi-ai-agent", "thiet-ke-ui-tu-prompt-den-code-voi-google-stitch", "thiet-ke-ui-voi-ai-10-repo-github"),
    },
    {
        "slug": "video-motion-ai",
        "kind": "domain",
        "og": "assets/og/og-video-motion.png",
        "title_vi": "AI Agent Skills Làm Video, Motion & Animation — VAS",
        "title_en": "Video, Motion Graphics & Animation AI Skills — VAS",
        "h1_vi": "AI Agent Skills cho Video, Motion Graphics & Animation",
        "h1_en": "AI Agent Skills for Video, Motion Graphics & Animation",
        "desc_vi": "Kho skill sản xuất video bằng code cho AI coding agents: Remotion, Manim 3b1b, Motion Prompt 192 hiệu ứng Canvas 2D, Video Shotcraft, FFmpeg và Anidoodle.",
        "desc_en": "Code-first video and motion graphics skills for AI agents: Remotion, Manim, Motion Prompt Canvas 2D effects, Video Shotcraft, FFmpeg and Anidoodle.",
        "categories": {"media", "video", "animation"},
        "featured_ids": ("motion-prompt", "claude-awesome-video-creation", "video-shotcraft", "watch", "ffmpeg-skill", "manim-composer", "manimce-best-practices", "research-explainer", "anidoodle", "cinetic", "reanimate", "huashu-art-motion", "editonny", "stageshow", "animated-motion-diagram", "remotion-create", "remotion-render", "remotion-captions"),
        "blogs": ("bo-skill-dung-video", "thu-vien-motion-prompt-192-hieu-ung-canvas-2d", "tao-video-voi-claude-code-remotion", "tao-video-khoa-hoc-manim-3b1b", "lam-video-quang-cao-san-pham-remotion-video-shotcraft", "de-ai-agent-xem-video", "xu-ly-video-va-am-thanh-tu-dong-voi-ffmpeg-va-ai"),
    },
    {
        "slug": "kiem-thu-va-qa",
        "en_slug": "testing-qa",
        "kind": "domain",
        "og": "assets/og/og-testing-security.png",
        "title_vi": "AI Agent Skills Kiểm thử Web, Playwright & QA — VAS",
        "title_en": "Web Testing, Playwright & QA AI Agent Skills — VAS",
        "h1_vi": "AI Agent Skills cho Kiểm thử Web, Playwright & QA",
        "h1_en": "AI Agent Skills for Web Testing, Playwright & QA",
        "desc_vi": "Bộ quy trình kiểm thử tự động, Playwright E2E, debugging có hệ thống và đánh giá chất lượng AI Agent với SkillEvaluator.",
        "desc_en": "Automated web testing, Playwright E2E workflows, systematic debugging and agent skill evaluation playbooks including NVIDIA SkillEvaluator.",
        "categories": {"testing", "qa", "code-quality"},
        "featured_ids": ("webapp-testing", "systematic-debugging", "skillevaluator", "code-review", "tdd-workflows-tdd-refactor", "playwright-skill"),
        "blogs": ("kiem-thu-web-voi-playwright", "kiem-thu-dang-nhap-playwright", "debug-voi-ai-agent", "danh-gia-kiem-thu-agent-skill-skillevaluator", "kiem-thu-bao-mat-va-bo-nho-dai-han-cho-ai-agent"),
    },
    {
        "slug": "ai-ml-va-llm",
        "en_slug": "ai-ml-llm",
        "kind": "domain",
        "og": "assets/og/og-agent-architecture.png",
        "title_vi": "AI Agent Skills về AI, ML, LLM & Computer Vision — VAS",
        "title_en": "AI, Machine Learning, LLM & Vision Skills — VAS",
        "h1_vi": "AI Agent Skills cho AI, ML, LLM & Computer Vision",
        "h1_en": "AI Agent Skills for AI, ML, LLM & Computer Vision",
        "desc_vi": "Hơn 360 kỹ năng chuyên sâu về kiến trúc AI Agent, fine-tuning LLM (Unsloth, LoRA), Prompt Engineering, Computer Vision (YOLO, SAM) và đánh giá mô hình.",
        "desc_en": "Over 360 specialized skills covering AI agent architecture, LLM fine-tuning (Unsloth, LoRA), prompt engineering and computer vision (YOLO, SAM).",
        "categories": {"ai-ml", "agent-persona"},
        "featured_ids": ("ai-agents-architect", "prompt-engineering", "socratic-tutor", "skillevaluator", "install-master-pack", "skillshare"),
        "blogs": ("google-research-harness2-recursive-agent-harnessing", "kien-truc-agent-harness-pi-opencode-hermes-openclaw", "kien-truc-agentic-ai-agent-skills", "fine-tuning-llm-unsloth-lora-voi-ai-agent", "thi-giac-may-tinh-computer-vision-yolo-segment-anything-voi-ai", "lam-chu-claude-api-prompt-engineering-tool-use"),
    },
    {
        "slug": "phat-trien-phan-mem",
        "en_slug": "software-development",
        "kind": "domain",
        "og": "assets/og/og-agent-architecture.png",
        "title_vi": "AI Agent Skills Lập trình Phần mềm & Kiến trúc — VAS",
        "title_en": "Software Development & Architecture AI Skills — VAS",
        "h1_vi": "AI Agent Skills cho Lập trình Phần mềm & Kiến trúc",
        "h1_en": "AI Agent Skills for Software Development & Architecture",
        "desc_vi": "Hơn 320 runbook kỹ thuật cho lập trình viên: review PR, thiết kế kiến trúc C4/Mermaid, TypeScript, Python, Swift, Rust và đồng bộ skill đa công cụ.",
        "desc_en": "Over 320 engineering runbooks for developers: PR reviews, C4/Mermaid architecture diagrams, TypeScript, Python, Swift, Rust and multi-tool skill sync.",
        "categories": {"development", "engineering", "architecture", "backend"},
        "featured_ids": ("superpowers", "code-review", "systematic-debugging", "diagram-design", "stack-diagram", "skillshare", "react-components", "react-native"),
        "blogs": ("top-5-repo-ai-github-trending-tuan-nay", "review-pull-request-bang-ai", "ve-so-do-kien-truc-mermaid-va-c4-model-voi-ai-agent", "dong-bo-va-chia-se-skill-agent-voi-skillshare", "tu-vibe-coder-den-agentic-engineer", "ghi-json-an-toan-nhieu-tien-trinh-python"),
    },
    {
        "slug": "devops-va-cloud",
        "en_slug": "devops-cloud",
        "kind": "domain",
        "og": "assets/og/og-devops-cloud.png",
        "title_vi": "AI Agent Skills DevOps, Docker, AWS & GCP — VAS",
        "title_en": "DevOps, Docker, AWS & Google Cloud AI Skills — VAS",
        "h1_vi": "AI Agent Skills cho DevOps, Docker, AWS & Cloud",
        "h1_en": "AI Agent Skills for DevOps, Docker, AWS & Cloud",
        "desc_vi": "Hơn 450 skill hạ tầng và vận hành chuẩn production: Docker, AWS Well-Architected, Google Cloud CLI, SSH máy headless, Homelab và tự host n8n.",
        "desc_en": "Over 450 infrastructure and operations skills: production Docker, AWS Well-Architected reviews, Google Cloud CLI, headless SSH, homelab diagrams and n8n.",
        "categories": {"devops", "cloud", "infrastructure", "automation"},
        "featured_ids": ("docker-expert", "gcloud", "headless", "n8n-self-hosting", "stack-diagram", "bigquery-sql"),
        "blogs": ("dong-goi-docker-chuan-production-voi-ai-agent", "danh-gia-kien-truc-aws-well-architected-voi-ai-agent", "van-hanh-google-cloud-an-toan-gcloud-cli", "thiet-lap-may-headless-qua-ssh-khong-lo-mat-khau", "trien-khai-n8n-docker-compose", "ve-so-do-mang-homelab-bang-ai-agent-tu-yaml-den-svg"),
    },
    {
        "slug": "bao-mat-he-thong",
        "en_slug": "security-audit",
        "kind": "domain",
        "og": "assets/og/og-testing-security.png",
        "title_vi": "AI Agent Skills Bảo mật Ứng dụng & Cloud Audit — VAS",
        "title_en": "Application & Cloud Security Audit AI Skills — VAS",
        "h1_vi": "AI Agent Skills cho Bảo mật Ứng dụng & Cloud Audit",
        "h1_en": "AI Agent Skills for Application & Cloud Security Audits",
        "desc_vi": "Hơn 300 skill rà soát lỗ hổng bảo mật, kiểm toán Cloudflare, quyền truy cập, xác thực và bảo vệ ứng dụng trước khi triển khai production.",
        "desc_en": "Over 300 security audit skills covering Cloudflare hardening, access control, authentication review and pre-deployment vulnerability checks.",
        "categories": {"security"},
        "featured_ids": ("cloudflare-security-audit", "system-prompt-defense-audit", "webapp-testing", "code-review"),
        "blogs": ("ra-soat-bao-mat-cloudflare-voi-ai-agent", "kiem-thu-bao-mat-va-bo-nho-dai-han-cho-ai-agent", "thiet-lap-may-headless-qua-ssh-khong-lo-mat-khau"),
    },
    {
        "slug": "marketing-seo-aeo",
        "kind": "domain",
        "og": "assets/og/og-marketing-seo.png",
        "title_vi": "AI Agent Skills Marketing, SEO & AI Search (AEO) — VAS",
        "title_en": "Marketing, SEO & AI Search (AEO/GEO) AI Skills — VAS",
        "h1_vi": "AI Agent Skills cho Marketing, SEO & AI Search (AEO/GEO)",
        "h1_en": "AI Agent Skills for Marketing, SEO & AI Search (AEO/GEO)",
        "desc_vi": "Hơn 500 skill tăng trưởng thực chiến: kiểm toán AI Search (AEO/GEO), đo lường Ads Incrementality, SEO Local, Direct Response Copy, Threads & App Store.",
        "desc_en": "Over 500 performance marketing and growth skills: AI Search (AEO/GEO) audits, ads incrementality checks, local SEO, direct-response copy and App Store assets.",
        "categories": {"marketing", "content", "seo", "business"},
        "featured_ids": ("ai-search", "ads-incrementality-check", "seo-geo", "seo", "copywriting", "unslop", "humanizer", "content-strategy", "direct-response-copy", "site-audit", "keyword-research", "landing-page", "local-seo-plan", "meta-ads", "competitive-intel", "positioning-angles", "store-screenshots", "brand-voice", "creative"),
        "blogs": ("toi-uu-seo-va-ai-search", "quy-trinh-marketing-voi-ai", "trang-so-sanh-va-landing-page-seo", "thiet-ke-anh-app-store"),
    },
    {
        "slug": "blender-va-do-hoa-3d",
        "en_slug": "blender-3d-gamedev",
        "kind": "domain",
        "og": "assets/og/og-video-motion.png",
        "title_vi": "AI Agent Skills Blender 5.x, Three.js & GameDev 3D — VAS",
        "title_en": "Blender 5.x, Three.js & 3D GameDev AI Skills — VAS",
        "h1_vi": "AI Agent Skills cho Blender 5.x, Three.js & GameDev 3D",
        "h1_en": "AI Agent Skills for Blender 5.x, Three.js & 3D GameDev",
        "desc_vi": "Hơn 840 skill đồ họa 3D và làm game: 94 skill Blender Studio, 28 quy trình Blender 5.x bpy, Three.js/WebGL, shader, vật lý và sản xuất game.",
        "desc_en": "Over 840 3D and game-development skills: 94 Blender Studio workflows, 28 Blender 5.x bpy scripts, Three.js/WebGL, shaders and game architecture.",
        "categories": {"blender", "game-development"},
        "featured_ids": ("teardown", "anatomy", "anatomy-reveal", "blender-video-editing", "3d-games", "web-game-architecture"),
        "blogs": ("quy-trinh-motion-graphics-va-blender-5-bang-ai-agent", "phat-trien-game-va-do-hoa-3d-threejs-webgl-voi-ai", "minh-hoa-isometric-animation-phan-cung-anatomy", "kham-pha-glorious-agent-skills-3600-ky-nang-ai"),
    },
    {
        "slug": "tai-lieu-va-du-lieu",
        "en_slug": "documents-data",
        "kind": "domain",
        "og": "assets/og/og-devops-cloud.png",
        "title_vi": "AI Agent Skills Xử lý Tài liệu (PDF/DOCX) & Dữ liệu — VAS",
        "title_en": "Document Processing (PDF/DOCX) & Data AI Skills — VAS",
        "h1_vi": "AI Agent Skills cho Tài liệu (PDF/DOCX/XLSX) & Dữ liệu",
        "h1_en": "AI Agent Skills for Documents (PDF/DOCX/XLSX) & Data",
        "desc_vi": "Các runbook mã nguồn mở MIT xử lý PDF, Word, PowerPoint, Excel cùng tối ưu truy vấn BigQuery SQL và đường ống dữ liệu an toàn.",
        "desc_en": "Open-source MIT runbooks for PDF, Word, PowerPoint and Excel automation plus BigQuery SQL optimization and reliable data pipelines.",
        "categories": {"documents", "data", "database", "analytics"},
        "featured_ids": ("pdf", "docx", "pptx", "xlsx", "bigquery-sql", "postgres-schema-design"),
        "blogs": ("toi-uu-truy-van-bigquery-sql-voi-ai-agent", "10-anthropic-agent-skills-quan-trong-nhat", "ghi-json-an-toan-nhieu-tien-trinh-python"),
    },
    {
        "slug": "claude-code",
        "kind": "agent",
        "agent_key": "claude",
        "agent_dir": ".claude/skills",
        "og": "assets/og/og-agent-architecture.png",
        "title_vi": "AI Agent Skills cho Claude Code (.claude/skills) — VAS",
        "title_en": "AI Agent Skills for Claude Code (.claude/skills) — VAS",
        "h1_vi": "Thư viện Agent Skills cho Claude Code",
        "h1_en": "Agent Skills Library for Claude Code",
        "desc_vi": "Cài đặt hơn 5.700 skill chuẩn SKILL.md vào thư mục .claude/skills của Claude Code không cần NPX: sao chép prompt cài nhanh hoặc dùng ./vas CLI.",
        "desc_en": "Install 5,700+ standard SKILL.md runbooks into Claude Code (.claude/skills) without NPX using Copy Agent Prompt or the Python 3 ./vas CLI.",
        "featured_ids": ("superpowers", "code-review", "webapp-testing", "refactoring-ui", "apple-design", "logo-design", "claude-awesome-video-creation", "watch", "systematic-debugging", "ai-search", "skillshare", "diagram-design", "docker-expert", "pdf", "docx", "bigquery-sql", "cloudflare-security-audit"),
        "blogs": ("cai-skill-cho-claude-code", "agent-skills-la-gi", "agent-khong-nhan-skill", "10-anthropic-agent-skills-quan-trong-nhat", "tao-video-voi-claude-code-remotion"),
    },
    {
        "slug": "cursor",
        "kind": "agent",
        "agent_key": "cursor",
        "agent_dir": ".cursor/skills",
        "og": "assets/og/og-ui-design.png",
        "title_vi": "AI Agent Skills cho Cursor IDE (.cursor/skills) — VAS",
        "title_en": "AI Agent Skills for Cursor IDE (.cursor/skills) — VAS",
        "h1_vi": "Thư viện Agent Skills cho Cursor IDE",
        "h1_en": "Agent Skills Library for Cursor IDE",
        "desc_vi": "Tăng sức mạnh Cursor với hơn 5.700 skill chuẩn hóa cho UI/UX, kiểm thử Playwright, review code, Docker và tối ưu SEO — cài trực tiếp vào .cursor/skills.",
        "desc_en": "Extend Cursor IDE with 5,700+ structured skills for UI/UX, Playwright testing, code review, Docker and SEO installed cleanly into .cursor/skills.",
        "featured_ids": ("superpowers", "refactoring-ui", "make-interfaces-feel-better", "frontend-design", "apple-design", "logo-design", "code-review", "webapp-testing", "systematic-debugging", "motion-prompt", "diagram-design", "install-master-pack", "skillshare", "shadcn-ui", "docker-expert", "ai-search", "cloudflare-security-audit"),
        "blogs": ("agent-skills-la-gi", "top-ai-agent-skills-cho-thiet-ke-ui-ux-chuyen-nghiep", "thiet-ke-ui-voi-ai-10-repo-github", "review-pull-request-bang-ai", "kham-pha-glorious-agent-skills-3600-ky-nang-ai"),
    },
    {
        "slug": "codex",
        "kind": "agent",
        "agent_key": "codex",
        "agent_dir": ".codex/skills",
        "og": "assets/og/og-agent-architecture.png",
        "title_vi": "AI Agent Skills cho OpenAI Codex — VAS",
        "title_en": "AI Agent Skills for OpenAI Codex — VAS",
        "h1_vi": "Thư viện Agent Skills cho OpenAI Codex",
        "h1_en": "Agent Skills Library for OpenAI Codex",
        "desc_vi": "Cài và vận hành hàng nghìn skill SKILL.md cho OpenAI Codex: hỗ trợ cả .codex/skills lẫn thư mục dùng chung .agents/skills, không cần NPX.",
        "desc_en": "Install and verify thousands of SKILL.md runbooks for OpenAI Codex across .codex/skills and shared .agents/skills directories with zero NPX.",
        "featured_ids": ("superpowers", "code-review", "systematic-debugging", "webapp-testing", "refactoring-ui", "ai-agents-architect", "skillshare", "skillevaluator", "docker-expert", "bigquery-sql", "diagram-design", "pdf", "xlsx", "ai-search", "ads-incrementality-check", "cloudflare-security-audit", "motion-prompt"),
        "blogs": ("cai-agent-skills-cho-codex", "agent-skills-la-gi", "agent-khong-nhan-skill", "agent-skills-mcp-agents-md", "kien-truc-agent-harness-pi-opencode-hermes-openclaw"),
    },
    {
        "slug": "antigravity",
        "kind": "agent",
        "agent_key": "antigravity",
        "agent_dir": ".agents/skills",
        "og": "assets/og/og-agent-architecture.png",
        "title_vi": "AI Agent Skills cho Google Antigravity (.agents/skills) — VAS",
        "title_en": "AI Agent Skills for Google Antigravity (.agents/skills) — VAS",
        "h1_vi": "Thư viện Agent Skills cho Google Antigravity",
        "h1_en": "Agent Skills Library for Google Antigravity",
        "desc_vi": "Nạp trực tiếp hơn 5.700 skill vào Google Antigravity thông qua thư mục chuẩn .agents/skills bằng Copy Agent Prompt hoặc ./vas install --target antigravity.",
        "desc_en": "Load 5,700+ modular skills into Google Antigravity via the standard .agents/skills directory using Copy Agent Prompt or ./vas install --target antigravity.",
        "featured_ids": ("superpowers", "frontend-design", "taste-design", "unslop", "heydamir-unslop", "refactoring-ui", "logo-design", "apple-design", "generate-design", "code-review", "webapp-testing", "motion-prompt", "claude-awesome-video-creation", "ai-search", "ads-incrementality-check", "diagram-design", "skillshare", "gcloud", "bigquery-sql", "docker-expert", "skillevaluator"),
        "blogs": ("agent-skills-la-gi", "thiet-ke-ui-tu-prompt-den-code-voi-google-stitch", "kien-truc-agentic-ai-agent-skills", "tu-vibe-coder-den-agentic-engineer", "dong-bo-va-chia-se-skill-agent-voi-skillshare"),
    },
    {
        "slug": "windsurf",
        "kind": "agent",
        "agent_key": "windsurf",
        "agent_dir": ".windsurf/skills",
        "og": "assets/og/og-agent-architecture.png",
        "title_vi": "AI Agent Skills cho Windsurf (.windsurf/skills) — VAS",
        "title_en": "AI Agent Skills for Windsurf (.windsurf/skills) — VAS",
        "h1_vi": "Thư viện Agent Skills cho Windsurf",
        "h1_en": "Agent Skills Library for Windsurf",
        "desc_vi": "Cài bộ kỹ năng mở SKILL.md vào Windsurf (.windsurf/skills): lập trình frontend/backend, kiểm thử, DevOps, bảo mật và thiết kế hệ thống.",
        "desc_en": "Install open SKILL.md playbooks into Windsurf (.windsurf/skills) for frontend, backend, testing, DevOps, security and architecture workflows.",
        "featured_ids": ("code-review", "refactoring-ui", "frontend-design", "webapp-testing", "systematic-debugging", "docker-expert", "diagram-design", "skillshare", "apple-design", "logo-design", "ai-search", "pdf"),
        "blogs": ("agent-skills-la-gi", "agent-khong-nhan-skill", "dong-bo-va-chia-se-skill-agent-voi-skillshare", "review-pull-request-bang-ai"),
    },
    {
        "slug": "cline",
        "kind": "agent",
        "agent_key": "cline",
        "agent_dir": ".cline/skills",
        "og": "assets/og/og-agent-architecture.png",
        "title_vi": "AI Agent Skills cho Cline (.cline/skills) — VAS",
        "title_en": "AI Agent Skills for Cline (.cline/skills) — VAS",
        "h1_vi": "Thư viện Agent Skills cho Cline",
        "h1_en": "Agent Skills Library for Cline",
        "desc_vi": "Tích hợp hơn 5.700 skill kỹ thuật vào Cline (.cline/skills) với chế độ nạp tiến triển, giữ ngữ cảnh gọn và không cần NPX.",
        "desc_en": "Integrate 5,700+ technical skills into Cline (.cline/skills) with progressive disclosure, lean context and zero NPX dependencies.",
        "featured_ids": ("code-review", "systematic-debugging", "webapp-testing", "refactoring-ui", "docker-expert", "cloudflare-security-audit", "diagram-design", "skillshare", "pdf", "xlsx", "ai-search", "bigquery-sql"),
        "blogs": ("agent-skills-la-gi", "agent-skills-mcp-agents-md", "debug-voi-ai-agent", "dong-bo-va-chia-se-skill-agent-voi-skillshare"),
    },
)

AGENT_HUB_DEEP_GUIDES = {
    "codex": {
        "global_dir": "~/.codex/skills",
        "setup_title_vi": "Cách OpenAI Codex nạp SKILL.md & Thiết lập chuẩn",
        "setup_title_en": "How OpenAI Codex Loads SKILL.md & Recommended Setup",
        "setup_body_vi": (
            "<p><strong>OpenAI Codex</strong> tự động quét metadata YAML frontmatter (<code>name</code>, <code>description</code>) trong thư mục dự án <code>.codex/skills/</code> (hoặc thư mục dùng chung <code>.agents/skills/</code>) và thư mục toàn cục <code>~/.codex/skills/</code>. Toàn văn hướng dẫn và script chỉ được nạp khi tác vụ trùng khớp, giữ cửa sổ ngữ cảnh nhẹ.</p>"
            "<ul><li><strong>Cài cho dự án:</strong> <code>./vas install superpowers --target codex --mode copy --dest \"/path/to/app/.codex/skills\"</code></li>"
            "<li><strong>Cài dùng chung nhiều repo:</strong> <code>./vas install superpowers --target codex --global --mode link</code></li>"
            "<li><strong>Prompt mẫu sau khi cài:</strong> <em>\"Use the code-review skill to audit my current git diff and list every security or regression risk with exact file paths.\"</em></li></ul>"
            "<h3>So sánh nhanh: .codex/skills vs .agents/skills vs AGENTS.md</h3>"
            "<div class=\"guide-table-wrap\"><table><thead><tr><th>Cơ chế</th><th>Phạm vi</th><th>Khi nào nên chọn</th></tr></thead><tbody>"
            "<tr><td><code>.codex/skills/</code></td><td>Riêng OpenAI Codex</td><td>Repo chỉ dùng Codex và muốn tách rõ skill khỏi công cụ khác</td></tr>"
            "<tr><td><code>.agents/skills/</code></td><td>Đa agent (Universal)</td><td>Team dùng song song Codex, Google Antigravity, OpenCode hoặc Roo Code</td></tr>"
            "<tr><td><code>AGENTS.md</code></td><td>Luôn nạp mỗi phiên</td><td>Quy tắc ngắn gọn luôn áp dụng cho repo (build, test, style)</td></tr>"
            "</tbody></table></div>"
            "<h3>12 skill nên cài đầu tiên cho OpenAI Codex</h3>"
            "<div class=\"guide-table-wrap\"><table><thead><tr><th>Nhóm việc</th><th>Skill</th><th>Khi nào nên dùng</th></tr></thead><tbody>"
            "<tr><td>Kỷ luật lập trình</td><td><a href=\"../../skill/superpowers/\">superpowers</a></td><td>Điều phối brainstorming, lập kế hoạch, TDD và xác minh trước khi kết thúc</td></tr>"
            "<tr><td>Kỷ luật lập trình</td><td><a href=\"../../skill/code-review/\">code-review</a></td><td>Audit git diff theo 2 trục chuẩn code và yêu cầu spec</td></tr>"
            "<tr><td>Kỷ luật lập trình</td><td><a href=\"../../skill/systematic-debugging/\">systematic-debugging</a></td><td>Khoanh vùng nguyên nhân gốc theo 4 pha trước khi sửa</td></tr>"
            "<tr><td>Frontend &amp; UI/UX</td><td><a href=\"../../skill/frontend-design/\">frontend-design</a></td><td>Thiết kế UI mới có bản sắc bằng quy trình 2 bước lập kế hoạch &amp; tự phản biện</td></tr>"
            "<tr><td>Frontend &amp; UI/UX</td><td><a href=\"../../skill/refactoring-ui/\">refactoring-ui</a></td><td>Chẩn đoán phân cấp thị giác, khoảng cách và typography</td></tr>"
            "<tr><td>Frontend &amp; UI/UX</td><td><a href=\"../../skill/heydamir-unslop/\">heydamir-unslop</a></td><td>Chỉnh sửa màn hình vibecoded qua 9 lượt redline chuẩn</td></tr>"
            "<tr><td>Kiểm thử &amp; QA</td><td><a href=\"../../skill/webapp-testing/\">webapp-testing</a></td><td>Kiểm thử ứng dụng web bằng Playwright và thu log/ảnh chụp</td></tr>"
            "<tr><td>Kiểm thử &amp; QA</td><td><a href=\"../../skill/skillevaluator/\">skillevaluator</a></td><td>Đánh giá chất lượng SKILL.md và chạy benchmark NVIDIA SkillEvaluator</td></tr>"
            "<tr><td>DevOps &amp; Hạ tầng</td><td><a href=\"../../skill/docker-expert/\">docker-expert</a></td><td>Tối ưu Dockerfile multi-stage và hardening bảo mật container</td></tr>"
            "<tr><td>DevOps &amp; Hạ tầng</td><td><a href=\"../../skill/n8n-self-hosting/\">n8n-self-hosting</a></td><td>Triển khai n8n production bằng Docker Compose + Caddy HTTPS</td></tr>"
            "<tr><td>Đồng bộ &amp; SEO</td><td><a href=\"../../skill/skillshare/\">skillshare</a></td><td>Đồng bộ bộ skill, hook và MCP giữa nhiều AI coding agent</td></tr>"
            "<tr><td>Viết &amp; Xuất bản</td><td><a href=\"../../skill/unslop/\">unslop</a></td><td>Lọc văn phong AI nhất quán qua CLI trong pre-commit và CI</td></tr>"
            "</tbody></table></div>"
        ),
        "setup_body_en": (
            "<p><strong>OpenAI Codex</strong> scans compact YAML frontmatter (<code>name</code>, <code>description</code>) inside project-level <code>.codex/skills/</code> (or shared <code>.agents/skills/</code>) and user-level <code>~/.codex/skills/</code>. Full <code>SKILL.md</code> runbooks and helper scripts load strictly on demand via progressive disclosure.</p>"
            "<ul><li><strong>Project install (team-pinned):</strong> <code>./vas install superpowers --target codex --mode copy --dest \"/path/to/app/.codex/skills\"</code></li>"
            "<li><strong>Global install (symlinked):</strong> <code>./vas install superpowers --target codex --global --mode link</code></li>"
            "<li><strong>Starter prompt:</strong> <em>\"Use the code-review skill to audit my current git diff and list every security or regression risk with exact file paths.\"</em></li></ul>"
            "<h3>Quick comparison: .codex/skills vs .agents/skills vs AGENTS.md</h3>"
            "<div class=\"guide-table-wrap\"><table><thead><tr><th>Mechanism</th><th>Scope</th><th>Best used for</th></tr></thead><tbody>"
            "<tr><td><code>.codex/skills/</code></td><td>Codex-specific</td><td>Repositories standardized exclusively on OpenAI Codex</td></tr>"
            "<tr><td><code>.agents/skills/</code></td><td>Cross-agent universal</td><td>Teams sharing one skill folder across Codex, Google Antigravity, OpenCode, and Roo Code</td></tr>"
            "<tr><td><code>AGENTS.md</code></td><td>Always loaded</td><td>Short repo-wide build, test, and coding rules needed in every session</td></tr>"
            "</tbody></table></div>"
            "<h3>12 Codex Skills to Install First</h3>"
            "<div class=\"guide-table-wrap\"><table><thead><tr><th>Workflow</th><th>Skill</th><th>When to use</th></tr></thead><tbody>"
            "<tr><td>Coding discipline</td><td><a href=\"../../../skill/superpowers/\">superpowers</a></td><td>Orchestrate brainstorming, planning, TDD, debugging, and verification</td></tr>"
            "<tr><td>Coding discipline</td><td><a href=\"../../../skill/code-review/\">code-review</a></td><td>Audit diffs along documented coding standards and originating spec</td></tr>"
            "<tr><td>Coding discipline</td><td><a href=\"../../../skill/systematic-debugging/\">systematic-debugging</a></td><td>Run 4-phase root-cause isolation before proposing minimal fixes</td></tr>"
            "<tr><td>Frontend &amp; UI/UX</td><td><a href=\"../../../skill/frontend-design/\">frontend-design</a></td><td>Design distinctive UI with a two-pass token plan and self-critique</td></tr>"
            "<tr><td>Frontend &amp; UI/UX</td><td><a href=\"../../../skill/refactoring-ui/\">refactoring-ui</a></td><td>Diagnose spacing rhythm, contrast, and visual hierarchy issues</td></tr>"
            "<tr><td>Frontend &amp; UI/UX</td><td><a href=\"../../../skill/heydamir-unslop/\">heydamir-unslop</a></td><td>Clean up vibecoded AI-looking interfaces in 9 ordered redline passes</td></tr>"
            "<tr><td>Testing &amp; QA</td><td><a href=\"../../../skill/webapp-testing/\">webapp-testing</a></td><td>Verify local web apps with Playwright screenshots and console checks</td></tr>"
            "<tr><td>Testing &amp; QA</td><td><a href=\"../../../skill/skillevaluator/\">skillevaluator</a></td><td>Score SKILL.md quality and gate changes with NVIDIA SkillEvaluator</td></tr>"
            "<tr><td>DevOps &amp; Infra</td><td><a href=\"../../../skill/docker-expert/\">docker-expert</a></td><td>Optimize multi-stage Dockerfiles and harden container runtime configs</td></tr>"
            "<tr><td>DevOps &amp; Infra</td><td><a href=\"../../../skill/n8n-self-hosting/\">n8n-self-hosting</a></td><td>Deploy production n8n with Docker Compose and Caddy automatic HTTPS</td></tr>"
            "<tr><td>Multi-agent sync</td><td><a href=\"../../../skill/skillshare/\">skillshare</a></td><td>Sync skills, hooks, and MCP configurations across coding agents</td></tr>"
            "<tr><td>Writing &amp; CI</td><td><a href=\"../../../skill/unslop/\">unslop</a></td><td>Strip AI writing tells deterministically via CLI in pre-commit/CI</td></tr>"
            "</tbody></table></div>"
        ),
        "faqs": (
            (
                "Nên cài skill cho Codex vào .codex/skills hay .agents/skills?",
                "Dùng --target codex (.codex/skills) nếu repo chỉ chạy OpenAI Codex; chọn --target workspace (.agents/skills) nếu nhóm dùng song song Codex, Google Antigravity, OpenCode hoặc Roo Code.",
                "Should I install OpenAI Codex skills into .codex/skills or .agents/skills?",
                "Use --target codex (.codex/skills) for Codex-only repositories, or --target workspace (.agents/skills) when your team shares the same skills across Codex, Google Antigravity, OpenCode, and Roo Code.",
            ),
            (
                "Cài skill VAS cho OpenAI Codex có cần npx hay Node.js không?",
                "Không. VAS CLI (vas.py) chạy thuần bằng thư viện chuẩn Python 3, còn nút Copy Agent Prompt trên web giúp Codex tự tải trực tiếp từng tệp và xác thực mã băm SHA-256 mà không cần clone repo.",
                "Do OpenAI Codex skills on VAS require npx or npm packages?",
                "No. VAS CLI (vas.py) runs strictly on the Python 3 standard library, and the Copy Agent Prompt button lets Codex fetch each skill directly with SHA-256 manifest verification and zero npx commands.",
            ),
            (
                "Làm sao kiểm tra Codex đã nhận đúng skill vừa cài chưa?",
                "Chạy ./vas status --target codex (với đúng --dest hoặc --global đã cài), xác nhận có tệp SKILL.md hợp lệ và mở phiên Codex mới để agent quét lại danh sách skill.",
                "How do I verify that Codex detected an installed skill?",
                "Run ./vas status --target codex with the same --dest or --global flag, confirm SKILL.md is present, and start a fresh Codex session so the frontmatter index refreshes.",
            ),
        ),
    },
    "cursor": {
        "global_dir": "~/.cursor/skills",
        "setup_title_vi": "Cách Cursor IDE sử dụng .cursor/skills & Khác biệt với .cursor/rules",
        "setup_title_en": "How Cursor IDE Uses .cursor/skills vs. .cursor/rules",
        "setup_body_vi": (
            "<p>Trong <strong>Cursor IDE</strong>, <code>.cursor/rules/</code> phù hợp cho quy ước ngắn luôn bật của dự án, còn <code>.cursor/skills/</code> chứa các gói kỹ năng chuyên sâu chuẩn <code>SKILL.md</code> kèm <code>scripts/</code>, <code>examples/</code> và <code>references/</code> chỉ kích hoạt khi cần thiết.</p>"
            "<ul><li><strong>Cài vào dự án:</strong> <code>./vas install refactoring-ui --target cursor --mode copy --dest \"/path/to/app/.cursor/skills\"</code></li>"
            "<li><strong>Cài toàn cục cho máy cá nhân:</strong> <code>./vas install refactoring-ui --target cursor --global --mode link</code></li>"
            "<li><strong>Prompt mẫu trong Cursor Agent:</strong> <em>\"Apply the refactoring-ui skill to audit our pricing page spacing, visual hierarchy, and contrast without changing brand tokens.\"</em></li></ul>"
            "<h3>So sánh nhanh: .cursor/skills vs .cursor/rules</h3>"
            "<div class=\"guide-table-wrap\"><table><thead><tr><th>Tiêu chí</th><th><code>.cursor/skills/</code></th><th><code>.cursor/rules/</code></th></tr></thead><tbody>"
            "<tr><td>Cách nạp ngữ cảnh</td><td>Nạp tiến triển theo tác vụ (giữ context nhẹ)</td><td>Luôn nạp hoặc nạp theo glob tệp đang mở</td></tr>"
            "<tr><td>Tài nguyên đi kèm</td><td>Hỗ trợ trọn gói <code>SKILL.md</code> + <code>scripts/</code> + <code>references/</code></td><td>Chỉ gồm tệp quy ước văn bản (<code>.mdc</code>)</td></tr>"
            "<tr><td>Khả năng tái sử dụng</td><td>Chuẩn mở <code>agentskills.io</code>, dùng chung với Codex, Claude Code, Antigravity</td><td>Đặc thù riêng cho Cursor IDE</td></tr>"
            "</tbody></table></div>"
            "<h3>12 skill nên cài đầu tiên cho Cursor IDE</h3>"
            "<div class=\"guide-table-wrap\"><table><thead><tr><th>Nhóm việc</th><th>Skill</th><th>Khi nào nên dùng</th></tr></thead><tbody>"
            "<tr><td>Frontend &amp; UI/UX</td><td><a href=\"../../skill/frontend-design/\">frontend-design</a></td><td>Thiết kế giao diện mới có bản sắc, tránh mẫu AI rập khuôn</td></tr>"
            "<tr><td>Frontend &amp; UI/UX</td><td><a href=\"../../skill/refactoring-ui/\">refactoring-ui</a></td><td>Tinh chỉnh phân cấp thị giác, khoảng cách và độ tương phản</td></tr>"
            "<tr><td>Frontend &amp; UI/UX</td><td><a href=\"../../skill/impeccable/\">impeccable</a></td><td>Audit, làm gọn, chuẩn hóa a11y và hoàn thiện UI sản phẩm</td></tr>"
            "<tr><td>Frontend &amp; UI/UX</td><td><a href=\"../../skill/heydamir-unslop/\">heydamir-unslop</a></td><td>Chỉnh sửa màn hình React/Tailwind vibecoded theo 9 lượt redline</td></tr>"
            "<tr><td>Frontend &amp; UI/UX</td><td><a href=\"../../skill/apple-design/\">apple-design</a></td><td>Kiểm duyệt giao diện iOS/macOS theo Apple Human Interface Guidelines</td></tr>"
            "<tr><td>Kỷ luật lập trình</td><td><a href=\"../../skill/superpowers/\">superpowers</a></td><td>Ép quy trình brainstorming, viết plan, TDD và xác minh bằng chứng</td></tr>"
            "<tr><td>Kỷ luật lập trình</td><td><a href=\"../../skill/code-review/\">code-review</a></td><td>Review diff theo 2 trục chuẩn code và đúng yêu cầu spec</td></tr>"
            "<tr><td>Kiểm thử &amp; QA</td><td><a href=\"../../skill/webapp-testing/\">webapp-testing</a></td><td>Chạy kiểm thử Playwright cục bộ kèm ảnh chụp và kiểm tra console</td></tr>"
            "<tr><td>Motion &amp; Video</td><td><a href=\"../../skill/motion-prompt/\">motion-prompt</a></td><td>Chọn 192 hiệu ứng Canvas 2D không phụ thuộc thư viện ngoài</td></tr>"
            "<tr><td>DevOps &amp; Bảo mật</td><td><a href=\"../../skill/docker-expert/\">docker-expert</a></td><td>Tối ưu Dockerfile production và bảo mật container</td></tr>"
            "<tr><td>SEO &amp; AI Search</td><td><a href=\"../../skill/ai-search/\">ai-search</a></td><td>Kiểm toán khả năng xuất hiện trên ChatGPT, Perplexity và Gemini</td></tr>"
            "<tr><td>Viết &amp; Biên tập</td><td><a href=\"../../skill/humanizer/\">humanizer</a></td><td>Biên tập văn bản tự nhiên hơn, bỏ các dấu vết viết kiểu AI</td></tr>"
            "</tbody></table></div>"
        ),
        "setup_body_en": (
            "<p>In <strong>Cursor IDE</strong>, <code>.cursor/rules/</code> works best for short always-on repository conventions, while <code>.cursor/skills/</code> holds modular <code>SKILL.md</code> playbooks bundled with <code>scripts/</code>, <code>examples/</code>, and <code>references/</code> that activate strictly when relevant.</p>"
            "<ul><li><strong>Project install:</strong> <code>./vas install refactoring-ui --target cursor --mode copy --dest \"/path/to/app/.cursor/skills\"</code></li>"
            "<li><strong>Global user install:</strong> <code>./vas install refactoring-ui --target cursor --global --mode link</code></li>"
            "<li><strong>Starter prompt in Cursor Agent:</strong> <em>\"Apply the refactoring-ui skill to audit our pricing page spacing, visual hierarchy, and contrast without changing brand tokens.\"</em></li></ul>"
            "<h3>Quick comparison: .cursor/skills vs .cursor/rules</h3>"
            "<div class=\"guide-table-wrap\"><table><thead><tr><th>Dimension</th><th><code>.cursor/skills/</code></th><th><code>.cursor/rules/</code></th></tr></thead><tbody>"
            "<tr><td>Context loading</td><td>Progressive disclosure on demand (lean token budget)</td><td>Always-on or glob-attached to open files</td></tr>"
            "<tr><td>Bundled assets</td><td>Full <code>SKILL.md</code> + <code>scripts/</code> + <code>references/</code></td><td>Single text/Markdown rule file (<code>.mdc</code>)</td></tr>"
            "<tr><td>Portability</td><td>Open <code>agentskills.io</code> standard shared across Codex, Claude Code, Antigravity</td><td>Cursor IDE specific</td></tr>"
            "</tbody></table></div>"
            "<h3>12 Cursor Skills to Install First</h3>"
            "<div class=\"guide-table-wrap\"><table><thead><tr><th>Workflow</th><th>Skill</th><th>When to use</th></tr></thead><tbody>"
            "<tr><td>Frontend &amp; UI/UX</td><td><a href=\"../../../skill/frontend-design/\">frontend-design</a></td><td>Build distinctive interfaces with a two-pass plan-and-critique flow</td></tr>"
            "<tr><td>Frontend &amp; UI/UX</td><td><a href=\"../../../skill/refactoring-ui/\">refactoring-ui</a></td><td>Fix spacing rhythm, visual hierarchy, contrast, and typography</td></tr>"
            "<tr><td>Frontend &amp; UI/UX</td><td><a href=\"../../../skill/impeccable/\">impeccable</a></td><td>Design, audit, polish, simplify, and harden accessibility on UI</td></tr>"
            "<tr><td>Frontend &amp; UI/UX</td><td><a href=\"../../../skill/heydamir-unslop/\">heydamir-unslop</a></td><td>Clean up vibecoded React/Tailwind screens in 9 ordered redline passes</td></tr>"
            "<tr><td>Frontend &amp; UI/UX</td><td><a href=\"../../../skill/apple-design/\">apple-design</a></td><td>Review iOS/macOS screens against Apple Human Interface Guidelines</td></tr>"
            "<tr><td>Coding discipline</td><td><a href=\"../../../skill/superpowers/\">superpowers</a></td><td>Enforce brainstorming, plans, TDD, debugging, and verification</td></tr>"
            "<tr><td>Coding discipline</td><td><a href=\"../../../skill/code-review/\">code-review</a></td><td>Audit diffs against documented repo standards and issue specs</td></tr>"
            "<tr><td>Testing &amp; QA</td><td><a href=\"../../../skill/webapp-testing/\">webapp-testing</a></td><td>Verify local web apps with Playwright screenshots and console logs</td></tr>"
            "<tr><td>Motion &amp; Video</td><td><a href=\"../../../skill/motion-prompt/\">motion-prompt</a></td><td>Pick from 192 dependency-free Canvas 2D motion and UI effects</td></tr>"
            "<tr><td>DevOps &amp; Infra</td><td><a href=\"../../../skill/docker-expert/\">docker-expert</a></td><td>Harden Dockerfiles, multi-stage builds, and container runtime setup</td></tr>"
            "<tr><td>SEO &amp; AI Search</td><td><a href=\"../../../skill/ai-search/\">ai-search</a></td><td>Audit brand visibility in ChatGPT, Perplexity, and Google AI answers</td></tr>"
            "<tr><td>Writing &amp; Copy</td><td><a href=\"../../../skill/humanizer/\">humanizer</a></td><td>Remove repetitive AI writing tells from docs, posts, and UI copy</td></tr>"
            "</tbody></table></div>"
        ),
        "faqs": (
            (
                "Skill trong .cursor/skills khác gì với .cursor/rules?",
                ".cursor/rules là quy tắc gọn luôn áp dụng theo glob/file; .cursor/skills là quy trình tác vụ hoàn chỉnh (SKILL.md + script + ví dụ) chỉ được nạp theo nhu cầu để không làm phình context.",
                "How do .cursor/skills differ from .cursor/rules in Cursor IDE?",
                ".cursor/rules defines compact always-on or file-scoped rules, whereas .cursor/skills packages multi-step SKILL.md workflows with scripts and references loaded on demand to keep context lean.",
            ),
            (
                "Có thể cài nhiều skill cùng lúc cho Cursor không?",
                "Có. Truyền danh sách ID cách nhau bởi dấu cách, ví dụ: ./vas install frontend-design webapp-testing code-review --target cursor --mode copy --dest \"/path/to/app/.cursor/skills\".",
                "Can I install multiple VAS skills into Cursor at once?",
                "Yes. Pass multiple skill IDs in a single command, for example: ./vas install frontend-design webapp-testing code-review --target cursor --mode copy --dest \"/path/to/app/.cursor/skills\".",
            ),
            (
                "Làm sao chia sẻ bộ skill Cursor cho cả team?",
                "Dùng --mode copy để sao chép trực tiếp thư mục skill vào .cursor/skills/ của repo và commit lên Git; đồng đội chỉ cần pull về là Cursor tự nhận.",
                "How should a team share Cursor skills across contributors?",
                "Install with --mode copy into the repository's .cursor/skills/ directory and commit the skill folders so every teammate gets deterministic, version-pinned runbooks automatically.",
            ),
        ),
    },
    "antigravity": {
        "global_dir": "~/.gemini/antigravity/skills",
        "setup_title_vi": "Cấu trúc .agents/skills trên Google Antigravity & Tương thích Universal",
        "setup_title_en": "Google Antigravity .agents/skills Layout & Universal Compatibility",
        "setup_body_vi": (
            "<p><strong>Google Antigravity</strong> đọc chuẩn mở <code>agentskills.io</code> tại <code>.agents/skills/</code> (theo từng workspace) và <code>~/.gemini/antigravity/skills/</code> (toàn cục). Vì <code>.agents/skills/</code> là thư mục chuẩn dùng chung, một lần cài duy nhất tương thích ngay cả với OpenCode, Roo Code và OpenAI Codex.</p>"
            "<ul><li><strong>Cài vào workspace hiện tại:</strong> <code>./vas install superpowers --target antigravity --mode link</code></li>"
            "<li><strong>Cài toàn cục cho mọi workspace:</strong> <code>./vas install superpowers --target antigravity --global --mode link</code></li>"
            "<li><strong>Prompt mẫu trong Antigravity:</strong> <em>\"Use the webapp-testing skill to verify desktop and mobile layouts, keyboard navigation, and console errors on localhost.\"</em></li></ul>"
            "<h3>15 skill nên cài đầu tiên cho Google Antigravity</h3>"
            "<div class=\"guide-table-wrap\"><table><thead><tr><th>Nhóm việc</th><th>Skill</th><th>Khi nào nên dùng</th></tr></thead><tbody>"
            "<tr><td>Kỷ luật lập trình</td><td><a href=\"../../skill/superpowers/\">superpowers</a></td><td>Điều phối đủ vòng đời brainstorming, lập kế hoạch, TDD và xác minh</td></tr>"
            "<tr><td>Kỷ luật lập trình</td><td><a href=\"../../skill/code-review/\">code-review</a></td><td>Review git diff theo 2 trục chuẩn code và yêu cầu spec</td></tr>"
            "<tr><td>Kỷ luật lập trình</td><td><a href=\"../../skill/systematic-debugging/\">systematic-debugging</a></td><td>Khoanh vùng nguyên nhân gốc theo 4 pha trước khi sửa lỗi</td></tr>"
            "<tr><td>Frontend &amp; UI/UX</td><td><a href=\"../../skill/frontend-design/\">frontend-design</a></td><td>Thiết kế giao diện mới có bản sắc, tránh mẫu AI rập khuôn</td></tr>"
            "<tr><td>Frontend &amp; UI/UX</td><td><a href=\"../../skill/impeccable/\">impeccable</a></td><td>Audit, tinh chỉnh phân cấp, màu sắc, motion và a11y cho UI</td></tr>"
            "<tr><td>Frontend &amp; UI/UX</td><td><a href=\"../../skill/refactoring-ui/\">refactoring-ui</a></td><td>Chẩn đoán và nâng cấp layout, khoảng cách và typography</td></tr>"
            "<tr><td>Frontend &amp; UI/UX</td><td><a href=\"../../skill/taste-design/\">taste-design</a></td><td>Sinh tệp DESIGN.md chuẩn mực cho Google Stitch và agent</td></tr>"
            "<tr><td>Frontend &amp; UI/UX</td><td><a href=\"../../skill/heydamir-unslop/\">heydamir-unslop</a></td><td>Chỉnh sửa giao diện vibecoded trong 9 lượt redline có thứ tự</td></tr>"
            "<tr><td>Kiểm thử &amp; QA</td><td><a href=\"../../skill/webapp-testing/\">webapp-testing</a></td><td>Kiểm thử ứng dụng web cục bộ bằng Playwright và chụp ảnh kiểm chứng</td></tr>"
            "<tr><td>Kiểm thử &amp; QA</td><td><a href=\"../../skill/skillevaluator/\">skillevaluator</a></td><td>Chấm điểm chất lượng SKILL.md và chạy benchmark với NVIDIA SkillEvaluator</td></tr>"
            "<tr><td>DevOps &amp; Dữ liệu</td><td><a href=\"../../skill/docker-expert/\">docker-expert</a></td><td>Đóng gói container multi-stage và kiểm tra bảo mật Docker</td></tr>"
            "<tr><td>DevOps &amp; Dữ liệu</td><td><a href=\"../../skill/bigquery-sql/\">bigquery-sql</a></td><td>Tối ưu truy vấn và chi phí quét dữ liệu trên Google BigQuery</td></tr>"
            "<tr><td>Video &amp; Motion</td><td><a href=\"../../skill/motion-prompt/\">motion-prompt</a></td><td>Chọn nhanh 192 hiệu ứng Canvas 2D cho web và video</td></tr>"
            "<tr><td>Video &amp; Motion</td><td><a href=\"../../skill/remotion-create/\">remotion-create</a></td><td>Khởi tạo và dựng video bằng React + Remotion</td></tr>"
            "<tr><td>Viết &amp; Đồng bộ</td><td><a href=\"../../skill/unslop/\">unslop</a></td><td>Lọc văn phong AI tự động qua CLI trong đường ống xuất bản</td></tr>"
            "</tbody></table></div>"
        ),
        "setup_body_en": (
            "<p><strong>Google Antigravity</strong> natively discovers Open Agent Skills (<code>agentskills.io</code>) from workspace-level <code>.agents/skills/</code> and global <code>~/.gemini/antigravity/skills/</code>. Because <code>.agents/skills/</code> is the universal standard directory, one install also works across OpenCode, Roo Code, and Codex.</p>"
            "<ul><li><strong>Workspace install:</strong> <code>./vas install superpowers --target antigravity --mode link</code></li>"
            "<li><strong>Global user install:</strong> <code>./vas install superpowers --target antigravity --global --mode link</code></li>"
            "<li><strong>Starter prompt in Antigravity:</strong> <em>\"Use the webapp-testing skill to verify desktop and mobile layouts, keyboard navigation, and console errors on localhost.\"</em></li></ul>"
            "<h3>15 Antigravity Skills to Install First</h3>"
            "<div class=\"guide-table-wrap\"><table><thead><tr><th>Workflow</th><th>Skill</th><th>When to use</th></tr></thead><tbody>"
            "<tr><td>Coding discipline</td><td><a href=\"../../../skill/superpowers/\">superpowers</a></td><td>Chain brainstorming, planning, TDD, debugging, and verification</td></tr>"
            "<tr><td>Coding discipline</td><td><a href=\"../../../skill/code-review/\">code-review</a></td><td>Audit diffs along documented coding standards and originating spec</td></tr>"
            "<tr><td>Coding discipline</td><td><a href=\"../../../skill/systematic-debugging/\">systematic-debugging</a></td><td>Run 4-phase root-cause isolation before proposing fixes</td></tr>"
            "<tr><td>Frontend &amp; UI/UX</td><td><a href=\"../../../skill/frontend-design/\">frontend-design</a></td><td>Build distinctive interfaces with a two-pass plan-and-critique flow</td></tr>"
            "<tr><td>Frontend &amp; UI/UX</td><td><a href=\"../../../skill/impeccable/\">impeccable</a></td><td>Design, audit, polish, simplify, harden, and animate product UI</td></tr>"
            "<tr><td>Frontend &amp; UI/UX</td><td><a href=\"../../../skill/refactoring-ui/\">refactoring-ui</a></td><td>Fix spacing, visual hierarchy, color weight, and typography</td></tr>"
            "<tr><td>Frontend &amp; UI/UX</td><td><a href=\"../../../skill/taste-design/\">taste-design</a></td><td>Generate anti-generic DESIGN.md rules for Stitch and coding agents</td></tr>"
            "<tr><td>Frontend &amp; UI/UX</td><td><a href=\"../../../skill/heydamir-unslop/\">heydamir-unslop</a></td><td>Clean up vibecoded AI-looking UI across 9 ordered redline passes</td></tr>"
            "<tr><td>Testing &amp; QA</td><td><a href=\"../../../skill/webapp-testing/\">webapp-testing</a></td><td>Verify local web apps with Playwright screenshots and console logs</td></tr>"
            "<tr><td>Testing &amp; QA</td><td><a href=\"../../../skill/skillevaluator/\">skillevaluator</a></td><td>Score SKILL.md quality and run benchmarks with NVIDIA SkillEvaluator</td></tr>"
            "<tr><td>DevOps &amp; Data</td><td><a href=\"../../../skill/docker-expert/\">docker-expert</a></td><td>Harden Dockerfiles, multi-stage builds, and container runtime configs</td></tr>"
            "<tr><td>DevOps &amp; Data</td><td><a href=\"../../../skill/bigquery-sql/\">bigquery-sql</a></td><td>Optimize BigQuery SQL queries, partitioning, and scan costs</td></tr>"
            "<tr><td>Video &amp; Motion</td><td><a href=\"../../../skill/motion-prompt/\">motion-prompt</a></td><td>Pick from 192 named Canvas 2D motion, transition, and UI effects</td></tr>"
            "<tr><td>Video &amp; Motion</td><td><a href=\"../../../skill/remotion-create/\">remotion-create</a></td><td>Scaffold and render programmatic React videos in Remotion</td></tr>"
            "<tr><td>Writing &amp; CI</td><td><a href=\"../../../skill/unslop/\">unslop</a></td><td>Strip AI writing tells deterministically via CLI in pre-commit/CI</td></tr>"
            "</tbody></table></div>"
        ),
        "faqs": (
            (
                "Thư mục skill mặc định của Google Antigravity nằm ở đâu?",
                "Trong dự án là .agents/skills/<skill-name>/SKILL.md; cấp người dùng toàn cục là ~/.gemini/antigravity/skills/<skill-name>/SKILL.md.",
                "Where does Google Antigravity look for installed skills?",
                "Antigravity reads workspace skills from .agents/skills/<skill-name>/SKILL.md and global user skills from ~/.gemini/antigravity/skills/<skill-name>/SKILL.md.",
            ),
            (
                "Cài skill bằng Copy Agent Prompt trên Antigravity hoạt động thế nào?",
                "Bấm Copy Agent Prompt trên bất kỳ skill nào của VAS và dán vào khung chat Antigravity: agent sẽ tải đúng các tệp trong install-manifests/<id>.json và đối chiếu mã băm SHA-256 trước khi ghi vào .agents/skills/.",
                "How does zero-clone Copy Agent Prompt work in Google Antigravity?",
                "Click Copy Agent Prompt on any VAS skill and paste it into Antigravity chat: the agent fetches the exact file list from install-manifests/<id>.json and verifies SHA-256 hashes before writing into .agents/skills/.",
            ),
            (
                "Có nên cài tất cả 5.700+ skill vào Antigravity cùng lúc không?",
                "Không. Hãy áp dụng Progressive Disclosure: chỉ cài 5–15 skill thực sự cần cho workspace hiện tại để danh sách frontmatter gọn nhẹ và agent kích hoạt đúng skill nhất.",
                "Should I install all 5,700+ skills into Google Antigravity at once?",
                "No. Follow Progressive Disclosure: install only the 5–15 skills relevant to your active project so frontmatter matching stays sharp and token overhead remains minimal.",
            ),
        ),
    },
    "claude-code": {
        "global_dir": "~/.claude/skills",
        "setup_title_vi": "Cách Claude Code nạp .claude/skills & Kết hợp CLAUDE.md",
        "setup_title_en": "How Claude Code Loads .claude/skills Alongside CLAUDE.md",
        "setup_body_vi": (
            "<p><strong>Claude Code</strong> nạp toàn cục file <code>CLAUDE.md</code> cho bối cảnh kiến trúc dự án, và quét thư mục <code>.claude/skills/</code> (dự án) cùng <code>~/.claude/skills/</code> (toàn cục) để kích hoạt đúng <code>SKILL.md</code> theo từng tác vụ chuyên biệt như review PR, tạo video Remotion hay audit bảo mật.</p>"
            "<ul><li><strong>Cài vào dự án:</strong> <code>./vas install superpowers --target claude --mode copy --dest \"/path/to/app/.claude/skills\"</code></li>"
            "<li><strong>Cài toàn cục:</strong> <code>./vas install superpowers --target claude --global --mode link</code></li>"
            "<li><strong>Prompt mẫu trong Claude Code:</strong> <em>\"Use the systematic-debugging skill to isolate the root cause of the failing CI test before proposing a minimal fix.\"</em></li></ul>"
            "<h3>So sánh nhanh: .claude/skills vs CLAUDE.md</h3>"
            "<div class=\"guide-table-wrap\"><table><thead><tr><th>Tiêu chí</th><th><code>.claude/skills/</code></th><th><code>CLAUDE.md</code></th></tr></thead><tbody>"
            "<tr><td>Chi phí token</td><td>Chỉ nạp metadata trước; nạp toàn văn khi đúng tác vụ</td><td>Nạp vào mọi phiên hội thoại của dự án</td></tr>"
            "<tr><td>Cấu trúc</td><td>Thư mục mô-đun có <code>SKILL.md</code>, <code>scripts/</code>, <code>references/</code></td><td>Một tệp hướng dẫn ngắn ở gốc dự án</td></tr>"
            "<tr><td>Dùng khi nào</td><td>Quy trình nhiều bước: TDD, Playwright QA, Remotion, UI audit</td><td>Kiến trúc repo, lệnh test/build, quy ước git</td></tr>"
            "</tbody></table></div>"
            "<h3>12 skill nên cài đầu tiên cho Claude Code</h3>"
            "<div class=\"guide-table-wrap\"><table><thead><tr><th>Nhóm việc</th><th>Skill</th><th>Khi nào nên dùng</th></tr></thead><tbody>"
            "<tr><td>Kỷ luật lập trình</td><td><a href=\"../../skill/superpowers/\">superpowers</a></td><td>Chuỗi 14 skill từ brainstorming, TDD đến xác minh hoàn thành</td></tr>"
            "<tr><td>Kỷ luật lập trình</td><td><a href=\"../../skill/code-review/\">code-review</a></td><td>Review PR/diff theo 2 trục chuẩn code và đúng yêu cầu spec</td></tr>"
            "<tr><td>Frontend &amp; UI/UX</td><td><a href=\"../../skill/frontend-design/\">frontend-design</a></td><td>Thiết kế UI mới có bản sắc, tránh mẫu AI rập khuôn</td></tr>"
            "<tr><td>Frontend &amp; UI/UX</td><td><a href=\"../../skill/impeccable/\">impeccable</a></td><td>Audit, tinh chỉnh phân cấp, màu sắc, motion và a11y</td></tr>"
            "<tr><td>Frontend &amp; UI/UX</td><td><a href=\"../../skill/heydamir-unslop/\">heydamir-unslop</a></td><td>Chỉnh sửa màn hình vibecoded theo 9 lượt redline chuẩn</td></tr>"
            "<tr><td>Frontend &amp; UI/UX</td><td><a href=\"../../skill/taste-design/\">taste-design</a></td><td>Sinh tệp DESIGN.md sắc nét cho Stitch và coding agent</td></tr>"
            "<tr><td>Kiểm thử &amp; QA</td><td><a href=\"../../skill/webapp-testing/\">webapp-testing</a></td><td>Kiểm thử Playwright cục bộ kèm ảnh chụp và kiểm tra console</td></tr>"
            "<tr><td>Video &amp; Motion</td><td><a href=\"../../skill/remotion-create/\">remotion-create</a></td><td>Dựng video bằng React + Remotion từ kịch bản đến preview</td></tr>"
            "<tr><td>Video &amp; Motion</td><td><a href=\"../../skill/motion-prompt/\">motion-prompt</a></td><td>Chọn 192 hiệu ứng Canvas 2D cho landing page và video</td></tr>"
            "<tr><td>DevOps &amp; Hạ tầng</td><td><a href=\"../../skill/docker-expert/\">docker-expert</a></td><td>Tối ưu Dockerfile multi-stage và hardening container</td></tr>"
            "<tr><td>Viết &amp; Biên tập</td><td><a href=\"../../skill/humanizer/\">humanizer</a></td><td>Chỉnh văn bản tự nhiên hơn theo bộ dấu hiệu viết kiểu AI</td></tr>"
            "<tr><td>Viết &amp; CI</td><td><a href=\"../../skill/unslop/\">unslop</a></td><td>Lọc văn phong AI nhất quán qua CLI trước khi commit/publish</td></tr>"
            "</tbody></table></div>"
        ),
        "setup_body_en": (
            "<p><strong>Claude Code</strong> reads <code>CLAUDE.md</code> for persistent repository context and scans project-level <code>.claude/skills/</code> plus global <code>~/.claude/skills/</code> to trigger specialized <code>SKILL.md</code> runbooks on demand—such as PR reviews, Remotion video builds, or security audits.</p>"
            "<ul><li><strong>Project install:</strong> <code>./vas install superpowers --target claude --mode copy --dest \"/path/to/app/.claude/skills\"</code></li>"
            "<li><strong>Global user install:</strong> <code>./vas install superpowers --target claude --global --mode link</code></li>"
            "<li><strong>Starter prompt in Claude Code:</strong> <em>\"Use the systematic-debugging skill to isolate the root cause of the failing CI test before proposing a minimal fix.\"</em></li></ul>"
            "<h3>Quick comparison: .claude/skills vs CLAUDE.md</h3>"
            "<div class=\"guide-table-wrap\"><table><thead><tr><th>Dimension</th><th><code>.claude/skills/</code></th><th><code>CLAUDE.md</code></th></tr></thead><tbody>"
            "<tr><td>Token overhead</td><td>Frontmatter scanned first; full runbook loads only when triggered</td><td>Loaded into every conversation in the repository</td></tr>"
            "<tr><td>Structure</td><td>Modular directory with <code>SKILL.md</code>, <code>scripts/</code>, <code>references/</code></td><td>Single concise project memory file</td></tr>"
            "<tr><td>Best used for</td><td>Multi-step workflows: TDD, Playwright QA, Remotion, UI audits</td><td>Repo architecture, build/test commands, commit rules</td></tr>"
            "</tbody></table></div>"
            "<h3>12 Claude Code Skills to Install First</h3>"
            "<div class=\"guide-table-wrap\"><table><thead><tr><th>Workflow</th><th>Skill</th><th>When to use</th></tr></thead><tbody>"
            "<tr><td>Coding discipline</td><td><a href=\"../../../skill/superpowers/\">superpowers</a></td><td>Chain 14 skills from brainstorming and TDD to evidence-backed completion</td></tr>"
            "<tr><td>Coding discipline</td><td><a href=\"../../../skill/code-review/\">code-review</a></td><td>Audit PR diffs along repo coding standards and originating spec</td></tr>"
            "<tr><td>Frontend &amp; UI/UX</td><td><a href=\"../../../skill/frontend-design/\">frontend-design</a></td><td>Design distinctive UI with a two-pass token plan and self-critique</td></tr>"
            "<tr><td>Frontend &amp; UI/UX</td><td><a href=\"../../../skill/impeccable/\">impeccable</a></td><td>Critique, polish, simplify, animate, and harden accessibility</td></tr>"
            "<tr><td>Frontend &amp; UI/UX</td><td><a href=\"../../../skill/heydamir-unslop/\">heydamir-unslop</a></td><td>Fix AI-looking vibecoded interfaces across 9 ordered redline passes</td></tr>"
            "<tr><td>Frontend &amp; UI/UX</td><td><a href=\"../../../skill/taste-design/\">taste-design</a></td><td>Generate semantic DESIGN.md rules for Stitch and frontend agents</td></tr>"
            "<tr><td>Testing &amp; QA</td><td><a href=\"../../../skill/webapp-testing/\">webapp-testing</a></td><td>Verify local web apps with Playwright screenshots and console logs</td></tr>"
            "<tr><td>Video &amp; Motion</td><td><a href=\"../../../skill/remotion-create/\">remotion-create</a></td><td>Scaffold and preview programmatic React videos in Remotion</td></tr>"
            "<tr><td>Video &amp; Motion</td><td><a href=\"../../../skill/motion-prompt/\">motion-prompt</a></td><td>Pick from 192 dependency-free Canvas 2D motion and UI effects</td></tr>"
            "<tr><td>DevOps &amp; Infra</td><td><a href=\"../../../skill/docker-expert/\">docker-expert</a></td><td>Optimize multi-stage Dockerfiles and container security hardening</td></tr>"
            "<tr><td>Writing &amp; Copy</td><td><a href=\"../../../skill/humanizer/\">humanizer</a></td><td>Rewrite AI-sounding prose into natural, concrete human writing</td></tr>"
            "<tr><td>Writing &amp; CI</td><td><a href=\"../../../skill/unslop/\">unslop</a></td><td>Strip AI writing tells deterministically via CLI before merging</td></tr>"
            "</tbody></table></div>"
        ),
        "faqs": (
            (
                "Khác biệt giữa .claude/skills và CLAUDE.md trong Claude Code là gì?",
                "CLAUDE.md chứa quy tắc tổng quát được nạp vào mọi phiên chat; .claude/skills chứa các runbook chuyên sâu kèm script chỉ được tải đầy đủ khi tác vụ cần đến.",
                "What is the difference between .claude/skills and CLAUDE.md in Claude Code?",
                "CLAUDE.md holds always-loaded project context and conventions, while .claude/skills stores modular SKILL.md playbooks and scripts loaded strictly on demand for specialized tasks.",
            ),
            (
                "Nên chọn --mode copy hay --mode link khi cài cho Claude Code?",
                "Dùng --mode copy khi muốn đóng gói cố định vào repo cho cả nhóm (hoặc trên Windows tránh lỗi quyền symlink); dùng --mode link ở máy cá nhân để tự động cập nhật khi git pull VAS.",
                "Should I use --mode copy or --mode link for Claude Code?",
                "Use --mode copy for team repositories and Windows setups without symlink privileges; use --mode link locally when you want installed skills to update automatically after pulling VAS.",
            ),
            (
                "Cài skill cho Claude Code từ VAS có an toàn và miễn phí không?",
                "Có. Công cụ VAS mã nguồn mở MIT, mọi skill đều giữ nguyên tác giả & giấy phép gốc, và mỗi manifest cài đặt đều kèm mã băm SHA-256 để chống chỉnh sửa ngoài ý muốn.",
                "Are VAS skills for Claude Code free and verified?",
                "Yes. VAS tooling is MIT-licensed, every skill preserves upstream attribution and license files, and every zero-clone install manifest includes exact SHA-256 file checksums.",
            ),
        ),
    },
}

SKILL_AGENT_TARGETS = (
    ("Claude Code", "claude", ".claude/skills"),
    ("Cursor IDE", "cursor", ".cursor/skills"),
    ("OpenAI Codex", "codex", ".codex/skills"),
    ("Google Antigravity", "antigravity", ".agents/skills"),
    ("Windsurf", "windsurf", ".windsurf/skills"),
    ("Cline", "cline", ".cline/skills"),
    ("GitHub Copilot CLI", "copilot", ".github/skills"),
)

SKILL_DEEP_GUIDES = {
    "frontend-design": {
        "title_en": "Frontend Design Skill: Zero-NPX Install for AI Agents — VAS",
        "h1_en": "Frontend Design Skill: Distinctive Production UI Without AI Templates",
        "desc_en": "Install the frontend-design SKILL.md for Claude Code, Cursor, Codex, and Antigravity without NPX. Ground every UI in subject matter, deliberate typography, and two-pass design review.",
        "what_it_changes": (
            "<p>The <strong>frontend-design</strong> skill pushes coding agents to act like a design-studio lead rather than emitting generic SaaS templates. Before writing code, the agent defines a compact design plan (4 to 6 named hex tokens, deliberate typeface roles, ASCII layout wireframes, and subject-specific principles), then audits that plan against common AI-generated tells before building.</p>"
            "<ul>"
            "<li><strong>Breaks default AI clichés:</strong> Explicitly flags overused patterns such as warm cream + terracotta palettes, identical rounded SaaS card grids, ALL-CAPS eyebrow labels above every heading, and scattered fade-in animations.</li>"
            "<li><strong>Two-pass workflow:</strong> Separates visual direction and self-critique from CSS/HTML implementation so spacing, selector specificity, keyboard focus, and reduced-motion rules stay coherent.</li>"
            "<li><strong>Interface copy discipline:</strong> Uses active voice, plain user-facing labels, and concrete empty/error states instead of promotional filler.</li>"
            "</ul>"
        ),
        "prompts": (
            "Use the frontend-design skill to design a compact developer changelog page for a CLI tool. Show your 4-6 hex token plan and ASCII layout wireframe first, critique any generic defaults, then build the responsive HTML/CSS.",
            "Apply frontend-design to redesign our settings screen: keep the existing functional sections, cut template chrome, enforce <=80ch reading width, and verify contrast and keyboard focus.",
        ),
        "related_skills": (
            ("taste-design", "taste-design (DESIGN.md taste rules for Google Stitch)"),
            ("heydamir-unslop", "heydamir-unslop (9-pass redline pass for vibecoded UI)"),
            ("impeccable", "impeccable (full frontend critique, polish, and audit suite)"),
            ("refactoring-ui", "refactoring-ui (hierarchy, spacing, and visual weight)"),
        ),
        "related_blog": ("thiet-ke-ui-voi-ai-10-repo-github", "AI UI Design: 10 GitHub Repositories for Codex and Claude Code"),
        "faqs": (
            (
                "How do I install the frontend-design skill without NPX?",
                "Run ./vas install frontend-design --target <agent> --mode link using the Python 3 VAS CLI (zero Node or NPX dependencies), or open the live runbook on VAS and click Copy Agent Prompt for no-clone SHA-256 verified installation.",
            ),
            (
                "Which AI coding agents support the frontend-design SKILL.md?",
                "It follows the open Agent Skills (SKILL.md) format and works across Claude Code (.claude/skills), Cursor (.cursor/skills), OpenAI Codex (.codex/skills), Google Antigravity (.agents/skills), Windsurf (.windsurf/skills), Cline (.cline/skills), and GitHub Copilot CLI (.github/skills).",
            ),
            (
                "How does frontend-design differ from taste-design and heydamir-unslop?",
                "Use frontend-design when designing a new interface from a brief using a two-pass plan-and-critique workflow; use taste-design to generate a semantic DESIGN.md for Google Stitch; use heydamir-unslop to run a 9-pass redline cleanup on an existing AI-looking screen.",
            ),
        ),
    },
    "taste-design": {
        "title_en": "Taste Design Skill: Anti-Generic DESIGN.md for AI UI — VAS",
        "h1_en": "Taste Design Skill: Semantic DESIGN.md Rules for Non-Generic Interfaces",
        "desc_en": "Install the taste-design SKILL.md (Zero NPX) to generate strict DESIGN.md specifications with calibrated palettes, typography bans, asymmetric layouts, and spring motion rules.",
        "what_it_changes": (
            "<p><strong>taste-design</strong> translates anti-slop frontend engineering standards into a single source-of-truth <code>DESIGN.md</code> specification for Google Stitch and coding agents. Instead of vague adjectives, it encodes measurable atmosphere sliders (Density, Variance, Motion), explicit font bans, and component interaction rules.</p>"
            "<ul>"
            "<li><strong>Calibrated palette &amp; typography constraints:</strong> Enforces at most one accent color under 80% saturation, bans pure <code>#000000</code> and purple neon glows, and replaces default <code>Inter</code> with distinctive faces such as <code>Geist</code>, <code>Satoshi</code>, or <code>Cabinet Grotesk</code>.</li>"
            "<li><strong>Asymmetric layout &amp; mobile collapse:</strong> Bans 3-column equal SaaS feature cards and centered high-variance heroes, enforces CSS Grid with <code>min-h-[100dvh]</code>, 44px touch targets, and zero horizontal overflow below 768px.</li>"
            "<li><strong>Zero fabricated metrics:</strong> Explicitly prohibits invented dashboard stats (such as fake <code>99.98% UPTIME SLA</code> cards), emojis, and AI copy clichés.</li>"
            "</ul>"
        ),
        "prompts": (
            "Use the taste-design skill to generate a complete DESIGN.md for an observability dashboard (Density 7, Variance 5, Motion 4) with Zinc neutrals, one high-contrast accent, and strict component states.",
            "Run taste-design to audit our existing DESIGN.md and replace generic Inter typography, centered hero chrome, and fabricated metric cards with concrete visual rules.",
        ),
        "related_skills": (
            ("frontend-design", "frontend-design (two-pass UI direction and self-critique)"),
            ("heydamir-unslop", "heydamir-unslop (redline cleanup for existing vibecoded screens)"),
            ("extract-design-md", "extract-design-md (extract DESIGN.md tokens from an existing site)"),
            ("apple-design", "apple-design (Apple Human Interface Guidelines for iOS/macOS)"),
        ),
        "related_blog": ("nang-tam-gu-tham-my-ui-ux-design-taste-frontend", "Elevate UI/UX Craft with Design Taste Frontend Skills"),
        "faqs": (
            (
                "What does the taste-design skill output?",
                "It generates a structured DESIGN.md file defining visual atmosphere, named hex palettes with functional roles, typography scales, hero rules, component states, responsive breakpoints, motion physics, and explicit anti-patterns.",
            ),
            (
                "Can I use taste-design with Claude Code, Cursor, Codex, and Antigravity?",
                "Yes. Install it via ./vas install taste-design --target <agent> --mode link (or Copy Agent Prompt) across all 7 supported agents; Stitch MCP is optional for direct screen generation.",
            ),
            (
                "Why does taste-design ban Inter and 3-column equal feature cards?",
                "Those defaults make AI-generated interfaces look interchangeable. Replacing them with intentional font pairings and asymmetric grids forces the agent to match the specific product domain.",
            ),
        ),
    },
    "unslop": {
        "title_en": "Unslop Skill: Strip AI Writing Patterns via CLI (Zero NPX) — VAS",
        "h1_en": "Unslop Skill: Deterministic CLI Cleanup for AI-Generated Text",
        "desc_en": "Install the MIT-licensed unslop SKILL.md without NPX to pipe drafts, docs, and commit hooks through unslop --stdin --deterministic. Also compares UI unslopping with heydamir-unslop.",
        "what_it_changes": (
            "<p><strong>unslop</strong> (by MohamedAbdallah-14, MIT) runs as a deterministic command-line post-processing step that strips repetitive AI writing patterns before you publish docs, changelogs, or blog posts. Unlike prompt-only writing rules, piping text through <code>unslop --stdin --deterministic</code> produces reproducible output that works inside pre-commit hooks and CI checks.</p>"
            "<ul>"
            "<li><strong>Shell pipeline ready:</strong> Run <code>cat draft.md | unslop --stdin --deterministic &gt; clean.md</code> without mutating the source file in place.</li>"
            "<li><strong>CI &amp; pre-commit quality gates:</strong> Compare original vs. cleaned Markdown in Git hooks so AI-sounding phrasing is caught before merge.</li>"
            "<li><strong>Writing unslop vs. UI unslop:</strong> This <code>unslop</code> skill cleans <em>prose and Markdown</em> via CLI. If you are looking for Damir Sokolovsky's visual skill that fixes AI-looking UI layouts, purple gradients, and spacing, install its companion <a href=\"../heydamir-unslop/\">heydamir-unslop</a> skill.</li>"
            "</ul>"
        ),
        "prompts": (
            "Use the unslop skill to run a deterministic cleanup pass on docs/release-notes.md into a separate .clean.md file and show me the exact diff before replacing anything.",
            "Use unslop to add a pre-commit check that flags AI writing patterns in changed Markdown files without modifying files automatically.",
        ),
        "related_skills": (
            ("heydamir-unslop", "heydamir-unslop (UI unslop skill by @heydamir for React/Tailwind/CSS)"),
            ("frontend-design", "frontend-design (distinctive visual design from scratch)"),
            ("copywriting", "copywriting (clear conversion and product copy)"),
            ("brand-voice", "brand-voice (consistent editorial tone guidelines)"),
        ),
        "related_blog": None,
        "faqs": (
            (
                "What is the difference between unslop and heydamir-unslop on VAS?",
                "unslop (MIT, by MohamedAbdallah-14) is a CLI pipeline skill for stripping AI writing patterns from text and Markdown. heydamir-unslop (CC BY 4.0, by Damir Sokolovsky) is the visual UI skill for cleaning up vibecoded React, Tailwind, and CSS interfaces.",
            ),
            (
                "How do I install the unslop skill across my coding agents without NPX?",
                "Run ./vas install unslop --target <agent> --mode link (or use Copy Agent Prompt on VAS for zero-clone SHA-256 verified setup), then install the underlying CLI once via pipx install unslop or uv tool install unslop.",
            ),
            (
                "Why use --deterministic when running unslop in CI?",
                "The --deterministic flag guarantees identical output for identical input across runs, preventing noisy diffs in Git hooks and automated pull-request checks.",
            ),
        ),
    },
    "heydamir-unslop": {
        "title_en": "Unslop UI Skill (heydamir-unslop): Fix AI-Looking UI — VAS",
        "h1_en": "Unslop UI Skill (heydamir-unslop): Turn Vibecoded Screens into Craft",
        "desc_en": "Install Damir Sokolovsky's CC BY 4.0 unslop UI skill (heydamir-unslop) without NPX for Claude Code, Cursor, Codex, and Antigravity. Fixes spacing, color, icons, copy, type, and layout in 9 ordered passes.",
        "what_it_changes": (
            "<p>Created by Damir Sokolovsky (<code>@heydamir</code>, CC BY 4.0), <strong>heydamir-unslop</strong> audits an existing React, Tailwind, HTML, or CSS screen for AI design tells (purple gradients, glowing chrome, emoji labels, uneven spacing, hype copy) and fixes them in nine ordered redline passes while preserving every real feature and section.</p>"
            "<ul>"
            "<li><strong>Five-line direction first:</strong> Anchors the redesign to the real product (Product, Character, World, Moments, Signature) before touching CSS.</li>"
            "<li><strong>Nine ordered passes:</strong> Fixes Spacing (4px grid), Color (one neutral ramp + one accent), Icons (unified stroke line icons), Copy, Type, Layout, Details, Visuals, and Motion in sequence.</li>"
            "<li><strong>UI unslop vs. text unslop:</strong> Need to strip AI writing patterns in Markdown or CI pipelines instead? Use the companion <a href=\"../unslop/\">unslop</a> CLI skill.</li>"
            "</ul>"
        ),
        "prompts": (
            "Use the heydamir-unslop skill to audit our landing page, list every slop sign with its file location, propose the 5-line direction, and wait for my approval before editing.",
            "Apply heydamir-unslop in light-polish mode to our dashboard sidebar and cards: align spacing to a 4px grid, replace emoji icons with unified line icons, and remove neon glows.",
        ),
        "related_skills": (
            ("unslop", "unslop (deterministic CLI skill for stripping AI writing patterns)"),
            ("frontend-design", "frontend-design (two-pass UI direction for new interfaces)"),
            ("taste-design", "taste-design (anti-generic DESIGN.md rules for Stitch)"),
            ("refactoring-ui", "refactoring-ui (practical hierarchy and spacing refinements)"),
        ),
        "related_blog": None,
        "faqs": (
            (
                "How do I install Damir Sokolovsky's unslop UI skill without NPX?",
                "Run ./vas install heydamir-unslop --target <agent> --mode link using VAS CLI (Python 3 standard library only), or click Copy Agent Prompt on VAS for zero-clone SHA-256 verified installation.",
            ),
            (
                "Does heydamir-unslop rewrite my app's features or framework?",
                "No. It preserves your existing features, content, section order, and stack (React, Tailwind, HTML, or CSS) while upgrading spacing, color contrast, typography, icons, and visual craft.",
            ),
            (
                "What license does heydamir-unslop use?",
                "It is licensed under CC BY 4.0 by Damir Sokolovsky (@heydamir); VAS preserves upstream attribution and license files in the installed skill directory.",
            ),
        ),
    },
    "superpowers": {
        "title_en": "Superpowers Skill: TDD & Planning for AI Coding Agents — VAS",
        "h1_en": "Superpowers Skill: Disciplined Software Engineering for Coding Agents",
        "desc_en": "Install Jesse Vincent's MIT-licensed Superpowers skill (obra/superpowers) without NPX for Claude Code, Cursor, Codex, and Antigravity. Chains brainstorming, planning, TDD, debugging, and verification.",
        "what_it_changes": (
            "<p><strong>Superpowers</strong> (by Jesse Vincent, <code>obra/superpowers</code>, MIT) shifts AI coding agents from impulsive vibe coding into a repeatable 7-stage engineering workflow by orchestrating 14 composable skills across intent design, implementation planning, test-driven development, systematic debugging, and evidence-based verification.</p>"
            "<ul>"
            "<li><strong>7-stage engineering lifecycle:</strong> Brainstorming → Writing Plans → Execution &amp; TDD (Red-Green-Refactor) → Subagent-Driven Development → 4-Phase Systematic Debugging → Verification Before Completion → Finishing Development Branch.</li>"
            "<li><strong>Hard quality gates:</strong> Requires a failing test before implementation code and verified command output before claiming any task is complete.</li>"
            "<li><strong>Composable install:</strong> Install the master <code>superpowers</code> orchestrator alongside foundational skills (<code>brainstorming</code>, <code>test-driven-development</code>, <code>systematic-debugging</code>, <code>verification-before-completion</code>) in one zero-NPX command.</li>"
            "</ul>"
        ),
        "prompts": (
            "Use the superpowers skill to take this feature request through brainstorming, a granular implementation plan, and strict TDD before touching production files.",
            "Apply the superpowers systematic-debugging and verification-before-completion workflow to isolate this failing test with root-cause evidence rather than guesswork.",
        ),
        "related_skills": (
            ("systematic-debugging", "systematic-debugging (4-phase root cause analysis)"),
            ("code-review", "code-review (structured PR and diff review checklists)"),
            ("webapp-testing", "webapp-testing (automated browser and E2E verification)"),
            ("skillevaluator", "skillevaluator (evaluate agent skill quality and impact)"),
        ),
        "related_blog": ("phuong-phap-luan-superpowers-cho-ai-coding-agent", "Superpowers Methodology for AI Coding Agents (Guide)"),
        "faqs": (
            (
                "How do I install the Superpowers skill for Claude Code, Codex, Cursor, or Antigravity without NPX?",
                "Run ./vas install superpowers --target <agent> --mode link (or install the full core bundle with ./vas install superpowers using-superpowers brainstorming test-driven-development systematic-debugging --target workspace --mode link), or use Copy Agent Prompt on VAS for zero-clone setup.",
            ),
            (
                "What makes Superpowers different from a single coding prompt?",
                "Superpowers orchestrates 14 specialized skills that enforce spec clarification before coding, failing tests before implementation (TDD), 4-phase root-cause debugging, and verified test logs before completion.",
            ),
            (
                "Is Superpowers on VAS free and open-source?",
                "Yes. Superpowers is MIT-licensed (obra/superpowers by Jesse Vincent) and available free on VAS with SHA-256 manifest verification and zero paywall.",
            ),
        ),
    },
    "impeccable": {
        "title_en": "Impeccable Skill: Frontend UI Critique & Polish — VAS",
        "h1_en": "Impeccable Skill: Design, Critique, Polish, and Harden Product UI",
        "desc_en": "Install the impeccable SKILL.md without NPX for Claude Code, Cursor, Codex, and Antigravity. Covers UX hierarchy, typography, color, motion, accessibility, responsive edge cases, and DESIGN.md.",
        "what_it_changes": (
            "<p><strong>impeccable</strong> gives coding agents a structured design-engineering workflow for building, critiquing, simplifying, hardening, and animating web and mobile product interfaces—from landing pages and dashboards to forms, onboarding, and empty states.</p>"
            "<ul>"
            "<li><strong>Full lifecycle modes:</strong> Supports greenfield design, UX critique, visual polish, simplification of loud screens, boldening bland screens, and accessibility/edge-case hardening.</li>"
            "<li><strong>Design-system continuity:</strong> Reads or establishes <code>DESIGN.md</code> tokens so typography, spacing, contrast, and interaction states stay consistent across components.</li>"
            "<li><strong>Responsive &amp; accessible by default:</strong> Checks keyboard navigation, focus states, tap targets, and reduced-motion preferences alongside visual craft.</li>"
            "</ul>"
        ),
        "prompts": (
            "Use the impeccable skill to critique our checkout form for hierarchy, error states, keyboard focus, and mobile tap targets, then apply the highest-impact fixes.",
            "Apply impeccable to document our existing UI palette, spacing, and typography tokens into DESIGN.md and polish the empty state on the dashboard.",
        ),
        "related_skills": (
            ("frontend-design", "frontend-design (two-pass UI direction from scratch)"),
            ("refactoring-ui", "refactoring-ui (Twelve Laws UI diagnostic rulebook)"),
            ("heydamir-unslop", "heydamir-unslop (9-pass redline cleanup for vibecoded UI)"),
            ("taste-design", "taste-design (anti-generic DESIGN.md rules for Stitch)"),
        ),
        "related_blog": ("top-ai-agent-skills-cho-thiet-ke-ui-ux-chuyen-nghiep", "Top AI Agent Skills for Professional UI/UX Design"),
        "faqs": (
            (
                "How do I install the impeccable skill without NPX?",
                "Run ./vas install impeccable --target <agent> --mode link using the Python 3 VAS CLI, or click Copy Agent Prompt on VAS for zero-clone SHA-256 verified installation.",
            ),
            (
                "When should I choose impeccable over frontend-design?",
                "Use impeccable when you need an all-in-one product UI suite covering critique, polish, simplification, accessibility hardening, and DESIGN.md documentation; use frontend-design for a focused two-pass aesthetic direction on a new brief.",
            ),
            (
                "Does impeccable work on native mobile screens as well as web UI?",
                "Yes. It covers websites, landing pages, SaaS dashboards, component libraries, and native iOS or Android interface screens.",
            ),
        ),
    },
    "refactoring-ui": {
        "title_en": "Refactoring UI Skill: Diagnostic Web UI Rulebook — VAS",
        "h1_en": "Refactoring UI Skill: Hierarchy, Spacing, and Color Diagnostics",
        "desc_en": "Install the refactoring-ui SKILL.md without NPX for Claude Code, Cursor, Codex, and Antigravity. Applies the Twelve Laws and structured Tokens, Build, and Refine workflows to web UI.",
        "what_it_changes": (
            "<p>Distilled from <em>Refactoring UI</em> by Adam Wathan and Steve Schoger, <strong>refactoring-ui</strong> acts as a diagnostic rulebook that detects why a screen looks amateurish before changing a single CSS property, then routes work through Tokens, Build, or Refine workflows.</p>"
            "<ul>"
            "<li><strong>Detect before you decide (Step 0):</strong> Audits visual hierarchy, contrast, spacing scale, and font weights instead of making random cosmetic tweaks.</li>"
            "<li><strong>The Twelve Laws:</strong> Enforces practical rules such as de-emphasizing secondary labels, limiting border/shadow noise, and using spacing to communicate grouping.</li>"
            "<li><strong>Three targeted workflows:</strong> Workflow A (design tokens), Workflow B (new component/page build), and Workflow C (refining existing UI).</li>"
            "</ul>"
        ),
        "prompts": (
            "Use the refactoring-ui skill in Workflow C (Refine) to audit our pricing table hierarchy, button weight, and spacing rhythm, listing exact CSS changes.",
            "Apply refactoring-ui Workflow A (Tokens) to define a clean neutral ramp, semantic colors, and modular spacing scale for our React dashboard.",
        ),
        "related_skills": (
            ("impeccable", "impeccable (full UX critique, polish, and a11y hardening)"),
            ("frontend-design", "frontend-design (distinctive visual identity from a brief)"),
            ("heydamir-unslop", "heydamir-unslop (9-pass cleanup for AI-looking screens)"),
            ("apple-design", "apple-design (Apple HIG standards for iOS/macOS)"),
        ),
        "related_blog": ("top-ai-agent-skills-cho-thiet-ke-ui-ux-chuyen-nghiep", "Top AI Agent Skills for Professional UI/UX Design"),
        "faqs": (
            (
                "How do I install refactoring-ui for Claude Code, Cursor, Codex, or Antigravity?",
                "Run ./vas install refactoring-ui --target <agent> --mode link with the Python 3 VAS CLI (zero NPX), or use Copy Agent Prompt on VAS for zero-clone SHA-256 verified setup.",
            ),
            (
                "Does refactoring-ui require Tailwind CSS?",
                "No. Its diagnostic laws, spacing scales, and hierarchy rules apply equally to plain CSS, CSS Modules, Tailwind, and component libraries.",
            ),
            (
                "What are the three workflows inside refactoring-ui?",
                "Workflow A defines design tokens, Workflow B guides building new pages or components, and Workflow C diagnoses and refines existing screens that feel off.",
            ),
        ),
    },
    "webapp-testing": {
        "title_en": "Webapp Testing Skill: Playwright Verification for Agents — VAS",
        "h1_en": "Webapp Testing Skill: Local Playwright E2E and Visual Checks",
        "desc_en": "Install the webapp-testing SKILL.md without NPX for Claude Code, Cursor, Codex, and Antigravity. Uses Playwright reconnaissance-then-action patterns, server lifecycle helpers, and screenshot verification.",
        "what_it_changes": (
            "<p><strong>webapp-testing</strong> equips AI coding agents with a deterministic Playwright toolkit for testing local web apps, inspecting rendered DOM state, capturing screenshots, and surfacing browser console errors without flaky guessing.</p>"
            "<ul>"
            "<li><strong>Reconnaissance-then-action pattern:</strong> Inspects live rendered selectors and page state before writing assertions so tests match the real UI.</li>"
            "<li><strong>Managed local servers:</strong> Includes the bundled <code>with_server.py</code> helper to start local dev servers cleanly, run Playwright checks, and tear processes down automatically.</li>"
            "<li><strong>Visual &amp; log evidence:</strong> Captures desktop/mobile screenshots and console/network errors so regressions are verified rather than assumed fixed.</li>"
            "</ul>"
        ),
        "prompts": (
            "Use the webapp-testing skill to start our local app via with_server.py, verify login and navigation flows in Playwright, and report any console errors or layout overflows.",
            "Apply webapp-testing to write a focused Playwright regression check for our search filter and capture desktop and 390px mobile screenshots.",
        ),
        "related_skills": (
            ("superpowers", "superpowers (TDD, debugging, and verification-before-completion)"),
            ("systematic-debugging", "systematic-debugging (4-phase root cause isolation)"),
            ("code-review", "code-review (standards and spec diff review)"),
            ("skillevaluator", "skillevaluator (evaluate and benchmark agent skills)"),
        ),
        "related_blog": ("kiem-thu-web-voi-playwright", "Web Testing with Playwright and AI Agents"),
        "faqs": (
            (
                "How do I install webapp-testing without NPX?",
                "Run ./vas install webapp-testing --target <agent> --mode link using the Python 3 VAS CLI, or click Copy Agent Prompt on VAS for zero-clone SHA-256 verified installation.",
            ),
            (
                "Why does webapp-testing include with_server.py?",
                "with_server.py starts one or more local servers, waits until their ports accept requests, executes your Playwright test script, and guarantees clean process shutdown afterward.",
            ),
            (
                "What is the reconnaissance-then-action pattern?",
                "The agent first inspects rendered DOM elements, ARIA roles, and console output on the running page before writing clicks or assertions, avoiding brittle invented selectors.",
            ),
        ),
    },
    "code-review": {
        "title_en": "Code Review Skill: Standards & Spec PR Audits (Zero NPX) — VAS",
        "h1_en": "Code Review Skill: Two-Axis Diff Review by Matt Pocock",
        "desc_en": "Install Matt Pocock's MIT-licensed code-review SKILL.md without NPX for Claude Code, Cursor, Codex, and Antigravity. Audits diffs along both repo standards and originating spec.",
        "what_it_changes": (
            "<p>Authored by Matt Pocock (MIT), <strong>code-review</strong> structures pull-request and branch reviews along two explicit axes—<strong>Standards</strong> (does the code follow documented repository rules?) and <strong>Spec</strong> (does it actually satisfy the originating issue or specification?)—so agents catch real bugs instead of nitpicking style.</p>"
            "<ul>"
            "<li><strong>Fixed-point diff scope:</strong> Reviews changes cleanly since a commit, branch, tag, or merge-base with exact file and line citations.</li>"
            "<li><strong>Two-axis accountability:</strong> Separates code-quality/standards violations from missing edge cases or spec drift.</li>"
            "<li><strong>Actionable verdicts:</strong> Prioritizes regressions, security issues, and missing tests over subjective formatting comments.</li>"
            "</ul>"
        ),
        "prompts": (
            "Use the code-review skill to review all changes since origin/main against our AGENTS.md standards and the feature spec, listing blocking issues first.",
            "Run code-review on the last 3 commits and flag any silent error handling, missing edge-case tests, or API contract drift.",
        ),
        "related_skills": (
            ("superpowers", "superpowers (complete TDD and planning lifecycle)"),
            ("systematic-debugging", "systematic-debugging (4-phase root cause analysis)"),
            ("webapp-testing", "webapp-testing (Playwright E2E verification)"),
            ("cloudflare-security-audit", "cloudflare-security-audit (cloud and app security checks)"),
        ),
        "related_blog": ("review-pull-request-bang-ai", "AI Pull Request Reviews with Structured Skills"),
        "faqs": (
            (
                "How do I install the code-review skill without NPX?",
                "Run ./vas install code-review --target <agent> --mode link via the Python 3 VAS CLI, or click Copy Agent Prompt on VAS for zero-clone SHA-256 verified setup.",
            ),
            (
                "What are the two axes in Matt Pocock's code-review skill?",
                "Axis 1 (Standards) checks adherence to the repository's documented conventions and safety rules; Axis 2 (Spec) verifies that every requirement and edge case from the originating issue is actually met.",
            ),
            (
                "Can code-review run on uncommitted local changes?",
                "Yes. You can point it at your current working diff, a specific commit range, or a branch merge-base before opening a pull request.",
            ),
        ),
    },
    "skillevaluator": {
        "title_en": "NVIDIA SkillEvaluator Skill: Benchmark AI Agent Skills — VAS",
        "h1_en": "NVIDIA SkillEvaluator Skill: Validate and Score SKILL.md Quality",
        "desc_en": "Install the Apache-2.0 NVIDIA SkillEvaluator SKILL.md without NPX. Validate SKILL.md structure, author evals.json benchmarks, and interpret quality gates across 7 coding agents.",
        "what_it_changes": (
            "<p>Built by NVIDIA (Apache-2.0), <strong>skillevaluator</strong> teaches coding agents how to run, configure, and interpret NVIDIA's multi-tier <code>SkillEvaluator</code> framework—measuring both static <code>SKILL.md</code> quality and real task-outcome lift before skills reach production.</p>"
            "<ul>"
            "<li><strong>Static &amp; behavioral tiers:</strong> Guides agents through lightweight quality checks, security hygiene, and benchmark evaluation runs via <code>evals.json</code>.</li>"
            "<li><strong>Clear verdict interpretation:</strong> Explains pass/fail exit codes, rubric breakdowns, and concrete remediation steps when a skill underperforms.</li>"
            "<li><strong>CI quality gating:</strong> Helps teams gate new or edited agent skills with reproducible evaluation configs before merging.</li>"
            "</ul>"
        ),
        "prompts": (
            "Use the skillevaluator skill to validate skills/my-skill/SKILL.md, explain any rubric deductions, and draft an evals.json test suite for it.",
            "Apply skillevaluator to interpret our latest benchmark report and identify which instructions in SKILL.md caused the failed assertions.",
        ),
        "related_skills": (
            ("superpowers", "superpowers (verification-before-completion and skill authoring)"),
            ("skillshare", "skillshare (sync and share verified skills across agents)"),
            ("webapp-testing", "webapp-testing (automated browser verification)"),
            ("code-review", "code-review (two-axis standards and spec review)"),
        ),
        "related_blog": ("danh-gia-kiem-thu-agent-skill-skillevaluator", "Evaluating and Testing Agent Skills with NVIDIA SkillEvaluator"),
        "faqs": (
            (
                "How do I install the NVIDIA skillevaluator skill without NPX?",
                "Run ./vas install skillevaluator --target <agent> --mode link using the Python 3 VAS CLI, or use Copy Agent Prompt on VAS for zero-clone SHA-256 verified installation.",
            ),
            (
                "What does NVIDIA SkillEvaluator check?",
                "It evaluates SKILL.md structure, clarity, security hygiene, and measurable task-level effectiveness using evals.json test cases and rubric verdicts.",
            ),
            (
                "What license is skillevaluator published under?",
                "It is open-source under the Apache-2.0 license by Christopher Kevin (NVIDIA), with full upstream attribution preserved in VAS.",
            ),
        ),
    },
    "motion-prompt": {
        "title_en": "Motion Prompt Skill: 192 Canvas 2D Visual Effects — VAS",
        "h1_en": "Motion Prompt Skill: 192 Named Canvas 2D Motion & UI Effects",
        "desc_en": "Install the MIT-licensed motion-prompt SKILL.md (Zero NPX) by Shohei Ohtaki. Gives AI agents 192 named visual effects (#001-#192) with runnable dependency-free Canvas 2D references.",
        "what_it_changes": (
            "<p>Created by Shohei Ohtaki (MIT), <strong>motion-prompt</strong> gives coding and video agents a shared visual vocabulary of <strong>192 numbered effects (#001 to #192)</strong> spanning motion graphics, camera transitions, UI micro-interactions, landing-page effects, and lighting styles—each backed by a runnable, dependency-free Canvas 2D reference.</p>"
            "<ul>"
            "<li><strong>Exact effect naming:</strong> Eliminates vague prompts like \"make it dynamic\" by letting you pick numbered effects with deterministic motion curves.</li>"
            "<li><strong>Zero-dependency Canvas 2D code:</strong> Agents can adapt the bundled reference implementations directly into web pages, interactive demos, or video frames.</li>"
            "<li><strong>Cross-medium ready:</strong> Works for web landing pages, UI components, still-image look development, and AI video-generation prompts.</li>"
            "</ul>"
        ),
        "prompts": (
            "Use the motion-prompt skill to recommend 5 subtle hero background effects from the 192-effect catalog that respect prefers-reduced-motion, then implement my pick in vanilla Canvas 2D.",
            "Apply motion-prompt to translate a kinetic typography transition into a precise video-generation prompt and Canvas 2D preview.",
        ),
        "related_skills": (
            ("remotion-create", "remotion-create (programmatic React video creation)"),
            ("frontend-design", "frontend-design (restrained, intentional UI motion)"),
            ("video-shotcraft", "video-shotcraft (product demo and commercial video pacing)"),
            ("animated-motion-diagram", "animated-motion-diagram (animated technical architecture diagrams)"),
        ),
        "related_blog": ("thu-vien-motion-prompt-192-hieu-ung-canvas-2d", "Motion Prompt Library: 192 Canvas 2D Effects for AI Agents"),
        "faqs": (
            (
                "How do I install motion-prompt without NPX?",
                "Run ./vas install motion-prompt --target <agent> --mode link using the Python 3 VAS CLI, or click Copy Agent Prompt on VAS for zero-clone SHA-256 verified installation.",
            ),
            (
                "Do the 192 motion-prompt effects require external JavaScript libraries?",
                "No. Each effect includes a runnable, dependency-free Canvas 2D reference implementation that agents can adapt cleanly.",
            ),
            (
                "Can motion-prompt be used for both web UI and video generation?",
                "Yes. It includes dedicated workflows for web pages/still images as well as structured descriptions for video-generation models.",
            ),
        ),
    },
    "remotion-create": {
        "title_en": "Remotion Create Skill: Code-First React Videos — VAS",
        "h1_en": "Remotion Create Skill: Scaffold and Build React Videos with AI",
        "desc_en": "Install the remotion-create SKILL.md without NPX for Claude Code, Cursor, Codex, and Antigravity. Guides project scaffolding, live preview, multi-scene timelines, and TailwindCSS styling.",
        "what_it_changes": (
            "<p><strong>remotion-create</strong> guides AI coding agents through scaffolding, previewing, and building programmatic React videos with Remotion—structuring multi-scene timelines, TailwindCSS styling, and interactive previews cleanly before final render.</p>"
            "<ul>"
            "<li><strong>Preview-first workflow:</strong> Opens the Remotion Studio preview before writing complex scenes so timing, framing, and typography are verified iteratively.</li>"
            "<li><strong>Clip timelines vs. multi-scene videos:</strong> Routes the architecture cleanly depending on whether you are assembling clips or choreographing animated React compositions.</li>"
            "<li><strong>Pairs with render &amp; captions:</strong> Composes directly with <code>remotion-render</code> and <code>remotion-captions</code> for end-to-end automated video production.</li>"
            "</ul>"
        ),
        "prompts": (
            "Use the remotion-create skill to scaffold a 30-second 1080p product launch video with 4 animated scenes and TailwindCSS, opening the preview before refining animations.",
            "Apply remotion-create to structure a multi-scene technical explainer timeline with synchronized captions and clean scene transitions.",
        ),
        "related_skills": (
            ("remotion-render", "remotion-render (export and render Remotion compositions)"),
            ("remotion-captions", "remotion-captions (timed captions and subtitles for Remotion)"),
            ("motion-prompt", "motion-prompt (192 Canvas 2D motion and transition effects)"),
            ("video-shotcraft", "video-shotcraft (product commercial storyboarding)"),
        ),
        "related_blog": ("tao-video-voi-claude-code-remotion", "Create Programmatic Videos with Claude Code and Remotion"),
        "faqs": (
            (
                "How do I install remotion-create across my AI coding agents without NPX?",
                "Run ./vas install remotion-create --target <agent> --mode link via the Python 3 VAS CLI (or install the full trio with ./vas install remotion-create remotion-render remotion-captions --target antigravity --mode link), or use Copy Agent Prompt on VAS.",
            ),
            (
                "Why does remotion-create open the preview before building scenes?",
                "Launching the live preview early lets you verify frame dimensions, fonts, and animation timing scene by scene instead of debugging a broken final MP4 render.",
            ),
            (
                "Which companion skills pair best with remotion-create?",
                "Pair it with remotion-render for video export, remotion-captions for synchronized subtitles, and motion-prompt or video-shotcraft for motion choreography.",
            ),
        ),
    },
    "humanizer": {
        "title_en": "Humanizer Skill: Remove AI Writing Tells (Zero NPX) — VAS",
        "h1_en": "Humanizer Skill: Natural Editing Based on Wikipedia AI Writing Signs",
        "desc_en": "Install the MIT-licensed humanizer SKILL.md without NPX for Claude Code, Cursor, Codex, and Antigravity. Detects inflated hype, filler, hedging, and AI grammar patterns.",
        "what_it_changes": (
            "<p>Based on Wikipedia's comprehensive <em>Signs of AI writing</em> guide (MIT), <strong>humanizer</strong> systematically audits drafts across content, language, grammar, style, communication, and filler patterns—turning generic LLM prose into concrete, direct human writing.</p>"
            "<ul>"
            "<li><strong>Pattern-by-pattern cleanup:</strong> Catches inflated significance claims, rule-of-three padding, excessive hedging, em-dash overuse, and promotional adjectives.</li>"
            "<li><strong>Preserves voice &amp; facts:</strong> Adds clarity and personality without inventing statistics or altering technical accuracy.</li>"
            "<li><strong>Complements CLI unslop:</strong> Use <code>humanizer</code> for editorial rewriting in chat and pair with <a href=\"../unslop/\">unslop</a> for deterministic CI pipeline checks.</li>"
            "</ul>"
        ),
        "prompts": (
            "Use the humanizer skill to edit this product release post: cut inflated hype, remove filler transitions, and keep all technical metrics exact.",
            "Apply humanizer to review our README introduction and list every AI writing pattern you replaced.",
        ),
        "related_skills": (
            ("unslop", "unslop (deterministic CLI post-processor for CI and pre-commit)"),
            ("heydamir-unslop", "heydamir-unslop (visual UI cleanup for AI-looking screens)"),
            ("copywriting", "copywriting (clear conversion and landing page copy)"),
            ("brand-voice", "brand-voice (repeatable editorial voice system)"),
        ),
        "related_blog": None,
        "faqs": (
            (
                "How do I install the humanizer skill without NPX?",
                "Run ./vas install humanizer --target <agent> --mode link via the Python 3 VAS CLI (zero NPX), or click Copy Agent Prompt on VAS for zero-clone SHA-256 verified installation.",
            ),
            (
                "How is humanizer different from unslop?",
                "humanizer guides the AI agent to rewrite prose interactively using Wikipedia's Signs of AI writing rubric, while unslop runs as a deterministic shell CLI step (unslop --stdin --deterministic) suited for Git hooks and CI.",
            ),
            (
                "Does humanizer work on technical documentation and blog posts?",
                "Yes. It removes vague filler and promotional phrasing while keeping technical terms, code snippets, and verified metrics intact.",
            ),
        ),
    },
    "skillshare": {
        "title_en": "Skillshare Skill: Sync Skills & MCP Across AI Agents — VAS",
        "h1_en": "Skillshare Skill: Manage and Sync Agent Skills, Hooks, and MCP",
        "desc_en": "Install the MIT-licensed skillshare SKILL.md (by runkids) without NPX. Configure Skillshare CLI to install, audit, and sync skills, hooks, plugins, and MCP across coding agents.",
        "what_it_changes": (
            "<p>Created by <code>runkids</code> (MIT), <strong>skillshare</strong> teaches coding agents how to run the Skillshare CLI safely—keeping skills, custom agents, hooks, plugins, and MCP configurations synchronized across Claude Code, Cursor, Codex, Antigravity, Windsurf, and Cline without manual folder drifting.</p>"
            "<ul>"
            "<li><strong>Scoped resource sync:</strong> Separates workspace vs. global skill scopes and checks conflicts before applying updates.</li>"
            "<li><strong>End-to-end agent configuration:</strong> Covers skills, hooks, plugins, shared memory notes, and MCP connection hygiene in one workflow.</li>"
            "<li><strong>Pairs cleanly with VAS:</strong> Use <code>./vas</code> for zero-NPX catalog installs and <code>skillshare</code> for cross-tool synchronization across machines.</li>"
            "</ul>"
        ),
        "prompts": (
            "Use the skillshare skill to inspect our current skill directories across Claude Code, Cursor, and Codex and plan a safe sync without overwriting local edits.",
            "Apply skillshare to document a team workflow for sharing project skills and MCP settings across contributors.",
        ),
        "related_skills": (
            ("skillevaluator", "skillevaluator (benchmark and score SKILL.md quality)"),
            ("superpowers", "superpowers (structured multi-skill engineering workflow)"),
            ("code-review", "code-review (two-axis standards and spec diff review)"),
        ),
        "related_blog": ("dong-bo-va-chia-se-skill-agent-voi-skillshare", "Sync and Share AI Agent Skills with Skillshare"),
        "faqs": (
            (
                "How do I install the skillshare skill without NPX?",
                "Run ./vas install skillshare --target <agent> --mode link using the Python 3 VAS CLI, or click Copy Agent Prompt on VAS for zero-clone SHA-256 verified setup.",
            ),
            (
                "What resources can the skillshare skill help manage?",
                "It covers SKILL.md skills, custom agents, lifecycle hooks, plugins, shared memory notes, and MCP server configurations across supported AI tools.",
            ),
            (
                "Is skillshare open-source?",
                "Yes. It is published under the MIT license by runkids, with full upstream attribution preserved in VAS.",
            ),
        ),
    },
    "docker-expert": {
        "title_en": "Docker Expert Skill: Production Multi-Stage & Security — VAS",
        "h1_en": "Docker Expert Skill: Multi-Stage Builds and Container Hardening",
        "desc_en": "Install the docker-expert SKILL.md without NPX for Claude Code, Cursor, Codex, and Antigravity. Covers multi-stage optimization, non-root security hardening, and production Compose.",
        "what_it_changes": (
            "<p><strong>docker-expert</strong> guides coding agents through production containerization: trimming bloated image layers with multi-stage builds, enforcing non-root runtime security, pinning base digests, and diagnosing container networking or healthcheck failures systematically.</p>"
            "<ul>"
            "<li><strong>Smaller, faster images:</strong> Applies deterministic layer caching, minimal runtime base images, and strict <code>.dockerignore</code> hygiene.</li>"
            "<li><strong>Security hardening checklist:</strong> Enforces non-root users, read-only root filesystems where possible, secret-free layers, and dropped Linux capabilities.</li>"
            "<li><strong>Production diagnostics:</strong> Walks through OOM kills, zombie processes, healthcheck tuning, and Compose startup ordering.</li>"
            "</ul>"
        ),
        "prompts": (
            "Use the docker-expert skill to audit our Dockerfile and docker-compose.yml for image size, layer caching, non-root execution, and secret leakage.",
            "Apply docker-expert to convert our single-stage Python/Node Dockerfile into a hardened multi-stage production build with healthchecks.",
        ),
        "related_skills": (
            ("n8n-self-hosting", "n8n-self-hosting (Docker Compose + Caddy HTTPS deployment)"),
            ("cloudflare-security-audit", "cloudflare-security-audit (cloud and edge security review)"),
            ("code-review", "code-review (standards and spec diff review)"),
            ("superpowers", "superpowers (TDD and verified deployment changes)"),
        ),
        "related_blog": ("dong-goi-docker-chuan-production-voi-ai-agent", "Production Docker Packaging with AI Coding Agents"),
        "faqs": (
            (
                "How do I install docker-expert without NPX?",
                "Run ./vas install docker-expert --target <agent> --mode link via the Python 3 VAS CLI, or click Copy Agent Prompt on VAS for zero-clone SHA-256 verified installation.",
            ),
            (
                "What security checks does docker-expert enforce?",
                "It checks for non-root users, pinned base image versions, secret exclusion from build layers, minimal runtime dependencies, and proper container healthchecks.",
            ),
            (
                "Does docker-expert cover Docker Compose as well as Dockerfiles?",
                "Yes. It covers Dockerfile multi-stage builds, Compose service health/networking patterns, and common runtime failure diagnostics.",
            ),
        ),
    },
    "apple-design": {
        "title_en": "Apple HIG Design Skill: iOS & macOS UI Review — VAS",
        "h1_en": "Apple Design Skill: Human Interface Guidelines Review for AI Agents",
        "desc_en": "Install the MIT-licensed apple-design SKILL.md without NPX. Audits iOS, macOS, and cross-platform UI against Apple HIG: navigation, Dynamic Type, dark mode, Liquid Glass, and accessibility.",
        "what_it_changes": (
            "<p>Authored by <code>dickwu</code> (MIT), <strong>apple-design</strong> equips AI agents with structured Apple Human Interface Guidelines (HIG) checklists to review and improve iOS, macOS, and cross-platform apps—checking native navigation patterns, touch targets, typography scales, dark mode contrast, Liquid Glass surfaces, and VoiceOver accessibility.</p>"
            "<ul>"
            "<li><strong>Platform-authentic patterns:</strong> Flags web-style anti-patterns on iOS/macOS and recommends native sheets, tab bars, toolbars, and focus hierarchies.</li>"
            "<li><strong>Accessibility &amp; Dynamic Type:</strong> Verifies minimum 44pt tap targets, legible contrast across light/dark appearances, and scalable text layouts.</li>"
            "<li><strong>Review &amp; improvement modes:</strong> Runs either a focused design critique report or concrete component-level refinement passes.</li>"
            "</ul>"
        ),
        "prompts": (
            "Use the apple-design skill to run a full Apple HIG review on our SwiftUI navigation bar, sheet presentation, Dynamic Type scaling, and dark mode contrast.",
            "Apply apple-design in improvement mode to align our settings screen with macOS native spacing, typography hierarchy, and accessibility labels.",
        ),
        "related_skills": (
            ("frontend-design", "frontend-design (distinctive visual design for web UI)"),
            ("impeccable", "impeccable (cross-platform UI critique, polish, and hardening)"),
            ("refactoring-ui", "refactoring-ui (visual hierarchy and spacing diagnostics)"),
            ("taste-design", "taste-design (semantic DESIGN.md rules)"),
        ),
        "related_blog": ("thiet-ke-ui-ux-chuan-apple-hig-voi-ai-agent", "Designing UI/UX to Apple HIG Standards with AI Agents"),
        "faqs": (
            (
                "How do I install the apple-design HIG skill without NPX?",
                "Run ./vas install apple-design --target <agent> --mode link using the Python 3 VAS CLI, or click Copy Agent Prompt on VAS for zero-clone SHA-256 verified setup.",
            ),
            (
                "Does apple-design cover both iOS and macOS interfaces?",
                "Yes. It reviews iOS, macOS, and cross-platform mobile/desktop screens for HIG navigation, typography, dark mode, Liquid Glass materials, and accessibility.",
            ),
            (
                "What license does apple-design use?",
                "It is open-source under the MIT license (by dickwu), with upstream attribution preserved in VAS.",
            ),
        ),
    },
    "ai-search": {
        "title_en": "AI Search (AEO/GEO) Skill: Audit ChatGPT & Perplexity — VAS",
        "h1_en": "AI Search Skill: Measure and Improve AEO / GEO Citations",
        "desc_en": "Install the ai-search SKILL.md without NPX for Claude Code, Cursor, Codex, and Antigravity. Audits whether ChatGPT, Perplexity, Gemini, and Google AI answers cite your site.",
        "what_it_changes": (
            "<p><strong>ai-search</strong> runs evidence-based Answer Engine Optimization (AEO) and Generative Engine Optimization (GEO) workflows across three modes—<strong>AUDIT</strong>, <strong>OPTIMIZE</strong>, and <strong>MONITOR</strong>—scoring how often ChatGPT, Perplexity, Gemini, and Google AI Overviews name and cite your pages for real buyer questions.</p>"
            "<ul>"
            "<li><strong>Observed-answer scoring:</strong> Evaluates real citations and explains why winning pages earn inclusion instead of guessing abstract scores.</li>"
            "<li><strong>Actionable page fixes:</strong> Identifies missing structured data, unclear entity definitions, and direct-answer gaps you can fix on existing pages.</li>"
            "<li><strong>Repeatable monitoring:</strong> Supports non-interactive re-checks to track citation progress after shipping content updates.</li>"
            "</ul>"
        ),
        "prompts": (
            "Use the ai-search skill in AUDIT mode for our website across 10 core buyer questions, compare the winning cited pages, and prioritize the top 3 on-page fixes.",
            "Apply ai-search in OPTIMIZE mode to tighten our hub page definitions, FAQ schema, and citation-ready comparison tables.",
        ),
        "related_skills": (
            ("seo-geo", "seo-geo (technical SEO and generative search optimization)"),
            ("site-audit", "site-audit (technical crawl and indexing checklist)"),
            ("keyword-research", "keyword-research (search demand and intent prioritization)"),
            ("humanizer", "humanizer (clear, credible editorial prose)"),
        ),
        "related_blog": ("toi-uu-seo-va-ai-search", "Optimizing SEO and AI Search (AEO/GEO) with AI Agents"),
        "faqs": (
            (
                "How do I install the ai-search skill without NPX?",
                "Run ./vas install ai-search --target <agent> --mode link via the Python 3 VAS CLI, or use Copy Agent Prompt on VAS for zero-clone SHA-256 verified setup.",
            ),
            (
                "Which AI search engines does the ai-search skill cover?",
                "It evaluates citations and visibility across ChatGPT, Perplexity, Gemini, and Google AI answers across Audit, Optimize, and Monitor modes.",
            ),
            (
                "Does ai-search replace traditional technical SEO?",
                "No. It builds on clean crawling, canonicals, and structured data by sharpening entity clarity and direct answers so AI search engines cite your pages accurately.",
            ),
        ),
    },
    "n8n-self-hosting": {
        "title_en": "n8n Self-Hosting Skill: Docker Compose & Caddy HTTPS — VAS",
        "h1_en": "n8n Self-Hosting Skill: Production Linux VM Setup via SSH",
        "desc_en": "Install the MIT-licensed n8n-self-hosting SKILL.md without NPX. Deploys production n8n on Linux using Docker Compose, Caddy automatic HTTPS, and strict secret hygiene.",
        "what_it_changes": (
            "<p>Authored by Romuald Czlonkowski (MIT), <strong>n8n-self-hosting</strong> walks coding agents through deploying a hardened, production self-hosted n8n instance on a fresh Linux VM over SSH using Docker Compose behind a Caddy reverse proxy with automatic TLS certificates.</p>"
            "<ul>"
            "<li><strong>Non-negotiable secret hygiene:</strong> Generates strong encryption keys and credentials safely without hardcoding secrets into logs or committed files.</li>"
            "<li><strong>Automatic HTTPS with Caddy:</strong> Configures reverse-proxy headers, webhooks, and TLS renewal cleanly out of the box.</li>"
            "<li><strong>Clear guardrails:</strong> Explicitly lists common self-hosting pitfalls to avoid (exposed ports, unpinned images, missing volume backups).</li>"
            "</ul>"
        ),
        "prompts": (
            "Use the n8n-self-hosting skill to prepare a hardened docker-compose.yml and Caddyfile for self-hosting n8n on Ubuntu with automatic HTTPS and safe env handling.",
            "Apply n8n-self-hosting to audit our existing n8n Docker deployment for webhook TLS headers, secret hygiene, and backup persistence.",
        ),
        "related_skills": (
            ("docker-expert", "docker-expert (Docker security hardening and multi-stage builds)"),
            ("headless", "headless (secure SSH provisioning without exposing passwords)"),
            ("cloudflare-security-audit", "cloudflare-security-audit (edge firewall and DNS hardening)"),
        ),
        "related_blog": ("trien-khai-n8n-docker-compose", "Deploy Production n8n with Docker Compose and AI Agents"),
        "faqs": (
            (
                "How do I install the n8n-self-hosting skill without NPX?",
                "Run ./vas install n8n-self-hosting --target <agent> --mode link via the Python 3 VAS CLI, or click Copy Agent Prompt on VAS for zero-clone SHA-256 verified installation.",
            ),
            (
                "Why does n8n-self-hosting pair Docker Compose with Caddy?",
                "Caddy automatically provisions and renews HTTPS certificates and forwards webhook headers cleanly without manual Certbot cron jobs.",
            ),
            (
                "Does n8n-self-hosting enforce secret safety?",
                "Yes. Rule 1 enforces strict secret hygiene so encryption keys and database credentials are never hardcoded or leaked into terminal history.",
            ),
        ),
    },
    "egm-review": {
        "title_en": "EGM Review Skill (Google Elephant-Goldfish Model): Zero-NPX Install — VAS",
        "h1_en": "EGM Review Skill: Fresh-Context Goldfish Design Reviews for AI Agents",
        "desc_en": "Install Google's egm-review SKILL.md (Elephant-Goldfish Model, 26.8k stars, Apache-2.0) for Claude Code, Codex, Cursor, and Antigravity without NPX.",
        "what_it_changes": (
            "<p>The <strong>egm-review</strong> skill implements Google's Goldfish Review Protocol from the Elephant-Goldfish Model (26.8k+ GitHub stars, Apache-2.0). Instead of letting an agent review its own design document inside a biased conversation window, it dispatches a fresh-context reviewer to expose unstated assumptions, missing edge cases, and doc-to-code drift. Running a review requires the <a href=\"https://egm.dev/install\">full upstream EGM plugin</a> and a harness with subagents.</p>"
            "<ul>"
            "<li><strong>Zero confirmation bias:</strong> Evaluates architecture specs strictly from written artifacts without inheriting chat history.</li>"
            "<li><strong>Pairs with 9 sibling EGM skills:</strong> Connects cleanly with <code>egm-brainstorm</code>, <code>egm-draft</code>, <code>egm-review-loop</code>, and <code>egm-drift-report</code>.</li>"
            "</ul>"
        ),
        "prompts": (
            "Use egm-review to run a fresh-context Goldfish Review on our architecture design document and list every unstated assumption or edge-case gap.",
        ),
        "related_skills": (
            ("egm", "egm (Elephant-Goldfish Model entrypoint orchestrator)"),
            ("skillopt-sleep", "skillopt-sleep (Microsoft SkillOpt offline SKILL.md optimizer)"),
            ("skillevaluator", "skillevaluator (A/B Skill Lift benchmark evaluator)"),
        ),
        "related_blog": ("google-elephant-goldfish-model-va-microsoft-skillopt-toi-uu-agent-skill", "Google Elephant-Goldfish Model & Microsoft SkillOpt Guide"),
        "faqs": (
            ("How do I install egm-review without NPX?", "Install the runbook with the VAS Agent Prompt or the Python CLI. To run a review, install the full upstream EGM plugin and use an agent that supports subagents."),
            ("What license does egm-review use?", "egm-review is distributed under the Apache-2.0 License from google/elephant-goldfish-model."),
        ),
    },
    "skillopt-sleep": {
        "title_en": "Microsoft SkillOpt (skillopt-sleep) Skill: Self-Optimizing SKILL.md — VAS",
        "h1_en": "Microsoft SkillOpt (skillopt-sleep): Optimize SKILL.md via Offline Sleep Cycles",
        "desc_en": "Install Microsoft's skillopt-sleep SKILL.md (19.8k stars, MIT) for Claude Code, Codex, Cursor, and Antigravity without NPX to auto-refine agent skills from past runs.",
        "what_it_changes": (
            "<p><strong>skillopt-sleep</strong> brings Microsoft's SkillOpt text-space optimization workflow (19.8k+ GitHub stars, MIT) directly to your coding agent. It reviews past session logs during an offline sleep cycle, identifies recurring user corrections or tool failures, and proposes minimal patches to your <code>SKILL.md</code> playbooks while keeping model weights frozen. Running a cycle requires the <a href=\"https://github.com/microsoft/SkillOpt/tree/7b32f4892cc4c8a0e6dc1ef46ff99087047f8027\">upstream SkillOpt-Sleep plugin</a> and its runner.</p>"
        ),
        "prompts": (
            "Run skillopt-sleep on our recent coding sessions to surface recurring mistakes and propose surgical improvements to our local SKILL.md files.",
        ),
        "related_skills": (
            ("egm-review", "egm-review (Google fresh-context design review protocol)"),
            ("skillevaluator", "skillevaluator (measure Skill Lift before and after skill edits)"),
        ),
        "related_blog": ("google-elephant-goldfish-model-va-microsoft-skillopt-toi-uu-agent-skill", "Google Elephant-Goldfish Model & Microsoft SkillOpt Guide"),
        "faqs": (
            ("Does skillopt-sleep require fine-tuning an LLM?", "No. It optimizes natural-language instructions inside SKILL.md files while keeping the base model frozen."),
            ("How do I install skillopt-sleep without NPX?", "Install the runbook with the VAS Agent Prompt or the Python CLI. To run a cycle, set up the upstream SkillOpt-Sleep plugin and verify that its scripts/sleep.sh runner is available."),
        ),
    },
    "research-slides": {
        "title_en": "Research Slides Skill: Editable Academic PowerPoint Decks & OMML Math — VAS",
        "h1_en": "Research Slides Skill: Clean Academic PowerPoint Decks with Native Equations",
        "desc_en": "Install research-slides SKILL.md (MIT) without NPX to build sparse journal-club and progress-talk PowerPoint (.pptx) decks with editable OMML equations and built-in visual QA.",
        "what_it_changes": (
            "<p><strong>research-slides</strong> (MIT) replaces generic, cluttered AI slide templates with measured academic typography and a reproducible <code>pptxgenjs → OMML → LibreOffice</code> build pipeline. Output decks contain native editable PowerPoint equations and include density/visual QA scripts (<code>deck_metrics.py</code>, <code>contact_sheet.py</code>, <code>diff_decks.py</code>) for safely revising hand-edited presentations.</p>"
        ),
        "prompts": (
            "Use research-slides to build a 12-slide journal club PowerPoint deck from my paper PDF with native editable OMML equations and run contact_sheet.py to audit density.",
        ),
        "related_skills": (
            ("paraview-viz", "paraview-viz (scripted ParaView 3D scientific visualization)"),
            ("ncu-report-skill", "ncu-report-skill (MIT HAN Lab CUDA Nsight Compute profiling)"),
        ),
        "related_blog": ("tao-slide-nghien-cuu-powerpoint-va-truc-quan-khoa-hoc-voi-ai-agent", "Academic PowerPoint Decks, 3D SciVis & GPU Profiling Guide"),
        "faqs": (
            ("Are equations in research-slides editable in PowerPoint?", "Yes. The pipeline converts equations into native PowerPoint OMML rather than pasting blurry images."),
            ("How do I install research-slides without NPX?", "Run ./vas install research-slides --target <agent> --mode link via the Python 3 VAS CLI."),
        ),
    },
    "ncu-report-skill": {
        "title_en": "MIT HAN Lab ncu-report-skill: NVIDIA Nsight Compute CUDA Profiling — VAS",
        "h1_en": "ncu-report-skill: Automated NVIDIA Nsight Compute GPU Kernel Analysis",
        "desc_en": "Install MIT HAN Lab's ncu-report-skill SKILL.md (MIT) without NPX to profile CUDA, Triton, and CUTLASS kernels with Nsight Compute and extract warp-stall hotspots.",
        "what_it_changes": (
            "<p><strong>ncu-report-skill</strong> from MIT HAN Lab (MIT) equips coding agents with Python analysis scripts (<code>analyze_reports.py</code>, <code>extract_stall_hotspots.py</code>, <code>plot_timeline.py</code>) and Blackwell CUDA references to collect Nsight Compute metrics, pinpoint memory/compute bottlenecks, and generate timeline visuals before optimizing kernels.</p>"
        ),
        "prompts": (
            "Use ncu-report-skill to inspect my CUDA environment, analyze the latest Nsight Compute report, and identify the top warp-stall hotspots.",
        ),
        "related_skills": (
            ("research-slides", "research-slides (academic PowerPoint decks with native equations)"),
            ("paraview-viz", "paraview-viz (ParaView volume & mesh visualization)"),
        ),
        "related_blog": ("tao-slide-nghien-cuu-powerpoint-va-truc-quan-khoa-hoc-voi-ai-agent", "Academic PowerPoint Decks, 3D SciVis & GPU Profiling Guide"),
        "faqs": (
            ("Which GPU kernel stacks does ncu-report-skill support?", "It supports hand-written CUDA, Triton, and CUTLASS/CuTe workloads profiled with NVIDIA Nsight Compute."),
            ("How do I install ncu-report-skill without NPX?", "Run ./vas install ncu-report-skill --target <agent> --mode link via the Python 3 VAS CLI."),
        ),
    },
    "safe-package-add": {
        "title_en": "Safe Package Add Skill (Omni Line): Block Slopsquatting for AI Agents — VAS",
        "h1_en": "safe-package-add Skill: Stop AI Agents from Installing Hallucinated Packages",
        "desc_en": "Install Omni Line's safe-package-add SKILL.md (MIT) without NPX so coding agents verify npm/PyPI package names, block typosquatting, and prevent supply-chain hijacking.",
        "what_it_changes": (
            "<p><strong>safe-package-add</strong> (MIT, Omni Line) inserts a supply-chain verification gate before your coding agent adds any dependency. It checks real registry existence, catches typosquatting and hijacked releases, and refuses hallucinated package names before editing lockfiles.</p>"
        ),
        "prompts": (
            "Use safe-package-add to verify these proposed npm and Python dependencies before adding them to package.json and requirements.txt.",
        ),
        "related_skills": (
            ("registry-config-hardening", "registry-config-hardening (prevent npm/PyPI dependency confusion)"),
            ("agency-database-optimizer", "agency-database-optimizer (zero-downtime PostgreSQL migrations)"),
        ),
        "related_blog": ("agency-agents-283-chuyen-gia-ai-va-bao-mat-chuoi-cung-ung-omni-line", "The Agency 283 AI Specialists & Omni Line Supply-Chain Guide"),
        "faqs": (
            ("What attack does safe-package-add prevent?", "It blocks slopsquatting (LLM-hallucinated package names registered by attackers), typosquatting, and known malicious package versions."),
            ("How do I install safe-package-add without NPX?", "Run ./vas install safe-package-add --target <agent> --mode link via the Python 3 VAS CLI."),
        ),
    },
    "reanimate": {
        "title_en": "Reanimate Skill: Reverse-Engineer & Clone Web/Video Animations — VAS",
        "h1_en": "Reanimate Skill: Frame-by-Frame Animation Cloning for AI Coding Agents",
        "desc_en": "Install the reanimate SKILL.md (MIT) for Claude Code, Codex, Cursor, and Antigravity without NPX. Capture live URLs, videos, GIFs, or WebGL scenes, extract easing curves, and rebuild motion with side-by-side verification.",
        "what_it_changes": (
            "<p>The <strong>reanimate</strong> skill (MIT) gives coding agents a rigorous frame-by-frame motion reverse-engineering workflow instead of guessing CSS keyframes. The agent captures a reference URL, video, GIF, or Three.js/WebGL scene, measures timing and easing curves, rebuilds the animation in your target stack, and verifies visual fidelity side by side.</p>"
            "<ul>"
            "<li><strong>Evidence-backed timing:</strong> Extracts real keyframes, spring curves, and choreography offsets directly from captured frames.</li>"
            "<li><strong>Built-in side-by-side QA:</strong> Compares rebuilt frames against the reference capture so subtle timing drift is caught automatically.</li>"
            "</ul>"
        ),
        "prompts": (
            "Use the reanimate skill to capture this reference animation URL frame by frame, extract its timing and easing curves, rebuild it in React/CSS, and verify the rendered frames side by side.",
        ),
        "related_skills": (
            ("motion-prompt", "motion-prompt (192 Canvas 2D motion effect prompts)"),
            ("remotion-create", "remotion-create (programmatic React video creation)"),
            ("animate", "animate (purposeful web UI motion and transitions)"),
        ),
        "related_blog": ("quy-trinh-motion-graphics-va-blender-5-bang-ai-agent", "Motion Graphics & Animation Workflow with AI Agents"),
        "faqs": (
            ("What does the reanimate skill do?", "It captures live web pages, videos, GIFs, or WebGL scenes frame by frame, extracts exact timing and easing curves, rebuilds the motion in code, and verifies fidelity side by side."),
            ("How do I install reanimate without NPX?", "Run ./vas install reanimate --target <agent> --mode link via the Python 3 VAS CLI, or use Copy Agent Prompt on VAS for zero-clone SHA-256 verified setup."),
        ),
    },
    "manimce-best-practices": {
        "title_en": "ManimCE Best Practices Skill: 3Blue1Brown (3b1b) Style Python Videos — VAS",
        "h1_en": "ManimCE Best Practices Skill: Build 3Blue1Brown (3b1b) Style Math Animations",
        "desc_en": "Install manimce-best-practices SKILL.md without NPX for Claude Code, Codex, Cursor, and Antigravity. Write clean Manim Community Edition Python scenes with VGroup layout, TransformMatchingTex, and 3b1b pacing.",
        "what_it_changes": (
            "<p><strong>manimce-best-practices</strong> equips AI coding agents with production rules for <strong>Manim Community Edition (ManimCE)</strong> so generated Python scenes look like crisp 3Blue1Brown (3b1b) style math explainers instead of overlapping text and broken coordinates.</p>"
            "<ul>"
            "<li><strong>Clean relative layout:</strong> Enforces <code>VGroup</code>, <code>next_to()</code>, <code>arrange()</code>, and safe viewport margins instead of fragile hardcoded coordinates.</li>"
            "<li><strong>Smooth equation morphing:</strong> Uses <code>TransformMatchingTex</code> and structured pacing so every visual transition tracks the mathematical argument.</li>"
            "</ul>"
        ),
        "prompts": (
            "Use manimce-best-practices to write a clean 3Blue1Brown-style ManimCE Python scene animating why the sum of the first n odd numbers equals n², using VGroup layout and smooth transitions.",
        ),
        "related_skills": (
            ("manim-composer", "manim-composer (scene-by-scene Manim storyboard planner)"),
            ("research-explainer", "research-explainer (data-traceable scientific explainer pipeline)"),
            ("manimgl-best-practices", "manimgl-best-practices (ManimGL edition rules)"),
        ),
        "related_blog": ("tao-video-khoa-hoc-manim-3b1b", "3Blue1Brown (3b1b) Style Math Videos with Manim & Python"),
        "faqs": (
            ("Should I use ManimCE or ManimGL for 3b1b style videos?", "Start new Python math video projects with Manim Community Edition (manimce-best-practices); use ManimGL only when reproducing older 3Blue1Brown repositories that require manimlib."),
            ("How do I install manimce-best-practices without NPX?", "Run ./vas install manimce-best-practices --target <agent> --mode link using the Python 3 VAS CLI, or copy the Agent Prompt on VAS."),
        ),
    },
}


def _render_skill_7agent_install_html(sid):
    rows = "".join(
        f'<tr><td><strong>{escape(label)}</strong></td><td><code>{escape(folder)}/{escape(sid)}/SKILL.md</code></td>'
        f'<td><code>./vas install {escape(sid)} --target {escape(target)} --mode link</code></td></tr>'
        for label, target, folder in SKILL_AGENT_TARGETS
    )
    return (
        '<h2>Zero-NPX installation across 7 AI coding agents</h2>'
        '<p>Install with the Python 3 VAS CLI (<code>./vas</code>, zero Node/NPX dependencies) or click <strong>Copy Agent Prompt</strong> in the sidebar to let your agent fetch and SHA-256 verify the skill without cloning the repository.</p>'
        '<div class="guide-table-wrap"><table><thead><tr><th>AI Coding Agent</th><th>Target Path</th><th>CLI Install Command</th></tr></thead>'
        f'<tbody>{rows}</tbody></table></div>'
    )


FLAGSHIP_SKILL_IDS = (
    "frontend-design", "taste-design", "unslop", "heydamir-unslop", "superpowers",
    "humanizer", "impeccable", "refactoring-ui", "webapp-testing", "code-review",
    "skillevaluator", "motion-prompt", "remotion-create", "skillshare",
    "docker-expert", "apple-design", "ai-search", "n8n-self-hosting",
    "logo-design", "make-interfaces-feel-better",
    "diagram-design", "ads-incrementality-check",
    "senior-frontend",
    "systematic-debugging", "pdf", "docx", "pptx", "xlsx",
    "motion-prompt", "claude-awesome-video-creation", "video-shotcraft", "watch",
    "skillevaluator", "generate-design", "shadcn-ui", "extract-design-md",
    "manage-design-system", "taste-design", "code-to-design", "react-components",
    "react-native", "anatomy", "anatomy-reveal", "motion-design",
    "hairline-create", "hairline-adopt", "ffmpeg-skill", "docker-expert",
    "bigquery-sql", "cloudflare-security-audit", "n8n-self-hosting", "socratic-tutor",
    "stack-diagram", "animated-motion-diagram", "install-master-pack", "ai-agents-architect",
    "prompt-engineering", "ui-ux-pro-max", "impeccable", "animate", "choreograph",
    "gestures", "manim-composer", "manimce-best-practices", "research-explainer",
    "anidoodle", "cinetic", "reanimate", "huashu-art-motion", "editonny",
    "teardown", "stageshow", "store-screenshots", "headless", "gcloud",
    "seo", "seo-geo", "seo-competitor-pages", "seo-aeo-landing-page-writer",
    "copywriting", "content-strategy", "brand-voice", "creative",
    "direct-response-copy", "site-audit", "keyword-research", "landing-page",
    "local-seo-plan", "meta-ads", "competitive-intel", "positioning-angles",
    "email-sequences", "long-form-article", "service-area-pages", "speed-to-lead",
    "performance-review", "first-screen-check", "google-ads-tracking", "google-business-profile",
    "remotion-create", "remotion-render", "remotion-captions", "blender-video-editing",
    "postgres-schema-design", "system-prompt-defense-audit", "3d-games", "web-game-architecture",
    "tdd-workflows-tdd-refactor", "playwright-skill", "threads-growth", "hook-writer",
    "egm-review", "skillopt-sleep", "research-slides", "ncu-report-skill", "safe-package-add",
)


def web_analytics_snippet(root):
    """Use Vercel's client routes without adding tracking to local previews."""
    if os.environ.get("VERCEL") != "1":
        return ""
    config = json.loads(os.environ.get("VERCEL_OBSERVABILITY_CLIENT_CONFIG") or "{}")
    analytics = config.get("analytics", {}) if isinstance(config, dict) else None
    if not isinstance(analytics, dict):
        raise ValueError("Invalid Vercel Web Analytics client configuration")
    attributes = {"src": analytics.get("scriptSrc") or "/_vercel/insights/script.js"}
    for key, attribute in (("viewEndpoint", "data-view-endpoint"),
                           ("eventEndpoint", "data-event-endpoint"),
                           ("sessionEndpoint", "data-session-endpoint")):
        if analytics.get(key):
            attributes[attribute] = analytics[key]
    for key, value in attributes.items():
        if (not isinstance(value, str) or value.startswith("//")
                or any(char.isspace() or ord(char) < 32 or ord(char) == 127 for char in value)
                or any(char in value for char in '\\"\'<>')):
            raise ValueError(f"Invalid Vercel Web Analytics route: {key}")
        url = urlsplit(value)
        if url.scheme:
            if url.scheme not in ("http", "https") or not url.netloc or url.username or url.password:
                raise ValueError(f"Invalid Vercel Web Analytics URL: {key}")
        else:
            # Match the official SDK's makeAbsolute(): Vercel may provide paths
            # without a leading slash, as well as fully qualified intake URLs.
            attributes[key] = value if value.startswith("/") else "/" + value
    version = sha256((root / "docs/analytics.js").read_bytes()).hexdigest()[:12]
    routes = " ".join(f'{key}="{escape(value, quote=True)}"' for key, value in attributes.items())
    return (f'<script id="vas-analytics-bootstrap" defer src="/analytics.js?v={version}"></script>\n'
            f'<script id="vas-web-analytics" defer {routes}></script>')


def inject_web_analytics(source, snippet):
    if not snippet:
        return source
    if 'id="vas-web-analytics"' in source or 'id="vas-analytics-bootstrap"' in source:
        raise ValueError("Web Analytics must be injected once by the Vercel build")
    if len(re.findall(r"</head\s*>", source, flags=re.I)) != 1:
        raise ValueError("Web Analytics requires one closing head element")
    return re.sub(r"</head\s*>", lambda match: snippet + "\n" + match.group(0), source, count=1, flags=re.I)


def load_size_budget(root, target="vercel"):
    if target not in ("vercel", "pages"):
        raise ValueError(f"Unknown publication target: {target}")
    filename = f"{target}-budget.json"
    budget = json.loads((root / filename).read_text())
    if (not isinstance(budget, dict)
            or set(budget) != {"warning_bytes", "max_bytes"}
            or any(type(budget[key]) is not int for key in budget)
            or not 0 < budget["warning_bytes"] < budget["max_bytes"]):
        raise ValueError(f"Invalid {filename}: require integer bytes with "
                         "0 < warning_bytes < max_bytes")
    # The retained legacy configuration is never used by the Vercel build.
    if target == "pages" and budget["max_bytes"] >= PAGES_LIMIT_BYTES:
        raise ValueError("Invalid pages-budget.json: require max_bytes < 1,000,000,000")
    return budget


def enforce_size_budget(output, budget, report=False):
    total, directories = 0, {}
    for path in output.rglob("*"):
        if path.is_symlink():
            raise ValueError(f"Vercel artifact must not contain symlinks: {path}")
        if not path.is_file():
            continue
        size = path.stat().st_size
        total += size
        parts = path.relative_to(output).parts
        if parts[0] == "skills" and len(parts) > 2:
            directory = "/".join(parts[:2])
        else:
            directory = parts[0] if len(parts) > 1 else "(root files)"
        directories[directory] = directories.get(directory, 0) + size
    largest = sorted(directories.items(), key=lambda item: (-item[1], item[0]))[:5]
    details = (f"Vercel size: {total:,} bytes ({total / 1_000_000:.1f} MB; "
               f"{total / 2**20:.1f} MiB)\n"
               f"Warning: {budget['warning_bytes']:,} bytes; "
               f"limit: {budget['max_bytes']:,} bytes\n"
               "Largest directories:\n" + "\n".join(
                   f"  {name}: {size:,} bytes ({size / 1_000_000:.1f} MB)"
                   for name, size in largest))
    if total > budget["max_bytes"]:
        raise ValueError(f"Vercel size budget exceeded by {total - budget['max_bytes']:,} bytes.\n"
                         f"{details}\nReduce the publication payload before deploying.")
    if report or total >= budget["warning_bytes"]:
        print(details)
    if total >= budget["warning_bytes"]:
        prefix = "::warning::" if os.environ.get("GITHUB_ACTIONS") == "true" else "WARNING: "
        print(f"{prefix}Vercel is approaching its size budget: "
              f"{total:,} / {budget['max_bytes']:,} bytes.")
    return total


def relative_path(value):
    if (not isinstance(value, str) or not value
            or "\\" in value or any(ord(char) < 32 or ord(char) == 127 for char in value)
            or any(part in ("", ".", "..") for part in value.split("/"))
            or PurePosixPath(value).is_absolute() or re.match(r"^[A-Za-z]:", value)):
        raise ValueError(f"Invalid installation path: {value!r}")
    return PurePosixPath(value)


def snapshot(root, revision):
    if revision is not None:
        if not re.fullmatch(r"[0-9a-f]{40}", revision):
            raise ValueError("An installation snapshot requires a full commit SHA")
        return revision, True
    revision = subprocess.check_output(
        ["git", "rev-parse", "--verify", "HEAD"], cwd=root, text=True,
    ).strip()
    if not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise ValueError("Cannot identify the catalog publication commit")
    changed = subprocess.check_output(
        ["git", "diff", "--name-only", "-z", revision, "--", "skills", "skills_index.json"],
        cwd=root,
    )
    untracked = subprocess.check_output(
        ["git", "ls-files", "--others", "-z", "--", "skills"],
        cwd=root,
    )
    unpublished = any(
        not EXCLUDED.intersection(PurePosixPath(path.decode()).parts)
        for path in (changed + untracked).split(b"\0") if path
    )
    return revision, not unpublished


def installation_manifests(root, revision=None):
    revision, available = snapshot(root, revision)
    index = json.loads((root / "skills_index.json").read_text())
    if not isinstance(index, list) or not index:
        raise ValueError("Installation manifests require a nonempty canonical catalog")
    manifests, source_paths = {}, set()
    for skill in index:
        if not isinstance(skill, dict) or not {"id", "path"} <= skill.keys():
            raise ValueError("Invalid canonical installation entry")
        skill_id = str(relative_path(skill["id"]))
        source = relative_path(skill["path"])
        if source.parts[0] != "skills" or len(source.parts) < 2:
            raise ValueError(f"Skill source must be inside skills/: {source}")
        directory = root.joinpath(*source.parts)
        if not (directory / "SKILL.md").is_file():
            raise ValueError(f"Missing skill runbook: {source}")
        if skill_id in manifests or str(source) in source_paths:
            raise ValueError(f"Duplicate installation identity or source: {skill_id}")
        source_paths.add(str(source))
        files = []
        for path in sorted(directory.rglob("*")):
            relative = path.relative_to(directory)
            if EXCLUDED.intersection(relative.parts):
                continue
            relative_path(relative.as_posix())
            if path.is_symlink():
                raise ValueError(f"Installation sources must not contain symlinks: {path}")
            if path.is_dir():
                continue
            if not path.is_file():
                raise ValueError(f"Unsupported installation file: {path}")
            record = {
                "path": relative.as_posix(), "bytes": path.stat().st_size,
                "sha256": sha256(path.read_bytes()).hexdigest(),
                "executable": bool(path.stat().st_mode & 0o111),
            }
            if available:
                record["url"] = (
                    f"https://raw.githubusercontent.com/{REPOSITORY}/{revision}/"
                    + quote(path.relative_to(root).as_posix(), safe="/")
                )
            files.append(record)
        entry = {
            "mode": "copy", "target_name": directory.name,
            "category": skill.get("category", "general"),
            "source": f"https://github.com/{REPOSITORY}/tree/{revision}/{quote(str(source), safe='/')}",
            "catalog_revision": revision,
        }
        manifest = {
            "schema_version": 1, "available": available,
            "skill_id": skill_id, "source_path": str(source),
            "target_name": directory.name, "repository": REPOSITORY, "revision": revision,
            "provenance": {key: skill[key] for key in
                           ("category", "license", "author", "source", "source_repo") if key in skill},
            "files": files,
            "receipt": {"filename": ".vas-manifest.json", "key": skill_id,
                        "installed_at_unit": "unix_seconds", "entry": entry},
        }
        if not available:
            manifest["unavailable_reason"] = "unpublished_local_changes"
        manifests[skill_id] = manifest
    destinations = {f"{skill_id}.json".casefold() for skill_id in manifests}
    if len(destinations) != len(manifests) or any(
        str(parent) in destinations
        for destination in destinations for parent in PurePosixPath(destination).parents
    ):
        raise ValueError("Conflicting installation manifest paths")
    return manifests


def render_catalog_counts(source, total):
    counts = {"vi": f"{total:,}".replace(",", "."), "en": f"{total:,}"}
    source = source.replace('data-catalog-total="0"', f'data-catalog-total="{total}"')
    return re.sub(r'(<span data-catalog-count="(vi|en)">)[^<]*(</span>)',
                  lambda match: match[1] + counts[match[2]] + match[3], source)


def _clip(text, limit=155):
    cleaned = re.sub(r"\s+", " ", (text or "").strip())
    if len(cleaned) <= limit:
        return cleaned
    return cleaned[: limit - 1].rsplit(" ", 1)[0].rstrip(".,;:- ") + "…"


def _skill_headings_and_intro(skill_md_path):
    if not skill_md_path.is_file():
        return [], ""
    raw = skill_md_path.read_text(encoding="utf-8", errors="ignore")
    body = re.sub(r"^---\s*\n.*?\n---\s*\n?", "", raw, count=1, flags=re.S)
    headings = []
    intro_lines = []
    in_code = False
    for line in body.splitlines():
        s = line.strip()
        if s.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        m = re.match(r"^#{2,3}\s+(.+)$", s)
        if m:
            clean_h = re.sub(r"[`*_]", "", m.group(1)).strip()
            if clean_h and len(headings) < 10:
                headings.append(clean_h)
            continue
        if not intro_lines and s and not s.startswith(("#", "|", "-", "*", ">", "<")):
            clean_p = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
            clean_p = re.sub(r"(\*\*|__)(.*?)\1", r"\2", clean_p)
            clean_p = re.sub(r"`([^`]+)`", r"\1", clean_p)
            clean_p = re.sub(r"(?<!\w)\*([^*]+)\*(?!\w)", r"\1", clean_p)
            if clean_p:
                intro_lines.append(clean_p)
    return headings, _clip(" ".join(intro_lines), 260)


def _rss_links_html(lang="vi"):
    vi_link = (
        '<link rel="alternate" type="application/rss+xml" '
        'title="Vie Agentic Skill Blog (Tiếng Việt)" '
        f'href="{PRIMARY_ORIGIN}feed.xml">'
    )
    en_link = (
        '<link rel="alternate" type="application/rss+xml" '
        'title="Vie Agentic Skill Blog (English)" '
        f'href="{PRIMARY_ORIGIN}en/feed.xml">'
    )
    return f"{en_link}\n{vi_link}" if lang == "en" else f"{vi_link}\n{en_link}"


def _image_dimensions_and_mime(path):
    suffix = path.suffix.lower()
    if suffix == ".png":
        mime = "image/png"
    elif suffix in (".jpg", ".jpeg"):
        mime = "image/jpeg"
    else:
        return None, 1200, 675
    try:
        data = path.read_bytes()
    except OSError:
        return mime, 1200, 675
    if mime == "image/png" and len(data) >= 24 and data[:8] == b"\x89PNG\r\n\x1a\n":
        w, h = struct.unpack(">II", data[16:24])
        if w > 0 and h > 0:
            return mime, w, h
    elif mime == "image/jpeg" and len(data) >= 4 and data[:2] == b"\xff\xd8":
        i = 2
        while i + 4 <= len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            while i < len(data) and data[i] == 0xFF:
                i += 1
            if i >= len(data):
                break
            marker = data[i]
            i += 1
            if marker in (0xD8, 0xD9) or (0xD0 <= marker <= 0xD7):
                continue
            if i + 2 > len(data):
                break
            seg_len = struct.unpack(">H", data[i : i + 2])[0]
            if seg_len < 2 or i + seg_len > len(data):
                break
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                if seg_len >= 7:
                    h, w = struct.unpack(">HH", data[i + 3 : i + 7])
                    if w > 0 and h > 0:
                        return mime, w, h
                break
            i += seg_len
    return mime, 1200, 675


def _blog_index_metadata(output):
    """Collect blog metadata (titles, descriptions, dates, author, image) from built blog pages."""
    entries = {}
    blog_root = output / "blog"
    if not blog_root.is_dir():
        return entries
    today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    for page in sorted(blog_root.glob("*/index.html")):
        slug = page.parent.name
        txt = page.read_text(encoding="utf-8", errors="ignore")

        tm = re.search(r"<title>(.*?)</title>", txt, re.S | re.I)
        raw_title = unescape(tm.group(1)).strip() if tm else slug
        title = re.sub(r"\s+—\s+VAS$", "", raw_title)

        title_en = title
        ptm = re.search(r"data-page-titles='([^']+)'", txt) or re.search(r'data-page-titles="([^"]+)"', txt)
        if ptm:
            try:
                parsed_t = json.loads(unescape(ptm.group(1)))
                if isinstance(parsed_t, dict) and parsed_t.get("en"):
                    title_en = re.sub(r"\s+—\s+VAS$", "", unescape(str(parsed_t["en"])).strip())
            except json.JSONDecodeError:
                pass

        blog_posting = {}
        for ld_match in re.finditer(r'<script\s+type="application/ld\+json"[^>]*>(.*?)</script>', txt, re.S | re.I):
            try:
                obj = json.loads(ld_match.group(1))
            except json.JSONDecodeError:
                continue
            if isinstance(obj, dict) and obj.get("@type") == "BlogPosting":
                blog_posting = obj
                break

        dm_meta = (
            re.search(r'<meta\b[^>]*\bname=["\']description["\'][^>]*\bcontent=["\']([^"\']*)["\']', txt, re.I)
            or re.search(r'<meta\b[^>]*\bcontent=["\']([^"\']*)["\'][^>]*\bname=["\']description["\']', txt, re.I)
        )
        desc_vi = unescape(dm_meta.group(1)).strip() if dm_meta else ""
        if not desc_vi and blog_posting.get("description"):
            desc_vi = unescape(str(blog_posting["description"])).strip()

        desc_en = desc_vi
        pdm = re.search(r"data-page-descriptions='([^']+)'", txt) or re.search(r'data-page-descriptions="([^"]+)"', txt)
        if pdm:
            try:
                parsed_d = json.loads(unescape(pdm.group(1)))
                if isinstance(parsed_d, dict) and parsed_d.get("en"):
                    desc_en = unescape(str(parsed_d["en"])).strip()
            except json.JSONDecodeError:
                pass

        ogm = (
            re.search(r'<meta\b[^>]*\bproperty=["\']og:image["\'][^>]*\bcontent=["\']([^"\']*)["\']', txt, re.I)
            or re.search(r'<meta\b[^>]*\bcontent=["\']([^"\']*)["\'][^>]*\bproperty=["\']og:image["\']', txt, re.I)
        )
        og_image = unescape(ogm.group(1)).strip() if ogm else ""
        if not og_image and isinstance(blog_posting.get("image"), str):
            og_image = unescape(blog_posting["image"]).strip()

        raw_pub = str(blog_posting.get("datePublished") or "").strip()
        raw_mod = str(blog_posting.get("dateModified") or "").strip()
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", raw_pub):
            raw_pub = ""
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", raw_mod):
            raw_mod = ""
        date_published = raw_pub or raw_mod or today_str
        date_modified = raw_mod or raw_pub or today_str
        lastmod = raw_mod or raw_pub or None

        author_obj = blog_posting.get("author")
        author_name = ""
        if isinstance(author_obj, dict):
            author_name = unescape(str(author_obj.get("name") or "")).strip()
        elif isinstance(author_obj, str):
            author_name = unescape(author_obj).strip()
        if not author_name:
            author_name = "Huy Tran"

        entries[slug] = {
            "slug": slug,
            "title": title,
            "title_en": title_en,
            "desc_vi": desc_vi,
            "desc_en": desc_en,
            "date_published": date_published,
            "date_modified": date_modified,
            "lastmod": lastmod,
            "og_image": og_image,
            "author_name": author_name,
        }
    return entries


def _xml_clean(value):
    return re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", value or "")


def _rfc822_utc(date_str, fallback_date):
    candidate = (date_str or "").strip()
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", candidate):
        candidate = fallback_date
    y, m, d = (int(part) for part in candidate.split("-"))
    return format_datetime(datetime(y, m, d, 0, 0, 0, tzinfo=timezone.utc), usegmt=False)


def generate_rss_feeds(output, blog_meta, today=None):
    """Generate UTF-8 RSS 2.0 feeds at /feed.xml (VI) and /en/feed.xml (EN)."""
    output = Path(output)
    today_str = today or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    sorted_items = sorted(
        blog_meta.items(),
        key=lambda item: (
            item[1].get("date_published") or today_str,
            item[1].get("date_modified") or item[1].get("date_published") or today_str,
            item[0],
        ),
        reverse=True,
    )

    feeds = (
        {
            "lang": "vi",
            "dest": output / "feed.xml",
            "self_url": f"{PRIMARY_ORIGIN}feed.xml",
            "channel_link": f"{PRIMARY_ORIGIN}blog/",
            "channel_title": "Vie Agentic Skill — Blog & Hướng dẫn AI Agent",
            "channel_desc": "Hướng dẫn thực hành, kiến trúc và đánh giá AI Agent Skills từ Vie Agentic Skill (VAS).",
            "items": sorted_items,
        },
        {
            "lang": "en",
            "dest": output / "en" / "feed.xml",
            "self_url": f"{PRIMARY_ORIGIN}en/feed.xml",
            "channel_link": f"{PRIMARY_ORIGIN}en/blog/",
            "channel_title": "Vie Agentic Skill — AI Agent Guides & Blog",
            "channel_desc": "Practical guides, architectures, and benchmarks for AI Agent Skills from Vie Agentic Skill (VAS).",
            "items": [
                (slug, info)
                for slug, info in sorted_items
                if (output / "en" / "blog" / slug / "index.html").is_file()
            ],
        },
    )

    resolved_output = output.resolve()
    for spec in feeds:
        items = spec["items"]
        last_build = _rfc822_utc(items[0][1].get("date_published") if items else today_str, today_str)
        lines = [
            '<?xml version="1.0" encoding="UTF-8"?>',
            '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:media="http://search.yahoo.com/mrss/">',
            "  <channel>",
            f"    <title>{escape(_xml_clean(spec['channel_title']), quote=False)}</title>",
            f"    <link>{escape(spec['channel_link'], quote=False)}</link>",
            f"    <description>{escape(_xml_clean(spec['channel_desc']), quote=False)}</description>",
            f"    <language>{spec['lang']}</language>",
            f'    <atom:link href="{escape(spec["self_url"], quote=True)}" rel="self" type="application/rss+xml"/>',
            f"    <lastBuildDate>{last_build}</lastBuildDate>",
        ]
        for slug, info in items:
            is_en = spec["lang"] == "en"
            item_link = f"{PRIMARY_ORIGIN}{'en/' if is_en else ''}blog/{slug}/"
            item_title = (info.get("title_en") if is_en else info.get("title")) or info.get("title") or slug
            item_desc = (info.get("desc_en") if is_en else info.get("desc_vi")) or info.get("desc_vi") or item_title
            pub_date = _rfc822_utc(info.get("date_published"), today_str)
            creator = info.get("author_name") or "Huy Tran"
            lines.extend([
                "    <item>",
                f"      <title>{escape(_xml_clean(item_title), quote=False)}</title>",
                f"      <link>{escape(item_link, quote=False)}</link>",
                f'      <guid isPermaLink="true">{escape(item_link, quote=False)}</guid>',
                f"      <pubDate>{pub_date}</pubDate>",
                f"      <description>{escape(_xml_clean(item_desc), quote=False)}</description>",
                f"      <dc:creator>{escape(_xml_clean(creator), quote=False)}</dc:creator>",
            ])
            og_image = (info.get("og_image") or "").strip()
            if og_image.startswith(PRIMARY_ORIGIN):
                rel = og_image[len(PRIMARY_ORIGIN):].lstrip("/")
                if rel:
                    asset_path = (output / rel).resolve()
                    if asset_path.is_relative_to(resolved_output) and asset_path.is_file():
                        mime, width, height = _image_dimensions_and_mime(asset_path)
                        if mime:
                            img_url = escape(og_image, quote=True)
                            lines.append(
                                f'      <media:content url="{img_url}" medium="image" width="{width}" height="{height}"/>'
                            )
                            lines.append(
                                f'      <enclosure url="{img_url}" length="{asset_path.stat().st_size}" type="{mime}"/>'
                            )
            lines.append("    </item>")
        lines.extend(["  </channel>", "</rss>", ""])
        spec["dest"].parent.mkdir(parents=True, exist_ok=True)
        spec["dest"].write_text("\n".join(lines), encoding="utf-8")


def _inject_blog_breadcrumb(source, slug, title):
    if '"BreadcrumbList"' in source or len(re.findall(r"</head\s*>", source, flags=re.I)) != 1:
        return source
    schema = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Vie Agentic Skill", "item": PRIMARY_ORIGIN},
            {"@type": "ListItem", "position": 2, "name": "Blog / Hướng dẫn", "item": f"{PRIMARY_ORIGIN}blog/"},
            {"@type": "ListItem", "position": 3, "name": title, "item": f"{PRIMARY_ORIGIN}blog/{slug}/"},
        ],
    }
    tag = f'<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>'
    return re.sub(r"</head\s*>", lambda m: tag + "\n" + m.group(0), source, count=1, flags=re.I)


def _hub_skills(hub, index_list, by_id):
    selected = []
    seen = set()
    for sid in hub.get("featured_ids", ()):
        if sid in by_id and sid not in seen:
            selected.append(by_id[sid])
            seen.add(sid)
    if hub["kind"] == "domain":
        cats = hub.get("categories", set())
        for skill in index_list:
            sid = skill["id"]
            if sid in seen:
                continue
            if skill.get("category") in cats:
                selected.append(skill)
                seen.add(sid)
                if len(selected) >= 36:
                    break
    return selected


def _inject_hreflang(source, vi_url, en_url):
    if 'hreflang="en"' in source:
        return source
    links = (
        f'\n<link rel="alternate" hreflang="vi" href="{vi_url}">'
        f'\n<link rel="alternate" hreflang="en" href="{en_url}">'
        f'\n<link rel="alternate" hreflang="x-default" href="{vi_url}">'
    )
    return re.sub(
        r'(<link\s+rel="canonical"\s+href="[^"]+">)',
        lambda m: m.group(1) + links,
        source,
        count=1,
        flags=re.I,
    )


def _inject_blog_static_skill_links(source, flagship_set, root_rel, lang="vi"):
    """Inject clean, query-free /skill/<slug>/ links into built blog pages for top flagship skills."""
    if not flagship_set or f'href="{root_rel}skill/' in source:
        return source
    found = []
    seen = set()
    for m in re.finditer(r'data-catalog-skill="([^"]+)"', source):
        sid = m.group(1).strip()
        if sid in flagship_set and sid not in seen:
            found.append(sid)
            seen.add(sid)
    if not found:
        return source
    vi_attr = 'data-language="vi" hidden' if lang == "en" else 'data-language="vi"'
    en_attr = 'data-language="en"' if lang == "en" else 'data-language="en" hidden'
    out = source
    # 1. Add clean static /skill/<sid>/ link inside .guide-companion for its primary skill
    comp_match = re.search(r'<aside\s+class="guide-companion"[^>]*>.*?</aside>', out, flags=re.S)
    if comp_match:
        comp_block = comp_match.group(0)
        comp_sid_m = re.search(r'data-catalog-skill="([^"]+)"', comp_block)
        if comp_sid_m and comp_sid_m.group(1) in flagship_set:
            csid = comp_sid_m.group(1)
            clean_link = (
                f'\n      <a class="text-link" href="{root_rel}skill/{quote(csid, safe="")}/">'
                f'<span {vi_attr}>Trang tĩnh skill: {escape(csid)} ↗</span>'
                f'<span {en_attr}>Static skill page: {escape(csid)} ↗</span></a>'
            )
            out = out[:comp_match.end() - len("</aside>")] + clean_link + "\n    </aside>" + out[comp_match.end():]
    # 2. If article references 2+ flagship skills, add a compact clean /skill/ reference section before </main>
    if len(found) >= 2:
        pills = "".join(
            f'<a href="{root_rel}skill/{quote(sid, safe="")}/">'
            f'<span {vi_attr}>Skill {escape(sid)} →</span>'
            f'<span {en_attr}>{escape(sid)} skill page →</span></a>'
            for sid in found[:6]
        )
        section = (
            '\n  <section class="guide-related" aria-label="Skill tĩnh liên quan">'
            f'<h2><span {vi_attr}>Trang skill tĩnh được nhắc trong bài</span>'
            f'<span {en_attr}>Static skill pages referenced in this guide</span></h2>'
            f'<div class="guide-related-links">{pills}</div></section>\n'
        )
        out = out.replace("</main>", section + "</main>", 1)
    return out


VOID_HTML_TAGS = frozenset({
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
})


class _SingleLanguagePruner(HTMLParser):
    """Strip elements belonging to the inactive language while preserving all other markup verbatim."""

    def __init__(self, keep_lang):
        super().__init__(convert_charrefs=False)
        self.keep_lang = keep_lang
        self.drop_lang = "en" if keep_lang == "vi" else "vi"
        self.skip_depth = 0
        self.parts = []
        self.open_case = []

    def _strip_hidden(self, raw_tag):
        return re.sub(
            r'\s+hidden(?:\s*=\s*(?:"[^"]*"|\'[^\']*\'|[^\s>]+))?(?=[\s/>])',
            "",
            raw_tag,
            flags=re.I,
        )

    def handle_starttag(self, tag, attrs):
        raw = self.get_starttag_text() or f"<{tag}>"
        is_void = tag in VOID_HTML_TAGS
        if self.skip_depth > 0:
            if not is_void:
                self.skip_depth += 1
            return
        attr_map = dict(attrs)
        if attr_map.get("data-language") == self.drop_lang:
            if not is_void:
                self.skip_depth = 1
            return
        if attr_map.get("data-language") == self.keep_lang and any(k == "hidden" for k, _ in attrs):
            raw = self._strip_hidden(raw)
        if not is_void:
            m = re.match(r"<\s*([^\s/>]+)", raw)
            self.open_case.append((tag, m.group(1) if m else tag))
        self.parts.append(raw)

    def handle_startendtag(self, tag, attrs):
        if self.skip_depth > 0:
            return
        attr_map = dict(attrs)
        if attr_map.get("data-language") == self.drop_lang:
            return
        raw = self.get_starttag_text() or f"<{tag}/>"
        if attr_map.get("data-language") == self.keep_lang and any(k == "hidden" for k, _ in attrs):
            raw = self._strip_hidden(raw)
        self.parts.append(raw)

    def handle_endtag(self, tag):
        if self.skip_depth > 0:
            if tag not in VOID_HTML_TAGS:
                self.skip_depth -= 1
            return
        out_name = tag
        for idx in range(len(self.open_case) - 1, -1, -1):
            if self.open_case[idx][0] == tag:
                out_name = self.open_case.pop(idx)[1]
                break
        self.parts.append(f"</{out_name}>")

    def handle_data(self, data):
        if self.skip_depth == 0:
            self.parts.append(data)

    def handle_entityref(self, name):
        if self.skip_depth == 0:
            self.parts.append(f"&{name};")

    def handle_charref(self, name):
        if self.skip_depth == 0:
            self.parts.append(f"&#{name};")

    def handle_comment(self, data):
        if self.skip_depth == 0:
            self.parts.append(f"<!--{data}-->")

    def handle_decl(self, decl):
        if self.skip_depth == 0:
            self.parts.append(f"<!{decl}>")

    def handle_pi(self, data):
        if self.skip_depth == 0:
            self.parts.append(f"<?{data}>")


def _add_nofollow_to_param_skill_links(html_text):
    """Mark parameterized ?skill=... interactive app links as rel=nofollow so Googlebot focuses crawl budget on clean /skill/ pages."""
    def _patch(match):
        tag = match.group(0)
        if "?" not in tag:
            return tag
        if re.search(r'\brel="[^"]*"', tag):
            if "nofollow" in re.search(r'\brel="([^"]*)"', tag).group(1).split():
                return tag
            return re.sub(r'\brel="([^"]*)"', r'rel="\1 nofollow"', tag, count=1)
        return tag[:-1] + ' rel="nofollow">'
    return re.sub(r'<a\b[^>]*\bdata-catalog-skill="[^"]*"[^>]*>', _patch, html_text)


def _localize_single_language_html(html_text, keep_lang, alt_href, alt_nofollow=False):
    """Produce pure single-language HTML and convert #blog-language into a real VI <-> EN link."""
    pruner = _SingleLanguagePruner(keep_lang)
    pruner.feed(html_text)
    pruner.close()
    if pruner.skip_depth != 0:
        raise ValueError(f"Unbalanced data-language markup while building {keep_lang} page (skip_depth={pruner.skip_depth})")
    out = "".join(pruner.parts)
    out = re.sub(
        r'(<main\s+id="guide-main")(?![^>]*\bdata-single-lang=)',
        rf'\1 data-single-lang="{keep_lang}"',
        out,
        count=1,
    )
    if alt_href:
        rel_attr = ' rel="nofollow"' if alt_nofollow else f' hreflang="{"vi" if keep_lang == "en" else "en"}"'
        if keep_lang == "en":
            anchor = (
                f'<a id="blog-language" class="icon-button" href="{escape(alt_href, quote=True)}"'
                f'{rel_attr} lang="vi" aria-label="Chuyển sang tiếng Việt">VI</a>'
            )
        else:
            anchor = (
                f'<a id="blog-language" class="icon-button" href="{escape(alt_href, quote=True)}"'
                f'{rel_attr} lang="en" aria-label="Switch to English">EN</a>'
            )
        out = re.sub(
            r'<button\s+id="blog-language"[^>]*>.*?</button>',
            lambda _: anchor,
            out,
            count=1,
            flags=re.S,
        )
    return _add_nofollow_to_param_skill_links(out)


def _flip_html_language_to_en(html_text):
    html_text = re.sub(r'data-language="vi"(?!\s+hidden\b)', 'data-language="vi" hidden', html_text)
    html_text = re.sub(r'data-language="en"\s+hidden\b', 'data-language="en"', html_text)
    html_text = html_text.replace(
        'aria-label="Switch to English" lang="en">EN</button>',
        'aria-label="Chuyển sang tiếng Việt" lang="vi">VI</button>',
    )
    return html_text


def _build_english_blog_html(source, slug):
    tm = re.search(r"data-page-titles='([^']+)'", source) or re.search(r'data-page-titles="([^"]+)"', source)
    dm = re.search(r"data-page-descriptions='([^']+)'", source) or re.search(r'data-page-descriptions="([^"]+)"', source)
    if not tm or not dm:
        return None
    titles = json.loads(unescape(tm.group(1)))
    descs = json.loads(unescape(dm.group(1)))
    en_title = (titles.get("en") or "").strip()
    en_desc = (descs.get("en") or "").strip()
    if not en_title or not en_desc:
        return None
    en_title_short = re.sub(r"\s+—\s+VAS$", "", en_title)
    vi_url = PRIMARY_ORIGIN + ("blog/" if slug is None else f"blog/{slug}/")
    en_url = PRIMARY_ORIGIN + ("en/blog/" if slug is None else f"en/blog/{slug}/")

    out = re.sub(r'<html\s+lang="vi"', '<html lang="en"', source, count=1, flags=re.I)
    out = re.sub(r'<main\s+id="guide-main"', '<main id="guide-main" data-default-lang="en"', out, count=1)
    out = re.sub(r"<title>.*?</title>", lambda _: f"<title>{escape(en_title)}</title>", out, count=1, flags=re.S)
    out = re.sub(
        r'<meta\s+name="description"\s+content="[^"]*">',
        lambda _: f'<meta name="description" content="{escape(en_desc, quote=True)}">',
        out,
        count=1,
    )
    out = re.sub(
        r'<link\s+rel="canonical"\s+href="[^"]*">',
        lambda _: f'<link rel="canonical" href="{en_url}">',
        out,
        count=1,
    )
    out = _inject_hreflang(out, vi_url, en_url)
    out, robots_count = re.subn(
        r'<meta\s+name="robots"\s+content="[^"]*">',
        '<meta name="robots" content="index, follow, max-image-preview:large">',
        out,
        count=1,
        flags=re.I,
    )
    if robots_count == 0:
        out = re.sub(
            r'(<link\s+rel="canonical"\s+href="[^"]*">)',
            lambda m: '<meta name="robots" content="index, follow, max-image-preview:large">\n' + m.group(1),
            out,
            count=1,
            flags=re.I,
        )
    out = re.sub(r'<link\b[^>]*\btype="application/rss\+xml"[^>]*>\s*', "", out, flags=re.I)
    en_rss = _rss_links_html("en")
    if re.search(r'<link\s+rel="alternate"\s+hreflang="x-default"[^>]*>', out, flags=re.I):
        out = re.sub(
            r'(<link\s+rel="alternate"\s+hreflang="x-default"[^>]*>)',
            lambda m: m.group(1) + "\n" + en_rss,
            out,
            count=1,
            flags=re.I,
        )
    else:
        out = re.sub(
            r'(<link\s+rel="canonical"\s+href="[^"]*">)',
            lambda m: m.group(1) + "\n" + en_rss,
            out,
            count=1,
            flags=re.I,
        )
    for attr_name, attr_val, new_val in (
        ("property", "og:title", en_title_short),
        ("property", "og:description", en_desc),
        ("property", "og:url", en_url),
        ("name", "twitter:title", en_title_short),
        ("name", "twitter:description", en_desc),
    ):
        out = re.sub(
            rf'<meta\s+{attr_name}="{attr_val}"\s+content="[^"]*">',
            lambda _, an=attr_name, av=attr_val, nv=new_val: f'<meta {an}="{av}" content="{escape(nv, quote=True)}">',
            out,
            count=1,
        )

    def _rewrite_ld(match):
        try:
            obj = json.loads(match.group(1))
        except json.JSONDecodeError:
            return match.group(0)
        kind = obj.get("@type")
        if kind in ("BlogPosting", "CollectionPage"):
            obj["inLanguage"] = "en"
            obj["name"] = en_title_short
            if "headline" in obj:
                obj["headline"] = en_title_short
            obj["description"] = en_desc
            obj["url"] = en_url
            if "mainEntityOfPage" in obj:
                obj["mainEntityOfPage"] = en_url
        elif kind == "BreadcrumbList":
            items = obj.get("itemListElement") or []
            if len(items) >= 2:
                items[1]["name"] = "Blog / Guides"
                items[1]["item"] = f"{PRIMARY_ORIGIN}en/blog/"
            if len(items) >= 3:
                items[2]["name"] = en_title_short
                items[2]["item"] = en_url
        return f'<script type="application/ld+json">{json.dumps(obj, ensure_ascii=False)}</script>'

    out = re.sub(r'<script\s+type="application/ld\+json">(.*?)</script>', _rewrite_ld, out, flags=re.S)

    def _rewrite_rel(match):
        attr, val = match.group(1), match.group(2)
        if val.startswith(("http://", "https://", "//", "/", "#", "mailto:", "data:")):
            return match.group(0)
        new_val = val
        if slug is None:
            if val.startswith("../"):
                new_val = "../" + val
            elif val.startswith("./blog.css") or val.startswith("./blog.js"):
                new_val = "../../blog/" + val[2:]
        else:
            if val.startswith("../../"):
                new_val = "../" + val
            elif val.startswith("../blog.css") or val.startswith("../blog.js"):
                new_val = "../../../blog/" + val[3:]
            elif val.startswith("./") and len(val) > 2:
                new_val = f"../../../blog/{slug}/" + val[2:]
        if "lang=vi" in new_val:
            new_val = new_val.replace("lang=vi", "lang=en")
        return f'{attr}="{new_val}"'

    out = re.sub(r'\b(href|src)="([^"]+)"', _rewrite_rel, out)
    out = _flip_html_language_to_en(out)
    return out


def _seo_page_shell(*, depth, route, title_vi, title_en, desc_vi, desc_en, og_path,
                    json_ld_list, body_html, total, versions, analytics,
                    lang="vi", hreflang_pair=None, alt_lang_href=None, alt_lang_nofollow=False,
                    extra_scripts=()):
    prefix = "../" * depth
    canonical = PRIMARY_ORIGIN + route
    og_url = PRIMARY_ORIGIN + og_path
    is_en = lang == "en"
    active_title = title_en if is_en else title_vi
    active_desc = desc_en if is_en else desc_vi
    titles_attr = escape(json.dumps({"vi": title_vi, "en": title_en}, ensure_ascii=False), quote=True)
    descs_attr = escape(json.dumps({"vi": desc_vi, "en": desc_en}, ensure_ascii=False), quote=True)
    vi_count = f"{total:,}".replace(",", ".")
    en_count = f"{total:,}"
    hub_href = f"{prefix}en/hub/" if is_en else f"{prefix}hub/"
    blog_href = f"{prefix}en/blog/" if is_en else f"{prefix}blog/"
    validator_href = f"{prefix}en/tools/skill-validator/" if is_en else f"{prefix}tools/skill-validator/"
    home_catalog_href = f"{prefix}?lang=en#catalog" if is_en else f"{prefix}#catalog"
    home_href = f"{prefix}?lang=en" if is_en else prefix
    nav_label = "Navigation" if is_en else "Điều hướng"
    main_extra = ' data-default-lang="en"' if is_en else ""
    hreflang_tags = ""
    if hreflang_pair:
        vi_alt, en_alt = hreflang_pair
        hreflang_tags = (
            f'\n<link rel="alternate" hreflang="vi" href="{vi_alt}">'
            f'\n<link rel="alternate" hreflang="en" href="{en_alt}">'
            f'\n<link rel="alternate" hreflang="x-default" href="{vi_alt}">'
        )
    schemas = "\n".join(
        f'<script type="application/ld+json">{json.dumps(item, ensure_ascii=False)}</script>'
        for item in json_ld_list
    )
    extra_script_tags = "".join(
        f'\n<script src="{prefix}{src}?v={versions[src]}" defer></script>'
        for src in extra_scripts
        if src in versions
    )
    html = f'''<!doctype html>
<html lang="{lang}" data-theme="light">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{escape(active_title)}</title>
<meta name="description" content="{escape(active_desc, quote=True)}">
<meta name="robots" content="index, follow, max-image-preview:large"><meta name="theme-color" content="#f3efea">
<link rel="canonical" href="{canonical}">{hreflang_tags}
{_rss_links_html(lang)}
<link rel="icon" href="{prefix}assets/brand/vas-icon.png">
<link rel="stylesheet" href="{prefix}catalog.css?v={versions["catalog.css"]}">
<link rel="stylesheet" href="{prefix}blog/blog.css?v={versions["blog/blog.css"]}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Vie Agentic Skill">
<meta property="og:title" content="{escape(active_title.replace(" — VAS", ""), quote=True)}">
<meta property="og:description" content="{escape(active_desc, quote=True)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{og_url}"><meta property="og:image:width" content="1280"><meta property="og:image:height" content="640">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{escape(active_title.replace(" — VAS", ""), quote=True)}">
<meta name="twitter:description" content="{escape(active_desc, quote=True)}">
<meta name="twitter:image" content="{og_url}">
{schemas}
<script src="{prefix}blog/blog.js?v={versions["blog/blog.js"]}" defer></script>{extra_script_tags}
</head>
<body>
<a class="skip-link" href="#guide-main"><span data-language="vi">Đến nội dung chính</span><span data-language="en" hidden>Skip to content</span></a>
<header class="site-header guide-header"><div class="shell header-inner">
<a class="brand" href="{home_href}" data-home><span class="brand-mark" aria-hidden="true">&gt;_</span><span class="brand-short">VAS</span></a>
<nav class="guide-nav" aria-label="{nav_label}">
<a class="guide-library-return" href="{home_catalog_href}" data-home data-library-return><span data-language="vi">← Về thư viện <span data-catalog-count="vi">{vi_count}</span> skill</span><span data-language="en" hidden>← Back to <span data-catalog-count="en">{en_count}</span> skills</span></a>
<a href="{hub_href}" data-guide-link><span data-language="vi">Chuyên đề</span><span data-language="en" hidden>Topic Hubs</span></a>
<a href="{blog_href}" data-blog><span data-language="vi">Blog / Hướng dẫn</span><span data-language="en" hidden>Blog / Guides</span></a>
</nav>
<div class="header-actions"><button id="blog-language" class="icon-button" type="button" aria-label="Switch to English" lang="en">EN</button><button id="blog-theme" class="icon-button" type="button" aria-label="Bật giao diện tối" aria-pressed="false">◐</button></div>
</div></header>
<main id="guide-main" class="shell guide-main" tabindex="-1"{main_extra} data-page-titles='{titles_attr}' data-page-descriptions='{descs_attr}'>
{body_html}
</main>
<footer class="site-footer"><div class="shell footer-inner"><strong>VAS / Vie Agentic Skill</strong><p><span data-language="vi">Thư viện skill AI mã nguồn mở. Quy trình rõ ràng, không cần NPX.</span><span data-language="en" hidden>Open-source AI agent skills. Clear playbooks, zero NPX.</span></p><div><a href="{home_href}" data-home><span data-language="vi">Thư viện skill</span><span data-language="en" hidden>Skill library</span></a><a href="{hub_href}" data-guide-link><span data-language="vi">Chuyên đề</span><span data-language="en" hidden>Topic hubs</span></a><a href="{blog_href}" data-blog><span data-language="vi">Blog / Hướng dẫn</span><span data-language="en" hidden>Blog / Guides</span></a><a href="{validator_href}" data-clean-guide-link><span data-language="vi">Kiểm tra SKILL.md</span><span data-language="en" hidden>SKILL.md Validator</span></a><a href="https://github.com/huytran1120/vie-agentic-skills">GitHub ↗</a></div></div></footer>
</body></html>
'''
    if alt_lang_href:
        html = _localize_single_language_html(html, lang, alt_lang_href, alt_nofollow=alt_lang_nofollow)
    elif is_en:
        html = _add_nofollow_to_param_skill_links(_flip_html_language_to_en(html))
    else:
        html = _add_nofollow_to_param_skill_links(html)
    return inject_web_analytics(html, analytics)


def generate_seo_pages(root, output, manifests, analytics):
    """Generate static Hub pages (/hub/), flagship Skill pages (/skill/), llms.txt, and sitemap.xml."""
    index_list = json.loads((root / "skills_index.json").read_text(encoding="utf-8"))
    by_id = {skill["id"]: skill for skill in index_list}
    total = len(manifests)
    vi_total = f"{total:,}".replace(",", ".")
    en_total = f"{total:,}"
    versions = {
        rel: sha256((output / rel).read_bytes()).hexdigest()[:12]
        for rel in ("catalog.css", "blog/blog.css", "blog/blog.js", "tools/skill-validator.js")
        if (output / rel).is_file()
    }
    if not all(k in versions for k in ("catalog.css", "blog/blog.css", "blog/blog.js")):
        return [], []
    blog_meta = _blog_index_metadata(output)
    default_og = "assets/social-preview.png"
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    # 1. Pick flagship single-segment skill pages (curated + hub & top-category expansion up to 350)
    flagship_limit = 350
    flagship_ids = []
    seen_flag = set()

    def _add_flagship(sid):
        if len(flagship_ids) >= flagship_limit:
            return
        if sid in by_id and sid in manifests and "/" not in sid and sid not in seen_flag:
            flagship_ids.append(sid)
            seen_flag.add(sid)

    for sid in FLAGSHIP_SKILL_IDS:
        _add_flagship(sid)
    # Include all single-segment skills featured across the 16 SEO hubs
    for hub in SEO_HUBS:
        for s in _hub_skills(hub, index_list, by_id):
            _add_flagship(s["id"])
    # Fill remaining slots deterministically across high-intent categories (round-robin)
    priority_cats = (
        "ai-ml", "development", "design", "frontend", "video", "blender",
        "testing", "security", "devops", "cloud", "content", "data",
        "marketing", "documentation", "mobile", "gamedev",
    )
    by_cat = {c: [] for c in priority_cats}
    for s in index_list:
        sid = s["id"]
        cat = s.get("category", "")
        if cat in by_cat and "/" not in sid and sid not in seen_flag and sid in manifests:
            desc_len = len(s.get("description") or "")
            if desc_len >= 60:
                by_cat[cat].append((-min(desc_len, 240), sid))
    for cat in priority_cats:
        by_cat[cat].sort()
    idx_cat = 0
    while len(flagship_ids) < flagship_limit:
        added_any = False
        for cat in priority_cats:
            bucket = by_cat[cat]
            if idx_cat < len(bucket):
                _add_flagship(bucket[idx_cat][1])
                added_any = True
                if len(flagship_ids) >= flagship_limit:
                    break
        if not added_any:
            break
        idx_cat += 1
    flagship_set = set(flagship_ids)

    # Map skill_id -> matching domain hubs & blogs for internal cross-linking
    skill_to_hubs = {sid: [] for sid in flagship_ids}
    hub_routes = []
    en_hub_routes = []
    hub_cards = []
    en_hub_cards = []

    # 2. Generate individual Hub pages (both VI /hub/<slug>/ and EN /en/hub/<en_slug>/)
    for idx_num, hub in enumerate(SEO_HUBS, start=1):
        skills = _hub_skills(hub, index_list, by_id)
        if not skills:
            continue
        slug = hub["slug"]
        en_slug = hub.get("en_slug", slug)
        route = f"hub/{slug}/"
        en_route = f"en/hub/{en_slug}/"
        hub_routes.append(route)
        en_hub_routes.append(en_route)
        hub_hreflang = (PRIMARY_ORIGIN + route, PRIMARY_ORIGIN + en_route)
        for s in skills:
            if s["id"] in skill_to_hubs and hub["kind"] == "domain":
                skill_to_hubs[s["id"]].append(hub)
        og_path = hub["og"] if (output / hub["og"]).is_file() else default_og
        agent_param = hub.get("agent_key", "codex")
        valid_blogs = [blog_meta[b] for b in hub.get("blogs", ()) if b in blog_meta]

        agent_cli_note = ""
        agent_faq_html = ""
        agent_deep = AGENT_HUB_DEEP_GUIDES.get(slug) if hub["kind"] == "agent" else None
        if hub["kind"] == "agent":
            target = hub["agent_key"]
            folder = hub["agent_dir"]
            extra_setup = ""
            if agent_deep:
                extra_setup = (
                    f'<h2><span data-language="vi">{escape(agent_deep["setup_title_vi"])}</span>'
                    f'<span data-language="en" hidden>{escape(agent_deep["setup_title_en"])}</span></h2>'
                    f'<div data-language="vi">{agent_deep["setup_body_vi"]}</div>'
                    f'<div data-language="en" hidden>{agent_deep["setup_body_en"]}</div>'
                )
                faq_items_html = "".join(
                    f'<details><summary><span data-language="vi">{escape(q_vi)}</span><span data-language="en" hidden>{escape(q_en)}</span></summary>'
                    f'<p><span data-language="vi">{escape(a_vi)}</span><span data-language="en" hidden>{escape(a_en)}</span></p></details>'
                    for q_vi, a_vi, q_en, a_en in agent_deep["faqs"]
                )
                agent_faq_html = (
                    '<section class="guide-related"><h2><span data-language="vi">Câu hỏi thường gặp</span>'
                    '<span data-language="en" hidden>Frequently Asked Questions</span></h2>'
                    f'<div class="guide-prose">{faq_items_html}</div></section>'
                )
            agent_cli_note = (
                f'<div class="guide-prose"><p><span data-language="vi">Cài đặt chuẩn cho thư mục <code>{escape(folder)}</code> không cần NPX: chọn bất kỳ skill nào bên dưới để bấm <strong>Copy Agent Prompt</strong> hoặc chạy CLI:</span>'
                f'<span data-language="en" hidden>Zero-NPX install into <code>{escape(folder)}</code>: open any skill below to use <strong>Copy Agent Prompt</strong> or run the Python 3 CLI:</span></p>'
                f'<pre><code>./vas install &lt;skill-id&gt; --target {escape(target)} --mode link</code></pre>'
                f'{extra_setup}</div>'
            )

        eyebrow_vi = "Chuyên đề theo AI Agent" if hub["kind"] == "agent" else "Chuyên đề kỹ năng"
        eyebrow_en = "Skills by AI Agent" if hub["kind"] == "agent" else "Domain Topic Hub"

        for lang_code, cur_depth, cur_route, cur_out in (
            ("vi", 2, route, output / "hub" / slug / "index.html"),
            ("en", 3, en_route, output / "en" / "hub" / en_slug / "index.html"),
        ):
            root_rel = "../" * cur_depth
            items_html = []
            item_list_elements = []
            for pos, s in enumerate(skills, start=1):
                sid = s["id"]
                desc = _clip(s.get("description", ""), 180)
                cat = s.get("category", "general")
                lic = s.get("license", "")
                detail_href = (
                    f"{root_rel}skill/{quote(sid, safe='')}/"
                    if sid in flagship_set
                    else f"{root_rel}?lang={lang_code}&amp;skill={quote(sid, safe='')}&amp;agent={agent_param}"
                )
                open_href = f"{root_rel}?lang={lang_code}&amp;skill={quote(sid, safe='')}&amp;agent={agent_param}"
                item_url = f"{PRIMARY_ORIGIN}skill/{quote(sid, safe='')}/" if sid in flagship_set else f"{PRIMARY_ORIGIN}?skill={quote(sid, safe='')}"
                item_list_elements.append({"@type": "ListItem", "position": pos, "name": sid, "url": item_url})
                badge = f"{cat} · {lic}" if lic else cat
                items_html.append(
                    f'<article class="guide-list-item"><span class="guide-list-number">{pos:02d}</span><div>'
                    f'<p class="guide-eyebrow">{escape(badge)}</p>'
                    f'<h2><a href="{detail_href}">{escape(sid)}</a></h2>'
                    f'<p>{escape(desc)}</p>'
                    f'<a class="text-link" data-catalog-skill="{escape(sid, quote=True)}" href="{open_href}"><span data-language="vi">Mở runbook &amp; Copy Prompt →</span><span data-language="en" hidden>Open runbook &amp; Copy Prompt →</span></a>'
                    f'</div><code>./vas install {escape(sid)} --target {agent_param} --mode link</code></article>'
                )

            related_blogs_html = ""
            if valid_blogs:
                blog_base = f"{root_rel}en/blog/" if lang_code == "en" else f"{root_rel}blog/"
                links = "".join(
                    f'<a href="{blog_base}{b["slug"]}/" data-guide-link>{escape(b["title_en"] if lang_code == "en" else b["title"])} →</a>'
                    for b in valid_blogs
                )
                related_blogs_html = (
                    '<section class="guide-related"><h2><span data-language="vi">Bài hướng dẫn thực chiến liên quan</span>'
                    '<span data-language="en" hidden>Related practical guides</span></h2>'
                    f'<div class="guide-related-links">{links}</div></section>'
                )

            home_link = f"{root_rel}?lang=en" if lang_code == "en" else root_rel
            catalog_link = f"{root_rel}?lang=en#catalog" if lang_code == "en" else f"{root_rel}#catalog"
            body_html = (
                f'<nav class="guide-breadcrumb" aria-label="Breadcrumb"><a href="{home_link}" data-home>VAS</a><span>/</span>'
                f'<a href="../" data-guide-link><span data-language="vi">Chuyên đề</span><span data-language="en" hidden>Topic Hubs</span></a><span>/</span>'
                f'<span><span data-language="vi">{escape(hub["h1_vi"])}</span><span data-language="en" hidden>{escape(hub["h1_en"])}</span></span></nav>'
                f'<section class="guide-heading"><p class="guide-eyebrow"><span data-language="vi">{eyebrow_vi} · {len(skills)} skill nổi bật</span><span data-language="en" hidden>{eyebrow_en} · {len(skills)} featured skills</span></p>'
                f'<h1><span data-language="vi">{escape(hub["h1_vi"])}</span><span data-language="en" hidden>{escape(hub["h1_en"])}</span></h1>'
                f'<p class="guide-index-intro"><span data-language="vi">{escape(hub["desc_vi"])}</span><span data-language="en" hidden>{escape(hub["desc_en"])}</span></p></section>'
                f'{agent_cli_note}'
                f'<div class="guide-list">{"".join(items_html)}</div>'
                f'{agent_faq_html}'
                f'{related_blogs_html}'
                f'<section class="guide-index-outro"><h2><span data-language="vi">Tìm kiếm toàn bộ {vi_total} skill trên VAS</span><span data-language="en" hidden>Search all {en_total} skills on VAS</span></h2>'
                f'<a class="button primary" href="{catalog_link}" data-home><span data-language="vi">Mở thư viện đầy đủ →</span><span data-language="en" hidden>Open full library →</span></a></section>'
            )
            json_ld = [
                {
                    "@context": "https://schema.org",
                    "@type": "CollectionPage",
                    "name": hub["h1_en"] if lang_code == "en" else hub["h1_vi"],
                    "description": hub["desc_en"] if lang_code == "en" else hub["desc_vi"],
                    "url": PRIMARY_ORIGIN + cur_route,
                    "inLanguage": "en" if lang_code == "en" else "vi-VN",
                    "mainEntity": {"@type": "ItemList", "numberOfItems": len(item_list_elements), "itemListElement": item_list_elements},
                },
                {
                    "@context": "https://schema.org",
                    "@type": "BreadcrumbList",
                    "itemListElement": [
                        {"@type": "ListItem", "position": 1, "name": "Vie Agentic Skill", "item": PRIMARY_ORIGIN},
                        {
                            "@type": "ListItem",
                            "position": 2,
                            "name": "Topic Hubs" if lang_code == "en" else "Chuyên đề",
                            "item": f"{PRIMARY_ORIGIN}{'en/hub/' if lang_code == 'en' else 'hub/'}",
                        },
                        {
                            "@type": "ListItem",
                            "position": 3,
                            "name": hub["h1_en"] if lang_code == "en" else hub["h1_vi"],
                            "item": PRIMARY_ORIGIN + cur_route,
                        },
                    ],
                },
            ]
            if agent_deep:
                json_ld.append({
                    "@context": "https://schema.org",
                    "@type": "FAQPage",
                    "mainEntity": [
                        {
                            "@type": "Question",
                            "name": q_en if lang_code == "en" else q_vi,
                            "acceptedAnswer": {"@type": "Answer", "text": a_en if lang_code == "en" else a_vi},
                        }
                        for q_vi, a_vi, q_en, a_en in agent_deep["faqs"]
                    ],
                })
            cur_out.parent.mkdir(parents=True, exist_ok=True)
            hub_alt_href = f"../../../hub/{slug}/" if lang_code == "en" else f"../../en/hub/{en_slug}/"
            cur_out.write_text(_seo_page_shell(
                depth=cur_depth, route=cur_route, title_vi=hub["title_vi"], title_en=hub["title_en"],
                desc_vi=hub["desc_vi"], desc_en=hub["desc_en"], og_path=og_path,
                json_ld_list=json_ld, body_html=body_html, total=total, versions=versions,
                analytics=analytics, lang=lang_code, hreflang_pair=hub_hreflang,
                alt_lang_href=hub_alt_href,
            ), encoding="utf-8")

        hub_cards.append(
            f'<article class="guide-list-item"><span class="guide-list-number">{idx_num:02d}</span><div>'
            f'<p class="guide-eyebrow"><span data-language="vi">{eyebrow_vi}</span><span data-language="en" hidden>{eyebrow_en}</span></p>'
            f'<h2><a href="./{slug}/" data-guide-link><span data-language="vi">{escape(hub["h1_vi"])}</span><span data-language="en" hidden>{escape(hub["h1_en"])}</span></a></h2>'
            f'<p><span data-language="vi">{escape(hub["desc_vi"])}</span><span data-language="en" hidden>{escape(hub["desc_en"])}</span></p>'
            f'<a class="text-link" href="./{slug}/" data-guide-link><span data-language="vi">Xem {len(skills)} skill chọn lọc →</span><span data-language="en" hidden>Explore {len(skills)} curated skills →</span></a>'
            f'</div><code>/hub/{slug}/</code></article>'
        )
        en_hub_cards.append(
            f'<article class="guide-list-item"><span class="guide-list-number">{idx_num:02d}</span><div>'
            f'<p class="guide-eyebrow"><span data-language="vi">{eyebrow_vi}</span><span data-language="en" hidden>{eyebrow_en}</span></p>'
            f'<h2><a href="./{en_slug}/" data-guide-link><span data-language="vi">{escape(hub["h1_vi"])}</span><span data-language="en" hidden>{escape(hub["h1_en"])}</span></a></h2>'
            f'<p><span data-language="vi">{escape(hub["desc_vi"])}</span><span data-language="en" hidden>{escape(hub["desc_en"])}</span></p>'
            f'<a class="text-link" href="./{en_slug}/" data-guide-link><span data-language="vi">Xem {len(skills)} skill chọn lọc →</span><span data-language="en" hidden>Explore {len(skills)} curated skills →</span></a>'
            f'</div><code>/en/hub/{en_slug}/</code></article>'
        )

    # 3. Generate /hub/index.html and /en/hub/index.html
    hub_index_hreflang = (f"{PRIMARY_ORIGIN}hub/", f"{PRIMARY_ORIGIN}en/hub/")
    for lang_code, cur_depth, cur_route, cur_out, cards, cat_href in (
        ("vi", 1, "hub/", output / "hub/index.html", hub_cards, "../#catalog"),
        ("en", 2, "en/hub/", output / "en/hub/index.html", en_hub_cards, "../../?lang=en#catalog"),
    ):
        hub_index_body = (
            '<section class="guide-index"><p class="guide-eyebrow"><span data-language="vi">Danh mục chuyên đề &amp; AI Agent</span><span data-language="en" hidden>Topic &amp; Agent Hubs</span></p>'
            '<h1><span data-language="vi">Khám phá AI Agent Skills theo Chuyên môn &amp; Công cụ</span><span data-language="en" hidden>Explore AI Agent Skills by Domain &amp; Agent</span></h1>'
            f'<p class="guide-index-intro"><span data-language="vi">16 trang chuyên đề tổng hợp các nhóm kỹ năng quan trọng nhất từ kho {vi_total} skill của Vie Agentic Skill, kèm hướng dẫn cài đặt chuẩn cho Claude Code, Cursor, Codex, Antigravity, Windsurf và Cline.</span>'
            f'<span data-language="en" hidden>16 curated topic and agent hubs indexing the most practical workflows from Vie Agentic Skill’s {en_total}-skill catalog for Claude Code, Cursor, Codex, Antigravity, Windsurf and Cline.</span></p></section>'
            f'<div class="guide-list">{"".join(cards)}</div>'
            '<section class="guide-index-outro"><h2><span data-language="vi">Cần tìm kiếm nhanh toàn bộ kho skill?</span><span data-language="en" hidden>Need full-catalog instant search?</span></h2>'
            f'<a class="button primary" href="{cat_href}" data-home><span data-language="vi">Về thư viện skill →</span><span data-language="en" hidden>Browse the skill library →</span></a></section>'
        )
        hub_index_json = [
            {
                "@context": "https://schema.org",
                "@type": "CollectionPage",
                "name": "AI Agent Skills Topic & Agent Hubs — Vie Agentic Skill" if lang_code == "en" else "Danh mục chuyên đề AI Agent Skills — Vie Agentic Skill",
                "description": (
                    "Browse 16 curated AI Agent Skill hubs across UI/UX, Video AI, Playwright QA, LLM, DevOps, Security, SEO/AEO, Blender 3D and top AI coding agents."
                    if lang_code == "en"
                    else "Khám phá 16 trang chuyên đề AI Agent Skills theo lĩnh vực (UI/UX, Video, QA, AI/ML, DevOps, Security, SEO, Blender 3D) và theo từng AI Agent."
                ),
                "url": PRIMARY_ORIGIN + cur_route,
                "inLanguage": "en" if lang_code == "en" else "vi-VN",
            },
            {
                "@context": "https://schema.org",
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Vie Agentic Skill", "item": PRIMARY_ORIGIN},
                    {
                        "@type": "ListItem",
                        "position": 2,
                        "name": "Topic Hubs" if lang_code == "en" else "Chuyên đề",
                        "item": PRIMARY_ORIGIN + cur_route,
                    },
                ],
            },
        ]
        cur_out.parent.mkdir(parents=True, exist_ok=True)
        hub_index_alt = "../../hub/" if lang_code == "en" else "../en/hub/"
        cur_out.write_text(_seo_page_shell(
            depth=cur_depth, route=cur_route,
            title_vi="Chuyên đề AI Agent Skills theo Lĩnh vực & Agent — VAS",
            title_en="AI Agent Skills Topic & Agent Hubs — VAS",
            desc_vi="Khám phá 16 chuyên đề AI Agent Skills chuẩn hóa: UI/UX, Video AI, Playwright QA, LLM, DevOps, Bảo mật, SEO/AEO, Blender 3D và hướng dẫn cho từng Agent.",
            desc_en="Browse 16 curated AI Agent Skill hubs across UI/UX, Video AI, Playwright QA, LLM, DevOps, Security, SEO/AEO, Blender 3D and top AI coding agents.",
            og_path=default_og, json_ld_list=hub_index_json, body_html=hub_index_body,
            total=total, versions=versions, analytics=analytics, lang=lang_code,
            hreflang_pair=hub_index_hreflang, alt_lang_href=hub_index_alt,
        ), encoding="utf-8")

    # 3b. Generate static single-language VI & EN Blog pages (/blog/, /en/blog/, /blog/<slug>/, /en/blog/<slug>/)
    en_blog_routes = []
    blog_index_file = output / "blog/index.html"
    if blog_index_file.is_file():
        vi_src = blog_index_file.read_text(encoding="utf-8")
        en_html = _build_english_blog_html(vi_src, slug=None)
        if en_html:
            vi_idx_out = _inject_hreflang(vi_src, f"{PRIMARY_ORIGIN}blog/", f"{PRIMARY_ORIGIN}en/blog/")
            vi_idx_out = _localize_single_language_html(vi_idx_out, "vi", "../en/blog/")
            blog_index_file.write_text(vi_idx_out, encoding="utf-8")
            en_idx_out = _localize_single_language_html(en_html, "en", "../../blog/")
            en_idx = output / "en/blog/index.html"
            en_idx.parent.mkdir(parents=True, exist_ok=True)
            en_idx.write_text(en_idx_out, encoding="utf-8")
            en_blog_routes.append(("en/blog/", today))
    for slug, info in sorted(blog_meta.items()):
        vi_article = output / "blog" / slug / "index.html"
        if not vi_article.is_file():
            continue
        vi_src = vi_article.read_text(encoding="utf-8")
        en_html = _build_english_blog_html(vi_src, slug=slug)
        if en_html:
            vi_out = _inject_hreflang(vi_src, f"{PRIMARY_ORIGIN}blog/{slug}/", f"{PRIMARY_ORIGIN}en/blog/{slug}/")
            vi_out = _inject_blog_static_skill_links(vi_out, flagship_set, "../../", lang="vi")
            vi_out = _localize_single_language_html(vi_out, "vi", f"../../en/blog/{slug}/")
            vi_article.write_text(vi_out, encoding="utf-8")
            en_out = _inject_blog_static_skill_links(en_html, flagship_set, "../../../", lang="en")
            en_out = _localize_single_language_html(en_out, "en", f"../../../blog/{slug}/")
            en_article = output / "en/blog" / slug / "index.html"
            en_article.parent.mkdir(parents=True, exist_ok=True)
            en_article.write_text(en_out, encoding="utf-8")
            en_blog_routes.append((f"en/blog/{slug}/", info["lastmod"] or today))

    # 3c. Generate VI (/feed.xml) and EN (/en/feed.xml) RSS 2.0 feeds
    generate_rss_feeds(output, blog_meta, today=today)

    # 4. Generate Top Flagship Static Skill Pages (/skill/<id>/index.html)
    skill_routes = []
    for sid in flagship_ids:
        skill = by_id[sid]
        manifest = manifests[sid]
        route = f"skill/{sid}/"
        skill_routes.append(route)
        deep_guide = SKILL_DEEP_GUIDES.get(sid)
        cat = skill.get("category", "general")
        author = skill.get("author") or "VAS Community"
        lic = skill.get("license") or "See bundled LICENSE"
        desc_raw = skill.get("description") or f"Agent skill {sid} runbook and workflow for AI coding agents."
        desc_seo = _clip(deep_guide["desc_en"], 158) if deep_guide else _clip(desc_raw, 152)
        headings, intro = _skill_headings_and_intro(root / skill["path"] / "SKILL.md")
        file_count = len(manifest.get("files", []))
        matched_hubs = skill_to_hubs.get(sid) or []
        og_path = matched_hubs[0]["og"] if matched_hubs and (output / matched_hubs[0]["og"]).is_file() else default_og
        title_en = deep_guide["title_en"] if deep_guide else _clip(f"{sid} — AI Agent Skill ({cat}) — VAS", 64)
        title_vi = title_en
        h1_text = deep_guide["h1_en"] if deep_guide else sid

        headings_html = ""
        if headings:
            lis = "".join(f"<li>{escape(h)}</li>" for h in headings)
            headings_html = (
                '<h2><span data-language="vi">Nội dung chính trong SKILL.md</span>'
                '<span data-language="en" hidden>Inside SKILL.md</span></h2>'
                f"<ul>{lis}</ul>"
            )

        related_hubs_html = ""
        if matched_hubs:
            hlinks = "".join(
                f'<a href="../../en/hub/{h.get("en_slug", h["slug"])}/" data-guide-link><span data-language="vi">{escape(h["h1_vi"])} →</span><span data-language="en" hidden>{escape(h["h1_en"])} →</span></a>'
                for h in matched_hubs[:4]
            )
            related_hubs_html = (
                '<section class="guide-related"><h2><span data-language="vi">Chuyên đề liên quan</span>'
                '<span data-language="en" hidden>Related topic hubs</span></h2>'
                f'<div class="guide-related-links">{hlinks}</div></section>'
            )

        deep_sections_html = ""
        faq_section_html = ""
        faq_schema = None
        if deep_guide:
            prompts_lis = "".join(f"<li><code>{escape(p)}</code></li>" for p in deep_guide["prompts"])
            rel_links = []
            for rsid, rlabel in deep_guide.get("related_skills", ()):
                if rsid in flagship_set:
                    rel_links.append(f'<a href="../{quote(rsid, safe="")}/">{escape(rlabel)} →</a>')
            if deep_guide.get("related_blog"):
                bslug, blabel = deep_guide["related_blog"]
                rel_links.append(f'<a href="../../en/blog/{quote(bslug, safe="")}/" data-guide-link>{escape(blabel)} →</a>')
            rel_skills_html = (
                f'<h2>Related skills &amp; guides</h2><div class="guide-related-links">{"".join(rel_links)}</div>'
                if rel_links else ""
            )
            deep_sections_html = (
                f'<h2>What this skill changes in real output</h2>{deep_guide["what_it_changes"]}'
                f'{_render_skill_7agent_install_html(sid)}'
                f'<h2>Starter prompt examples</h2><ul>{prompts_lis}</ul>'
                f'{rel_skills_html}'
            )
            faq_items = "".join(
                f'<details class="guide-faq"><summary>{escape(q)}</summary><p>{escape(a)}</p></details>'
                for q, a in deep_guide["faqs"]
            )
            faq_section_html = (
                '<section class="guide-related"><h2>Frequently Asked Questions</h2>'
                f'<div class="guide-faq-list">{faq_items}</div></section>'
            )
            faq_schema = {
                "@context": "https://schema.org",
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a},
                    }
                    for q, a in deep_guide["faqs"]
                ],
            }

        open_url = f"../../?lang=en&amp;skill={quote(sid, safe='')}&amp;agent=codex"
        vi_library_url = f"../../?lang=vi&skill={quote(sid, safe='')}&agent=codex"
        manifest_url = f"../../install-manifests/{quote(sid, safe='')}.json"
        install_block_html = (
            ""
            if deep_guide else
            f'<h2><span data-language="vi">Cài đặt nhanh bằng VAS CLI (Zero NPX)</span><span data-language="en" hidden>Quick install via VAS CLI (Zero NPX)</span></h2>'
            f'<pre><code># Claude Code\n./vas install {escape(sid)} --target claude --mode link\n\n# Cursor\n./vas install {escape(sid)} --target cursor --mode link\n\n# OpenAI Codex / Google Antigravity\n./vas install {escape(sid)} --target antigravity --mode link</code></pre>'
        )
        body_html = (
            f'<nav class="guide-breadcrumb" aria-label="Breadcrumb"><a href="../../?lang=en" data-home>VAS</a><span>/</span>'
            f'<a href="../../en/hub/" data-guide-link><span data-language="vi">Chuyên đề</span><span data-language="en" hidden>Topic Hubs</span></a><span>/</span>'
            f'<span>{escape(sid)}</span></nav>'
            f'<header class="guide-heading"><p class="guide-eyebrow">{escape(cat)} · {escape(lic)} · {file_count} files</p>'
            f'<h1>{escape(h1_text)}</h1>'
            f'<p class="guide-byline"><span data-language="vi">Tác giả / Nguồn: {escape(author)} · Chuẩn SKILL.md cho Claude Code, Cursor, Codex, Antigravity</span>'
            f'<span data-language="en" hidden>Author / Source: {escape(author)} · Standard SKILL.md for Claude Code, Cursor, Codex, Antigravity, Windsurf, Cline &amp; Copilot CLI</span></p></header>'
            f'<div class="guide-layout"><article class="guide-prose">'
            f'<p class="guide-lead">{escape(desc_raw)}</p>'
            + (f'<p>{escape(intro)}</p>' if intro and intro not in desc_raw else "")
            + f'{deep_sections_html}'
            + f'{headings_html}'
            + f'{install_block_html}'
            f'<p><span data-language="vi">Muốn cài không cần clone repo? Mở runbook trực tiếp trên thư viện VAS để bấm <strong>Copy Agent Prompt</strong> (tự động kiểm tra SHA-256 theo <a href="{manifest_url}">install manifest</a>).</span>'
            f'<span data-language="en" hidden>Prefer zero-clone install? Open the live runbook in the VAS library and click <strong>Copy Agent Prompt</strong> (verified via SHA-256 against the <a href="{manifest_url}">install manifest</a>).</span></p>'
            f'</article>'
            f'<aside class="guide-companion" aria-label="Related skill"><p class="guide-eyebrow">SKILL.MD RUNBOOK</p>'
            f'<h2>{escape(sid)}</h2>'
            f'<p><span data-language="vi">Danh mục: <strong>{escape(cat)}</strong><br>Giấy phép: <strong>{escape(lic)}</strong><br>Gói tệp: <strong>{file_count} files</strong></span>'
            f'<span data-language="en" hidden>Category: <strong>{escape(cat)}</strong><br>License: <strong>{escape(lic)}</strong><br>Payload: <strong>{file_count} files</strong></span></p>'
            f'<a class="button primary" data-catalog-skill="{escape(sid, quote=True)}" href="{open_url}" rel="nofollow"><span data-language="vi">Mở Runbook &amp; Copy Prompt →</span><span data-language="en" hidden>Open Runbook &amp; Copy Prompt →</span></a>'
            f'<a class="text-link" href="../../skills/{quote(sid, safe="")}/SKILL.md"><span data-language="vi">Xem tệp SKILL.md gốc ↗</span><span data-language="en" hidden>View raw SKILL.md ↗</span></a></aside></div>'
            f'{faq_section_html}'
            f'{related_hubs_html}'
        )
        json_ld = [
            {
                "@context": "https://schema.org",
                "@type": "SoftwareSourceCode",
                "name": sid,
                "description": desc_seo,
                "url": PRIMARY_ORIGIN + route,
                "inLanguage": "en",
                "codeRepository": f"https://github.com/{REPOSITORY}/tree/main/{skill['path']}",
                "programmingLanguage": "Markdown",
                "author": {"@type": "Organization", "name": author},
                "license": lic,
            },
            {
                "@context": "https://schema.org",
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Vie Agentic Skill", "item": PRIMARY_ORIGIN},
                    {"@type": "ListItem", "position": 2, "name": "Topic Hubs", "item": f"{PRIMARY_ORIGIN}en/hub/"},
                    {"@type": "ListItem", "position": 3, "name": sid, "item": PRIMARY_ORIGIN + route},
                ],
            },
        ]
        if faq_schema:
            json_ld.append(faq_schema)
        sp = output / "skill" / sid / "index.html"
        sp.parent.mkdir(parents=True, exist_ok=True)
        sp.write_text(_seo_page_shell(
            depth=2, route=route, title_vi=title_vi, title_en=title_en,
            desc_vi=desc_seo, desc_en=desc_seo, og_path=og_path,
            json_ld_list=json_ld, body_html=body_html, total=total, versions=versions, analytics=analytics,
            lang="en", alt_lang_href=vi_library_url, alt_lang_nofollow=True,
        ), encoding="utf-8")

    # 4b. Generate Free Client-Side SKILL.md Validator pages (/tools/skill-validator/ & /en/tools/skill-validator/)
    tool_routes = []
    if "tools/skill-validator.js" in versions:
        val_hreflang = (
            f"{PRIMARY_ORIGIN}tools/skill-validator/",
            f"{PRIMARY_ORIGIN}en/tools/skill-validator/",
        )
        val_faqs = (
            (
                "Công cụ kiểm tra SKILL.md này có gửi nội dung của tôi lên máy chủ không?",
                "Không. Toàn bộ quá trình phân tích YAML frontmatter, ước tính token và tạo lệnh chạy hoàn toàn trên trình duyệt của bạn (client-side), không gửi dữ liệu về máy chủ hay công cụ phân tích nào.",
                "Does the SKILL.md Validator send my pasted file to any server?",
                "No. YAML frontmatter checks, token estimation, and 7-agent install command generation run 100% locally in your browser with zero server uploads or form telemetry.",
            ),
            (
                "Chuẩn SKILL.md yêu cầu những trường bắt buộc nào?",
                "Theo đặc tả mở agentskills.io, mỗi tệp SKILL.md cần khối YAML frontmatter nằm giữa hai dòng --- với tối thiểu hai trường bắt buộc: name (chữ thường dạng kebab-case) và description (mô tả rõ chức năng và thời điểm kích hoạt).",
                "Which fields are required in an agentskills.io SKILL.md file?",
                "Every SKILL.md requires a YAML frontmatter block wrapped in --- lines with two required fields: a lowercase kebab-case name and a clear description explaining what the skill does and when agents should trigger it.",
            ),
            (
                "Tại sao cần kiểm tra ngân sách token cho frontmatter và phần thân?",
                "AI coding agent áp dụng Progressive Disclosure: luôn nạp phần frontmatter (name + description) để quyết định kích hoạt và chỉ đọc toàn văn phần thân khi cần. Giữ frontmatter gọn (~dưới 180 token) và tách tài liệu lớn sang references/ giúp tiết kiệm ngữ cảnh.",
                "Why check frontmatter and body token budgets?",
                "Coding agents use Progressive Disclosure: frontmatter loads in every session while the body loads only on demand. Keeping frontmatter under ~180 tokens and moving bulky reference tables into references/ keeps context lean.",
            ),
        )
        for lang_code, cur_depth, cur_route, cur_out, alt_href in (
            ("vi", 2, "tools/skill-validator/", output / "tools/skill-validator/index.html", "../../en/tools/skill-validator/"),
            ("en", 3, "en/tools/skill-validator/", output / "en/tools/skill-validator/index.html", "../../../tools/skill-validator/"),
        ):
            root_rel = "../" * cur_depth
            home_link = f"{root_rel}?lang=en" if lang_code == "en" else root_rel
            hub_link = f"{root_rel}en/hub/" if lang_code == "en" else f"{root_rel}hub/"
            tool_routes.append(cur_route)
            val_faq_html = "".join(
                f'<details><summary><span data-language="vi">{escape(q_vi)}</span><span data-language="en" hidden>{escape(q_en)}</span></summary>'
                f'<p><span data-language="vi">{escape(a_vi)}</span><span data-language="en" hidden>{escape(a_en)}</span></p></details>'
                for q_vi, a_vi, q_en, a_en in val_faqs
            )
            val_body = (
                f'<nav class="guide-breadcrumb" aria-label="Breadcrumb"><a href="{home_link}" data-home>VAS</a><span>/</span>'
                f'<a href="{hub_link}" data-guide-link><span data-language="vi">Chuyên đề</span><span data-language="en" hidden>Topic Hubs</span></a><span>/</span>'
                f'<span><span data-language="vi">Kiểm tra SKILL.md</span><span data-language="en" hidden>SKILL.md Validator</span></span></nav>'
                '<section class="guide-heading">'
                '<p class="guide-eyebrow"><span data-language="vi">Công cụ miễn phí trên trình duyệt · Không gửi dữ liệu ra ngoài</span><span data-language="en" hidden>Free browser-only tool · Zero server uploads</span></p>'
                '<h1><span data-language="vi">Kiểm tra chuẩn SKILL.md &amp; Tạo lệnh cài 7 AI Agent</span><span data-language="en" hidden>SKILL.md Validator &amp; 7-Agent Command Generator</span></h1>'
                '<p class="guide-index-intro"><span data-language="vi">Dán tệp <code>SKILL.md</code> của bạn để kiểm tra tức thì chuẩn YAML frontmatter <code>agentskills.io</code>, ước tính số token Progressive Disclosure, rà lỗi đường dẫn/NPX và tạo sẵn lệnh cài cho Claude Code, Cursor, Codex, Antigravity, Windsurf, Cline và GitHub Copilot CLI.</span>'
                '<span data-language="en" hidden>Paste any <code>SKILL.md</code> file to validate <code>agentskills.io</code> YAML frontmatter, estimate Progressive Disclosure token budgets, catch hardcoded paths or NPX commands, and generate ready-to-run install paths for Claude Code, Cursor, Codex, Antigravity, Windsurf, Cline, and GitHub Copilot CLI.</span></p>'
                '</section>'
                '<article class="guide-prose">'
                '<div class="validator-actions">'
                '<button class="button" type="button" data-validator-sample="valid"><span data-language="vi">Mẫu đạt chuẩn</span><span data-language="en" hidden>Load valid sample</span></button>'
                '<button class="button" type="button" data-validator-sample="issues"><span data-language="vi">Mẫu có lỗi</span><span data-language="en" hidden>Load sample with issues</span></button>'
                '<button class="button" type="button" data-validator-sample="minimal"><span data-language="vi">Khung tối giản</span><span data-language="en" hidden>Load starter template</span></button>'
                '</div>'
                '<label for="skill-md-input"><strong><span data-language="vi">Nội dung tệp SKILL.md</span><span data-language="en" hidden>Paste SKILL.md contents</span></strong></label>'
                '<textarea id="skill-md-input" class="validator-input" spellcheck="false" aria-label="SKILL.md content"></textarea>'
                '<div id="validator-metrics" class="validator-metrics" aria-live="polite"></div>'
                '<h2><span data-language="vi">Kết quả kiểm tra chuẩn agentskills.io</span><span data-language="en" hidden>agentskills.io Spec &amp; Hygiene Checks</span></h2>'
                '<ul id="validator-results" class="validator-results" aria-live="polite"></ul>'
                '<h2><span data-language="vi">Thư mục &amp; lệnh cài đặt Zero-NPX cho 7 AI Agent</span><span data-language="en" hidden>Target Paths &amp; Zero-NPX Commands for 7 AI Agents</span></h2>'
                '<div class="validator-actions">'
                '<button id="validator-copy-all" class="button primary" type="button"><span data-language="vi">Sao chép cả 7 lệnh cài</span><span data-language="en" hidden>Copy all 7 install commands</span></button>'
                '<span id="validator-status" class="validator-status" role="status" aria-live="polite"></span>'
                '</div>'
                '<div class="guide-table-wrap"><table><thead><tr>'
                '<th><span data-language="vi">AI Coding Agent</span><span data-language="en" hidden>AI Coding Agent</span></th>'
                '<th><span data-language="vi">Đường dẫn tệp</span><span data-language="en" hidden>Target Path</span></th>'
                '<th><span data-language="vi">Lệnh cài VAS CLI</span><span data-language="en" hidden>VAS CLI Command</span></th>'
                '</tr></thead><tbody id="validator-agent-rows"></tbody></table></div>'
                '</article>'
                '<section class="guide-related"><h2><span data-language="vi">Câu hỏi thường gặp</span><span data-language="en" hidden>Frequently Asked Questions</span></h2>'
                f'<div class="guide-prose">{val_faq_html}</div></section>'
            )
            val_json = [
                {
                    "@context": "https://schema.org",
                    "@type": "WebApplication",
                    "name": "SKILL.md Validator & 7-Agent Command Generator" if lang_code == "en" else "Công cụ kiểm tra SKILL.md & Tạo lệnh 7 AI Agent",
                    "description": (
                        "Free browser-based validator for agentskills.io SKILL.md frontmatter, Progressive Disclosure token budgets, and zero-NPX install commands for 7 AI coding agents."
                        if lang_code == "en"
                        else "Công cụ trực tuyến miễn phí kiểm tra chuẩn YAML frontmatter SKILL.md (agentskills.io), ước tính token và tạo lệnh cài không cần NPX cho 7 AI coding agent."
                    ),
                    "url": PRIMARY_ORIGIN + cur_route,
                    "applicationCategory": "DeveloperApplication",
                    "operatingSystem": "Any",
                    "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
                    "inLanguage": "en" if lang_code == "en" else "vi-VN",
                },
                {
                    "@context": "https://schema.org",
                    "@type": "FAQPage",
                    "mainEntity": [
                        {
                            "@type": "Question",
                            "name": q_en if lang_code == "en" else q_vi,
                            "acceptedAnswer": {"@type": "Answer", "text": a_en if lang_code == "en" else a_vi},
                        }
                        for q_vi, a_vi, q_en, a_en in val_faqs
                    ],
                },
                {
                    "@context": "https://schema.org",
                    "@type": "BreadcrumbList",
                    "itemListElement": [
                        {"@type": "ListItem", "position": 1, "name": "Vie Agentic Skill", "item": PRIMARY_ORIGIN},
                        {"@type": "ListItem", "position": 2, "name": "SKILL.md Validator" if lang_code == "en" else "Kiểm tra SKILL.md", "item": PRIMARY_ORIGIN + cur_route},
                    ],
                },
            ]
            cur_out.parent.mkdir(parents=True, exist_ok=True)
            cur_out.write_text(_seo_page_shell(
                depth=cur_depth, route=cur_route,
                title_vi="Kiểm tra SKILL.md Online & Tạo Lệnh 7 AI Agent — VAS",
                title_en="SKILL.md Validator & 7-Agent Command Generator — VAS",
                desc_vi="Kiểm tra chuẩn YAML frontmatter agentskills.io, ước tính token Progressive Disclosure và tạo lệnh cài Zero-NPX cho Claude Code, Cursor, Codex, Antigravity.",
                desc_en="Free client-side SKILL.md validator: check agentskills.io YAML frontmatter, estimate Progressive Disclosure tokens, and generate zero-NPX install commands for 7 AI agents.",
                og_path=default_og, json_ld_list=val_json, body_html=val_body,
                total=total, versions=versions, analytics=analytics, lang=lang_code,
                hreflang_pair=val_hreflang, alt_lang_href=alt_href,
                extra_scripts=("tools/skill-validator.js",),
            ), encoding="utf-8")

    # 5. Generate _site/llms.txt for AEO / GEO (AI Search citation)
    llms_lines = [
        "# Vie Agentic Skill (VAS)",
        "",
        f"> Open-source catalog of {total:,} modular AI Agent Skills (`SKILL.md`) for Claude Code, Cursor, OpenAI Codex, Google Antigravity, Windsurf, Cline, and GitHub Copilot CLI. Zero NPX; managed via Python 3 CLI (`./vas`) or no-clone SHA-256 verified Copy Agent Prompt.",
        "",
        f"- Primary Website: {PRIMARY_ORIGIN}",
        f"- GitHub Repository: https://github.com/{REPOSITORY}",
        f"- Sitemap: {PRIMARY_ORIGIN}sitemap.xml",
        f"- Topic & Agent Hubs (EN): {PRIMARY_ORIGIN}en/hub/",
        f"- Topic & Agent Hubs (VI): {PRIMARY_ORIGIN}hub/",
        f"- Practical Guides (EN): {PRIMARY_ORIGIN}en/blog/",
        f"- Practical Guides (VI): {PRIMARY_ORIGIN}blog/",
        f"- Free SKILL.md Validator (EN): {PRIMARY_ORIGIN}en/tools/skill-validator/",
        f"- Free SKILL.md Validator (VI): {PRIMARY_ORIGIN}tools/skill-validator/",
        "",
        "## Topic & Agent Hubs (English)",
        "",
    ]
    for hub in SEO_HUBS:
        en_slug = hub.get("en_slug", hub["slug"])
        if f"en/hub/{en_slug}/" in en_hub_routes:
            llms_lines.append(f"- [{hub['h1_en']}]({PRIMARY_ORIGIN}en/hub/{en_slug}/): {hub['desc_en']}")
    llms_lines.extend(["", "## Flagship Skills", ""])
    for sid in flagship_ids[:50]:
        llms_lines.append(f"- [{sid}]({PRIMARY_ORIGIN}skill/{sid}/): {_clip(by_id[sid].get('description', ''), 140)}")
    llms_lines.extend(["", "## Practical Guides (English)", ""])
    for slug, info in sorted(blog_meta.items()):
        llms_lines.append(f"- [{info['title_en']}]({PRIMARY_ORIGIN}en/blog/{slug}/)")
    (output / "llms.txt").write_text("\n".join(llms_lines) + "\n", encoding="utf-8")

    # 6. Build enriched _site/sitemap.xml with <lastmod> + VI/EN blogs + VI/EN hubs + flagship skills
    sitemap_entries = [
        (PRIMARY_ORIGIN, today),
        (f"{PRIMARY_ORIGIN}blog/", today),
        (f"{PRIMARY_ORIGIN}hub/", today),
        (f"{PRIMARY_ORIGIN}en/hub/", today),
    ]
    for slug, info in sorted(blog_meta.items()):
        sitemap_entries.append((f"{PRIMARY_ORIGIN}blog/{slug}/", info["lastmod"] or today))
    for route, lastmod in en_blog_routes:
        sitemap_entries.append((PRIMARY_ORIGIN + route, lastmod))
    for route in hub_routes:
        sitemap_entries.append((PRIMARY_ORIGIN + route, today))
    for route in en_hub_routes:
        sitemap_entries.append((PRIMARY_ORIGIN + route, today))
    for route in skill_routes:
        sitemap_entries.append((PRIMARY_ORIGIN + route, today))
    for route in tool_routes:
        sitemap_entries.append((PRIMARY_ORIGIN + route, today))

    xml_lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    seen_urls = set()
    for loc, lastmod in sitemap_entries:
        if loc in seen_urls:
            continue
        seen_urls.add(loc)
        xml_lines.append(f"  <url><loc>{escape(loc)}</loc><lastmod>{lastmod}</lastmod></url>")
    xml_lines.append("</urlset>")
    (output / "sitemap.xml").write_text("\n".join(xml_lines) + "\n", encoding="utf-8")

    return hub_routes, skill_routes


def build(root=ROOT, revision=None, report=False):
    budget = load_size_budget(root)
    analytics = web_analytics_snippet(root)
    output = root / "_site"
    sources = (root / "docs", root / "skills")
    for source in sources:
        if source.is_symlink():
            raise ValueError(f"Website sources must not contain symlinks: {source}")
        for path in source.rglob("*"):
            if path.is_symlink():
                raise ValueError(f"Website sources must not contain symlinks: {path}")
    manifests = installation_manifests(root, revision)
    html = (root / "docs/index.html").read_text()
    if html.count('data-skill-base=".."') != 1:
        raise ValueError("Missing or ambiguous local skill-root marker")
    html = html.replace('data-skill-base=".."', 'data-skill-base="."')
    html = render_catalog_counts(html, len(manifests))
    documents = ("README.md", "README_EN.md", "CATALOG.md", "LICENSE")
    for name in documents:
        html = html.replace(f'href="../{name}"', f'href="./{name}"')
    for asset in sorted((root / "docs").iterdir()):
        if asset.suffix not in (".css", ".js") or not asset.is_file():
            continue
        attribute = "href" if asset.suffix == ".css" else "src"
        version = sha256(asset.read_bytes()).hexdigest()[:12]
        for prefix in ("", "./"):
            html = html.replace(
                f'{attribute}="{prefix}{asset.name}"',
                f'{attribute}="{prefix}{asset.name}?v={version}"',
            )
    if output.is_symlink():
        raise ValueError(f"Refusing to replace a symlink: {output}")
    if output.exists():
        shutil.rmtree(output)
    shutil.copytree(root / "docs", output)
    shutil.copytree(
        root / "skills", output / "skills",
        ignore=shutil.ignore_patterns(*EXCLUDED),
    )
    for name in documents:
        shutil.copy2(root / name, output / name)
    (output / "index.html").write_text(inject_web_analytics(html, analytics))
    # Static guides share catalog and media assets; version them so CDN/browser caches refresh on edits.
    for page in (output / "blog").rglob("*.html"):
        def version_guide_asset(match):
            value = match.group(2)
            if re.match(r"^[a-zA-Z][\w+.-]*:|^//", value):
                return match.group(0)
            asset = (page.parent / value).resolve()
            if not asset.is_relative_to(output.resolve()) or not asset.is_file():
                raise ValueError(f"Missing or invalid guide asset: {page}: {value}")
            version = sha256(asset.read_bytes()).hexdigest()[:12]
            return f'{match.group(1)}="{value}?v={version}"'
        source = render_catalog_counts(page.read_text(), len(manifests))
        source = re.sub(
            r'(href|src)="([^"?#]+\.(?:css|js|png|jpe?g|webp|svg|ico))"',
            version_guide_asset,
            source,
            flags=re.IGNORECASE,
        )
        if page.parent != (output / "blog") and page.name == "index.html":
            tm = re.search(r"<title>(.*?)</title>", source, re.S)
            page_title = re.sub(r"\s+—\s+VAS$", "", tm.group(1).strip()) if tm else page.parent.name
            source = _inject_blog_breadcrumb(source, page.parent.name, page_title)
        page.write_text(inject_web_analytics(source, analytics))

    if len(manifests) >= 20:
        generate_seo_pages(root, output, manifests, analytics)

    for skill_id, manifest in manifests.items():
        destination = output / "install-manifests" / f"{skill_id}.json"
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    (output / ".nojekyll").touch()
    enforce_size_budget(output, budget, report=report)
    return output


if __name__ == "__main__":
    try:
        print(f"Vercel artifact: {build(report=True)}")
    except ValueError as error:
        raise SystemExit(str(error))
