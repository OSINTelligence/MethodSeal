# Contributing to MethodSeal

Thanks for looking. MethodSeal holds itself to the rule it enforces: a stated hash pins a stated set of bytes. That shapes how changes land.

Everyone taking part is expected to follow the [code of conduct](CODE_OF_CONDUCT.md).

## How released bytes work

- The repository root is a sealed release. Every file listed in `SHA256SUMS` is fixed for that version, and CI fails if any of them changes or if an unlisted file appears beside them.
- Any change to a shipped byte, even a typo fix, ships as a **new version**: a version bump, a changelog entry, and a regenerated manifest with a newly published hash. Released versions are never re-issued.
- Files outside the manifest (`.github/`, `CITATION.cff`) can change between releases.

## Ground rules any change must keep

- **The seal algorithm is frozen.** A pre-registration sealed with v1.0.0 must verify identically under every later version. Changing a computed hash is a MAJOR release and needs a new algorithm descriptor so old sidecars stay interpretable.
- **Standard library only, Python 3.8 or newer.** No dependencies.
- **Fail-open stays fail-open.** No error path may block.
- **Dormant when nothing is registered.** The hook never acts on an empty registry.
- **No bypass flag, ever.** No environment variable, mode file or flag may disable enforcement in-process.
- **Verifiable without our tooling.** The algorithm stays fully specified in `docs/OUTPUTS.md`.

Versioning follows [Semantic Versioning](https://semver.org); `CHANGELOG.md` states the two compatibility contracts (the seal algorithm and the state schema) that govern the major version.

## Useful contributions

- **Bug reports.** Use the bug report template. Output from `python verify_package.py` and `python experiment_gate.py --smoke-check` on your platform helps most.
- **Port reports.** Ran MethodSeal on a runtime other than Claude Code? Use the port report template and walk the conformance checklist in `docs/PORTING.md`. The interoperability test that matters most is the last item: your port reproduces the bundled example's seal byte for byte.
- **Documentation fixes.** Welcome as issues or pull requests. Accepted changes ship in the next version, not as edits to released files.

## Pull requests

Changes to enforcement logic are reviewed against the working implementation that MethodSeal is derived from, so expect discussion before a merge. Keep each pull request to one change, explain the behaviour it fixes or adds, and confirm that the verifier, the smoke check and the example seal still pass.
