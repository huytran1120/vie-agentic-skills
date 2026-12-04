import json
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent


class SkillshareSkillTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = json.loads((ROOT / "skills_index.json").read_text(encoding="utf-8"))
        cls.skills_by_id = {s["id"]: s for s in cls.index}

    def test_skillshare_metadata_and_provenance(self):
        self.assertIn("skillshare", self.skills_by_id)
        skill = self.skills_by_id["skillshare"]
        self.assertEqual(skill["id"], "skillshare")
        self.assertEqual(skill["category"], "workflow")
        self.assertEqual(skill["author"], "runkids")
        self.assertEqual(skill["license"], "MIT")
        self.assertEqual(skill["source_repo"], "https://github.com/runkids/skillshare")
        self.assertEqual(skill["path"], "skills/skillshare")

        skill_dir = ROOT / "skills/skillshare"
        self.assertTrue((skill_dir / "SKILL.md").is_file())
        self.assertTrue((skill_dir / "references").is_dir())
        self.assertGreater(len(list((skill_dir / "references").glob("*.md"))), 10)

    def test_cli_show_and_install_skillshare(self):
        show = subprocess.run(
            ["./vas", "show", "skillshare"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(show.returncode, 0)
        self.assertIn("skillshare", show.stdout)
        self.assertIn("runkids", show.stdout)

        with tempfile.TemporaryDirectory(prefix="vas-test-skillshare-") as temp:
            dest = Path(temp) / ".agents/skills"
            install = subprocess.run(
                ["./vas", "install", "skillshare", "--target", "workspace", "--mode", "copy", "--dest", str(dest)],
                cwd=ROOT,
                capture_output=True,
                text=True,
            )
            self.assertEqual(install.returncode, 0)
            installed = dest / "skillshare"
            self.assertTrue(installed.is_dir())
            self.assertTrue((installed / "SKILL.md").is_file())


if __name__ == "__main__":
    unittest.main()
