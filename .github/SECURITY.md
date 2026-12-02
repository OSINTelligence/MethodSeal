# Security policy

## What MethodSeal is, and is not

MethodSeal is a **discipline enforcer, not a security boundary.** It is fail-open by design: if the hook errors, cannot read its registry, or times out, it allows the call. It stops drift and self-deception during an experiment. It does not stop an adversary who has write access to your filesystem, your settings, or the hook itself. Those properties are documented and intended, and reports that restate them are not vulnerabilities.

## What counts as a vulnerability

Please report privately if you find any of the following in a released version:

- **A silent edit path.** A tool call that modifies a frozen artifact (a path in `frozen_paths` whose ledger row is `🔒 frozen`) and is allowed by the hook, under the documented install and with the hook running normally.
- **A cold-start bypass.** A RUNNING experiment where a build or run call naming the experiment is allowed before the pre-registration and the ledger have been re-read in the current session.
- **A seal or verification flaw.** Two different pre-registration prefixes that `seal_prereg.py` seals to the same hash through a canonicalization error, or a modified copy of the package that `verify_package.py` reports as PASS.
- **An in-process bypass switch.** Any environment variable, flag, mode file or input that disables enforcement without editing or deleting the hook.

## What does not count

- Fail-open behaviour when the hook crashes, times out, or cannot read state.
- An attacker with filesystem or settings access disabling, editing or deleting the hook.
- Agent runtimes that do not call the hook, or call it incorrectly. See `docs/PORTING.md` for the input contract and the conformance checklist.

## How to report

Use GitHub's private vulnerability reporting on this repository: the **Security** tab, then **Report a vulnerability**. Please include the MethodSeal version (`VERSION`), your platform and Python version, the agent runtime, and a minimal reproduction: the registry, the ledger row, and the tool-call input that was allowed.

If private reporting is unavailable, open an issue asking for a private contact and leave out the details.

## How fixes ship

Released bytes are never edited after the fact. A confirmed issue is fixed in a new version with a changelog entry, a regenerated `SHA256SUMS`, and a newly published manifest hash. Earlier versions stay as published so their hashes remain facts.
