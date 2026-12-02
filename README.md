# MethodSeal

**Pre-register your methodology, hash-seal it, and the machine stops you from quietly
moving the goalposts.**

The name is the whole idea: your *methods* get *sealed* before you measure anything, and
stay sealed unless you change them in the open. Nothing here is specific to a field, a
model, or an agent runtime.

Version 1.0.0 · MIT · pure Python standard library · works with any model and any agent
runtime.

---

## What it does

Three things, in order:

1. **Seal.** You write your methodology first — hypotheses, validator, thresholds,
   analysis plan — and hash it with SHA-256 *before* you measure anything. The hash
   covers the document up to its `Seal` section, so you can record the hash and the
   results in that section afterward without changing what was sealed.
2. **Freeze.** From that moment the pre-registration, the validator, the analysis code,
   and the eval-bank manifest are frozen. A pre-tool-use hook **blocks any edit** to
   them. Not a warning — a blocked tool call.
3. **Deviate in the open, or not at all.** When reality forces a methodology change, you
   write the deviation down, flip that artifact's row in a ledger, edit as a corrigendum,
   and resolve the row. The silent patch — tweak the validator, re-run, report the clean
   win — is mechanically unreachable. There is no bypass flag.

A fourth gate covers long runs: while an experiment is RUNNING, build and run calls are
blocked until the pre-registration and the ledger have been re-read **in the current
session**. A multi-day experiment gets resumed from the files, not from the model's
memory of them.

## Universal by design

- **Any model.** Frontier model over an API, or a local model on your own hardware. The
  enforcement runs at the tool-call boundary, not inside the model — it inspects the
  edit, the write, the shell command before it executes. What did the reasoning is
  irrelevant.
- **Any agent runtime.** If your runtime can run a command before it executes a tool
  call, it can enforce this (see `docs/PORTING.md`). If it cannot, the seal plus a
  re-hash still gives you a tamper-evident check you run by hand (`docs/INSTALL.md`,
  Pattern C).
- **Any discipline.** Pre-register → seal → run → deviation-log → final-seal is the
  shape of *any* empirical study. A wet-lab protocol, a user study, a materials test, a
  backtest — anything with a methodology you want frozen before results — rides the same
  discipline. The AI vocabulary in the examples is just the author's field.

Claude Code is the **reference implementation**: this was built with Claude, and Claude
co-authored the tooling. Nothing in the mechanism depends on that — Claude Code is
simply the runtime it was proven on first.

## What's in the box

| file | what it is |
|---|---|
| `experiment.md` | the workflow skill — the five-mode lifecycle your agent follows |
| `experiment_gate.py` | the enforcement hook — freeze gate + cold-start gate. Zero dependencies |
| `seal_prereg.py` | the sealing routine — computes the canonical hash, writes the sidecar |
| `verify_package.py` | verifies this download against `SHA256SUMS` and re-proves the example seal |
| `EXPERIMENT_DISCIPLINE.md` | the spec — why each gate exists, and the five documented failure classes it was built against |
| `docs/INSTALL.md` | installation + integration, three patterns, troubleshooting, uninstall |
| `docs/USAGE.md` | the five modes end to end, with a worked walkthrough |
| `docs/OUTPUTS.md` | every file the system writes, every field, both hash algorithms |
| `docs/PORTING.md` | running it on a non-Claude runtime: the input contract and a conformance checklist |
| `EXAMPLE/` | a filled, sealed pre-registration + its ledger, decisions log, and sidecar |
| `SHA256SUMS` · `VERSION` · `CHANGELOG.md` · `LICENSE` | integrity manifest, version, history, MIT |

## Sixty-second tour

```bash
python verify_package.py                      # 1. verify what you just downloaded

mkdir -p ~/.claude/skills/experiment          # 2. install (Claude Code shown; see docs/INSTALL.md)
cp experiment.md ~/.claude/skills/experiment/SKILL.md
cp EXPERIMENT_DISCIPLINE.md ~/.claude/skills/experiment/
cp experiment_gate.py seal_prereg.py ~/.claude/hooks/
python ~/.claude/hooks/experiment_gate.py --smoke-check     # all cases PASS

python seal_prereg.py EXAMPLE/PRE_REGISTRATION.md --print   # 3. see a real seal reproduce
```

Then, in your agent: `/experiment my-first-experiment` — ratify the hypotheses, seal, and
the gate is armed. Full walkthrough in `docs/USAGE.md`.

## Verify this download

```bash
python verify_package.py         # any platform, no dependencies
sha256sum -c SHA256SUMS          # or the classic, on Linux / macOS / Git-Bash
```

`SHA256SUMS` lists every shipped file. The manifest's own hash travels with the release
announcement, so a mutated copy is detectable from outside the zip. The seal algorithm is
fully specified in `docs/OUTPUTS.md` — you can verify any seal with a text editor and
`sha256sum`, no tooling from this package required. Verify, don't trust; that applies to
this package too.

## Know this before you rely on it

- **Fail-open by design.** If the hook errors, cannot read its registry, or times out, it
  *allows* the call. A missed enforcement beats a deadlocked session. So: this is a
  discipline enforcer, not a security boundary. It stops drift and self-deception, not an
  adversary with filesystem access.
- **No bypass switch.** No `--force`, no environment variable, no mode file. To disable
  it you edit or delete the hook — which leaves a trace in your own history.
- **Dormant until armed.** With no active experiment registered, the hook has no opinion
  and normal work is untouched.
- **The files are the state machine.** Registry, marker, ledger, and decisions log hold
  the state — never the model's memory. That is what survives compaction and week-long
  runs.
- **Author-only.** Sealing, running, deviation-logging and final-sealing are not
  delegated to sub-agents. An agent's unverified claim about a sealed hash is the exact
  failure this exists to prevent.

## License

MIT. Use it, change it, ship it, put your own functions on it — and if you make it
better, please share that back. Freely given.

---

*MethodSeal v1.0.0 — the discipline behind a published series of
sealed, pre-registered experiments, now yours to run.*
