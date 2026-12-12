import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class AppleDesignSkillsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = json.loads((ROOT / "skills_index.json").read_text(encoding="utf-8"))
        cls.skills_by_id = {s["id"]: s for s in cls.index}

    def test_apple_design_skill_present(self):
        self.assertIn("apple-design", self.skills_by_id)
        skill = self.skills_by_id["apple-design"]
        self.assertEqual(skill["name"], "apple-design")
        self.assertEqual(skill["category"], "design")
        self.assertEqual(skill["author"], "dickwu")
        self.assertEqual(skill["license"], "MIT")
        self.assertEqual(skill["source_repo"], "https://github.com/dickwu/apple-design-skill")
        self.assertTrue((ROOT / skill["path"] / "SKILL.md").is_file())
        self.assertTrue((ROOT / skill["path"] / "references/hig").is_dir())
        self.assertEqual(len(self.index), 5782)


if __name__ == "__main__":
    unittest.main()
