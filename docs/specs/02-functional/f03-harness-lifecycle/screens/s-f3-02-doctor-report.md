🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › ♻️ [F3 Harness lifecycle](../README.md) › 🖥️ [Terminal screens](README.md) › 🖥️ S-F3-02 Doctor report

# 🖥️ S-F3-02 Doctor report

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 👤 Personas

[U04 Platform engineer](../../../01-users/personas/u04-platform-engineer.md), [U01 Team lead](../../../01-users/personas/u01-team-lead.md), [U02 Developer](../../../01-users/personas/u02-developer.md).

## 🧭 Purpose

Lets the person see what is installed in each scope and what is unhealthy, with the command that fixes each problem.

## 📍 Entry points

- `hscaffold doctor`, optionally `--scope project|global`.
- `hscaffold doctor --drift-only` prints only the drift block (Proposed spelling).

## 🖼️ Mock-up

```text
🩺 hscaffold doctor  ·  engine 0.4.0

  Project scope (.)                                  manifest .hscaffold/manifest.json
    ✅ ok    claude-code   installed 2.1.0, 14 managed files
    ✅ ok    gemini        installed 0.9.0, 9 managed files
    ⚠️ warn  cursor        no command-line agent: runs not available, rules written
    ✅ ok    overrides     2 applied

  Global scope (~)                                   manifest ~/.hscaffold/manifest.json
    ✅ ok    claude-code   6 managed files (agents, skills)
    ⚠️ warn  gemini        not installed on this machine

  Drift
    ❌ FAIL  .claude/agents/planner.md   edited by hand
             💡 fix: move the change to .hscaffold/overrides/, then run hscaffold upgrade
    ❌ FAIL  .gemini/GEMINI.md           missing
             💡 fix: run hscaffold upgrade

  Same file in both scopes
    ℹ️ info  .claude/agents/reviewer.md  the project file wins

  ❌ Result: 2 problems, 2 warnings                                              exit code 1
```

The wording, the version numbers and the manifest paths are Proposed.

## 🏷️ Prompts and fields

| Prompt or field | Kind | Default | Rule |
| --- | --- | --- | --- |
| Status (`ok`, `warn`, `FAIL`, `info`) | Output | | Word and symbol, never colour alone |
| Tool line | Output | | Name, installed version, number of managed files, what it lacks ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)) |
| Drift line | Output | | Path and reason (edited by hand, missing, unreadable) |
| Fix line | Output | | The command or action that fixes it |
| Result | Output | | Counts of problems and warnings, and the exit code |

`doctor` asks no question.

## 🕹️ Actions

None interactive. `--scope` narrows the screen, `--drift-only` keeps the drift block, `--json` prints the same facts as JSON on stdout (Proposed).

## ♻️ States

- **Loading:** a progress bar "Checking managed files".
- **Healthy:** every line `ok`, `Result: healthy`, exit code `0`.
- **Partial:** warnings only (a tool not installed), exit code `0` (Proposed).
- **Error:** problems listed as in the mock-up, exit code `1`.
- **Nothing installed:** `Nothing is installed in the project scope. Run: hscaffold upgrade` and exit code `2`.
- **Invalid configuration:** the field and the expected values, the manifests still listed, exit code `2`.

## ⌨️ Non-interactive mode

The same text with no colour, no progress bar and no question, which is what CI reads. The exit code is the result ([REQ-T09-02](../../../03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md), [REQ-T01-04](../../../03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md)).

## 📟 Narrow terminals and plain output

Under 80 columns the right-hand column (manifest path, exit code) moves to its own line, and each fix goes under its problem. With `NO_COLOR` or no TTY the screen has no colour and no box drawing ([REQ-T09-03](../../../03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), [REQ-T09-05](../../../03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md)). In plain output every icon becomes its ASCII marker ([REQ-T09-07](../../../03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md)).

## ♿ Accessibility

Each status is a word, so meaning never rests on colour. The screen reads top to bottom, and each problem has its fix on the next line. No animation outside a TTY.

## 🔗 Shown in

[UC-F3-05](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md), [UC-F3-04](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md) (its drift block).

## ❓ Open questions

None.

---

⬅️ [S-F3-01 Upgrade preview](s-f3-01-upgrade-preview.md) · ⬆️ [Up](README.md)
