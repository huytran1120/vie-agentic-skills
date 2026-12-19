import os
import json
from pathlib import Path
from types import SimpleNamespace
import unittest

from cases import HOLDOUT, TRAIN, load_checker, findings, mutate, score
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
    preview = report["preview"]
    test.assertEqual(len(set(preview["slugs"])), 30)
    test.assertEqual(preview["clean"], 60)
    test.assertFalse(preview["missed"])
    test.assertFalse(preview["false_alarms"])
    test.assertEqual(preview["detected"], dict.fromkeys(
        ("language", "alt", "anchor", "og:title", "og:type", "og:description", "og:image", "og:url"), 60))
    for name in ("base", "agg", "seq"):
        rows = report["holdout"][name]
        test.assertEqual(set(rows), set(HOLDOUT))
        for row in rows.values():
            test.assertEqual(row["cases"], 11)
            test.assertEqual(row["passed"], 11)
        if name != "base":
            test.assertEqual(report["policies"][name], [])
            for task in report["training"][name].values():
                test.assertEqual(task["base"]["passed"], task["base"]["cases"])


class PreviewTests(unittest.TestCase):
    def setUp(self):
        self.checker = load_checker()
        self.url = "https://example.org/blog/a/"
        self.tags = [("meta", {"property": key, "content": value}) for key, value in {
            "og:title": "ABC", "og:description": "XYZ", "og:type": "article",
            "og:url": self.url, "og:image": self.url + "a.jpg"}.items()]
        self.doc = SimpleNamespace(title=["ABC"], metadata={"description": "XYZ"},
            nodes=[("html", {"lang": "vi"}), ("a", {"href": "#%41"}),
                   ("h2", {"id": "A"}), ("a", {"href": "/other/#B"}), *self.tags],
            prose_covers=[{"images": [({"alt": "ABC", "src": "a.jpg?v=123"},)]}])

    def check(self):
        self.checker.check_preview(self.doc, "vi", self.url)

    def test_fragments(self):
        self.check()
        self.doc.nodes.append(("a", {"href": self.url + "#missing"}))
        with self.assertRaisesRegex(ValueError, "missing anchor"):
            self.check()

    def test_duplicate(self):
        self.doc.nodes.append(self.tags[0])
        with self.assertRaisesRegex(ValueError, "og:title"):
            self.check()

    def test_wrong_content(self):
        for _, attrs in self.tags:
            original = attrs["content"]
            attrs["content"] = "wrong"
            with self.assertRaisesRegex(ValueError, attrs["property"]):
                self.check()
            attrs["content"] = original

    def test_blank_alt(self):
        self.doc.prose_covers[0]["images"][0][0]["alt"] = "  "
        with self.assertRaisesRegex(ValueError, "cover alt"):
            self.check()
