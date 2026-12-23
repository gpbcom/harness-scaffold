🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🪝 [T13 AI tool settings and hooks](../README.md) › 🔌 [Interfaces](README.md) › 🔌 I-T13-01 Hook contract

# 🔌 I-T13-01 Hook contract

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

The hook contract lies between an AI coding tool and `hscaffold hook <name>`. The tool runs the command at one of its events and sends what happened; the engine decides and answers in the form the tool reads. The adapter of each tool ([I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)) wires the hooks of the catalogue ([REQ-T13-01](../requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md)) to the tool's events and translates both ways, so that a hook's logic is written once ([REQ-T13-02](../requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md)).

## 🕹️ Operations

| Operation | Inputs | Output | Errors |
| --- | --- | --- | --- |
| `hscaffold hook <name>` | The tool's event on the standard input; the tool's id and the mode (`local` or `ci`) from the command line the adapter wrote (Proposed: `--tool`, `--mode`) | The exit code, a message on the standard error, and, for a tool that reads one, an answer on the standard output | `SEHookUnknown`, `SEHookEventUnreadable` |
| `hscaffold hook --list` | None | Each hook, its module and the event it is wired to for each installed tool | None |
| `hook_events()` (adapter) | None | For each hook of the catalogue: the tool's event and matcher, or a `Lack` ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)) | None |
| `read_event(raw)` (adapter) | The bytes the tool sent | A `HookEvent` | `SEHookEventUnreadable` |
| `write_decision(decision)` (adapter) | A `HookDecision` | The exit code, the standard output and the standard error the tool expects | None |

## 🏷️ Data exchanged

- **`HookEvent` (Proposed):** the hook name; the tool's id; the kind (`before-shell`, `before-write`, `after-write`, `agent-stop`, `session-start`, `before-tool`); the command or the tool name; the file paths, relative to the project; the agent's task id when the orchestrator started it; the working folder; the mode.
- **`HookDecision` (Proposed):** `allow`; `refuse`, with the rule broken and the allowed way; or `report`, with the failures sent back to the agent (`check-touched`).
- **Claude Code:** `guard-git` on `PreToolUse` for `Bash`; `guard-ownership` on `PreToolUse` for `Edit`, `Write`, `MultiEdit` and `NotebookEdit`; `format-edited` on `PostToolUse`; `check-touched` on `SubagentStop`; `sync-branches` on `SessionStart`; `guard-role` on `PreToolUse` for every tool, in the CI settings only. A refusal exits 2 with its message on the standard error, which Claude Code shows to the agent.
- **The other tools:** the adapter maps each hook to the tool's own event where it has one; a hook with no event is a `Lack`, and the orchestrator runs its formatting and checks at hand-back instead.
- Nothing exchanged holds a credential ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).

## 🚨 Errors

| Error | Raised when | The engine reports |
| --- | --- | --- |
| `SEHookUnknown` | The name is not in the catalogue | The known hooks, exit code 2 |
| `SEHookEventUnreadable` | The event cannot be read | For a guard: a refusal that says the event could not be read. For the other hooks: a warning, and the action allowed |
| `SEHookTimeout` | The hook runs past its limit (Proposed: raised by the engine just before the tool's own limit) | The same rule as an unreadable event |

## 🪛 Implementations

- **One mapping per adapter:** Claude Code, Codex, Gemini CLI, Antigravity CLI and Cursor, each in its adapter's folder, found through the registry ([I-T01-03](../../../03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)).
- **The hooks:** one class per hook in the rules module (Proposed folder: `src/hscaffold/module/rule/hook/`), each reading a `HookEvent` and returning a `HookDecision`, with no knowledge of the tool.
- **The settings:** written by the adapter as managed keys ([REQ-T13-03](../requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md)), with each hook's time limit.

## 🔖 Versioning

- The contract has a version number (Proposed: `HOOK_CONTRACT_VERSION`), declared by each adapter.
- A new optional field of `HookEvent` or a new hook is a minor change; a removed or renamed field, kind or hook is a major change, and the engine refuses an adapter of another major version.
- A change is announced in the changelog and the technical documentation.

## 🧪 Tests

Every adapter passes the same contract tests, in `tests/contract/` (Proposed), on Windows, macOS and Linux:

1. A recorded event of each kind is read into the same `HookEvent` whatever the tool.
2. A refusal gives the tool's blocking answer, with the rule and the allowed way in the message.
3. A broken event is refused by a guard and allowed, with a warning, by the other hooks.
4. Each hook the adapter declares is wired to the event it names, and each one it lacks is reported.
5. No output holds a credential planted in the fixture's environment.

## ❓ Open questions

[Q10](../../../07-questions/q10-hooks-on-windows.md): how the hooks run on Windows.

---

⬆️ [Up](README.md)
