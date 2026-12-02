<p align="center">
  <img src="assets/methodseal-featured.png" width="100%" alt="MethodSeal. Pre-register your methodology, seal it with a hash, and prove it never moved. Sealed: SHA-256 a371bdab...b69adff">
</p>

<p align="center">
  <a href="https://doi.org/10.17605/OSF.IO/H64GM"><img alt="DOI 10.17605/OSF.IO/H64GM" src="https://img.shields.io/badge/DOI-10.17605%2FOSF.IO%2FH64GM-1f6feb"></a>
  <a href="../LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-2ea043"></a>
  <img alt="Python 3.8+, standard library only" src="https://img.shields.io/badge/python-3.8%2B%20%7C%20stdlib%20only-3776ab">
  <a href="https://github.com/OSINTelligence/MethodSeal/actions/workflows/verify.yml"><img alt="verify" src="https://github.com/OSINTelligence/MethodSeal/actions/workflows/verify.yml/badge.svg"></a>
  <a href="https://proofofusefulness.com/reports/methodseal"><img alt="Proof of Usefulness: 89.79" src="https://img.shields.io/badge/Proof%20of%20Usefulness-89.79-c9474f"></a>
  <a href="https://osintelligence-llc.gitbook.io/osintelligence/the-instrument-methodseal"><img alt="Monograph chapter: The Instrument, MethodSeal" src="https://img.shields.io/badge/monograph-The%20Instrument%20%C2%B7%20MethodSeal-8957e5"></a>
</p>

# MethodSeal

**Pre-register your methodology, hash-seal it, and the machine stops you from quietly moving the goalposts.**

Your methods are sealed before you measure anything, and they stay sealed unless you change them in the open. Enforcement happens at the tool-call boundary, outside any AI model, so it holds the same whether the experiment is driven by a person, a frontier model over an API, or a local model on your own hardware. Nothing in it is specific to a field, a model, or an agent runtime.

Pure Python standard library. Zero dependencies. MIT.

## Where it comes from

MethodSeal is derived from the working governance stack documented in *The Sovereign Stack: Architecture, Discipline, and Evidence from One Desk*, and it is that stack in miniature:

- **Stateless by construction.** The experiment's state lives in files on disk (the pre-registration, the ledger, the decisions log), never in the model's memory. The agent is treated as amnesiac on purpose.
- **Deterministic gates outside the model.** The enforcement hook is the same kind of pre-tool-use gate that governs the agents in the full stack. It decides from the files and the session transcript, never from what the model says it did.
- **A skill and a hook as one workflow.** The skill lays out how the work has to be done; the hook makes the shortcut unreachable. Governance covers how the job gets done, not only what is off limits.

