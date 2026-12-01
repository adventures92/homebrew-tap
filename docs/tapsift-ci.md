# TapSift formula checks

This tap serves multiple tools. `TapSift Homebrew` checks only `Formula/tapsift.rb` and its own CI helpers. It does not install or change unrelated formulae, build bottles, publish releases or merge pull requests.

The workflow runs for matching pull requests and pushes to `main` or `develop`, and supports manual dispatch. Its stable result is **TapSift Homebrew checks**. When selecting required checks, account for the path filter: docs-only changes outside its paths do not trigger it. Repository protection settings are a separate owner action.

Before the first formula exists, offline bootstrap checks run and installation is explicitly **not verified**. A PR cannot silently delete a TapSift formula present in its base commit. Broken/symlinked paths and unavailable comparison history fail instead of being treated as bootstrap.

When the formula exists, native macOS/Linux x64/arm64 jobs check the exact candidate commit, Ruby syntax, `brew audit --strict --online`, installation/checksums, `brew test` with synthetic demo events, and uninstall. The Homebrew setup action is pinned to a reviewed commit and requests stable Homebrew. Candidate code runs with no publishing credential or OIDC permission. The checks use published upstream archives; they cannot pass against draft-only release URLs.

Local offline checks:

```sh
python3 -m unittest discover -s scripts -p test_tapsift_ci.py
actionlint .github/workflows/tapsift.yml
```

TapSift's source repository generates the formula from verified release archives and proposes it through a reviewed PR. Its separate `Check Homebrew access` workflow uses the protected `release` environment to validate authenticated reads. That read-only check does not establish token write permissions. Formula creation and PR write authorization are verified only by an explicitly approved publication run; the resulting tap PR still requires separate review/merge.

The initial CI changes are prepared locally on `develop`. They are not hosted verification until approved, pushed and run. Do not add a placeholder `tapsift.rb` before the stable archives are public.
