🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F5-04 Hand-off

# 🗃️ E-F5-04 Hand-off

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

A hand-off is the uncommitted patch a worker produces in its worktree for its task. The engine integrates it into the main checkout.

## 🏷️ Fields

| Field | Type | Required | Rule | Example |
|---|---|---|---|---|
| `task` | task ID | yes |  | `K03` |
| `base-tree` | tree hash | yes | The tree the worker started from | `4b825dc...` |
| `patch` | unified diff | yes | Only changes since `base-tree`, only the task's files | `pending/K03.patch` |
| `files` | list of paths | yes | Each in the task's `files`, or new under its own folders | `src/x/graph.py` |
| `status` | enum | yes | `done`, `blocked`, `failed` | `blocked` |
| `blocked-by` | list of path and change | when blocked | Each file of another task with exactly what to change | `tests/x.py: fix the import` |
| `assumptions` | list of strings | no | Recorded in `PROGRESS.md` ([BR-F5-06](../../../02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md)) | `Used the default port` |

## 🧬 Relations

- One per task of an [E-F5-02](../../../02-functional/f05-tickets/data/e-f5-02-plan-and-task.md), recorded in the [E-F5-03](../../../02-functional/f05-tickets/data/e-f5-03-run-journal.md).

## ♻️ Lifecycle

1. `created` by the worker's last step.
2. `integrated` by the engine, in task order, after the wave.
3. `void` when its base no longer applies: its task is run again.
4. Removed with its worktree after integration ([BR-F5-04](../../../02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md)).

## 📍 Where it is stored

`.git/hscaffold/<ID>/pending/<task>.patch` in the shared Git directory (Proposed), outside every worktree.

## 🛂 Format and validation

A unified diff that `git apply --check` accepts on the main checkout, with a small JSON record beside it. A patch that touches a file outside its task is refused at integration, and the task goes back to its owner.

## 🔗 Used by

- [📝 UC-F5-04](../../../02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)
- [📝 UC-F5-05](../../../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)
- [📝 UC-F5-11](../../../02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md)

## ❓ Open questions

None.

---

⬅️ [E-F5-03 Run journal](e-f5-03-run-journal.md) · ⬆️ [Up](README.md)
