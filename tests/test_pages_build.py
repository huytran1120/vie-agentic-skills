import contextlib
from email.utils import parsedate_to_datetime
import functools
import io
from hashlib import sha256
from html import escape
from html.parser import HTMLParser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import xml.etree.ElementTree as ET
from unittest.mock import patch
from urllib.parse import quote, urlparse
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parents[1]
REVISION = "a" * 40
SPEC = importlib.util.spec_from_file_location("build_pages", ROOT / "scripts/build_pages.py")
PAGES = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PAGES)


class PagesBuildTests(unittest.TestCase):
    def test_web_analytics_covers_homepage_and_every_blog_page_only_on_vercel(self):
        with tempfile.TemporaryDirectory(prefix="vie-analytics-build-") as temp:
            root = Path(temp)
            self.fixture(root)
            routes = ("blog/index.html", "blog/example/index.html", "blog/new-article/index.html")
            for route in routes:
                page = root / "docs" / route
                page.parent.mkdir(parents=True, exist_ok=True)
                page.write_text('<html><head><title>Guide</title></head><body><h1>Guide</h1></body></html>')
            originals = {name: (root / "docs" / name).read_bytes() for name in ("index.html", *routes)}
            with patch.dict(os.environ, {"VERCEL": "0"}):
                output = PAGES.build(root, revision=REVISION)
                for route in originals:
                    self.assertNotIn('id="vas-web-analytics"', (output / route).read_text())
            with patch.dict(os.environ, {"VERCEL": "1", "VERCEL_OBSERVABILITY_CLIENT_CONFIG": "{}"}):
                for _ in range(2):
                    output = PAGES.build(root, revision=REVISION)
                    for route in originals:
                        content = (output / route).read_text()
                        self.assertEqual(content.count('id="vas-web-analytics"'), 1, route)
                        self.assertEqual(content.count('id="vas-analytics-bootstrap"'), 1, route)
                        self.assertIn('defer src="/_vercel/insights/script.js"', content)
                        self.assertLess(content.index('id="vas-analytics-bootstrap"'), content.index('id="vas-web-analytics"'))
                        self.assertLess(content.index('id="vas-web-analytics"'), content.index('</head>'))
                        version = sha256((root / "docs/analytics.js").read_bytes()).hexdigest()[:12]
                        self.assertIn(f'src="/analytics.js?v={version}"', content)
            for route, content in originals.items():
                self.assertEqual((root / "docs" / route).read_bytes(), content)

    def test_web_analytics_uses_vercel_dynamic_routes_and_rejects_invalid_configuration(self):
        with tempfile.TemporaryDirectory(prefix="vie-analytics-routes-") as temp:
            root = Path(temp)
            self.fixture(root)
            dynamic = {"analytics": {"scriptSrc": "/project-intake/script.js",
                                     "viewEndpoint": "/project-intake/view",
                                     "eventEndpoint": "/project-intake/event",
                                     "sessionEndpoint": "/project-intake/session"}}
            with patch.dict(os.environ, {"VERCEL": "1", "VERCEL_OBSERVABILITY_CLIENT_CONFIG": json.dumps(dynamic)}):
                html = (PAGES.build(root, revision=REVISION) / "index.html").read_text()
                self.assertIn('src="/project-intake/script.js"', html)
                for name in ("view", "event", "session"):
                    self.assertIn(f'data-{name}-endpoint="/project-intake/{name}"', html)
                for config in ([], {"analytics": None}, {"analytics": {"scriptSrc": "//outside.invalid/script.js"}},
                               {"analytics": {"scriptSrc": 'javascript:alert(1)'}},
                               {"analytics": {"scriptSrc": 'https://user:secret@example.invalid/script.js'}},
                               {"analytics": {"viewEndpoint": '/bad" onload="bad'}}):
                    with patch.dict(os.environ, {"VERCEL_OBSERVABILITY_CLIENT_CONFIG": json.dumps(config)}):
                        with self.assertRaises(ValueError):
                            PAGES.build(root, revision=REVISION)

    def test_web_analytics_matches_sdk_path_absolute_url_and_optional_value_handling(self):
        with tempfile.TemporaryDirectory(prefix="vie-analytics-config-") as temp:
            root = Path(temp)
            self.fixture(root)
            for script, view, expected_script, expected_view in (
                ("project-intake/script.js", "project-intake/view", "/project-intake/script.js", "/project-intake/view"),
                ("https://va.vercel-scripts.com/v1/script.js", "https://vitals.vercel-insights.com/v1/view",
                 "https://va.vercel-scripts.com/v1/script.js", "https://vitals.vercel-insights.com/v1/view"),
                (None, None, "/_vercel/insights/script.js", None),
                ("", "", "/_vercel/insights/script.js", None),
                ("/intake/script.js?version=2&scope=web", "/intake/view?scope=web",
                 "/intake/script.js?version=2&amp;scope=web", "/intake/view?scope=web"),
            ):
                config = {"analytics": {"scriptSrc": script, "viewEndpoint": view,
                                         "eventEndpoint": None, "sessionEndpoint": ""}}
                with patch.dict(os.environ, {"VERCEL": "1", "VERCEL_OBSERVABILITY_CLIENT_CONFIG": json.dumps(config)}):
                    html = (PAGES.build(root, revision=REVISION) / "index.html").read_text()
                    self.assertIn(f'src="{expected_script}"', html)
                    if expected_view:
                        self.assertIn(f'data-view-endpoint="{expected_view}"', html)
                    else:
                        self.assertNotIn('data-view-endpoint=', html)
                    self.assertNotIn('data-event-endpoint=', html)
                    self.assertNotIn('data-session-endpoint=', html)

    def test_web_analytics_rejects_duplicate_injection_and_missing_head(self):
        with self.assertRaisesRegex(ValueError, "once"):
            PAGES.inject_web_analytics('<head><script id="vas-web-analytics"></script></head>', "<script></script>")
        with self.assertRaisesRegex(ValueError, "closing head"):
            PAGES.inject_web_analytics("<html></html>", "<script></script>")

    def test_static_guides_keep_routes_and_refresh_shared_asset_versions(self):
        with tempfile.TemporaryDirectory(prefix="vie-guide-build-") as temp:
            root = Path(temp)
            self.fixture(root)
            guide = root / "docs/blog/example/index.html"
            guide.parent.mkdir(parents=True)
            (root / "docs/blog/blog.css").write_text(".guide { color: inherit; }")
            cover = root / "docs/assets/demos/example.png"
            cover.parent.mkdir(parents=True, exist_ok=True)
            cover.write_bytes(b"\x89PNG\r\n\x1a\ninitial-cover")
            guide.write_text('<link href="../../catalog.css"><link href="../blog.css">'
                             '<img src="../../assets/demos/example.png" alt="Demo">'
                             '<script src="https://example.invalid/external.js"></script>'
                             '<a href="../../?skill=example">Read skill</a>'
                             '<span data-catalog-count="vi">999</span>'
                             '<span data-catalog-count="en">999</span>')
            output = PAGES.build(root, revision=REVISION)
            first = (output / "blog/example/index.html").read_text()
            self.assertRegex(first, r'href="../../catalog.css\?v=[0-9a-f]{12}"')
            self.assertRegex(first, r'href="../blog.css\?v=[0-9a-f]{12}"')
            first_cover_v = sha256(cover.read_bytes()).hexdigest()[:12]
            self.assertIn(f'src="../../assets/demos/example.png?v={first_cover_v}"', first)
            self.assertIn('src="https://example.invalid/external.js"', first)
            self.assertIn('href="../../?skill=example"', first)
            self.assertIn('<span data-catalog-count="vi">2</span>', first)
            self.assertIn('<span data-catalog-count="en">2</span>', first)
            with (root / "docs/catalog.css").open("a") as shared:
                shared.write("body { line-height: 1.7; }")
            cover.write_bytes(b"\x89PNG\r\n\x1a\nupdated-cover")
            PAGES.build(root, revision=REVISION)
            second = (output / "blog/example/index.html").read_text()
            self.assertNotEqual(first, second)
            second_cover_v = sha256(cover.read_bytes()).hexdigest()[:12]
            self.assertNotEqual(first_cover_v, second_cover_v)
            self.assertIn(f'src="../../assets/demos/example.png?v={second_cover_v}"', second)

    def test_homepage_uses_the_catalog_total_for_hero_loading_and_footer(self):
        with tempfile.TemporaryDirectory(prefix="vie-catalog-count-") as temp:
            root = Path(temp)
            self.fixture(root)
            template = (ROOT / "docs/index.html").read_text()
            (root / "docs/index.html").write_text(template)
            index_path = root / "skills_index.json"
            skills = json.loads(index_path.read_text())

            def assert_count():
                output = PAGES.build(root, revision=REVISION)
                html = (output / "index.html").read_text()
                count = len(skills)
                marker = f'<span data-catalog-count="vi">{count}</span>'
                self.assertIn(f'data-catalog-total="{count}"', html)
                self.assertIn(f"Thư viện {marker} skill kỹ thuật", html)
                self.assertIn(f"Đang tải {marker} runbook", html)
                self.assertIn(f"Kho {marker} runbook", html)
                self.assertEqual((root / "docs/index.html").read_text(), template)

            assert_count()
            skill = root / "skills/third"
            skill.mkdir()
            (skill / "SKILL.md").write_text("Third skill")
            skills.append({"id": "third", "path": "skills/third"})
            index_path.write_text(json.dumps(skills))
            assert_count()

    def test_size_budget_boundaries_and_actionable_reports(self):
        with tempfile.TemporaryDirectory(prefix="vie-size-budget-") as temp:
            output = Path(temp)
            (output / "skills/example").mkdir(parents=True)
            payload = output / "skills/example/data.bin"
            budget = {"warning_bytes": 100, "max_bytes": 200}
            for size in (99, 100, 200):
                payload.write_bytes(b"x" * size)
                log = io.StringIO()
                with contextlib.redirect_stdout(log), patch.dict(os.environ, {"GITHUB_ACTIONS": "true"}):
                    self.assertEqual(PAGES.enforce_size_budget(output, budget), size)
                self.assertEqual("::warning::" in log.getvalue(), size >= 100)
            payload.write_bytes(b"x" * 201)
            with self.assertRaisesRegex(ValueError, "exceeded by 1 bytes") as error:
                PAGES.enforce_size_budget(output, budget)
            self.assertIn("skills/example: 201 bytes", str(error.exception))

    def test_size_budget_counts_nested_assets_root_files_and_manifests(self):
        with tempfile.TemporaryDirectory(prefix="vie-size-budget-") as temp:
            output = Path(temp)
            for name, size in (("index.html", 10), ("assets/demo.png", 20),
                               ("skills/editonny/engine/data.bin", 40),
                               ("install-manifests/collection/skill.json", 30)):
                path = output / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b"x" * size)
            log = io.StringIO()
            with contextlib.redirect_stdout(log):
                total = PAGES.enforce_size_budget(output, {"warning_bytes": 200, "max_bytes": 300}, report=True)
            self.assertEqual(total, 100)
            self.assertIn("skills/editonny: 40 bytes", log.getvalue())
            self.assertIn("install-manifests: 30 bytes", log.getvalue())
            self.assertIn("assets: 20 bytes", log.getvalue())
            self.assertIn("(root files): 10 bytes", log.getvalue())

    def test_vercel_size_budget_is_required_and_validates_integer_order(self):
        with tempfile.TemporaryDirectory(prefix="vie-size-config-") as temp:
            root = Path(temp)
            self.fixture(root)
            PAGES.build(root, revision=REVISION)
            config = root / "vercel-budget.json"
            valid = json.loads(config.read_text())
            for budget in ([], {}, {**valid, "max_bytes": -1},
                           {**valid, "warning_bytes": True},
                           {**valid, "max_bytes": "900000000"},
                           {**valid, "warning_bytes": valid["max_bytes"]},
                           {**valid, "warning_bytes": 0}):
                config.write_text(json.dumps(budget))
                with self.assertRaisesRegex(ValueError, r"Invalid vercel-budget\.json.*0 < warning_bytes < max_bytes"):
                    PAGES.build(root, revision=REVISION)
                self.assertTrue((root / "_site/index.html").is_file())
            config.unlink()
            with self.assertRaises(FileNotFoundError):
                PAGES.build(root, revision=REVISION)

    def test_vercel_budget_above_one_gb_does_not_relax_github_pages_limit(self):
        with tempfile.TemporaryDirectory(prefix="vie-host-budgets-") as temp:
            root = Path(temp)
            self.fixture(root)
            vercel = {"warning_bytes": 1_000_000_000, "max_bytes": 1_500_000_000}
            (root / "vercel-budget.json").write_text(json.dumps(vercel))
            self.assertEqual(PAGES.load_size_budget(root), vercel)
            # A small Pages-only budget must not accidentally constrain the full Vercel build.
            (root / "pages-budget.json").write_text(json.dumps({"warning_bytes": 500, "max_bytes": 1000}))
            output = PAGES.build(root, revision=REVISION)
            self.assertTrue((output / "install-manifests/youtube-agent-skill/yt-chapters.json").is_file())
            self.assertGreater(sum(path.stat().st_size for path in output.rglob("*") if path.is_file()), 1000)
            self.assertEqual(PAGES.load_size_budget(root, target="pages")["max_bytes"], 1000)
            for maximum in (1_000_000_000, 1_500_000_000):
                (root / "pages-budget.json").write_text(json.dumps({"warning_bytes": 500, "max_bytes": maximum}))
                with self.assertRaisesRegex(ValueError, r"Invalid pages-budget\.json.*1,000,000,000"):
                    PAGES.load_size_budget(root, target="pages")

    def test_build_enforces_budget_after_writing_the_complete_artifact(self):
        with tempfile.TemporaryDirectory(prefix="vie-size-build-") as temp:
            root = Path(temp)
            self.fixture(root)
            (root / "vercel-budget.json").write_text(json.dumps({"warning_bytes": 500, "max_bytes": 1000}))
            with self.assertRaisesRegex(ValueError, "Vercel size budget exceeded"):
                PAGES.build(root, revision=REVISION)
            self.assertTrue((root / "_site/install-manifests/youtube-agent-skill/yt-chapters.json").is_file())

    def test_build_command_exits_nonzero_when_over_budget(self):
        with tempfile.TemporaryDirectory(prefix="vie-size-command-") as temp:
            root = Path(temp)
            self.fixture(root)
            (root / "vercel-budget.json").write_text(json.dumps({"warning_bytes": 500, "max_bytes": 1000}))
            (root / "scripts").mkdir()
            shutil.copytree(ROOT / "scripts/site_builder", root / "scripts/site_builder")
            (root / "vas_core").mkdir()
            shutil.copy2(ROOT / "vas_core/trust.py", root / "vas_core/trust.py")
            shutil.copy2(ROOT / "scripts/build_pages.py", root / "scripts/build_pages.py")
            for command in (
                ["git", "-c", "init.defaultBranch=main", "init", "-q"],
                ["git", "add", "."],
                ["git", "-c", "user.name=VAS Fixture", "-c", "user.email=fixture@example.invalid",
                 "-c", "commit.gpgsign=false", "commit", "-qm", "Size budget fixture"],
            ):
                subprocess.run(command, cwd=root, check=True, capture_output=True)
            result = subprocess.run([sys.executable, "-B", "scripts/build_pages.py"],
                                    cwd=root, text=True, capture_output=True)
            self.assertEqual(result.returncode, 1)
            self.assertIn("Vercel size budget exceeded", result.stderr)
            self.assertIn("Largest directories:", result.stderr)
            self.assertNotIn("Vercel artifact:", result.stdout)

    def test_social_preview_has_complete_metadata_and_an_uploadable_png(self):
        class MetadataParser(HTMLParser):
            def __init__(self):
                super().__init__()
                self.metadata = {}
                self.links = []
                self.structured = []
                self.json_parts = None

            def handle_starttag(self, tag, attrs):
                attrs = dict(attrs)
                if tag == "meta":
                    key = attrs.get("property", attrs.get("name"))
                    self.metadata[key] = attrs.get("content")
                elif tag == "link":
                    self.links.append(attrs)
                elif tag == "script" and attrs.get("type") == "application/ld+json":
                    self.json_parts = []

            def handle_data(self, data):
                if self.json_parts is not None:
                    self.json_parts.append(data)

            def handle_endtag(self, tag):
                if tag == "script" and self.json_parts is not None:
                    self.structured.append(json.loads("".join(self.json_parts)))
                    self.json_parts = None

        parser = MetadataParser()
        parser.feed((ROOT / "docs/index.html").read_text())
        metadata = parser.metadata
        image = urlparse(metadata["og:image"])
        self.assertEqual(image.scheme, "https")
        self.assertEqual(image.netloc, "vie-agentic-skills.vercel.app")
        self.assertEqual(image.path, "/assets/social-preview.png")
        primary = "https://vie-agentic-skills.vercel.app/"
        self.assertEqual([link["href"] for link in parser.links if link.get("rel") == "canonical"], [primary])
        self.assertEqual(metadata["og:url"], primary)
        self.assertTrue(all(link["href"].startswith(primary) for link in parser.links if link.get("hreflang")))
        websites = [entry for document in parser.structured for entry in document.get("@graph", []) if entry.get("@type") == "WebSite"]
        self.assertEqual([entry["url"] for entry in websites], [primary])
        self.assertIn("Sitemap: " + primary + "sitemap.xml", (ROOT / "docs/robots.txt").read_text())
        sitemap = ET.parse(ROOT / "docs/sitemap.xml")
        locations = [node.text for node in sitemap.findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
        tracked = subprocess.run(
            ["git", "ls-files", "-z", "--", "docs/blog"], cwd=ROOT,
            capture_output=True, text=True, check=True,
        ).stdout.split("\0")
        blog_routes = {
            Path(name).parent.relative_to("docs").as_posix() + "/"
            for name in tracked if name and Path(name).name == "index.html"
        }
        self.assertEqual(set(locations), {primary, *(primary + route for route in blog_routes)})
        self.assertEqual(len(locations), len(set(locations)), "Duplicate sitemap routes")
        self.assertEqual(metadata["og:image:secure_url"], metadata["og:image"])
        self.assertEqual(metadata["twitter:image"], metadata["og:image"])
        self.assertEqual(metadata["og:image:type"], "image/png")
        self.assertEqual(metadata["twitter:card"], "summary_large_image")
        self.assertEqual(metadata["twitter:title"], metadata["og:title"])
        self.assertEqual(metadata["twitter:description"], metadata["og:description"])
        self.assertEqual(metadata["twitter:image:alt"], metadata["og:image:alt"])
        for key in ("og:title", "og:description", "og:image:alt"):
            self.assertTrue(metadata[key])
        self.assertLessEqual(len(metadata["og:title"]), 60)
        self.assertLessEqual(len(metadata["og:description"]), 160)
        data = (ROOT / "docs/assets/social-preview.png").read_bytes()
        self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
        self.assertEqual(struct.unpack(">II", data[16:24]), (1280, 640))
        self.assertEqual((metadata["og:image:width"], metadata["og:image:height"]),
                         ("1280", "640"))
        self.assertLess(len(data), 1024 * 1024)

    def fixture(self, root):
        for filename in ("pages-budget.json", "vercel-budget.json"):
            (root / filename).write_bytes((ROOT / filename).read_bytes())
        (root / "docs/assets").mkdir(parents=True)
        (root / "docs/index.html").write_text(
            '<html data-skill-base=".."><head><link rel="stylesheet" href="./catalog.css">'
            '<script src="./i18n.js" defer></script>'
            '<script src="./motion.js" defer></script><script src="catalog.js" defer></script>'
            '</head><body><a href="../README.md">Read</a></body></html>'
        )
        (root / "docs/catalog.css").write_text("body { margin: 0; }")
        (root / "docs/i18n.js").write_text("window.VASI18n = {};")
        (root / "docs/motion.js").write_text("window.motionReady = true;")
        (root / "docs/catalog.js").write_text("window.catalogReady = true;")
        (root / "docs/analytics.js").write_bytes((ROOT / "docs/analytics.js").read_bytes())
        (root / "docs/assets/test.svg").write_text("<svg/>")
        for name in ("README.md", "README_EN.md", "CATALOG.md", "LICENSE"):
            (root / name).write_text(name)
        skill = root / "skills/blender-skills/example"
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text("Example")
        (skill / "reference.md").write_text("Reference")
        youtube = root / "skills/youtube-agent-skill/yt-chapters"
        (youtube / "shared-tools").mkdir(parents=True)
        (youtube / "templates").mkdir()
        (youtube / "SKILL.md").write_text("YouTube chapters")
        (youtube / "LICENSE").write_text("MIT License")
        (youtube / "shared-tools/deadair.py").write_text("def load(path): return []")
        (youtube / "templates/voice.md").write_text("Voice template")
        (youtube / "shared-tools/deadair.py").chmod(0o755)
        (youtube / "templates/a (binary)'s.bin").write_bytes(bytes(range(256)))
        (root / "skills_index.json").write_text(json.dumps([
            {"id": "blender-skills/example", "path": "skills/blender-skills/example",
             "category": "blender", "license": "MIT"},
            {"id": "youtube-agent-skill/yt-chapters",
             "path": "skills/youtube-agent-skill/yt-chapters", "category": "content",
             "source_repo": "Jakeschincariol/youtube-agent-skill", "license": "MIT"},
        ]))

    def test_artifact_contains_runbooks_references_assets_and_correct_base(self):
        with tempfile.TemporaryDirectory(prefix="vie-pages-") as temp:
            root = Path(temp)
            self.fixture(root)
            output = PAGES.build(root, revision=REVISION)
            html = (output / "index.html").read_text()
            self.assertIn('data-skill-base="."', html)
            self.assertIn('href="./README.md"', html)
            self.assertIn('data-skill-base=".."', (root / "docs/index.html").read_text())
            for path in ("README.md", "README_EN.md", "CATALOG.md", "LICENSE",
                         "assets/test.svg", "skills/blender-skills/example/SKILL.md",
                         "skills/blender-skills/example/reference.md", ".nojekyll",
                         "skills/youtube-agent-skill/yt-chapters/SKILL.md",
                         "skills/youtube-agent-skill/yt-chapters/LICENSE",
                         "skills/youtube-agent-skill/yt-chapters/shared-tools/deadair.py",
                         "skills/youtube-agent-skill/yt-chapters/templates/voice.md"):
                self.assertTrue((output / path).is_file(), path)
            (output / "stale.txt").touch()
            PAGES.build(root, revision=REVISION)
            self.assertFalse((output / "stale.txt").exists())

    def test_asset_versions_change_only_when_their_content_changes(self):
        with tempfile.TemporaryDirectory(prefix="vie-pages-") as temp:
            root = Path(temp)
            self.fixture(root)
            output = PAGES.build(root, revision=REVISION)
            original = (output / "index.html").read_text()
            for name, prefix in (("catalog.css", "./"), ("i18n.js", "./"),
                                 ("motion.js", "./"), ("catalog.js", "")):
                version = sha256((root / "docs" / name).read_bytes()).hexdigest()[:12]
                self.assertIn(f'"{prefix}{name}?v={version}"', original)
                self.assertIn(f'"{prefix}{name}"', (root / "docs/index.html").read_text())
            PAGES.build(root, revision=REVISION)
            self.assertEqual(original, (output / "index.html").read_text())
            (root / "docs/catalog.css").write_text("body { margin: 1px; }")
            PAGES.build(root, revision=REVISION)
            updated = (output / "index.html").read_text()
            self.assertNotEqual(original, updated)
            script_version = sha256((root / "docs/motion.js").read_bytes()).hexdigest()[:12]
            self.assertIn(f'"./motion.js?v={script_version}"', updated)

    def test_symlinks_and_missing_marker_fail_without_removing_existing_artifact(self):
        with tempfile.TemporaryDirectory(prefix="vie-pages-") as temp:
            root = Path(temp)
            self.fixture(root)
            output = PAGES.build(root, revision=REVISION)
            link = root / "skills/linked"
            link.symlink_to(root / "README.md")
            with self.assertRaisesRegex(ValueError, "symlinks"):
                PAGES.build(root, revision=REVISION)
            self.assertTrue((output / "index.html").is_file())
            link.unlink()
            (root / "docs/index.html").write_text("<html/>")
            with self.assertRaisesRegex(ValueError, "skill-root"):
                PAGES.build(root, revision=REVISION)
            self.assertTrue((output / "index.html").is_file())

    def test_manifests_inventory_complete_files_and_immutable_encoded_urls(self):
        with tempfile.TemporaryDirectory(prefix="vie-manifest-") as temp:
            root = Path(temp)
            self.fixture(root)
            skill = root / "skills/youtube-agent-skill/yt-chapters"
            (skill / "__pycache__").mkdir()
            (skill / "__pycache__/cached.pyc").write_bytes(b"cache")
            (skill / ".DS_Store").touch()
            output = PAGES.build(root, revision=REVISION)
            manifest = json.loads((output / "install-manifests/youtube-agent-skill/yt-chapters.json").read_text())
            self.assertTrue(manifest["available"])
            self.assertEqual(manifest["revision"], REVISION)
            self.assertEqual(manifest["target_name"], "yt-chapters")
            self.assertEqual(manifest["provenance"]["license"], "MIT")
            self.assertEqual(manifest["receipt"]["key"], manifest["skill_id"])
            self.assertEqual(manifest["receipt"]["entry"]["mode"], "copy")
            files = {file["path"]: file for file in manifest["files"]}
            self.assertEqual(set(files), {"SKILL.md", "LICENSE", "shared-tools/deadair.py",
                                          "templates/voice.md", "templates/a (binary)'s.bin"})
            for name, file in files.items():
                data = (skill / name).read_bytes()
                self.assertEqual(file["bytes"], len(data))
                self.assertEqual(file["sha256"], sha256(data).hexdigest())
                self.assertIn(f"/{REVISION}/skills/youtube-agent-skill/yt-chapters/", file["url"])
                self.assertEqual((output / "skills/youtube-agent-skill/yt-chapters" / name).read_bytes(), data)
            self.assertIn("a%20%28binary%29%27s.bin", files["templates/a (binary)'s.bin"]["url"])
            self.assertTrue(files["shared-tools/deadair.py"]["executable"])
            self.assertFalse(files["templates/voice.md"]["executable"])

    def test_invalid_identity_and_source_paths_preserve_previous_artifact(self):
        with tempfile.TemporaryDirectory(prefix="vie-manifest-") as temp:
            root = Path(temp)
            self.fixture(root)
            output = PAGES.build(root, revision=REVISION)
            index = json.loads((root / "skills_index.json").read_text())
            for field in ("id", "path"):
                for bad in ("../outside", "/absolute", "skills/../outside", "a\\b", "a//b", "C:/outside", "a\nb"):
                    changed = [dict(index[0], **{field: bad})]
                    (root / "skills_index.json").write_text(json.dumps(changed))
                    with self.assertRaises((ValueError, KeyError)):
                        PAGES.build(root, revision=REVISION)
                    self.assertTrue((output / "index.html").is_file())
            (root / "skills_index.json").write_text(json.dumps([index[0], index[0]]))
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                PAGES.build(root, revision=REVISION)
            with self.assertRaisesRegex(ValueError, "commit SHA"):
                PAGES.build(root, revision="main")

    def test_local_unpublished_skills_never_advertise_nonexistent_snapshot_urls(self):
        with tempfile.TemporaryDirectory(prefix="vie-manifest-") as temp:
            root = Path(temp)
            self.fixture(root)
            commands = [
                ["git", "-c", "init.defaultBranch=main", "init", "-q"],
                ["git", "add", "skills", "skills_index.json"],
                ["git", "-c", "user.name=VAS Fixture", "-c", "user.email=fixture@example.invalid",
                 "-c", "commit.gpgsign=false", "commit", "-qm",
                 "Fixture\n\nCo-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>"],
            ]
            for command in commands:
                subprocess.run(command, cwd=root, check=True, capture_output=True)
            self.assertTrue(PAGES.installation_manifests(root)["blender-skills/example"]["available"])
            (root / "skills/blender-skills/example/new.txt").write_text("Not published")
            manifest = PAGES.installation_manifests(root)["blender-skills/example"]
            self.assertFalse(manifest["available"])
            self.assertEqual(manifest["unavailable_reason"], "unpublished_local_changes")
            self.assertTrue(all("url" not in file for file in manifest["files"]))

    def test_every_catalog_skill_has_a_complete_manifest_accepted_by_the_website(self):
        manifests = PAGES.installation_manifests(ROOT, revision=REVISION)
        index = json.loads((ROOT / "skills_index.json").read_text())
        self.assertEqual(set(manifests), {skill["id"] for skill in index})
        for skill in index:
            manifest = manifests[skill["id"]]
            directory = ROOT / skill["path"]
            expected = {
                path.relative_to(directory).as_posix() for path in directory.rglob("*")
                if path.is_file() and not PAGES.EXCLUDED.intersection(path.relative_to(directory).parts)
            }
            self.assertEqual({file["path"] for file in manifest["files"]}, expected, skill["id"])
        self.assertEqual(manifests["lookdev"]["target_name"], manifests["blender-skills/lookdev"]["target_name"])
        validation = subprocess.run(
            ["node", "-e",
             "const c=require('./docs/catalog.js'); let s='';"
             "process.stdin.on('data',d=>s+=d); process.stdin.on('end',()=>{"
             "for(const m of JSON.parse(s)) c.validateInstallManifest(m,{id:m.skill_id,path:m.source_path});"
             "});"],
            cwd=ROOT, input=json.dumps(list(manifests.values())), text=True, capture_output=True,
        )
        self.assertEqual(validation.returncode, 0, validation.stderr)

    def test_http_file_inventory_roundtrip_and_receipt_work_with_existing_cli(self):
        class QuietHandler(SimpleHTTPRequestHandler):
            def log_message(self, format, *args):
                pass

        with tempfile.TemporaryDirectory(prefix="vie-http-install-") as temp:
            root = Path(temp)
            self.fixture(root)
            output = PAGES.build(root, revision=REVISION)
            server = ThreadingHTTPServer(
                ("127.0.0.1", 0), functools.partial(QuietHandler, directory=str(output)),
            )
            worker = threading.Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                origin = f"http://127.0.0.1:{server.server_port}"
                with urlopen(origin + "/install-manifests/youtube-agent-skill/yt-chapters.json") as response:
                    manifest = json.load(response)
                project = root / "consumer-project"
                staging = project / "staging"

                def download_and_verify():
                    payloads = {}
                    for file in manifest["files"]:
                        source = urlparse(file["url"]).path.split(f"/{REVISION}/", 1)[1]
                        with urlopen(f"{origin}/{source}") as response:
                            data = response.read()
                        if len(data) != file["bytes"] or sha256(data).hexdigest() != file["sha256"]:
                            raise ValueError(f"File checksum mismatch: {file['path']}")
                        payloads[file["path"]] = data
                    for name, data in payloads.items():
                        destination = staging / name
                        destination.parent.mkdir(parents=True, exist_ok=True)
                        destination.write_bytes(data)
                    return payloads

                payloads = download_and_verify()
                destination = project / ".claude/skills"
                destination.mkdir(parents=True)
                shutil.move(str(staging), destination / manifest["target_name"])
                receipt = manifest["receipt"]
                entry = {**receipt["entry"], "installed_at": int(time.time())}
                ledger = {receipt["key"]: entry, "keep": {"target_name": "keep", "mode": "copy"}}
                ledger_path = destination / receipt["filename"]
                ledger_path.write_text(json.dumps(ledger))
                for name, data in payloads.items():
                    self.assertEqual((destination / "yt-chapters" / name).read_bytes(), data)
                # The manifest is a protocol for existing agent tools, not a new installer.
                (output / "skills/youtube-agent-skill/yt-chapters/SKILL.md").write_text("Corrupted response")
                with self.assertRaisesRegex(ValueError, "checksum"):
                    download_and_verify()
                self.assertFalse(staging.exists())
                self.assertEqual((destination / "yt-chapters/SKILL.md").read_bytes(), payloads["SKILL.md"])
                environment = {**os.environ, "HOME": str(project / "home")}
                for action in ("status", "uninstall"):
                    command = ["python3", "-B", str(ROOT / "vas.py"), action]
                    if action == "uninstall":
                        command.append(manifest["skill_id"])
                    command.extend(["--target", "claude", "--dest", str(destination)])
                    result = subprocess.run(command, env=environment, capture_output=True, text=True)
                    self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
                    self.assertIn("yt-chapters", result.stdout)
                self.assertFalse((destination / "yt-chapters").exists())
                self.assertEqual(json.loads(ledger_path.read_text()), {"keep": ledger["keep"]})
            finally:
                server.shutdown()
                server.server_close()
                worker.join(timeout=5)

    def test_seo_hubs_flagship_skills_llms_and_sitemap_are_generated_for_full_catalog(self):
        with patch.dict(os.environ, {"VERCEL": "1", "VERCEL_OBSERVABILITY_CLIENT_CONFIG": "{}"}):
            output = PAGES.build(ROOT, revision=REVISION)
        scans = json.loads((output / "api/trust.json").read_text())
        self.assertEqual(set(scans),set(json.loads((ROOT / "data/trust.json").read_text())["skills"]))
        for sid, (state, score) in scans.items():
            report = json.loads((output / f"api/trust/{sid}.json").read_text())
            self.assertEqual(report["status"], state)
            self.assertEqual(report.get("score"), score)
            if state == "stale":
                self.assertIsNone(score)
        for prefix in ("", "en/"):
            page = (output / prefix / "trust/index.html").read_text()
            self.assertEqual(page.count('class="trust-entry"'),len(scans))
            for path in ("packs/frontend-ui/", "remix/frontend/"):
                self.assertIn("trust/#skill-frontend-design", (output / prefix / path / "index.html").read_text())
        self.assertIn("trust/#skill-frontend-design", (output / "skill/frontend-design/index.html").read_text())
        checks = json.loads((output / "studio/checks.json").read_text())
        self.assertEqual({v["slug"] for v in checks.values()},set(PAGES.WORKFLOWS))
        self.assertTrue(all(len(v["criteria"])==4 for v in checks.values()))
        # Verify the published registry, reader and media split against the full catalog.
        registry = json.loads((output / "api/categories.json").read_text())
        expected = json.loads((ROOT / "skills_index.json").read_text())
        self.assertEqual(len(registry), len({r["category"] for r in expected}))
        ids = []
        for group in registry:
            rows = json.loads((output / group["url"].lstrip("/")).read_text())
            self.assertEqual(group["count"], len(rows))
            ids.extend(row["id"] for row in rows)
        self.assertCountEqual(ids, [row["id"] for row in expected])
        self.assertEqual(set(ids), set(json.loads((output / "api/revisions.json").read_text())))
        remote = json.loads((output / "media-links.json").read_text())
        self.assertTrue(remote)
        self.assertTrue((output / "skills/anatomy/examples/raptor-engine/raptor-engine-poster-a4.pdf").is_file())
        for rel, url in remote.items():
            self.assertTrue((ROOT / rel).is_file(), rel)
            self.assertFalse((output / rel).exists(), rel)
            self.assertTrue(url.startswith(f"https://raw.githubusercontent.com/{PAGES.REPOSITORY}/{REVISION}/skills/"))
        for sid in ids:
            self.assertTrue((output / "skills" / sid / "SKILL.md").is_file(), sid)
            manifest = json.loads((output / "install-manifests" / f"{sid}.json").read_text())
            for record in manifest["files"]:
                rel = Path(manifest["source_path"]) / record["path"]
                if (output / rel).is_file():
                    continue
                # A smaller reader must still offer complete, immutable installs.
                self.assertTrue(manifest["available"], rel)
                self.assertEqual(record["url"],
                                 f"https://raw.githubusercontent.com/{PAGES.REPOSITORY}/{REVISION}/{quote(rel.as_posix())}")
                original = ROOT / rel
                self.assertEqual(record["sha256"], sha256(original.read_bytes()).hexdigest(), rel)
                self.assertEqual(record["executable"], bool(original.stat().st_mode & 0o111), rel)
        skill_pages = list((output / "skill").glob("*/index.html"))
        self.assertGreaterEqual(len(skill_pages), 500)
        for prefix in ("hub", "en/hub"):
            directory = (output / prefix / "index.html").read_text()
            for page in skill_pages:
                self.assertIn(f'/skill/{page.parent.name}/"', directory, page.parent.name)
        for page in skill_pages:
            self.assertIn('class="skill-review"', page.read_text())
            self.assertIn(f'data-feedback="{page.parent.name}"', page.read_text())
        self.assertIn("api/categories.json", (output / "llms.txt").read_text())
        self.assertIn("https://vie-agentic-skills.vercel.app/en/trust/", (output / "llms.txt").read_text())
        self.assertFalse((output / "plans").exists(), "Internal docs/plans must not be published in _site/")
        self.assertFalse((output / "skill-import-2026-12-20.json").exists())
        self.assertFalse((output / "skill-source-audit-2026-12-20.json").exists())
        for trust_rel in ("trust/index.html", "en/trust/index.html"):
            trust_html = (output / trust_rel).read_text(encoding="utf-8")
            self.assertIn('"@type": "WebPage"', trust_html)
            self.assertIn('"@type": "Dataset"', trust_html)
            self.assertIn("skill/manim/", trust_html)
        self.assertLess(sum(p.stat().st_size for p in output.rglob("*") if p.is_file()), 600_000_000)
        # 1. Homepage SEO schema upgrades
        home = (output / "index.html").read_text(encoding="utf-8")
        self.assertIn('hreflang="x-default"', home)
        self.assertNotIn('hreflang="vi" href="https://vie-agentic-skills.vercel.app/?lang=vi"', home)
        self.assertNotIn('hreflang="en" href="https://vie-agentic-skills.vercel.app/?lang=en"', home)
        self.assertIn('"SearchAction"', home)
        self.assertIn('"FAQPage"', home)
        # 2. Topic & Agent Hub pages
        hub_index = output / "hub/index.html"
        self.assertTrue(hub_index.is_file())
        hub_html = hub_index.read_text(encoding="utf-8")
        self.assertIn('id="vas-web-analytics"', hub_html)
        self.assertIn('"BreadcrumbList"', hub_html)
        for slug in ("thiet-ke-ui-ux", "video-motion-ai", "claude-code", "cursor", "codex", "antigravity"):
            page = output / "hub" / slug / "index.html"
            self.assertTrue(page.is_file(), f"Missing hub page: {slug}")
            content = page.read_text(encoding="utf-8")
            self.assertIn(f'rel="canonical" href="https://vie-agentic-skills.vercel.app/hub/{slug}/"', content)
            self.assertIn('"ItemList"', content)
            self.assertIn('id="vas-web-analytics"', content)
            if slug in ("claude-code", "cursor", "codex", "antigravity"):
                self.assertIn('"FAQPage"', content)
                en_hub_content = (output / "en/hub" / slug / "index.html").read_text(encoding="utf-8")
                self.assertIn('"FAQPage"', en_hub_content)
                if slug == "antigravity":
                    self.assertIn("15 Antigravity Skills to Install First", en_hub_content)
                    self.assertIn('href="../../../skill/superpowers/"', en_hub_content)
                    self.assertIn("15 skill nên cài đầu tiên cho Google Antigravity", content)
                    self.assertIn('href="../../skill/superpowers/"', content)
                elif slug == "codex":
                    self.assertIn("12 Codex Skills to Install First", en_hub_content)
                    self.assertIn(".codex/skills vs .agents/skills", en_hub_content)
                    self.assertIn("12 skill nên cài đầu tiên cho OpenAI Codex", content)
                elif slug == "cursor":
                    self.assertIn("12 Cursor Skills to Install First", en_hub_content)
                    self.assertIn(".cursor/skills vs .cursor/rules", en_hub_content)
                    self.assertIn("12 skill nên cài đầu tiên cho Cursor IDE", content)
                elif slug == "claude-code":
                    self.assertIn("12 Claude Code Skills to Install First", en_hub_content)
                    self.assertIn(".claude/skills vs CLAUDE.md", en_hub_content)
                    self.assertIn("12 skill nên cài đầu tiên cho Claude Code", content)
        # 2b. Clean English domain hub slugs + 308 redirects from old Vietnamese slugs in vercel.json
        en_domain_slug_map = {
            "thiet-ke-ui-ux": "ui-ux-design",
            "kiem-thu-va-qa": "testing-qa",
            "ai-ml-va-llm": "ai-ml-llm",
            "phat-trien-phan-mem": "software-development",
            "devops-va-cloud": "devops-cloud",
            "bao-mat-he-thong": "security-audit",
            "blender-va-do-hoa-3d": "blender-3d-gamedev",
            "tai-lieu-va-du-lieu": "documents-data",
        }
        vercel_cfg = json.loads((ROOT / "vercel.json").read_text(encoding="utf-8"))
        redirect_map = {
            r["src"]: r.get("headers", {}).get("Location")
            for r in vercel_cfg.get("routes", [])
            if r.get("status") == 308
        }
        for vi_slug, en_slug in en_domain_slug_map.items():
            en_page = output / "en/hub" / en_slug / "index.html"
            self.assertTrue(en_page.is_file(), f"Missing English domain hub: {en_slug}")
            self.assertFalse((output / "en/hub" / vi_slug).exists(), f"Old VI slug should not exist under /en/hub/: {vi_slug}")
            en_raw = en_page.read_text(encoding="utf-8")
            self.assertIn(f'rel="canonical" href="https://vie-agentic-skills.vercel.app/en/hub/{en_slug}/"', en_raw)
            self.assertIn(f'hreflang="vi" href="https://vie-agentic-skills.vercel.app/hub/{vi_slug}/"', en_raw)
            self.assertEqual(redirect_map.get(f"^/en/hub/{vi_slug}/?$"), f"/en/hub/{en_slug}/")
            self.assertEqual(redirect_map.get(f"^/hub/{vi_slug}/?$"), f"/en/hub/{en_slug}/")
        # 3. Flagship static skill pages (pure English matching SKILL.md runbooks + nofollow on parameterized SPA CTA)
        for sid in ("refactoring-ui", "logo-design", "ai-search", "code-review", "webapp-testing"):
            page = output / "skill" / sid / "index.html"
            self.assertTrue(page.is_file(), f"Missing skill page: {sid}")
            content = page.read_text(encoding="utf-8")
            self.assertIn(f'rel="canonical" href="https://vie-agentic-skills.vercel.app/skill/{sid}/"', content)
            self.assertIn('<html lang="en"', content)
            self.assertIn('data-single-lang="en"', content)
            self.assertNotIn('data-language="vi"', content)
            self.assertIn('"SoftwareSourceCode"', content)
            self.assertIn(f"./vas install {sid}", content)
            self.assertRegex(content, r'<a[^>]*data-catalog-skill="[^"]*"[^>]*rel="[^"]*nofollow')
        # 3b. Priority deep-guide skill pages: English-only, 7-agent zero-NPX table, FAQPage + SoftwareSourceCode
        for sid in (
            "frontend-design", "taste-design", "unslop", "heydamir-unslop", "superpowers",
            "humanizer", "impeccable", "refactoring-ui", "webapp-testing", "code-review",
            "skillevaluator", "motion-prompt", "remotion-create", "skillshare",
            "docker-expert", "apple-design", "ai-search", "n8n-self-hosting",
        ):
            page = output / "skill" / sid / "index.html"
            self.assertTrue(page.is_file(), f"Missing priority skill page: {sid}")
            content = page.read_text(encoding="utf-8")
            self.assertIn(f'rel="canonical" href="https://vie-agentic-skills.vercel.app/skill/{sid}/"', content)
            self.assertIn('<html lang="en"', content)
            self.assertIn('data-single-lang="en"', content)
            self.assertNotIn('data-language="vi"', content)
            self.assertNotIn("npx ", content)
            self.assertIn('"SoftwareSourceCode"', content)
            self.assertIn('"FAQPage"', content)
            self.assertIn('"BreadcrumbList"', content)
            self.assertIn("Copy Agent Prompt", content)
            for target in ("claude", "cursor", "codex", "antigravity", "windsurf", "cline", "copilot"):
                self.assertIn(f"./vas install {sid} --target {target} --mode link", content)
        # 3c. Free client-side SKILL.md Validator (VI + EN) & IndexNow verification key file
        vi_val = output / "tools/skill-validator/index.html"
        en_val = output / "en/tools/skill-validator/index.html"
        self.assertTrue(vi_val.is_file() and en_val.is_file())
        for vpath, vlang in ((vi_val, "vi"), (en_val, "en")):
            vhtml = vpath.read_text(encoding="utf-8")
            self.assertIn(f'<html lang="{vlang}"', vhtml)
            self.assertIn(f'data-single-lang="{vlang}"', vhtml)
            self.assertIn('"WebApplication"', vhtml)
            self.assertIn('"FAQPage"', vhtml)
            self.assertIn("tools/skill-validator.js?v=", vhtml)
            self.assertIn('id="skill-md-input"', vhtml)
        indexnow_key = output / "0614805a10a843598404b2180c3237e6.txt"
        self.assertTrue(indexnow_key.is_file())
        self.assertEqual(indexnow_key.read_text(encoding="utf-8").strip(), "0614805a10a843598404b2180c3237e6")
        # 4. AEO llms.txt & enriched sitemap.xml
        llms = (output / "llms.txt").read_text(encoding="utf-8")
        self.assertIn("# Vie Agentic Skill (VAS)", llms)
        self.assertIn("https://vie-agentic-skills.vercel.app/en/hub/ui-ux-design/", llms)
        self.assertIn("https://vie-agentic-skills.vercel.app/en/tools/skill-validator/", llms)
        self.assertIn("https://vie-agentic-skills.vercel.app/en/blog/tao-video-khoa-hoc-manim-3b1b/", llms)
        self.assertIn("https://vie-agentic-skills.vercel.app/skill/refactoring-ui/", llms)
        sitemap = ET.parse(output / "sitemap.xml")
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        url_entries = sitemap.findall("sm:url", ns)
        locs = [entry.findtext("sm:loc", namespaces=ns) for entry in url_entries]
        lastmods = {loc: entry.findtext("sm:lastmod", namespaces=ns) for loc, entry in zip(locs, url_entries)}
        self.assertEqual(len(locs), len(set(locs)), "Duplicate URLs in built sitemap.xml")
        from site_builder.remix_data import WORKFLOWS
        self.assertIn('href="./arena/" data-arena-link', (output / "index.html").read_text())
        self.assertEqual(len(json.loads((output / "arena/setup.json").read_text())["checks"]), 30)
        for lang, prefix in (("vi", ""), ("en", "en/")):
            arena = (output / prefix / "arena/index.html").read_text()
            self.assertIn(PAGES.PRIMARY_ORIGIN + prefix + "arena/", locs)
            self.assertIn('./benchmark/', arena)
            self.assertIn(PAGES.PRIMARY_ORIGIN + prefix + "arena/benchmark/", locs)
            bench = (output / prefix / "arena/benchmark/index.html").read_text()
            self.assertIn(f'rel="canonical" href="{PAGES.PRIMARY_ORIGIN}{prefix}arena/benchmark/"', bench)
            self.assertIn('hreflang="vi"', bench)
            self.assertIn('hreflang="en"', bench)
            self.assertEqual(bench.count('id="vas-web-analytics"'), 1)
            self.assertIn('"@type": "Dataset"', bench)
            self.assertIn('"@type": "FAQPage"', bench)
            self.assertNotIn('arena.js?v=', bench)
            self.assertEqual(bench.count('class="bench-task"'), 10)
            for url in re.findall(r'(?:href|src)="([^"]*benchmark/files/[^"]+)"', bench):
                self.assertTrue((output / prefix / "arena/benchmark" / url).is_file(), url)
            self.assertEqual(arena.count('data-task="'), 10)
            self.assertIn('arena.js?v=', arena)
            for slug, workflow in WORKFLOWS.items():
                self.assertIn(f'data-task="{slug}"', arena)
                path = f"{prefix}arena/{slug}/"
                detail = (output / path / "index.html").read_text()
                self.assertIn(PAGES.PRIMARY_ORIGIN + path, locs)
                self.assertIn(f'rel="canonical" href="{PAGES.PRIMARY_ORIGIN}{path}"', detail)
                self.assertIn('hreflang="en"', detail)
                self.assertIn('hreflang="vi"', detail)
                self.assertEqual(detail.count('id="vas-web-analytics"'), 1)
                self.assertIn(f'../benchmark/#{slug}', detail)
                self.assertIn(escape(workflow[lang]["prompt"]), detail)
                self.assertIn(f'remix/{slug}/', detail)
                self.assertIn(f'arena/{slug}/', (output / prefix / "remix" / slug / "index.html").read_text())
                self.assertEqual(detail.count("data-check="), 12)
                for target in ("claude", "codex", "antigravity"):
                    command = f"./vas install {' '.join(workflow['skills'])} --target {target} --mode link"
                    self.assertIn(command, detail)
        self.assertIn('href="./remix/" data-remix-link', (output / "index.html").read_text())
        for lang, prefix in (("vi", ""), ("en", "en/")):
            gallery = (output / prefix / "remix/index.html").read_text()
            self.assertIn(PAGES.PRIMARY_ORIGIN + prefix + "remix/", locs)
            self.assertEqual(gallery.count('class="remix-card"'), 10)
            self.assertIn('id="remix-saved"', gallery)
            self.assertIn('remix.js?v=', gallery)
            for slug, skills in {
                "dashboard": ["kpi-dashboard-design", "data-storytelling", "html"],
                "presentation": ["presentation-deck", "data-storytelling", "frontend-slides"],
                "motion-graphics": ["motion-prompt", "ui-motion", "fixing-motion-performance"],
                "seo": ["seo", "seo-technical", "seo-page"],
                "data-visualization": ["data-storytelling", "agency-data-visualization-engineer", "html"],
                "portfolio": ["portfolio-case-study-writer", "interactive-portfolio", "web-design-guidelines"],
                "app-screenshot": ["app-store-optimization", "copywriting", "store-screenshots"],
                "manim": ["manim-composer", "manimce-best-practices", "manim"],
                "frontend": ["html-wireframe", "frontend-design", "web-design-guidelines"],
                "video-creator": ["watch", "ffmpeg-skill", "editonny"],
            }.items():
                self.assertIn(f'href="./{slug}/"', gallery)
                path = f"{prefix}remix/{slug}/"
                detail = (output / path / "index.html").read_text()
                url = PAGES.PRIMARY_ORIGIN + path
                self.assertIn(url, locs)
                self.assertIn(f'rel="canonical" href="{url}"', detail)
                self.assertIn(f'data-single-lang="{lang}"', detail)
                self.assertIn('hreflang="en"', detail)
                self.assertIn('hreflang="vi"', detail)
                self.assertEqual(detail.count('id="vas-web-analytics"'), 1)
                self.assertIn('property="og:image:width" content="1200"', detail)
                self.assertIn('property="og:image:height" content="675"', detail)
                self.assertEqual(re.findall(r'data-catalog-skill="([^"]+)"', detail), skills)
                for sid in skills:
                    self.assertIn(f'skill/{sid}/"', detail)
                self.assertIn("remix.js?v=", detail)
                self.assertIn("remix.css?v=", detail)
                self.assertIn(f'property="og:image" content="{PAGES.PRIMARY_ORIGIN}assets/remix/{slug}.jpg"', detail)
                for element in ("remix-combined", "remix-before", "remix-share", "remix-after"):
                    self.assertIn(f'id="{element}"', detail)
                self.assertIn(f'data-save="{slug}"', detail)
                related = re.findall(r'data-related="([^"]+)"', detail)
                self.assertEqual(len(set(related)), 2)
                self.assertNotIn(slug, related)
                for other in related:
                    self.assertIn(PAGES.PRIMARY_ORIGIN + prefix + "remix/" + other + "/", locs)
                self.assertIn("./vas install " + " ".join(skills), detail)
                for src in re.findall(r'(?:src|href|poster)="([^"]*assets/remix/[^"]+)"', detail):
                    self.assertTrue((output / path / urlparse(src).path).is_file(), src)
        for loc, lastmod in lastmods.items():
            if not re.fullmatch(r"/(?:en/)?blog/[^/]+/", urlparse(loc).path):
                self.assertIsNone(lastmod, f"Unexpected modification date for generated route {loc}")
        for slug, article in PAGES._blog_index_metadata(ROOT / "docs").items():
            for prefix in ("", "en/"):
                url = f"{PAGES.PRIMARY_ORIGIN}{prefix}blog/{slug}/"
                self.assertEqual(lastmods[url], article["lastmod"], url)
        self.assertIn("https://vie-agentic-skills.vercel.app/hub/", locs)
        self.assertIn("https://vie-agentic-skills.vercel.app/en/hub/", locs)
        self.assertIn("https://vie-agentic-skills.vercel.app/en/hub/ui-ux-design/", locs)
        self.assertIn("https://vie-agentic-skills.vercel.app/tools/skill-validator/", locs)
        self.assertIn("https://vie-agentic-skills.vercel.app/en/tools/skill-validator/", locs)
        self.assertIn("https://vie-agentic-skills.vercel.app/hub/claude-code/", locs)
        self.assertIn("https://vie-agentic-skills.vercel.app/en/hub/claude-code/", locs)
        self.assertIn("https://vie-agentic-skills.vercel.app/en/blog/", locs)
        self.assertIn("https://vie-agentic-skills.vercel.app/en/blog/tao-video-khoa-hoc-manim-3b1b/", locs)
        self.assertIn("https://vie-agentic-skills.vercel.app/skill/refactoring-ui/", locs)
        self.assertIn("https://vie-agentic-skills.vercel.app/skill/humanizer/", locs)
        # 5. Blog BreadcrumbList & bidirectional hreflang + static /en/blog/ and /en/hub/
        sample_blog = (output / "blog/tao-video-khoa-hoc-manim-3b1b/index.html").read_text(encoding="utf-8")
        self.assertIn('"BreadcrumbList"', sample_blog)
        self.assertIn('hreflang="en" href="https://vie-agentic-skills.vercel.app/en/blog/tao-video-khoa-hoc-manim-3b1b/"', sample_blog)
        self.assertIn('href="../../skill/', sample_blog)
        en_manim = (output / "en/blog/tao-video-khoa-hoc-manim-3b1b/index.html").read_text(encoding="utf-8")
        self.assertIn('href="../../../skill/', en_manim)
        self.assertIn('<html lang="en"', en_manim)
        self.assertIn('data-default-lang="en"', en_manim)
        self.assertIn("3b1b style video", en_manim)
        self.assertIn("Four growing squares", en_manim)
        self.assertIn("<title>3b1b Style Video Explainer: ManimCE &amp; AI Agent Guide</title>", en_manim)
        self.assertIn('rel="canonical" href="https://vie-agentic-skills.vercel.app/en/blog/tao-video-khoa-hoc-manim-3b1b/"', en_manim)
        self.assertIn('hreflang="vi" href="https://vie-agentic-skills.vercel.app/blog/tao-video-khoa-hoc-manim-3b1b/"', en_manim)
        self.assertIn('"inLanguage": "en"', en_manim)
        self.assertNotIn('data-language="en" hidden', en_manim)
        self.assertIn('id="vas-web-analytics"', en_manim)
        en_harness = (output / "en/blog/google-research-harness2-recursive-agent-harnessing/index.html").read_text(encoding="utf-8")
        self.assertIn("up to 11.5 points on WorkBuddy-Bench", en_harness)
        self.assertIn("1,143 legal tasks grouped by practice area", en_harness)
        self.assertIn("Tasks grouped by occupation and scored with weighted rubrics", en_harness)
        self.assertNotIn("không cần token", en_harness)
        for skill_id in ("reanimate", "manimce-best-practices", "research-slides"):
            page = (output / "skill" / skill_id / "index.html").read_text(encoding="utf-8")
            description = escape(PAGES.SKILL_DEEP_GUIDES[skill_id]["desc_en"], quote=True)
            self.assertIn(f'<meta name="description" content="{description}">', page, skill_id)
        from test_blog_pages import SLUGS

        # Verify every generated /blog/, /hub/, /en/blog/, /en/hub/ page is pure single-language HTML with native VI <-> EN link
        vi_pages = sorted((output / "blog").rglob("index.html")) + sorted((output / "hub").rglob("index.html"))
        en_pages = sorted((output / "en").rglob("index.html"))
        for prefix in ("blog", "en/blog"):
            self.assertSetEqual({p.parent.name for p in (output / prefix).glob("*/index.html")},
                                set(SLUGS), prefix)
        for vi_page in vi_pages:
            raw = vi_page.read_text(encoding="utf-8")
            self.assertIn('data-single-lang="vi"', raw, f"Missing single-lang VI marker in {vi_page}")
            self.assertNotIn('data-language="en"', raw, f"Inactive EN markup leaked into VI page {vi_page}")
            self.assertRegex(raw, r'<a id="blog-language"[^>]*hreflang="en"', f"Missing native EN switch link in {vi_page}")
            for m in re.finditer(r'<a\b[^>]*\bdata-catalog-skill="[^"]*"[^>]*>', raw):
                if "?" in m.group(0):
                    self.assertIn("nofollow", m.group(0), f"Parameterized skill link missing nofollow in {vi_page}: {m.group(0)}")
        for en_page in en_pages:
            raw = en_page.read_text(encoding="utf-8")
            self.assertIn('data-single-lang="en"', raw, f"Missing single-lang EN marker in {en_page}")
            self.assertNotIn('data-language="vi"', raw, f"Inactive VI markup leaked into EN page {en_page}")
            self.assertNotIn('data-language="en" hidden', raw, f"Hidden EN markup leaked into EN page {en_page}")
            self.assertRegex(raw, r'<a id="blog-language"[^>]*hreflang="vi"', f"Missing native VI switch link in {en_page}")
            self.assertIn('<html lang="en"', raw, str(en_page))
            self.assertNotIn('data-language="en" hidden', raw, str(en_page))
            for attr, val in re.findall(r'\b(href|src)="([^"]+)"', raw):
                if val.startswith(("http://", "https://", "//", "/", "#", "mailto:", "data:")):
                    continue
                path_part = urlparse(val).path
                if not path_part:
                    continue
                resolved = (en_page.parent / path_part).resolve()
                self.assertTrue(
                    resolved.is_relative_to(output.resolve()) and resolved.exists(),
                    f"Broken {attr}='{val}' in {en_page.relative_to(output)} -> {resolved}",
                )

        # 6. Discover robots meta & RSS autodiscovery across built VI and EN entrypoints
        robots_tag = '<meta name="robots" content="index, follow, max-image-preview:large">'
        vi_rss_href = 'href="https://vie-agentic-skills.vercel.app/feed.xml"'
        en_rss_href = 'href="https://vie-agentic-skills.vercel.app/en/feed.xml"'
        pages_to_check = [
            (output / "index.html", False),
            (output / "hub/index.html", False),
            (output / "en/hub/index.html", True),
            (output / "blog/index.html", False),
            (output / "en/blog/index.html", True),
            (output / "hub/thiet-ke-ui-ux/index.html", False),
            (output / "en/hub/ui-ux-design/index.html", True),
            (output / "tools/skill-validator/index.html", False),
            (output / "en/tools/skill-validator/index.html", True),
            (output / "skill/refactoring-ui/index.html", True),
            (output / "skill/webapp-testing/index.html", True),
            (output / "en/blog/tao-video-khoa-hoc-manim-3b1b/index.html", True),
            (output / "en/blog/bo-stack-skill-chuan-cho-du-an-fullstack-2026/index.html", True),
            (output / "en/blog/xu-huong-ai-coding-agent-va-bo-quy-tac-skill-md-2026/index.html", True),
        ]
        for built_page, is_en in pages_to_check:
            self.assertTrue(built_page.is_file(), f"Missing built page: {built_page}")
            content = built_page.read_text(encoding="utf-8")
            rel_name = built_page.relative_to(output).as_posix()
            self.assertIn(robots_tag, content, rel_name)
            self.assertIn('type="application/rss+xml"', content, rel_name)
            self.assertIn(vi_rss_href, content, rel_name)
            self.assertIn(en_rss_href, content, rel_name)
            if is_en:
                self.assertLess(content.index(en_rss_href), content.index(vi_rss_href), rel_name)
            else:
                self.assertLess(content.index(vi_rss_href), content.index(en_rss_href), rel_name)

        from zipfile import ZipFile
        templates = json.loads((output / "templates.json").read_text())
        self.assertEqual(len(templates), 36)
        for item in templates:
            slug = item["slug"]
            sha = item["source"].split("/tree/")[1].split("/")[0]
            self.assertRegex(sha, r"^[0-9a-f]{40}$")
            self.assertTrue(item["source"].endswith(f'/{item["group"]}/{slug}'))
            self.assertTrue(item["archive"].endswith(f"/{sha}/template-sources/{slug}.zip"))
            archive = ROOT / f"template-sources/{slug}.zip"
            self.assertEqual(sha256(archive.read_bytes()).hexdigest(), item["sha256"])
            with ZipFile(archive) as bundle:
                self.assertIsNone(bundle.testzip())
                self.assertEqual(bundle.read("package.json"), (ROOT / item["group"] / slug / "package.json").read_bytes())
                self.assertIn("LICENSE", bundle.namelist())
                self.assertIn("pnpm-lock.yaml", bundle.namelist())
            for lang, prefix in [("vi", ""), ("en", "en/")]:
                detail = (output / prefix / "templates" / slug / "index.html").read_text()
                for name in ("source", "demo", "archive"):
                    self.assertIn(item[name], detail)
                    self.assertIn(item[name], item["handoff"][lang])

        # 7. Generated VI (/feed.xml) and EN (/en/feed.xml) RSS 2.0 feeds
        rss_ns = {
            "atom": "http://www.w3.org/2005/Atom",
            "dc": "http://purl.org/dc/elements/1.1/",
            "media": "http://search.yahoo.com/mrss/",
        }
        expected_articles = len(SLUGS)
        for feed_rel, expected_self, link_prefix in (
            ("feed.xml", "https://vie-agentic-skills.vercel.app/feed.xml", "https://vie-agentic-skills.vercel.app/blog/"),
            ("en/feed.xml", "https://vie-agentic-skills.vercel.app/en/feed.xml", "https://vie-agentic-skills.vercel.app/en/blog/"),
        ):
            feed_path = output / feed_rel
            self.assertTrue(feed_path.is_file(), f"Missing RSS feed: {feed_rel}")
            raw_xml = feed_path.read_text(encoding="utf-8")
            self.assertNotIn("&amp;amp;", raw_xml, feed_rel)
            rss_root = ET.fromstring(raw_xml)
            self.assertEqual(rss_root.tag, "rss")
            self.assertEqual(rss_root.attrib.get("version"), "2.0")
            channel = rss_root.find("channel")
            self.assertIsNotNone(channel)
            atom_self = channel.find("atom:link", rss_ns)
            self.assertIsNotNone(atom_self)
            self.assertEqual(atom_self.attrib.get("href"), expected_self)
            self.assertEqual(atom_self.attrib.get("rel"), "self")
            items = channel.findall("item")
            self.assertEqual(len(items), expected_articles, feed_rel)
            pub_dates = []
            for item in items:
                title_el = item.find("title")
                link_el = item.find("link")
                guid_el = item.find("guid")
                pub_el = item.find("pubDate")
                desc_el = item.find("description")
                creator_el = item.find("dc:creator", rss_ns)
                self.assertTrue(title_el is not None and title_el.text and title_el.text.strip())
                self.assertTrue(link_el is not None and link_el.text and link_el.text.startswith(link_prefix))
                self.assertTrue(guid_el is not None and guid_el.text == link_el.text)
                self.assertTrue(desc_el is not None and desc_el.text and desc_el.text.strip())
                self.assertTrue(creator_el is not None and creator_el.text == "Huy Tran")
                self.assertIsNotNone(pub_el)
                parsed_dt = parsedate_to_datetime(pub_el.text.strip())
                self.assertIsNotNone(parsed_dt.tzinfo)
                pub_dates.append(parsed_dt)
                media_el = item.find("media:content", rss_ns)
                enclosure_el = item.find("enclosure")
                self.assertIsNotNone(media_el, f"Missing <media:content> for {link_el.text}")
                self.assertIsNotNone(enclosure_el, f"Missing <enclosure> for {link_el.text}")
                self.assertGreaterEqual(int(media_el.attrib["width"]), 1200)
                self.assertGreaterEqual(int(media_el.attrib["height"]), 675)
                img_url = enclosure_el.attrib["url"]
                self.assertEqual(media_el.attrib["url"], img_url)
                self.assertTrue(img_url.startswith("https://vie-agentic-skills.vercel.app/"))
                asset_rel = urlparse(img_url).path.lstrip("/")
                asset_file = output / asset_rel
                self.assertTrue(asset_file.is_file(), f"RSS enclosure points to missing file: {asset_rel}")
                self.assertEqual(int(enclosure_el.attrib["length"]), asset_file.stat().st_size)
                self.assertIn(enclosure_el.attrib["type"], ("image/png", "image/jpeg"))
            self.assertEqual(pub_dates, sorted(pub_dates, reverse=True), f"Items not sorted newest-first in {feed_rel}")

    def test_rss_feed_generation_unescapes_entities_and_selects_blogposting_over_breadcrumb(self):
        with tempfile.TemporaryDirectory(prefix="vas-rss-unit-") as temp:
            output = Path(temp)
            (output / "assets").mkdir(parents=True)
            png_header = b"\x89PNG\r\n\x1a\n" + struct.pack(">I4sII5B", 13, b"IHDR", 1200, 675, 8, 2, 0, 0, 0) + b"\x00\x00\x00\x00"
            (output / "assets/cover.png").write_bytes(png_header)

            alpha_dir = output / "blog/alpha-guide"
            alpha_dir.mkdir(parents=True)
            breadcrumb_ld = json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": []})
            blogposting_ld = json.dumps({
                "@context": "https://schema.org",
                "@type": "BlogPosting",
                "headline": "Guide & Tips",
                "datePublished": "2026-11-10",
                "dateModified": "2026-11-12",
                "author": {"@type": "Person", "name": "Huy Tran"},
            })
            (alpha_dir / "index.html").write_text(
                '<!doctype html><html lang="vi"><head>'
                '<title>Guide &amp; Tips — VAS</title>'
                '<meta name="description" content="Testing &amp; QA">'
                '<meta property="og:image" content="https://vie-agentic-skills.vercel.app/assets/cover.png">'
                f'<script type="application/ld+json">{breadcrumb_ld}</script>'
                f'<script type="application/ld+json">{blogposting_ld}</script>'
                '</head><body><main id="guide-main" '
                'data-page-titles=\'{"vi":"Guide &amp; Tips — VAS","en":"EN Guide &amp; Tips — VAS"}\' '
                'data-page-descriptions=\'{"vi":"Testing &amp; QA","en":"EN Testing &amp; QA"}\'>'
                '</main></body></html>',
                encoding="utf-8",
            )
            (output / "en/blog/alpha-guide").mkdir(parents=True)
            (output / "en/blog/alpha-guide/index.html").write_text("<html></html>", encoding="utf-8")

            beta_dir = output / "blog/beta-guide"
            beta_dir.mkdir(parents=True)
            beta_ld = json.dumps({
                "@context": "https://schema.org",
                "@type": "BlogPosting",
                "headline": "Beta Guide",
                "datePublished": "2026-12-01",
                "dateModified": "2026-12-01",
                "author": {"@type": "Person", "name": "Huy Tran"},
            })
            (beta_dir / "index.html").write_text(
                '<!doctype html><html lang="vi"><head>'
                '<title>Beta Guide — VAS</title>'
                '<meta name="description" content="Newer post">'
                f'<script type="application/ld+json">{beta_ld}</script>'
                '</head><body></body></html>',
                encoding="utf-8",
            )

            meta = PAGES._blog_index_metadata(output)
            self.assertEqual(meta["alpha-guide"]["title"], "Guide & Tips")
            self.assertEqual(meta["alpha-guide"]["title_en"], "EN Guide & Tips")
            self.assertEqual(meta["alpha-guide"]["desc_vi"], "Testing & QA")
            self.assertEqual(meta["alpha-guide"]["desc_en"], "EN Testing & QA")
            self.assertEqual(meta["alpha-guide"]["date_published"], "2026-11-10")
            self.assertEqual(meta["alpha-guide"]["date_modified"], "2026-11-12")
            self.assertEqual(meta["alpha-guide"]["author_name"], "Huy Tran")

            PAGES.generate_rss_feeds(output, meta, today="2026-12-06")
            vi_raw = (output / "feed.xml").read_text(encoding="utf-8")
            en_raw = (output / "en/feed.xml").read_text(encoding="utf-8")
            self.assertNotIn("&amp;amp;", vi_raw)
            self.assertNotIn("&amp;amp;", en_raw)

            ns = {"media": "http://search.yahoo.com/mrss/"}
            vi_items = ET.fromstring(vi_raw).findall("./channel/item")
            self.assertEqual([i.find("link").text for i in vi_items], [
                "https://vie-agentic-skills.vercel.app/blog/beta-guide/",
                "https://vie-agentic-skills.vercel.app/blog/alpha-guide/",
            ])
            self.assertEqual(vi_items[1].find("title").text, "Guide & Tips")
            self.assertEqual(vi_items[1].find("description").text, "Testing & QA")
            self.assertEqual(vi_items[1].find("media:content", ns).attrib["width"], "1200")
            self.assertEqual(vi_items[1].find("enclosure").attrib["length"], str(len(png_header)))

            en_items = ET.fromstring(en_raw).findall("./channel/item")
            self.assertEqual([i.find("link").text for i in en_items], [
                "https://vie-agentic-skills.vercel.app/en/blog/alpha-guide/",
            ])
            self.assertEqual(en_items[0].find("title").text, "EN Guide & Tips")
            self.assertEqual(en_items[0].find("description").text, "EN Testing & QA")


if __name__ == "__main__":
    unittest.main()
