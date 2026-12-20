import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
REQUIRED_NOTICE = "Required Notice: Copyright (c) 2026 bachdyon (https://github.com/bachdyon)"
EXPECTED_IDS = {
    "asset-semantic-extractor",
    "audio-deduplicate",
    "ausynclab-voice",
    "fal-image-generator",
    "semantic-asset-mapper",
    "shot-coverage-planner",
    "tiktok-video-downloader",
    "video-creative-planner",
    "video-design-spec-builder",
    "video-job-manager",
    "video-production-orchestrator",
    "video-render-plan-builder",
    "video-renderer",
    "word-timestamps-extractor",
}


class VideoAutomatorSkillsTests(unittest.TestCase):
    def test_provenance_license_notices_and_categories(self):
        index = {s["id"]: s for s in json.loads((ROOT / "skills_index.json").read_text(encoding="utf-8"))}
        categories = {s["category"] for s in index.values()}
        self.assertEqual(len(categories), 119)
        self.assertTrue(EXPECTED_IDS.issubset(index.keys()))

        for sid in EXPECTED_IDS:
            row = index[sid]
            self.assertEqual(row["license"], "PolyForm-Noncommercial-1.0.0")
            self.assertEqual(row["source_repo"], "VagabondKingsman/video-automator-skills")
            self.assertEqual(row["source_revision"], "feec5e62a220fa5e3e86de34c4912cc184bc7406")
            self.assertIn(row["category"], {"video", "media"})
            skill_dir = ROOT / row["path"]
            self.assertIn(REQUIRED_NOTICE, (skill_dir / "LICENSE").read_text(encoding="utf-8"))
            self.assertIn(REQUIRED_NOTICE, (skill_dir / "NOTICE.md").read_text(encoding="utf-8"))
            self.assertIn(REQUIRED_NOTICE, (skill_dir / "SKILL.md").read_text(encoding="utf-8"))

    def test_standalone_copy_install_resolves_pipeline_utils(self):
        with tempfile.TemporaryDirectory(prefix="vas-video-auto-") as tmp:
            subprocess.run(
                [
                    sys.executable, "-B", str(ROOT / "vas.py"),
                    "install", "video-job-manager", "audio-deduplicate",
                    "--mode", "copy", "--dest", tmp,
                ],
                cwd=ROOT,
                check=True,
                capture_output=True,
            )
            help_out = subprocess.check_output(
                [sys.executable, str(Path(tmp) / "video-job-manager/scripts/manage_job.py"), "--help"],
                text=True,
            )
            self.assertIn("usage:", help_out.lower())
            words_help = subprocess.check_output(
                [sys.executable, str(Path(tmp) / "audio-deduplicate/scripts/words/apply_keep_flags.py"), "--help"],
                text=True,
            )
            self.assertIn("usage:", words_help.lower())


if __name__ == "__main__":
    unittest.main()
