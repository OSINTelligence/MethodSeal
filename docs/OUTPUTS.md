# OUTPUTS — every file, every field, both hash algorithms

MethodSeal v1.0.0

This is the reference. Two groups of outputs: **state** (in your agent's config
directory, written by the skill, read by the hook) and **artifacts** (in your project,
the permanent scientific record).

```
~/.claude/hooks/experiments/          <- state: the runtime contract (skill writes, hook reads)
├── REGISTRY.json                     ... the active set
└── <experiment-id>.experiment.json   ... one marker per experiment

<project>/experiments/<name>/         <- artifacts: the record
├── PRE_REGISTRATION.md               ... the sealed methodology
├── PRE_REGISTRATION.md.sha256        ... the canonical seal sidecar
├── EXPERIMENT_LEDGER.md              ... machine-readable deviation register (the gate reads this)
├── decisions.md                      ... human deviation narrative
├── AMENDMENT_N.md (+ .sha256)        ... scope changes, co-sealed
├── run_manifest.json, results, logs  ... run outputs (NOT frozen)
├── POST_RUN_INTEGRITY.md             ... hash envelope over every run artifact
└── FINAL_SEAL.md                     ... factual seal ledger + verdict pointers
```

The state directory is created on your first Mode A run. Nothing is written anywhere until
then.

---

## 1. `REGISTRY.json` — the active set

Source of truth for "which experiments exist right now". The skill is the only writer;
hand-edits desync the gate.

```json
{
  "schema_version": 1,
  "active_experiments": [
    {
      "experiment_id": "my-project-2026-01-15-a3f7",
      "marker": "<absolute path to my-project-2026-01-15-a3f7.experiment.json>",
      "experiment_dir": "<absolute path to the experiment directory>",
      "prereg_path": "<absolute path to PRE_REGISTRATION.md>",
      "phase": "DESIGN | SEALED | RUNNING | ANALYSIS | COMPLETE",
      "started_at": "<ISO-8601 UTC>"
    }
  ]
}
```

Written atomically (temp file + `os.replace`). When the last experiment is final-sealed the
file is left as `{"schema_version": 1, "active_experiments": []}` — never deleted — so the
hook always reads a deterministic state. An unreadable or malformed registry is treated as
an empty active list (fail-open).

## 2. `<experiment-id>.experiment.json` — the per-experiment marker

Everything the gate needs about one experiment. All paths absolute.

| field | meaning |
|---|---|
| `schema_version` | marker schema version (`1`) |
| `experiment_id` | `<project-slug>-<YYYY-MM-DD>-<4-hex>` |
| `experiment_dir` | root of the experiment's artifacts; scopes the cold-start gate |
| `prereg_path` | the pre-registration |
| `prereg_sealed` | `false` until the seal. **`true` is the instant the freeze gate starts enforcing** |
| `prereg_sha256` | the canonical hash computed at seal |
| `prereg_seal_algorithm` | descriptor of the algorithm used, recorded so a future reader can reproduce it |
| `frozen_paths` | the explicit, operator-ratified list of gated artifacts |
| `ledger_path` | the ledger the gate parses for open deviations |
| `section_anchor` | the ledger heading to parse (default `## Frozen-artifact deviation register`) |
| `phase` | `DESIGN / SEALED / RUNNING / ANALYSIS / COMPLETE` (registry value wins if both present) |
| `project_root` | project root at creation time |
| `started_at` | ISO-8601 UTC |
| `operator` | your name — provenance only, never enforcement |

## 3. `PRE_REGISTRATION.md` — the sealed methodology

16 sections; the load-bearing ones are scope (§1), hypotheses (§2), validator + eval bank +
sampling parameters (§4), frozen set (§5), analysis plan + post-hoc policy (§6), thresholds
(§9), the deviation-ledger pointer (§11), and **the final `## 16. Seal` section**.

The Seal section's header is the cut point for the hash, so it must be a real,
line-anchored heading: `## 16. Seal` (or any `## <number>. Seal`). Records after the fact:
the hash, prefix byte count, seal timestamp, and — post-run — the verdicts. None of that
is hashed, which is exactly why the seal stays valid.

## 4. `<file>.sha256` — the seal sidecar

Written atomically by `seal_prereg.py`. Three lines:

```
9e2e35ec…f2  PRE_REGISTRATION.md (canonical-prefix: LF-normalized bytes 0..^## NN. Seal (line-anchored), rstrip + single trailing newline, SHA-256)
# Computed AT this moment 2026-07-25T08:18:22Z.
# Prefix-bytes-hashed: 6822; raw-file-bytes: 7967; marker-position-lf: 6823.
```

**Line 1's first whitespace-delimited token is the canonical hex** — hash-first readers
depend on that position, so keep it first if you write your own sidecars. The rest is
provenance: when it was computed, how many bytes were covered, and where the marker sat.

## 5. `EXPERIMENT_LEDGER.md` — the deviation register the gate reads

