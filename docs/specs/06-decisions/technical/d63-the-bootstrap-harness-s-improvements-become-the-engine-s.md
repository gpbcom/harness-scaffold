🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › ⚙️ [Technical](README.md) › 📜 D63 The bootstrap harness's improvements become the engine's

# 📜 D63 The bootstrap harness's improvements become the engine's

**Status:** ✅ decided by the owner on 2026-12-29

## 🗺️ Context

Harness-Scaffold is built with a bootstrap harness, the source project's ticket harness copied into this repository and adapted
to it ([D34](d34-bootstrap-harness-copied-from-simpleerp.md)). It was meant to be removed once P5 was done, when the
engine runs the tickets itself. It is still here: while P0 to P9 ran, each gap the harness met was recorded as a
lesson, 168 of them, and most were closed in the harness with their fix, their test and their rule. The engine took over part
of it in P5, and the parity checklist of [REQ-T06-19](../../03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md)
([`docs/technical/parity.md`](../../../technical/parity.md)) shows the rest: of its 88 rows, 49 are `failing`, each a
feature of the bootstrap harness that the engine lacks.

On 2026-12-29 the owner asked that the improvements made to the bootstrap harness while building the engine be added to
the engine. Some of them are already required by the engine's specifications and only wait to be built. Others are
required by no specification, or required differently: a ticket could not build them, since a ticket states nothing the
specifications do not state ([BR-F5-06](../../02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md)).

## ⚖️ Options

| Option | Trade-off |
|---|---|
| **Specify each generic improvement the specifications lack, and build it with the failing rows of the parity checklist, in P9** | Every project gets what this repository learnt, the bootstrap harness can be removed, and nothing specific to the source project or to this repository's CI enters the engine. P9 grows by one epic |
| Build only the failing rows of the parity checklist | Less to specify, but the rows say what is missing, not how it must behave, and the improvements no specification states could not be built by a ticket |
| Leave them to P10, when the source project moves onto the engine | No change to P9, but 1.0.0 ships without what this repository needed to run its own tickets, and P10 would meet every gap again |

## 🔑 Choice

The improvements of the bootstrap harness become the engine's in P9: each one that a generic engine needs and that no
specification requires, or that one requires differently, gets the requirement or rule of the table below, and the
tickets that build them also close the failing rows of the parity checklist that the specifications already require.

