# PRE_REGISTRATION — quant4_extraction_parity

**Experiment ID:** `example-project-2026-07-25-b7e2`
**Status:** FROZEN (see §16)
**Operator:** <your-name>
**Authored:** 2026-07-25 · **Sealed:** see §16 · **Results:** recorded in §16 post-run

> This is a worked example. It is a real, runnable shape — a small, boring, honest
> experiment — so you can see what a filled pre-registration looks like before you write
> your own. Copy this file, replace the content, keep the section skeleton and the
> line-anchored `## 16. Seal` header.

---

## 1. Scope + question

Does 4-bit quantization of a local 7B instruct model preserve field-extraction accuracy
relative to the same model at 16-bit, on a fixed 200-item eval bank?

In scope: one model family, one quantization method, one eval bank, one task
(structured field extraction from short documents). Out of scope: other model families,
other quantization methods, latency/throughput, prompt-format ablations, and any
subjective quality judgement.

## 2. Hypotheses (ratified before seal)

- **H1** — Mean exact-match field accuracy of the 4-bit model is within 2.0 percentage
  points of the 16-bit model (absolute difference ≤ 2.0 pp).
- **H2** — The 4-bit model's schema-validity rate (parseable output conforming to the
  required JSON schema) is ≥ 0.98.
- **H3** — No single field class degrades by more than 5.0 pp under quantization.

H1 is the primary hypothesis. H2 and H3 are secondary and do not gate H1's verdict.

## 3. Substrate + environment

- Host: single workstation, one GPU. Recorded exactly in `run_manifest.json` at run time
  (model file hashes, quantization tool version, runtime version, driver version).
- Inference: local runtime, deterministic settings (see §4).
- Both arms run on the same host in the same session; no cross-host comparison.

## 4. Validator, eval bank, sampling parameters

- **Eval bank:** `eval_bank/extraction_200.jsonl` — 200 items, fixed at seal, hashed to
  a manifest (`eval_bank_manifest.json`). Items were drawn before hypotheses were
  written and are not re-sampled, re-labelled, or filtered after seal.
- **Validator:** `validator.py` — exact-match comparison per field after whitespace
  normalization and case folding; schema validity checked against a fixed JSON schema.
  Scoring is deterministic; the validator emits one row per item per arm.
- **Sampling parameters (both arms, identical):** temperature 0.0, top_p 1.0, max
  output tokens 512, one sample per item, identical prompt template, identical system
  message, fixed seed where the runtime honors one.
- **Arms:** `A16` (16-bit baseline) and `A4` (4-bit quantized). Same weights lineage;
  the only intended difference is quantization.

## 5. Frozen set + gate discipline

