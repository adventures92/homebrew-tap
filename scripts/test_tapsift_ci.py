"""Offline detection checks; no Homebrew installs or network requests."""

import contextlib
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from tapsift_ci import has_formula


class FormulaScopeTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix="tap-ci-test-")
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
        self.env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
                        GIT_AUTHOR_NAME="Fixture", GIT_AUTHOR_EMAIL="fixture@example.invalid",
                        GIT_COMMITTER_NAME="Fixture", GIT_COMMITTER_EMAIL="fixture@example.invalid")
        self.git("init", "--quiet", "-b", "develop")

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root, env=self.env,
                                       stderr=subprocess.PIPE, text=True, timeout=10).strip()

    def detect(self, base=""):
        with contextlib.chdir(self.root):
            return has_formula(base)

    def formula(self):
        (self.root / "Formula").mkdir(exist_ok=True)
        path = self.root / "Formula/tapsift.rb"
        path.write_text("class Tapsift < Formula\nend\n")
        return path

    def commit(self):
        self.git("add", ".")
        self.git("commit", "--quiet", "--allow-empty", "-m", "tap CI fixture")
        return self.git("rev-parse", "HEAD")

    def test_bootstrap_has_no_installation_claim(self):
        base = self.commit()
        self.assertFalse(self.detect())
        self.assertFalse(self.detect("0" * 40))
        self.assertFalse(self.detect(base))

    def test_existing_regular_formula_is_checked(self):
        self.formula()
        self.assertTrue(self.detect())

    def test_present_formula_still_requires_available_base_history(self):
        self.formula()
        with self.assertRaisesRegex(ValueError, "unavailable"):
            self.detect("f" * 40)

    def test_non_directory_formula_parent_is_not_bootstrap(self):
        (self.root / "Formula").write_text("invalid parent fixture\n")
        with self.assertRaisesRegex(ValueError, "directory"):
            self.detect()

    def test_other_formula_is_preserved_and_not_selected(self):
        (self.root / "Formula").mkdir()
        other = self.root / "Formula/other.rb"
        other.write_text("unrelated fixture\n")
        self.assertFalse(self.detect(self.commit()))
        self.assertEqual(other.read_text(), "unrelated fixture\n")

    def test_removing_formula_from_base_is_rejected(self):
        path = self.formula()
        base = self.commit()
        path.unlink()
        with self.assertRaisesRegex(ValueError, "removing"):
            self.detect(base)

    def test_unknown_or_invalid_base_is_not_bootstrap(self):
        with self.assertRaisesRegex(ValueError, "unavailable"):
            self.detect("f" * 40)
        with self.assertRaisesRegex(ValueError, "full base"):
            self.detect("main;command")

    def test_file_and_directory_symlinks_are_rejected(self):
        path = self.formula()
        path.unlink()
        path.symlink_to("missing")
        with self.assertRaisesRegex(ValueError, "symlinks"):
            self.detect()
        path.unlink()
        path.parent.rmdir()
        path.parent.symlink_to("missing", target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "symlinks"):
            self.detect()

    def test_directory_or_oversized_formula_is_rejected(self):
        path = self.formula()
        path.write_bytes(b"x" * ((1 << 20) + 1))
        with self.assertRaisesRegex(ValueError, "regular"):
            self.detect()
        path.unlink()
        path.mkdir()
        with self.assertRaisesRegex(ValueError, "regular"):
            self.detect()


if __name__ == "__main__":
    unittest.main()
