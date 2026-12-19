import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from site_builder.arena import AGENTS, CRITERIA, evidence_matches, challenge_id
from site_builder.remix_data import WORKFLOWS


class ArenaTests(unittest.TestCase):
    def test_remix_challenges(self):
        self.assertEqual(set(CRITERIA), set(WORKFLOWS))
        self.assertEqual(len(CRITERIA), 10)
        self.assertEqual({key: folder for _, key, folder in AGENTS},
                         {"claude": ".claude/skills", "codex": ".codex/skills", "antigravity": ".agents/skills"})
        versions = set()
        for slug in WORKFLOWS:
            self.assertEqual(len(CRITERIA[slug]), 4)
            for vi, en in CRITERIA[slug]:
                self.assertTrue(vi and en)
                self.assertNotEqual(vi, en)
            for lang in ("vi", "en"):
                versions.add(challenge_id(slug, lang))
        self.assertEqual(len(versions), 20)

    def test_real_setup_records(self):
        report = json.loads((ROOT / "data/arena-setup.json").read_text())
        self.assertTrue(evidence_matches(report))
        self.assertEqual(len(report["checks"]), 30)
        for check in report["checks"]:
            self.assertEqual(set(check), {"workflow", "target", "folder", "linked"})
            self.assertEqual(len(check["linked"]), 3)
        self.assertFalse(evidence_matches({}))
        report["checks"][0]["linked"].pop()
        self.assertFalse(evidence_matches(report))
        report["checks"].clear()
        self.assertFalse(evidence_matches(report))
