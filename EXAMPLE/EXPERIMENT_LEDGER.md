# EXPERIMENT_LEDGER — example-project-2026-07-25-b7e2

## Frozen-artifact deviation register

> Every frozen artifact starts 🔒 frozen at seal. To touch one post-seal:
> flip its row to 🔧 deviating (skill Mode C) + narrate in decisions.md, edit as a
> corrigendum, then 🔒/✅ resolve. The experiment_gate.py hook reads this table.
>
> Row shape is load-bearing: the **first cell** carries the artifact basename in
> backticks (the hook matches `os.path.basename(target)` against it) and the **second
> cell** carries the state emoji (`🔒 frozen` / `🔧 deviating` / `✅ resolved`).

| artifact | state | reason | logged-at |
|---|---|---|---|
| `PRE_REGISTRATION.md` | 🔒 frozen | — | 2026-07-25T14:02:00Z |
| `validator.py` | ✅ resolved | field-name collision in the output schema; corrigendum in decisions.md D1 | 2026-07-25T18:40:00Z |
| `analysis.py` | 🔒 frozen | — | 2026-07-25T14:02:00Z |
| `eval_bank_manifest.json` | 🔒 frozen | — | 2026-07-25T14:02:00Z |

## Notes

- This ledger is **not** a frozen artifact — it must always be writable, or a deviation
  could never be logged. The hook self-excludes it, `decisions.md`, and `*.sha256`.
- A `✅ resolved` row re-freezes that artifact. Only 🔧 opens the gate, and only for the
  named artifact.
