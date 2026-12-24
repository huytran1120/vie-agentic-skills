"""Validate the static guides and their routes into the real VAS catalog.

These checks inspect the delivered HTML. They do not claim browser rendering,
English prerendering or search-engine indexing has been verified.
"""

from html.parser import HTMLParser
import json
import re
import shlex
import struct
from pathlib import Path
import unittest
from urllib.parse import parse_qs, unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
PRIMARY = "https://vie-agentic-skills.vercel.app/"
SLUGS = (
    'google-search-console-mcp-server-ai-overviews-ai-mode',
    '36-mau-landing-page-nextjs-shadcn-ui',
    'google-antigravity-mobile-ios-android-dieu-khien-tu-xa-cloud',
    'tu-trien-khai-kho-prompt-noi-bo-prompts-chat-docker',
    'ket-noi-prompts-chat-mcp-server-va-claude-code-plugin',
    'xay-dung-va-kiem-dinh-prompt-chuan-typescript-voi-prompts-chat-sdk',
    'chuyen-hoa-prompt-thanh-agent-skill-va-bot-teams-prompts-chat-vas',
    'tom-luoc-the-interactive-book-of-prompting-prompts-chat',
    'viet-prompt-anh-chan-dung-ai-7-khoi-va-so-sanh-da-model',
    '13-cong-cu-ma-nguon-mo-san-xuat-video-ai-tu-dong-cho-agent',
    'tao-video-ugc-ai-nhat-quan-nhan-vat-5-buoc-character-sheet',
    '5-skill-ai-moi-gemini-rag-skillspector-nuwa',
    "agent-skills-la-gi",
    "kiem-thu-web-voi-playwright",
    "tao-video-voi-claude-code-remotion",
    "thiet-ke-anh-app-store",
    "quy-trinh-marketing-voi-ai",
    "toi-uu-seo-va-ai-search",
    "trang-so-sanh-va-landing-page-seo",
    "cai-agent-skills-cho-codex",
    "cai-skill-cho-claude-code",
    "agent-khong-nhan-skill",
    "agent-skills-mcp-agents-md",
    "review-pull-request-bang-ai",
    "debug-voi-ai-agent",
    "kiem-thu-dang-nhap-playwright",
    "trien-khai-n8n-docker-compose",
    "tu-readme-den-video-demo",
    "ghi-json-an-toan-nhieu-tien-trinh-python",
    "tao-video-khoa-hoc-manim-3b1b",
    "manimce-vs-manimgl-nen-chon-ban-nao",
    "hoc-voi-ai-agent-luyen-sql-va-tu-kiem-tra",
    "bo-skill-dung-video",
    "idroid-chay-ios-tren-android",
    "wasmdroid-chay-android-tren-trinh-duyet",
    "larpcity-neo-ban-thu-nghiem-cpp",
    "vodka-tuong-thich-xbox-series-d3d12-windows",
    "larpcity-larp-lop-tuong-thich-xbox-series",
    "kien-truc-agentic-ai-agent-skills",
    "van-hanh-google-cloud-an-toan-gcloud-cli",
    "thiet-lap-may-headless-qua-ssh-khong-lo-mat-khau",
    "thu-vien-motion-prompt-192-hieu-ung-canvas-2d",
    "phuong-phap-socratic-cho-ai-agent-gia-su-hoc-tap",
    "ve-so-do-mang-homelab-bang-ai-agent-tu-yaml-den-svg",
    "de-ai-agent-xem-video",
    "danh-gia-kiem-thu-agent-skill-skillevaluator",
    "lam-video-quang-cao-san-pham-remotion-video-shotcraft",
    "lam-chu-claude-api-prompt-engineering-tool-use",
    "thiet-ke-ui-tu-prompt-den-code-voi-google-stitch",
    "minh-hoa-isometric-animation-phan-cung-anatomy",
    "tu-vibe-coder-den-agentic-engineer",
    "quy-trinh-motion-graphics-va-blender-5-bang-ai-agent",
    "thiet-ke-ui-voi-ai-10-repo-github",
    "skill-showdown-playwright",
    "cai-gi-tuan-nay-01",
    "tu-prompt-den-landing-page-voi-codex-va-claude-code",
    "ra-soat-bao-mat-cloudflare-voi-ai-agent",
    "dong-goi-docker-chuan-production-voi-ai-agent",
    "toi-uu-truy-van-bigquery-sql-voi-ai-agent",
    "xu-ly-video-va-am-thanh-tu-dong-voi-ffmpeg-va-ai",
    "10-anthropic-agent-skills-quan-trong-nhat",
    "thiet-ke-ui-ux-chuan-apple-hig-voi-ai-agent",
    "opendesign-khong-gian-thiet-ke-ai-agent",
    "gioi-thieu-du-an-vas-va-tac-gia-huy-tran",
    "fine-tuning-llm-unsloth-lora-voi-ai-agent",
    "thi-giac-may-tinh-computer-vision-yolo-segment-anything-voi-ai",
    "danh-gia-kien-truc-aws-well-architected-voi-ai-agent",
    "phat-trien-game-va-do-hoa-3d-threejs-webgl-voi-ai",
    "ve-so-do-kien-truc-mermaid-va-c4-model-voi-ai-agent",
    "dong-bo-va-chia-se-skill-agent-voi-skillshare",
    "top-ai-agent-skills-cho-thiet-ke-ui-ux-chuyen-nghiep",
    "kiem-thu-bao-mat-va-bo-nho-dai-han-cho-ai-agent",
    "kham-pha-glorious-agent-skills-3600-ky-nang-ai",
    "kien-truc-agent-harness-pi-opencode-hermes-openclaw",
    "nang-tam-gu-tham-my-ui-ux-design-taste-frontend",
    "chuan-hoa-giao-dien-mobile-apple-hig",
    "hoat-hoa-vi-tuong-tac-react-view-transitions",
    "phuong-phap-luan-superpowers-cho-ai-coding-agent",
    "ve-so-do-kien-truc-flat-editorial-svg-diagram-design",
    "toi-uu-hoa-ai-search-perplexity-chatgpt-geo-aeo",
    "cat-giam-chi-phi-cloud-va-toi-uu-vercel",
    "bo-stack-skill-chuan-cho-du-an-fullstack-2026",
    "xu-huong-ai-coding-agent-va-bo-quy-tac-skill-md-2026",
    "google-research-harness2-recursive-agent-harnessing",
    "top-5-repo-ai-github-trending-tuan-nay",
    "google-elephant-goldfish-model-va-microsoft-skillopt-toi-uu-agent-skill",
    "tao-slide-nghien-cuu-powerpoint-va-truc-quan-khoa-hoc-voi-ai-agent",
    "agency-agents-283-chuyen-gia-ai-va-bao-mat-chuoi-cung-ung-omni-line",
    "5-cong-cu-nang-cap-ai-assistant-humanizer-context-mode-x-content",
    "humanizer-khu-mui-van-ai-cho-blog-va-tai-lieu-ky-thuat",
    "context-mode-va-progressive-disclosure-giam-99-phan-tram-token-ai-agent",
    "tu-dong-hoa-noi-dung-da-nen-tang-mo-hinh-aitoearn-voi-ai-agent",
    "doc-va-trich-xuat-bai-dang-x-twitter-cho-ai-agent-khong-can-api-key",
    "theo-doi-xu-huong-x-da-ngon-ngu-mo-hinh-muse-xkit-cho-ai-agent",
    "quan-ly-bo-nho-va-toi-uu-token-cho-tro-ly-ai-context-engineering",
    "kien-truc-bo-nho-da-tang-coala-va-so-sanh-mem0-zep-letta-pgvector",
    "kinh-te-hoc-prompt-caching-nen-ngu-canh-kv-cache-va-toi-uu-mcp-token",
    "bao-mat-bo-nho-ai-agent-owasp-asi06-ghost-vectors-gdpr-va-da-tac-tu",
    "popost-carousel-ai",
    "explainer-video-threejs",
    "cpp-3d-styles-render",
    "opentv-storyboard-ai",
    "nb3-pixel-character-craft",
    "reanimate-tai-tao-animation-web-tung-khung-hinh-voi-ai-agent",
    "stageshow-thiet-ke-faux-product-ui-va-demo-tuong-tac-bang-react-css",
    "so-sanh-claude-md-agents-md-cursorrules-va-progressive-disclosure",
    "edit-video-talking-head-bang-claude-code-va-bo-skill-video-creator",
    "bo-starter-pack-vas-frontend-nextjs-indie-saas-va-backend-api",
    "20-repo-ai-audio-studio-cho-codex-va-claude-code",
    "pipeline-voxcpm2-mmaudio-faster-whisper-ace-step-cho-video-ai",
    "20-repo-lam-video-stickman-va-hoat-hinh-2d-bang-ai",
    "huong-dan-lam-video-stickman-faceless-bang-ai-tu-kich-ban-den-mp4",
    "xay-dung-ai-agent-hieu-qua-5-workflow-pattern-cot-loi",
    "kien-truc-he-thong-multi-agent-research-orchestrator-worker",
    "ky-thuat-context-engineering-cho-ai-agent-chong-context-rot",
    "contextual-retrieval-nang-cap-rag-voi-bm25-va-reranking",
    "20-tai-lieu-ky-thuat-xay-dung-ai-agent-tu-co-ban-den-scale",
    "thiet-ke-tool-hieu-qua-cho-ai-agent-namespace-va-eval",
    "advanced-tool-use-dieu-phoi-cong-cu-dong-cho-ai-agent",
    "thuc-thi-code-voi-mcp-giam-98-phan-tram-token-ai-agent",
    "trang-bi-agent-skills-skill-md-cho-ai-agent-thuc-te",
    "thiet-ke-harness-cho-ai-agent-chay-dai-han-shift-change",
    "kien-truc-harness-planner-generator-evaluator-cho-ung-dung-ai",
    "mo-rong-he-thong-managed-agents-toi-gian-scaffolding",
    "giai-ma-agent-evals-kiem-thu-ai-agent-thuc-te",
    "sandboxing-cap-he-dieu-hanh-cho-coding-agent-seatbelt-bubblewrap",
    "auto-mode-va-bo-phan-loai-an-toan-cho-ai-coding-agent",
    "co-che-co-lap-ai-agent-chong-prompt-injection-defense-in-depth",
    "confidential-inference-va-trusted-vms-cho-ai-agent-doanh-nghiep",
    "nhieu-ha-tang-trong-agentic-coding-evals-infrastructure-noise",
    "16-ai-agent-song-song-xay-dung-trinh-bien-dich-c-bang-rust",
    "chuyen-doi-api-loi-tu-python-sang-rust-voi-ai-agent-shadowing",
    "tai-thiet-ke-quan-ly-ma-nguon-source-control-thoi-ai-agent",
    "anthropic-ra-mat-ngon-ngu-lap-trinh-rattle-rust-co-chet-khong",
)
LINKED_SKILLS = {
    "ai-agents-architect",
    "webapp-testing",
    "claude-awesome-video-creation",
    "store-screenshots",
    "content-strategy",
    "copywriting",
    "seo",
    "seo-geo",
    "seo-competitor-pages",
    "seo-aeo-landing-page-writer",
    "code-review",
    "systematic-debugging",
    "n8n-self-hosting",
    "research-explainer",
    "manim-composer",
    "manimce-best-practices",
    "pdf",
    "docx",
    "ui-ux-pro-max",
    "gcloud",
    "headless",
    "motion-prompt",
    "socratic-tutor",
    "stack-diagram",
    "animated-motion-diagram",
    "watch",
    "skillevaluator",
    "video-shotcraft",
    "prompt-engineering",
    "generate-design",
}
VOID_ELEMENTS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
JPEG_SOF_MARKERS = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}


