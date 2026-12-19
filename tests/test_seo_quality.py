"""Check editorial limits in both rendered languages, without a second site build."""
import json
import sys
import unittest
from pathlib import Path
from urllib.parse import urlsplit

from test_blog_pages import GuideHTML, ROOT, SLUGS

sys.path.insert(0, str(ROOT / "scripts"))
from site_builder.blog import _build_english_blog_html
from site_builder.skill_directory import directory_html, extend_directory


class SEOQuality(unittest.TestCase):
    def test_titles_descriptions_and_unique_lightweight_covers(self):
        titles, covers = set(), set()
        for slug in SLUGS:
            source = (ROOT / "docs" / "blog" / slug / "index.html").read_text()
            for language, content in (("vi", source), ("en", _build_english_blog_html(source, slug))):
                with self.subTest(slug=slug, language=language):
                    doc = GuideHTML(content)
                    title = "".join(doc.title).strip()
                    self.assertTrue(0 < len(title) <= 60, title)
                    self.assertNotIn(title, titles)
                    titles.add(title)
                    description = doc.metadata["description"]
                    self.assertTrue(120 <= len(description) <= 155, description)
                    image = urlsplit(doc.metadata["og:image"]).path
                    if language == "vi":
                        original = image
                        self.assertNotIn(image, covers)
                        covers.add(image)
                        self.assertLess((ROOT / "docs" / image.lstrip("/")).stat().st_size, 300000)
                    else:
                        self.assertEqual(image, original)

    def test_directory_preserves_existing_routes_and_skips_incomplete_entries(self):
        catalog = {s["id"]: s for s in json.loads((ROOT / "skills_index.json").read_text())}
        ids = ["email-sequences", "first-screen-check", "google-ads-tracking",
               "google-business-profile", "performance-review", "service-area-pages",
               "speed-to-lead"]
        original = ids.copy()
        extend_directory(ROOT, ids, catalog, catalog, ("development", "design"), limit=10)
        self.assertEqual(ids[:len(original)], original)
        self.assertEqual(len(ids), 10)
        for sid in ids[len(original):]:
            self.assertTrue(catalog[sid]["license"])
            self.assertTrue(catalog[sid]["source_repo"])
            self.assertNotIn(catalog[sid]["risk"], ("critical", "offensive"))
        for depth in (1, 2):
            page = directory_html(ids, catalog, depth)
            for sid in ids:
                self.assertIn(f'href="{"../" * depth}skill/{sid}/"', page)
