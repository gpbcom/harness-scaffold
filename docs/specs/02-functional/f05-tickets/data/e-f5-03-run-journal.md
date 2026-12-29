🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F5-03 Run journal

# 🗃️ E-F5-03 Run journal

**Status:** ✅ specified

## 🧭 Purpose

The run journal records, as a run goes, each task's state, its timings and its hand-off, so that a stopped run resumes and the efficiency report is written from facts ([REQ-T06-05](../../../03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md)).

## 🏷️ Fields

| Field | Type | Required | Rule | Example |
|---|---|---|---|---|
| `ticket` | ticket ID | yes |  | `T1.01` |
| `plan-digest` | hash | yes | The approved plan's json block, to detect a change | `sha256:...` |
| `own-files` | list of paths | yes | The files the ticket owns, starting with its folder | `docs/tickets/T1.01/` |
| `tasks[].id`, `state` | string, enum | yes | One entry per task, see the plan's lifecycle | `K03`, `integrated` |
| `tasks[].started`, `ended` | UTC timestamps | once known | ISO 8601 | `2026-12-03T09:12:00Z` |
| `tasks[].tokens` | per model counts | once known | Each API call counted once, or `not known` | `{"model": "...", "in": 1200}` |
| `tasks[].handoff` | path | once handed off | The patch of [E-F5-04](../../../02-functional/f05-tickets/data/e-f5-04-hand-off.md) | `pending/K03.patch` |
| `tasks[].definition` | digest | yes | The SHA-256 of the task's material fields when it was approved: agent, files, interface, depends-on, done-when, the code in its brief ([REQ-T06-30](../../../03-technical/t06-orchestrator/requirements/req-t06-30-only-a-material-change-of-an-approved-task-runs-it-again.md), Proposed) | `9f2c...` |
| `events` | list | no | Time, event, by, result: the table of `PROGRESS.md` | `Wave 1: 5 of 5 done` |

## 🧬 Relations

- One per [E-F5-01](../../../02-functional/f05-tickets/data/e-f5-01-ticket.md).
- Holds the approved [E-F5-02](../../../02-functional/f05-tickets/data/e-f5-02-plan-and-task.md).
- Points to the [E-F5-04](../../../02-functional/f05-tickets/data/e-f5-04-hand-off.md) of each task.

## ♻️ Lifecycle

1. Created when the first run of a ticket passes its gate.
2. Updated as each task starts, hands off and is integrated.
3. Read by a re-run, which skips the integrated tasks ([UC-F5-11](../../../02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md)).
4. Closed when the ticket is finished. The folder's `PROGRESS.md` stays.

## 📍 Where it is stored

In the Git directory of the main checkout, `.git/hscaffold/<ID>/state.json` and `pending/`, so that it is never committed. The events and timings are mirrored in `docs/tickets/<ID>/PROGRESS.md`, which is committed.

## 🛂 Format and validation

JSON written atomically after each change. An unreadable file is reported, and the integrated tasks are rebuilt from the records of the Git directory where possible. Timestamps are UTC.

## 🔗 Used by

- [📝 UC-F5-04](../../../02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)
- [📝 UC-F5-10](../../../02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md)
- [📝 UC-F5-11](../../../02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md)

## ❓ Open questions

None.

---

⬅️ [E-F5-02 Plan and task](e-f5-02-plan-and-task.md) · ⬆️ [Up](README.md) · ➡️ [E-F5-04 Hand-off](e-f5-04-hand-off.md)
