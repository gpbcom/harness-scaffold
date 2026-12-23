🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🪝 [T13 AI tool settings and hooks](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T13-02 One hook contract for every AI coding tool

# 📌 REQ-T13-02 One hook contract for every AI coding tool

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Every hook must read the event its tool sends, decide by its exit code, and say what to do when it refuses, in the same way for every tool. The adapter translates the tool's own event and answer formats to and from the contract of [I-T13-01](../interfaces/i-t13-01-hook-contract.md).

## 💭 Why

A guard that refuses without saying why leaves the agent to guess, and often to try a worse way around. A hook that fails when a formatter is missing stops the work for nothing ([BR-F7-03](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md)). One contract makes both behaviours the same on every tool and every system.

## ☑️ Acceptance criteria

1. Given a guard that refuses, when it answers, then it exits with the tool's blocking code, and its message names the rule broken and the allowed way, for example the command that opens a pull request ([REQ-T09-06](../../../03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md)).
2. Given `format-edited` with the formatter not installed, when it runs, then it exits 0 and says which tool is missing ([BR-F7-03](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md)).
3. Given an event the hook cannot read, when a guard receives it, then it refuses and says so; when `format-edited`, `check-touched` or `sync-branches` receives it, then it allows and logs a warning (Proposed: guards fail closed, the others fail open).
4. Given a hook that runs past its time limit, when the tool stops it, then the same rule applies; the time limits are written in the settings (Proposed: 10 seconds for a guard, 300 seconds for `check-touched`).
5. Given any hook, when it prints, then nothing it prints holds a credential ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
6. Given the frozen binary, when the hooks run on Windows, macOS and Linux, then the decisions are the same ([Q10](../../../07-questions/q10-hooks-on-windows.md)).

## 📊 Measure

Contract tests passed by every adapter: all of I-T13-01. A guard's answer time (Proposed): under 500 ms in 95 % of the runs of the contract suite.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md), [T5 AI coding tool adapters](../../../03-technical/t05-ai-coding-tool-adapters/README.md), [T9 Terminal experience](../../../03-technical/t09-terminal-experience/README.md).

## 🧪 Tests

The contract suite of I-T13-01, with recorded events of each tool, on the three systems; a guard fed a broken event; a formatter removed from the path.

## ❓ Open questions

[Q10](../../../07-questions/q10-hooks-on-windows.md): the language of the hooks on Windows.

---

⬅️ [REQ-T13-01 One catalogue of hooks, run through hscaffold](req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T13-03 The settings file is managed key by key](req-t13-03-the-settings-file-is-managed-key-by-key.md)
