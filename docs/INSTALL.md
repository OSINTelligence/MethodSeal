# INSTALL — installation and integration

MethodSeal v1.0.0

**Requirements:** Python 3.8 or newer. Standard library only — nothing to `pip install`.
Any OS (Linux, macOS, Windows, WSL).

There are three integration patterns. Pick the one that matches your setup:

| pattern | when | enforcement |
|---|---|---|
| **A — Claude Code** | you use Claude Code | full, automatic (both gates) |
| **B — another agent runtime** | your runtime has a pre-tool-use hook / middleware | full, after a small adapter (`docs/PORTING.md`) |
| **C — manual** | plain chat loop, any model, no hook layer | seal + re-hash, enforced by you |

---

## What the three pieces do

Before installing, know what you are placing where:

- **`experiment.md` — the workflow skill.** An instruction file your agent reads. It
  teaches the five-mode lifecycle: design+seal, resume, deviate, final-seal, status. It
  writes the registry, the marker, the pre-registration and the ledger. It is the *only*
  writer of those files.
- **`experiment_gate.py` — the enforcement hook.** A short-lived process your runtime
  runs *before* each file-edit or shell tool call. It reads the registry and the ledger
  from disk, decides allow or block, and exits. It never writes anything.
- **`seal_prereg.py` — the sealing routine.** A command you (or the agent) run to compute
  a file's canonical hash and write its `.sha256` sidecar.
- **`EXPERIMENT_DISCIPLINE.md` — the spec.** Keep it next to the skill; the skill tells
  the agent to read it, and the spec wins when the two disagree.

---

## Pattern A — Claude Code (reference implementation)

### 1. Place the files

```bash
# the skill — Claude Code loads it from its own directory, named SKILL.md
mkdir -p ~/.claude/skills/experiment
cp experiment.md              ~/.claude/skills/experiment/SKILL.md
cp EXPERIMENT_DISCIPLINE.md   ~/.claude/skills/experiment/

# the hook and the sealing routine
cp experiment_gate.py  ~/.claude/hooks/
cp seal_prereg.py      ~/.claude/hooks/
```

`seal_prereg.py` can live anywhere you can run it from; next to the hook keeps it with
the rest of the machinery. If you put it on your `PATH`, the skill's `python
seal_prereg.py <file>` calls work from any project directory.

`SKILL.md` is the documented filename. Existing installs that use lowercase `skill.md`
work on case-insensitive filesystems (Windows, default macOS); on Linux use `SKILL.md`.

### 2. Register the hook

Add a `PreToolUse` matcher group to `~/.claude/settings.json`:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Edit|Write|MultiEdit|NotebookEdit|Bash",
        "hooks": [
          {
            "type": "command",
            "command": "python -X utf8 ~/.claude/hooks/experiment_gate.py"
          }
        ]
      }
    ]
  }
}
```

If you already have a `PreToolUse` array, append this group to it rather than replacing it.

- `-X utf8` matters: the block messages contain emoji (the ledger state markers), and
  without it Windows consoles can raise an encoding error inside the hook.
- **Windows — use POSIX-style paths.** Claude Code on Windows runs hooks through Git Bash,
  which treats backslashes as escape characters. A Windows-style command like
  `"C:\\Users\\you\\.claude\\hooks\\experiment_gate.py"` fails to spawn and the hook is
  silently treated as pass-through — no error, no enforcement. Write both the interpreter
  and the hook path in POSIX form:

  ```json
  "command": "/c/Users/you/venv/Scripts/python.exe -X utf8 /c/Users/you/.claude/hooks/experiment_gate.py"
  ```

  Symptom of getting this wrong: invoking the hook by hand works (it blocks correctly), but
  nothing is ever blocked during a session. Always run the step-4 check below after editing
  `settings.json`.
- The matcher covers the five tools that can mutate a frozen artifact or launch a run.
  Reads are deliberately never gated.

### 3. Smoke-check the install

```bash
python ~/.claude/hooks/experiment_gate.py --smoke-check
```

You should see a list of `[PASS]` lines and a final `PASS -- N/N cases`. This exercises
the ledger parser, the frozen-path matcher, the deviation-state detector, the cold-start
read-coverage check, and the decision truth table. It touches no files of yours.

### 4. Confirm it is wired in, and dormant

With no experiment registered, the hook must allow everything. Feed it a payload by hand:

