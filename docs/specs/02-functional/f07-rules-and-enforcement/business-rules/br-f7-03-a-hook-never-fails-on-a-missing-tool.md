🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📏 [F7 Rules and enforcement](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F7-03 A hook never fails on a missing tool

# 📏 BR-F7-03 A hook never fails on a missing tool

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

A hook never fails a task because a tool is missing: it reports the missing tool and exits successfully, so that the task finishes and the done check decides.

## 💭 Why

A hook is a light, early check, and the verifier's done check is the full gate ([UC-F5-05](../../../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)). A hook that blocked on a missing formatter would stop a worker for an environment problem that is not the worker's. SimpleERP's hooks treat a missing tool as no failure, and report it (its TKT-13).

## 🔎 Examples

| Case | Hook result |
| --- | --- |
| The formatter is installed | The edited file is formatted, exit 0 |
| The formatter is not installed | Exit 0, prints "ruff is not installed, the file was not formatted" |
| A file the formatter needs (a workspace file) is missing | Exit 0, names the file |
| The formatter fails on a syntax error | Exit 0, prints the message, the file is unchanged |
| A lint check finds a style error | The failure goes back to the agent, at most twice |
| No heavy-work slot within the limit | No command runs, the reason is printed, the verifier decides |

A missing tool is the only case that never goes back to the agent. A real finding does.

## 📍 Applies to

[UC-F7-04](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md), [UC-F7-03](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md).

## 🚧 Exceptions

None for the hooks. The done check, which is not a hook, does fail on a missing tool and names it ([UC-F5-05](../../../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)).

## 🎛️ Configurable

No for the rule. The hooks themselves are switched on or off with `rules.hooks.format` and `rules.hooks.check` (Proposed).

## ❓ Open questions

[Q10](../../../07-questions/q10-hooks-on-windows.md) (hooks on Windows): the proposal is that hooks call `hscaffold hook <name>`, so that the rule holds on every system through the frozen binary.

---

⬅️ [BR-F7-02 What every session loads stays under its byte budget](br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md) · ⬆️ [Up](README.md) · ➡️ [BR-F7-04 Rules are rendered for each AI coding tool](br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md)
