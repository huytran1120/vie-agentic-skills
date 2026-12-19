import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from arena_benchmark import cases, brief


class BenchmarkTests(unittest.TestCase):
    def test_inputs(self):
        matrix = list(cases())
        self.assertEqual(len(set(matrix)), 30)
        self.assertEqual({a for _, a in matrix}, {'codex','claude','antigravity'})
        self.assertEqual(len({brief(t) for t, _ in matrix}), 10)
        self.assertIn("footage/", brief("video-creator"))

    def test_report(self):
        from site_builder.benchmark import validate, totals
        from site_builder.arena import CRITERIA
        folder = ROOT / "data/arena-benchmark"
        data = json.loads((folder / "results.json").read_text())
        validate(folder, data, CRITERIA)
        expected = {"results.json"}
        for slug, task in data["tasks"].items():
            expected.add(slug + ".txt")
            for agent, run in task["runs"].items():
                for key, ext in (("source", "txt"), ("preview", "jpg")):
                    if run.get(key):
                        expected.add(f"{slug}-{agent}.{ext}")
        self.assertEqual(expected, {f.name for f in folder.iterdir() if not f.name.startswith('.')})
        count, scores = totals(data)
        self.assertTrue(0 < count <= 10)
        for score, seconds in scores.values():
            self.assertTrue(0 <= score <= 4 * count and seconds > 0)

    def test_corrupt_or_mismatched_evidence_is_rejected(self):
        from site_builder.benchmark import validate
        from site_builder.arena import CRITERIA
        folder = ROOT / "data/arena-benchmark"
        for key, bad in (("checks", [1, 0, 1, 2]), ("checks", [1, 0, 1]),
                         ("seconds", -1), ("source", "changed"), ("prompt_sha256", "different")):
            report = json.loads((folder / "results.json").read_text())
            report["tasks"]["frontend"]["runs"]["codex"][key] = bad
            with self.assertRaises(ValueError, msg=key):
                validate(folder, report, CRITERIA)

    def test_render_private_data_isolation(self):
        from site_builder.benchmark import render
        data = json.loads((ROOT / "data/arena-benchmark/results.json").read_text())
        data["tasks"]["frontend"]["runs"]["claude"]["vi"] = "<script>bad()</script>"
        for lang in ("vi", "en"):
            page = render(data, lang, "../../")
            self.assertEqual(page.count("<article>"), 30)
            self.assertEqual(page.count("<li>"), 120)
            self.assertNotIn("<script>", page)
            self.assertNotIn("localStorage", page)

    def test_only_shared_tasks_count(self):
        from site_builder.benchmark import totals, NAMES
        def task(checks, seconds):
            return {"runs": {key: {"checks": checks, "seconds": seconds} for key in NAMES}}
        data = {"tasks": {"a": task([1, 1, 1, 1], 10), "b": task([0, 0, 0, 0], 20),
                          "c": task([1, 1, 1, 1], 200)}}
        data["tasks"]["c"]["runs"]["claude"]["checks"] = None
        self.assertEqual(totals(data), (2, {a: (4, 15) for a in NAMES}))