```bash
echo '{"tool_name":"Edit","tool_input":{"file_path":"/tmp/anything.txt"}}' | python -X utf8 ~/.claude/hooks/experiment_gate.py
echo "exit=$?"      # expect exit=0 (allow) and no output
```

Then start a session and run `/experiment --status`. With nothing registered it reports an
empty active set. That is a correctly installed, dormant system: **zero effect on normal
work until you seal your first experiment.**

### 5. First real experiment

`docs/USAGE.md` walks the whole lifecycle. The short version: `/experiment <name>` →
ratify hypotheses → seal → run. From the seal onward, the gate protects your methodology.

### Uninstall or disable

- **Disable enforcement:** remove the matcher group from `settings.json`, or delete
  `~/.claude/hooks/experiment_gate.py`. There is no bypass flag by design; disabling is a
  visible, deliberate act.
- **Uninstall entirely:** delete the hook, `~/.claude/skills/experiment/`, and (if you
  want the state gone too) `~/.claude/hooks/experiments/`. Your experiment artifacts live
  in your own project directory and are untouched.
- **Per-experiment disarm:** final-seal it (Mode D). The marker and registry entry are
  removed and the gate stops caring about that experiment's paths.

---

## Pattern B — another agent runtime

Most agent frameworks expose a "before tool execution" callback, middleware, or
interceptor. Wire it to run `experiment_gate.py` with this contract:

- **Input** — one JSON object on stdin:
  `{"tool_name": "Edit", "tool_input": {"file_path": "/abs/path/validator.py"},
  "transcript_path": "/abs/path/session.jsonl"}`.
  A shell call carries `{"command": "..."}` in `tool_input` instead of `file_path`.
- **Output** — exit `0` = allow, exit `2` = block, reason on stderr. Your runtime must
  treat exit 2 as "do not execute this tool call" and surface the message to the operator.
- **Nothing else changes.** The freeze logic, ledger parsing and cold-start check are
  runtime-independent.

Full details, adapter pseudocode and a conformance checklist: `docs/PORTING.md`.

---

## Pattern C — manual (no hook layer, any model)

The discipline still holds if you keep one rule yourself:

1. Author the pre-registration with a final `## NN. Seal` section (copy
   `EXAMPLE/PRE_REGISTRATION.md`).
2. `python seal_prereg.py PRE_REGISTRATION.md` — paste the hash into the Seal section.
   Everything above that line is now frozen.
3. Before you touch a sealed file, re-run `seal_prereg.py` on it. Hash changed and no
   deviation logged? You moved the goalposts. Stop.
4. To change a sealed artifact legitimately: write it as a corrigendum (strike the old
   text, append the new), and record it in `EXPERIMENT_LEDGER.md` + `decisions.md`.

The hook automates the "stop" in step 3. Without it, the seal plus a re-hash is still
tamper-evident — the enforcement is a property of the sealed bytes, not of the runtime.

---

## Troubleshooting

| symptom | cause / fix |
|---|---|
| Hook never fires | Matcher group not registered, the JSON has a syntax error, or (on Windows) the command uses backslash paths that Git Bash cannot spawn. Verify with the `echo … \| python …` call in step 4. |
| `UnicodeEncodeError` in the hook | Add `-X utf8` to the command (Windows). |
| Everything is allowed even after sealing | The registry is empty or the marker is unreadable — the hook fails open on purpose. Check `~/.claude/hooks/experiments/REGISTRY.json` exists and each entry's `marker` path resolves. |
| A frozen edit is blocked but you *did* log a deviation | The ledger row must carry the artifact **basename in the first cell** and `🔧` in the **second cell**, inside the `## Frozen-artifact deviation register` section. Run the arm-time parser check in the skill's Mode A step 9. |
| Cold-start gate will not release | Re-**Read** both the pre-registration and the ledger in the current session; the hook scans the session transcript tail for those reads. If your runtime does not pass `transcript_path`, this gate cannot be satisfied — see `docs/PORTING.md`. |
| Hook blocks work in an unrelated project | Only paths in an experiment's `frozen_paths`, or under its `experiment_dir` while RUNNING, are gated. If a basename collides, make `frozen_paths` precise. |
| Paths with spaces | Quote the command in `settings.json`; the hook itself normalizes and expands `~`. |
| WSL / container | Install inside the environment that actually executes the tool calls; the hook must see the same filesystem the agent edits. |
