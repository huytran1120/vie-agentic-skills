import os
import json
from pathlib import Path
from types import SimpleNamespace
import unittest

from cases import HOLDOUT, TRAIN, findings, mutate, score
from run import offline


class LabTests(unittest.TestCase):
    def test_mutation(self):
        html = '<html lang="vi"><p lang="vi">'
        self.assertEqual(mutate(html, "language"), '<html lang="xx"><p lang="vi">')
        with self.assertRaises(ValueError):
            mutate(html, "anchor")

    def test_rules(self):
        doc = SimpleNamespace(nodes=[("html", {"lang": "vi"}), ("a", {"href": "#%41"})],
                              prose_covers=[{"images": [({"alt": " "},)]}])
        self.assertEqual(findings(doc, "en"), {"language", "anchor", "alt"})
        doc.nodes.append(("h2", {"id": "A"}))
        doc.prose_covers[0]["images"][0][0]["alt"] = "Bìa"
        self.assertFalse(findings(doc, "vi"))

    def test_score(self):
        rows = [("vi/clean", False, {"alt"}), ("vi/alt", False, {"alt"}),
                ("en/canonical", True, set())]
        self.assertEqual(score(rows, [])["missed"], ["vi/alt"])
        self.assertEqual(score(rows, ["alt"])["false_alarms"], ["vi/clean"])

    def test_guard(self):
        for event in ("socket.connect", "subprocess.Popen", "socket.getaddrinfo"):
            with self.assertRaises(RuntimeError):
                offline(event, ())

    def test_snapshot(self):
        self.assertTrue(TRAIN.keys().isdisjoint(HOLDOUT))
        path = Path(os.getenv("VAS_LAB_REPORT", Path(__file__).with_name("results.json")))
        verify(json.loads(path.read_text()), self)


def verify(report, test):
    test.assertEqual(report["failed"], 0)
    for mode in ("agg", "seq"):
        test.assertEqual([t["library_entries_before"][mode] for t in report["tasks"]], [0, 1])
        for name, expected in (("base", 9), (mode, 27)):
            rows = report["holdout"][name]
            test.assertEqual(set(rows), set(HOLDOUT))
            test.assertEqual(sum(r["passed"] for r in rows.values()), expected)
            for row in rows.values():
                test.assertEqual(row["cases"], 11)
                test.assertFalse(row["false_alarms"])
                if name == mode:
                    test.assertEqual(set(row["missed"]), {"vi/og_title", "en/og_title"})
