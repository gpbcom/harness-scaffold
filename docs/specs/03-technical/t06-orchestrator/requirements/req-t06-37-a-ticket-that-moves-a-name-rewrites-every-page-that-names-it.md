🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-37 A ticket that moves a name rewrites every page that names it

# 📌 REQ-T06-37 A ticket that moves a name rewrites every page that names it

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

**Built:** ⬜ not yet

## 🗣️ Statement

When a ticket's change moves or renames a file, a folder or a command, the engine must rewrite every specification page
that names the old name, in that ticket's own change and before the person's code review, so that the person sees and
approves the rewrite with the code.

## 💭 Why

Most of the drift measured on 2027-01-01 was left by tickets that moved or renamed a file or a command and did not touch
the pages that named it
([D68](../../../06-decisions/product/d68-every-command-in-the-catalogue-and-specifications-that-follow-the-code.md)).
The engine knows the move from the ticket's own change, so it can rewrite the pages itself, and the drift check of
[REQ-T06-36](req-t06-36-the-done-check-fails-on-a-page-that-names-what-the-ticket-s-tree-lacks.md) then passes with no
work left to an agent. The person's code review keeps the rule that nothing is written without their approval
([BR-F3-08](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md),
[BR-F5-07](../../../02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)).

## ☑️ Acceptance criteria

1. Given a ticket whose change moves a file, when its last wave is integrated, then the engine finds the move with Git's rename detection between the ticket's base and its tree (Proposed: Git's default similarity), and a folder counts as moved when every file it had moved into one new folder.
2. Given a move, when the pages are rewritten, then each inline code span and each link target that names the old path names the new one, a relative link target is computed again from the page's folder, and the rest of the line is left as it was.
3. Given a ticket that removes a command and adds one that the same callable serves (for the engine, the same method of a command class), when the pages are rewritten, then (Proposed) the old command's words are replaced by the new ones; a removed command with no such pair is left to the drift check, which names it.
4. Given the rewrite, when it runs, then it changes only the pages of the specifications folder, outside their fenced blocks, and never the ticket folders or any other file (Proposed).
5. Given a rewrite, when it is done, then it is a fixed step of the engine, run after the last wave and before the Verify step, never an agent; each page it changed becomes one of the ticket's own files ([BR-F5-05](../../../02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md)), and each rewrite is an event of `PROGRESS.md` with the page, the old name and the new one.
6. Given the person's code review ([UC-F5-07](../../../02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md)), when they read the ticket's changes, then the rewritten pages are among them, and nothing is committed before their push approval.
7. Given a rewritten page that another open ticket also changes, when the done check merges the ticket onto the base branch, then a clash is reported as any other conflict, on that file ([UC-F5-05](../../../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) alternative flow 1).
8. Given `specs.sync.rewrite: false` (Proposed key, default `true`), when a ticket moves a file, then no page is rewritten, and the drift check names the old names, if it is on.
9. Given a run started again, when the rewrite runs again on the same change, then it writes nothing twice ([REQ-T01-03](../../t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).

## 📊 Measure

Pages that still name a path or a command that a merged ticket moved: 0. Rewrites made by an agent: 0. Files other than
specification pages changed by the rewrite: 0.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[F4 Specifications](../../../02-functional/f04-specifications/README.md), [F5 Tickets](../../../02-functional/f05-tickets/README.md)

## 🧪 Tests

A sample project and a ticket that moves a file, moves a folder, renames a command and removes another, with pages
naming each in prose, in tables, in links and in a fenced example; the rewrite is checked page by page, run twice, and
with the key off. On Windows, macOS and Linux
([P9](../../../00-vision/roadmap/phases/10-p9-distribution-and-documentation.md), ticket T9.78).

## ❓ Open questions

A decision page may name a path as it was when the decision was taken. (Proposed) It is rewritten like any other page,
since every page names what the code has; a page that must quote an old name puts it in a fenced block.

---

⬅️ [REQ-T06-36 The done check fails on a page that names what the ticket's tree lacks](req-t06-36-the-done-check-fails-on-a-page-that-names-what-the-ticket-s-tree-lacks.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T06-38 A merged ticket updates the statuses of the specifications](req-t06-38-a-merged-ticket-updates-the-statuses-of-the-specifications.md)
