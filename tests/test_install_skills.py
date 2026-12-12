"""Install a sample commit into temporary destinations. Never touch host discovery."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class InstallTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="skill installer ")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.repo = self.root / "repository"
        self.dest = self.root / "user skills"
        self.env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        for key in ("GIT_DIR", "GIT_INDEX_FILE", "GIT_WORK_TREE"):
            self.env.pop(key, None)
        self.cli = self.repo / "scripts/install_skills.py"
        self.cli.parent.mkdir(parents=True)
        shutil.copyfile(ROOT / "scripts/install_skills.py", self.cli)
        self.git("init", "-q")
        for name in ("first", "second"):
            folder = self.repo / name
            folder.mkdir()
            (folder / "SKILL.md").write_text(f"---\nname: {name}\ndescription: Test skill\n---\n")
        self.tool = self.repo / "first/run.sh"
        self.tool.write_text("#!/bin/sh\nexit 0\n")
        self.tool.chmod(0o755)
        self.git("add", "first", "second")
        self.commit()
        self.sha = self.git("rev-parse", "HEAD").strip()
        (self.repo / "first/node_modules").mkdir()
        (self.repo / "first/node_modules/extra").write_text("untracked")
        self.tool.write_text("working copy")

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.repo, env=self.env, text=True)

    def commit(self):
        self.git("-c", "user.email=test@example.invalid", "-c", "user.name=Fixture", "commit", "-qm", "fixture")

    def call(self, *args, expected=0):
        result = subprocess.run([sys.executable, self.cli, "--dest", self.dest, *args],
                                cwd=self.root, env=self.env, text=True, capture_output=True)
        self.assertEqual(result.returncode, expected, result.stderr + result.stdout)
        return result.stdout

    def test_preview_install_and_repeat(self):
        self.assertIn("dry run", self.call())
        self.assertFalse(self.dest.exists())
        self.git("add", "first/run.sh")
        self.commit()
        self.call("--rev", self.sha, "first", "--apply")
        self.assertFalse((self.dest / "second").exists())
        self.assertFalse((self.dest / "first/node_modules").exists())
        copy = self.dest / "first/run.sh"
        self.assertEqual(copy.read_text(), "#!/bin/sh\nexit 0\n")
        self.assertTrue(os.access(copy, os.X_OK))
        inode = copy.stat().st_ino
        self.assertIn("unchanged first", self.call("first", "--rev", self.sha, "--apply"))
        self.assertEqual(inode, copy.stat().st_ino)

    def test_conflicts_block_whole_install_without_deleting_local_files(self):
        self.call("first", "--apply")
        folder = self.dest / "first"
        (folder / "run.sh").write_text("local")
        (folder / "stale").write_text("keep")
        (folder / "SKILL.md").unlink()
        out = self.call("--apply", expected=2)
        for kind in ("different run.sh", "extra stale", "missing SKILL.md"):
            self.assertIn(kind, out)
        self.assertFalse((self.dest / "second").exists())
        self.assertEqual((folder / "run.sh").read_text(), "local")
        self.assertEqual((folder / "stale").read_text(), "keep")

    def test_no_symlinked_sources_destinations_or_path_arguments(self):
        self.dest.mkdir()
        (self.dest / "first").symlink_to(self.repo / "second", target_is_directory=True)
        self.call("--apply", expected=2)
        self.call("../second", "--apply", expected=1)
        (self.repo / "second/link").symlink_to(self.tool)
        self.git("add", "second/link")
        self.commit()
        self.call("second", "--apply", expected=1)
        self.assertFalse((self.dest / "second").exists())
