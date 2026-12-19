import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from test_local_project import VAS
from scripts.skill_reviews import apply_reviews, tree_revision
from scripts.audit_skill_metadata import gaps


class ReviewTests(unittest.TestCase):
    def test_script_warning_and_expiring_review(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "data").mkdir()
            folder = root / "skills/example"
            scripts = folder / "scripts"
            scripts.mkdir(parents=True)
            md = folder / "SKILL.md"
            md.write_text("---\nname: example\nreview_status: reviewed\n---\n")
            (folder / "LICENSE").write_text("Terms")
            with patch.object(VAS, "REPO_ROOT", root):
                original = VAS.extract_skill_metadata(md, "example", {}, {})
            self.assertEqual(original["risk"], "unknown")
            self.assertNotIn("review_status", original)
            self.assertTrue(original["has_scripts"])
            self.assertEqual(original["license_source"], "skills/example/LICENSE")
            self.assertNotIn("license", original)
            record = dict(last_reviewed="2025-03-01", reviewed_revision=tree_revision(folder))
            ledger = root / "data/skill-reviews.json"
            ledger.write_text(json.dumps({"example": record}))
            reviewed = original.copy()
            apply_reviews(root, [reviewed])
            self.assertEqual(reviewed["review_status"], "reviewed")
            (scripts / "tool.py").write_text("pass")
            apply_reviews(root, [original])
            self.assertNotIn("review_status", original)
            for invalid in ["20250301", "2025-13-21", "2999-01-01"]:
                record["last_reviewed"] = invalid
                ledger.write_text(json.dumps({"example": record}))
                with self.assertRaises(ValueError):
                    apply_reviews(root, [original])

    def test_upstream_requires_real_pin_and_license(self):
        self.assertEqual(gaps(dict(source="local", author="VAS", license="MIT")), [])
        row = dict(source_repo="owner/repo", source_revision="main", license="unknown")
        self.assertEqual(gaps(row), ["source_revision", "license"])
        row.update(source_revision="a" * 40, license="MIT")
        self.assertEqual(gaps(row), [])
