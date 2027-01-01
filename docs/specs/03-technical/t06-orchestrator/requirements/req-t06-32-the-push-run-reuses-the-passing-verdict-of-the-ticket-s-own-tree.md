🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-32 The push run reuses the passing verdict of the ticket's own tree

# 📌 REQ-T06-32 The push run reuses the passing verdict of the ticket's own tree

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

**Built:** ⬜ not yet

## 🗣️ Statement

After the person's push approval, the done check must reuse the last passing verdict while the ticket's own files and
the checks' own code are the ones that passed, even when the base branch or other open tickets moved, provided the
project's CI runs the whole suite on the merge before it merges. It must still check that the ticket's changes merge onto
the base branch, check the ticket's documents and run the convention checks, and must run the whole suite again when the
checks' own code changed.

## 💭 Why

The verdict is reused today only while the code files and the commit the clean tree starts at are unchanged
([UC-F5-05](../../../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)), so any merge of another ticket during the person's review runs
every check again. In P9, only 5 of 15 push runs reused their verdict, and their Verify steps took 4h08m14s
([efficiency of P9](../../../../tickets/HARNESS-EFFICIENCY-P9.md), LV-P9-01). The whole suite still runs on the merge, in CI, before anything reaches the
base branch ([D67](../../../06-decisions/technical/d67-faster-tickets-with-the-same-gates.md)).

## ☑️ Acceptance criteria

1. Given a ticket whose last verdict passed, whose own files and checks' own code are unchanged and whose base branch has moved, when the push run checks it, then no linter, type check or test of the whole suite runs again, and the checks of criteria 2 to 4 run.
2. Given that push run, when the ticket's changes no longer merge onto the base branch, then the check fails on each conflicting file, as today ([UC-F5-05](../../../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)), and nothing is committed.
3. Given that push run, when a document of the ticket is wrong, then the documents check fails and names it.
4. Given that push run, when the convention checks of a language pack ([UC-F7-03](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md)) are run on the ticket's changes merged onto the base branch and one fails, then the run stops with the failure and nothing is committed.
5. Given one byte of one of the ticket's own files changed since the passing verdict, when the push run checks it, then the checks run again as today.
6. Given the checks' own code changed since the passing verdict, when the push run checks it, then the whole suite runs. (Proposed) The checks' own code is the engine's version, the version of each language pack and the commands of its checks, `harness.yaml` with its overrides, and the project's root files that configure a run (its manifest, its lock file and its test configuration) as the merged tree holds them.
7. Given no passing verdict, or one that cannot be read, when the push run checks it, then the whole suite runs.
8. Given a project whose pipeline does not run the whole suite on the merge before it merges (plain Git, the hosting features off, no generated test job or one removed by an override), when the push run checks it, then a moved base branch runs the checks again, as today ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)). (Proposed) The whole suite is every test of each language pack that the change calls for.
9. Given a reused verdict, when it is written, then the verdict file and the event of `PROGRESS.md` say that it was reused, from which run, and onto which commit of the base branch the merge was checked.

## 📊 Measure

Push runs that run the whole suite while the ticket's own files and the checks' own code are unchanged, in a project
whose CI runs it on the merge: 0. Verdicts reused after a change of an own file or of the checks' code: 0.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md)

## 🧪 Tests

A sample project with a stand-in pipeline: a push run after the base branch moved, after a conflicting merge, after a
broken convention, after a change of an own file, of the pack's commands and of the lock file, and on plain Git. On
Windows, macOS and Linux ([P9](../../../00-vision/roadmap/phases/10-p9-distribution-and-documentation.md), ticket T9.72).

## ❓ Open questions

None.

---

⬅️ [REQ-T06-31 Heavy checks never wait on themselves and keep their temporary files with their run](req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T06-33 The queues of a run are measured](req-t06-33-the-queues-of-a-run-are-measured.md)
