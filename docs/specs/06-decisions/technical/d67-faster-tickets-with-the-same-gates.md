🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › ⚙️ [Technical](README.md) › 📜 D67 Faster tickets with the same gates

# 📜 D67 Faster tickets with the same gates

**Status:** ✅ decided by the owner on 2026-12-31

## 🗺️ Context

The reports of how the phases of this roadmap were built by the bootstrap harness
([D34](d34-bootstrap-harness-copied-from-simpleerp.md)) show time spent waiting and checking again what had already
passed. The engine's ticket flow runs the same steps, so the projects it sets up would meet the same costs.

- **Checks run again.** In P9, the Verify step took 15h13m56s, 45 % of the agent time, of which 4h08m14s in the push
  runs, where only 5 of 15 reused their verdict ([efficiency of P9](../../../tickets/HARNESS-EFFICIENCY-P9.md), LV-P9-01; also
  [P3](../../../tickets/HARNESS-EFFICIENCY-P3.md), LV-P3-01). The suite grew past one time cap after another
  ([lessons L-157, L-163, L-201, L-205, L-207, L-208 and L-209](../../../tickets/LESSONS.md)).
- **Waits nobody measured.** Approved tickets waited hours or days for their first run with no event saying why
  ([P5](../../../tickets/HARNESS-EFFICIENCY-P5.md), LV-P5-09; [P9](../../../tickets/HARNESS-EFFICIENCY-P9.md), LV-P9-13), and checks waited for a heavy slot with no
  record of how long ([L-157](../../../tickets/LESSONS.md#l-157)).
- **Stops on files nobody owned.** Runs stopped for the person on a file that no task of the plan owned, though the
  ticket's own areas held it ([P0](../../../tickets/HARNESS-EFFICIENCY-P0.md), LV-P0-02; [P6](../../../tickets/HARNESS-EFFICIENCY-P6.md), LV-P6-05 and LV-P6-06;
  [P9](../../../tickets/HARNESS-EFFICIENCY-P9.md), LV-P9-06 and LV-P9-07; [L-71](../../../tickets/LESSONS.md#l-71), [L-85](../../../tickets/LESSONS.md#l-85),
  [L-88](../../../tickets/LESSONS.md#l-88)).
- **Plans written too early or blind.** A plan pinned what a prerequisite delivered differently, or waited for a
  ticket already done ([P2](../../../tickets/HARNESS-EFFICIENCY-P2.md), LV-P2-01; [P5](../../../tickets/HARNESS-EFFICIENCY-P5.md), LV-P5-04;
  [L-82](../../../tickets/LESSONS.md#l-82), [L-89](../../../tickets/LESSONS.md#l-89)).
- **A long test job before the merge.** A passing test job was cancelled at its time limit
  ([L-205](../../../tickets/LESSONS.md#l-205)).

## ⚖️ Options

| Question | Option | Trade-off |
|---|---|---|
| What the push run and the fix rounds check | **Reuse the passing verdict in the push run and check what a fix changed between full runs, with the project's CI on the merge as the net** | Much less checking. A fault that only the whole suite would show is found by the full run before the code review or by CI, not by the fix round that made it |
| | The whole suite every time | Nothing is found later, and the time grows with the suite |
| | No check in the push run, CI alone | The fastest, but a ticket that no longer merges, or breaks a convention, is only found on the pull request |
| Where the work goes | **One ticket per lever, in P9, before the publication of 1.0.0** | 1.0.0 comes with them. Five more tickets before T9.70 |
| | After 1.0.0 | Nothing waits, but the first published version has the costs described above |

## 🔑 Choice

**The engine verifies what a fix changed between full runs, and reuses a passing verdict in the push run, with CI on
the merge as the net.** Five levers, each keeping every quality gate:

| Lever | What the engine does | Requirement |
|---|---|---|
| The push run | After the person's push approval, it reuses the last passing verdict while the ticket's own files and the checks' own code are the ones that passed, and still checks the merge onto the base branch, the ticket's documents and the conventions | [📌 REQ-T06-32](../../03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md) |
| The queues | It measures each check, each wait for a slot and each refusal of the start rule | [📌 REQ-T06-33](../../03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md) |
| The fix rounds | Between full runs, it verifies only what a fix changed | [📌 REQ-T06-34](../../03-technical/t06-orchestrator/requirements/req-t06-34-between-full-runs-only-what-a-fix-changed-is-verified.md) |
| The plans | A plan owns every file its tasks need, and only a file outside the ticket's areas stops a run | [📌 REQ-T06-35](../../03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md) |
| The pipeline | The test job of a generated pipeline can be split into parallel shards | [📌 REQ-T03-10](../../03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md) |

No human control changes: the person still approves the plan
([BR-F5-01](../../02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)) and reviews the code before the push
([BR-F5-07](../../02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)), and nothing merges before the whole suite has
passed on the merge.

## 🖋️ Decided by

The owner, on 2026-12-31, asking for these five speed-ups in the engine. The keys, defaults and definitions marked
(Proposed) in the requirements are proposed by Claude, each the most conservative option where the specifications say
nothing.

## 🌱 Consequences

- The work is the epic E9.10 of [🛣️ P9](../../00-vision/roadmap/phases/10-p9-distribution-and-documentation.md), the
  tickets T9.72 to T9.76, and T9.70 waits for them
  ([D65](../distribution/d65-the-first-published-release-is-1-0-0-with-every-p9-epic.md)).
- The use cases [UC-F5-05](../../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) and
  [UC-F5-08](../../02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md) say when a check runs again.
- The business rule [BR-F5-14](../../02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md) gains one refusal of the plan check:
  an importer inside the ticket's areas with no owner.
- The reuse of a verdict and the selection rest on the project's CI. A project whose pipeline does not run the whole
  suite on the merge before it merges keeps today's push run
  ([D47](../vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- It rules out skipping the person's approvals, the convention checks or the whole suite before a merge to make a run
  faster.

## 🔗 Related

[D13 The engine orchestrates the agents](d13-engine-orchestrator.md),
[D42 CI minutes spent where they find faults](d42-ci-minutes-spent-where-they-find-faults.md),
[D63 The bootstrap harness's improvements become the engine's](d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md),
[T6 Orchestrator](../../03-technical/t06-orchestrator/README.md),
[T3 Git host adapters](../../03-technical/t03-git-host-adapters/README.md),
[F5 Tickets](../../02-functional/f05-tickets/README.md)

---

⬅️ [D66 A model's field is never a dictionary](d66-a-model-s-field-is-never-a-dictionary.md) · ⬆️ [Up](README.md)
