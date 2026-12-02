# PORTING — running this on any agent runtime

MethodSeal v1.0.0

The enforcement is model-agnostic because it fires at the **tool-call boundary**. The only
runtime-specific parts are the two ends: how the hook is handed a pending tool call, and
how your runtime is told "deny". Everything between them — registry loading, frozen-path
matching, ledger parsing, cold-start read coverage, the decision core — is plain
standard-library Python and needs no changes.

---

## 1. The contract

**Input** — one JSON object on stdin:

```json
{
  "tool_name": "Edit",
  "tool_input": { "file_path": "/abs/path/validator.py" },
  "transcript_path": "/abs/path/session.jsonl"
}
```

| field | required | notes |
|---|---|---|
| `tool_name` | yes | gated values: `Edit`, `Write`, `MultiEdit`, `NotebookEdit`, `Bash`. Anything else exits 0 immediately. Map your runtime's tool names onto these five. |
| `tool_input.file_path` | for edit-type calls | absolute path of the file about to be written |
| `tool_input.command` | for shell-type calls | the command string about to run |
| `transcript_path` | optional | JSONL log of this session's tool-use blocks. Enables the cold-start gate |

**Output** — exit code:

| code | meaning |
|---|---|
| `0` | allow the tool call (also returned on any internal error — fail-open) |
| `2` | block the tool call; the reason is on stderr and must be shown to the operator |

Nothing is written to stdout, so you can pipe stderr straight into your runtime's log or
back into the model's context. Returning the block message to the *model* is the useful
choice: it names the sanctioned next action, so the agent can self-correct into Mode C.

**Test the contract without any runtime:**

```bash
echo '{"tool_name":"Edit","tool_input":{"file_path":"/tmp/x.txt"}}' | python -X utf8 experiment_gate.py; echo "exit=$?"
```

## 2. The transcript, and what you lose without it

`transcript_path` should point at a JSONL file where each line is a JSON object containing
this session's tool-use records. The hook walks the tail of that file (bounded: last 2 MB /
800 lines) looking for `Read`-type blocks, matching on `name`/`tool` and
`input`/`tool_input.file_path`. It tolerates nesting, so wrapping envelopes are fine.

- **With it:** the cold-start gate works — a RUNNING experiment's build/run calls stay
  blocked until the pre-registration *and* the ledger were re-read this session.
- **Without it:** the freeze gate still binds fully (that is the core invariant). The
  cold-start gate simply can never be satisfied, so it would block every run call — to
  avoid that, either supply a transcript or keep experiments out of `RUNNING` phase and
  rely on the freeze gate alone.

If your runtime has a different session log shape, the cheapest adapter is a shim that
writes one JSON line per tool call (`{"name":"Read","input":{"file_path":"…"}}`) to a
temp file and passes that path.

## 3. Adapter shapes

**Subprocess (simplest, no code changes to the hook):**

```python
import json, subprocess

def before_tool_call(tool_name, tool_input, transcript_path=None):
    payload = {"tool_name": tool_name, "tool_input": tool_input}
    if transcript_path:
        payload["transcript_path"] = transcript_path
    p = subprocess.run(["python", "-X", "utf8", "/path/to/experiment_gate.py"],
                       input=json.dumps(payload), capture_output=True, text=True)
    if p.returncode == 2:
        raise ToolCallDenied(p.stderr.strip())   # surface the message to model + operator
    return  # allow (includes every error path: fail-open)
```

**In-process (no subprocess):** import the module and call the decision helpers directly —
`_collect_experiments()`, `_frozen_paths_norm(marker)`, `_frozen_open_deviation(marker,
path)`, `_coldstart_satisfied(seq, prereg, ledger)`, and the pure `_decide(...)` core. They
take plain values and return booleans; nothing touches global state. Wrap the whole thing
in `try/except: allow` to preserve fail-open.

**Different config location.** The hook resolves state at
`Path.home()/".claude"/"hooks"/"experiments"`. Change `HOOKS_DIR` / `EXPERIMENTS_DIR` at the
top of the file if your runtime keeps config elsewhere; nothing else depends on it. Update
the self-exclusion check `_is_self_excluded()` too — it currently keeps the gate from ever
blocking edits inside `~/.claude/**` (so you can always repair your own tooling).

## 4. What must stay identical

Change these and you break compatibility with every seal and ledger written elsewhere:

1. **The seal marker regex** — `^## \d+\. Seal` with `re.MULTILINE`, case-sensitive `Seal`.
2. **The canonical hash steps** — LF-normalize → prefix to marker → `rstrip()` → append one
   `\n` → SHA-256, lowercase hex.
3. **The ledger row contract** — artifact basename in cell 1, state emoji in cell 2, inside
   the `## Frozen-artifact deviation register` section (or whatever `section_anchor` the
   marker names); parsing stops at the next `##`.
4. **The three state markers** — `🔒` frozen, `🔧` deviating (the only one that opens the
   gate), `✅` resolved.
5. **Fail-open** — every error path allows. A false block on unrelated work is worse than a
   missed enforcement.
6. **Always-writable paths** — the ledger, `decisions.md`, and `*.sha256` sidecars, or a
   deviation could never be logged.

## 5. Conformance checklist

A port is correct when all of these hold:

- [ ] `python experiment_gate.py --smoke-check` passes on your platform.
- [ ] An edit to a path in `frozen_paths` with a `🔒 frozen` ledger row is **blocked**.
- [ ] The same edit with that row flipped to `🔧 deviating` is **allowed**.
- [ ] Flipping the row back to `✅ resolved` blocks again.
- [ ] Editing the ledger, `decisions.md`, or a `.sha256` sidecar is **never** blocked.
- [ ] Editing a run output not listed in `frozen_paths` is allowed (experiment not RUNNING).
- [ ] With a RUNNING experiment and no re-grounding reads, a shell command naming the
      experiment directory is blocked; after reading the pre-registration and the ledger it
      is allowed.
- [ ] With the registry absent or empty, nothing is ever blocked.
- [ ] A corrupted registry/marker/ledger allows the call (fail-open) rather than erroring.
- [ ] `seal_prereg.py` on the bundled `EXAMPLE/PRE_REGISTRATION.md` reproduces the hash in
      its sidecar exactly.

The last one is the interoperability test that matters: if your port reproduces that hash,
a pre-registration sealed on your stack is verifiable on anyone else's.

## 6. Porting the skill

`experiment.md` is instruction text, not code. Any runtime that can load a system prompt,
a rules file, or a "skill" can use it — the frontmatter is the only Claude Code-specific
part, and it is safe to strip. Keep the mode structure and the ordering rules (ratify
before seal; narrate before flip; corrigendum, never in-place). With no skill layer at all,
work Pattern C in `docs/INSTALL.md` by hand — the discipline is a property of the sealed
bytes, not of the tooling.
