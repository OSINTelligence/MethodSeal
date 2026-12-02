## What this changes

<!-- One change per pull request. Describe the behaviour it fixes or adds, and link the issue if there is one. -->

## Does it touch the sealed release?

- [ ] **No.** It only changes files outside `SHA256SUMS` (`.github/`, `CITATION.cff`).
- [ ] **Yes.** It changes a shipped file, so it belongs in a new version: a version bump, a `CHANGELOG.md` entry and a regenerated manifest. See [CONTRIBUTING](CONTRIBUTING.md).

<!-- CI's manifest-anchor check fails on any change to a shipped file. That is expected: released bytes never change in place, and the maintainer builds each new version from the working implementation. -->

## Checks

- [ ] `python verify_package.py` passes
- [ ] `python experiment_gate.py --smoke-check` passes
- [ ] `python seal_prereg.py EXAMPLE/PRE_REGISTRATION.md --print` still matches the sidecar (the seal algorithm is frozen)
- [ ] Standard library only, Python 3.8 or newer
- [ ] Fail-open behaviour unchanged, and no bypass flag, variable or switch added
- [ ] Docs updated if behaviour changed

## Tested on

<!-- OS, Python version, and agent runtime (Claude Code version, another runtime, or manual use). -->
