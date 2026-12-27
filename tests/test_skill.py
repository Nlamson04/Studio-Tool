"""Use a disposable profile for every skill test, including the installer's CLI."""

from contextlib import ExitStack
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

from installer import install, skill


class SkillTest(unittest.TestCase):
    def setUp(self):
        space = tempfile.TemporaryDirectory()
        self.addCleanup(space.cleanup)
        self.base = Path(space.name)
        self.root = self.base / "Studio thử"
        self.home = self.base / "New User"
        self.src = self.root / "skills" / skill.NAME
        shutil.copytree(install.ROOT / "skills" / skill.NAME, self.src)
        self.dst = self.home / ".agents" / "skills" / skill.NAME
        self.backups = self.home / ".agents" / "backups"
        home = patch.object(Path, "home", return_value=self.home)
        home.start()
        self.addCleanup(home.stop)
        self.messages = []

    def install(self):
        return skill.install(self.root, self.messages.append)

    def test_install_and_repeat(self):
        self.assertEqual(self.install(), self.dst)
        for name in skill.FILES:
            self.assertEqual((self.src / name).read_bytes(), (self.dst / name).read_bytes())
        self.assertEqual((self.dst / "studio-root.txt").read_text("utf-8"), str(self.root.resolve()))
        (self.dst / "notes.txt").write_text("keep")
        self.install()
        self.assertFalse(self.backups.exists())
        self.assertEqual((self.dst / "notes.txt").read_text(), "keep")
        skill.check(self.root, self.messages.append)

    def test_changed_checkout_backs_up_previous_skill(self):
        self.install()
        (self.dst / "notes.txt").write_text("custom")
        other = self.base / "Studio B"
        shutil.copytree(self.root, other)
        skill.install(other, self.messages.append)
        (backup,) = self.backups.iterdir()
        self.assertEqual((backup / "notes.txt").read_text(), "custom")
        self.assertEqual((backup / skill.MARKER).read_text("utf-8"), str(self.root.resolve()))
        skill.check(other, self.messages.append)
        with self.assertRaises(RuntimeError):
            skill.check(self.root, self.messages.append)

    def test_incomplete_source_keeps_installed_skill(self):
        self.install()
        (self.src / "agents/openai.yaml").unlink()
        with self.assertRaises(FileNotFoundError):
            self.install()
        self.assertTrue((self.dst / "agents/openai.yaml").is_file())
        self.assertFalse(self.backups.exists())

    def test_failed_replacement_restores_local_edits(self):
        self.install()
        (self.dst / "SKILL.md").write_text("personal edit")
        rename = Path.rename

        def fail_activation(path, target):
            if path.parent.name.startswith(".fx-stage-"):
                raise PermissionError("simulated failure")
            return rename(path, target)

        with patch.object(Path, "rename", fail_activation), self.assertRaises(PermissionError):
            self.install()
        self.assertEqual((self.dst / "SKILL.md").read_text(), "personal edit")

    def run_cli(self, *args):
        # Exercise the real option handling and skill install. Skip costly engine setup.
        with ExitStack() as stack:
            for name in ("preflight", "tools", "vc_runtime", "engines", "studio", "run", "audit"):
                stack.enter_context(patch.object(install, name))
            stack.enter_context(patch.object(install, "ROOT", self.root))
            stack.enter_context(patch.object(install, "log", self.messages.append))
            stack.enter_context(patch.object(install, "plan", return_value=["cpu"]))
            stack.enter_context(
                patch.object(install, "setup_ai", return_value=dict(name="CPU", backend="cpu"))
            )
            models = stack.enter_context(patch.object(install, "models"))
            stack.enter_context(patch.object(sys, "argv", ["install.py", *args]))
            install.main()
            return models

    def test_default_and_no_models_both_install_skill(self):
        self.run_cli().assert_called_once()
        skill.check(self.root, self.messages.append)
        (self.dst / skill.MARKER).unlink()
        self.run_cli("--no-models").assert_not_called()
        skill.check(self.root, self.messages.append)

    def test_plan_check_and_opt_out_never_write_the_skill(self):
        self.run_cli("--plan")
        self.run_cli("--no-skill", "--no-models")
        self.run_cli("--check", "--no-models", "--no-skill")
        with self.assertRaises(RuntimeError):
            self.run_cli("--check", "--no-models")
        self.assertFalse(self.home.exists())

    def test_no_success_on_skill_failure(self):
        with patch.object(skill, "install", side_effect=PermissionError), self.assertRaises(
            PermissionError
        ):
            self.run_cli()
        self.assertFalse(any("ĐÃ CÀI XONG" in line for line in self.messages))
