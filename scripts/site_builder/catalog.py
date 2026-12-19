import re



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
        "blogs": ("cai-gi-tuan-nay-01", "top-ai-agent-skills-cho-thiet-ke-ui-ux-chuyen-nghiep", "thiet-ke-ui-ux-chuan-apple-hig-voi-ai-agent", "thiet-ke-ui-tu-prompt-den-code-voi-google-stitch", "thiet-ke-ui-voi-ai-10-repo-github", "tu-prompt-den-landing-page-voi-codex-va-claude-code"),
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
        "blogs": ("skill-showdown-playwright", "kiem-thu-web-voi-playwright", "kiem-thu-dang-nhap-playwright", "debug-voi-ai-agent", "danh-gia-kiem-thu-agent-skill-skillevaluator", "kiem-thu-bao-mat-va-bo-nho-dai-han-cho-ai-agent"),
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
        "blogs": ("phuong-phap-socratic-cho-ai-agent-gia-su-hoc-tap", "google-research-harness2-recursive-agent-harnessing", "kien-truc-agent-harness-pi-opencode-hermes-openclaw", "kien-truc-agentic-ai-agent-skills", "fine-tuning-llm-unsloth-lora-voi-ai-agent", "thi-giac-may-tinh-computer-vision-yolo-segment-anything-voi-ai", "lam-chu-claude-api-prompt-engineering-tool-use"),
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
        "blogs": ("phuong-phap-socratic-cho-ai-agent-gia-su-hoc-tap", "cai-skill-cho-claude-code", "agent-skills-la-gi", "agent-khong-nhan-skill", "10-anthropic-agent-skills-quan-trong-nhat", "tao-video-voi-claude-code-remotion"),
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
