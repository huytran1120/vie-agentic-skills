from test_memory import MemoryTests
from unittest import TestCase


class MemorySyncTests(TestCase):
    setUp = MemoryTests.setUp
    command = MemoryTests.command

    def prepare(self):
        self.command("add", "build", "--text", "Run local tests", "--source", "review")
        target = self.project / "AGENTS.md"
        target.write_bytes(b"# Existing\r\nKeep this.\r\n")
        return target

    def token(self):
        return self.command("sync", "--dry-run").split("Preview token: ")[1].strip()

    def test_preview_change_idempotence_and_exact_restore(self):
        target = self.prepare()
        before = target.read_bytes()
        token = self.token()
        self.assertEqual(target.read_bytes(), before)
        self.command("sync", "--apply", token)
        self.assertTrue(target.read_bytes().startswith(before))
        self.assertIn(b"Run local tests", target.read_bytes())
        self.assertIn("No change", self.command("sync"))
        self.command("undo")
        self.assertEqual(target.read_bytes(), before)

    def test_reject_external_edit_at_apply_and_undo(self):
        target = self.prepare()
        token = self.token()
        target.write_bytes(b"New external text")
        self.command("sync", "--apply", token, ok=False)
        self.command("sync", "--apply", self.token())
        target.write_bytes(target.read_bytes() + b"New external text")
        self.command("undo", ok=False)
        self.assertTrue(target.read_bytes().endswith(b"New external text"))

    def test_refuse_symlink_target(self):
        target = self.prepare()
        token = self.token()
        target.unlink()
        external = self.root / "private-file"
        external.write_text("Private")
        target.symlink_to(external)
        self.command("sync", "--apply", token, ok=False)
        self.assertEqual(external.read_text(), "Private")

    def test_undo_removes_only_newly_created_agent_file(self):
        self.command("add", "build", "--text", "Run local tests", "--source", "review")
        target = self.project / "CLAUDE.md"
        preview = self.command("sync", "--target", "claude")
        token = preview.split("Preview token: ")[1].strip()
        self.command("sync", "--target", "claude", "--apply", token)
        self.assertIn(b"Run local tests", target.read_bytes())
        self.command("undo", "--target", "claude")
        self.assertFalse(target.exists())
