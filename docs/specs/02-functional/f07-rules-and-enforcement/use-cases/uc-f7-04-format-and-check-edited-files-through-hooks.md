🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📏 [F7 Rules and enforcement](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F7-04 Format and check edited files through hooks

# 📝 UC-F7-04 Format and check edited files through hooks

**Status:** ✅ specified

## 📑 Summary

Each file an agent edits is formatted by a hook, and when a worker agent stops, a second hook runs the checks of the layers it touched in its own worktree. Style never reaches the person's review, and a task comes back green. Both hooks call `hscaffold hook <name>`, so they run the same on every system.

## 👤 Personas

[U02](../../../01-users/personas/u02-developer.md), [U01](../../../01-users/personas/u01-team-lead.md).

## 🎯 Goal

The edited file is formatted with its language's formatter, and the worker's change passes the light checks of its language pack before the worker hands back.

## ⚡ Trigger

The AI coding tool fires a hook: after an edit (Claude Code's PostToolUse on `Edit`, `Write` and `MultiEdit`) and when a sub-agent stops (SubagentStop). Other tools use their own events through their adapter ([REQ-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md)).

## ⏰ Frequency

The format hook runs after every edit, so tens of times for each ticket task. The check hook runs once for each stop of a worker, at most twice for each task before the verifier decides.

## 🛫 Preconditions

- The hooks are installed for the chosen AI coding tool, at the scope the adapter supports ([UC-F3-03](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md)), by `hscaffold init` or `upgrade`.
- `rules.hooks.format` and `rules.hooks.check` are `true` (default `true`).

## 🛬 Postconditions

- **Succeeded:** the edited file is formatted, and the worker's checks passed or the failures went back to the worker.
- **Failed:** nothing is blocked: a missing tool or a timeout is reported and the task finishes ([BR-F7-03](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md)).

## 👣 Main flow

1. The AI tool starts `hscaffold hook format` after an edit and sends the event on its standard input.
2. The engine reads the edited file's path and finds the formatter of its language pack whose pattern matches it ([REQ-T02-01](../../../03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md)).
3. The engine checks that the formatter's required files and tools exist, then runs it on that file only.
4. When a worker agent stops, the tool starts `hscaffold hook check`.
5. The engine finds the worker's worktree and the files it changed, and groups them by layer with the packs' layer checks.
6. The engine runs the checks of the layers touched (lint, format check, type check, the tests of the change's own parts), in the worker's worktree, never a clean tree.
7. The engine returns the failures to the agent, which fixes them, up to `rules.hooks.max-fix-rounds` times (default 2, from the source project's TKT-13).
8. After the last round, the hook lets the worker finish, and the verifier's full done check decides ([UC-F5-05](../../../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)).

## 🛤️ Alternative flows

- **2a. No formatter matches** (a Markdown file, a file of another language). The hook does nothing and exits 0.
- **5a. A change made only of documentation.** The check hook runs nothing.
- **6a. A change made only of tests.** The hook loads them (collect-only, type check) instead of running them, because tests come first ([BR-F5-02](../../../02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md)). An import of code not written yet is expected.
- **6b. Heavy work.** The hook waits for a heavy-work slot ([BR-F5-09](../../../02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md)) and, when none is free within its limit, runs no command, says why, and leaves the checks to the verifier.
- **Tools without hooks.** An adapter whose tool has no such event degrades and reports it ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)); the done check still runs every check.

## 🚨 Error flows

- **3a. The formatter or a file it needs is missing.** The hook exits 0 and prints which tool is missing ([BR-F7-03](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md)).
- **3b. The formatter fails on the file** (a syntax error). The hook exits 0, prints the formatter's message and leaves the file as it is.
- **6c. A check fails.** The hook prints each failure with its file and sends it to the agent. This is the only case where the hook asks the agent to continue.
- **6d. The hook times out or is killed.** Its process group is killed whole and nothing is left running ([BR-F5-09](../../../02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md)).
- **1a. The event is not understood.** The hook exits 0 and logs the event's shape.

## 📏 Business rules

[BR-F7-03](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md), [BR-F5-02](../../../02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md), [BR-F5-09](../../../02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md).

## 🗃️ Entities

None: a hook reads the pack's formatter and check lists and writes no entity of this capability.

## 🎛️ Commands and configuration

- `hscaffold hook format` and `hscaffold hook check` (Proposed names, [Q10](../../../07-questions/q10-hooks-on-windows.md)).
- `harness.yaml`: `rules.hooks.format`, `rules.hooks.check`, `rules.hooks.max-fix-rounds`.
- Each pack's formatter list and layer-check list, as pack data: name, a pattern on the path, the command with `{file}` or `{files}`, the files it needs.

## 📁 Files written

The hooks' entries in the AI tool's settings (`.claude/settings.json` for Claude Code, the equivalent for the others), as managed files. At run time, the edited file only.

## 🪛 Adapters involved

The AI coding tool adapters write the hook entries and decode each tool's event. The language packs hold the formatters and the layer checks.

## 🤖 AI involvement

Agents trigger the hooks by editing, and read the failures the check hook returns. They never edit the hook settings, never disable a hook and never bypass one: the guard of the engine refuses it.

## 🖥️ Terminal screens

None: a hook prints one line for each finding or missing tool, to the tool's own output.

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Agent edits a file"] --> B["hscaffold hook format"]
    B --> C{"Formatter matches the file?"}
    C -->|"No"| X["Exit 0, nothing done"]
    C -->|"Yes"| D{"Formatter and its files present?"}
    D -->|"No"| E1["Exit 0, name the missing tool"]
    D -->|"Yes"| F["Format that file only"]
    F --> G{"Formatter failed?"}
    G -->|"Yes"| E2["Exit 0, print the message"]
    G -->|"No"| H["File formatted"]
    S["Worker agent stops"] --> I["hscaffold hook check"]
    I --> J{"Documentation only?"}
    J -->|"Yes"| X
    J -->|"No"| K["Wait for a heavy-work slot"]
    K --> L{"Slot within the limit?"}
    L -->|"No"| E3["Run nothing, leave it to the verifier"]
    L -->|"Yes"| M["Run the checks of the layers touched"]
    M --> N{"A check failed?"}
    N -->|"No"| O["Worker hands back"]
    N -->|"Yes"| P{"Rounds left?"}
    P -->|"Yes"| Q["Return the failures to the agent"]
    P -->|"No"| O
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    participant Agent
    participant Tool as AI coding tool
    participant CLI as hscaffold hook
    participant Pack as Language pack
    Agent->>Tool: edit a file
    Tool->>CLI: hook format, event on stdin
    CLI->>Pack: find the formatter of the file
    Pack-->>CLI: formatter and its needs
    CLI->>CLI: run it on that file, or report the missing tool
    CLI-->>Tool: exit 0
    Agent->>Tool: stop
    Tool->>CLI: hook check
    CLI->>Pack: layer checks of the files touched
    CLI->>CLI: run them in the worker worktree
    CLI-->>Tool: failures, or exit 0
    Tool-->>Agent: failures to fix, at most twice
```

## ☑️ Acceptance criteria

1. Given the Python pack and an edited `.py` file, when the format hook runs, then only that file is formatted by the pack's formatter.
2. Given an edited `.ts` file in a TypeScript project, when the format hook runs, then the TypeScript pack's formatter formats it.
3. Given the formatter is not installed, when the format hook runs, then it exits 0 and prints the name of the missing tool.
4. Given a worker that changed only Markdown files, when the check hook runs, then it runs no command.
5. Given a worker whose change fails the lint check, when it stops, then the failures go back to the agent, and after two rounds the worker is let go.
6. Given the hooks run through the frozen binary, when an agent edits a file on Windows, macOS and Linux, then the same hook behaves the same, without a shell script.
7. Given a tool whose adapter has no stop event, when the harness is installed, then the install reports that the check hook is not installed for that tool.
8. Given a worker whose own changed files pass the check, with a failure only in another task's or another open ticket's files, when it stops, then it is let go and the failure is left to the done check ([D63](../../../06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md)).

## 🎚️ Non-functional notes

- The format hook adds under 2 seconds for a typical file; its timeout is 120 seconds and the check hook's 1,800 seconds, as in the source project's settings.
- Hooks never print secrets, and make no network call.
- Windows: the hook runs through the `hscaffold` binary, never a shell script ([Q10](../../../07-questions/q10-hooks-on-windows.md)).

## 📝 Related use cases

Before: [UC-F7-03](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md), [UC-F3-03](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md). After: [UC-F5-05](../../../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [UC-F5-04](../../../02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md).

## ❓ Open questions

[Q10](../../../07-questions/q10-hooks-on-windows.md) (hooks on Windows).

---

⬅️ [UC-F7-03 Run the convention tests of the language packs](uc-f7-03-run-the-convention-tests-of-the-language-packs.md) · ⬆️ [Up](README.md) · ➡️ [UC-F7-05 Close a harness gap](uc-f7-05-close-a-harness-gap.md)
