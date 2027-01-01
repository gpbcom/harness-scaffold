🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-34 Between full runs only what a fix changed is verified

# 📌 REQ-T06-34 Between full runs only what a fix changed is verified

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

**Built:** ⬜ not yet

## 🗣️ Statement

The first Verify round of a build run must run the whole suite. Later fix rounds, and the verify after the fixes of a
review, must run only the tests that mirror the changed source folders, the tests of the modules that import a changed
module, the convention checks, and the lint and type checks of the changed files, and must fall back to the whole suite
whenever that selection cannot be trusted. One more full run must happen before the code review when a selected round
touched a module that several packages import.

## 💭 Why

Verify is the one step whose time grows with the code and not with the ticket: 27 % of the agent time in P3 and 45 % in
P9 ([efficiency of P3](../../../../tickets/HARNESS-EFFICIENCY-P3.md), LV-P3-01; [of P9](../../../../tickets/HARNESS-EFFICIENCY-P9.md), LV-P9-01), and the suite outgrew one time cap after another
([L-163](../../../../tickets/LESSONS.md#l-163), [L-201](../../../../tickets/LESSONS.md#l-201), [L-207](../../../../tickets/LESSONS.md#l-207), [L-208](../../../../tickets/LESSONS.md#l-208)). CI still runs the whole suite on the
merge ([D67](../../../06-decisions/technical/d67-faster-tickets-with-the-same-gates.md)).

## ☑️ Acceptance criteria

1. Given a build run, when its first Verify round runs, then it runs the whole suite of the checks that apply, as today ([UC-F5-05](../../../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)).
2. Given a passing full verdict to compare with, when a later fix round or the verify after the fixes of a review runs, then it runs only: the tests that mirror the source folders changed since that verdict, the tests of the modules that import a changed module, the convention checks, and the lint and type checks of the changed files. The merge onto the base branch and the ticket's documents are checked as today. (Proposed) A test file that was itself changed runs too.
3. Given no passing full verdict to compare with, when such a round runs, then it runs the whole suite.
4. Given a change since that verdict to any root file of the project (its manifest, its lock file, its test configuration), to its core package or to the checks' own code ([REQ-T06-32](req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md), criterion 6), when such a round runs, then it runs the whole suite.
5. Given a language pack that cannot say which tests mirror a folder, which modules import a module or which package is the core one, or a changed file that no pack reads, when such a round runs, then it runs the whole suite. (Proposed) Each pack answers these through its interface ([I-T02-01](../../t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)).
6. Given a selected round that touched a module that several packages import, when the last fix round ends, then one more full run happens before the person is asked to review the code. (Proposed) Several means two or more.
7. Given any round, when its verdict is written, then it names the selection: whole or selected, and when selected the test targets and files it ran, and when whole the reason.
8. Given a selected round that fails, when the failure is routed, then it is routed as any other ([REQ-T06-10](req-t06-10-blocking-findings-reach-the-owners-of-their-files.md)), and a selected verdict is never recorded as a passing full verdict.

## 📊 Measure

Selected rounds run without a passing full verdict, or after a change of a root file: 0. Verdicts that name no
selection: 0.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md)

## 🧪 Tests

A sample project of several packages: a fix in one folder, in a module others import, in the lock file, in a file no
pack reads, a first round, and a round with no passing verdict. On Windows, macOS and Linux ([P9](../../../00-vision/roadmap/phases/10-p9-distribution-and-documentation.md), ticket T9.74).

## ❓ Open questions

With the fallback of criterion 3, a fix round that follows a failing first round has no passing full verdict and runs
the whole suite. Whether such a round could run the selection with the tests that failed is not decided, so it runs the
whole suite (Proposed).

---

⬅️ [REQ-T06-33 The queues of a run are measured](req-t06-33-the-queues-of-a-run-are-measured.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T06-35 A plan owns every file its tasks need](req-t06-35-a-plan-owns-every-file-its-tasks-need.md)