| Improvement | Where the bootstrap harness has it | The engine's specification that now requires it |
|---|---|---|
| One cap on the agents running and one on the agents started per minute, shared by every session and repository of the machine, the stricter setting winning, every slot given back however its agent ends, a run stopped by hand included, and a throttle that never blocks the work by its own failure | TKT-35, `.claude/hooks/throttle.py`, lessons L-77 and L-161 | [📌 REQ-T06-28](../../03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), beside the budget of requests and tokens of [REQ-T06-09](../../03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md) |
| The watch goes on while an agent is inside a long tool call, a run resumed after a hand stop reads as running, a run whose session died is not live, a worktree that vanishes is skipped, a cancelled check counts as failed and a pull request that conflicts with the development branch is shown | TKT-9, `progress.py watch`, L-66, L-110, L-138, L-143, L-194, L-197 | [📌 REQ-T06-29](../../03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), beside [REQ-T06-06](../../03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md) and [REQ-T06-13](../../03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md) |
| Only a material change of an approved task runs it again: a wording fix runs no task again and keeps the push approval, a task with no recorded definition runs again, and a ticket's own documents are never given to a task | TKT-11, `ticket_tree.py`, L-166, L-178, L-182, L-183 | [📌 REQ-T06-30](../../03-technical/t06-orchestrator/requirements/req-t06-30-only-a-material-change-of-an-approved-task-runs-it-again.md), which refines criterion 4 of [REQ-T06-05](../../03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md) |
| The heavy checks never wait on themselves, one end-to-end lock inside a heavy slot, a hand-back check that gives up its wait and leaves the checks to the done check, and the temporary files of the test tools kept with their run, none in a shared temporary folder or in a session's own folder | TKT-27, `docs/harness/check-load.md`, L-47, L-157, L-158, L-192 | [📌 REQ-T06-31](../../03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), beside [REQ-T06-08](../../03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md) |
| A blocker claim is proved before a file changes hands: its one check is run once, then with the blocked task's change; a file no task owns is adopted only once proved, never by a test-writer as a source file, never when the development branch fixed it; a blocked task is retried only once its blocker's owner is integrated | TKT-19, `ticket-run.js`, `ticket_tree.py adopt`, L-134, L-135, L-185, L-186, L-187, L-195 | [📏 BR-F5-15](../../02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md), beside [REQ-T06-10](../../03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md) |
| A ticket starts only in a checkout that holds its merged prerequisites, and a file at the repository root named in an area locks that file only | TKT-16, `tickets.py check`, L-164, L-196 | [📏 BR-F5-16](../../02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md), and a new example of [BR-F5-08](../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md) |
| A group starts at once the largest set of its tickets that can run together, and a new phase is rehearsed first by one pilot ticket per new kind of area | TKT-20, `tickets.py next`, `roadmap_gantt.py pilots`, L-115 | [📏 BR-F5-17](../../02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md), which refines [UC-F5-09](../../02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md) |
| A finished ticket whose pull request goes red is fixed by a second commit of its own files on the same pull request, after its checks | TKT-5, `ticket_tree.py fixup`, L-70, L-103, L-160 | [📝 UC-F5-13](../../02-functional/f05-tickets/use-cases/uc-f5-13-fix-a-finished-ticket-on-its-open-pull-request.md), an exception to [BR-F5-05](../../02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md) |
| Every Git call runs with untranslated messages and never prompts | TKT-16, the engine's `GitCommand`, L-193 | [📌 REQ-T03-09](../../03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md) |
| The roadmap's parallel plan and its Gantt charts, the hours of each ticket size calibrated from the time measured, and the pilots of a phase | TKT-20, `roadmap_gantt.py build`, `check`, `calibrate` and `pilots` | [📌 REQ-T04-12](../../03-technical/t04-project-management-adapters/requirements/req-t04-12-the-roadmap-s-parallel-plan-calibrated-from-the-time-measured.md) |
| Every gap met is a lesson of one page that only its command writes, closed only with its fix, a test that exists and the rule that lists it | TKT-22, `lessons.py`, `docs/tickets/LESSONS.md`, L-56 | [📌 REQ-T07-12](../../03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md), beside [UC-F7-05](../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md) |
| The hand-back check sends a worker back only for its own failures, never for another task's or another open ticket's file | TKT-13, `check_touched.py`, L-148, L-152, L-156 | A new criterion of [UC-F7-04](../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md) |
| The session sync also brings the shared work branch up to the development branch when it holds no commit of its own | TKT-25, `tickets.py sync`, `.claude/hooks/session/sync_branches.py` | A changed row of [REQ-T13-01](../../03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md) |

