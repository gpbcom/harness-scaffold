🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F5-04 Workers hand off uncommitted patches from their own worktrees

# 📏 BR-F5-04 Workers hand off uncommitted patches from their own worktrees

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

A worker runs in its own worktree, changes only its task's files and hands off an uncommitted patch. No agent commits, merges, rebases, stashes, resets or pushes, and every worktree is removed with its integration.

## 💭 Why

The engine alone knows what is integrated, so it alone moves the checkout. Uncommitted hand-offs make a resume and a rollback simple, and the person reviews one commit at the end ([BR-F5-05](../../../02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md)). No leftover worktree can be committed or fill a disk.

## 🔎 Examples

| Case | Result |
|---|---|
| A worker's last step | Saves its changes since its starting tree as a patch |
| A worker runs `git commit` | The engine refuses it and logs it |
| A run killed in a wave | The next run removes the worktrees of the dead process |
| A worker blocked by another task's test | Hands off, reports `blocked`, never works around it |

## 📍 Applies to

- [📝 UC-F5-04](../../../02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)
- [📝 UC-F5-05](../../../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)
- [📝 UC-F5-11](../../../02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md)
- [🗃️ E-F5-04](../../../02-functional/f05-tickets/data/e-f5-04-hand-off.md)

## 🚧 Exceptions

The `integrator` agent resolves a conflict in the main checkout, still without committing.

## 🎛️ Configurable

No. The worktrees' parent folder is beside the main checkout and not configurable, so that no temporary folder of the system holds them.

## ❓ Open questions

None.

---

⬅️ [BR-F5-03 A file is owned by one task per wave](br-f5-03-a-file-is-owned-by-one-task-per-wave.md) · ⬆️ [Up](README.md) · ➡️ [BR-F5-05 One commit per ticket, with only its own files](br-f5-05-one-commit-per-ticket-with-only-its-own-files.md)
