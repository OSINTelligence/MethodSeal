# decisions.md — example-project-2026-07-25-b7e2

Free-form audit trail. Every deviation from the sealed methodology is narrated here
**before** the corresponding ledger row is flipped to 🔧 deviating. Append only.

---

## D1 — 2026-07-25T18:40:00Z — validator field-name collision

**What happened.** Mid-run, arm A4's outputs revealed that the eval bank uses two field
names that the validator's normalization step folded into one (`issued_date` and
`issue_date`), so two distinct fields were scored as a single field for both arms.

**Why it is a deviation.** Fixing it requires editing `validator.py`, which is a frozen
artifact declared in the pre-registration §5. The tempting move — patch the validator,
re-run, report the clean number — is exactly the silent patch this discipline exists to
prevent. So: logged first, changed second, in the open.

**Decision.** Deviate. The collision is a defect in the frozen scoring code, not a
result-dependent choice: it affects both arms identically and was not selected after
seeing which arm it favored. The fix is a corrigendum, not a rewrite.

**What changed.** `validator.py`: the normalization map's fold of `issue_date` →
`issued_date` was struck through and replaced with an explicit two-key mapping. Prior
line retained as a strikethrough comment with this deviation's ID.

**Impact on hypotheses.** H1 and H3 are affected only in that the per-field table now
has one more row; the sealed thresholds (§9) are unchanged. H2 unaffected. No threshold,
hypothesis, or analysis was modified.

**Re-run.** Both arms re-scored from the retained raw outputs with the corrected
validator; no inference was re-run, so the model outputs being scored are identical to
those produced before the deviation.

**Ledger.** `validator.py` flipped to 🔧 deviating at 18:40:00Z, corrigendum applied,
resolved to ✅ at 19:05:00Z. Pre-registration hash unchanged (the pre-reg itself was
never edited) — re-verified in-session after the corrigendum.

---

*A deviation log with an entry in it is a healthy experiment. An experiment whose
methodology never met reality usually means the methodology was written after the
results.*
