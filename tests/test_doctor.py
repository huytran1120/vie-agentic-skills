"""Exercise Doctor through the same CLI used by external projects."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CLI = [sys.executable, "-B", str(ROOT / "vas.py")]


class DoctorTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name).resolve() / "my project"
        self.project.mkdir()
        self.dest = self.project / ".codex/skills"

    def doctor(self, *args, status=0):
        result = subprocess.run([*CLI, "doctor", "--json", *args], cwd=self.project,
                                text=True, capture_output=True)
        self.assertEqual(result.returncode, status, result.stderr)
        return json.loads(result.stdout)

    def test_empty_project_stays_empty(self):
        data = self.doctor("--strict")
        self.assertEqual(data["root"], str(self.project))
        for key in ("skills", "packs", "issues", "folders", "instructions", "stack"):
            self.assertFalse(data[key])
        self.assertEqual(list(self.project.iterdir()), [])

    def test_stack_evidence_and_no_execution(self):
        (self.project / "package.json").write_text(json.dumps({
            "dependencies": {"next": "*", "react": "*"},
            "scripts": {"test": "touch ran"},
            "devDependencies": {"@playwright/test": "*"}}))
        (self.project / ".env").write_text("SECRET=private-value")
        (self.project / "next.config.js").write_text("throw Error()")
        (self.project / "CLAUDE.md").write_text("private-value")
        (self.project / "pyproject.toml").write_text('[project]\ndependencies = ["fastapi>=0.1"]')
        (self.project / "Dockerfile").touch()
        before = {f.name: f.read_bytes() for f in self.project.iterdir()}
        # Deny sockets and child processes within the CLI, including any accidental package scripts.
        guard = """
import runpy, sys
def offline(event, args):
    if event.startswith(('socket.', 'subprocess.', 'os.system', 'os.exec', 'os.posix_spawn')):
        raise AssertionError(event)
