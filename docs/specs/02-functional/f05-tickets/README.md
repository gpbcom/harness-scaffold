🏠 [Harness-Scaffold specifications](../../README.md) › 🧩 [Functional capabilities](../README.md) › 🎫 F5 Tickets

# 🧩 F5 Tickets

**Status:** ✅ specified

Phase: P5 of the [roadmap](../../00-vision/roadmap/README.md).

## 📑 Summary

The roadmap's tickets are opened, planned as task graphs, approved by a person, run by agents in parallel waves in their own worktrees through the team's AI coding tool, verified by the done check, reviewed, then committed once after the person has reviewed the code. A group of tickets runs as fast as the start rule allows, with a progress report every two minutes.

## 🧺 Scope

- **Open and plan:** `TICKET.md` from the specifications and the roadmap only, `PLAN.md` as a task graph, approved by a person.
- **Run:** waves of worker agents, tests first, each file owned by one task per wave, hand-offs integrated.
- **Verify and review:** the done check of the language packs, the reviewer's findings, the documents written.
- **Push:** the person reviews the code, then one commit and its pull request.
- **Groups and progress:** several tickets at once under the start rule; a report every two minutes; timings, tokens and the efficiency report.

## 👤 Personas

[U02 Developer](../../01-users/personas/u02-developer.md), [U01 Team lead](../../01-users/personas/u01-team-lead.md), [U05 Product owner](../../01-users/personas/u05-product-owner.md).

## 🚫 Out of scope

- Moving cards and publishing: F6.
- Writing the specifications: F4.

## ⚙️ Technical capabilities used

- [⚙️ T3 Git host adapters](../../03-technical/t03-git-host-adapters/README.md)
- [⚙️ T5 AI coding tool adapters](../../03-technical/t05-ai-coding-tool-adapters/README.md)
- [⚙️ T6 Orchestrator](../../03-technical/t06-orchestrator/README.md)

## 📜 Decisions

[D9](../../06-decisions/product/d9-modules-of-the-first-release.md), [D13](../../06-decisions/technical/d13-engine-orchestrator.md), [D43](../../06-decisions/technical/d43-workflows-as-provider-neutral-data.md), [D44](../../06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), [D47](../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [D52](../../06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md), [D48](../../06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md), [D53](../../06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md), [D57](../../06-decisions/product/d57-code-graphs-are-drawn-only-when-a-phase-ends.md), [D70](../../06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md)

## 🗂️ Contents

| | ID | Page | Status |
|---|---|---|---|
| 📝 |  | [Use cases](use-cases/README.md) | ✅ |
| 🔀 |  | [Flows](flows/README.md) | ✅ |
| 📏 |  | [Business rules](business-rules/README.md) | ✅ |
| 🗃️ |  | [Data](data/README.md) | ✅ |
| 🖥️ |  | [Terminal screens](screens/README.md) | ✅ |

---

⬅️ [F4 Specifications](../f04-specifications/README.md) · ⬆️ [Up](../README.md) · ➡️ [F6 Board, GitFlow and release](../f06-board-gitflow-and-release/README.md)
