"""Determine whether TapSift formula checks can run; reject removal and unsafe paths."""

import argparse
from pathlib import Path
import re
import subprocess


def has_formula(base_sha=""):
    if base_sha and not re.fullmatch(r"[0-9a-f]{40}", base_sha):
        raise ValueError("expected a full base commit SHA")
    formula = Path("Formula/tapsift.rb")
    if formula.parent.is_symlink() or formula.is_symlink():
        raise ValueError("TapSift formula paths must not be symlinks")
    if formula.parent.exists() and not formula.parent.is_dir():
        raise ValueError("TapSift formula parent must be a directory")
    if base_sha and base_sha != "0" * 40:
        commit = subprocess.run(["git", "cat-file", "-e", f"{base_sha}^{{commit}}"],
                                capture_output=True, timeout=10)
        if commit.returncode:
            raise ValueError("base commit is unavailable; cannot verify formula removal")
    if formula.exists():
        if not formula.is_file() or formula.stat().st_size > 1 << 20:
            raise ValueError("expected a bounded regular TapSift formula")
        return True
    if base_sha and base_sha != "0" * 40:
        prior = subprocess.run(["git", "cat-file", "-e", f"{base_sha}:Formula/tapsift.rb"],
                               capture_output=True, timeout=10)
        if prior.returncode == 0:
            raise ValueError("removing the published TapSift formula requires separate review")
    return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-sha", default="")
    args = parser.parse_args()
    try:
        present = has_formula(args.base_sha)
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        parser.exit(1, f"{error}\n")
    print("formula=" + str(present).lower())


if __name__ == "__main__":
    main()
