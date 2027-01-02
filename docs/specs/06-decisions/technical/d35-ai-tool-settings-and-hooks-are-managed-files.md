🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › ⚙️ [Technical](README.md) › 📜 D35 AI tool settings and hooks are managed files, specified as T13

# 📜 D35 AI tool settings and hooks are managed files, specified as T13

**Status:** ✅ decided by the owner on 2026-12-03

## 🗺️ Context

The owner asked whether the Claude Code settings and hooks are part of Harness-Scaffold, and to add them to the specifications if not. They were only touched on: two acceptance criteria of [REQ-T05-02](../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-02-claude-code.md) (the permissions refuse the Git writes; each hook calls `hscaffold hook <name>`), [UC-F7-04](../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md) (format and check edited files) and [BR-F6-01](../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md) (hooks refuse a direct push). The settings keys, the guards, the session hook, the CI settings, the personal settings and the status line that the source project's harness has had no page.

## ⚖️ Options

- Add a few acceptance criteria to the adapter requirements of T5.
- A technical capability of its own, with its requirements and the hook contract.

## 🔑 Choice

A technical capability of its own: [T13 AI tool settings and hooks](../../03-technical/t13-ai-tool-settings-and-hooks/README.md). Its settings are managed keys merged with the team's own ([D15](../../06-decisions/product/d15-managed-files-plus-overrides.md)), at project or global scope ([D24](../../06-decisions/product/d24-project-or-global-scope.md)), and every hook runs through the engine on one contract.

## 🖋️ Decided by

The owner, on 2026-12-03, asking for the settings and hooks to be specified. The capability's shape, the hook names and the limits are Claude's proposals.

## 🌱 Consequences

- Nine requirements, REQ-T13-01 to REQ-T13-09, and the hook contract I-T13-01. The owner added on the same day that, in the end, Harness-Scaffold must set up `.claude/` entirely: REQ-T13-08 lists every part of the source project's `.claude/` and what sets it up, with only the person's local settings and the run's worktrees left out. The owner then required that every other AI coding tool be configured fully too: REQ-T13-09 lists each tool's surfaces, and what a tool lacks is kept by Git hooks, the checks at hand-back or CI. An Antigravity CLI adapter is proposed (REQ-T05-08), pending [Q14](../../07-questions/q14-gemini-cli-and-cursor-changed-in-2026.md).
- Two tickets: T1.11 (the settings file of each tool, managed key by key, and the check that every file of the tool's folder is accounted for) in P1, and T3.13 (the hook catalogue beyond formatting and checks) in P3. P10 proves that the source project's `.claude/` is entirely set up by the engine.
- [📌 REQ-T05-02](../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-02-claude-code.md) points to T13 for its permissions and hooks.
- The requirements interview asks which commands the tool may run without asking ([TT-16](../../02-functional/f11-requirements-interview/question-catalogue.md#tt-16)).
- A new key under `orchestrator`, `ci-roles`, holds each agent role's tools in CI ([I-T01-02](../../03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md)).

## 🔗 Related

[T13 AI tool settings and hooks](../../03-technical/t13-ai-tool-settings-and-hooks/README.md), [T5 AI coding tool adapters](../../03-technical/t05-ai-coding-tool-adapters/README.md), [F7 Rules and enforcement](../../02-functional/f07-rules-and-enforcement/README.md)

---

⬅️ [D34 A bootstrap harness copied from the source project's](d34-bootstrap-harness-copied-from-simpleerp.md) · ⬆️ [Up](README.md) · ➡️ [D36 The source project's runnables, generic base classes and boxed banners in the engine](d36-runnables-and-generic-base-classes.md)
