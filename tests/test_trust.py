"""Trust reports are content-bound scanner observations, not installation approvals."""
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest

from scripts.scan_trust import scope, summarize
from vas_core import trust

ROOT = Path(__file__).resolve().parents[1]


class TrustTests(unittest.TestCase):
    def test_snapshot_matches_requested_scope_and_contains_no_raw_payload(self):
        rows = trust.load(ROOT)
        self.assertEqual(set(rows), set(scope()))
        for sid, row in rows.items():
            self.assertEqual(set(row), {"digest","date","score","recommendation","coverage","inspected",
                                        "total","scripts","findings","rules","limits","categories"})
            self.assertRegex(row["digest"], "^[0-9a-f]{64}$")
            self.assertTrue(0 <= row["score"] <= 100, sid)
            self.assertIn(trust.status(row), trust.LABELS)
            self.assertNotIn("/Users/", json.dumps(row))
            self.assertNotIn("/tmp/", json.dumps(row))

    def test_stale_or_unavailable_scans_cannot_show_scores(self):
        row = {"digest":"old","score":0}
        self.assertEqual(trust.current(row,"new"), {"status":"stale"})
        self.assertEqual(trust.current(None,"new"), {"status":"unscanned"})

    def test_all_files_and_modes_are_bound(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            source = folder / "SKILL.md"
            source.write_text("hello")
            initial = trust.installed_digest(folder)
            (folder / "extra").write_text("changed")
            self.assertNotEqual(initial, trust.installed_digest(folder))
            self.assertNotEqual(trust.digest([dict(path="a",sha256="1",executable=False)]),
                                trust.digest([dict(path="a",sha256="1",executable=True)]))

    def test_rejects_failed_suppressed_and_nonstatic_scans(self):
        raw = {"metadata":{"llm_requested":False,"skillspector_version":trust.VERSION,"inference_usage":[],
                           "has_executable_scripts":False}, "execution_successful":True,
               "skill":{"scanned_at":"2026-12-20T00:00:00+00:00"},"vas_digest":"123",
               "risk_assessment":{"score":10,"recommendation":"SAFE"},
               "analysis_completeness":{"status":"complete","is_complete":True,"total_components":1,
                                        "fully_inspected_files":1,"ledger_exceptions":[]},
               "issues":[{"id":"AS1","severity":"HIGH","category":"Test","text":"PRIVATE TEST"}],"suppressed_count":0}
        row = summarize(raw)
        self.assertNotIn("PRIVATE TEST", str(row))
        self.assertEqual(trust.status(row), "review")
        self.assertEqual(trust.status(dict(row,coverage="partial")), "partial")
        self.assertEqual(trust.status(dict(row,recommendation="DO_NOT_INSTALL")), "hold")
        for key, value in [("llm_requested", True), ("execution_successful",False), ("suppressed_count",1)]:
            bad = deepcopy(raw)
            (bad["metadata"] if key=="llm_requested" else bad)[key] = value
            with self.assertRaises(ValueError):
                summarize(bad)

    def test_namespaced_skill_publishes_matching_json_report_and_link(self):
        from scripts.site_builder import trust as site_trust

        sid = "blender-skills/blender-director"
        entry = {
            "digest": "0" * 64,
            "date": "2026-12-21",
            "score": 0,
            "recommendation": "SAFE",
            "coverage": "complete",
            "inspected": 1,
            "total": 1,
            "scripts": False,
            "findings": {},
            "categories": [],
            "rules": [],
            "limits": [],
        }
        entry["status"] = trust.status(entry)
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory)
            site_trust.publish(
                out, {sid: entry}, total=1, versions={}, analytics="",
                shell=lambda **kw: kw["body_html"],
            )
            report_file = out / "api/trust/blender-skills/blender-director.json"
            self.assertTrue(report_file.is_file())
            self.assertEqual(json.loads(report_file.read_text())["skill"], sid)
            html = (out / "trust/index.html").read_text()
            self.assertIn('href="../api/trust/blender-skills/blender-director.json"', html)
