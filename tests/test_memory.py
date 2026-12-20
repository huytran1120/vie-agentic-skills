import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from unittest import TestCase

from vas_core.memory import select_rules

ROOT = Path(__file__).resolve().parents[1]


class MemoryTests(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.project = self.root / "one/project"
        self.project.mkdir(parents=True)
        self.store = self.root / "private/memory.json"

    def command(self, action, *args, project=None, ok=True):
        result = subprocess.run(
            [str(ROOT / "vas"), "memory", action, "--project", str(project or self.project),
             "--store", str(self.store), *map(str, args)], capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, ok, result.stderr)
        return result.stdout if ok else result.stderr

    def test_same_name_projects_and_private_export(self):
        other = self.root / "two/project"
        other.mkdir(parents=True)
        self.command("add", "build", "--text", "Use local build", "--source", "review")
        self.assertIn("Use local build", self.command("list"))
        self.assertNotIn("Use local build", self.command("list", project=other))
        output = self.root / "context.json"
        self.command("export", "--format", "json", "--output", output)
        self.assertNotIn(str(self.project), output.read_text())
        packet = json.loads(output.read_text())
        self.assertEqual(packet["rules"][0]["source"], "review")
        preview = self.command("import", output, project=other)
        token = preview.split("Review token: ")[1].strip()
        self.assertEqual(self.command("list", project=other), "")
        self.command("import", output, "--approve", "build", "--token", token, project=other)
        self.assertIn("Use local build", self.command("list", project=other))

    def test_workflow_task_from_canonical_id(self):
        self.command("add", "design", "--text", "Use system fonts", "--source", "review",
                     "--task", "frontend-design")
        self.assertEqual(self.command("preview"), "")
        flow = self.root / "flow.json"
        flow.write_text(json.dumps({"schema": "vas-workflow", "version": 1, "target": "codex",
                                    "title": "Website", "language": "en",
                                    "steps": [{"skill": "frontend-design", "task": "Design it"}]}))
        self.assertIn("Use system fonts", self.command("preview", "--workflow", flow))

    def test_conflict_requires_selection(self):
        for text, extra in (("Use A", []), ("Use B", ["--personal"])):
            self.command("add", "choice", "--text", text, "--source", "review", *extra)
        error = self.command("preview", ok=False)
        self.assertIn("Use A", error)
        self.assertIn("Use B", error)
        self.assertNotIn("Use B", self.command("preview", "--select", "project:choice"))

    def test_thirty_labeled_selection_cases(self):
        cases = [
            ("active today", True, "2026-12-20", None, set(), True),
            ("active forever", True, None, None, set(), True),
            ("right task", True, None, "design", {"design"}, True),
            ("right from several", True, None, "design", {"design", "video"}, True),
            ("active future", True, "2027-01-01", None, set(), True),
            ("disabled", False, None, None, set(), False),
            ("disabled matching", False, None, "design", {"design"}, False),
            ("expired", True, "2026-12-19", None, set(), False),
            ("expired matching", True, "2026-12-19", "design", {"design"}, False),
            ("wrong task", True, None, "design", {"video"}, False),
            ("missing task", True, None, "design", set(), False),
            ("disabled future", False, "2027-01-01", None, set(), False),
            ("expired year", True, "2025-12-20", None, set(), False),
            ("wrong task future", True, "2027-01-01", "design", {"video"}, False),
            ("future matching", True, "2027-01-01", "design", {"design"}, True),
        ]
        for scope in ("project", "personal"):
            for label, active, expiry, task, tasks, expected in cases:
                with self.subTest(scope=scope, case=label):
                    rule = {"id": "sample", "text": "Example", "priority": 0,
                            "active": active, "expires": expiry, "task": task}
                    mapping = {"sample": rule}
                    result = select_rules(mapping if scope == "personal" else {},
                                          mapping if scope == "project" else {}, tasks,
                                          [], [], "2026-12-20")
                    self.assertEqual(bool(result), expected)
