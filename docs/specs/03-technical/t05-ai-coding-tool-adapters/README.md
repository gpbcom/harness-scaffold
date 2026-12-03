🏠 [Harness-Scaffold specifications](../../README.md) › ⚙️ [Technical capabilities](../README.md) › 🤖 T5 AI coding tool adapters

# 🤖 T5 AI coding tool adapters

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

Phase: P1 of the [roadmap](../../00-vision/roadmap/README.md).

## Summary

One interface for what the harness needs of an AI coding tool: where each kind of file goes at project and global scope (D24), how the instructions, agents, skills or commands, hooks and permissions are written, how an agent is started in headless mode with its tier, its tools and its expected output (D13), and how what the tool lacks is reported. Implemented for Claude Code, Codex, Gemini CLI and Cursor (D7), with Antigravity CLI (Proposed, [Q14](../../07-questions/q14-gemini-cli-and-cursor-changed-in-2026.md)), each configured fully ([REQ-T13-09](../t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md)).

## Used by

[F1 Project setup](../../02-functional/f01-project-setup/README.md), [F2 Project adoption](../../02-functional/f02-project-adoption/README.md), [F3 Harness lifecycle](../../02-functional/f03-harness-lifecycle/README.md), [F4 Specifications](../../02-functional/f04-specifications/README.md), [F5 Tickets](../../02-functional/f05-tickets/README.md), [F6 Board, GitFlow and release](../../02-functional/f06-board-gitflow-and-release/README.md), [F7 Rules and enforcement](../../02-functional/f07-rules-and-enforcement/README.md), [F8 QA persona fleet](../../02-functional/f08-qa-persona-fleet/README.md), [F9 Team collaboration](../../02-functional/f09-team-collaboration/README.md), [F10 UI mock-ups and screenshots](../../02-functional/f10-ui-mock-ups-and-screenshots/README.md)

## Decisions

[D7](../../06-decisions/product/d7-ai-coding-tools-of-the-first-release.md), [D13](../../06-decisions/technical/d13-engine-orchestrator.md), [D24](../../06-decisions/product/d24-project-or-global-scope.md)

## Contents

| | ID | Page | Status |
|---|---|---|---|
| 📌 |  | [Requirements](requirements/README.md) | 🔄 |
| 🔌 |  | [Interfaces](interfaces/README.md) | 🔄 |

---

⬅️ [T4 Project-management adapters](../t04-project-management-adapters/README.md) · ⬆️ [Up](../README.md) · ➡️ [T6 Orchestrator](../t06-orchestrator/README.md)