Frozen at seal (declared in the experiment marker's `frozen_paths`):

- `PRE_REGISTRATION.md` (this file)
- `validator.py`
- `analysis.py`
- `eval_bank_manifest.json`

Post-seal, none of these may be edited without a logged deviation (§11). Run outputs
(`run_manifest.json`, per-item results, telemetry, summaries) are **not** frozen — they
are produced by the run and are expected to change.

## 6. Analysis plan + post-hoc policy

Pre-specified: mean exact-match accuracy per arm; paired difference A4 − A16 with a
95% bootstrap confidence interval (10,000 resamples, seed recorded); per-field-class
accuracy table; schema-validity rate per arm.

Post-hoc policy: any analysis not listed above is labelled **post-hoc** in the write-up
and cannot change a hypothesis verdict. Exploratory findings are reported as
exploratory. No hypothesis is added, removed, or reworded after seal — a scope change
requires an amendment (§11).

## 7. Confounds + controls

- Prompt template, system message, and decoding parameters held identical across arms.
- Both arms scored by the same validator invocation, same version, same run.
- Item order randomized once with a recorded seed; the same order used for both arms.
- No human in the scoring loop; no re-scoring after seeing results.

## 8. Run procedure

1. Verify the eval-bank manifest hash matches the sealed value.
2. Run arm A16 over all 200 items; write per-item results + `run_manifest.json`.
3. Run arm A4 identically.
4. Run `validator.py` over both result sets; run `analysis.py`.
5. Hash every run artifact; author the post-run integrity record.

Aborted or partial runs are recorded and re-run in full; no partial-run results are
mixed into a reported arm.

## 9. Decision thresholds

- **H1 supported** iff |mean(A4) − mean(A16)| ≤ 2.0 pp.
- **H2 supported** iff schema-validity(A4) ≥ 0.98.
- **H3 supported** iff no field class degrades by > 5.0 pp.
- A result outside a threshold is reported as **not supported**, with the observed value.
  There is no "close enough" band and no threshold adjustment after results exist.

## 10. Failure modes + abort conditions

- Eval-bank hash mismatch at run start → abort; do not run.
- Runtime crash or OOM mid-arm → discard that arm's partial output; re-run the full arm.
- Schema-validity < 0.50 in either arm → abort and report a broken-harness result rather
  than an accuracy comparison.

## 11. Deviation ledger pointer

Machine-readable deviation register: `EXPERIMENT_LEDGER.md`
(section `## Frozen-artifact deviation register`). Free-form narrative: `decisions.md`.

To touch any frozen artifact after seal: narrate the deviation in `decisions.md`, flip
that artifact's ledger row to `🔧 deviating`, edit as a corrigendum (strikethrough the
superseded text, append the new), then resolve the row to `✅ resolved`. A scope change
requires `AMENDMENT_1.md`, co-sealed the same way and added to `frozen_paths`.

## 12. Artifacts + retention

Retained: this pre-registration + its `.sha256`, the eval-bank manifest, the validator
and analysis code, `run_manifest.json`, per-item result files, the deviation ledger,
`decisions.md`, the post-run integrity record, and the final seal. Retained for as long
as the result is cited.

## 13. Reporting plan

The result is reported whichever way it lands, including "H1 not supported". The write-up
states: the sealed pre-registration hash, every deviation logged during the run, the
observed values against each threshold, and which analyses were post-hoc.

## 14. Reproduction

A third party with the eval bank, the validator, and the run manifest can re-run both
arms and re-score. The pre-registration hash in §16 is reproducible from this file's
bytes by the documented algorithm (LF-normalize, cut at the line-anchored seal header,
rstrip, append one newline, SHA-256) with no special tooling.

## 15. Roles

Single author, who is also the verifier of every hash cited here. No sub-agents are
dispatched for design, sealing, running, deviation-logging, or final-sealing.

## 16. Seal

Everything above this header is covered by the canonical hash below. This section is
excluded from the hash by design, so the hash, the run outcome, and the verdicts can be
recorded here after the fact without invalidating the seal.

- **Algorithm:** LF-normalized bytes `0 .. ^## NN. Seal` (line-anchored), `rstrip()` +
  single trailing newline, SHA-256, lowercase hex.
- **Canonical SHA-256:** `9e2e35ecd96f6ba17a74b5cd330f46ecd2499f395df2d88643873538631e25f2`
- **Prefix bytes hashed:** `6822`
- **Sealed at:** `2026-07-25T08:18:22Z`
- **Sidecar:** `PRE_REGISTRATION.md.sha256` (line 1, first token, is authoritative)
- **Computed by:** `python seal_prereg.py PRE_REGISTRATION.md`
- **External registration (optional):** `<repository DOI / record ID + its timestamp>` —
  recorded here after the fact; this section is excluded from the hash, so adding it cannot
  invalidate the seal (see `docs/USAGE.md`, third-party timestamping)

### Run record (filled after the run)

| item | value |
|---|---|
| run started | `<ISO-8601 UTC>` |
| run completed | `<ISO-8601 UTC>` |
| deviations logged | `see EXPERIMENT_LEDGER.md` |
| H1 verdict | `<supported / not supported>` + observed |
| H2 verdict | `<supported / not supported>` + observed |
| H3 verdict | `<supported / not supported>` + observed |
| post-run integrity | `POST_RUN_INTEGRITY.md` |
| final seal | `FINAL_SEAL.md` |