def _image_dimensions(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    if len(data) >= 24 and data[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", data[16:24])
    if len(data) >= 4 and data[:2] == b"\xff\xd8":
        pos = 2
        while pos + 4 <= len(data):
            if data[pos] != 0xFF:
                pos += 1
                continue
            while pos < len(data) and data[pos] == 0xFF:
                pos += 1
            if pos >= len(data):
                break
            marker = data[pos]
            pos += 1
            if marker in (0xD8, 0xD9) or (0xD0 <= marker <= 0xD7):
                continue
            if pos + 2 > len(data):
                break
            seg_len = struct.unpack(">H", data[pos : pos + 2])[0]
            if seg_len < 2 or pos + seg_len > len(data):
                break
            if marker in JPEG_SOF_MARKERS and seg_len >= 7:
                height, width = struct.unpack(">HH", data[pos + 3 : pos + 7])
                return width, height
            pos += seg_len
    raise AssertionError(f"Unsupported or unreadable image dimensions: {path}")


class GuideHTML(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.nodes = []
        self.metadata = {}
        self.rss_links = []
        self.ids = []
        self.stack = []
        self.class_stack = []
        self.text = {"vi": [], "en": []}
        self.title = []
        self.h1_count = 0
        self.h1_text = []
        self.unlinked_mentions = []
        self.structured = []
        self.json_parts = None
        self.examples = {}
        self.example_languages = {}
        self.example_id = None
        self.byline_texts = []
        self.byline_times = []
        self._current_time = None
        self.prose_covers = []
        self._current_cover = None
        self._seen_h2_in_prose = False
        self.feed(source)

    def _in_byline(self):
        return any(t == "p" and "guide-byline" in c for (t, _), c in zip(self.stack, self.class_stack))

    def _in_prose(self):
        return any(t == "article" and "guide-prose" in c for (t, _), c in zip(self.stack, self.class_stack))

    def _in_cover(self):
        return any(t == "figure" and "guide-cover" in c for (t, _), c in zip(self.stack, self.class_stack))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = set(attrs.get("class", "").split())
        self.nodes.append((tag, attrs))
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "meta":
            self.metadata[attrs.get("name", attrs.get("property"))] = attrs.get("content", "")
        if tag == "link" and attrs.get("rel") == "alternate" and attrs.get("type") == "application/rss+xml":
            self.rss_links.append(attrs)
        if tag == "h1":
            self.h1_count += 1
        if tag == "h2" and self._in_prose():
            self._seen_h2_in_prose = True
        if tag == "figure" and "guide-cover" in classes and self._in_prose():
            lang = attrs.get("data-language", self.stack[-1][1] if self.stack else None)
            self._current_cover = {
                "figure_attrs": attrs,
                "before_h2": not self._seen_h2_in_prose,
                "language": lang,
                "images": [],
            }
            self.prose_covers.append(self._current_cover)
        if tag == "img" and self._in_prose() and self._in_cover() and self._current_cover is not None:
            lang = attrs.get("data-language", self.stack[-1][1] if self.stack else None)
            self._current_cover["images"].append((attrs, lang))
        if tag == "time" and self._in_byline():
            lang = attrs.get("data-language", self.stack[-1][1] if self.stack else None)
            self._current_time = {
                "datetime": attrs.get("datetime", ""),
                "text": [],
                "language": lang,
            }
            self.byline_times.append(self._current_time)
        if tag == "script" and attrs.get("type") == "application/ld+json":
            self.json_parts = []
        if tag == "code" and attrs.get("id") in (
            "debug-before", "debug-after", "skill-architecture-example", "cost-accounting-example",
        ):
            self.example_id = attrs["id"]
            self.examples[self.example_id] = []
            self.example_languages[self.example_id] = attrs.get(
                "data-language", self.stack[-1][1] if self.stack else None,
            )
        if tag not in VOID_ELEMENTS:
            language = attrs.get("data-language", self.stack[-1][1] if self.stack else None)
            self.stack.append((tag, language))
            self.class_stack.append(classes)

    def handle_data(self, value):
        if self.example_id is not None:
            self.examples[self.example_id].append(value)
        if self._in_byline():
            self.byline_texts.append(value)
        if self._current_time is not None:
            self._current_time["text"].append(value)
        tags = [tag for tag, _ in self.stack]
        if not {"a", "script", "style", "pre", "title"}.intersection(tags):
            self.unlinked_mentions.extend(skill for skill in LINKED_SKILLS
                                          if re.search(r"(?<![\w/-])" + re.escape(skill) + r"(?![\w/-])", value))
        if self.json_parts is not None:
            self.json_parts.append(value)
        if "title" in tags:
            self.title.append(value)
        if "h1" in tags:
            self.h1_text.append(value)
        if self.stack and "script" not in tags and "style" not in tags:
            language = self.stack[-1][1]
            if language in self.text:
                self.text[language].append(value)

    def handle_endtag(self, tag):
        if tag == "code":
            self.example_id = None
        if tag == "time":
            self._current_time = None
        if tag == "script" and self.json_parts is not None:
            self.structured.append(json.loads("".join(self.json_parts)))
            self.json_parts = None
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index][0] == tag:
                del self.stack[index:]
                del self.class_stack[index:]
                break
        if tag == "figure" and self._current_cover is not None and not self._in_cover():
            self._current_cover = None


class BlogPagesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = [(DOCS / "blog/index.html", "blog/", False)]
        cls.pages.extend((DOCS / "blog" / slug / "index.html", f"blog/{slug}/", True) for slug in SLUGS)
        cls.catalog_ids = {skill["id"] for skill in json.loads((DOCS / "skills.min.json").read_text())}

    def test_index_links_to_each_article_once_as_a_heading(self):
        document = GuideHTML((DOCS / "blog/index.html").read_text())
        # Each article has a title link and a separate "Read guide" link.
        routes = [
            urlsplit(attrs["href"]).path.strip("./")
            for tag, attrs in document.nodes
            if tag == "a" and "data-guide-link" in attrs
        ]
        self.assertEqual(set(routes), set(SLUGS))
        for slug in SLUGS:
            self.assertEqual(routes.count(slug), 2, slug)

    def test_landing_page_gallery_matches_the_demo_picker(self):
        article = GuideHTML((DOCS / "blog/36-mau-landing-page-nextjs-shadcn-ui/index.html").read_text())
        viewer = GuideHTML((DOCS / "demos/landing-pages/index.html").read_text())
        cards = [a["id"].removeprefix("sample-") for tag, a in article.nodes
                 if tag == "section" and "data-group" in a]
        options = [a for tag, a in viewer.nodes if tag == "option" and "data-live" in a]
        self.assertEqual(len(set(cards)), 36)
        self.assertEqual([a["value"] for a in options], cards)
        links = {a.get("href") for tag, a in article.nodes if tag == "a"}
        for option in options:
            name = option["value"]
            group = "community" if name in {"lull", "inkling"} else "landing-pages"
            self.assertEqual(option["data-live"], f"./sites/{name}/")
            self.assertTrue((DOCS / "demos/landing-pages/sites" / name / "index.html").is_file(), name)
            self.assertTrue((ROOT / group / name / "package.json").is_file(), f"{group}/{name}")
            for lang in ("vi", "en"):
                self.assertIn(f"../../demos/landing-pages/?ui={lang}#{name}", links)

    def test_debugging_example_fails_before_and_passes_after_the_fix(self):
        document = GuideHTML((DOCS / "blog/debug-voi-ai-agent/index.html").read_text())
        before = "".join(document.examples["debug-before"])
        after = "".join(document.examples["debug-after"])
        with self.assertRaises(AssertionError):
            exec(compile(before, "blog-debug-before", "exec"), {})
        exec(compile(after, "blog-debug-after", "exec"), {})

    def test_intro_codex_examples_use_current_discovery_for_the_whole_install_lifecycle(self):
        document = GuideHTML((DOCS / "blog/agent-skills-la-gi/index.html").read_text())
        for language in ("vi", "en"):
            commands = [shlex.split(line.strip()) for line in "\n".join(document.text[language]).splitlines()
                        if line.strip().startswith(("./vas install ", "./vas status ", "./vas uninstall "))]
            with self.subTest(language=language):
                self.assertEqual([command[1] for command in commands], ["install", "status", "uninstall"])
                for command in commands:
                    self.assertEqual(command[command.index("--target") + 1], "workspace")
                    self.assertTrue(command[command.index("--dest") + 1].endswith("/.agents/skills"))

    def test_architecture_article_has_navigable_sections_without_draft_artifacts(self):
        source = (DOCS / "blog/kien-truc-agentic-ai-agent-skills/index.html").read_text()
        document = GuideHTML(source)
        headings = {attrs.get("id") for tag, attrs in document.nodes if tag == "h2"}
        fragments = {attrs.get("href") for tag, attrs in document.nodes if tag == "a"}
        for anchor in ("architecture", "boundaries", "disclosure", "cost", "controls", "practice"):
            with self.subTest(anchor=anchor):
                self.assertIn(anchor, headings)
                self.assertIn("#" + anchor, fragments)
        self.assertNotRegex(source, r"(?i)\[\s*cite\s*:|\[image\d+\]|data:image/")

    def test_architecture_examples_are_shared_text_and_skill_metadata_is_well_formed(self):
        document = GuideHTML((DOCS / "blog/kien-truc-agentic-ai-agent-skills/index.html").read_text())
        for example_id in ("skill-architecture-example", "cost-accounting-example"):
            with self.subTest(example=example_id):
                self.assertTrue("".join(document.examples[example_id]).strip())
                self.assertIsNone(document.example_languages[example_id], "Examples must remain available in both languages")
        skill = "".join(document.examples["skill-architecture-example"]).strip()
        frontmatter = re.fullmatch(r"---\n(.*?)\n---\n(.+)", skill, re.DOTALL)
        self.assertIsNotNone(frontmatter, "The illustrative SKILL.md needs frontmatter and a Markdown body")
        fields = dict(line.split(":", 1) for line in frontmatter[1].splitlines() if ":" in line)
        name = fields.get("name", "").strip().strip("\"'")
        description = fields.get("description", "").strip().strip("\"'")
        self.assertRegex(name, r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
        self.assertLessEqual(len(name), 64)
        self.assertTrue(description)
        self.assertLessEqual(len(description), 1024)

    def test_static_pages_have_unique_titles_and_canonical_metadata(self):
        titles = set()
        for page, route, article in self.pages:
            with self.subTest(page=route):
                document = GuideHTML(page.read_text())
                canonical = PRIMARY + route
                self.assertEqual(document.h1_count, 1)
                self.assertTrue("".join(document.h1_text).strip())
                title = "".join(document.title).strip()
                self.assertTrue(title)
                self.assertNotIn(title, titles)
                titles.add(title)
                self.assertEqual([attrs["href"] for tag, attrs in document.nodes if tag == "link" and attrs.get("rel") == "canonical"], [canonical])
                self.assertTrue(document.metadata["description"].strip())
                self.assertEqual(document.metadata["og:url"], canonical)
                self.assertEqual(document.metadata["og:type"], "article" if article else "website")
                for key in ("og:title", "og:description", "twitter:title", "twitter:description"):
                    self.assertTrue(document.metadata[key].strip(), key)
                self.assertEqual(document.metadata["twitter:card"], "summary_large_image")
                self.assertEqual(document.metadata["og:image"], document.metadata["twitter:image"])
                self.assertTrue(document.metadata["og:image"].startswith(PRIMARY))

    def test_articles_have_valid_blogposting_schema(self):
        count = 0
        for page, route, article in self.pages:
            document = GuideHTML(page.read_text())
            with self.subTest(page=route):
                self.assertEqual(len(document.structured), 1)
                schema = document.structured[0]
                self.assertEqual(schema["@context"], "https://schema.org")
                self.assertEqual(schema["url"], PRIMARY + route)
                self.assertEqual(schema["@type"], "BlogPosting" if article else "CollectionPage")
                if article:
                    count += 1
                    self.assertEqual(schema["mainEntityOfPage"], PRIMARY + route)
                    self.assertTrue(schema["headline"].strip())
                    self.assertTrue(schema["author"]["name"].strip())
                    self.assertTrue(schema["publisher"]["name"].strip())
                    self.assertRegex(str(schema.get("datePublished", "")), r"^\d{4}-\d{2}-\d{2}$")
                    self.assertRegex(str(schema.get("dateModified", "")), r"^\d{4}-\d{2}-\d{2}$")
                    self.assertEqual(schema["author"].get("@type"), "Person")
                    self.assertEqual(schema["author"].get("name"), "Huy Tran")
                    self.assertEqual(
                        schema["author"].get("url"),
                        PRIMARY + "blog/gioi-thieu-du-an-vas-va-tac-gia-huy-tran/",
                    )
                    self.assertEqual(schema.get("image"), document.metadata.get("og:image"))
        self.assertEqual(count, len(SLUGS))

    def test_pages_declare_discover_robots_and_rss_autodiscovery(self):
        for page, route, _ in self.pages:
            document = GuideHTML(page.read_text())
            with self.subTest(page=route):
                self.assertEqual(
                    document.metadata.get("robots"),
                    "index, follow, max-image-preview:large",
                )
                rss_hrefs = [link.get("href") for link in document.rss_links]
                self.assertEqual(
                    rss_hrefs,
                    [PRIMARY + "feed.xml", PRIMARY + "en/feed.xml"],
                )

    def test_articles_have_eeat_byline_with_time_and_huy_tran(self):
        for page, route, article in self.pages:
            if not article:
                continue
            document = GuideHTML(page.read_text())
            schema = document.structured[0]
            expected_date = schema["dateModified"]
            with self.subTest(page=route):
                self.assertIn("Huy Tran", "".join(document.byline_texts))
                visible_times = [
                    t for t in document.byline_times
                    if t["language"] is None and t["datetime"] == expected_date
                ]
                self.assertTrue(visible_times, "Missing visible <time> matching dateModified in .guide-byline")
                self.assertEqual("".join(visible_times[0]["text"]).strip(), expected_date)

    def test_articles_embed_16_9_cover_images_matching_metadata(self):
        for page, route, article in self.pages:
            if not article:
                continue
            document = GuideHTML(page.read_text())
            schema = document.structured[0]
            with self.subTest(page=route):
                self.assertTrue(document.prose_covers, "Missing <figure class='guide-cover'> inside <article class='guide-prose'>")
                cover = document.prose_covers[0]
                self.assertTrue(cover["before_h2"], "Cover image must appear near the top of <article class='guide-prose'>")
                self.assertIsNone(cover["language"], "Cover figure must be visible in both VI and EN")
                self.assertEqual(len(cover["images"]), 1)
                img_attrs, img_lang = cover["images"][0]
                self.assertIsNone(img_lang)
                self.assertTrue(img_attrs.get("alt", "").strip(), "Cover <img> must have non-empty alt text")
                w_attr = int(img_attrs["width"])
                h_attr = int(img_attrs["height"])
                self.assertGreaterEqual(w_attr, 1200)
                self.assertGreaterEqual(h_attr, 675)
                self.assertLess(abs((w_attr / h_attr) - (16 / 9)), 0.02)
                src = img_attrs["src"]
                url = urlsplit(src)
                self.assertFalse(url.scheme)
                target = (page.parent / unquote(url.path)).resolve()
                self.assertTrue(target.is_relative_to((DOCS / "assets").resolve()), src)
                self.assertTrue(target.is_file(), f"Missing cover image file: {target}")
                nat_w, nat_h = _image_dimensions(target)
                self.assertGreaterEqual(nat_w, 1200)
                self.assertGreaterEqual(nat_h, 675)
                self.assertLess(abs((nat_w / nat_h) - (16 / 9)), 0.02)
                canonical_img = PRIMARY + target.relative_to(DOCS).as_posix()
                self.assertEqual(document.metadata.get("og:image"), canonical_img)
                self.assertEqual(document.metadata.get("twitter:image"), canonical_img)
                self.assertEqual(schema.get("image"), canonical_img)
                self.assertEqual(document.metadata.get("og:image:width"), "1200")
                self.assertEqual(document.metadata.get("og:image:height"), "675")

    def test_every_blog_page_has_a_native_return_and_linked_skill_mentions(self):
        for page, route, _ in self.pages:
            document = GuideHTML(page.read_text())
            with self.subTest(page=route):
                returns = [attrs for tag, attrs in document.nodes if tag == "a" and "data-library-return" in attrs]
                self.assertEqual(len(returns), 1)
                link = urlsplit(returns[0]["href"])
                self.assertEqual((page.parent / link.path).resolve(), DOCS.resolve())
                self.assertEqual(link.fragment, "catalog")
                self.assertEqual(document.unlinked_mentions, [])
                self.assertTrue(any(tag == "span" and attrs.get("data-catalog-count") == "vi"
                                    for tag, attrs in document.nodes))

    def test_native_catalog_links_use_real_skill_ids(self):
        for page, route, article in self.pages:
            document = GuideHTML(page.read_text())
            links = [attrs for tag, attrs in document.nodes if tag == "a" and "data-catalog-skill" in attrs]
            with self.subTest(page=route):
                if article:
                    self.assertTrue(links, "Every article must offer a native link to its relevant skill")
                for attrs in links:
                    skill_id = attrs["data-catalog-skill"]
                    self.assertIn(skill_id, self.catalog_ids)
                    url = urlsplit(attrs["href"])
                    self.assertFalse(url.scheme)
                    self.assertEqual((page.parent / unquote(url.path)).resolve(), DOCS.resolve())
                    query = parse_qs(url.query)
                    self.assertEqual(query["skill"], [skill_id])
                    self.assertIn(query["lang"][0], ("vi", "en"))
                    self.assertTrue(query["agent"][0])

    def test_local_routes_assets_and_ids_resolve(self):
        for page, route, _ in self.pages:
            document = GuideHTML(page.read_text())
            with self.subTest(page=route):
                self.assertEqual(len(document.ids), len(set(document.ids)), "Duplicate IDs break fragment navigation")
                for tag, attrs in document.nodes:
                    for name in ("href", "src"):
                        if name not in attrs:
                            continue
                        raw = attrs[name]
                        url = urlsplit(raw)
                        if url.scheme or url.netloc:
                            self.assertIn(url.scheme, ("https", "http"), raw)
                            continue
                        target = (page.parent / unquote(url.path)).resolve() if url.path else page.resolve()
                        self.assertTrue(target.is_relative_to(DOCS.resolve()), f"Route escapes published docs: {raw}")
                        self.assertTrue(target.exists(), f"Missing {tag} {name}: {raw}")
                        if target.is_dir():
                            self.assertTrue((target / "index.html").is_file(), f"Missing index page: {raw}")
                        if url.fragment and target == page.resolve():
                            self.assertIn(unquote(url.fragment), document.ids, raw)

    def test_vietnamese_content_is_static_and_english_reading_is_available(self):
        for page, route, article in self.pages:
            document = GuideHTML(page.read_text())
            with self.subTest(page=route):
                root = next(attrs for tag, attrs in document.nodes if tag == "html")
                self.assertEqual(root["lang"], "vi")
                minimum = 150 if article else 50
                for language in ("vi", "en"):
                    self.assertGreater(len(" ".join(document.text[language]).split()), minimum, language)
                self.assertTrue(any(tag == "button" and attrs.get("id") == "blog-language" for tag, attrs in document.nodes))
                self.assertTrue(any(tag == "a" and attrs.get("href") == "#guide-main" for tag, attrs in document.nodes))


if __name__ == "__main__":
    unittest.main()
