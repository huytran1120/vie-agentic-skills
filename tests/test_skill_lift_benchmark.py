"""Unit tests for the VAS 4.3 Skill Lift Benchmark MVP."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import skill_lift_benchmark as slb


def _make_fake_skill(base: Path, skill_id: str, body: str = "# Demo\nFollow strict rules.\n") -> Path:
    folder = base / "skills" / skill_id
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "SKILL.md").write_text(body, encoding="utf-8")
    return folder


class SkillLiftBenchmarkTests(unittest.TestCase):
    def test_fingerprint_is_deterministic_and_detects_edits(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = _make_fake_skill(root, "demo-skill", "# Demo v1\n")
            fp1 = slb.skill_fingerprint(root, "demo-skill")
            fp2 = slb.skill_fingerprint(root, "demo-skill")
            self.assertEqual(fp1["sha256"], fp2["sha256"])
            self.assertEqual(fp1["file_count"], 1)
            self.assertGreater(fp1["skill_md_bytes"], 0)
            (folder / "SKILL.md").write_text("# Demo v2\n", encoding="utf-8")
            fp3 = slb.skill_fingerprint(root, "demo-skill")
            self.assertNotEqual(fp1["sha256"], fp3["sha256"])

    def test_build_pair_prompts_isolates_skill_md(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_fake_skill(root, "demo-skill", "# Demo\nRule: NEVER emit inline scripts.\n")
            pair = slb.build_pair_prompts(
                root,
                "demo-skill",
                "Build a safe landing page.",
                "Return one HTML file.",
            )
            self.assertNotIn("NEVER emit inline scripts", pair["control"])
            self.assertIn("NEVER emit inline scripts", pair["treatment"])
            self.assertNotEqual(pair["control_sha256"], pair["treatment_sha256"])
            self.assertGreater(pair["prompt_overhead_bytes"], 0)

    def test_compute_lift_positive_negative_and_ceiling_flags(self):
        pos = slb.compute_lift(
            [{"checks": [1, 0, 0, 0], "seconds": 10.0},
             {"checks": [1, 1, 0, 0], "seconds": 12.0},
             {"checks": [0, 0, 0, 0], "seconds": 11.0}],
            [{"checks": [1, 1, 1, 0], "seconds": 15.0},
             {"checks": [1, 1, 1, 1], "seconds": 14.0},
             {"checks": [1, 1, 0, 1], "seconds": 16.0}],
        )
        self.assertGreater(pos["skill_lift_pct"], 0)
        self.assertFalse(pos["negative_lift"])
        self.assertFalse(pos["ceiling_warning"])
        self.assertEqual(pos["latency_delta_seconds"], 4.0)

        neg = slb.compute_lift(
            [{"checks": [1, 1], "seconds": 5.0},
             {"checks": [1, 1], "seconds": 6.0},
             {"checks": [1, 1], "seconds": 5.0}],
            [{"checks": [1, 0], "seconds": 8.0},
             {"status": "timeout", "seconds": 240.0},
             {"checks": [1, 0], "seconds": 7.0}],
        )
        self.assertTrue(neg["negative_lift"])
        self.assertTrue(neg["ceiling_warning"])
        self.assertEqual(neg["treatment_timeouts"], 1)

    def test_validate_report_enforces_locked_model_and_detects_staleness(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = _make_fake_skill(root, "demo-skill", "# v1\n")
            fp = slb.skill_fingerprint(root, "demo-skill")
            report = {
                "schema": 1,
                "attempts": 3,
                "pairs": [{
                    "skill_id": "demo-skill",
                    "task_id": "hard-task-1",
                    "control_model": "gemini-carbon-low",
                    "treatment_model": "gemini-carbon-low",
                    "control_sha256": "a" * 64,
                    "treatment_sha256": "b" * 64,
                    "skill_sha256": fp["sha256"],
                    "control_runs": [{"checks": [0, 1], "seconds": 10.0}] * 3,
                    "treatment_runs": [{"checks": [1, 1], "seconds": 12.0}] * 3,
                }],
            }
            self.assertEqual(slb.validate_report(root, report), [])

            (folder / "SKILL.md").write_text("# v2 modified\n", encoding="utf-8")
            self.assertEqual(slb.validate_report(root, report), ["demo-skill"])

            bad = dict(report, pairs=[dict(report["pairs"][0], treatment_model="other-model")])
            with self.assertRaises(ValueError):
                slb.validate_report(root, bad)

            too_few = dict(report, attempts=1)
            with self.assertRaises(ValueError):
                slb.validate_report(root, too_few)


if __name__ == "__main__":
    unittest.main()
