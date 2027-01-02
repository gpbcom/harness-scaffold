🏠 [Harness-Scaffold specifications](../../README.md) › ⚙️ [Technical capabilities](../README.md) › 🪝 T13 AI tool settings and hooks

# ⚙️ T13 AI tool settings and hooks

**Status:** ✅ specified

Phase: P1 and P3 of the [roadmap](../../00-vision/roadmap/README.md).

## 📑 Summary

What the harness writes into each AI coding tool's own settings, and the hooks those settings run: one catalogue of hooks run through `hscaffold hook <name>` (the Git and ownership guards, formatting, checks at hand-back, branch sync at session start, and the role guard in CI) on one contract for every tool; the settings file managed key by key beside the team's own keys; personal settings never written into the project; separate settings for the agents in CI; the status line; a check of all of it in CI and in `hscaffold doctor`; and, in the end, the whole `.claude/` folder (and each other tool's) set up by the engine, nothing in it written by hand. It carries into the engine what the source project's `.claude/settings.json`, `.claude/ci/settings.json` and `.claude/hooks/` do today.

## 🔗 Used by

[F3 Harness lifecycle](../../02-functional/f03-harness-lifecycle/README.md), [F5 Tickets](../../02-functional/f05-tickets/README.md), [F6 Board, GitFlow and release](../../02-functional/f06-board-gitflow-and-release/README.md), [F7 Rules and enforcement](../../02-functional/f07-rules-and-enforcement/README.md), [T5 AI coding tool adapters](../../03-technical/t05-ai-coding-tool-adapters/README.md)

## 📜 Decisions

[D35](../../06-decisions/technical/d35-ai-tool-settings-and-hooks-are-managed-files.md), [D15](../../06-decisions/product/d15-managed-files-plus-overrides.md), [D24](../../06-decisions/product/d24-project-or-global-scope.md), [D40](../../06-decisions/product/d40-every-harness-command-is-a-skill.md), [D68](../../06-decisions/product/d68-every-command-in-the-catalogue-and-specifications-that-follow-the-code.md), [D70](../../06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md)

## 🗂️ Contents

| | ID | Page | Status |
|---|---|---|---|
| 📌 |  | [Requirements](requirements/README.md) | ✅ |
| 🔌 |  | [Interfaces](interfaces/README.md) | ✅ |

---

⬅️ [T12 Rendering and capture](../t12-rendering-and-capture/README.md) · ⬆️ [Up](../README.md) · ➡️ [Repository layout](../repository-layout.md)
