from html import escape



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
    "gemini-frontend-design": {
        "title_en": "Gemini Frontend Design Skill and VAS Install Guide",
        "h1_en": "Build web interfaces with Gemini Frontend Design",
        "desc_en": "Install Google Gemini Frontend Design with VAS. Plan the opening screen, typography and motion, then review your interface on desktop and mobile.",
        "what_it_changes": (
            "<p>Choose the opening screen around the visitor’s first task. A searchable "
            "library can show its search field and results immediately. A product launch "
            "may benefit from a prominent headline, one action and a visual grounded in the brief.</p>"
            "<p>Reuse the project’s design tokens. Check the rendered page at mobile and desktop "
            "widths, including text contrast and reduced motion.</p>"
        ),
        "prompts": (
            "Use gemini-frontend-design to redesign our searchable skill directory. Keep search, filters and the first results visible early. Reuse the existing theme tokens. Review screenshots at 390px and 1440px and check keyboard focus.",
            "Build a landing page for a neighborhood ceramics studio. Use the supplied studio photos, choose a type scale and give booking one primary action. Check mobile wrapping and reduced motion.",
        ),
        "related_skills": (
            ("frontend-design", "Explore interface art direction"),
            ("web-design-guidelines", "Review web interface guidelines"),
        ),
        "related_blog": ("thiet-ke-ui-voi-ai-10-repo-github", "Design with AI agent skills"),
        "faqs": (
            ("What does the VAS command install?", "It links or copies the skill instructions into your selected agent’s skills directory."),
            ("Is an image generator required?", "Use your own assets, CSS or Canvas visuals if your agent has no image generation tool."),
        ),
    },
    'nuwa-skill': {'title_en': 'nuwa-skill installation and workflow — VAS', 'h1_en': 'Use nuwa-skill with your coding agent', 'desc_en': 'Install nuwa-skill from VAS with your preferred coding agent. Review the upstream runbook, prerequisites and license before executing commands.', 'what_it_changes': '<p>Read the bundled nuwa-skill runbook for its workflow and prerequisites. Installation copies or links files without running upstream scripts.</p>', 'prompts': ('Read nuwa-skill. Explain prerequisites and propose a small local example before executing commands.',), 'related_skills': (('skillevaluator', 'Evaluate agent skills'),), 'related_blog': ('thiet-ke-ui-voi-ai-10-repo-github', 'Design skill selection'), 'faqs': (('Does installation execute scripts?', 'No. Review the runbook and dependencies before execution.'),)},
    'skill-inspector': {'title_en': 'skill-inspector installation and workflow — VAS', 'h1_en': 'Use skill-inspector with your coding agent', 'desc_en': 'Install skill-inspector from VAS with your preferred coding agent. Review the upstream runbook, prerequisites and license before executing commands.', 'what_it_changes': '<p>Read the bundled skill-inspector runbook for its workflow and prerequisites. Installation copies or links files without running upstream scripts.</p>', 'prompts': ('Read skill-inspector. Explain prerequisites and propose a small local example before executing commands.',), 'related_skills': (('skillevaluator', 'Evaluate agent skills'),), 'related_blog': ('thiet-ke-ui-voi-ai-10-repo-github', 'Design skill selection'), 'faqs': (('Does installation execute scripts?', 'No. Review the runbook and dependencies before execution.'),)},
    'gemini-api-cli': {'title_en': 'gemini-api-cli installation and workflow — VAS', 'h1_en': 'Use gemini-api-cli with your coding agent', 'desc_en': 'Install gemini-api-cli from VAS with your preferred coding agent. Review the upstream runbook, prerequisites and license before executing commands.', 'what_it_changes': '<p>Read the bundled gemini-api-cli runbook for its workflow and prerequisites. Installation copies or links files without running upstream scripts.</p>', 'prompts': ('Read gemini-api-cli. Explain prerequisites and propose a small local example before executing commands.',), 'related_skills': (('skillevaluator', 'Evaluate agent skills'),), 'related_blog': ('thiet-ke-ui-voi-ai-10-repo-github', 'Design skill selection'), 'faqs': (('Does installation execute scripts?', 'No. Review the runbook and dependencies before execution.'),)},
    'genie-4-live-world': {'title_en': 'genie-4-live-world installation and workflow — VAS', 'h1_en': 'Use genie-4-live-world with your coding agent', 'desc_en': 'Install genie-4-live-world from VAS with your preferred coding agent. Review the upstream runbook, prerequisites and license before executing commands.', 'what_it_changes': '<p>Read the bundled genie-4-live-world runbook for its workflow and prerequisites. Installation copies or links files without running upstream scripts.</p>', 'prompts': ('Read genie-4-live-world. Explain prerequisites and propose a small local example before executing commands.',), 'related_skills': (('skillevaluator', 'Evaluate agent skills'),), 'related_blog': ('thiet-ke-ui-voi-ai-10-repo-github', 'Design skill selection'), 'faqs': (('Does installation execute scripts?', 'No. Review the runbook and dependencies before execution.'),)},
    'gemini-embeddings-rag': {'title_en': 'gemini-embeddings-rag installation and workflow — VAS', 'h1_en': 'Use gemini-embeddings-rag with your coding agent', 'desc_en': 'Install gemini-embeddings-rag from VAS with your preferred coding agent. Review the upstream runbook, prerequisites and license before executing commands.', 'what_it_changes': '<p>Read the bundled gemini-embeddings-rag runbook for its workflow and prerequisites. Installation copies or links files without running upstream scripts.</p>', 'prompts': ('Read gemini-embeddings-rag. Explain prerequisites and propose a small local example before executing commands.',), 'related_skills': (('skillevaluator', 'Evaluate agent skills'),), 'related_blog': ('thiet-ke-ui-voi-ai-10-repo-github', 'Design skill selection'), 'faqs': (('Does installation execute scripts?', 'No. Review the runbook and dependencies before execution.'),)},
    "cinematic-shot-designer": {
        "title_en": "Cinematic Shot Designer for OpenTV and Codex — VAS",
        "h1_en": "Plan camera moves with Cinematic Shot Designer",
        "desc_en": "Turn a story beat into shot sizes, motivated lighting and camera paths. Plan a sequence before spending any generation credits in OpenTV.",
        "what_it_changes": "<p>Choose a still, a single moving shot or a short sequence. Specify the starting frame, light source, screen direction and one camera move. The skill plans shots without running generation nodes.</p>",
        "prompts": (
            "Plan three shots of a bicycle courier finding a lost key. Keep the courier moving left to right and state what motivates each cut.",
            "Diagnose my conflicting orbit and push-in directions. Keep the dialogue and give one camera path for five seconds.",
        ),
        "related_skills": (("motion-prompt", "Motion vocabulary"), ("remotion-create", "Compose a sequence in React")),
        "related_blog": ("opentv-storyboard-ai", "OpenTV storyboard planning"),
        "faqs": (
            ("Does this skill render a video?", "No. It returns camera directions and prompts without running an OpenTV workflow."),
            ("How do I keep shots consistent?", "Specify the screen direction, light source and subject position before asking for a three-shot plan."),
        ),
    },
    "frontend-design": {
        "title_en": "Frontend Design Skill: Zero-NPX Install for AI Agents — VAS",
        "h1_en": "Frontend Design Skill: Distinctive Production UI Without AI Templates",
        "desc_en": "Install frontend-design SKILL.md without NPX for Claude Code, Cursor, Codex & Antigravity. Ground UI in domain craft, typography, and two-pass review.",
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
        "desc_en": "Install taste-design SKILL.md (Zero NPX) to generate strict DESIGN.md specs with calibrated palettes, font bans, asymmetric grids, and spring motion.",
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
        "title_en": "Unslop Skill: Strip AI Writing Patterns via CLI — VAS",
        "h1_en": "Unslop Skill: Deterministic CLI Cleanup for AI-Generated Text",
        "desc_en": "Install the MIT unslop SKILL.md without NPX to pipe drafts, docs, and commit hooks through unslop --stdin --deterministic for clean prose.",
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
        "desc_en": "Install Damir Sokolovsky's CC BY 4.0 heydamir-unslop UI skill without NPX. Fixes spacing, color, icons, copy, type, and layout in 9 ordered passes.",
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
        "desc_en": "Install Jesse Vincent's MIT Superpowers SKILL.md without NPX for Claude Code, Codex & Cursor. Chains brainstorming, planning, TDD, and verification.",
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
        "desc_en": "Install impeccable SKILL.md without NPX for Claude Code, Cursor, Codex & Antigravity. Audits UX hierarchy, typography, color, motion, and DESIGN.md.",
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
        "desc_en": "Install refactoring-ui SKILL.md without NPX for Claude Code, Cursor, Codex & Antigravity. Applies Twelve UI Laws and Tokens/Build/Refine workflows.",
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
        "title_en": "Webapp Testing Skill: Playwright QA for AI Agents — VAS",
        "h1_en": "Webapp Testing Skill: Local Playwright E2E and Visual Checks",
        "desc_en": "Install webapp-testing SKILL.md without NPX for Claude Code, Codex & Cursor. Run Playwright reconnaissance, dev-server checks, and screenshot QA.",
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
        "title_en": "Code Review Skill: Standards & Spec PR Audits — VAS",
        "h1_en": "Code Review Skill: Two-Axis Diff Review by Matt Pocock",
        "desc_en": "Install Matt Pocock's MIT code-review SKILL.md without NPX for Claude Code, Codex & Cursor. Audits PR diffs against repo standards and original specs.",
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
        "desc_en": "Install Apache-2.0 NVIDIA SkillEvaluator SKILL.md without NPX. Validate SKILL.md structure, write evals.json benchmarks, and score 7 coding agents.",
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
        "desc_en": "Install Shohei Ohtaki's MIT motion-prompt SKILL.md (Zero NPX). Equips AI agents with 192 named Canvas 2D visual effects (#001-#192) and code demos.",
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
        "desc_en": "Install remotion-create SKILL.md without NPX for Claude Code, Cursor, Codex & Antigravity. Scaffold multi-scene React video timelines with Tailwind.",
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
        "desc_en": "Install the MIT humanizer SKILL.md without NPX for Claude Code, Cursor, Codex & Antigravity. Strips inflated hype, filler, hedging, and AI clichés.",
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
        "desc_en": "Install the MIT skillshare SKILL.md (by runkids) without NPX. Audit, install, and sync skills, hooks, plugins, and MCP across 7 AI coding agents.",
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
        "desc_en": "Install docker-expert SKILL.md without NPX for Claude Code, Cursor, Codex & Antigravity. Multi-stage builds, non-root security, and production Compose.",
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
        "desc_en": "Install the MIT apple-design SKILL.md without NPX. Audits iOS and macOS UI against Apple HIG: navigation, Dynamic Type, dark mode, and Liquid Glass.",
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
        "desc_en": "Install ai-search SKILL.md without NPX for Claude Code, Cursor, Codex & Antigravity. Audits whether ChatGPT, Perplexity, and Gemini cite your site.",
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
        "desc_en": "Install the MIT n8n-self-hosting SKILL.md without NPX. Deploy hardened Linux n8n via Docker Compose, Caddy automatic HTTPS, and strict secret hygiene.",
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
        "title_en": "EGM Review Skill: Google Goldfish Design Review — VAS",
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
        "title_en": "Microsoft SkillOpt Skill: Self-Refining SKILL.md — VAS",
        "h1_en": "Microsoft SkillOpt (skillopt-sleep): Optimize SKILL.md via Offline Sleep Cycles",
        "desc_en": "Install Microsoft's MIT skillopt-sleep SKILL.md without NPX for Claude Code, Codex, Cursor & Antigravity to refine agent skills from past sessions.",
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
        "title_en": "Research Slides Skill: Academic PPTX & OMML Math — VAS",
        "h1_en": "Research Slides Skill: Clean Academic PowerPoint Decks with Native Equations",
        "desc_en": "Install research-slides SKILL.md (MIT) without NPX to build sparse academic PowerPoint (.pptx) decks with editable OMML equations and visual QA.",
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
        "title_en": "MIT HAN Lab ncu-report-skill: CUDA Profiling — VAS",
        "h1_en": "ncu-report-skill: Automated NVIDIA Nsight Compute GPU Kernel Analysis",
        "desc_en": "Install MIT HAN Lab's ncu-report-skill SKILL.md (MIT) without NPX to profile CUDA, Triton, and CUTLASS kernels with Nsight Compute warp metrics.",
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
        "title_en": "Safe Package Add Skill: Block AI Slopsquatting — VAS",
        "h1_en": "safe-package-add Skill: Stop AI Agents from Installing Hallucinated Packages",
        "desc_en": "Install Omni Line's MIT safe-package-add SKILL.md without NPX to verify npm and PyPI packages, block typosquatting, and stop supply-chain attacks.",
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
        "title_en": "Reanimate Skill: Reverse-Engineer Web Animations — VAS",
        "h1_en": "Reanimate Skill: Frame-by-Frame Animation Cloning for AI Coding Agents",
        "desc_en": "Rebuild animations from websites, videos, or GIFs. Use reanimate to measure timing and easing, then compare the result frame by frame.",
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
        "related_blog": ("reanimate-tai-tao-animation-web-tung-khung-hinh-voi-ai-agent", "Reanimate Skill Tutorial: Frame-by-Frame Web Animation Verification"),
        "faqs": (
            ("What does the reanimate skill do?", "It captures live web pages, videos, GIFs, or WebGL scenes frame by frame, extracts exact timing and easing curves, rebuilds the motion in code, and verifies fidelity side by side."),
            ("How do I install reanimate without NPX?", "Run ./vas install reanimate --target <agent> --mode link via the Python 3 VAS CLI, or use Copy Agent Prompt on VAS for zero-clone SHA-256 verified setup."),
        ),
    },
    "ai-security-hardening": {
        "title_en": "AI Agent Hardening Skill: Prompt Injection & LLM Audit",
        "h1_en": "AI Security Hardening: Protect LLM & Agent Deployments",
        "desc_en": "Harden AI agents and LLM deployments against prompt injection, data exfiltration, and supply-chain attacks. Zero-NPX install for Claude & Codex.",
        "what_it_changes": (
            "<p>The <strong>ai-security-hardening</strong> skill (MIT, docs-only) guides AI coding agents through defensive security hardening for LLM and agentic systems—covering prompt injection, jailbreaks, data exfiltration, model theft, and supply-chain threats in production environments.</p>"
            "<ul>"
            "<li><strong>Authorized defensive scope:</strong> Focuses on hardening controls, threat checks, and secure deployment boundaries rather than offensive exploitation.</li>"
            "<li><strong>Pairs with static &amp; prompt audits:</strong> Combines cleanly with <code>system-prompt-defense-audit</code> and <code>cloudflare-security-audit</code>.</li>"
            "</ul>"
        ),
        "prompts": (
            "Use ai-security-hardening to review this LLM agent architecture for prompt injection, data exfiltration, and supply-chain risks. Return prioritized hardening steps and verification checks.",
        ),
        "related_skills": (
            ("system-prompt-defense-audit", "system-prompt-defense-audit (prompt injection defense checklist)"),
            ("cloudflare-security-audit", "cloudflare-security-audit (edge & API security hardening)"),
            ("skillevaluator", "skillevaluator (static quality and security evaluation for SKILL.md)"),
        ),
        "related_blog": ("co-che-co-lap-ai-agent-chong-prompt-injection-defense-in-depth", "Defense-in-Depth Isolation Against Prompt Injection"),
        "faqs": (
            ("Does ai-security-hardening bundle scripts or scanners?", "No. It is a docs-only MIT runbook that requires your own authorized scope and security scanners/vault CLIs for active checks."),
            ("How do I install ai-security-hardening without NPX?", "Run ./vas install ai-security-hardening --target <agent> --mode link via the Python 3 VAS CLI, or use Copy Agent Prompt on VAS."),
        ),
    },
    "anatomy-reveal": {
        "title_en": "Anatomy Reveal Skill: Isometric Exploded 3D & Product",
        "h1_en": "Anatomy Reveal: Isometric Dissections & Product Reveal Films",
        "desc_en": "Build isometric exploded-view product dissections and 30fps MP4 reveal films from a photo or product name with anatomy-reveal. Zero-NPX VAS install.",
        "what_it_changes": (
            "<p>The <strong>anatomy-reveal</strong> skill (MIT) turns a physical object name or photo into real convex-solid isometric geometry, producing both an interactive drag-and-turn dissection page and a 30 fps product-reveal MP4 film (9:16, 4:5, 1:1, or 16:9, 3–60 seconds).</p>"
            "<ul>"
            "<li><strong>Real geometric parts:</strong> Ships a working 82-part dual-boiler espresso machine reference template using four-tone lighting and separating-plane paint ordering.</li>"
            "<li><strong>Local rendering pipeline:</strong> Requires Node.js 20+, Chrome/Chromium/Edge, ffmpeg, and ImageMagick 7 (<code>magick</code>).</li>"
            "</ul>"
        ),
        "prompts": (
            "Use anatomy-reveal to model a mechanical camera lens from its name as an exploded isometric anatomy figure, exporting both the interactive dissection page and a 10-second 16:9 reveal MP4.",
        ),
        "related_skills": (
            ("anatomy", "anatomy (isometric interactive technical anatomy figures)"),
            ("reanimate", "reanimate (frame-by-frame motion reconstruction and QA)"),
            ("ffmpeg-skill", "ffmpeg-skill (video encoding, scaling, and loudness checks)"),
        ),
        "related_blog": ("reanimate-tai-tao-animation-web-tung-khung-hinh-voi-ai-agent", "Reanimate Skill Tutorial: Frame-by-Frame Motion Verification"),
        "faqs": (
            ("What local tools does anatomy-reveal require?", "Node.js 20+, Google Chrome/Chromium/Edge (set CHROME_PATH if needed), ffmpeg, and ImageMagick 7 (magick)."),
            ("How do I install anatomy-reveal without NPX?", "Run ./vas install anatomy-reveal --target <agent> --mode link via the Python 3 VAS CLI, or use Copy Agent Prompt on VAS."),
        ),
    },
    "browser-testing-with-devtools": {
        "title_en": "Browser Testing with DevTools MCP Skill for AI Agents",
        "h1_en": "Browser Testing with Chrome DevTools MCP for AI Agents",
        "desc_en": "Give Claude Code, Codex, or Cursor live Chrome DevTools MCP eyes to inspect DOM, console errors, network requests, and layout. Zero-NPX VAS install.",
        "what_it_changes": (
            "<p>The <strong>browser-testing-with-devtools</strong> skill (MIT, Addy Osmani) equips AI coding agents to verify real runtime browser behavior through the <code>chrome-devtools</code> MCP server instead of guessing from static code.</p>"
            "<ul>"
            "<li><strong>Runtime evidence:</strong> Guides DOM inspection, console error capture, network request inspection, performance profiling, and visual verification.</li>"
            "<li><strong>Requires MCP configuration:</strong> Confirm the <code>chrome-devtools</code> MCP server is connected in your coding agent before running browser tasks.</li>"
            "</ul>"
        ),
        "prompts": (
            "Use browser-testing-with-devtools to open the running app via Chrome DevTools MCP, verify key UI flows, capture console errors and failed network requests, and summarize fixes with evidence.",
        ),
        "related_skills": (
            ("webapp-testing", "webapp-testing (Playwright end-to-end UI verification)"),
            ("playwright-skill", "playwright-skill (browser automation and screenshot checks)"),
            ("systematic-debugging", "systematic-debugging (reproduce, isolate, and verify bugs)"),
        ),
        "related_blog": ("kiem-thu-web-voi-playwright", "Web Application Testing with AI Agents and Playwright"),
        "faqs": (
            ("What prerequisite does browser-testing-with-devtools need?", "You need the chrome-devtools MCP server configured and reachable inside your coding agent session."),
            ("How do I install browser-testing-with-devtools without NPX?", "Run ./vas install browser-testing-with-devtools --target <agent> --mode link via the Python 3 VAS CLI, or use Copy Agent Prompt on VAS."),
        ),
    },
    "manimce-best-practices": {
        "title_en": "ManimCE Best Practices for 3b1b Style Math Videos — VAS",
        "h1_en": "ManimCE Best Practices Skill: Build 3Blue1Brown (3b1b) Style Math Animations",
        "desc_en": "Create 3Blue1Brown-style scenes in Python with ManimCE. See VGroup layout tips, equation transitions and a ready-to-use prompt for your first render.",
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
    "archify": {
        "title_en": "Archify Skill: Interactive HTML Diagrams & PRs — VAS",
        "h1_en": "Archify Skill: Interactive Architecture Diagrams, Code Analysis & PR Walkthroughs",
        "desc_en": "Turn specs, Mermaid, or codebases into interactive standalone HTML diagrams, guided story videos, and PR walkthroughs with Archify (Apache-2.0).",
        "what_it_changes": (
            "<p>Created by <code>tt-a1i/archify</code> (Apache-2.0), <strong>archify</strong> turns requirements, Mermaid drafts, or live repositories into interactive standalone HTML diagrams across 10 diagram types—architecture, workflow, sequence, data-flow, lifecycle/state, ERD, class, tree, timeline, and waterfall—with image/SVG/WebM export and evidence-backed Code Analysis.</p>"
            "<ul>"
            "<li><strong>Behavior-first canvas:</strong> Distinguishes roles with semantic types, highlights decisive guards and failure paths, and backs nodes with verified repository citations.</li>"
            "<li><strong>PR walkthrough companion:</strong> Pair with <code>archify-pr</code> to explain git diffs, GitHub pull requests, and GitLab merge requests using dual-theme story or static diagrams.</li>"
            "</ul>"
        ),
        "prompts": (
            "Use archify to map the request lifecycle and failure paths of this repository into a standalone interactive HTML architecture diagram with verified file citations.",
            "Combine archify and archify-pr to generate a dual-theme architecture diff diagram explaining the current branch changes.",
        ),
        "related_skills": (
            ("archify-pr", "archify-pr (pull-request & branch-diff architecture diagrams)"),
            ("diagram-design", "diagram-design (editorial flat HTML/SVG diagram system)"),
            ("stack-diagram", "stack-diagram (YAML-to-SVG infrastructure & homelab diagrams)"),
        ),
        "related_blog": ("ve-so-do-kien-truc-flat-editorial-svg-diagram-design", "Flat Editorial SVG Architecture Diagrams Without Mermaid Slop"),
        "faqs": (
            ("What diagram types does the archify skill support?", "Archify supports 10 interactive diagram types—architecture, workflow, sequence, data-flow, lifecycle/state, ERD, class, tree, timeline, and waterfall—plus on-demand one-page explainers and PR walkthroughs via archify-pr."),
            ("How do I install archify and archify-pr without NPX?", "Run ./vas install archify archify-pr --target <agent> --mode link with the Python 3 VAS CLI, or use Copy Agent Prompt on VAS for zero-clone SHA-256 verified installation."),
        ),
    },
    "cad": {
        "title_en": "Text-to-CAD Skill: Python Parametric 3D CAD — VAS",
        "h1_en": "CAD Skill (Text-to-CAD): Parametric 3D Parts, Assemblies & STEP/STL Export with build123d",
        "desc_en": "Design parametric 3D CAD parts, assemblies, mechanisms, and 2D DXF profiles in build123d Python with live preview and STEP/STL/3MF/GLB export (MIT).",
        "what_it_changes": (
            "<p>From <code>earthtojake/text-to-cad</code> (MIT), the <strong>cad</strong> skill gives AI coding agents a complete parametric 3D modeling workflow built on <strong>build123d Python</strong>—supporting live viewer inspection, named <code>model.param(...)</code> controls, manufacturability checks, kinematics, and exports to STEP, STL, 3MF, GLB, and DXF.</p>"
            "<ul>"
            "<li><strong>Engineering suite included:</strong> Pair <code>cad</code> with companion skills <code>engineering-drawing</code>, <code>fea</code>, <code>pcb</code>, <code>print3d</code>, <code>robot-simulation</code>, and <code>sendcutsend</code>—or CadQuery workflows via <code>cad-code-generation</code>.</li>"
            "<li><strong>Inspect before exporting:</strong> Built-in snapshot review, geometry validation, and joint range checks catch fit and tolerance errors before machining or 3D printing.</li>"
            "</ul>"
        ),
        "prompts": (
            "Use the cad skill to write a parametric build123d Python model for a ventilated Raspberry Pi 5 enclosure with named wall-thickness and screw-boss parameters, validate clearances, and export STEP and 3MF files.",
            "Combine cad and print3d to inspect overhang angles and wall thickness on our bracket model before slicing.",
        ),
        "related_skills": (
            ("cad-code-generation", "cad-code-generation (parametric CadQuery Python parts & assemblies)"),
            ("print3d", "print3d (3D printing DFM & slicing preparation)"),
            ("fea", "fea (finite element structural analysis)"),
        ),
        "related_blog": ("phat-trien-game-va-do-hoa-3d-threejs-webgl-voi-ai", "3D Graphics & Spatial Workflows with AI Agents"),
        "faqs": (
            ("What CAD formats can the cad skill export?", "It exports STEP, STL, 3MF, GLB, xbf, and 2D DXF cut profiles from parametric build123d Python scripts."),
            ("How do I install text-to-cad and CadQuery skills without NPX?", "Run ./vas install cad cad-code-generation print3d fea pcb --target <agent> --mode link using the Python 3 VAS CLI, or use Copy Agent Prompt on VAS."),
        ),
    },
    "ai-audio-studio": {
        "title_en": "AI Audio Studio Skill: 20 Open-Source Audio Tools — VAS",
        "h1_en": "AI Audio Studio: Orchestrate Voice, Music, SFX, Captions & Mastering Locally",
        "desc_en": "Turn Codex, Claude Code, or Antigravity into a local audio studio with hardware checks, license matrix for 20 open-source repos, and zero-NPX VAS.",
        "what_it_changes": (
            "<p><strong>ai-audio-studio</strong> is an independently authored MIT orchestrator that maps the full <code>SCRIPT → VOICE → MUSIC → SFX → CAPTIONS → FINAL MIX</code> pipeline across 20 open-source audio repositories.</p>"
            "<ul>"
            "<li><strong>Hardware-first routing:</strong> Checks GPU VRAM, Apple Silicon MPS, disk space, and FFmpeg before recommending which stack to install.</li>"
            "<li><strong>Start-with-4 default:</strong> Prioritizes <code>VoxCPM2</code>, <code>MMAudio</code>, <code>faster-whisper</code>, and <code>ACE-Step 1.5</code>, with <code>Kokoro-82M</code> CPU/Mac fallback and <code>Spotify Pedalboard</code> mastering.</li>"
            "<li><strong>Run on Google Colab GPU:</strong> Launch the zero-NPX starter notebook directly on a T4/L4/A100 GPU via <a href=\"https://colab.research.google.com/github/huytran1120/vie-agentic-skills/blob/main/notebooks/vas-ai-audio-video-studio.ipynb\" rel=\"noopener noreferrer\">Open in Google Colab ↗</a>.</li>"
            "</ul>"
        ),
        "prompts": (
            "Use ai-audio-studio to inspect my machine hardware and recommend the minimal local stack for voiceover, background music, captions, and mastering.",
            "Plan a 60-second product demo audio pipeline separating dry voice, music bed, and foley SFX stems.",
        ),
        "related_skills": (
            ("voxcpm-voice-design", "voxcpm-voice-design (VoxCPM2 & Kokoro-82M TTS/cloning)"),
            ("faster-whisper", "faster-whisper (CTranslate2 speech-to-text & SRT/VTT)"),
            ("mmaudio-video-sfx", "mmaudio-video-sfx (synchronized video-to-audio foley)"),
        ),
        "related_blog": ("20-repo-ai-audio-studio-cho-codex-va-claude-code", "20 Open-Source AI Audio Repos for Codex & Claude Code"),
        "faqs": (
            ("Which 4 tools should beginners start with?", "Start with VoxCPM2 for voiceover, ACE-Step 1.5 for music, MMAudio for video SFX, and faster-whisper for transcription/captions."),
            ("How do I install ai-audio-studio without NPX?", "Run ./vas install ai-audio-studio --target <agent> --mode link using the Python 3 VAS CLI."),
        ),
    },
    "voxcpm-voice-design": {
        "title_en": "VoxCPM2 Voice Design Skill: Multilingual TTS — VAS",
        "h1_en": "VoxCPM2 Voice Design & Kokoro-82M: Local Multilingual TTS and Cloning",
        "desc_en": "Run VoxCPM2 (2B, 30 languages) for voice design and controllable cloning, with Kokoro-82M CPU/Apple Silicon fallback and sibling tool routing (MIT runbook).",
        "what_it_changes": (
            "<p><strong>voxcpm-voice-design</strong> provides verified Python setup for <code>OpenBMB/VoxCPM</code> (VoxCPM2, Apache-2.0) alongside lightweight <code>hexgrad/kokoro</code> (Kokoro-82M, Apache-2.0) when CUDA is unavailable.</p>"
            "<ul>"
            "<li><strong>Hardware-aware voice synthesis:</strong> Use VoxCPM2 on CUDA GPUs or Kokoro-82M with <code>PYTORCH_ENABLE_MPS_FALLBACK=1</code> on Apple Silicon Macs.</li>"
            "<li><strong>License-safe selection:</strong> Includes quick triage across F5-TTS, CosyVoice, Dia, OpenVoice, ChatTTS, IndexTTS, and RVC.</li>"
            "</ul>"
        ),
        "prompts": (
            "Use voxcpm-voice-design to generate a clean 48 kHz voiceover stem for my narration script, choosing Kokoro-82M if no NVIDIA GPU is present.",
            "Compare VoxCPM2, Dia, and F5-TTS for a two-speaker technical explainer.",
        ),
        "related_skills": (
            ("ai-audio-studio", "ai-audio-studio (full local audio production orchestrator)"),
            ("faster-whisper", "faster-whisper (generate SRT/VTT from dry voice stems)"),
            ("pedalboard-audio-mastering", "pedalboard-audio-mastering (EQ, compression & reverb polish)"),
        ),
        "related_blog": ("pipeline-voxcpm2-mmaudio-faster-whisper-ace-step-cho-video-ai", "Local Audio Pipeline: VoxCPM2, MMAudio & ACE-Step 1.5"),
        "faqs": (
            ("Does VoxCPM2 run without a GPU?", "VoxCPM2 officially recommends Python 3.10–3.12, PyTorch >=2.5.0, and CUDA >=12.0; on CPU or Apple Silicon, this runbook routes to Kokoro-82M."),
            ("How do I install voxcpm-voice-design without NPX?", "Run ./vas install voxcpm-voice-design --target <agent> --mode link using the Python 3 VAS CLI."),
        ),
    },
    "faster-whisper": {
        "title_en": "faster-whisper Skill: Fast Local SRT Subtitles — VAS",
        "h1_en": "faster-whisper: CTranslate2 Speech-to-Text, VAD & Automated Subtitles",
        "desc_en": "Transcribe audio and video up to 4x faster than Whisper with CTranslate2, Silero VAD filtering, word-level timestamps, and SRT/VTT subtitle export.",
        "what_it_changes": (
            "<p>Powered by <code>SYSTRAN/faster-whisper</code> (MIT), this runbook configures fast local transcription via CTranslate2 and PyAV—no system FFmpeg installation required for decoding MP4, MOV, WAV, or MP3.</p>"
            "<ul>"
            "<li><strong>Prevent silence hallucinations:</strong> Enables Silero <code>vad_filter=True</code> and <code>word_timestamps=True</code> by default.</li>"
            "<li><strong>CPU and GPU tuning:</strong> Recommends <code>compute_type=\"int8\"</code> for fast CPU/laptop transcription and pairs cleanly with <code>whisperx-captions</code> for diarization.</li>"
            "</ul>"
        ),
        "prompts": (
            "Use faster-whisper to transcribe interview.mp4 with Silero VAD enabled and export clean SRT and VTT subtitle files.",
            "Choose the best faster-whisper model size and compute_type for a laptop without CUDA.",
        ),
        "related_skills": (
            ("whisperx-captions", "whisperx-captions (forced phoneme alignment & speaker diarization)"),
            ("remotion-captions", "remotion-captions (animated video captions in React)"),
            ("ai-audio-studio", "ai-audio-studio (full local audio pipeline orchestrator)"),
        ),
        "related_blog": ("20-repo-ai-audio-studio-cho-codex-va-claude-code", "20 Open-Source AI Audio Repos for Codex & Claude Code"),
        "faqs": (
            ("Does faster-whisper require FFmpeg?", "No. faster-whisper decodes audio and video files directly through PyAV."),
            ("When should I switch from faster-whisper to WhisperX?", "Switch to whisperx-captions when you need forced phoneme word alignment or multi-speaker diarization."),
        ),
    },
    "mmaudio-video-sfx": {
        "title_en": "MMAudio Video SFX Skill: Synced Foley & Audio — VAS",
        "h1_en": "MMAudio: Generate Synchronized Video-to-Audio Sound Effects Locally",
        "desc_en": "Generate frame-synced foley and sound effects for silent video clips with MMAudio (MIT, large_44k_v2, ~6 GB VRAM in fp16), including prompt guardrails.",
        "what_it_changes": (
            "<p>Based on <code>hkchengrex/MMAudio</code> (MIT, Sony Research Inc.), this runbook covers setup and prompting for synchronized video-to-audio synthesis using CLIP (<code>8 FPS</code>) and Synchformer (<code>25 FPS</code>).</p>"
            "<ul>"
            "<li><strong>Honest failure-mode guardrails:</strong> Avoids speech and soundtrack prompts where MMAudio underperforms, routing dialogue to <code>voxcpm-voice-design</code> and music to <code>ace-step-music-gen</code>.</li>"
            "<li><strong>Clean stem output:</strong> Produces standalone SFX clips sized to video duration for ducking and loudness control.</li>"
            "</ul>"
        ),
        "prompts": (
            "Use mmaudio-video-sfx to write an acoustic foley prompt and CLI command for an 8-second silent clip of rain on a glass window.",
            "Review my video scene list and decide which clips should use MMAudio SFX versus ACE-Step 1.5 music.",
        ),
        "related_skills": (
            ("ace-step-music-gen", "ace-step-music-gen (local music generation with ACE-Step 1.5)"),
            ("pedalboard-audio-mastering", "pedalboard-audio-mastering (mix & master SFX with voiceover)"),
            ("ffmpeg-skill", "ffmpeg-skill (mux stems & normalize loudness)"),
        ),
        "related_blog": ("pipeline-voxcpm2-mmaudio-faster-whisper-ace-step-cho-video-ai", "Local Audio Pipeline: VoxCPM2, MMAudio & ACE-Step 1.5"),
        "faqs": (
            ("How much GPU VRAM does MMAudio need?", "Per the upstream README, the default large_44k_v2 model uses around 6 GB of GPU memory in 16-bit inference mode."),
            ("Should MMAudio generate background music?", "No. Upstream documents weak background music quality; use ace-step-music-gen for music tracks and keep MMAudio for foley/SFX."),
        ),
    },
    "ace-step-music-gen": {
        "title_en": "ACE-Step 1.5 Skill: Local Open-Source AI Music — VAS",
        "h1_en": "ACE-Step 1.5: Generate Full Songs & Backing Tracks Locally (MIT)",
        "desc_en": "Run ACE-Step 1.5 locally with uv, choosing 2B or XL 4B DiT models by VRAM, launching the Gradio UI or API, and comparing YuE and Sonic Pi.",
        "what_it_changes": (
            "<p>Grounded in <code>ACE-Music/ACE-Step-1.5</code> (MIT), this runbook helps agents pick the right model tier for your GPU VRAM (2B DiT ~4.7 GB vs XL 4B DiT ~9 GB weights) and export clean instrumental beds for video production.</p>"
            "<ul>"
            "<li><strong>One-workflow launch:</strong> Uses <code>uv sync</code>, <code>uv run acestep</code>, and <code>uv run acestep-api</code> with persistent <code>.env</code> config.</li>"
            "<li><strong>Sibling music routing:</strong> Summarizes when to switch to <code>YuE</code> (Apache-2.0) or live-coded <code>Sonic Pi</code>.</li>"
            "</ul>"
        ),
        "prompts": (
            "Use ace-step-music-gen to select the right ACE-Step 1.5 model tier for a 12 GB GPU and draft an instrumental backing-track prompt.",
            "Compare ACE-Step 1.5, YuE, and Sonic Pi for repeatable tutorial background music.",
        ),
        "related_skills": (
            ("mmaudio-video-sfx", "mmaudio-video-sfx (synchronized video sound effects)"),
            ("pedalboard-audio-mastering", "pedalboard-audio-mastering (mastering & stem EQ)"),
            ("ai-audio-studio", "ai-audio-studio (20-tool local audio studio orchestrator)"),
        ),
        "related_blog": ("pipeline-voxcpm2-mmaudio-faster-whisper-ace-step-cho-video-ai", "Local Audio Pipeline: VoxCPM2, MMAudio & ACE-Step 1.5"),
        "faqs": (
            ("What Python version does ACE-Step 1.5 require?", "Python 3.11–3.12 (ROCm on Windows requires Python 3.12)."),
            ("How do I run ACE-Step 1.5 headless?", "Use uv run acestep-api after uv sync to expose the local REST API."),
        ),
    },
    "pedalboard-audio-mastering": {
        "title_en": "Spotify Pedalboard Skill: Python Audio Mastering — VAS",
        "h1_en": "Spotify Pedalboard: Programmatic EQ, Compression, Reverb & FFmpeg Mastering",
        "desc_en": "Master voice stems with O(1)-memory streaming in Spotify Pedalboard (Python), pairing UVR6 separation, Audacity cleanup, and FFmpeg -14 LUFS audio.",
        "what_it_changes": (
            "<p>This independently authored MIT runbook wraps <code>spotify/pedalboard</code> (GPLv3) into a clean chunk-streaming mastering chain (<code>HighpassFilter → Compressor → Gain → Reverb → Limiter</code>) that keeps state continuous across buffers.</p>"
            "<ul>"
            "<li><strong>Complete final-mix stack:</strong> Clarifies when to use UVR6 for stem separation, Audacity for manual edits, and FFmpeg for automated ducking and loudness checks.</li>"
            "<li><strong>Platform loudness targets:</strong> Ready-to-run commands targeting <code>-14 LUFS</code> web video and <code>-16 LUFS</code> podcasts.</li>"
            "</ul>"
        ),
        "prompts": (
            "Use pedalboard-audio-mastering to write a streaming Python script that cleans and limits 01_voice.wav before FFmpeg ducking.",
            "Mix 01_voice_master.wav, 02_music.wav, and 03_sfx.wav to -14 LUFS for YouTube and Reels.",
        ),
        "related_skills": (
            ("ffmpeg-skill", "ffmpeg-skill (FFmpeg filtergraphs, muxing & loudnorm)"),
            ("ai-audio-studio", "ai-audio-studio (full local audio pipeline orchestrator)"),
            ("voxcpm-voice-design", "voxcpm-voice-design (generate dry narration stems)"),
        ),
        "related_blog": ("20-repo-ai-audio-studio-cho-codex-va-claude-code", "20 Open-Source AI Audio Repos for Codex & Claude Code"),
        "faqs": (
            ("Why pass reset=False inside the Pedalboard streaming loop?", "Keeping reset=False preserves compressor and reverb state across chunks so there are no audible clicks at buffer boundaries."),
            ("What license applies to Spotify Pedalboard and Audacity?", "Both upstream projects are GPLv3, and UVR6 uses a custom license; review obligations before redistributing closed-source binaries."),
        ),
    },
    "stickman-ai-video": {
        "title_en": "Stickman AI Video Skill: 20 2D Animation Tools — VAS",
        "h1_en": "Stickman AI Video: Orchestrate Script, Storyboard, 2D Render, Voiceover & MP4",
        "desc_en": "Build faceless stickman and 2D AI explainer videos using 20 open-source repos with license triage, Kokoro/VoxCPM2 voiceover, and zero-NPX VAS chaining (MIT).",
        "what_it_changes": (
            "<p><strong>stickman-ai-video</strong> maps the full <code>SCRIPT → STORYBOARD → 2D RENDER → VOICEOVER → CAPTIONS → MP4</code> pipeline across open-source stickman, code-motion, and 2D animation ecosystems.</p>"
            "<ul>"
            "<li><strong>Audio-first pacing:</strong> Cuts scenes to real local voiceover timing (<code>voxcpm-voice-design</code>) so narration never overflows visual beats.</li>"
            "<li><strong>Verified license routing:</strong> Separates MIT/BSD tools from GPLv3 and proprietary desktop apps before commercial production.</li>"
            "</ul>"
        ),
        "prompts": (
            "Use stickman-ai-video to plan a 45-second faceless stickman explainer with a storyboard approval table and local Kokoro-82M voiceover.",
            "Choose the right open-source stack from the 20-repo stickman & 2D animation map for daily YouTube Shorts.",
        ),
        "related_skills": (
            ("stickman-video-director", "stickman-video-director (storyboard gate & script-to-MP4 pipeline)"),
            ("stickman-2d-rigging", "stickman-2d-rigging (Stick, StykAnimate, Pencil2D, OpenToonz, Synfig)"),
            ("2d-animation-engine-router", "2d-animation-engine-router (Motion Canvas, Remotion, GSAP, Anime.js, Manim)"),
        ),
        "related_blog": ("20-repo-lam-video-stickman-va-hoat-hinh-2d-bang-ai", "20 Open-Source Stickman & 2D AI Video GitHub Repos"),
        "faqs": (
            ("Does stickman-ai-video require paid cloud video SaaS?", "No. It chains local code rendering, open-source 2D animators, Kokoro/VoxCPM2 voiceover, faster-whisper captions, and FFmpeg."),
            ("How do I install stickman-ai-video without NPX?", "Run ./vas install stickman-ai-video --target <agent> --mode link using the Python 3 VAS CLI."),
        ),
    },
    "stickman-video-director": {
        "title_en": "Stickman Video Director Skill: Script-to-MP4 AI — VAS",
        "h1_en": "Stickman Video Director: Automated Faceless Stickman Films From Code",
        "desc_en": "Direct faceless stickman videos with storyboard gates, fixed-proportion rigs, planted-foot walk cycles, local TTS sync, and FFmpeg MP4 export (MIT).",
        "what_it_changes": (
            "<p><strong>stickman-video-director</strong> turns a topic into an approved scene-by-scene storyboard, enforces consistent stick-figure proportions and planted-foot contact, and validates scene timing in Python before rendering.</p>"
            "<ul>"
            "<li><strong>Zero wasted renders:</strong> Locks narration beats and visual presets (Classic Ink, Dark Studio, Pop Explainer) before frame generation.</li>"
            "<li><strong>Ready-to-ship FFmpeg assembly:</strong> Encodes crisp 30 FPS H.264 MP4 synced to your mastered audio stem.</li>"
            "</ul>"
        ),
        "prompts": (
            "Use stickman-video-director to draft 3 hook ideas and a scene-by-scene storyboard table for a 60-second explainer on how DNS works.",
            "Validate storyboard.json scene durations against our 01_voice.wav runtime before rendering frames.",
        ),
        "related_skills": (
            ("stickman-ai-video", "stickman-ai-video (master 20-tool stickman & 2D orchestrator)"),
            ("voxcpm-voice-design", "voxcpm-voice-design (free Kokoro-82M & VoxCPM2 voiceover)"),
            ("ffmpeg-skill", "ffmpeg-skill (FFmpeg muxing & -14 LUFS loudness normalization)"),
        ),
        "related_blog": ("huong-dan-lam-video-stickman-faceless-bang-ai-tu-kich-ban-den-mp4", "Build Faceless AI Stickman Videos From Script to MP4"),
        "faqs": (
            ("Why generate voiceover before rendering stickman scenes?", "Measuring spoken beat durations first prevents clipped narration and mismatched scene transitions."),
            ("Can I run this on a laptop without an NVIDIA GPU?", "Yes. Programmatic SVG/Canvas frames, Kokoro-82M voiceover, faster-whisper CPU int8, and FFmpeg all run locally without CUDA."),
        ),
    },
    "stickman-2d-rigging": {
        "title_en": "Stickman 2D Rigging Skill: Open-Source 2D Tools — VAS",
        "h1_en": "Stickman & 2D Character Rigging: IK Posing, Keyframes & Transparent Export",
        "desc_en": "Operate open-source 2D & stick-figure animators (Stick, StykAnimate, Pencil2D, OpenToonz, Synfig) with transparent WebM/PNG export to FFmpeg (MIT).",
        "what_it_changes": (
            "<p><strong>stickman-2d-rigging</strong> guides hand-posed character animation when expressive acting or fight choreography outperforms pure code—covering fixed-length joints, IK limbs, onion-skinning, and transparent layer export.</p>"
            "<ul>"
            "<li><strong>Clear tool matrix:</strong> Compares Stick, StykAnimate, Pencil2D, OpenToonz, and Synfig by platform, license, and export formats.</li>"
            "<li><strong>Clean compositing handoff:</strong> Exports alpha WebM or numbered PNG sequences ready for FFmpeg overlays.</li>"
            "</ul>"
        ),
        "prompts": (
            "Use stickman-2d-rigging to choose between StykAnimate, Pencil2D, OpenToonz, and Synfig for a 2D action short with transparent WebM overlays.",
            "Give me an FFmpeg command to composite my transparent PNG stickman sequence over a 1080p background plate.",
        ),
        "related_skills": (
            ("stickman-ai-video", "stickman-ai-video (master stickman & 2D AI video orchestrator)"),
            ("2d-animation-engine-router", "2d-animation-engine-router (code-first vs GUI 2D animation router)"),
            ("ffmpeg-skill", "ffmpeg-skill (compositing & final MP4 export)"),
        ),
        "related_blog": ("20-repo-lam-video-stickman-va-hoat-hinh-2d-bang-ai", "20 Open-Source Stickman & 2D AI Video GitHub Repos"),
        "faqs": (
            ("Which open-source stickman app supports Pivot (.piv/.stk) files?", "StykAnimate (GPLv3) opens Pivot .piv/.stk and Stick Nodes projects locally and exports MP4, alpha WebM, GIF, and PNG/SVG sequences."),
            ("What export format is best for compositing 2D characters over code visuals?", "Export transparent WebM (VP9 yuva420p) or numbered PNG sequences so FFmpeg or Remotion can overlay them cleanly."),
        ),
    },
    "2d-animation-engine-router": {
        "title_en": "2D Animation Engine Router: Manim & Remotion — VAS",
        "h1_en": "2D Animation Engine Router: Pick the Right Open-Source Motion Stack",
        "desc_en": "Select between Motion Canvas, Remotion, GSAP, Anime.js, Manim, Pencil2D, OpenToonz, and Synfig with license notes and zero-NPX VAS skill commands (MIT).",
        "what_it_changes": (
            "<p><strong>2d-animation-engine-router</strong> prevents agents from picking the wrong animation runtime—routing math explainers to Manim, React video to Remotion, TypeScript diagrams to Motion Canvas, web motion to GSAP/Anime.js, and cartoons to 2D studios.</p>"
            "<ul>"
            "<li><strong>Direct VAS skill mapping:</strong> Links immediately to existing VAS skills (<code>motion-canvas</code>, <code>remotion-create</code>, <code>manim-composer</code>, <code>gsap</code>, <code>animejs-animation</code>).</li>"
            "<li><strong>License clarity upfront:</strong> Highlights MIT vs Remotion commercial tier vs GPLv3 tools before scaffolding starts.</li>"
            "</ul>"
        ),
        "prompts": (
            "Use 2d-animation-engine-router to pick between Motion Canvas, Remotion, and Manim for a 2-minute algorithm explainer video.",
            "Compare GSAP vs Anime.js vs Remotion for an interactive landing-page SVG animation.",
        ),
        "related_skills": (
            ("remotion-create", "remotion-create (React programmatic video creation)"),
            ("manim-composer", "manim-composer (3Blue1Brown-style Python math explainers)"),
            ("stickman-ai-video", "stickman-ai-video (faceless stickman AI video workflow)"),
        ),
        "related_blog": ("20-repo-lam-video-stickman-va-hoat-hinh-2d-bang-ai", "20 Open-Source Stickman & 2D AI Video GitHub Repos"),
        "faqs": (
            ("When should I choose Motion Canvas over Remotion?", "Choose Motion Canvas (MIT) for pure TypeScript procedural diagrams and clean licensing; choose Remotion when reusing React/Tailwind UI components."),
            ("How do I install the code-first animation stack without NPX?", "Run ./vas install 2d-animation-engine-router motion-canvas remotion-create manim-composer ffmpeg-skill --target <agent> --mode link."),
        ),
    },
    "video-production-orchestrator": {
        "title_en": "Video Production Orchestrator: Short-Form AI Video — VAS",
        "h1_en": "Video Production Orchestrator: Multi-Stage Short-Form AI Video Pipeline",
        "desc_en": "Orchestrate end-to-end short-form video jobs from brief, VDS style specs, voiceover, and semantic B-roll mapping to Remotion or FFmpeg rendering.",
        "what_it_changes": (
            "<p><strong>video-production-orchestrator</strong> (from <code>VagabondKingsman/video-automator-skills</code>, <code>PolyForm-Noncommercial-1.0.0</code>) coordinates a modular 14-skill pipeline for short-form Reels, Shorts, and TikTok production—separating isolated job artifacts in TOML from final rendering.</p>"
            "<ul>"
            "<li><strong>Stage-gated TOML artifacts:</strong> Chains <code>video-job-manager</code>, <code>video-design-spec-builder</code>, <code>video-creative-planner</code>, <code>asset-semantic-extractor</code>, <code>semantic-asset-mapper</code>, <code>shot-coverage-planner</code>, and <code>video-render-plan-builder</code>.</li>"
            "<li><strong>Audio &amp; visual repair skills:</strong> Integrates <code>ausynclab-voice</code>, <code>audio-deduplicate</code>, <code>word-timestamps-extractor</code>, and <code>fal-image-generator</code> before handing off to <code>video-renderer</code>.</li>"
            "<li><strong>License notice:</strong> Distributed under <code>PolyForm-Noncommercial-1.0.0</code> (Required Notice: Copyright (c) 2026 bachdyon) for personal, educational, research, and noncommercial projects.</li>"
            "</ul>"
        ),
        "prompts": (
            "Use video-production-orchestrator and video-job-manager to initialize a 30-second product explainer job, draft the creative plan, map local raw_assets, and output the TOML render plan.",
            "Run video-design-spec-builder on my reference clip to extract a reusable Video Design Specification (VDS), then plan shot coverage and Remotion rendering.",
        ),
        "related_skills": (
            ("remotion-create", "remotion-create (React programmatic video creation)"),
            ("ffmpeg-skill", "ffmpeg-skill (local FFmpeg trimming, encoding, and filters)"),
            ("editonny", "editonny (automated transcript-driven video rough cuts)"),
            ("watch", "watch (local and multimodal video frame inspection)"),
        ),
        "related_blog": ("bo-skill-dung-video", "AI Video Editing Skill Stack for Coding Agents"),
        "faqs": (
            ("How do I install the full 14-skill video-automator suite without NPX?", "Run ./vas install video-production-orchestrator video-job-manager video-design-spec-builder video-creative-planner asset-semantic-extractor semantic-asset-mapper shot-coverage-planner video-render-plan-builder video-renderer audio-deduplicate word-timestamps-extractor ausynclab-voice fal-image-generator tiktok-video-downloader --target <agent> --mode link."),
            ("What license applies to video-production-orchestrator?", "It is licensed under PolyForm Noncommercial License 1.0.0 (Copyright (c) 2026 bachdyon). Personal, educational, research, and noncommercial use are permitted; commercial use requires permission from the upstream author."),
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
    "gemini-frontend-design",
    'nuwa-skill',
    'skill-inspector',
    'gemini-api-cli',
    'genie-4-live-world',
    'gemini-embeddings-rag',
    "cad", "cad-code-generation", "pcb", "fea", "print3d",
    "robot-simulation", "blender-gaussian-splats", "reverse-any-video", "dogfood", "archify",
    "archify-pr", "cinematic-shot-designer", "frontend-design", "taste-design", "unslop",
    "heydamir-unslop", "superpowers", "humanizer", "impeccable", "refactoring-ui",
    "webapp-testing", "code-review", "skillevaluator", "motion-prompt", "remotion-create",
    "skillshare", "docker-expert", "apple-design", "ai-search", "n8n-self-hosting",
    "logo-design", "make-interfaces-feel-better", "diagram-design", "ads-incrementality-check", "senior-frontend",
    "systematic-debugging", "pdf", "docx", "pptx", "xlsx",
    "claude-awesome-video-creation", "video-shotcraft", "watch", "generate-design", "shadcn-ui",
    "extract-design-md", "manage-design-system", "code-to-design", "react-components", "react-native",
    "anatomy", "anatomy-reveal", "motion-design", "hairline-create", "hairline-adopt",
    "ffmpeg-skill", "bigquery-sql", "cloudflare-security-audit", "socratic-tutor", "stack-diagram",
    "animated-motion-diagram", "install-master-pack", "ai-agents-architect", "prompt-engineering", "ui-ux-pro-max",
    "animate", "choreograph", "gestures", "manim-composer", "manimce-best-practices",
    "research-explainer", "anidoodle", "cinetic", "reanimate", "huashu-art-motion",
    "editonny", "teardown", "stageshow", "store-screenshots", "headless",
    "gcloud", "seo", "seo-geo", "seo-competitor-pages", "seo-aeo-landing-page-writer",
    "copywriting", "content-strategy", "brand-voice", "creative", "direct-response-copy",
    "site-audit", "keyword-research", "landing-page", "local-seo-plan", "meta-ads",
    "competitive-intel", "positioning-angles", "email-sequences", "long-form-article", "service-area-pages",
    "speed-to-lead", "performance-review", "first-screen-check", "google-ads-tracking", "google-business-profile",
    "remotion-render", "remotion-captions", "blender-video-editing", "postgres-schema-design", "system-prompt-defense-audit",
    "3d-games", "web-game-architecture", "tdd-workflows-tdd-refactor", "playwright-skill", "threads-growth",
    "hook-writer", "egm-review", "skillopt-sleep", "research-slides", "ncu-report-skill",
    "safe-package-add", "ai-audio-studio", "voxcpm-voice-design", "faster-whisper", "mmaudio-video-sfx",
    "ace-step-music-gen", "pedalboard-audio-mastering", "stickman-ai-video", "stickman-video-director", "stickman-2d-rigging",
    "2d-animation-engine-router", "video-production-orchestrator",
)

# Short editorial metadata for skills without a full deep guide.
SKILL_SNIPPETS = {
    "gestures": (
        "Gestures by Emil Kowalski — Drag, Swipe and Bottom Sheets",
        "Build touch interactions that follow your finger. Use this skill for swipe-to-dismiss cards, interruptible drawers, snap points and drag-to-reorder lists.",
    ),
    "stageshow": (
        "Stageshow Skill — Product UI Mockups in React and CSS",
        "Create a still product shot or animate a cursor through a dashboard with Stageshow. See the runbook and install it for Claude Code, Codex or Cursor.",
    ),
}