sys.addaudithook(offline)
sys.path.insert(0, sys.argv.pop(1))
sys.argv.pop(0)
runpy.run_path(sys.argv[0], run_name='__main__')
"""
        output = subprocess.check_output([sys.executable, "-B", "-c", guard, str(ROOT),
                                          *CLI[2:], "doctor", str(self.project), "--json"], cwd=ROOT, text=True)
        report = json.loads(output)
        self.assertEqual(set(report["packs"]), {"frontend-ui", "backend-api", "devops-cloud"})
        self.assertIn("next.config.js", report["skills"]["nextjs-best-practices"])
        self.assertIn("playwright", report["skills"])
        self.assertEqual(report["instructions"], ["CLAUDE.md"])
        self.assertNotIn("private-value", output)
        self.assertEqual(before, {f.name: f.read_bytes() for f in self.project.iterdir()})
        vi = subprocess.check_output([*CLI, "doctor", str(self.project), "--lang", "vi", "--explain"],
                                     cwd=ROOT, text=True)
        self.assertIn("Gợi ý", vi)
        self.assertIn("package.json → dependencies.next", vi)

    def test_target_pack_and_modified_copy(self):
        (self.project / "next.config.ts").touch()
        subprocess.run([*CLI, "install", "--pack", "frontend-ui", "--target", "codex", "--mode", "copy"],
                       cwd=self.project, capture_output=True, check=True)
        report = self.doctor("--target", "codex", "--strict")
        self.assertNotIn("frontend-ui", report["packs"])
        self.assertNotIn("nextjs-best-practices", report["skills"])
        self.assertIn("frontend-ui", self.doctor()["packs"])
        copy = self.dest / "nextjs-best-practices/SKILL.md"
        copy.write_text("my custom instructions")
        data = self.doctor("--target", "codex", "--strict", status=1)
        self.assertEqual([i["code"] for i in data["issues"]], ["copy-differs"])
        self.assertEqual(copy.read_text(), "my custom instructions")
        self.assertNotIn("nextjs-best-practices", data["skills"])

    def test_broken_link_and_missing_install(self):
        subprocess.run([*CLI, "install", "seo", "watch", "--target", "codex"],
                       cwd=self.project, capture_output=True, check=True)
        self.assertFalse(self.doctor()["issues"])
        (self.dest / "seo").unlink()
        link = self.dest / "watch"
        link.unlink()
        link.symlink_to("missing")
        report = self.doctor()
        self.assertEqual({i["code"] for i in report["issues"]}, {"broken-link", "missing-skill"})
        self.assertTrue(link.is_symlink())

    def test_trust_checks_every_installed_file_and_does_not_run_the_scanner(self):
        subprocess.run([*CLI, "install", "frontend-design", "--target", "codex", "--mode", "copy"],
                       cwd=self.project, capture_output=True, check=True)
        key = ".codex/skills/frontend-design"
        self.assertIn("score", self.doctor()["trust"][key])
        (self.dest / "frontend-design/new.txt").write_text("local edit")
        self.assertEqual(self.doctor()["trust"][key], {"status": "stale"})

    def test_bad_receipt_and_configs(self):
        self.dest.mkdir(parents=True)
        (self.dest / ".vas-manifest.json").write_text('{"seo":{"mode":"copy","target_name":"../x"}}')
        (self.project / "package.json").write_text("invalid")
        (self.project / "AGENTS.md").touch()
        (self.project / "vercel.json").touch()
        report = self.doctor("--target", "codex", "--strict", status=1)
        self.assertEqual({i["code"] for i in report["issues"]},
                         {"unreadable-config", "empty-instructions", "invalid-manifest"})
        self.assertFalse(report["skills"])

    def test_receipt_conflicts_and_wrong_link_destination(self):
        self.dest.mkdir(parents=True)
        (self.dest / "watch").symlink_to(ROOT / "skills/seo", target_is_directory=True)
        (self.dest / "seo").mkdir()
        receipt = {
            "watch": {"mode": "link"},
            "other/watch": {"mode": "link"},
            "seo": {"mode": "link"},
        }
        (self.dest / ".vas-manifest.json").write_text(json.dumps(receipt))
        report = self.doctor("--target", "codex", "--strict", status=1)
        self.assertEqual({issue["code"] for issue in report["issues"]},
                         {"duplicate-owner", "mode-mismatch", "wrong-link"})

    def test_partial_pack_and_unmanaged_skill(self):
        (self.project / "Dockerfile").touch()
        (self.project / ".github/workflows").mkdir(parents=True)
        (self.project / ".github/workflows/build.yml").touch()
        (self.dest / "docker-expert").mkdir(parents=True)
        (self.dest / "docker-expert/SKILL.md").write_text("Custom local skill")
        report = self.doctor("--target", "codex", "--strict")
        pack = report["packs"]["devops-cloud"]
        self.assertEqual(len(pack["missing"]), 4)
        self.assertNotIn("docker-expert", report["skills"])
        self.assertIn("github-actions", report["skills"])
        self.assertEqual(len(pack["evidence"]), 2)

    def test_skip_external_paths_and_nested_dependencies(self):
        other = self.project.parent
        (other / "package.json").write_text('{"dependencies":{"next":"*"}}')
        (self.project / "package.json").symlink_to(other / "package.json")
        (self.project / ".codex").symlink_to(other, target_is_directory=True)
        (self.project / "node_modules/react").mkdir(parents=True)
        (self.project / "node_modules/react/Dockerfile").touch()
        report = self.doctor("--target", "codex")
        self.assertEqual([i["code"] for i in report["issues"]], ["linked-directory"])
        self.assertFalse(report["packs"])
        self.assertNotIn("Next.js", report["stack"])

    def test_invalid_path_fails_without_creating_it(self):
        result = subprocess.run([*CLI, "doctor", "nonexistent"], cwd=self.project, capture_output=True)
        self.assertEqual(result.returncode, 1)
        self.assertNotIn(b"Traceback", result.stderr)
        self.assertFalse((self.project / "nonexistent").exists())