The monograph gives it a chapter of its own, including the incident that produced the cold-start gate: **[The Instrument · MethodSeal](https://osintelligence-llc.gitbook.io/osintelligence/the-instrument-methodseal)**. The principle underneath it is [Stateless by Construction](https://osintelligence-llc.gitbook.io/osintelligence/part-i-the-architecture/4-stateless-by-construction).

## How it works

1. **Seal.** Write the methodology first (hypotheses, validator, thresholds, analysis plan) and hash it with SHA-256 before anything is measured. The hash covers the document up to its `Seal` section, so the hash and the results can be recorded there afterward without changing what was sealed.
2. **Freeze.** From that moment the pre-registration, the validator, the analysis code and the eval-bank manifest are frozen. A pre-tool-use hook blocks any edit to them. Not a warning: a blocked tool call.
3. **Deviate in the open, or not at all.** When reality forces a methodology change, you log the deviation, flip that artifact's row in a ledger, edit as a visible corrigendum, and resolve the row. The silent patch (tweak the validator, re-run, report the clean win) is mechanically unreachable. There is no bypass flag.

A fourth gate covers long runs. While an experiment is RUNNING, build and run calls are blocked until the pre-registration and the ledger have been re-read in the current session, so a multi-day run resumes from the files, not from a model's memory of them.

<p align="center">
  <img src="assets/explainer-1-gate.png" width="100%" alt="The silent edit is blocked before it can happen. The silent patch hits a frozen gate and is blocked; the honest path, logging the deviation in the open, is allowed.">
</p>

<p align="center">
  <img src="assets/explainer-3-lifecycle.png" width="100%" alt="The workflow in five steps: pre-register, hash-seal, run, deviate in the open, final seal.">
</p>

## Quick start

```bash
git clone https://github.com/OSINTelligence/MethodSeal.git
cd MethodSeal
python verify_package.py                                     # 1. verify what you just downloaded

mkdir -p ~/.claude/skills/experiment ~/.claude/hooks         # 2. install (Claude Code shown)
cp experiment.md ~/.claude/skills/experiment/SKILL.md
cp EXPERIMENT_DISCIPLINE.md ~/.claude/skills/experiment/
cp experiment_gate.py seal_prereg.py ~/.claude/hooks/
python ~/.claude/hooks/experiment_gate.py --smoke-check     # all cases PASS

python seal_prereg.py EXAMPLE/PRE_REGISTRATION.md --print   # 3. see a real seal reproduce
```

Register the hook in `~/.claude/settings.json` ([INSTALL, Pattern A, step 2](../docs/INSTALL.md#2-register-the-hook)), then in your agent run `/experiment my-first-experiment`: ratify the hypotheses, seal, and the gate is armed. The full walkthrough is in [USAGE](../docs/USAGE.md).

- **Another agent runtime?** If it can run a command before it executes a tool call, it can enforce this. See [PORTING](../docs/PORTING.md) for the input contract and a conformance checklist.
- **No hook layer at all?** The seal plus a re-hash still gives you a tamper-evident check you run by hand ([INSTALL, Pattern C](../docs/INSTALL.md#pattern-c--manual-no-hook-layer-any-model)).

Claude Code is the reference implementation: MethodSeal was built with Claude, and Claude co-authored the tooling. Nothing in the mechanism depends on that.

## Verify, don't trust

The repository root is the sealed v1.0.0 release, byte for byte: 17 files plus the `SHA256SUMS` manifest. Everything GitHub-specific (this page, the graphics, CI, templates) lives in `.github/`, with `CITATION.cff` at the root, all outside the manifest. The repository can grow without the sealed bytes ever changing.

```bash
python verify_package.py      # any platform, no dependencies
sha256sum -c SHA256SUMS       # or the classic, on Linux, macOS or Git Bash
```

The manifest's own SHA-256 is published outside the package, so a mutated copy is detectable from the outside:

```
a371bdab9155c63131e2c906374fce0533e28b0c7bb3837d14e1f7837b69adff  SHA256SUMS
```

A `.gitattributes` rule turns off line-ending conversion, so a clone on Windows carries the same bytes as a clone on Linux. On every push, CI checks that anchor, confirms nothing outside the manifest has crept into the release tree, and runs the verifier, the 34-case smoke check and the seal reproduction on Linux, macOS and Windows. The seal algorithm is fully specified in [OUTPUTS](../docs/OUTPUTS.md): you can check any seal with a text editor and `sha256sum`, with no tooling from this package at all.

## Two planes of integrity

The local seal proves the methodology has not changed. On its own it cannot prove when the methodology existed. Registering the sealed pre-registration with a public research repository (OSF, Zenodo, or an institutional repository) adds an immutable date on infrastructure you don't control, checked against the same hash. Your hash proves the bytes; the repository proves the date. The optional step is described in [USAGE](../docs/USAGE.md#optional--third-party-timestamping-proving-when). MethodSeal itself never contacts a network.

<p align="center">
  <img src="assets/explainer-2-planes.png" width="100%" alt="Two independent planes of integrity checked by the same hash: the local plane freezes the methodology on your disk, the external plane freezes the record at upload.">
</p>

## Know this before you rely on it

- **Fail-open by design.** If the hook errors, cannot read its registry, or times out, it allows the call. A missed enforcement beats a deadlocked session. This is a discipline enforcer, not a security boundary: it stops drift and self-deception, not an adversary with filesystem access.
- **No bypass switch.** No `--force`, no environment variable, no mode file. Disabling it means editing or deleting the hook, which leaves a trace in your own history.
- **Dormant until armed.** With no active experiment registered, the hook has no opinion and normal work is untouched.
- **The files are the state machine.** Registry, marker, ledger and decisions log hold the state, never the model's memory. That is what survives compaction and week-long runs.
- **Author-only.** Sealing, running, deviation-logging and final-sealing are not delegated to sub-agents. An agent's unverified claim about a sealed hash is the exact failure this exists to prevent.

## What's in the box

| file | what it is |
|---|---|
| [`experiment.md`](../experiment.md) | the workflow skill: the five-mode lifecycle your agent follows |
| [`experiment_gate.py`](../experiment_gate.py) | the enforcement hook: freeze gate and cold-start gate, zero dependencies |
| [`seal_prereg.py`](../seal_prereg.py) | the sealing routine: computes the canonical hash and writes the sidecar |
| [`verify_package.py`](../verify_package.py) | verifies a copy against `SHA256SUMS` and independently re-derives the example seal |
| [`EXPERIMENT_DISCIPLINE.md`](../EXPERIMENT_DISCIPLINE.md) | the spec: why each gate exists, and the five documented failure classes it was built against |
| [`docs/INSTALL.md`](../docs/INSTALL.md) | installation and integration: three patterns, troubleshooting, uninstall |
| [`docs/USAGE.md`](../docs/USAGE.md) | the five modes end to end, with a worked walkthrough |
| [`docs/OUTPUTS.md`](../docs/OUTPUTS.md) | every file the system writes, every field, both hash algorithms |
| [`docs/PORTING.md`](../docs/PORTING.md) | running it on a non-Claude runtime: the input contract and a conformance checklist |
| [`EXAMPLE/`](../EXAMPLE) | a filled, sealed pre-registration with its ledger, decisions log and sidecar |
| `SHA256SUMS` · `VERSION` · `CHANGELOG.md` · `LICENSE` | integrity manifest, version, history, MIT |

## The record

- **v1.0.0**, released 2026-07-25 and published on the Open Science Framework on 2026-07-27: DOI [10.17605/OSF.IO/H64GM](https://doi.org/10.17605/OSF.IO/H64GM).
- **Independently assessed:** scored 89.79 on HackerNoon's Proof of Usefulness ([report](https://proofofusefulness.com/reports/methodseal), [interview](https://hackernoon.com/methodseal-earns-an-8979-proof-of-usefulness-score-for-enforcing-reproducible-experiments)).
- **Tested on the target machine** on 2026-07-26 (Windows 11, Python 3.10.11): verifier 17/17, smoke check 34/34, live conformance drill 20/20.
- **Hash-compatible with its origin:** derived from the author's working implementation with no change to the enforcement logic or the hash algorithm, so a pre-registration sealed with this release produces the same hash as one sealed with the original.
- **Lineage:** MethodSeal is the experiment discipline behind the sealed, pre-registered experiments in *The Sovereign Stack* ([concept DOI 10.5281/zenodo.22316158](https://doi.org/10.5281/zenodo.22316158)), released here as a standalone tool. Its chapter: [The Instrument · MethodSeal](https://osintelligence-llc.gitbook.io/osintelligence/the-instrument-methodseal).

## Citing MethodSeal

GitHub's **Cite this repository** button reads [`CITATION.cff`](../CITATION.cff). In BibTeX:

```bibtex
@software{kistner_methodseal_2026,
  author    = {Kistner, Jamey},
  title     = {MethodSeal},
  version   = {1.0.0},
  year      = {2026},
  publisher = {OSINTelligence LLC},
  doi       = {10.17605/OSF.IO/H64GM},
  url       = {https://github.com/OSINTelligence/MethodSeal}
}
```

## Contributing and security

Bug reports and port reports from other agent runtimes are welcome; see [CONTRIBUTING](CONTRIBUTING.md) for how released bytes and new versions work, and the [code of conduct](CODE_OF_CONDUCT.md) for how we work together. For anything that lets a frozen artifact change without a logged deviation, see [SECURITY](SECURITY.md).

## License

[MIT](../LICENSE). Use it, change it, ship it, put your own functions on it. If you make it better, please share that back.

---

<sub>MethodSeal v1.0.0 · © 2026 Jamey Kistner · <a href="https://osintelligence.io">OSINTelligence LLC</a></sub>
