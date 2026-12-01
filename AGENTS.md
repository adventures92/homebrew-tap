# Personal Homebrew tap

This independent repository contains formulae for multiple tools. Keep TapSift changes limited to its formula, CI, tests and documentation; preserve all unrelated formulae. No product source, private workspace planning or credentials belong here.

- Prepare work on `develop`. The existing remote default branch is `main`; do not change it or merge without explicit approval.
- Run `python3 -m unittest discover -s scripts -p 'test_tapsift_ci.py'` and Actionlint for TapSift workflow changes.
- TapSift CI uses public release assets and synthetic demo checks. A missing first formula is a bootstrap state, not an installation pass. Never create a placeholder formula against unpublished archives.
- Formula execution runs without publishing credentials. Do not use `pull_request_target` to run candidate code, auto-merge PRs or modify other package workflows.
- Commit/push/merge only with explicit consent; use the personal repository-local Git identity.
