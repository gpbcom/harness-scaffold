🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F5-03 A file is owned by one task per wave

# 📏 BR-F5-03 A file is owned by one task per wave

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Within a wave, a file belongs to one task only. A task that needs a file another task owns waits for the next wave.

## 💭 Why

Two workers changing one file in parallel produce conflicts that no worker can resolve. File ownership also decides which agent a failure goes back to.

## 🔎 Examples

| Case | Result |
|---|---|
| Two tasks list `src/a.py` in wave 2 | The later task moves to wave 3 and the move is logged |
| A worker's patch changes a file outside its task | `integrate` refuses it and the task goes back |
| A fixer adds a new file under its task's own folder, absent from the tree and held by no other task | Allowed, appended to the task's files |
| Two tasks share a manifest and its lock file | One owns both, the other waits |

## 📍 Applies to

- [📝 UC-F5-02](../../../02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)
- [📝 UC-F5-04](../../../02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)
- [📝 UC-F5-09](../../../02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md)
- [🗃️ E-F5-02](../../../02-functional/f05-tickets/data/e-f5-02-plan-and-task.md)
- [🗃️ E-F5-04](../../../02-functional/f05-tickets/data/e-f5-04-hand-off.md)

## 🚧 Exceptions

None.

## 🎛️ Configurable

No.

## ❓ Open questions

None.

---

⬅️ [BR-F5-02 Tests come first](br-f5-02-tests-come-first.md) · ⬆️ [Up](README.md) · ➡️ [BR-F5-04 Workers hand off uncommitted patches from their own worktrees](br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md)
