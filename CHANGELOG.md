# CHANGELOG

All notable changes to the MethodSeal. This project follows
[Semantic Versioning](https://semver.org): `MAJOR.MINOR.PATCH`.

Two compatibility contracts govern the major version:

- **The seal algorithm** (`canonical-prefix`, described in `docs/OUTPUTS.md`). Any change
  that alters a computed hash is a MAJOR release and must ship a new algorithm
  descriptor, so old sidecars stay interpretable.
- **The state schema** (`schema_version` in the registry and marker). Additive fields are
  MINOR; a change that an older hook cannot read is MAJOR.

## [1.0.0] — 2026-07-25

Initial public release.

- `experiment.md` — the five-mode experiment lifecycle skill (design+seal, resume /
  cold-start, deviate / amend, post-run integrity + final seal, status).
- `experiment_gate.py` — the enforcement hook: freeze + deviation gate, cold-start resume
  gate. Standard library only, fail-open, dormant when no experiment is registered,
  `--smoke-check` self-test built in.
- `seal_prereg.py` — the canonical sealing routine: canonical-prefix hash for
  pre-registrations, naive whole-file hash for run artifacts, atomic `.sha256` sidecars,
  `--print` and `--verify` modes.
- `verify_package.py` — verifies a download against `SHA256SUMS` and independently
  re-derives the bundled example's seal.
- `EXPERIMENT_DISCIPLINE.md` — the spec (spec version 1.1): the three-layer architecture,
  the five documented failure classes the discipline was built against, the registry and
  marker schemas, the hook protocol, and the canonical seal algorithm.
- `docs/INSTALL.md`, `docs/USAGE.md`, `docs/OUTPUTS.md`, `docs/PORTING.md` — installation
  and integration, the lifecycle in operator terms, a full reference for every output and
  both hash algorithms, and a porting guide with a conformance checklist. `USAGE.md` also
  covers optional third-party timestamping: registering a sealed pre-registration in a
  public research repository so the *date* is attested by someone other than you.
- `EXAMPLE/` — a filled, sealed pre-registration with its sidecar, ledger, and a worked
  deviation narrative.
- MIT license; `SHA256SUMS` integrity manifest over every shipped file.

Derived from the author's working implementation, with ecosystem-internal references
removed and no change to the enforcement logic or the hash algorithm: a pre-registration
sealed with this release produces the same hash as one sealed with the original.