**Already required, built in P9.** The other failing rows of the parity checklist are features the specifications
already state and the engine has not built: the reuse of a passed verdict and the verdict a code change voids
([UC-F5-05](../../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)), the confirm-only review and the
explanation documents ([UC-F5-06](../../02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)), the checks
run again before the commit and the diff of one ticket
([UC-F5-07](../../02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md),
[UC-F5-08](../../02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md)),
the progress source, the review timer and the hand stop
([REQ-T06-06](../../03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md),
[REQ-T06-13](../../03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md)),
the area lock, the issue references and `--force` ([BR-F5-08](../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md),
[UC-F5-09](../../02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md)), the start gate on a
phase's efficiency report ([UC-F7-06](../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md)),
the screens a ticket lists ([UC-F5-01](../../02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md)),
the routing of a hand-off's other files ([REQ-T06-10](../../03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md)),
the Git hooks, the automerge workflow and the role guard ([BR-F6-01](../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md),
[UC-F6-04](../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md),
[REQ-T13-05](../../03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md)),
the board refresh ([UC-F6-01](../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
and the icons check ([REQ-T07-09](../../03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md)).
The reasoning level of each agent kind ([BR-F5-10](../../02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md))
is left to the agent kinds of [REQ-T06-21](../../03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md).

**Not carried over (decided by the owner on 2026-12-29).** What is specific to the project the engine was extracted from, to this repository's own CI, or to the bootstrap
harness's own existence stays out of the engine, and its rows of the parity checklist become `dropped` with this
decision as their record:

- the agent team of the source project's CI and its work contract (TKT-32, `work_contract.py`, `worker_checks.py`,
  `worker_handoff.py`, `worker_worktrees.py`): a feature of the source project's own specifications, dormant here, that no
  specification of the engine states;
- the shape check of every folder's README (TKT-29, `readmes.py`): a convention of the source project's `AGENT.md`, which a
  project adds as a rule of its own ([D45](../product/d45-rules-in-any-language-and-rule-packs.md)), while the code
  graphs drawn when a phase ends are already the engine's ([D57](../product/d57-code-graphs-are-drawn-only-when-a-phase-ends.md));
- the rewrite of the ticket documents after this repository's layout moved (`rewrite_ticket_documents.py`): a one-off
  migration of [D54](d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md);
- the fixes of this repository's GitHub workflows (automerge after the binaries workflow, the macOS packaging jobs, the
  Python test job's time limit, L-136, L-154, L-169) and of the harness's own reach (L-117), which no other project
  meets.

## 🖋️ Decided by

The owner, on 2026-12-29, asking that the improvements brought to the bootstrap harness be added to the engine, then
answering "Keep them dropped": the rows listed under "Not carried over" stay dropped, each with its reason. The list
of the table and the rows built are proposed by Claude from the rules, the lessons and the parity checklist
(Proposed).

## 🌱 Consequences

- One epic of [🛣️ P9](../../00-vision/roadmap/phases/10-p9-distribution-and-documentation.md) builds the table's
  requirements and the failing rows above, one ticket per area, each turning its rows of the parity checklist from
  `failing` to `carried` and removing their `xfail` marks.
- The parity checklist then holds no `failing` row and no undecided `dropped` one, so that the removal of the bootstrap
  harness is no longer held ([REQ-T06-19](../../03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md)).
  Removing it stays a step of its own, outside this decision.
- A project set up by the engine gets the throttle caps, the watch, the material-change rerun, the blocker proof, the
  fix-up, the lessons page and the parallel plan without any setting: each keeps today's behaviour where the project
  has nothing for it to act on ([D47](../vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- [📌 REQ-T03-09](../../03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md)
  records what the engine's `GitCommand` already does, so that no later change drops it.
- It rules out carrying into the engine a feature of the source project's own specifications, or a fix of this repository's own
  workflows, under the name of a harness improvement.

## 🔗 Related

[D34 A bootstrap harness copied from the source project's](d34-bootstrap-harness-copied-from-simpleerp.md),
[D41 One credit check shared by every session](d41-one-credit-check-shared-by-every-session.md),
[D47](../vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md),
[D52 Tickets that share only mergeable files run at once](../product/d52-tickets-that-share-only-mergeable-files-run-at-once.md),
[D62 Optional releases defined in the roadmap](../product/d62-optional-releases-defined-in-the-roadmap.md),
[D65](../distribution/d65-the-first-published-release-is-1-0-0-with-every-p9-epic.md),
[REQ-T06-19](../../03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md),
[T6 Orchestrator](../../03-technical/t06-orchestrator/README.md), [F5 Tickets](../../02-functional/f05-tickets/README.md)

---

⬅️ [D59 One path for every one-off agent call](d59-one-path-for-every-one-off-agent-call.md) · ⬆️ [Up](README.md) · ➡️ [D66 A model's field is never a dictionary](d66-a-model-s-field-is-never-a-dictionary.md)
