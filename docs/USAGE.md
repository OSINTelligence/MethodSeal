# USAGE — the five modes, end to end

MethodSeal v1.0.0

The lifecycle, once:

```
Mode A  design + seal ......  write methodology -> ratify hypotheses -> hash-seal -> gate ARMED
Mode B  resume / cold-start .  re-read pre-reg + ledger -> phase RUNNING -> continue the run
Mode C  deviate ............  narrate -> flip ledger row -> corrigendum edit -> resolve
Mode D  final seal .........  hash every artifact -> integrity record -> de-register -> gate DISARMED
Mode E  status .............  read-only: what is active, what phase, has anything drifted
```

You drive it in natural language ("start an experiment", "log a deviation", "final seal
the run") or with the explicit invocations below. The agent does the file work; **you**
ratify the hypotheses and verify every hash.

---

## Mode A — design and seal a new experiment

```
/experiment my-first-experiment
```

**What happens.**

1. Scope is confirmed and the project root resolved; the experiment directory is
   `<root>/experiments/<name>/` by default.
2. The registry is checked for scope overlap with any already-active experiment.
3. An experiment id is computed: `<project-slug>-<YYYY-MM-DD>-<4-hex>`.
4. `PRE_REGISTRATION.md` is authored from the 16-section template — scope, hypotheses,
   validator + eval bank + sampling parameters, frozen set, analysis plan and post-hoc
   policy, thresholds, deviation-ledger pointer, and a final `## 16. Seal` section.
5. `EXPERIMENT_LEDGER.md` is authored with one `🔒 frozen` row per artifact you are
   freezing.
6. **You ratify the hypotheses.** This is the step nothing can undo later: a
   pre-registration is pre-results by definition. Read H1..Hn and the thresholds and say
   they are right *before* the seal.
7. The pre-registration is sealed: `python seal_prereg.py <prereg_path>`.
8. The marker `<id>.experiment.json` is written with `prereg_sealed: true`, the hash, and
   your `frozen_paths`; the registry entry is added with `phase: SEALED`.
9. An arm-time parser check confirms the hook can actually read your ledger.

**What you get.** A sealed pre-registration + `.sha256` sidecar, a ledger, a registered
experiment, and an armed gate. The report names the experiment id, the hash, and every
frozen path.

**Choosing `frozen_paths`.** Freeze what the *conclusion* depends on: the
pre-registration, the validator/scoring code, the analysis code, the eval-bank manifest,
any amendments. Do **not** freeze run outputs — manifests, per-item results, telemetry,
logs — those are produced by the run and must stay writable.

---

## Mode B — resume a run (cold start)

```
/experiment --resume <experiment-id>      # or no argument: auto-detect from the registry
```

Use this at the start of **every** session that continues a running experiment.

1. The registry is loaded and the experiment selected.
2. The pre-registration **and** the ledger are re-read end to end. This is what satisfies
   the cold-start gate — the hook scans the session transcript for both reads.
3. The phase is promoted to `RUNNING` when the run starts, and work continues.

**If you skip it:** the first build or run call touching the experiment directory is
blocked with a message naming the two files to read. That is the gate doing its job — a
week-old run is resumed from the files, not from a summary of a summary.

---

## Mode C — log a deviation (the only way to touch a frozen artifact)

```
/experiment --deviate <experiment-id>        # or --amend for a scope change
```

1. **Narrate it in `decisions.md`** — what changed, why, how severe, and the impact on
   each hypothesis. Written *before* anything is edited.
2. **Flip that artifact's ledger row to `🔧 deviating`** with a reason and a timestamp.
   The ledger is never frozen, so this edit is always allowed. Only now does the gate
   permit the artifact to be edited — and only that one artifact.
3. **Edit as a corrigendum** — strike the superseded text, append the replacement. Never
   overwrite frozen-at-seal content in place; the history of the change is the point.
4. **Resolve the row to `✅ resolved`.** The artifact is re-frozen.
5. **Scope changes** get an `AMENDMENT_N.md`, sealed the same way, added to `frozen_paths`
   with its own `🔒 frozen` row.

`EXAMPLE/decisions.md` is a worked deviation entry — the shape to imitate. A deviation log
with entries in it is a healthy experiment; a methodology that never met reality usually
means it was written after the results.

---

## Mode D — post-run integrity and final seal

```
/experiment --finalseal <experiment-id>
```

1. Every run artifact is hashed (`python seal_prereg.py <artifact>`) and recorded in
   `POST_RUN_INTEGRITY.md`, computed at the moment of the claim.
2. `FINAL_SEAL.md` records the factual run headline, the per-artifact hash table, and
   pointers to the verdicts (verdicts are adjudicated separately, after the seal). The
   pre-registration's canonical hash is **recomputed in-session** and recorded — proof the
   methodology did not change during the run.
3. Optionally record a summary wherever you keep notes.
4. The marker and registry entry are removed. The gate disarms for that experiment; the
   artifacts stay on disk as the permanent record.

---

## Mode E — status (read-only)

```
/experiment --status
```

Lists active experiments, their phase, and frozen-path freshness: each frozen artifact is
re-hashed and compared to its sidecar, and drift is flagged. No edits, ever.

---

## A worked walkthrough with the bundled example

`EXAMPLE/` is a complete, sealed experiment. Use it to see every moving part before you
write your own:

```bash
# 1. reproduce the seal — the sidecar's hash must match, byte for byte
python seal_prereg.py EXAMPLE/PRE_REGISTRATION.md --print
head -1 EXAMPLE/PRE_REGISTRATION.md.sha256

# 2. prove the Seal section is excluded: the hash covers only the bytes above it
#    (open §16 — the hash, timestamp and run record live there, and none of it is hashed)

# 3. read the ledger: three artifacts 🔒 frozen, one ✅ resolved after a deviation
cat EXAMPLE/EXPERIMENT_LEDGER.md

# 4. read the deviation that produced that resolved row
cat EXAMPLE/decisions.md
```

Then copy `EXAMPLE/PRE_REGISTRATION.md` into your own project, replace the content, keep
the section skeleton and the line-anchored `## 16. Seal` header, and seal it.

---

## Optional — third-party timestamping (proving *when*)

The seal proves your methodology **has not changed**. It cannot, by itself, prove **when it
existed** — a skeptic can always argue the hash was computed after you saw the results. If
that matters for your work, close the gap with a public research repository:

1. When you seal (Mode A step 7, before the run), upload `PRE_REGISTRATION.md` and its
   `.sha256` to a repository that issues immutable, dated, citable records — the
   [Open Science Framework](https://osf.io) is free and purpose-built for exactly this
   (its *registrations* create a frozen, time-stamped copy with its own DOI, public
   immediately or embargoed until you are ready). Zenodo or an institutional repository
   work the same way.
2. Record the resulting DOI or record ID in your pre-registration's Seal section. Because
   that section sits below the seal marker, **adding it does not change the sealed hash** —
   the same property that lets you record results there.
3. At final seal (Mode D), register the completed set: `FINAL_SEAL.md`,
   `POST_RUN_INTEGRITY.md`, the ledger and `decisions.md`.

You then have both halves of the claim, each verifiable by a different party: **your hash
proves the bytes, the repository proves the date.** Anyone can check that the methodology
registered before the run is byte-identical to the one the results were measured against,
and that every change in between was logged in the open.

This is optional and adds no dependency — MethodSeal never contacts a network. If you also
want your work discoverable and citable, registering it is the cheapest credibility you will
ever buy. And if you publish pre-registrations already, this makes the tool and the archive
one workflow instead of two.

---

## What a block looks like

Freeze gate:

```
[experiment_gate] BLOCK (freeze): validator.py is a FROZEN artifact of sealed experiment
'my-project-2026-01-15-a3f7'. Post-seal edits to frozen methodology (pre-reg / validator /
analysis / eval-bank) are blocked to prevent a silent patch -- the discipline IS the
finding. Sanctioned path = /experiment Mode C: narrate the deviation in decisions.md +
flip this artifact's row in <ledger> to '🔧 deviating' (strikethrough + corrigendum),
THEN re-try the edit.
```

Cold-start gate:

```
[experiment_gate] BLOCK (cold-start): experiment 'my-project-2026-01-15-a3f7' is RUNNING
but this session has not re-grounded it. Re-Read the PRE_REG and the ledger before
resuming the run -- Read <prereg> AND <ledger>, then re-try.
```

Both are exit code 2. The message tells you the sanctioned next action; there is no flag
that makes it go away.

---

## Rules of thumb

- Ratify hypotheses before sealing. Everything else can be corrected; that cannot.
- Never cite a hash you did not compute in the current session.
- Freeze the methodology, never the outputs.
- Log the deviation *before* the edit, not after.
- Corrigenda, never in-place rewrites of sealed text.
- Re-read the pre-registration and ledger on every resume — including the resume you are
  sure you remember.
- Report the result whichever way it lands. A pre-registered "no" is a finding.
- Do not delegate sealing, running or deviation-logging to sub-agents. You are the
  verifier of every hash.