The one file whose *shape* is a contract. The gate looks for the section heading, then for
a table row whose **first cell contains the artifact's basename** and reads the **second
cell** as the state:

```markdown
## Frozen-artifact deviation register

| artifact | state | reason | logged-at |
|---|---|---|---|
| `PRE_REGISTRATION.md` | 🔒 frozen | — | 2026-07-25T14:02:00Z |
| `validator.py` | 🔧 deviating | schema collision; see decisions.md D1 | 2026-07-25T18:40:00Z |
| `analysis.py` | ✅ resolved | corrigendum applied | 2026-07-25T19:05:00Z |
```

- `🔒 frozen` — no edits permitted (the default at seal).
- `🔧 deviating` — an OPEN deviation: the gate allows corrigendum edits to **that artifact
  only**.
- `✅ resolved` — closed; the artifact is frozen again.

Parsing stops at the next `##` heading, so a later section mentioning the same filename
cannot accidentally authorize an edit. The ledger, `decisions.md`, and any `*.sha256` are
always writable — otherwise you could never log a deviation or write a seal.

## 6. `decisions.md` — the narrative

Append-only prose: what happened, why it is a deviation, the decision, what changed,
hypothesis impact, and how it was resolved. This is what a reader (or a reviewer, or you in
six months) actually reads. `EXAMPLE/decisions.md` is a model entry.

## 7. Run outputs — deliberately not frozen

`run_manifest.json` (substrate, model hashes, tool versions, seeds), per-item results,
telemetry, logs. Produced by the run; edits are never blocked (unless the cold-start gate
is armed and unsatisfied). Freezing outputs would break the run.

## 8. `POST_RUN_INTEGRITY.md` and `FINAL_SEAL.md`

- **POST_RUN_INTEGRITY** — the SHA-256 envelope over every run artifact, each hash computed
  at the moment it is written down.
- **FINAL_SEAL** — the factual run record: headline numbers, per-artifact hash table,
  substrate invariants, deviations logged, and the **recomputed** pre-registration hash
  proving the methodology never moved. Verdicts are adjudicated after this seal, not inside
  it.

---

## The two hash algorithms

### Canonical-prefix (files with a Seal section)

1. Read the file as bytes.
2. Normalize CRLF → LF (kills editor/checkout variance across platforms).
3. Find the **first line-anchored** seal header with `^## \d+\. Seal` (`re.MULTILINE`) —
   start-of-line only, so a prose mention of the marker can never match.
4. Take prefix bytes `[0 : marker_start)`.
5. `rstrip()` trailing whitespace, then append exactly one `\n`.
6. SHA-256 over those UTF-8 bytes; lowercase hex.

Reproduce it with no tooling from this package:

```bash
python - <<'PY'
import hashlib, re, pathlib
raw = pathlib.Path('PRE_REGISTRATION.md').read_bytes().replace(b'\r\n', b'\n')
m = re.search(rb'^## \d+\. Seal', raw, re.M)
print(hashlib.sha256(raw[:m.start()].rstrip() + b'\n').hexdigest())
PY
```

### Naive whole-file (everything else)

SHA-256 over the raw bytes, unmodified — identical to `sha256sum <file>`. Used for run
artifacts, manifests, telemetry, and for the package's own `SHA256SUMS`.

`seal_prereg.py` picks the algorithm automatically: seal marker present → canonical-prefix;
absent → naive. The sidecar always states which was used.

---

## Command-line outputs

### `seal_prereg.py`

```
$ python seal_prereg.py PRE_REGISTRATION.md
[canonical-prefix] PRE_REGISTRATION.md
  hex:  9e2e35ecd96f6ba17a74b5cd330f46ecd2499f395df2d88643873538631e25f2
  Prefix-bytes-hashed: 6822; raw-file-bytes: 7967; marker-position-lf: 6823.
  sidecar: PRE_REGISTRATION.md.sha256
```

| flag | effect |
|---|---|
| *(none)* | compute + write the `.sha256` sidecar atomically |
| `--print` | compute and print only; writes nothing |
| `--verify HEX` | exit 0 if the computed hash equals `HEX`, else 1 (for scripts and CI) |

Exit codes: `0` success, `1` failure (not a file, unreadable, verify mismatch), `2` bad
arguments.

### `experiment_gate.py`

| invocation | output |
|---|---|
| normal (stdin JSON) | nothing + exit `0` to allow; a `[experiment_gate] BLOCK …` line on stderr + exit `2` to block |
| `--smoke-check` | per-case `[PASS]/[FAIL]` list, then `PASS -- N/N cases`; exit 0 if all pass |
| any internal error | `[experiment_gate] WARN: swallowed …` on stderr + exit `0` (fail-open) |

### `verify_package.py`

Recomputes every hash in `SHA256SUMS`, then re-derives the example's canonical seal and
compares it to the sidecar. Prints `OK` / `MISMATCH` / `MISSING` per file and a summary;
exit 0 only if everything matches.
