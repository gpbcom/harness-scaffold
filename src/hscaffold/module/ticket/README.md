<p align="center">
  <h1 align="center">🎫 <code>ticket/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The tickets module</b> turns a roadmap row into a <b>ticket page</b>, turns that page into a <b>task graph</b> that
  a person approves, and refuses to build anything before that approval. It is what keeps an AI coding agent from
  starting work that the specifications do not state.
</p>

> [!NOTE]
> **Status:** built by T5.06 for opening a ticket (`TicketOpening`), planning it (`TicketPlanning`) and the approval
> gate (`PlanApprovalGate`), by T5.07 for the run of the tasks in waves (`TicketRun`), by T5.22 for the questions
> a plan raises (`PlanQuestionReview`), and by T5.11 for the groups of tickets (`TicketGroup`, `TicketGroupRun`) and
> the start rule (`StartRule`), by T5.12 for the timings of each agent call (`TicketTimings`, recorded by `TaskWorker`),
> the code graphs of a phase that ends (`PhaseGraphDrawing`, `PhaseEnd`) and the refusal of hand-offs that hold a code
> graph (`TicketIntegration`), by T6.11 for the approvals given by the people named for them (`approval/`, with
> `ApprovalGuard`, `Approver` and `ApprovalFile`), used by the plan approval, the push approval and `ticket approve`,
> and by T5.10 for the finish of a ticket (`TicketFinish`): its one commit, its push and its pull request, by T5.25
> for the steps of each agent call (`TicketSteps`, recorded by `TaskWorker`): the provider, the model, the reasoning
> level and the turns, each `not known` when it cannot be read, and by T5.23 for the claim of a ticket by the verified
> person (`TicketAssignee`, `TicketAssigneePage` and the `SETicketAssignee*` errors, in `assignee/`) and the assignee
> condition of the start rule (`StartAssignee`), by T6.10 for the team condition of the start rule across every
> person's open tickets, pull requests and records (`StartTeam`, `PullRequestChanges`, `StartPublication`), by
> T5.18 for the workflow pack a ticket is planned with (`WorkflowPackProposal` and `TicketPackSelection`, in `pack/`),
> with the `**Workflow:**` line of `PLAN.md`, and by T6.16 for the tool of each agent kind of a run (`AgentRouting`,
> passed as `routing` to `TicketRun`, `TicketRunFactory`, `TicketWave` and `ReviewFixRound`), and by T9.55 for the
> order of the sections and the screens of a front-end ticket in its check (`TicketCheck`), the interface a tests task
> pins (`PlanArrangement`), the paths and the documents a run is given (`TicketRunGate`, `TicketDocumentGuard`) and the
> events of a task that runs again (`TicketRun`), and by T9.57 for the area lock of the start rule (`StartArea`), the
> check of a checkout behind a merged prerequisite (`StartCheckout`), the start gate on the efficiency report of a
> done phase (`StartPhaseGate`), the largest set of tickets that start together (`TicketStartChoice`), the pilot
> tickets of a phase (`TicketPilots`), the team's cap of `TicketGroupRun`, the issue references of a group
> (`TicketGroup.issue`) and the flags `--force` and `--no-pilots` of `ticket run`, and by T9.54 for the report of a ticket's runs
> (`TicketStatus`: `ticket status` once, `ticket status --watch`, and the hand stop `ticket status --stopped --run`
> with `--reason`), the review time of a ticket in its `PROGRESS.md` (`TicketReviewTimer`: `ticket review <ID> --start`
> and `--end`), the moments of the events of a `PROGRESS.md` (`TicketProgressFile.moments`), and the LAUNCH and END events that
> `TicketRun` writes in the journal of a run.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [⏳ The await chain](#️-the-await-chain)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🚀 Usage](#-usage)
- [⚙️ Configuration](#️-configuration)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

This folder is the `ticket` module of the `hscaffold` package, the engine of Harness-Scaffold. It holds the flows
behind the ticket commands: opening a ticket, planning it, gating its approval and running it in waves. Its shared base is
[`TicketFlow`](flow.py), which gives every flow the project root, its `harness.yaml` and its paths. The exceptions of the
module are in [`exception/ticket_errors.py`](exception/ticket_errors.py), and the module is one of the modules the
`command/` layer calls. The layout is set by the
[repository layout](../../../../docs/specs/03-technical/repository-layout.md), and the module is specified in
[F5, tickets](../../../../docs/specs/02-functional/f05-tickets/README.md).

T5.09 adds the review of the code of a ticket, at the end of its run ([`TicketReview`](review/review.py)), and the push
approval gate ([`PushApprovalGate`](push/approval/gate.py)), which holds the push until the person approves the code.

T6.11 adds the approvals by the people named for them ([`approval/`](approval/guard.py)). A plan, a push or a group of
plans is approved only by a person whose role the team names for that kind of approval, and every approval is recorded
with who gave it and when. A project without a `team` section keeps the F5 behaviour: nothing is checked and nothing is
recorded. An agent never approves anything.

It is used by the person who starts a ticket, and by the agents that the flows ask for a structured answer: the
ticket-writer and the planner. It reads the roadmap, the specification pages and the configuration, and writes the
files of one ticket folder, `docs/tickets/<ID>/`.

| Delivers | Specification |
| --- | --- |
| Open a ticket from its roadmap row, and write its page | [UC-F5-01](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md) |
| Plan a ticket as a task graph, for the person to approve | [UC-F5-02](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) |
| Approve a plan before anything is built | [UC-F5-03](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md) |
| Choose the workflow pack of a ticket, `default` unless the person chooses | [UC-F5-12](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md) |
| Nothing is built before a person approves the plan | [BR-F5-01](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md) |
| A plan that seems to miss something is asked about, never refused | [BR-F5-14](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md) |
| A ticket states nothing the specifications and the roadmap do not state | [BR-F5-06](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md) |
| No workflow pack removes the person's controls: a pack never changes a ticket without confirmation | [BR-F5-12](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md) |
| The plan view that the person reads | [S-F5-02](../../../../docs/specs/02-functional/f05-tickets/screens/s-f5-02-plan-view.md) |
| Run an approved plan wave by wave, until every task is integrated | [UC-F5-04](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) |
| Tests come first: a test-writer's tests load before its hand-off | [BR-F5-02](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md) |
| A file is owned by one task per wave | [BR-F5-03](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md) |
| Workers hand off uncommitted patches from their own worktrees | [BR-F5-04](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md) |
| The code of a ticket is reviewed before its push, and the person approves the push | [UC-F5-06](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), [UC-F5-07](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md) |
| The review of the code is a full review, then confirm-only fix rounds, and the push waits for the person | [BR-F5-07](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md) |
| Each agent kind runs on its tier | [BR-F5-10](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md) |
| Plan and run a group of tickets, an epic or a phase, each ticket starting when it may | [UC-F5-09](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md) |
| A ticket starts only when its prerequisites are done and no open ticket holds its files | [BR-F5-08](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md) |
| Tickets that share only mergeable files run at once, each in its own worktree | [D52](../../../../docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md) |
| The machine is never saturated | [BR-F5-09](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md) |
| Each agent call of a run records its times and tokens in `PROGRESS.md`, and a number never estimated | [REQ-T06-07](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md) |
| Code graphs are drawn only when a phase ends, never during a ticket | [D57](../../../../docs/specs/06-decisions/product/d57-code-graphs-are-drawn-only-when-a-phase-ends.md) |
| Write the efficiency report of a phase, once its code graphs are drawn | [UC-F7-06](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md) |
| One commit per ticket, with only its own files, and no code graph in it | [BR-F5-05](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md) |
| The person named for an approval approves it, from their own terminal, and an agent never does | [UC-F9-05](../../../../docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md), [BR-F9-02](../../../../docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md) |
| Every approval records who gave it, in which role and when | [BR-F9-03](../../../../docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md), [E-F9-04](../../../../docs/specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md) |
| The approver is the person behind the host account, or the person of the Git user | [REQ-T03-07](../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md) |
| Agents never take the actions reserved to a person, such as an approval | [REQ-T08-04](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md) |

## 💼 Business logic

- **A ticket is opened from the roadmap, never from memory.** The row of the roadmap gives the title, what the ticket delivers, where
  its work lives, its done check and the items it cites. A ticket whose row does not exist is refused
  ([UC-F5-01](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md)).
- **A ticket states only what the specifications state.** Every ID the row cites must have a page in `docs/specs/`, and
  the page of the ticket links each of them. A row that cites nothing needs a specification section that the draft
  links, or the ticket is refused ([BR-F5-06](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md)).
- **A page that fails its check is never accepted.** A ticket page without its sections, with its sections out of
  order, or with a link that leads nowhere, is kept as a rejected copy, and the command stops. A front-end ticket
  must list its screens under `## Screens touched`, or give a reason for having none.
- **A tests task pins the interface it tests.** A tests task names the module paths, classes, signatures and exceptions
  of what it checks, for each module it or a code task depending on it writes. A tests task that pins none is refused,
  so that the test-writer and the implementer work to one contract
  ([UC-F5-02](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)).
- **A ticket's own documents never reach a task.** A task whose files would give it `TICKET.md`, `PLAN.md`, `PROGRESS.md`
  or another of the ticket's documents, which its plan entry does not list, is refused before any agent starts
  ([REQ-T06-30](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-30-only-a-material-change-of-an-approved-task-runs-it-again.md)).
- **A plan is a graph the person can read.** Each task names its agent, the files it owns, the tasks it waits for and
  the done check. Two tasks of one wave never own one file: when they share one, the later task waits for the earlier
  one, so the wave is safe to run in parallel
  ([UC-F5-02](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)).
- **Nothing is written to a plan before its graph is valid.** A planner answer that is refused is sent back once with
  the reason, and a second refusal stops the command with no file written.
- **A plan that seems to miss something is asked about, never refused.** Once the plan is shown, each requirement the
  page states that no task covers, each task that changes storage without a data model page, and each task that changes
  an image or a chart without the Compose file is put to the person as a question. Each answer is confirmed, a kept
  question is recorded and not raised again, and the exit code never changes
  ([BR-F5-14](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md),
  [D47](../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md),
  [E-F5-02](../../../../docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md)).
- **A ticket is claimed for the verified person before it is planned or run.** Only an active person of the team who is
  verified by the host account, or stated with `hscaffold whoami --set`, claims a ticket, and an automation account never
  does. Tickets of someone else are left to them, and the unassigned ones are claimed after one confirmation, never by
  reading `git config`
  ([BR-F5-11](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md),
  [D44](../../../../docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md),
  [UC-F9-03](../../../../docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md)).
- **Nothing is built before a person approves the plan** ([BR-F5-01](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)).
  Only the person writes the approval on the first line of `PLAN.md`. The gate records the approval in `PROGRESS.md`
  once with a fingerprint of the task graph, and voids it when the plan changed after its view was written or after its
  approval
  ([UC-F5-03](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)).
- **An approved plan is never replaced.** Planning an approved ticket is refused, and the gate compares the
  fingerprint recorded with the approval at each check, so an edit made after the approval voids it.
- **The person sees what other tickets hold.** The plan view names the other open tickets whose plans list the same
  files, and the assumptions the planner made, so that a clash is seen before the approval.
- **A ticket is checked on its own changes only.** The done check builds a clean tree from the files the ticket owns,
  merges it onto the development branch when it can, and runs the checks of the language packs that its changed paths
  call for ([UC-F5-05](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)). Nothing
  is committed, and a failing check is a verdict of the report, not an error
  ([BR-F5-05](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md)).
- **Each command's exit code is the verdict.** No agent is called to judge a check
  ([REQ-T06-03](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md)).
- **The machine is never saturated.** Only a few heavy checks run at once, each holding one of a fixed number of slots
  ([BR-F5-09](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md)).
- **Tests come first, and they must load.** The plan puts the test-writers first, and a test-writer's hand-off is kept
  only when its tests load. Tests that do not load are removed and the task runs again with the problem given
  ([BR-F5-02](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md)).
- **A file is owned by one task per wave.** The tasks of a wave run at once, so no two of them own one file. A task
  blocked by a file of another task sends that file to its owner, and the owner's fix is integrated before the blocked
  task runs again ([BR-F5-03](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md)).
- **Workers hand off uncommitted patches from their own worktrees.** Each worker runs in a worktree of its own and
  hands off one uncommitted patch. The integrator applies the patches to the main checkout in task order, and a patch
  that changes a file outside its task is refused. Nothing is committed by the run
  ([BR-F5-04](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md)).
- **Each agent kind runs on its tier.** Every worker is started with the tier of its agent kind, so the cost of a run
  follows the kind of work ([BR-F5-10](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)).
- **One retry, then the run stops.** A task whose hand-off is refused, or that fails, runs once more with the reason
  given. A second failure stops the run, and the ticket is run again once the cause is corrected.
- **Blocked files go to their owner.** A task blocked by files of integrated tasks sends each file to the task that
  owns it, which runs once more to fix it. A file that no integrated task owns stops the run.
- **Nothing is done twice.** The journal of the run records each task's state, so a re-run skips the tasks already
  integrated and continues from the first wave with work left.
- **A group is resolved once, and done tickets leave it.** A reference is a ticket (`T5.11`), an epic (`E5.2`) or a
  phase (`P5`). An unknown reference stops the command, and a ticket already done is left out and reported, not run
  ([UC-F5-09](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md)).
- **A ticket starts when the start rule allows it, never before.** A ticket starts only when its prerequisites are
  done, and no open ticket, nor a live run, holds the same files. A ticket that shares only mergeable files starts at
  once in its own worktree, on its own branch ([BR-F5-08](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md),
  [D52](../../../../docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md)).
- **Done is defined once.** A ticket is done when it is merged on the development branch, or finished with its
  approval; a ticket whose every task is integrated waits for its review and is left out of the group
  ([BR-F5-08](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)).
- **A held ticket waits and never fails the group.** A ticket with a reason to wait is reported with each reason, and
  the group keeps judging the others. Only a run that stops makes the group fail.

- **Every agent call is timed, and its tokens are written as they are.** Each call of a task's agent is kept as one row
  of the timings of `PROGRESS.md`, with its task, its agent kind, its start and end in UTC and its tokens per model. A
  call whose tokens the tool does not report is written `not known`, never estimated, and a call id is never written
  twice ([REQ-T06-07](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md)).
- **Every agent call records the model it ran on.** Each call also has one row of the `## Steps` section of
  `PROGRESS.md`, with its provider, its model, its reasoning level and its turns. Any of them the tool does not report
  is written `not known`, and the turns are never guessed ([REQ-T06-18](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md)).
- **Only the person named for an approval gives it.** A plan, a push or a group of plans is approved by a person whose
  role the team names for that kind of approval. An agent is refused, and a person with none of the named roles is
  refused, with the people who hold them listed by ID, one `RoleHolders` per role
  ([UC-F9-05](../../../../docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md),
  [BR-F9-02](../../../../docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md)).
- **Every approval records who gave it and when.** The record names the person, the role, the time and the subject
  it covers, and a change of the plan makes the record stop covering it: a plan approval covers the plan's task graph,
  and a push approval covers the same task-graph digest (`plan.digest()`), not the text of the push line
  ([BR-F9-03](../../../../docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md),
  [E-F9-04](../../../../docs/specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md)).
- **Code graphs are drawn once, when a phase ends.** No ticket redraws a `.graphify/` graph, and an integrated hand-off
  that holds one is refused, so a ticket's commit carries only its own files
  ([D57](../../../../docs/specs/06-decisions/product/d57-code-graphs-are-drawn-only-when-a-phase-ends.md),
  [BR-F5-05](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md)).
- **A phase ends only when all its tickets are done.** The end of a phase draws the graphs of every README folder, then
  writes the efficiency report of the phase ([UC-F7-06](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md)).

Three rules decide when a ticket may start. A ticket starts only when its areas do not overlap a ticket already
running, and when the checkout it starts in holds the merged prerequisites it needs
([BR-F5-08](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md),
[BR-F5-16](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md)).
A group starts the largest set of tickets that can run together, with the pilot tickets of a phase first
([BR-F5-17](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md),
[UC-F5-09](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md)).
A phase that is done must have a valid efficiency report before the next phase starts
([UC-F7-06](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md)).
The mechanism is decided in [D63](../../../../docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).

## ⚙️ How it works

The two flows share one shape: read the ID, load `harness.yaml`, read the roadmap row, check what is on disk, ask an
agent for a structured answer, validate it, and write the files only when everything passes.

```mermaid
flowchart TD
    subgraph Open["hscaffold ticket open (TicketOpening)"]
        O1[Check the ID and harness.yaml] --> O2[Read the roadmap row]
        O2 --> O3{A sound TICKET.md already there?}
        O3 -- yes --> O9[Print the path and the next command]
        O3 -- no --> O4[Find the cited items in docs/specs]
        O4 --> O5[Ask the ticket-writer for a draft]
        O5 --> O11{Items found or a section link in the draft?}
        O11 -- no, with specs on --> O12[Refuse: nothing settles the ticket]
        O11 -- yes --> O6
        O6[Render TICKET.md from the template]
        O6 --> O7{Check of the page}
        O7 -- fails --> O8[TICKET.md.rejected, then stop]
        O7 -- passes --> O10[Write TICKET.md and PROGRESS.md]
        O10 --> O9
    end
    subgraph Plan["hscaffold ticket plan (TicketPlanning)"]
        P0[Check the ID and harness.yaml, read the roadmap row] --> P1b[Claim the ticket, see the claim] --> P1[Open the ticket when TICKET.md is missing] --> P1a[Write the assignee line a claim left] --> P1c[Check TICKET.md] --> P2{PLAN.md already there?}
        P2 -- approved --> P8[Refuse: approved plans are never replaced]
        P2 -- awaiting --> P9[Show the plan view]
        P2 -- no --> P3[Write the planner facts]
        P3 --> P4[Ask the planner, one retry on a refused answer]
        P4 --> P5[Arrange the waves, add the shared-file dependencies]
        P5 --> P6[Write PLAN.md and PROGRESS.md]
        P6 --> P9
        P9 --> P10[Find what the plan seems to miss]
        P10 --> P11{Terminal and plan not approved?}
        P11 -- no --> P12[Warn about each question, nothing asked]
        P11 -- yes --> P13[Show a question and read the answer]
        P13 --> P14{Edit confirmed, Yes only?}
        P14 -- no --> P15[Plan unchanged]
        P14 -- yes --> P16[Write PLAN.md, still awaiting approval]
        P13 -- keep --> P17[Reason to PROGRESS.md, not raised again]
    end
    subgraph Claim["claim of the ticket (TicketAssignee)"]
        C0{Team section?} -- no --> C1[No claim, the ticket is kept]
        C0 -- yes --> C2{Account verified as an active person?}
        C2 -- no --> C3[Refuse: run hscaffold whoami --set]
        C2 -- yes --> C4{Held by someone else?}
        C4 -- yes --> C5[Ask to leave it, then left to its holder]
        C4 -- no --> C6{Unassigned?}
        C6 -- no --> C7[Kept: already the person's]
        C6 -- yes --> C8{One confirmation, Yes?}
        C8 -- no --> C9[Refuse: not confirmed]
        C8 -- unattended --> C10[Refuse: nobody can answer, run hscaffold claim take]
        C8 -- yes --> C11[Assign on the board item, else the TICKET.md line once the page exists, record the claim]
        C7 --> C12[Ticket held by the person]
        C11 --> C12
        C5 --> C12
    end
    C12 -.->|before any agent starts| P1b
    C12 -.->|before the run starts| R0
    subgraph Gate["approval gate (PlanApprovalGate)"]
        G0{PLAN.md exists?} -- no --> G6[Refuse: no plan]
        G0 -- yes --> G1{PLAN.md approved?}
        G1 -- no --> G2[Refuse: not approved]
        G1 -- yes --> G3{Plan current?}
        G3 -- no --> G4[Void the approval, refuse: stale]
        G3 -- yes --> G7{Recorded approval matches the graph fingerprint?}
        G7 -- no --> G4
        G7 -- yes --> G5[Record the approval once, then the run goes on]
    end
    subgraph Approval["approval by a named person (ApprovalGuard)"]
        A0{Team section?} -- no --> A1[Nothing checked, nothing recorded]
        A0 -- yes --> A2{Agent variable set?}
        A2 -- yes --> A3[Refuse: an agent never approves]
        A2 -- no --> A4[Find the person: verified host account, else git config user.email]
        A4 --> A5{Active person of the team?}
        A5 -- no --> A6[Refuse: identity is no active person]
        A5 -- yes --> A7{Holds a role that approves the kind?}
        A7 -- no --> A8[Refuse: list the roles and their holders, RoleHolders]
        A7 -- yes --> A9[Append the record to approvals.json, event in PROGRESS.md]
    end
    G5 -.->|approval of a plan not yet covered| A0
    subgraph Run["run of the tasks (TicketRun)"]
        R0[Gate: approval, paths and routed tools] --> R1[Begin or resume the journal, each task with its tool]
        R1 --> R2[Remove the worktrees a killed run left]
        R2 --> R3{Wave with work left?}
        R3 -- yes --> R4[Run the wave's tasks at once, within the limit]
        R4 --> R5[Worker: own worktree, agent of its kind on its tool, hand-off, call recorded in PROGRESS.md]
        R5 --> R6{Test-writer: its tests load?}
        R6 -- no --> R7[Run the task again with the problem]
        R6 -- yes --> R8[Integrate the hand-offs in task order]
        R8 --> R9{Patch conflicts?}
        R9 -- yes --> R10[Integrator resolves it in the main checkout]
        R9 -- no --> R11{Blocked by files of other tasks?}
        R10 --> R11
        R11 -- yes --> R12[Owner fixes its file, then the task runs again]
        R11 -- no --> R13[Task integrated in the journal]
        R12 --> R3
        R13 --> R3
        R3 -- no --> R14[Print the closing line, then remove the worktrees]
        R8 -.->|hand-off holds a code graph| R15[Refused, the task runs again]
        R15 --> R5
    end
```

### Opening a ticket

1. **The ID and the configuration.** [`TicketFlow`](flow.py) checks that the ID is `T<phase>.<nn>` and loads
   `harness.yaml`, read by [`HarnessConfigFile`](../../core/config/file.py). A module switched off is refused.
2. **The roadmap row.** [`Roadmap`](opening/roadmap/roadmap.py) reads every page of `docs/specs/00-vision/roadmap/phases/`.
   A ticket row is a four-cell table line whose first cell is `T<phase>.<nn> <title>`, under a sprint heading of the
   form `### <a id="sN"></a>SN`; the other cells are `delivers`, `where` and `done_when`, with links reduced to their
   labels. The epic comes from the six-cell epic table of the page, whose tickets cell may hold IDs and ranges such as
   `T5.01 to T5.04`. The prerequisites come from `gantt/ticket-graph.json`, key `tickets`, then the ticket, then `deps`,
   and a ticket the graph lacks refuses the read. A row is returned as a `RoadmapTicketRow`.
3. **A page already sound.** If `TICKET.md` exists and passes [`TicketCheck`](opening/check/check.py), the command only
   prints its path.
4. **The cited items.** `TicketCheck` also reads the specification tree once and maps each ID to
   its page. The IDs of the row's `delivers` and `done_when` must each have a page, or the run stops with
   `SETicketItemUnknown`. This step, and the demand for a linked specification section, are skipped when `modules.specs` is
   off.
5. **The ticket-writer.** [`TicketAgent`](agent/agent.py) fills the prompt
   ([`ticket-writer.md`](../../conf/templates/ticket/ticket-writer.md)) and runs the agent. The answer becomes a `TicketDraft`, with
   its criteria written as bullets.
6. **The page.** `TicketOpening.render` fills [`ticket.md`](../../conf/templates/ticket/ticket.md) through
   [`TemplateRenderer.fill`](../../engine/managed/file/template/template.py), which replaces each `{{name}}` in one pass.
7. **The check.** `TicketCheck` gives the problems of the text: a missing section, sections out of order, a front-end
   ticket that lists no screen and gives no reason, a link that leads nowhere. A failing
   page is written to `TICKET.md.rejected` and the command stops.
8. **The write.** A sound page replaces `TICKET.md` through a temporary file, so the page is never half written. The
   previous page, if any, is kept as `TICKET.md.rejected`. [`TicketProgressFile`](progress/progress.py) then creates
   `PROGRESS.md` and records the assumptions of the draft.

### Claiming a ticket

`TicketAssignee` ([`assignee/assignee.py`](assignee/assignee.py)) makes sure the verified person holds each ticket
before it is planned or run ([BR-F5-11](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md)).
`TicketPlanning` calls `require` for one ticket, which refuses a ticket of someone else. `TicketGroupPlanning` calls
`ensure` once for the whole group, then plans each ticket, and `TicketGroupRun` calls `ensure` before the start rule
judges the group, so that the start rule's assignee condition knows the tickets the person holds. The verified account is
awaited on the Git host; the project tool's reads and the questions run on the event loop, the questions before the
work they guard starts. Its steps are:

1. **The team.** Without a team section in `harness.yaml`, no ticket is claimed: every ticket is kept, and a warning is
   logged. With a team, the verified person is found ([`Claimant`](../board/claim/person/person.py)). The account must be
   the one of an active person, else the claim is refused, with `hscaffold whoami --set <id>` as the fix
   (`SETicketAssigneeUnverified`). An automation account never claims. No `git config` value is read, and no email or
   token is logged.
2. **Every ticket first.** Each ticket is read before any question is asked. Its assignee is the one of its board item,
   or, when there is no item or the tool has no assignee field, the assignee line of its `TICKET.md`, read through
   [`TicketAssigneePage`](assignee/page/page.py). A ticket with no assignee in either place is unassigned, unless the
   local claims file already holds the person's claim of it, which is then kept.
3. **The tickets of others.** A ticket held by someone else is left to them. The person is asked whether to leave it,
   with leaving as the recommended answer, and the line `assigned to <holder>, left to them` is printed. The ticket is
   not changed, and the holder is named in the refusal of `require`.
4. **One confirmation.** The unassigned tickets are claimed after one question that lists them, with a yes by default.
   A team of one active person who already holds a claim is not asked again. A no refuses the claim
   (`SETicketAssigneeDeclined`).
5. **Nobody can answer.** When no terminal can answer, the claim stops with `SETicketAssigneeUnattended`, and the fix is
   `hscaffold claim take <tickets>`, run in a terminal.
6. **The claim.** Each confirmed ticket is assigned to the person, on its board item or in its `TICKET.md` line, and
   the claim is recorded in the local claims file. A ticket with no `TICKET.md` yet is recorded all the same, and
   `write_line` writes its line once the page is opened. A ticket the person already holds is kept, and nothing new is
   claimed for it.
7. **Refused tickets.** `TicketPlanning` raises `SETicketAssigneeHeld` for a ticket of someone else, before its page is
   opened or checked. No agent is called for a ticket the person does not hold.

### Planning a ticket

1. **The page.** The ticket is claimed first ([Claiming a ticket](#claiming-a-ticket)). A ticket with no `TICKET.md`
   is then opened, and the assignee line its claim left to the page is written. The page is checked again, so a planner
   never sees a page that fails.
2. **A plan already there.** An approved `PLAN.md` is refused. An awaiting one is only shown.
3. **The facts.** [`PlannerFacts`](plan/fact/fact.py) writes `tests-evidences/planner-facts.md` in the ticket's folder,
   the file the planner reads, with five sections. **Open tickets**: every other ticket folder with a readable
   `PLAN.md` whose push line is not approved, with the files its tasks own. **Shared files**: the files that two of
   those tickets hold. **Folders**: each path between backticks in the row's `where`, with its count of files when it is
   a folder that exists, or `new` when it ends with `/` and does not exist. **Prerequisites**: each prerequisite of the
   row, with the interfaces its plan pins, each in a tilde-fenced block, or `plan not known` when it has no readable plan.
   **Importers**: for each public name that the ticket's areas define, the files that import it, each listed
   between backticks, or `no importer`; a language pack that cannot list importers is named in the section. Its rule tells the
   planner to list each changed name in the `changes` of its task, so that every importer gets an owner.
   An empty section says `None.`.
4. **The planner.** `TicketPlanning._plan` fills [`planner.md`](../../conf/templates/ticket/planner.md) and asks the agent of the
   kind `PLANNER`. An answer is validated as a `PlanAnswer`, then arranged. A refused answer is sent back once, with its
   reason in the `problem` placeholder. A second refusal raises `SETicketPlanInvalid`. The reason, like the plan check,
   is outside text: [`planner.md`](../../conf/templates/ticket/planner.md) holds it in an untrusted block, whose
   delimiters [`BriefRenderer`](../../engine/brief/render/render.py) neutralises before the prompt is filled
   ([REQ-T08-09](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md)).
5. **The arrangement.** [`PlanArrangement`](plan/arrangement/arrangement.py) splits the tasks into waves, and makes a
   task that shares a file with an earlier task of its wave depend on that task. It records one sentence per move.
   A tests task that pins no interface for the modules it writes, or that a code task depending on it writes, is refused
   with `SEGraphInterfaceMissing`.
   The importer check ([`PlanImporters`](plan/importer/importer.py)) reads the `changes` of each task, the public names
   that it renames, moves, removes or gives another signature. A file inside the ticket's areas that imports such a name
   and that no task owns refuses the plan with `SEPlanImporterUnownedError`, which names the name and the file. The same
   file outside the areas is only a warning, and so is a name that no language pack lists
   ([REQ-T06-35](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md)).
   Only the agents of its `AGENT_ROLES` are allowed: `doc-writer`, `frontend-implementer`, `implementer` and
   `test-writer`.
6. **The file.** [`TicketPlanFile`](plan/document/document.py) writes `PLAN.md`, with the status line `**Plan:** 🟡 Awaiting approval`,
   the view between its markers and the task graph as json. Nothing is written until the arrangement is accepted.
7. **The progress.** The assumptions of the planner and each move go to `PROGRESS.md`, with one event that counts the
   tasks and the waves.
8. **The view.** `TicketPlanFile.render` renders the waves, a Mermaid graph and one section per task, and
   `TicketPlanFile.show` prints the view through the console. `PlannerFacts.holders`
   names the other open tickets that hold the same files, and `PlannerFacts.held` gives them as `TicketHolding` models.
   The view is followed by its warnings, one line each, which never refuse the plan and never change the exit code:
   - an importer of a changed name outside the ticket's areas, which the plan keeps;
   - a changed name that no language pack lists, and a pack that cannot list importers at all;
   - a brief that waits for a ticket already done, as [`PlanWaitCheck`](plan/wait/wait.py) finds it, with the done tickets
     read from the development branch ([REQ-T06-35](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md) criterion 8).
9. **The questions.** After the view, [`PlanQuestionReview`](plan/question/review/review.py) finds what the plan seems to
   miss, through [`PlanQuestionDetection`](plan/question/detection/detection.py). Three kinds of question are raised:
   - **A requirement.** Each `BR`, `NFR`, `REQ` or `UC` ID that the page of the ticket states, outside its
     `## Out of scope` and `## Assumptions` sections, and that no task covers. The prefixes are those of the
     `requirements` patterns of `app.yaml`.
   - **The data model.** A code task changes storage (the `storage` patterns), and no task changes a data model page
     (the `data-model` patterns, below `docs/`). The question is not asked when no such page exists, or when a task
     already changes one. Its target is the page when there is exactly one.
   - **The Compose file.** A code task changes an image or a chart (the `image` patterns), and no task changes a Compose
     file (the `compose` patterns, at the root). Its target is the Compose file when there is exactly one.

   Each question is shown with its options, and what each answer does is:
   - a requirement: **add a task**, which asks for the fields of the new task, or **add the requirement to the covers**
     of a task the person chooses;
   - storage or an image: **change a file** of a task the person chooses;
   - **keep**: the person gives a reason, which goes to `PROGRESS.md`, and the question is not raised again;
   - **other**: a free answer, which changes nothing.

   An edit is shown with the moves the arrangement makes, then confirmed by a question that defaults to **No**. Only a
   yes writes `PLAN.md`, still awaiting approval, and records the edit in `PROGRESS.md`. The plan is never approved
   here, and the approval stays with the person ([UC-F5-03](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)).
   Without a terminal, or when the plan is already approved, each question is printed as one warning line and nothing
   is asked. When the input ends during the questions, the rest become warnings. The questions never refuse the plan,
   and the command keeps its exit code.

### Choosing a workflow pack

A ticket is planned with a workflow pack: `default`, which is today's plan, `quick` for a small ticket or `thorough` for
a risky one ([UC-F5-12](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md),
[REQ-T06-15](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-15-quick-and-thorough-packs-beside-the-default.md)).
The packs are data: each one is a provider-neutral file of its steps ([D43](../../../../docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)).

```mermaid
flowchart TD
    A["hscaffold ticket plan ID"] --> B{"Pack named?"}
    B -->|"yes"| C{"Pack installed and valid?"}
    C -->|"no"| E1["Error: pack and problem named, nothing planned"]
    C -->|"yes"| G["Plan with the pack"]
    B -->|"no"| D["Read the ticket size, propose a pack"]
    D --> F{"A terminal to ask?"}
    F -->|"no"| W["Warning: use the set pack or default"]
    W --> G
    F -->|"yes"| H["Ask, recommended option first"]
    H --> G
    G --> I["Write PLAN.md with the pack and its version"]
```

1. **The proposal.** [`WorkflowPackProposal`](pack/proposal/proposal.py) reads the size of the ticket from the ticket
   graph, through the roadmap reader, and maps it to a pack with the `workflow-proposal` section of `app.yaml`: `S` gives
   `quick` and `L` gives `thorough`. A ticket with no size, or a size with no pack, proposes nothing. The proposal costs
   no AI call.
2. **The selection.** [`TicketPackSelection`](pack/selection/selection.py) decides the pack of one plan, in this order:
   - **A named pack** (`--workflow <pack>`) is used as it is. It is checked first: a pack that is missing, unreadable,
     invalid or whose `engine` range excludes the running engine is refused by `SETicketPackRefused`, which names the
     pack and the problem, and nothing is planned.
   - **A proposal** is asked with the recommended option first, the proposed pack, then the pack the ticket keeps.
     The person's answer is the pack.
   - **No terminal** to ask: the pack already set for the ticket, or `default`, is used, and the proposal is printed as
     a warning. This is today's behaviour, so a script never blocks.
   - **The pack recorded by a plan** is read back by `TicketPackSelection.recorded`, so that the run follows the pack the
     plan names ([FL-F5-02](../../../../docs/specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md)).
3. **The plan.** [`TicketPlanning`](plan/planning.py) plans the ticket with the chosen pack, and
   [`TicketPlanFile`](plan/document/document.py) writes the line `**Workflow:** `<pack>` version <version>` into
   `PLAN.md`, outside the view, so that the fingerprint and the json block do not hold it. The plan view of
   [S-F5-02](../../../../docs/specs/02-functional/f05-tickets/screens/s-f5-02-plan-view.md) prints the same line as
   `Workflow: <pack> <version>`.
4. **A plan already there.** An approved plan is refused with `SETicketPlanApproved`, and is never replaced. A plan
   awaiting approval is shown as it is and keeps its recorded pack: when another pack is named with `--workflow`, the
   warning `KEPT_PACK_LINE` says so and nothing is written. Replacing the plan's pack (UC-F5-12, alternative 4) is not
   delivered by this ticket.

The rules are those of [BR-F5-12](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md):
a ticket never changes pack without the person's confirmation, and a pack never removes an approval, a check or a review.

### Approving a plan

The person reads the view, then writes `**Plan:** 🟢 Approved` on the first line of `PLAN.md`. The module never writes
that line, except to void it. [`PlanApprovalGate`](plan/approval/gate.py) is the first thing a run meets:

1. The plan must exist and be approved, or the gate refuses it.
2. The plan must be current: its view must be what its json block renders now, and the fingerprint written in
   `PLAN.md` with the plan must be that of its tasks, so that a brief edited in both places is seen too. If either is
   not, the gate writes the awaiting status back, records the void event and refuses.
3. The approval is recorded once in `PROGRESS.md`, as `Plan approved by ana (lead) at <time> (graph <digest>)` when the
   project has a team, with the person, their role, the time in UTC and the fingerprint (SHA-256) of the task graph. The
   person is found as described in [Approving by name](#approving-by-name). Without a team the event is the F5 line,
   `Plan approved`, with no name. At each later check the fingerprint must still match the graph: if the json block and
   the view were both edited after the approval, the gate writes the awaiting status back, records the void event and
   refuses.
4. The check is a coroutine (`PlanApprovalGate.check`), since it may ask the host for the account. The run of the ticket
   meets the same gate first ([`TicketRunGate`](run/gate/gate.py)), and goes on only when the approval passes.

### Approving by name

`hscaffold ticket approve <refs>` ([`TicketGroupApproval`](group/approval/approval.py)) approves the awaiting plans of a
group once the person answers yes, and never runs for an agent. The same [`ApprovalGuard`](approval/guard.py) is
used by the plan gate and by the push gate ([`PushApprovalGate`](push/approval/gate.py), also a coroutine), each
with its own kind: a plan or a push.

```mermaid
sequenceDiagram
    participant P as Person
    participant F as Approval flow
    participant G as ApprovalGuard
    participant A as Approver
    participant H as Git host and git config
    participant J as approvals.json
    P->>F: Approve, or the gate asks
    F->>G: approve(kind, subject, hash, folder)
    G->>G: Refuse when HSCAFFOLD_AGENT is set
    G->>A: find()
    A->>H: Verified host account, else git config user.email
    H-->>A: Login or email
    A-->>G: Active person and the account used
    G->>G: Role of the person that approves the kind?
    G->>J: Append the record (person, role, time, subject hash)
    G-->>F: Record, written as an event in PROGRESS.md
```

- **The identity.** [`Approver`](approval/approver/approver.py) takes the verified account of the person's own host
  credential, awaited on the host adapter with no thread ([REQ-T03-07](../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md)).
  When the host cannot tell the account, the email of `git config user.email` decides, and the person is the active
  member of the team with that email. A host credential that is missing or refused is refused, never replaced by the
  Git user.
- **The agent refusal.** An agent is refused before anything else, when the environment variable `HSCAFFOLD_AGENT` is
  set and not empty ([REQ-T08-04](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).
- **The roles.** A kind of approval is named by the roles of `team.approvers`. A person with none of them is refused
  with a message that lists each role and the IDs of its active holders, so the person knows whom to ask.
  `ApprovalGuard.holders` gives one `RoleHolders` per role, with its name and the IDs of its people.
- **The record.** [`ApprovalFile`](approval/file/file.py) appends one record to `docs/tickets/<ID>/approvals.json`
  ([E-F9-04](../../../../docs/specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md)): the kind, the subject,
  the person, the role, the time, the account used and the hash of the subject. A record covers the subject only while
  its hash is the current one, and only while its person is still active and still holds the role. The refusals name
  people by ID, never by a token, an email or a login.
- **No team.** A project whose `harness.yaml` has no `team` section is unchanged from F5: the guard checks nothing and
  records nothing.

### The personal variant of a plan and its run

A person may shape the method of their own tickets, with a personal variant (REQ-T01-14, UC-F5-12): their own
workflow pack, briefs added to the agents' briefs, and rule files of their own. The variant is only a personal level:
it never weakens a control of the project (BR-F3-11, BR-F5-12). The package
[`plan/variant/`](plan/variant/variant.py) holds it, in five parts: `eligibility/` decides whether a variant applies,
`guard/` refuses what a variant may not hold, `section/` writes and reads the `**Personal variant:**` section of
`PLAN.md`, `variant.py` (`PersonalVariantResolver`) reads the variant of a person, and `exception/` holds its errors.

```mermaid
flowchart TD
    A["ticket-plan: the plan is written"] --> B{"Personal variant applies?"}
    B -- "no" --> C["PLAN.md: **Personal variant:** no personal variant"]
    B -- "yes" --> D["PLAN.md: one line per part, with the digest of the variant"]
    C --> E["Approval by the person"]
    D --> E
    E --> F["ticket-run: PlanApprovalGate"]
    F --> G{"Variant applies now and its digest matches the plan?"}
    G -- "yes" --> H["The run goes on"]
    G -- "no" --> I["Void the approval, write the current variant, ask for a new approval"]
```

**When a variant applies.** [`PersonalVariantEligibility`](plan/variant/eligibility/eligibility.py) says so for one
ticket, and the first check that fails gives the reason. A variant applies only when all of these hold:

- neither the `CI` nor the `HSCAFFOLD_SCHEDULED` environment variable is set to a value that is on: a run in CI or a
  scheduled run never gets a variant;
- the ticket is claimed, its claim is not released, and it was claimed from a verified account (the host credential);
- the person at the machine, recorded in the personal settings, is the person who holds the claim: a ticket of another
  person never gets the variant of the person at the machine.

When in doubt, no variant applies. Only the ticket ID is logged, never a path of the home folder or an account.

**The method folder.** The person's settings name the overrides folder (`method.overrides-dir`, a leading `~` is the
home folder) and the rest of the variant. The folder holds:

| Path below the folder | Holds |
| --- | --- |
| `agents/<kind>.md` | A brief added to the brief of one agent kind, after the brief of the project. The text is an addition, never a replacement |
| `packs/<name>.yaml` | A personal workflow pack, read before the installed pack of the same name |
| any other file | Refused and named by `SEPersonalVariantRefused`: only `agents/<kind>.md` and `packs/<name>.yaml` are read |

The rule files are named by `method.rules`, one path each, and `method.workflow` names the workflow pack the person
chose. A file outside the repository is read, a file inside it is refused. The resolver writes nothing.

**The refusals.** The guard refuses a variant that would change what it may not change. Each refusal names the
setting or file to fix:

- a file of the folder that is not a brief addition, or is empty: `SEPersonalVariantRefused`;
- a personal rule that takes the ID of a rule page or of a rule of a rule pack of the project: `SEPersonalVariantRefused`;
- a workflow pack that is missing, or that removes a control of the person (BR-F5-12): `SEPersonalVariantRefused`;
- a setting that names a folder which is not one, a file that cannot be read or is not UTF-8, or a missing rule file:
  `SEPersonalVariantUnreadable`;
- a file inside the repository: `SEPersonalVariantInsideRepository`.

All of them derive from `SEPersonalVariantError`, in [`exception/`](plan/variant/exception/personal_variant_errors.py).

**The `**Personal variant:**` section of `PLAN.md`.** [`PlanVariantSection`](plan/variant/section/section.py) writes the
section when the plan is written. Its head line carries the number of parts and the SHA-256 digest of the variant, which
is computed from its parts whatever their order. Each part has its own line: the kind (`workflow`, `override` or
`rule`), its name, its version when it has one, and its hash when the file is the person's own. A variant that applies to
no part is written as `**Personal variant:** no personal variant`. The digest is the one the gate compares, so a changed variant is seen.

**How the gate checks it.** At each run, [`PlanApprovalGate`](plan/approval/gate.py) compares the digest recorded in the
plan with the variant that applies now. When they are the same, the run goes on. When the variant changed, appeared,
or is gone (the ticket was handed over, or the run is in CI), the gate shows the recorded and the current lines, writes
the current variant into the plan, voids the approval with the event `Approval void: the personal variant changed`, and
asks for a new approval. With no variant, now and in the plan, the variant changes nothing, so a project without a
personal method is unchanged.

**The recorded pack.** [`TicketPackSelection.recorded`](pack/selection/selection.py) reads the pack a plan records. A
workflow line that carries a hash is a personal pack: the selection then resolves it through the personal settings, and
a refused personal settings file raises `SEPersonalSettingsUnreadable` or `SEPersonalSettingsInvalid`. A workflow line with
no hash is an installed pack, and the default pack applies when the plan records none.

### Running a ticket

`TicketRun` ([`run.py`](run/run.py)) runs the approved plan wave by wave, until every task is integrated
([UC-F5-04](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)). Its steps
are:

1. **The gate.** [`TicketRunGate`](run/gate/gate.py) passes the approval, then checks that each path a brief links or
   cites in a code span exists, or is created by a task of the plan. A path cited without a link is checked too. It
   then refuses a task whose files would give it a document of the ticket its plan entry does not list, through
   [`TicketDocumentGuard`](run/document/document.py), and checks that the configured tool is installed and has a
   headless mode. It writes nothing. A failing check stops the run before any agent starts. When a routing is set, each routed tool of
   the kinds of the plan, and of the integrator and the reviewer, is checked the same way: a tool that is not installed
   is reported with its kind and its tool, before any worktree is made
   ([`AgentRouting`](../../engine/orchestrator/routing/routing.py),
   [REQ-T06-16](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md)).
2. **The journal.** [`TicketRun`](run/run.py) begins the journal of the run, or resumes it when a stopped run left one.
   A plan changed and approved again is adopted by the journal. The worktrees a killed run left are removed. A resumed
   run writes one event to `PROGRESS.md`, with the number of tasks already integrated. Each integrated task that runs
   again writes its own event too: `runs again: its material fields changed`, or `runs again: the journal recorded no
   definition of it` when the journal holds none.
3. **The waves.** Each wave with work left runs its tasks at once, within the limit of agents of the machine
   ([`TicketWave`](run/wave/wave.py)). Before its slot, each agent takes its credit share, one request and no tokens, from the
   provider its kind is routed to ([`WaveCredit`](run/wave/credit/credit.py)), and gives the share back whatever the outcome.
   The share is one credit check shared by every session of the machine, held in lock files, so two sessions draw on one
   budget. Without `orchestrator.credit` in `harness.yaml`, nothing waits until a rate-limit hold. Tasks already integrated
   in the journal are skipped. A wave's end is written to
   `PROGRESS.md`.
4. **The workers.** Each task runs in a worktree of its own, through [`TaskWorker`](run/worker/worker.py), built by
   [`TaskWorkerFactory`](run/worker/factory/factory.py). Before its agent runs, the request gets the sandbox policy of the
   project ([`SandboxPolicyReader`](run/sandbox/sandbox.py), see [Sandboxing the agent runs](#sandboxing-the-agent-runs)).
   Its agent gets the prompt of [`WorkerPrompt`](run/prompt/prompt.py),
   filled through `BriefRenderer` from [`worker.md`](../../conf/templates/ticket/run/worker.md): the instruction of a
   fixer, passed in as outside text, sits in an untrusted block that the brief says is data. The agent hands off one
   uncommitted patch, with the files it blocks on and its assumptions. Each agent runs on the tool of
   its kind: the tool that `orchestrator.routing` names for the kind, else the first tool of `ai-tools`
   ([UC-F5-04](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md),
   [BR-F5-10](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)).
   With no routing set, every kind stays on that first tool, as before
   ([D47](../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
   The journal records the tool of each task when the task starts. A test-writer's hand-off is
   kept only when [`TicketTestLoad`](run/load/load.py) finds its tests loading. Once the agent has run, the worker records
   its call in the timings of `PROGRESS.md` through [`TicketTimings`](timing/timing.py), even when the agent failed, with
   the times of the call and its tokens, or `not known` when the tool reports none.
   When the structured answer lists untrusted texts that asked for an action (its `untrusted` key), the worker adds one
   event to `PROGRESS.md` with the task id and the count only, whatever the status of the run. No text of the list is
   logged, written or run ([REQ-T08-09](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md)).
5. **The integration.** [`TicketIntegration`](run/integration/integration.py) applies the hand-offs to the main checkout
   in task order, and records each applied task as integrated. The integrator agent runs on the tool of its kind. A patch
   that changes files outside its task is refused,
   and its task is run again. A hand-off that holds a code graph path is refused the same way, and its event is written
   to `PROGRESS.md`: no ticket step writes a code graph ([`TicketIntegration`](run/integration/integration.py),
   [D57](../../../../docs/specs/06-decisions/product/d57-code-graphs-are-drawn-only-when-a-phase-ends.md)). A patch that does not apply goes to the integrator agent in the main checkout, which must
   end done without moving HEAD, or the run stops with a conflict.
6. **The clean-up.** When every task is integrated, the closing line says that its files are in the working tree,
   uncommitted. Once the gate has passed, the worktrees of the ticket are removed whatever the outcome. Nothing is
   committed.

```mermaid
flowchart LR
    G[Gate: approval, paths, documents, tool] --> J[Journal] --> W[Waves]
    W --> K[Workers in their worktrees] --> I[Integration in task order]
    I -- conflict --> X[Integrator in the main checkout] --> I
    I -- blocked by a file --> F[Owner fixes it] --> K
    I -- all integrated --> C[Clean-up of the worktrees]
```

### Sandboxing the agent runs

The writing of the runs goes through the tool's sandbox ([REQ-T13-15](../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md)).
Before [`TaskWorker`](run/worker/worker.py) calls its agent, [`SandboxPolicyReader`](run/sandbox/sandbox.py) puts the
sandbox policy on the request: `read()` loads the `harness.yaml` of the project, with its company level, and `app.yaml`
for the hosts of each Git host. No personal level is read, so the policy is not yet layered per person as D61 describes
([D61](../../../../docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)).
The reader lists the network hosts the run may reach, and `apply()` gives back a copy of the request that carries them.
The request itself is never changed. The sandbox itself is the Claude Code adapter's: it is switched on for writing runs
(edit, write or shell) on a machine where it can run, and a read-only run, another tool or a machine without the sandbox
runs without it, unless the project requires it.

```mermaid
flowchart LR
    W[TaskWorker, before its agent call] --> A[SandboxPolicyReader.apply]
    A --> R[read: harness.yaml of the project]
    R -- no file --> D[Default policy, not required]
    R -- orchestrator.sandbox --> P[Policy: hosts and required flag]
    H[Sandbox section of app.yaml] --> L[Hosts of the Git host] --> P
    G[git.site of harness.yaml] --> P
    K[Language packs: package indexes] --> P
    P --> Q[AgentRequest with the policy]
```

How it works, step by step:

1. **The policy of the project.** `read()` loads `harness.yaml` at the root of the project. A missing file gives the
   default policy, and a warning says so. A file that cannot be read, or is invalid, or whose company level cannot be
   read, is refused with `SESandboxConfigUnreadable`.
2. **The required flag.** `policy()` sets `required` when `orchestrator.sandbox` of `harness.yaml` is `required`. Any
   other value leaves the sandbox optional.
3. **The hosts.** `hosts()` merges three sources, sorted and each kept once: the hosts of the Git host of the project,
   from the `sandbox` section of `app.yaml` (`hosts_of`, read once by `catalog()`); the host of `git.site`, when the
   project sets one; and the package indexes of the language packs of the project. A pack that cannot be loaded adds
   no host, and a warning says so.
4. **The catalogue.** `catalog()` reads the `sandbox` section of `app.yaml` once and keeps it. A missing section, or an
   invalid one, is refused with `SESandboxCatalogUnreadable`, which says to reinstall the engine or to fix the section.
5. **The request.** `apply()` copies the request with the policy on it, and the copy goes to the agent. A worker catches
   both refusals at its agent call, and records the message as the failure of that call.

The exceptions of the reader are in [`run/sandbox/exception/sandbox_errors.py`](run/sandbox/exception/sandbox_errors.py):
`SESandboxError` and its family, `SESandboxConfigUnreadable` and `SESandboxCatalogUnreadable`. The hosts of each Git
host are a model of their own, [`SandboxHostCatalog`](../../model/module/ticket/run/sandbox/sandbox.py).

### Blocker claims of a run

[`TicketClaims`](run/claim/claim.py) proves the blocker claims of a run once for both places that act on them: the
waves ([`TicketWave`](run/wave/wave.py)) and the review fix round ([`ReviewFixRound`](review/fix/fix.py)). It holds the
current ownership, the proofs of each round and the hand-offs of the ticket, and it judges a blocked task's claims
through the [`ClaimJudge`](../../engine/orchestrator/fix/judge/judge.py) of the orchestrator
([BR-F5-15](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md)).
Each claim is proved by [`PackClaimCheck`](run/check/check.py), which runs its one test target once with the test command
of the project's language packs, never the whole suite, and keeps the last lines of its output.

```mermaid
flowchart LR
    W[TicketWave or ReviewFixRound] --> J[TicketClaims judges the claims]
    J --> RT[RETURN: the worker runs again, with the output]
    J --> FX[FIX: the owner of the file runs]
    J --> GV[GIVE: the file goes to a task]
    J --> ST[STOP: rebuild or change the plan]
    FX --> OW{Owner integrated?}
    OW -- no --> HD[Held in waiting]
    OW -- yes --> RR[The blocked task runs again]
```

How the two users act on each decision:

- **The waves.** `TicketWave` holds a blocked task in `waiting` until the owners of its files are integrated in the same
  wave, then fixes the files and runs the task once more. A claim given to the blocked task, or to a coding task, is
  written into the instruction of the next run. A returned claim is written into it with the output of its check. A
  change forwarded to another task is held in `held` until its owner is integrated, and then sent to that owner, which
  runs once with the change as its instruction. A decision to stop ends the run, with the action of a rebuild or of a
  plan change.
- **The review fix round.** `ReviewFixRound` sends each blocking finding to the first task in plan order that owns its
  file, as the present owner rule does. Only the claims of a blocked fixer's `blocked_by` entries go through
  `TicketClaims` and the `ClaimJudge` of the orchestrator. A claim that stops the round raises
  `SETicketReviewFixFailed`, with the reasons of the stop. Each owner then runs once on its entries, and forwarded changes
  go to their owners in the same way.
- **The areas rule.** The judge is given the areas of the ticket, read once from its roadmap row (`StartArea.held`). A
  blocking file inside those areas that no task owns is given to the blocked task once its claim is proved, the task is
  retried, the person is not asked, and `PROGRESS.md` records the file. Only a blocking file outside the areas stops the
  run, and names it for the person ([REQ-T06-35](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md)
  criteria 5 and 6). A ticket with no area read gives no unowned file, and a warning says so.

### Checking a ticket (the done check)

`DoneCheck` ([`check.py`](done/check/check.py)) is the flow of the done check. Its `check(id)` method runs these steps
in order:

1. **The own files.** `own_files` gives the ticket's folder, then each file the tasks of its `PLAN.md` own, each once,
   in plan order. A ticket with no plan is refused with `SETicketPlanMissing`.
2. **The clean tree.** [`DoneTree`](done/check/tree/tree.py) makes a detached worktree named after the `done-check`
   task, beside the checkout. It starts at the merge base of `HEAD` and `origin/<development branch>`, or at `HEAD` when
   there is no base, copies the own files into it and stages them. The main checkout is never moved, and nothing is
   committed. Beside the tree, a scratch folder named after it with the `.tmp` suffix is made. The variables `TEMP`,
   `TMP` and `TMPDIR` of every command point at it, so the test tools, pytest's base temporary folder included, keep
   their files there, and it is removed with the tree
   ([REQ-T06-31](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md)).
3. **The merge verdict.** `_merge` applies the staged changes onto the development branch with a three-way apply. A
   conflict gives a failed verdict with one failure per conflicting file, and the checks then do not run. With no base,
   the verdict is not applicable, and its reason says why.
4. **The selection.** [`DoneSelection`](done/check/selection/selection.py) chooses the steps of each pack, from the
   changed paths, and returns one `DonePack` per pack, with its steps. The install command of a pack comes first, then its checks. When no check of the pack calls for the
   changed paths, but a changed file has one of the pack's extensions, the checks `lint`, `typecheck` and `test` run,
   in that order, when the toolchain has them. A pack with no step gets a not-applicable verdict.
5. **The gate.** [`DoneGate`](done/check/gate/gate.py), built by [`DoneGateFactory`](done/check/gate/factory/factory.py),
   runs the steps one after the other in a single run. Its verdicts are passed on exit code `0`, failed on any other
   exit code or on a timeout, and not applicable when the step's folder is not in the tree. A failed `install` step makes
   the other steps of its pack not applicable, and a failed step never stops the next ones.
6. **The evidence.** [`EvidenceFile`](done/check/evidence/evidence.py) writes one file per step in the ticket's
   `tests-evidences/` folder, named in kebab case. It holds the check, the command, the exit code and the output, with
   ANSI codes removed. The values of the environment variables whose names end in `_TOKEN`, `_SECRET`, `_PASSWORD` or
   `_API_KEY`, when they hold at least eight characters, are masked before the text is written.
7. **The event and the report.** `DoneCheck` adds one event to `PROGRESS.md`, counting the passed, failed and not
   applicable verdicts, then prints the report: one line per verdict, then its failures and the evidence folder.

**The timing.** `DoneGate` times each step from the moment its command starts to its end, and writes the duration
in seconds (`duration_s`) on its verdict, with the wait for the heavy slot (`slot_wait_s`). `initialize` takes the
heavy slot when a step is heavy, and keeps the seconds that `HeavySlot.waited_s` reports: the time the last `take`
or `take_within` waited, `0.0` when it did not wait. An end-to-end step adds the wait for the end-to-end lock to its
slot wait. A clock set back gives a duration of zero. The steps, the verdicts and the exit codes are unchanged (D47,
[D67](../../../../docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md)).

```mermaid
flowchart TD
    A[Own files: ticket folder and plan files] --> B[Clean tree: detached worktree beside the checkout]
    B --> R{Passing record with the same code, suite and base?}
    R -- no --> C{Merge onto origin develop}
    R -- yes, push run --> M[Merge again, then the convention steps only]
    R -- yes, other run --> I
    C -- conflicts --> F[Failed merge verdict, no check runs]
    C -- applies or no base --> D[Select the steps of each pack]
    D --> E[Take a heavy slot when a step is heavy, then the end-to-end lock for an e2e step]
    M --> E
    E --> G[Run the steps, one verdict per step]
    G --> H[Evidence file per step, secrets masked]
    H --> I[Event in PROGRESS.md and the report]
    I --> J[Remove the clean tree]
    F --> I
```

The tree is removed in a `finally`, so it is removed whatever happens.

**The failures.** [`ToolOutput`](done/check/output/output.py) reads the first ten failures of a failed command
(`FAILURES_MAX`). It recognises the forms that tools share: `path:line`, `path(line,column)`, the arrow of a linter, an
indented `line:column` under a path, and the `FAILED` and `FAIL` lines of a test runner. Only files of the tree count,
and the folders `node_modules`, `.venv` and `site-packages` are skipped. When no form matches, the last non-empty line
of the output is the failure, or `The command failed and printed nothing.` when there is no output. The result never
decides a verdict: it only explains a failed exit code.

**The tools and the machine.**

- **A missing tool stops the check before any step runs.** `DoneGate.initialize` finds every program of an applicable
  step that is installed nowhere, and raises `SETicketToolMissing` (usage exit code) with the names. A program that
  cannot start during a step raises the same error.
- **A timeout is a failure.** Each command may take `TIMEOUT_S`, 1800 seconds. A command that takes longer is a failed
  verdict, with its reason in the evidence file.
- **Heavy slots.** When a step is heavy, the gate takes a slot of `HeavySlot` first. There are two slots, the lock files
  `heavy-1.lock` and `heavy-2.lock` in `hscaffold/slot/` below the common Git directory, shared by every run of the
  repository. A waiting gate polls every 2 seconds, and the slot is released in `close`, or when the holder dies.
- **A check started by a check never waits on its parent.** The gate gives each command the variable
  `HSCAFFOLD_HEAVY_SLOT`, naming the held slot, so a heavy check that a heavy command starts takes nothing and waits
  for nothing. Without a held slot, the variable is absent and the child takes its own.
- **The end-to-end lock.** `EndToEndLock` is the one lock of the repository, `end-to-end.lock` beside the slots, that
  lets a single end-to-end step run at a time. It is taken only around a step named `e2e`, and always after a heavy
  slot, so two holders can never wait on each other. It is released when the step ends, or when the holder dies
  ([REQ-T06-08](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md),
  [BR-F5-09](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md)).

**Not done yet.** The fix rounds come in T5.09 and T5.24. The command `hscaffold ticket check` is not built. `PythonPack.checks` returns nothing yet, which is why
the selection falls back on the toolchain's commands, and its own checks are held by T5.28.

### Writing the verdict of the done check

[`VerdictFile`](verdict/verdict.py) writes the one verdict of a done check to `verdict.json`, beside the ticket's `state.json` in the common Git directory
([REQ-T06-12](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md)).
[`VerdictRecordBuilder`](verdict/record/record.py) builds the record from the report, one check per verdict, in order.
The file is written as UTF-8 JSON through a temporary file and a rename. `page(offset, size_items)` reads it back in
pages of whole checks, so a long verdict never has to be read at once. The blockers of the failing checks are routed
through `VerdictFile.blockers()`, which [`FixRouter`](../../engine/orchestrator/fix/router/router.py) can send to the
owners of their files. The review fix round routes its blocking findings by the present owner rule, and judges only the claims of its
blocked fixers, as the waves do; see [Blocker claims of a run](#blocker-claims-of-a-run).

```mermaid
flowchart LR
    R[Report of the done check] --> B[VerdictRecordBuilder]
    B --> F[verdict.json in the run folder]
    F --> P[VerdictFile.page, whole checks]
    F --> X[Blockers of the failing checks, for FixRouter]
```

### Reusing a passed verdict

A done check that runs again on code it has already passed does not run its checks twice, and the push run reuses the
passing verdict of the ticket's own tree even when the base branch has moved on
([REQ-T06-32](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md),
[D67](../../../../docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md)). Two fingerprints, the
file list and two commits are compared with the record of the last run, which [`VerdictFile`](verdict/verdict.py) keeps beside the
ticket's state, in the common Git directory that every checkout of the repository shares.

- **The own files.** [`CodeFingerprint`](verdict/fingerprint/fingerprint.py) hashes the code files of the ticket, which
  are its own files outside the ticket's folder: each file's relative POSIX path, its size and its exact bytes, in sorted
  order. The record must hold the same digest and the same file list
  ([BR-F5-07](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)).
- **The checks' own code.** [`SuiteFingerprint`](verdict/fingerprint/suite/suite.py) hashes the code of the checks
  themselves: the version of the engine, the commands of each language pack, and the configuration files the checks are
  configured by, found directly in the root or in a folder of the pack. A change to a check therefore runs the whole
  suite, even when no byte of the ticket's code changed.
- **The starting commit.** The record names the commit the clean tree started at. When it is the same commit, the base
  has not moved and the verdict can be reused.
- **The moved base.** When `origin/<development branch>` has moved on since, the verdict is reused only by the push run,
  and only when the project's CI runs the whole suite on the merge before it merges. [`MergePipeline`](push/pipeline/pipeline.py)
  reads the CI files of the host's tree and tells whether they run the test command of every selected pack that has one.
  Each pack's command may sit in any job of any CI file. A selection with no test step counts as covered, once a CI file
  exists. The reuse is refused, and every check runs again, when the CI cannot be shown to run the suite: plain Git, a
  host whose pipeline files cannot be read, no reader for the host, no CI file, an unreadable or unparsable CI file, or a
  selected test command that no job runs. That is the fallback of
  [D47](../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): when in
  doubt, run the suite.

What still runs on a reuse. The documents are always checked again by
[`DocumentLinkCheck`](done/check/link/link.py), because a document can change while the code does not. On the push run
the merge verdict is checked again onto the moved base, and the convention checks of each pack are selected by
[`ConventionSelection`](done/check/convention/convention.py) and run on the merged tree, through the gate. The other
checks of the record are kept as they are. On any other run with a reuse, no step runs.

What runs the whole suite again. Every check runs when the reuse is refused: the last run failed, one byte of the own
files or the file list changed, the checks' own code changed, the starting commit moved and the CI cannot be shown to
run the suite, or the own files conflict (then there is no digest at all). A record that cannot be read is refused too,
with a warning.

How the files name the reuse. The new `verdict.json` takes the ID of the run that wrote it as `run`. Its `code`,
`files`, `base-commit` and `suite` stay those of the reused run, and `reuse` names where the checks came from: `run`,
the run whose checks were kept, and `merge-commit`, the commit of the base the merge was checked onto. The
`PROGRESS.md` event then reads `Done check: verdict reused, ...`, followed by the reused run and the merge commit, and
the report says that the verdict was reused, so the person sees which verdict they are reading.

```mermaid
flowchart TD
    S[Done check starts] --> T[DoneTree: clean tree, own files merged]
    T --> D[CodeFingerprint and SuiteFingerprint of the checks' code]
    D --> R{Last record passed, same digests, files, suite and starting commit?}
    R -- no --> N[Merge verdict and each pack's steps, then the record is written]
    R -- yes, same commit --> K[Reuse: the record's checks, no step runs]
    R -- yes, base moved, push run --> P{MergePipeline: the CI runs the whole suite?}
    R -- yes, base moved, other run --> N
    P -- yes --> Q[Reuse: merge again, then the convention steps]
    P -- no --> N
    K --> L[DocumentLinkCheck: the documents, always]
    Q --> L
    N --> L
    L --> V[verdict.json: run, reuse with run and merge-commit]
```

### Retrying a worker, its fixer and its final state

A worker whose hand-off is refused, or that fails, is run once more (see [Running a ticket](#running-a-ticket)). A
fixer blocked only by its own files hands off as done, since no other task has to fix them
([`worker.py`](run/worker/worker.py)). A task that ends again without its result after its retry is final: the wave
does not retry it further ([`wave.py`](run/wave/wave.py)). The worker keeps its worktree when it saved no hand-off
([`WorktreeKeep`](../../engine/orchestrator/worktree/keep/keep.py)); a hand-off that integration later refuses loses its worktree.

### Resolving a group of tickets

A group is the list of references that `hscaffold ticket run` receives. `TicketGroup` turns it into the tickets to run,
in three steps:

1. **Name the tickets.** Each reference is matched against the roadmap rows read by `Roadmap.rows()`: a ticket ID names
   itself, an epic names the rows whose epic starts with it, a phase names the rows of its phase, and an issue
   reference such as `#12` names the roadmap ID that its record of the board holds, read by `TicketGroup.issue`, in
   [`group/group.py`](group/group.py). A malformed reference or one that names no ticket raises
   `SETicketGroupReferenceUnknown`, and an empty list raises `SETicketGroupEmpty`.
2. **Order them.** Each ticket is placed after its prerequisites inside the group. Among those that are ready, the lowest
   phase and number go first. A cycle is logged as a warning and the remaining tickets are kept in their order.
3. **Leave out the done ones.** `TicketGroup.resolve` reads the done tickets from `DoneTickets` and removes them from the
   list. The removed IDs are kept in `left_out` and printed by the run.

A group that is one ticket ID is not resolved this way: `TicketGroupRun` runs that ticket through `TicketRun` directly,
after the start rule has judged it, so that a run already started resumes
([`group/run/run.py`](group/run/run.py)).

### Starting a group of tickets

`TicketGroupRun` loops until every ticket is started, left out or held. Each pass judges the pending tickets once, in
group order, with `StartRule.judge`. The ready ones are then narrowed in three steps: the tickets of a phase wait for
its pilot tickets, the largest set that can run together is chosen, and the team's cap holds the rest. The chosen
tickets start, and the pass waits for the first run to end before it judges again.

```mermaid
flowchart TD
    resolve[Resolve the group] --> pass[Judge each pending ticket once]
    pass --> ready{Ready tickets?}
    ready -->|none| more
    ready -->|some| pilots{Pilots of the phase still to run?}
    pilots -->|yes| wait_pilots[Hold the other tickets of the phase behind the pilots]
    pilots -->|no| largest[Choose the largest set that can run together]
    wait_pilots --> largest
    largest --> cap{Team cap reached?}
    cap -->|yes| capped[Hold the tickets that only the cap leaves out]
    cap -->|no| start[Start the chosen tickets in the checkout or in worktrees]
    capped --> start
    start --> more{Runs going?}
    more -->|yes| wait[Wait for the first run to end, then record it]
    wait --> pass
    more -->|no, only the machine limit holds| poll[Sleep for the poll interval]
    poll --> pass
    more -->|no| report[Print the held tickets and end]
```

The run ends with success when no run stopped. A held ticket is reported with its reasons and does not fail the run.
A run that raised or did not end with success is recorded as stopped and fails the run. Closing the group cancels every
run still going ([`group/run/run.py`](group/run/run.py)).

### Choosing the largest set and the pilots

Two tickets conflict when one of their paths overlaps the other's, as `StartRule.conflicts` pairs them. Among the ready
tickets, `TicketStartChoice.largest` finds the largest set with no conflict between its members. The search is exact:
a group holds a few dozen tickets at most, so a branch and bound over bitmasks is fast enough
([`group/choice/choice.py`](group/choice/choice.py)). When two sets have the same size, the one that comes first wins.
`TicketStartChoice.order` therefore puts first the ticket with the most work after it, counting every ticket that needs it
through its dependents.

The pilot tickets of a phase are chosen by `TicketPilots` ([`group/pilot/pilot.py`](group/pilot/pilot.py)). The kind of an
area is its first folder, such as `frontend`, and a single file has none. A kind is new when no ticket of an earlier phase
has it. For each new kind, one ticket of the phase that writes it is a pilot, and it starts before the others of its
phase. The other tickets of the phase wait until the pilots are merged, so that a new kind is rehearsed once before it
runs in parallel. `ticket run --no-pilots` turns this off, and `TicketGroupRun` then starts the largest set of ready tickets that can run
together, within the team's cap, without waiting for the pilots.

The team's cap is the `tickets` section of `harness.yaml`. `TicketGroupRun` counts the runs already going against it, and
a ready ticket that only the cap leaves out is held with the reason `The team's cap of {cap} tickets at once is reached.`
([`group/run/run.py`](group/run/run.py)).

### Locking areas, checking checkouts and gating phases

The paths of a ticket are its plan files and its areas. `StartArea.paths` reads the areas from the backticked paths of
the roadmap row ([`start/rule/area/area.py`](start/rule/area/area.py)). A folder ends with `/` and locks everything below
it, while a file at the repository root, such as `mkdocs.yml`, locks that file only. `StartArea.held` gives the areas that
a ticket holds.

`StartCheckout.missing` lists the merged prerequisites that a checkout lacks ([`start/rule/checkout/checkout.py`](start/rule/checkout/checkout.py)).
It reads the merge commits from the development branch, on the origin when it exists, and a ticket starts only in a
checkout that holds each of them ([BR-F5-16](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md)).

`StartPhaseGate.reason` holds every ticket of the next phase while the phase before it is done but its efficiency report is
missing or not valid ([`start/rule/phase/phase.py`](start/rule/phase/phase.py)). The refusal names the phase and asks for the
report to be written, then checked with `hscaffold rule efficiency check --phase <phase>`, which checks the report and does
not write it. The gate is required by default, and the
configuration can turn it off.

### Judging a ticket with the start rule

`StartRule.judge` gives one ticket a verdict, and it checks in this order
([`start/rule/rule.py`](start/rule/rule.py)):

1. **Done.** A ticket merged on the development branch, or finished, is `DONE` and left out
   ([`start/rule/done/done.py`](start/rule/done/done.py)).
2. **Review.** A ticket whose every task is integrated is `REVIEW` and left out
   ([`start/rule/record/record.py`](start/rule/record/record.py)).
3. **Plan.** A ticket without an approved plan is held.
4. **Own run.** A ticket whose run started before, and is not running in this process, is held until it is resumed.
5. **Prerequisites.** Each prerequisite that is not done holds the ticket.
6. **Unmerged prerequisites.** A finished prerequisite that is not merged, and shares a mergeable file with the ticket,
   holds it.
7. **Files.** The files of the ticket are paired with those of each open ticket that holds files
   ([`start/rule/mergeable/set.py`](start/rule/mergeable/set.py)). A pair that is not mergeable on both sides holds the
   ticket. A ticket that shares only mergeable files is ready in a worktree, on its own branch.
8. **Machine limit.** A machine over its limits holds the ticket.
9. **Assignee.** [`StartAssignee`](start/rule/assignee/assignee.py) holds a ticket that the person starting does not
   hold after the claim of [Claiming a ticket](#claiming-a-ticket). Its reason is the one of `REASON`, and the
   condition is off, and never holds, when the project has no team section.

10. **Team.** With a team section, [`StartTeam`](start/rule/team/team.py) holds a ticket whose files overlap the open
    tickets and pull requests of other people, or whose prerequisite another person has not finished. It is described in
    [The start rule across the team](#the-start-rule-across-the-team). The open pull requests of the host are awaited
    directly, with no thread.

Otherwise the ticket is `READY`, in the main checkout or in a worktree. Two paths overlap when they are equal, or when one
is a folder (ending with `/`) that holds the other. The mergeable files come from the language packs and `app.yaml`.
A merge of a mergeable file is written by `MergeableMerge`: a generated file takes the development branch's text, and a
list keeps the lines that both sides added
([`group/merge/merge.py`](group/merge/merge.py)).

The assignee reason is one that `--force` never skips: `StartRule.unforceable` gives the reasons of a verdict that are
those of the assignee condition, in order, and an empty list when the rule has no assignee condition. A ticket held
only by other reasons can still be forced, but a ticket of someone else cannot be started by forcing the rule
([BR-F5-08](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md),
[BR-F5-11](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md)).

### Recording the queue of the start rule

[`StartQueueLog`](start/rule/queue/queue.py) keeps the queue of the approved tickets as events of each ticket's
`PROGRESS.md`. `StartRule.record_refusal` passes a held verdict to it, with whether the plan is approved, and
`StartQueueLog.record_refusal` writes each reason not recorded yet as an event. A ticket that is not held, or whose
plan is not approved, records nothing. `StartRule.record_start` stamps the event of the first build run, and a second
call changes nothing. The group run ([Starting a group of tickets](#starting-a-group-of-tickets)) calls
`record_refusal` for the held verdicts of each pass and `record_start` for each ticket it starts, so that the
efficiency report can read how long an approved ticket waited for its first build run
([REQ-T06-33](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md),
[BR-F5-08](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)). The verdicts of
the start rule are unchanged.

### The start rule across the team

The start rule of one clone sees only that clone. With a `team` section in `harness.yaml`, `StartTeam`
([`start/rule/team/team.py`](start/rule/team/team.py)) extends it to every person's open work, so that two people do not
start on the same folder and meet at merge ([BR-F9-04](../../../../docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md),
[UC-F9-04](../../../../docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md),
[FL-F9-01](../../../../docs/specs/02-functional/f09-team-collaboration/flows/fl-f9-01-two-people-work-the-same-phase.md)).
Without a team section the condition is off and never holds a ticket.

It reads three shared places, and nothing else:

- **The board.** `ProjectToolAdapter.list_items` gives the open items and their claimants. An item that is done or closed
  is no holder.
- **The records.** Each open item of another person carries a comment, written by `StartPublication`, that names the
  areas and plan files of its ticket. The last record of the ticket is the paths it holds.
- **The open pull requests.** `GitHostAdapter.list_pull_requests` gives the open ones. `PullRequestChanges` reads the
  files each one changes with Git, in the person's own clone: it fetches the two branches as remote-tracking references
  and diffs them against the base. No local branch and no file of the clone changes.

The package has three classes:

| Class | Does |
| --- | --- |
| `StartTeam` | Reads the holders, judges the lines of refusal and publishes the record of the started ticket |
| `PullRequestChanges` | Gives the changed files of one open pull request, or `None` when Git cannot read them |
| `StartPublication` | Writes the record comment (its marker, its heading and one line per path) and reads the last one back |

Each holder is a label and a list of paths. A ticket of another person is held when one of its paths is the same as one of
the ticket's own paths, or when one is a folder of the other, as in the file lock of the rule. The same mergeable-file
exemption as [Judging a ticket with the start rule](#judging-a-ticket-with-the-start-rule) applies, so a mergeable file
is no overlap ([D52](../../../../docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md)).

```mermaid
flowchart TD
    start[Start a ticket] --> team{Team section?}
    team -->|no| skip[No team condition]
    team -->|yes| board{Board reachable?}
    board -->|no| refuse1[Refused: the project-management tool cannot be reached]
    board -->|yes| records[Read each other person's record comment]
    records --> unread{Record readable?}
    unread -->|no| refuse2[Refused: the record of the ticket cannot be read]
    unread -->|yes| prs[Read the open pull requests of the others]
    prs --> host{Git host reachable?}
    host -->|no| refuse3[Refused: the Git host cannot be reached]
    host -->|yes| files[Read the changed files in the own clone]
    files --> diff{Files readable?}
    diff -->|no| refuse4[Refused: the changed files of the pull request cannot be read]
    diff -->|yes| overlap{Overlap with the paths of this ticket?}
    overlap -->|yes| held[Held, naming the person, the ticket or the pull request]
    overlap -->|no| publish[Publish the paths of this ticket on its item]
    publish --> ok{Published?}
    ok -->|no| refuse5[Refused: the record cannot be published]
    ok -->|yes| ready[Ready]
```

What it refuses, and how each line names its source:

- **Another person's ticket that holds a shared path.** The line is `{ticket} of {person}`, the ticket and the person's
  display name. A prerequisite not done is named the same way.
- **An open pull request that holds a shared path.** The line is `open pull request #{number}`. A pull request of the
  person starting, or of one of their tickets, is no holder.
- **The mergeable files left out.** A path that is mergeable on both sides is no holder, so it never appears in a line.
- **A place that cannot be reached.** The board or the Git host that does not answer refuses the start, with a line
  naming the place (`project-management tool` or `Git host`). A host that lists no pull requests at all is read as none.
- **A file that cannot be read.** The changed files of a pull request that Git cannot read, or a record that a comment
  cannot be read from, refuse the start. Nothing is allowed by guess.
- **A record that cannot be published.** When the start is allowed, the areas and plan files of the ticket are written
  on its item, so that the others can read them. If the write fails, the start is refused with a line that names the
  ticket.

A publication that finds the same record already on the item writes nothing. Without a project-management tool, nothing is
published and the start reads only the pull requests the Git host shows. The note that `StartRule.notes` holds says so:
other people's local work is not visible to such a project. No line prints that note yet, since `group/run/run.py` never
reads `rule.notes`.

`StartRule.force` is the rule's entry for a forced start, and `ticket run --force` passes it to `TicketGroupRun`. Each
reason it skips is logged in the `PROGRESS.md` of the ticket as one forced event, so the start stays traceable. A forced start still names the people it overlaps: `StartTeam.forced` comments on the
item of each other ticket it overlaps, with the reasons. The record of the forced ticket is published as for any start,
and **a record that cannot be published still refuses the start**. The assignee reason stays unforceable, as in
[Judging a ticket with the start rule](#judging-a-ticket-with-the-start-rule).

### Reviewing a ticket

`TicketReview` ([`review/review.py`](review/review.py)) is the last step of `TicketRun`. It reviews the own files of the
ticket against its page and the specifications, and does not stop until no blocking finding is left
([UC-F5-06](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md),
[BR-F5-06](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md)).
Its steps are:

1. **The lenses.** [`ReviewLensChoice`](review/choice/choice.py) reads the review step of the project's workflow pack
   and gives its lenses (specifications, tests, security, performance, readability). The `default` pack has no review
   lens of its own: its lens list is the specifications lens alone, which is today's single review
   ([REQ-T06-17](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md),
   [D47](../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
2. **The mode.** When the saved review record holds blocking findings, the review is a confirm-only review of those
   findings. Otherwise it is a full review of the whole diff.
3. **The panel.** [`ReviewPanel`](review/panel/panel.py) runs one read-only reviewer per lens, all at once, with at
   most `orchestrator.max-agents` running together. A full review gives every lens the whole list of findings, and a
   confirm review gives each lens only its own blocking findings, so a lens with no open finding does not run. Each
   reviewer is a [`ReviewAgent`](review/agent/agent.py): [`ReviewAgent.for_lens`](review/agent/agent.py) makes the
   sibling reviewer of another lens, sharing the root and the agent call. The reviewer fills the template of the mode,
   with a `ReviewPlaceholders` model, from [`conf/templates/ticket/review/`](../../conf/README.md), and asks the reviewer agent for a structured answer.
   For now every lens gets that same template. The prompt and the answer are never logged.
4. **The merge.** The panel merges the findings of all the lenses into one list. The engine sets each finding's lens
   itself, to the lens of the reviewer that gave it, so a finding never names its lens on its own word. The review
   asks for changes when any merged finding is blocking.
5. **The diff.** [`ReviewDiff`](review/diff/diff.py) gives the diff against `HEAD` of the own files, with each new
   untracked file in full, and a fingerprint of it, so that the record shows which diff the review saw.
6. **The fix rounds.** While blocking findings are left and fewer than `FIX_ROUNDS_MAX` (2) rounds are done,
   [`ReviewFixRound`](review/fix/fix.py) sends each blocking finding to the owner of its file, as a `TaskFindings` model, on the tool of its fixer's kind,
   integrates the fixes, runs the done check and reviews again in confirm-only mode. A confirm round runs only the
   lenses that still have open blocking findings.
7. **The stop.** When blocking findings are still left, the record is written and the review raises
   `SETicketReviewBlocked`: the run stops, and the next review confirms only those findings. A lens with no valid
   verdict raises `SETicketReviewNoVerdict`, which stops the review without approving it.
8. **The approval.** Otherwise [`ReviewRecordFile`](review/record/record.py) writes the record,
   [`ReviewNoteFile`](review/note/note.py) writes the review note, and the follow-ups go to `PROGRESS.md`
   ([`TicketProgressFile`](progress/progress.py), its follow-ups). The approval event is written.

Findings are blocking or follow-up, whatever their lens. Only blocking ones are fixed, and follow-ups never hold the
merge ([TKT-12](../../../../docs/harness/rules/tkt-12.md)). A reviewer that gives no verdict, or a fix that fails,
raises its own error from the `review/exception/` family.

```mermaid
flowchart TD
    S[Review starts] --> L[ReviewLensChoice: the lenses of the pack]
    L --> M{Blocking findings saved?}
    M -- no --> F[Full review: every lens, the whole list]
    M -- yes --> C[Confirm review: each lens with its open findings]
    F --> P[ReviewPanel: one reviewer per lens, at most max-agents at once]
    C --> P
    P --> G[Merge the findings, each set to its lens]
    G --> B{Blocking findings left?}
    B -- no --> A[Approved: record, note and follow-ups written]
    B -- yes --> R{Fix rounds below 2?}
    R -- yes --> X[Fix round by the owners of the files] --> C
    R -- no --> T[Stop: record written, SETicketReviewBlocked]
```

The reviewers' approval comes first. The person's code review still comes after it, as
[BR-F5-07](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)
says, and the push waits for it. The lenses of the pack are set per agent kind on their tier
([BR-F5-10](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)).

When the review is approved, `TicketRun` calls [`PushApprovalGate`](push/approval/gate.py) to await the review. The
gate writes `**Push:** 🟡 Awaiting code review` on the push line of `PLAN.md`
([`TicketPlanFile`](plan/document/document.py), its push line), and prints the next step. The run ends there: nothing
is committed or pushed.

### Confirming a review on the diff since the last one

A confirm-only review reads only what changed since the review before it, not the whole diff again.
[`ReviewDiff.snapshot`](review/diff/diff.py) writes the Git tree of `HEAD` with the own files as they are now. It stages
them in a temporary index in the Git directory, removed whatever happens, so the real index, the working tree, `HEAD`
and the refs never change, and nothing is committed. [`ReviewDiff.since`](review/diff/diff.py) then diffs the saved
tree against that snapshot. The snapshot is taken before the diff is read, so a change made in between is read by the
next confirm review and never missed. When Git no longer knows the saved tree, the whole diff is read instead.

[`TicketReview`](review/review.py) keeps the tree of its last review in the review record (`ReviewRecord.tree`). A
re-run after a stop, and each fix round, is a confirm-only review: it asks each lens only about its open blocking
findings, over the diff since that tree. The first review of a ticket is a full review of the whole diff against
`HEAD`, with [`ReviewDiff.text`](review/diff/diff.py). The record holds the blocking and follow-up findings, so the
confirm review knows what to check, and its event says how many blocking findings it confirms.

```mermaid
flowchart TD
    A[Review asks: snapshot of the own files now] --> B{Confirm review?}
    B -- no --> F[ReviewDiff.text: whole diff against HEAD]
    B -- yes --> G{Git still knows the saved tree?}
    G -- no --> F
    G -- yes --> S[ReviewDiff.since: diff from the saved tree]
    F --> R[Reviewers of the open lenses]
    S --> R
    R --> K[The snapshot's tree is kept for the next confirm review]
```

### Explaining a ticket

Once its review approves, [`TicketExplanation`](explanation/explanation.py) writes two documents for the person:
`EXPLAIN.md`, which says how the ticket works file by file, and `IMPLEMENTATION.md`, which says why it is built this way,
each choice against its alternatives ([TKT-14](../../../../docs/harness/rules/tkt-14.md)). The explainer agent gets the
prompt of [`templates/ticket/explanation/explain.md`](../../conf/README.md), filled with the ticket's files, its review and
the diff of its own files. That diff is an untrusted block, so the explainer reads it as data.

The documents are written only once every link of both resolves. [`DocumentLinkCheck`](done/check/link/link.py) finds the
broken ones, and the next attempt is given them as a list, one line each, up to `ATTEMPTS_MAX` (2) attempts. When no
attempt gives a valid answer, or the links still fail after the last one, nothing is written and the run stops with the
error of the explanation family. The prompt, the answer and the documents are never logged.

Then [`TicketRun`](run/run.py) checks the ticket again. Its done check runs once the documents exist, so the documents
are checked with the rest, and it reuses the verdict of the last passing run while the code is unchanged, as
[described above](#reusing-a-passed-verdict). Only a passing check lets the run write the push line that awaits the code
review. A failing one stops the run with `SETicketRunDoneFailed`, which names the next step.

```mermaid
flowchart TD
    A[Review approved] --> B[TicketExplanation: the explainer answers the prompt]
    B --> C{Every link of both documents resolves?}
    C -- no, attempts left --> B
    C -- no, none left --> X[Error of the explanation family: nothing written]
    C -- yes --> D[EXPLAIN.md and IMPLEMENTATION.md written]
    D --> E[DoneCheck again: verdict reused while the code is unchanged]
    E --> F{Passed?}
    F -- yes --> G[PushApprovalGate: awaiting the code review]
    F -- no --> H[SETicketRunDoneFailed: the run stops]
```

### Approving the push

The person reviews the uncommitted code, then writes `**Push:** 🟢 Approved` under the plan line
([UC-F5-07](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md),
[BR-F5-07](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)).
`PushApprovalGate.check` is a coroutine that reads that line and decides:

- **No push line:** nothing to gate, the check returns `False`.
- **Awaiting, tasks left:** the check waits and returns `False`.
- **Awaiting, every task integrated:** the check raises `SETicketPushAwaiting` and names the line to write.
- **Approved, written by an agent:** the approval is refused (`SETicketPushRefused`), recorded in `PROGRESS.md`, and no
  agent may write it ([REQ-T08-04](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).
- **Approved, written before every task is integrated:** the approval is void, the line goes back to awaiting, and the
  check returns `False`.
- **Approved and complete:** the approval event is recorded once, and the check returns `True`.

The gate never writes the approval line itself, and nothing here commits, stages or pushes. With a team, the approval
event names the person who gave it, through the same [approval by name](#approving-by-name) as a plan, with the role
that approves a push; the event is written only once the record is written.

```mermaid
flowchart TD
    P[Push line: awaiting code review] --> H{Person writes Approved}
    H -- tasks left --> W[Wait: returns False]
    H -- all integrated, not yet approved --> E[SETicketPushAwaiting]
    H -- written by an agent --> X[SETicketPushRefused]
    H -- written before every task is integrated --> V[Voided back to awaiting]
    H -- approved and complete --> O[Approval recorded: returns True]
```


### Reading the diff of a ticket

Before the person approves the push, `hscaffold ticket diff <ID>` prints the diff of the ticket's own files, to review
the code ([UC-F5-07](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md)).
`TicketDiff.show` prints what `TicketDiff.text` gives: the tracked changes against `HEAD` of the own files that
`DoneCheck` lists for the ticket, then each new untracked own file in full, or the `NO_CHANGE` line of `ReviewDiff`
when there is none. The text comes from `ReviewDiff`, the diff that the review reads too.

`TicketDiff` never stages, commits or changes the tree, and never logs the content of the diff. It refuses an invalid
ID, a ticket with no plan, or a plan that cannot be read.

### Finishing a ticket

Once the push is approved and complete, the finish of a ticket makes its one commit, pushes its branch and opens its
pull request ([UC-F5-08](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md)).
`TicketFinish` runs it, and `hscaffold ticket run <ID>` runs it through `TicketGroupRun`, after the run of the tasks
has ended with the push approved. The steps are:

1. **The gate again.** `initialize` passes `PushApprovalGate.check` with `complete=True`, reads the ticket's own files
   from `DoneCheck`, and refuses a work branch that is a long-lived branch of the host.
2. **The done check.** When no commit of the ticket exists yet, and `FinishSelection` finds a changed own file,
   `DoneCheck.check` runs on the ticket's own files. A failed check raises `SETicketFinishCheckFailed` and nothing is
   committed. This check runs before the finish lock is taken, and it is not run again once the commit exists.
3. **The finish lock.** `_take_lock` waits for the lock of the repository, so that two finishes of one checkout never
   push at once. Everything from here runs under it.
4. **The one commit** ([BR-F5-05](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md)).
   `FinishSelection` keeps the changed files the ticket owns and reports the others, which stay out of the commit.
   `FinishRebuild` then builds the commit on the development branch in a temporary worktree: it merges each mergeable
   file with the development text, writes each generated file again, and refuses a file that no rule merges
   ([D52](../../../../docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md)).
   An existing commit of the ticket is reused instead.
5. **The push.** `FinishPublish.push` pushes the branch through the Git host adapter: the flow awaits the host adapter's `push_branch` coroutine directly, with no thread, and the HTTP client sends through `HttpExchange`, with the retries of `AdapterCallGuard`. A failed push is retried once,
   after a fetch of `origin`, and a second failure stops the finish.
6. **The pull request.** `FinishPublish.open_pull_request` finds or opens the pull request from the branch to the
   development branch, with the ticket's `TICKET.md` as its description. It puts the label of `git.automerge-label`
   on it when that is set, and turns automerge on
   ([I-T03-01](../../../../docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md),
   [Git host](../../../../docs/technical/interfaces/git-host.md)).
7. **The record.** The commit, the push and the pull request are written as events in `PROGRESS.md`, each once.

On plain Git, where the host opens no pull request
([REQ-T03-05](../../../../docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md)),
the branch is pushed and the finish says so: no pull request is opened, and the event reads that the host opens none.

Running the finish again does nothing twice: an existing commit of the ticket is reused, and an event already in
`PROGRESS.md` is not added again. Nothing here merges a pull request: agents never take that action
([REQ-T08-04](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)),
and the pull request is merged by the host once its checks pass.

```mermaid
flowchart TD
    A[Push approved and complete] --> B[TicketFinish.initialize: gate again, own files, host, mergeable files]
    B --> C{Work branch long-lived?}
    C -- yes --> D[Refuse: SETicketFinishBranchRefused]
    C -- no --> E{Commit of the ticket exists?}
    E -- yes --> L[Take the finish lock]
    E -- no --> Q{Own file changed?}
    Q -- no --> L
    Q -- yes --> R[DoneCheck of the own files]
    R -- fails --> S[Refuse: SETicketFinishCheckFailed]
    R -- passes --> L
    L --> M{Commit of the ticket exists now?}
    M -- yes --> G[Reuse it]
    M -- no --> F[FinishSelection, then FinishRebuild: merge, regenerate, one commit]
    F --> G
    G --> H[Push the branch]
    H -- fails --> I[Fetch origin, push once more]
    I -- fails --> J[Refuse: SETicketFinishPushFailed]
    H -- ok --> K{Git host opens pull requests?}
    I -- ok --> K
    K -- yes --> L[Open or find the pull request, label it, enable automerge]
    K -- no --> M[Record: pushed, no pull request]
    L --> N[Record the pull request in PROGRESS.md]
    M --> O[Remove the temporary worktree]
    N --> O
```

### Fixing up a finished ticket

A person can commit a fix on the open pull request of a finished ticket with `hscaffold ticket fixup <ID> <PATHS>...
--subject <text> [--dry-run]` ([UC-F5-13](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-13-fix-a-finished-ticket-on-its-open-pull-request.md)).
`TicketFixup` runs it, through `TicketFixupFactory`. It adds one commit of exactly the named paths to the ticket's branch,
and never rewrites what was pushed ([BR-F5-05](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md)).
It refuses an agent (`PushApprovalGate.AGENT_VARIABLE` is set), a blank subject and an empty list of paths. The steps are:

1. **The checkout and the branch.** `FixupCheckout.locate` finds the ticket's own worktree when Git lists it on
   `feature/<ID>`, else the main checkout. A long-lived branch of the host is refused (`SETicketFinishBranchRefused`).
2. **The state of the ticket.** `FixupCheckout.verify` fetches `origin`, then refuses a branch that was never pushed,
   that is merged into the development branch, or whose remote holds commits the local one lacks
   (`SETicketFixupNotFinished`, `SETicketFixupRemoteMoved`). The pull request must be open; when the host cannot answer,
   a warning is printed and the fix-up goes on.
3. **The paths.** `FixupCommit.changed` lists the named paths that differ from the tip of the branch. A path with no
   change is refused (`SETicketFixupPathUnchanged`), and so is a path that another open ticket holds
   (`SETicketFixupPathHeld`).
4. **The done check.** Unless a fix-up commit is already kept or pushed, `TicketFixup._check` runs `DoneCheck.check` on the
   ticket's own files and the named paths. A failed check raises `SETicketFixupCheckFailed`, and nothing is committed.
5. **The finish lock.** The commit and the push run under the finish lock, awaited with `FileLock.wait`. A dry run stops before it.
6. **The merge of the development branch.** When the branch does not merge cleanly with the development branch,
   `FixupCommit.merge_development` merges it in with a merge commit. A conflict that no mergeable rule resolves is
   refused (`SETicketFixupConflict`), and the person merges by hand.
7. **The one commit.** `FixupCommit.commit` makes one commit of exactly the named paths, with the bytes of the checkout,
   on the tip of the branch. Its message is `<ID>: <subject>`.
8. **The push.** `FixupCheckout.unmoved` checks again, just before the push, that the remote branch did not move since
   the fetch (`SETicketFixupRemoteMoved`). `FinishPublish.push` then pushes the branch. A commit kept by a failed push is
   pushed again without a second check.
9. **The record.** `TicketFixup` writes the event `Fix-up: <subject>, pushed <head>` in `PROGRESS.md`, once, and prints
   the commit, the branch and the pull request.

Running it again does nothing twice: a fix-up that is already pushed is reported, and nothing is pushed. `close` removes
the temporary worktree of the commit and releases the finish lock. Nothing here merges a pull request.

```mermaid
flowchart TD
    A[Refuse an agent, a blank subject or no path] --> B[FixupCheckout.locate: own worktree or main checkout]
    B --> C{Long-lived branch?}
    C -- yes --> D[Refuse: SETicketFinishBranchRefused]
    C -- no --> E[Fetch origin, check pushed, not merged, not moved, pull request open]
    E -- not finished or moved --> F[Refuse: SETicketFixupNotFinished or SETicketFixupRemoteMoved]
    E -- finished --> G{Kept fix-up commit?}
    G -- yes --> L[Take the finish lock]
    G -- no --> H{Named paths changed?}
    H -- no --> I{Fix-up already pushed?}
    I -- yes --> J[Print that nothing is pushed]
    I -- no --> K[Refuse: SETicketFixupPathUnchanged]
    H -- yes --> M{Path held by another ticket?}
    M -- yes --> N[Refuse: SETicketFixupPathHeld]
    M -- no --> O[Done check of the own files and the paths]
    O -- fails --> P[Refuse: SETicketFixupCheckFailed]
    O -- passes --> Q{Dry run?}
    Q -- yes --> R[Print what would be committed]
    Q -- no --> L
    L --> S{Branch conflicts with development?}
    S -- yes --> T[Merge development in, mergeable rules only]
    S -- no --> U[One commit of the named paths]
    T --> U
    U --> V{Remote moved since fetch?}
    V -- yes --> W[Refuse: SETicketFixupRemoteMoved]
    V -- no --> X[Push the branch]
    X --> Y[Record in PROGRESS.md, print the pull request]
```

### Icons of the ticket documents

The documents the module writes (`TICKET.md`, `PLAN.md` and `PROGRESS.md`) take every icon from the one list of the
document module, [`DocumentIcons`](../document/icon/icon.py), so one icon has one meaning in every document of the
engine ([REQ-T07-09](../../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md),
[D53](../../../../docs/specs/06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md)).
No template and no Python file holds an icon of its own:

1. **Titles and sections.** [`TicketPlanFile`](plan/document/document.py) gives the title, the waves, the graph and the
   tasks section their entries, and each task heading its own. [`TicketOpening`](opening/opening.py) fills the template
   of `TICKET.md` through the same list, and [`TicketProgressFile`](progress/progress.py) gives the title and the
   assumptions and events sections theirs.
2. **The two status lines.** `PLAN.md` opens with `**Plan:**` followed by a state, and the icon comes before its word.
   [`TicketPlanFile.awaiting_line()`](plan/document/document.py) gives the line of a plan the person has not approved,
   and `approved_line()` the line of an approved one, each with the icon of its state. The text of both lines is exact:
   `approve` writes `approved_line()`, and `approved()` is true only when the first line is exactly that line, so the
   icon is part of the check.
3. **Documents written before.** A document written before the icons, or by hand without them, is still read. Every
   heading is found by its words through `DocumentHeading`, never by its icon, so a `PROGRESS.md` without icons is
   extended as it is, and the ticket checks pass on it as they did (D47). Only the sections the module edits are
   changed; any other text of the file is kept.

### Asking the agents

Every agent the ticket module asks for a structured answer through [`TicketAgent.ask`](agent/agent.py) runs the
engine's one-shot agent call (D59, [REQ-T06-20](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md)).
The module never starts a tool itself. The ticket-writer, the planner, the reviewers and the explainer are asked this
way, each with its own answer model (`TicketDraft`, `PlanAnswer`, `ReviewAnswer` and `ExplanationAnswer`). The
integrator is the exception: [`TicketIntegration`](run/integration/integration.py) calls the one-shot call directly, with
the shipped catalogue, and runs the `editing` kind in the main checkout. Steps 3 and 4 apply to the calls made through
`TicketAgent.ask`:

1. **The prompt.** `BriefRenderer` fills the template of the call, and neutralises the untrusted values before they reach
   it ([REQ-T08-09](../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md)).
2. **The kind, its tier and its tools.** The kind of the agent, such as `REVIEWER` or `INTEGRATOR`, is one entry of the
   agent-kind catalogue of `app.yaml`. Its tier, its tools and its time limit come from that entry, never from the
   module, so one kind has one place to change (REQ-T06-21,
   [`AgentRouting`](../../engine/orchestrator/routing/routing.py) for the tool of the kind).
3. **Read-only for the ticket module.** For the calls made through `TicketAgent.ask`,
   [`TicketRequestBuilder`](agent/request/request.py) gives every kind the module asks the read-only tools, so an editing kind never changes a file in a ticket call (D47). Its catalogue is the shipped
   one with each editing kind made read-only, and `app.yaml` is left unchanged.
4. **A throwaway worktree.** Each call made through `TicketAgent.ask` runs in a throwaway worktree, which is removed when the call ends
   ([REQ-T06-23](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md)).
5. **The journal.** Each call takes a throttle slot, writes one line to the call journal and records its cost
   ([REQ-T06-22](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)).
   The `journal`, `throttle` and `credit` given to `TicketAgent` are those of every call, or the defaults of the call
   when they are not given.
6. **The answer.** The answer is validated against its model. A refused answer raises `SETicketAgentAnswerInvalid`,
   with the field that refused it, and the prompt and the answer are never logged.

```mermaid
sequenceDiagram
    participant M as Ticket flow
    participant T as TicketAgent
    participant R as TicketRequestBuilder
    participant O as OneShotAgentFactory
    participant J as Call journal
    M->>T: ask(config, kind, ticket, template, values, answer)
    T->>T: BriefRenderer fills the template
    T->>O: create the call, routed, read-only, with journal and throttle
    O->>R: Read-only catalogue: tier, tools and time limit of the kind
    O->>J: Take a slot, write the call line, record the cost
    O-->>T: Validated answer
    T-->>M: AnswerT, or SETicketAgentAnswerInvalid
```

The reviewer has no retry loop of its own: [`ReviewAgent`](review/agent/agent.py) makes one request per lens, and
the one-shot call's own attempts are the only ones, as UC-F5-06 leaves the fix rounds to the review
([`ReviewFixRound`](review/fix/fix.py)). The integrator runs in the main checkout through
[`TicketIntegration`](run/integration/integration.py), with `IntegratorAnswer` as its answer model. It applies the
hand-offs and never commits: BR-F5-04 keeps the commit to the finish of the ticket. Its call is not made through
`TicketAgent.ask`, so it is not read-only and it does not use the throwaway worktree of step 4.

### Timing the agent calls

Every call of a task's agent is one row of the `## Timings` section of the ticket's `PROGRESS.md`. The worker builds the
call from the time it started and ended, truncated to the second, and the tokens the agent reported. It calls
[`TicketTimings`](timing/timing.py), which:

1. **Reads the rows.** `calls()` reads each row of the table of calls back into an `AgentCall`, and a row that does not
   hold seven cells, or whose cells are not of the written forms, raises `SETicketTimingUnreadable`.
2. **Refuses a second record.** `record(call)` returns `False` and writes nothing when a row already holds the call's
   id, so a worker that runs again never writes a call twice.
3. **Writes the section.** The rows are sorted by start time, then by id. Each agent then has one line of totals: its
   number of calls, the sum of the whole seconds of its durations, and the sum of its tokens per model. `TicketTimings.totals`
   gives one `AgentTotal` per agent, with these three values. A total is `not known` as
   soon as one of its calls has unknown tokens, because a sum with a missing term is not a sum.
4. **Keeps the rest.** The other lines of `PROGRESS.md` are kept as they are, and the section is created when it is
   absent.

A cell of tokens is `not known` when the tool reports none, and `0` when the call used none. Nothing is estimated
([REQ-T06-07](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md)).

### Recording the steps of the agent calls

The `## Steps` section of `PROGRESS.md` sits beside the `## Timings` section, which it leaves unchanged. Its table has
one row per agent call, with the call id, the task, the agent kind, the provider, the model, the reasoning level and the
turns. [`TicketSteps`](timing/step/step.py) writes it, and `TaskWorker` calls it right after `TicketTimings`:

1. **The turn limit.** Before the agent runs, `TaskWorker` asks `AgentRunRequestBuilder.turn_limit` for the tier of its
   agent kind. The limit is read from the provider's catalogue for the model of that tier, and it is `None` when the
   catalogue cannot be read, so the run then has no limit of its own.
2. **The step of the call.** `TicketSteps.step(call, request, adapter, turns)` takes the call id, the task and the agent
   from the call, the reasoning level from the request, and the provider and the model from the adapter's catalogue.
   Each value that cannot be read is `None`, which is written `not known`.
3. **The row.** `record(step)` returns `False` and writes nothing when a row already holds the call's id. Otherwise it
   creates `PROGRESS.md` if it is absent, rewrites the section with the rows read back and the new one, and keeps every
   other line of the file.
4. **Reading back.** `steps()` reads each row into an `AgentStep`. A row that does not hold seven cells, or whose turns
   are not a whole number, raises `SETicketTimingUnreadable`.

```mermaid
sequenceDiagram
    participant W as TaskWorker
    participant B as AgentRunRequestBuilder
    participant S as TicketSteps
    participant F as PROGRESS.md
    W->>B: turn_limit(adapter, tier)
    B-->>W: limit or None
    W->>W: run the agent, build AgentCall
    W->>S: record(step(call, request, adapter, None))
    S->>F: write ## Steps, other lines kept
```

### Watching a run and timing the review

`TicketStatus` ([`status.py`](progress/status/status.py)) is the flow of `ticket status`. Once, it prints the report of
every run that has a journal. With `--watch`, it prints the report again until the run really ends
([REQ-T06-29](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md)).
With `--stopped` and `--run`, it records a stop the person has already made by hand, with its `--reason`: it writes a
STOP event in the journal of the run and an event in the `PROGRESS.md` of the ticket. It ends no process. `record_stop`
and `sources` are coroutines that await Git. Each agent is shown in its own state, as
[REQ-T06-13](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md)
requires.

`TicketRun` writes two events in the journal of a run: `LAUNCH`, when the run starts, with the process that runs it, and
`END`, when it finishes. These are journal events, never events of `PROGRESS.md`. `TicketProgressFile.moments` reads back
the times of the events of a `PROGRESS.md` whose text starts with a given prefix; `TicketReviewTimer` is its only caller,
to find the review's start and end.

`TicketReviewTimer` ([`review.py`](timing/review/review.py)) times the person's code review of a ticket. `ticket review
<ID> --start` writes the start of the review, and `ticket review <ID> --end` writes its end, both as events in the Events
section of `PROGRESS.md`. Exactly one of `--start` and `--end` is accepted, and the review time is the time between them
([UC-F5-07](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md)).

The meters that `TicketRun` and `TicketStatus` build by default read the volume of the folder that holds the ticket's
worktrees (`WorktreeFolder.path`), where they used to read the system's temporary folder. While the free inodes or the free space of that volume are
below 10 percent, the gate holds new agents, so that a run does not fill the disk, and the report warns of it
([REQ-T06-08](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md)).

### Ending a phase and drawing its code graphs

The end of a phase is run by [`PhaseEnd`](phase/end/end.py), which refuses a phase that has a ticket not done
(`SETicketPhaseNotDone`). Then [`PhaseGraphDrawing`](phase/drawing/drawing.py), built by
[`PhaseGraphDrawingFactory`](phase/drawing/factory/factory.py), draws the code graphs once for the whole repository,
as D57 asks:

1. **The folders.** The folders of every `README.md` of the repository are listed with `git ls-files`.
2. **The clean tree.** The drawing works in a detached worktree beside the main checkout, so the checkout is never
   moved.
3. **The drawing.** Each folder's graph is drawn with the draw command, `graphify update <folder> --force` by default.
4. **The commit.** [`CodeGraphPath`](phase/graph/graph.py) keeps only the paths with a `.graphify` folder in the status of
   the worktree. They are committed, and only them, on the branch `feature/code-graphs-<phase>`. Nothing is pushed.
5. **The report.** When the graphs changed, one line names the branch and the commit, or one line says they are up to
   date. Then [`EfficiencyReportWriting`](../rule/efficiency/writing/writing.py) writes the efficiency report of the
   phase ([UC-F7-06](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md)).

```mermaid
flowchart LR
    T[Each TaskWorker] -->|one AgentCall| P[PROGRESS.md timings]
    T -->|one AgentStep, turn limit from the catalogue| S[PROGRESS.md steps]
    E[PhaseEnd] -->|every ticket done?| D[PhaseGraphDrawing]
    D -->|graphify per README folder| W[Clean tree beside the checkout]
    W -->|only .graphify paths| B[Branch feature/code-graphs-phase]
    D --> R[Efficiency report of the phase]
    I[TicketIntegration] -. refuses a hand-off with a .graphify path .-> X[Event in PROGRESS.md]
```

### Drawing the parallel plan

The schedule of the roadmap is the package `schedule/`, run by [`RoadmapGantt`](schedule/gantt/gantt.py) for
`hscaffold board gantt`. It reads the roadmap and the merge history, works out which tickets can run together, and writes
two outputs: the plan page and the interactive chart. Each step has its own class:

1. **The graph file.** [`TicketGraphFile`](schedule/graph/graph.py) reads `phases/gantt/ticket-graph.json`, the prerequisites
   of each ticket, its size and the calibrated hours, and writes the calibration into it when asked.
2. **The merge history.** [`MergeHistory`](schedule/history/history.py) lists the tickets merged on the development branch,
   and the day of the last one, read from Git. The tickets already merged are done and take no time.
3. **The areas.** [`TicketAreas`](schedule/area/area.py) reads the paths each ticket changes, so that two tickets touching
   the same area are not put on parallel lanes.
4. **The working days.** [`WorkingDays`](schedule/day/day.py) counts Monday to Friday only, from the day the schedule starts.
5. **The lanes.** [`LaneSchedule`](schedule/lane/lane.py) simulates the tickets on parallel lanes, with one person
   reviewing them, and gives the start and merge hour of each.
6. **The plan builder.** [`ParallelPlanBuilder`](schedule/plan/plan.py) runs the lanes for each scenario and builds the
   plan the page and the chart draw.
7. **The calibration.** [`SizeCalibrator`](schedule/calibration/calibration.py) works out the agent hours of each size from
   the time measured on the merged tickets of a phase. A size with at least the calibration minimum of measured tickets
   (`board-gantt.calibration-min-tickets`) takes their median; a size with fewer takes its estimate times the phase's
   ratio. Only a phase with no measured merged ticket is refused.
8. **The pilots.** [`PilotFinder`](schedule/pilot/pilot.py) picks one pilot ticket per kind of new area of a phase, to run
   first.
9. **The page and the chart.** [`PlanPage`](schedule/page/page.py) keeps the text between the markers of the plan page, and
   [`GanttChart`](schedule/chart/chart.py) draws the chart from the template.

The flow `RoadmapGantt` reads its inputs first, and builds every output before it writes one file, so a refused input
writes nothing. Each output is compared without regard to its line ends, and a second run that finds both outputs up to
date writes nothing. The shared errors of the package are in [`schedule/exception/`](schedule/exception/ticket_schedule_errors.py),
under `SETicketScheduleError`.

The package's folders:

```text
schedule/
├── area/          # TicketAreas: the paths each ticket changes
├── calibration/   # SizeCalibrator: the agent hours of each size, from the measured time
├── chart/         # GanttChart: the interactive chart, from its template
├── day/           # WorkingDays: Monday to Friday
├── exception/     # SETicketScheduleError and its family
├── gantt/         # RoadmapGantt: the flow of hscaffold board gantt
├── graph/         # TicketGraphFile: ticket-graph.json, read and written
├── history/       # MergeHistory: the tickets merged on the development branch
├── lane/          # LaneSchedule: the simulation on parallel lanes
├── page/          # PlanPage: the plan page and its generated text
├── pilot/         # PilotFinder: the pilot tickets of a phase
└── plan/          # ParallelPlanBuilder: the parallel plan of the roadmap
```

### The moments the ticket flow sends

`TicketMomentNotifier` tells the person the moments of the ticket flow that need them, through the sinks of
`orchestrator.notify`. The flow calls it at four moments:

| Moment | Event | When | Told once per |
| --- | --- | --- | --- |
| The plan waits for approval | `plan-to-approve` | The planner has written `PLAN.md` and stops for the person | Task graph of the plan (its digest) |
| The code waits for review | `code-to-review` | A run has finished the code and writes `**Push:** 🟡 Awaiting code review` | Run |
| The run failed | `run-failed` | A run ends in failure | Run |
| The run stopped | `run-stopped` | A run that passed its gates is stopped before it ends | Run |

A run that a gate refuses, such as an unapproved plan, a missing tool or a push still awaiting its review, sends
nothing.

The notifier reads `harness.yaml` of the project root. With no `orchestrator.notify`, nothing is started, written or
sent (D47): it returns before any work. Each moment is built into a notification by `NotificationBuilder`, which names the
project, the ticket, the pull request and the address to open, then handed to `Notifier`. No session or thread of any AI
coding tool is created.

```mermaid
flowchart TD
    Flow["Ticket flow reaches a moment"] --> Settings{"orchestrator.notify set?"}
    Settings -- "no" --> Silent["Nothing started, written or sent"]
    Settings -- "yes" --> Build["NotificationBuilder"]
    Build --> Notifier["Notifier.send"]
    Notifier --> Sinks["Command and webhook sinks"]
```

### Timing the heavy gates and recording the start queue

The done check times each of its steps, and the start rule keeps the queue of each approved ticket. Neither changes a
step, a verdict or an exit code: they only measure and write down what already happened (D47,
[D67](../../../../docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md)). The figures they keep
are the ones the efficiency report reads ([UC-F7-06](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md)),
and the queue is what [BR-F5-08](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)
judges ([REQ-T06-33](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md)).

```mermaid
flowchart TD
    gate["DoneGate.run, one step after the other"] --> step["DoneGate._execute, with the slot wait"]
    slot["HeavySlot.take_within, sets waited_s"] --> gate
    step --> evidence["the evidence file of the step"]
    group["TicketGroupRun, judges each ticket"] --> refusal["StartRule.record_refusal"]
    group --> started["StartRule.record_start"]
    refusal --> queue["StartQueueLog.record_refusal, new reasons only"]
    started --> queue2["StartQueueLog.record_start, stamped now"]
    queue --> progress["PROGRESS.md of the ticket"]
    queue2 --> progress
```

- **The timing of a gate.** [`DoneGate`](done/check/gate/gate.py) runs its steps in order and times each one. The
  wait for a heavy-work slot is measured by [`HeavySlot`](done/check/slot/slot.py): `take` and `take_within` set its
  `waited_s` to the seconds they waited, and `0.0` when they did not wait. The gate counts that wait on the first heavy
  step run and the wait for the end-to-end lock on its own step ([REQ-T06-31](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md)).
  A clock set back gives a duration of zero, and no output is logged: it goes to the evidence file only.
- **The start queue.** [`StartRule`](start/rule/rule.py) has `record_refusal`, which writes each new reason that holds an
  approved ticket, and `record_start`, which writes the start of a build run. Both delegate to
  [`StartQueueLog`](start/rule/queue/queue.py), which keeps them as events in each ticket's `PROGRESS.md`. A refusal is
  recorded only once per reason, because `recorded` reads the reasons already written, and nothing is written for a
  ticket whose plan is not approved.
- **The group run.** [`TicketGroupRun`](group/run/run.py) calls `record_refusal` for each ticket the verdict holds, and
  `record_start` for each ticket it starts, the forced start included. The verdicts are the same as before: the queue
  is a record, and the start rule decides alone.

## ⏳ The await chain

The assignee and the team start rule await the project tool. Their calls to [`ProjectToolAdapter`](../../extension/adapter/pm/tool.py)
are coroutines awaited directly, with no thread, so a wait on the tool never blocks the event loop. The chain is:

```mermaid
flowchart TD
    assignee["TicketAssignee.ensure, a coroutine"] --> read["_read, awaits the item"]
    read --> tool["ProjectToolAdapter.read_item, awaited"]
    assignee --> claim["_claim, awaits assign"]
    claim --> tool
    rule["StartRule.judge, a coroutine"] --> items["ProjectToolAdapter.list_items, awaited"]
    items --> tool
    rule --> kept["_kept, awaits the started record"]
    rule --> behind["_behind, awaits the checkout"]
    group["TicketGroupRun, awaits each start"] --> force["StartRule.force, a coroutine"]
    force --> forced["StartTeam.forced, awaited"]
    forced --> comments["the comments on the overlapped tickets, awaited"]
```

- **The assignee.** [`TicketAssignee`](assignee/assignee.py) reads each ticket's item and claims it when the person is free to. Its
  `ensure` and `require` are coroutines, and so are its helpers that read and claim: they await the project tool directly.
  The two questions asked to the person, `_leave` and `_confirm`, are asked on the event loop, before the claim they
  guard starts. No step runs in a thread. The claim and the page writes (the claims file and the page itself) run on
  the event loop too.
- **The team start rule.** [`StartRule`](start/rule/rule.py) judges a ticket with `judge`, a coroutine. The open items of
  the team come from `ProjectToolAdapter.list_items`, which is awaited, and the team's open pull requests come from the
  Git host, also awaited ([the start rule across the team](#the-start-rule-across-the-team)).
- **The forced start.** `ticket run --force` passes the forced start to the group run. [`StartRule.force`](start/rule/rule.py)
  and [`StartTeam.forced`](start/rule/team/team.py) are coroutines: the group run awaits them directly, with no thread and
  no `asyncio.run`, and `StartTeam.forced` awaits the comments it posts on the overlapped tickets.
- **Retries.** The project tool's calls are retried by the decorators of `core` (`AsyncCallGuard`) where a call is
  guarded: the waits are `asyncio.sleep`, never `time.sleep`
  ([REQ-T01-09](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md)).
- **The rule.** Every class that calls the network is a runnable built by its factory
  ([REQ-T01-10](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md)).
  The retries keep the harness's behaviour as it is today ([D47](../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 🕸️ Code graph

![Code graph of the ticket module](.graphify/graph.svg)

Each node is a class or a function, and its colour is its community. An edge is a call or a use, and a dashed edge is one
that graphify inferred rather than read. The most connected nodes are `TicketPlanFile`, `PlanQuestionReview`, `TicketTestLoad`, `TicketGroupRun`,
`TicketProgressFile`, `TicketWave`, `SETicketError`, `DoneCheck`, `Roadmap` and `TicketGroup`. Redraw the graph with
`python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/ticket`.

## 📁 Structure

```text
ticket/
├── __init__.py                     # The module's package marker
├── flow.py                         # TicketFlow: the root, harness.yaml, the paths and the ID check
├── agent/agent.py                  # TicketAgent: asks one agent for a structured answer
├── agent/request/request.py        # TicketRequestBuilder: every kind the module asks is read-only
├── approval/                       # Approvals by the people named for them (BR-F9-02, BR-F9-03), see Approving by name
│   ├── guard.py                    # ApprovalGuard: refuses an agent, finds the roles, records and covers an approval
│   ├── approver/approver.py        # Approver: the person behind the host account, else the Git user
│   ├── file/file.py                # ApprovalFile: reads and appends docs/tickets/<ID>/approvals.json
│   └── exception/approval_errors.py # SEApprovalError and its family, each refusal of an approval
├── assignee/                       # Claiming a ticket for the verified person (BR-F5-11), see Claiming a ticket
│   ├── assignee.py                 # TicketAssignee: checks every ticket, leaves others', asks once, claims the rest
│   ├── page/page.py                # TicketAssigneePage: the assignee line of TICKET.md, read and written
│   └── exception/ticket_assignee_errors.py # SETicketAssigneeError and its family, each refusal of a claim
├── exception/
│   ├── __init__.py                 # Re-exports the exceptions
│   └── ticket_errors.py            # SETicketError and its family, each with its exit code
├── opening/                        # Opening a ticket (UC-F5-01)
│   ├── opening.py                  # TicketOpening: renders and writes TICKET.md, and writes PROGRESS.md
│   ├── check/check.py              # TicketCheck: the problems of a TICKET.md, the specification IDs and their pages
│   └── roadmap/roadmap.py          # Roadmap: the ticket rows of the phase pages and their prerequisites
├── pack/                           # The workflow pack of a ticket (UC-F5-12), see Choosing a workflow pack
│   ├── proposal/proposal.py        # WorkflowPackProposal: the pack that the size of a ticket proposes
│   ├── selection/selection.py      # TicketPackSelection: the named, proposed or kept pack, and the recorded one
│   └── exception/ticket_pack_errors.py # SETicketPackError and its family, each refusal of a pack
├── plan/                           # Planning a ticket (UC-F5-02) and approving it (UC-F5-03)
│   ├── planning.py                 # TicketPlanning: asks the planner, arranges, writes PLAN.md, shows the view
│   ├── approval/gate.py            # PlanApprovalGate: the approval check that run meets first
│   ├── arrangement/arrangement.py  # PlanArrangement: waves and the shared-file dependencies
│   ├── document/document.py        # TicketPlanFile: reads, writes, renders and prints PLAN.md
│   ├── fact/fact.py                # PlannerFacts: the planner's facts file, and the tickets that hold the same files
│   ├── importer/importer.py        # PlanImporters: the importers of the names a plan changes, and the plan check (REQ-T06-35)
│   ├── wait/wait.py                # PlanWaitCheck: warns about a brief that waits for a ticket already done
│   └── question/                   # The questions a plan raises (BR-F5-14)
│       ├── detection/detection.py  # PlanQuestionDetection: finds the questions, from the patterns of app.yaml
│       ├── review/review.py        # PlanQuestionReview: shows the questions, asks them and applies what is confirmed
│       ├── task/task.py            # PlanTaskPrompt: asks the fields of a task the person adds
│       └── view/view.py            # PlanQuestionView: prints a question with its options, or one warning line
├── group/                          # Groups of tickets (UC-F5-09), see Resolving a group of tickets
│   ├── group.py                    # TicketGroup: names the tickets of the references, orders them, leaves out the done
│   ├── approval/approval.py        # TicketGroupApproval: approves the awaiting plans of a group, once the person confirms
│   ├── choice/choice.py            # TicketStartChoice: the largest set of tickets with no conflict, by branch and bound (BR-F5-17)
│   ├── pilot/pilot.py              # TicketPilots: the pilot ticket of each new kind of area that a phase opens
│   ├── checkout/checkout.py        # TicketCheckout: the worktree of one ticket, beside the checkout, on its own branch
│   ├── exception/ticket_group_errors.py # SETicketGroupError and its family, each with its exit code
│   ├── merge/merge.py              # MergeableMerge: merges a mergeable file, the development text and the ticket's
│   ├── planning/planning.py        # TicketGroupPlanning: plans every ticket of a group that has no plan
│   └── run/
│       ├── run.py                  # TicketGroupRun: starts each ticket as the start rule allows, until none is pending
│       └── factory/factory.py      # TicketGroupRunFactory: builds the run of a group
├── push/                           # The push approval gate (BR-F5-07) and the diff of the push (UC-F5-07)
│   ├── approval/
│   │   ├── gate.py                 # PushApprovalGate: the person's approval of the push, and the awaiting line
│   │   └── exception/ticket_push_errors.py # SETicketPushError and its family, each with its exit code
│   ├── diff/diff.py                # TicketDiff: the diff of the own files, printed before the push is approved
│   └── pipeline/pipeline.py        # MergePipeline: tells whether the project's CI runs the whole suite on the merge
├── finish/                         # Finishing a ticket (UC-F5-08), see Finishing a ticket
│   ├── finish.py                   # TicketFinish: the gate, the done check, the one commit, the push and the pull request
│   ├── exception/ticket_finish_errors.py # SETicketFinishError and its family, each with its exit code
│   ├── factory/factory.py          # TicketFinishFactory: builds the finish of one ticket
│   ├── publish/publish.py          # FinishPublish: pushes the branch, retries once after a fetch, opens the pull request
│   ├── rebuild/rebuild.py          # FinishRebuild: the one commit, built on the development branch in a temporary worktree
│   ├── selection/selection.py      # FinishSelection: the changed files the ticket owns, and the foreign ones
│   └── fixup/                      # Fixing up a finished ticket (UC-F5-13), see Fixing up a finished ticket
│       ├── fixup.py                # TicketFixup: the checks, the done check, the finish lock, the one commit and the push
│       ├── checkout/checkout.py    # FixupCheckout: the checkout and the branch, the state of the pull request and the remote
│       ├── commit/commit.py        # FixupCommit: the one commit on the branch, the merge of the development branch
│       ├── exception/ticket_fixup_errors.py # SETicketFixupError and its family, each with its exit code
│       └── factory/factory.py      # TicketFixupFactory: builds the fix-up of one finished ticket
├── review/                         # The review of the code (UC-F5-06), see Reviewing a ticket
│   ├── review.py                   # TicketReview: the mode, the fix rounds, the stop and the approval
│   ├── agent/agent.py              # ReviewAgent: fills the review template of the mode and asks the reviewer
│   ├── choice/choice.py            # ReviewLensChoice: the review lenses of the pack, the specifications lens alone by default
│   ├── panel/panel.py              # ReviewPanel: one reviewer per lens at once, the merged findings, each set to its lens
│   ├── diff/diff.py                # ReviewDiff: the diff of the own files and its fingerprint
│   ├── fix/fix.py                  # ReviewFixRound: sends the blocking findings to their owners and integrates them
│   ├── note/note.py                # ReviewNoteFile: writes the review note of an approved review
│   ├── record/record.py            # ReviewRecordFile: reads and writes the record of the last review
│   └── exception/ticket_review_errors.py # SETicketReviewError and its family, each with its exit code
├── start/rule/                     # The start rule (BR-F5-08), see Judging a ticket with the start rule
│   ├── rule.py                     # StartRule: judges one ticket, done, in review, held or ready, with its place
│   ├── area/area.py                # StartArea: the areas a ticket locks, read from its roadmap row (BR-F5-08)
│   ├── checkout/checkout.py        # StartCheckout: the merged prerequisites a checkout lacks (BR-F5-16)
│   ├── phase/phase.py              # StartPhaseGate: holds a phase's first ticket until the efficiency report of the phase before
│   ├── assignee/assignee.py        # StartAssignee: holds a ticket the person starting does not hold after the claim
│   ├── done/done.py                # DoneTickets: the one definition of done of the start rule
│   ├── mergeable/set.py            # MergeableFileSet: the files tickets may change at once, from the packs and app.yaml
│   ├── record/record.py            # TicketRunRecord: reads the run journal, whether a run started or is complete
│   └── team/                       # The team condition across every person's open work (BR-F9-04)
│       ├── team.py                 # StartTeam: reads the board, the records and the pull requests, refuses or publishes
│       ├── change/change.py        # PullRequestChanges: the files an open pull request changes, read with Git
│       └── publication/publication.py # StartPublication: writes and reads the record comment of a ticket's paths
├── done/check/                     # The done check of a ticket (UC-F5-05), see Checking a ticket
│   ├── check.py                    # DoneCheck: the flow, from the own files to the report
│   ├── tree/tree.py                # DoneTree: the clean tree beside the checkout, merged onto the development branch
│   ├── convention/convention.py     # ConventionSelection: the convention steps the push run still runs for each pack
│   ├── selection/selection.py      # DoneSelection: the steps of each language pack
│   ├── gate/gate.py                # DoneGate: runs the steps as fixed commands, their exit codes deciding
│   ├── output/output.py            # ToolOutput: the first failures a tool reports
│   ├── evidence/evidence.py        # EvidenceFile: the evidence of each step, secrets masked
│   ├── lock/lock.py                # EndToEndLock: the one lock that lets one end-to-end step run at a time
│   └── slot/slot.py                # HeavySlot: the lock files that bound the heavy checks
├── explanation/                    # The explanation documents of a ticket (TKT-14), see Explaining a ticket
│   ├── explanation.py              # TicketExplanation: asks the explainer, checks the links, writes EXPLAIN.md and IMPLEMENTATION.md
│   └── exception/ticket_explanation_errors.py # SETicketExplanationError and its family, each with its exit code
├── verdict/                        # The verdict file of a done check (REQ-T06-12) and its reuse (REQ-T06-32)
│   ├── verdict.py                  # VerdictFile: writes, reads and pages verdict.json beside state.json
│   ├── exception/verdict_errors.py # SEVerdictError and its family, each with its exit code
│   ├── fingerprint/
│   │   ├── fingerprint.py          # CodeFingerprint: the SHA-256 of the own code files, path, size and bytes
│   │   └── suite/suite.py          # SuiteFingerprint: the SHA-256 of the checks' own code, engine, commands and configuration
│   └── record/record.py            # VerdictRecordBuilder: builds the verdict of a done check's report
├── run/                            # Running a ticket in waves (UC-F5-04)
│   ├── run.py                      # TicketRun: the gate, the journal, the waves and the clean-up
│   ├── exception/ticket_run_errors.py # SETicketRunError and its family, each with its exit code
│   ├── factory/factory.py          # TicketRunFactory: builds the run of one ticket
│   ├── gate/gate.py                # TicketRunGate: the approval, the paths and the tool, before any agent
│   ├── integration/integration.py  # TicketIntegration: applies the hand-offs and resolves conflicts
│   ├── check/check.py               # PackClaimCheck: runs one claim's test target with the test command of the language packs
│   ├── claim/claim.py              # TicketClaims: proves and judges the blocker claims, shared by the waves and the fix round
│   ├── document/document.py        # TicketDocumentGuard: keeps a ticket's own documents from a task its plan does not list
│   ├── load/load.py                # TicketTestLoad: loads the tests a test-writer wrote
│   ├── prompt/
│   │   └── prompt.py               # WorkerPrompt: the prompts of the workers and of the integrator, from conf/templates/ticket/run/
│   ├── wave/wave.py                # TicketWave: the tasks of one wave, in rounds
│   ├── wave/credit/credit.py       # WaveCredit: the credit share of an agent, taken before its slot and given back
│   ├── sandbox/
│   │   ├── sandbox.py              # SandboxPolicyReader: the sandbox policy of an agent run, from harness.yaml and app.yaml
│   │   └── exception/sandbox_errors.py # SESandboxError and its family: the policy and the catalogue cannot be read
│   └── worker/
│       ├── worker.py               # TaskWorker: one task, run by one agent in a worktree of its own
│       └── factory/factory.py      # TaskWorkerFactory: builds the worker of one task
├── phase/                            # Ending a phase, see Ending a phase and drawing its code graphs
│   ├── end/end.py                    # PhaseEnd: refuses an open phase, draws the graphs, then writes the report
│   ├── drawing/
│   │   ├── drawing.py                # PhaseGraphDrawing: draws every README folder's graph, commits only .graphify paths
│   │   └── factory/factory.py        # PhaseGraphDrawingFactory: builds the drawing of one phase
│   ├── exception/ticket_phase_errors.py # SETicketPhaseError and its family, each with its exit code
│   └── graph/graph.py                # CodeGraphPath: tells a code graph path from any other path
├── timing/                           # The timings and steps of agent calls, see Timing the agent calls
│   ├── exception/ticket_timing_errors.py # SETicketTimingError and its family, each with its exit code
│   ├── step/step.py                  # TicketSteps: the steps section of PROGRESS.md, provider, model, reasoning and turns
│   └── timing.py                     # TicketTimings: the timings and tokens section of PROGRESS.md
└── progress/progress.py            # TicketProgressFile: the header, assumptions and events of PROGRESS.md
```

## 🚀 Usage

The module exposes its entry points, each called by a command of the `command/` layer with the project root and the
ticket ID:

```python
await TicketOpening(root).open_ticket("T5.06")  # writes docs/tickets/T5.06/TICKET.md and PROGRESS.md
await TicketPlanning(root).plan("T5.06")  # writes PLAN.md, awaiting approval, and prints its view
await PlanApprovalGate(root, console).check("T5.06")  # passes an approved and current plan, records its approval once
await TicketRunFactory(root, "T5.06").create().execute()  # runs the approved plan wave by wave
await TicketGroup(root).resolve(["E5.2"])  # the tickets of the epic that are not done, prerequisites first
await TicketGroupRunFactory(root, ["E5.2"]).create().execute()  # starts each ticket as the start rule allows
await TicketFinishFactory(root, "T5.06").create().execute()  # one commit, its push and its pull request, once approved
await TicketDiff(root).show("T5.06")  # prints the diff of the own files, before the push is approved
await (
    TicketFixupFactory(root, "T5.06", "Fix the import", ["src/a.py"]).create().execute()
)  # one fix-up commit on its open pull request
```

`hscaffold ticket run <ID>` runs the finish of a ticket through `TicketGroupRun`, so the finish is not called by hand.
`hscaffold ticket run <ID> --force` starts a held ticket on the person's word, and each reason it skips is logged in its
`PROGRESS.md`. `--no-pilots` starts the largest set of ready tickets that can run together, without waiting for the pilot tickets.
`hscaffold ticket fixup <ID> <PATHS>...` is run by the person from their own terminal, with the `--subject` it fixes.
`hscaffold ticket status` prints the report of the runs once, `hscaffold ticket status --watch` follows them, and
`hscaffold ticket status --stopped --run <RUN> --reason <TEXT>` records a stop the person made by hand. `hscaffold ticket review <ID>
--start` and `hscaffold ticket review <ID> --end` time the person's code review of the ticket.

The person approves a plan by writing `**Plan:** 🟢 Approved` on the first line of `PLAN.md`. Then
`await PlanApprovalGate(root, console).check("T5.06")` accepts it, once its view is current, and the run of the ticket
passes the same check first. The person named for the approval runs `hscaffold ticket approve T5.06` from their own
terminal, and `await TicketGroupApproval(root).approve(refs)` is its flow. Both refuse an agent.

### Routing the agent kinds

`TicketRun`, `TicketRunFactory`, `TicketWave` and `ReviewFixRound` each take an optional `routing`
(`Optional[AgentRouting]`, from `engine/orchestrator/routing/`). When it is `None`, every agent of the run runs on the
first tool of `ai-tools`, as before. When `TicketRun` is given none, it builds one from the configuration, and passes it
on to its waves, its integrator and its review. The routing changes no configuration, pack or request
([REQ-T06-16](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md)).

| Class | Parameter | Used for |
| --- | --- | --- |
| `TicketRun` | `routing` | The gate check of each routed tool, the adapter of each task and the integrator and reviewer |
| `TicketRunFactory` | `routing` | Passed to the `TicketRun` it builds |
| `TicketWave` | `routing` | The tool and adapter of each task's worker, by its kind |
| `ReviewFixRound` | `routing` | The adapter of each fixer, by its kind |

### Files each class owns

| Class | Files it reads or writes |
| --- | --- |
| `TicketOpening` | `TICKET.md`, `TICKET.md.rejected`, `TICKET.md.tmp`, `PROGRESS.md` |
| `TicketPlanning` | `PLAN.md` (through `TicketPlanFile`), `PROGRESS.md`, the planner's facts file |
| `TicketPlanFile` | `PLAN.md` |
| `TicketAssignee` | the board item of each claimed ticket (through `ClaimItem`), or its `TICKET.md` assignee line (through `TicketAssigneePage`), and the local claims file (through `ClaimFile`) |
| `TicketAssigneePage` | `TICKET.md`, the assignee line only, read and written |
| `StartAssignee` | nothing: it calls no adapter, it is given the tickets the person holds |
| `PlanQuestionReview` | `PLAN.md` (only when a confirmed answer changes the plan), `PROGRESS.md` (the applied and kept events) |
| `PlanQuestionDetection` | `TICKET.md`, the pages below `docs/`, the Compose files at the root and `app.yaml`, read only |
| `TicketProgressFile` | `PROGRESS.md` |
| `PlanApprovalGate` | `PLAN.md` (only to void an approval), `PROGRESS.md` (the approval and void events), `approvals.json` (through `ApprovalFile`, with a team) |
| `ApprovalGuard` | `approvals.json` (through `ApprovalFile`, appended only), read only otherwise: the team of `harness.yaml` |
| `ApprovalFile` | `docs/tickets/<ID>/approvals.json`, read and appended, never rewritten |
| `Approver` | nothing written: it asks the host for the account, or runs `git config user.email` |
| `TicketGroupApproval` | `PLAN.md` (only to approve), `approvals.json` (through `ApprovalGuard`), `PROGRESS.md` (the approval events) |
| `TicketRun` | `PROGRESS.md` (the events of the run), the run journal, the worktrees of the ticket (removed) |
| `TicketRunGate` | `PLAN.md` and the files the briefs link, read only |
| `TicketWave` | `PROGRESS.md` (the retries, the fixes and the waves), the hand-offs of the ticket (through `HandoffFile`) |
| `TaskWorker` | its worktree, created and removed, its hand-off (`done` or `blocked`), and its agent call in the timings and the steps of `PROGRESS.md` (through `TicketTimings` and `TicketSteps`) |
| `TicketTimings` | `PROGRESS.md` (the `## Timings` section only, every other line kept) |
| `TicketSteps` | `PROGRESS.md` (the `## Steps` section only, every other line kept), created with the file when it is absent |
| `PhaseGraphDrawing` | a detached worktree beside the checkout, removed afterwards, and the branch `feature/code-graphs-<phase>` with the `.graphify` paths only |
| `PhaseEnd` | nothing of its own: it runs `PhaseGraphDrawing`, then the efficiency report of the phase |
| `TicketIntegration` | the hand-offs of the ticket, the patches applied to the main checkout, `PROGRESS.md` (the appended, conflict and code-graph refusal events) |
| `TicketTestLoad` | nothing written: it runs the toolchain commands of the packs in the worktree of a task |
| `Roadmap` | the phase pages of `docs/specs/00-vision/roadmap/phases/` and the ticket graph, read only |
| `TicketCheck` | the pages of `docs/specs/`, read only |
| `TicketFixup` | `PROGRESS.md` (the push event, once), the commit and the branch `feature/<ID>` pushed to `origin`, and the finish lock |
| `FixupCommit` | the temporary worktree beside the main checkout, created and removed, and the commit on the ticket's branch |
| `FixupCheckout` | nothing written: it fetches `origin`, and reads the branch and the pull request |
| `TicketDiff` | nothing written: it reads `PLAN.md` and the diff of the own files |

### Public methods

| Class | Method | What it does |
| --- | --- | --- |
| `TicketFlow` | `ticket_id(text)` | Strips the text and checks it is `T<phase>.<nn>` |
| | `folder(id)`, `relative(path)` | Give `<root>/docs/tickets/<ID>` and a path below the root written with `/` |
| | `harness()` | Loads `harness.yaml`, and refuses a project whose `modules.tickets` is false |
| `TicketAgent` | `adapter_for(config)` | Gives the adapter injected, else the one of the first tool of `ai-tools`, or raises `SETicketToolMissing` |
| | `ask(config, kind, id, template, values)` | Fills the template, runs one agent of that kind through `AgentRunFactory`, limited to the read-only tools of `AgentRunRequestBuilder`, and returns its structured answer. A run may last `TIMEOUT_S`, 1800 seconds. A run that does not end `done`, or has no result, raises `SETicketAgentAnswerInvalid` |
| `WorkflowPackProposal` | `propose(ticket_id)` | Gives the pack that the size of a ticket proposes, or `None` when it has no size or no pack |
| `TicketPackSelection` | `select(ticket_id, config, named, ask)` | Gives the pack to plan a ticket with: the named one, the answered proposal, or the kept one with a warning, or raises `SETicketPackRefused` |
| | `recorded(plan)` | Reads the pack that a plan records, as its run does |
| `TicketOpening` | `open_ticket(id)` | Is `ticket open`: writes `TICKET.md` and `PROGRESS.md`, and returns `SUCCESS` |
| | `render(row, roadmap_link, items, draft)` | Writes the page, its sections in order |
| | `prompt_path()` | Gives the prompt of the ticket-writer |
| `Roadmap` | `ids()` | Lists, sorted, the IDs that have a row in a phase page |
| | `rows()` | Reads every ticket row with its prerequisites, the graph read once, sorted by phase then number. It raises `SETicketRoadmapUnreadable` when a page or the graph cannot be read |
| | `find(id)` | Reads one row with its prerequisites from the ticket graph, or raises `SETicketUnknown`, which suggests at most `NEAREST_MAX` (3) nearest IDs |
| `TicketGroup` | `members(refs)` | Names every ticket the references name, done ones included, in prerequisite order. It raises `SETicketGroupEmpty` or `SETicketGroupReferenceUnknown` |
| | `resolve(refs)` | Gives `members` without the done tickets, which go to `left_out` |
| `TicketGroup` | `is_single(refs)` | Tells whether the references are one ticket ID |
| | `issue(reference)` | Gives the roadmap ID that an issue reference such as `#12` names, from the board file, or `None` |
| `TicketStartChoice` | `order(tickets, rows)` | Orders the tickets so that the one with the most work after it comes first |
| | `largest(...)` | Gives the largest set of tickets with no conflict, the first one found when sizes tie |
| `TicketPilots` | `kind(area)`, `kinds(row)` | Give the kind of an area (its first folder), and the kinds that a ticket writes |
| | `pilots(...)` | Gives the pilot ticket of each new kind that a phase opens |
| `StartArea` | `paths(row)` | Gives the sorted areas of a row, a trailing `/` on a folder |
| | `held(ticket_id)` | Gives the areas that one ticket locks |
| `StartCheckout` | `missing(prerequisites, folder)` | Gives the merged prerequisites that a checkout lacks |
| `StartPhaseGate` | `reason(row, done)` | Gives the refusal of a ticket that waits for the efficiency report of the phase before, or `None` |
| | `previous(ticket_id)`, `tickets(phase, done)` | Give the phase before a ticket's own, and the tickets of a phase |
| | `valid(phase)` | Tells whether the efficiency report of a phase is written and valid |
| `StartRule` | `paths(row)`, `conflicts(rows)` | Give the paths a ticket holds, and the pairs of tickets whose paths overlap |
| `TicketGroupRun` | `initialize()`, `run()`, `close()` | Claims the group, resolves it and builds the start rule, then starts each ticket as the rule allows. `close` cancels the runs still going |
| `StartRule` | `judge(row, group, running)` | Gives the verdict of one ticket: `DONE`, `REVIEW`, `HELD` with its reasons, or `READY` with its place |
| `StartRule` | `unforceable(verdict)` | Gives the reasons of a verdict that `--force` never skips: those of the assignee condition |
| `StartAssignee` | `reason(id)`, `is_reason(reason)` | Gives the reason of a ticket the person starting does not hold, or tells whether a reason is that one |
| | `shared(own, held)` | Pairs the paths that overlap, equal or inside a folder |
| `TicketCheckout` | `create()` | Creates the worktree of one ticket on its own branch, from the development branch |
| `TicketFixupFactory` | `create()` | Builds a new fix-up of one finished ticket, not yet initialised |
| `TicketFixup` | `initialize()`, `run()`, `close()` | Find the checkout and the branch, then check, commit and push the named paths, then remove the temporary worktree and release the finish lock |
| `FixupCheckout` | `locate()`, `verify(checkout)`, `unmoved(checkout)`, `branch()` | Find the checkout that holds the branch, fetch and check the ticket is finished with an open pull request, check again that the remote did not move, and give `feature/<ID>` |
| `FixupCommit` | `changed(paths)`, `kept(subject)`, `pushed(subject)`, `conflicts()`, `merge_development()`, `commit(paths, subject)`, `remove()`, `message(subject)`, `folder()` | Give the named paths that differ from the branch, find a kept or pushed fix-up, merge the development branch when it conflicts, make one commit of the named paths, remove the temporary worktree, and give the commit message and the folder of the worktree |
| `TicketDiff` | `text(id)`, `show(id)` | Give the diff of the own files of a ticket, or print it |
| `TicketCheck` | `problems(text, folder, specs)` | Gives one sentence per problem: a missing section heading, a relative link that leads to no file (links starting `http://`, `https://`, `mailto:` or `#` are left alone). With `specs` on, also a cited item with no page, and the absence of any link to a specification page outside the roadmap |
| | `cited(text)`, `page(item)`, `missing(items)` | Find the item IDs a text cites (`UC`, `FL`, `BR`, `E`, `S`, `REQ`, `I`, `NFR`, `D` and `Q` IDs, a range `X to Y` expanded), the page of an ID, and the IDs with no page. A page is found by the ID that starts its file name, `_templates` left out. An `NFR-` ID is found in the text of the pages of `05-non-functional/` |
| `PlanArrangement` | `waves(tasks)` | Splits the tasks into waves |
| | `arrange(tasks)` | Makes a task that shares a file with an earlier task of its wave depend on it, and returns the tasks and one sentence per move |
| `TicketPlanning` | `plan(id)` | Is `ticket plan`: claims the ticket (`require`), writes `PLAN.md` awaiting approval and prints its view |
| `TicketAssignee` | `active()` | Tells whether the project has a team section, so that tickets are claimed |
| `TicketAssignee` | `ensure(ids)` (coroutine) | Makes the verified person hold the tickets: leaves others', asks once, claims the unassigned, returns the ones held |
| `TicketAssignee` | `require(id)` (coroutine) | Makes the verified person hold one ticket, else raises `SETicketAssigneeHeld` with its holder |
| `TicketAssignee` | `write_line(id)` | Writes the assignee line a claim left to a `TICKET.md` that did not exist yet |
| `TicketPlanFile` | `exists()`, `write(title, tasks)` | Tell whether `PLAN.md` exists, and write it awaiting approval once the graph is accepted |
| | `tasks()`, `waves()` | Read the tasks from the single json block, and split them into waves |
| | `approved()`, `push()` | Say whether the status line is exactly the approved one, and read the push line (`-` when none) |
| | `approve()` | Writes `APPROVED` in place of the status line and changes nothing else. Only the person's confirmation leads to it |
| | `current()`, `digest()` | Say whether the view and the fingerprint are those of the json block now, and fingerprint the graph with SHA-256 over canonical json |
| | `void()` | Writes the awaiting status in place of the approved one and changes nothing else |
| | `render(waves)`, `show(...)` | Render the view, and print it as S-F5-02 draws it |
| `PlannerFacts` | `held(id)` | Gives one `TicketHolding` per other open ticket that lists files: a ticket folder with a readable plan whose push line is not approved, with the files it lists |
| | `holders(id, files)` | Names each other open ticket that holds one of the files, as `T1.02 (<file>, <file>)` |
| | `write(row)` | Writes the facts file of the planner and returns its path |
| `PlanQuestionDetection` | `read_catalog()` | Reads and validates the `plan-questions` section of `app.yaml` |
| | `matches(path, patterns)` | Tells whether a path matches a pattern, matched against `/` and the path in lower case |
| | `requirements(ticket)` | Gives the requirement IDs the page states, outside its left-out sections, in order of first citation |
| | `questions(ticket, tasks)` | Gives one question per uncovered requirement, then at most one data model question, then at most one Compose question |
| `PlanQuestionReview` | `questions()` | Gives the questions the plan raises, without those kept in `PROGRESS.md` |
| | `review(title)` | Shows the questions and asks them when there is a terminal and the plan is not approved, else warns. Returns `True` only when `PLAN.md` was written again |
| `PlanQuestionView` | `display(question)`, `display_warning(question)` | Print a question with its numbered options, or one warning line |
| `PlanTaskPrompt` | `draft(tasks, requirement)` | Asks for the fields of a task to add, and builds it with the next free ID |
| `TicketProgressFile` | `create()` | Writes the header line, unless the file exists |
| | `assumptions()`, `add_assumptions(list)` | Read the assumptions, and add each as one bullet, none twice |
| | `events()`, `add_event(text, moment)` | Read the events oldest first, and add one stamped with its UTC time |
| `PlanApprovalGate` | `check(id)` | Passes an approved and current plan and records its approval once, or refuses it |
| `TicketRunFactory` | `create()` | Builds the run of one ticket, not yet initialised |
| `TicketRun` | `initialize()` | Passes the gate, begins or resumes the journal, and removes the worktrees a killed run left |
| | `run()` | Runs the waves with work left, in order, then prints the closing line |
| | `close()` | Removes the worktrees of the ticket, once the gate has passed |
| `TicketRunGate` | `check(id)` | Passes the approval, the paths and the tool, in that order, and returns the adapter that runs the agents |
| | `missing_paths(id, tasks)` | Lists each path a brief links that is not in the tree and that no task creates. It also leaves out a folder a task builds under, a path relative to a package and the data of a test task's fixtures |
| | `ignored(paths)` | Gives the paths git ignores, which `check` leaves out before it refuses a plan |
| `TicketWave` | `complete(wave)` | Runs the tasks of one wave at once, within the limit, until each is integrated, or raises |
| `TicketIntegration` | `integrate(task_ids)` | Integrates the pending hand-offs in the order given, and returns one `HandoffRefusal` per refused task, with its files |
| `TaskWorker` | `initialize()`, `run()`, `close()` | Create the worktree, run the agent and save its hand-off, then remove the worktree |
| `TaskWorkerFactory` | `create()` | Builds a new worker, not yet initialised |
| `TicketTestLoad` | `check(folder, task)` | Loads the test files of a task per language pack, and returns the problem, empty when they load or are skipped |
| | `problem(pack_id, output, files, interface)` | Judges the output of a failed loading: only the imports the interface names are expected |
| `WorkerPrompt` | `worker(ticket_id, task, instruction)`, `integrator(ticket_id, task, patch, owners)` | Write the prompt of a worker, and the prompt of the integrator |
| `SandboxPolicyReader` | `catalog()` | Gives the hosts of each Git host from the `sandbox` section of `app.yaml`, read once |
| | `hosts(config)` | Lists the hosts of the Git host, of `git.site` and of the package indexes of the packs, sorted |
| | `policy(config)` | Gives the hosts and the `required` flag of a configuration |
| | `read()` | Reads the policy of `harness.yaml`, the default one when the file is missing |
| | `apply(request)` | Gives a copy of the request with the sandbox policy of the project |

### Exceptions and exit codes

Every exception of the module derives from `SETicketError`, which holds the exit code of the error.

| Exception | Exit code | Raised when |
| --- | --- | --- |
| `SETicketIdInvalid` | usage | The ID is not `T<phase>.<nn>` |
| `SETicketConfigRefused` | usage | `harness.yaml` is missing, unreadable, unparsable or invalid |
| `SETicketModuleOff` | usage | `modules.tickets` is false |
| `SETicketAssigneeUnverified` | failure | The account is not the one of an active person (`hscaffold whoami --set <id>`) |
| `SETicketAssigneeHeld` | failure | The ticket is assigned to someone else |
| `SETicketAssigneeUnattended` | failure | A question is needed and nobody can answer (`hscaffold claim take <tickets>`) |
| `SETicketAssigneeDeclined` | failure | The person does not confirm the claim |
| `SETicketAssigneePageMissing` | failure | The page must hold the assignee and has no `TICKET.md` |
| `SETicketToolMissing` | usage | A tool the ticket needs is not installed |
| `SETicketUnknown` | usage | The roadmap has no row for the ticket |
| `SETicketRoadmapUnreadable` | failure | The roadmap cannot be read or parsed |
| `SETicketItemUnknown` | failure | A cited item has no page |
| `SETicketUnspecified` | failure | Nothing in the specifications settles the ticket |
| `SETicketAgentAnswerInvalid` | failure | The ticket-writer's draft is refused |
| `SETicketCheckFailed` | failure | `TICKET.md` fails its check |
| `SETicketPlanInvalid` | failure | The planner's last answer is refused |
| `SETicketPlanMissing` | failure | The ticket has no plan |
| `SETicketPlanNotApproved` | failure | The person has not approved the plan |
| `SETicketPlanStale` | failure | The plan changed after its view, so its approval is void |
| `SETicketPlanApproved` | failure | An approved plan would be replaced |
| `SETicketPlanUnreadable` | failure | `PLAN.md` cannot be read |
| `SETicketRunError` | failure | Base class of the errors of a run, with `FAILURE` as its exit code |
| `SETicketRunConflictUnresolved` | failure | The integrator does not resolve a conflict, ends without a done status or moves HEAD |
| `SETicketRunPathMissing` | failure | A brief links a path that is not in the tree and that no task creates |
| `SETicketRunTaskFailed` | failure | A task fails twice, is blocked too many times, or is blocked by a file no integrated task owns |
| `SETicketTimingUnreadable` | failure | A row of the timings table of `PROGRESS.md` cannot be read back |
| `SETicketPhaseNotDone` | failure | A ticket of the phase is not done, so the phase cannot end |
| `SETicketPhaseGraphFailed` | failure | The code graphs of a phase cannot be drawn |
| `SETicketPhasePublishFailed` | failure | The drawn graphs of a phase cannot be committed on their branch |

The approvals of [`approval/`](approval/exception/approval_errors.py) derive from `SEApprovalError`, which is an `SEError`
and not a `SETicketError`, so the flows report them as their own family:

| Exception | Raised when |
| --- | --- |
| `SEApprovalByAgent` | An agent asks for an approval (`HSCAFFOLD_AGENT` is set) |
| `SEApprovalCredentialMissing` | The host credential is missing or refused, so the account cannot be verified |
| `SEApprovalNotInTeam` | The identity is no active person of the team |
| `SEApprovalNotNamed` | The person holds none of the roles that approve the kind; the message lists the roles and their holders |
| `SEApprovalUnreadable` | `approvals.json` cannot be read |
| `SEApprovalUnwritable` | `approvals.json` cannot be written |

`SETemplateVariableMissing` is not in this family. It is defined in [`template_errors.py`](../../engine/managed/exception/template_errors.py) and raised by `TemplateRenderer.fill` ([`template.py`](../../engine/managed/file/template/template.py)) when a `{{name}}` placeholder has no value. The module meets it through `TicketAgent.ask` and `TicketOpening.render`, which call `fill`.

The exit codes are `ExitCode.USAGE` for a call that cannot be made as written, and `ExitCode.FAILURE` for a call whose
work did not pass. A success returns `ExitCode.SUCCESS`. A run ends with `ExitCode.FAILURE` until every task is
integrated, then with `ExitCode.SUCCESS`, and the errors of a run all carry `ExitCode.FAILURE`.

## ⚙️ Configuration

The module reads `harness.yaml` at the project root. It uses `modules.tickets`, which switches the module on, and
`modules.specs`: when the specification module is off, a ticket links its roadmap row only, and the page records that in
`PROGRESS.md` as an assumption.

The `orchestrator.stall-after-s` key of `harness.yaml` sets how many seconds a run may write nothing to its journal,
while no agent works, before the report calls it stalled. It is a whole number of seconds, and its default is 1200.

The `sandbox` section of `app.yaml` holds the network hosts of each Git host (`git-hosts`, with `github`, `gitlab`,
`bitbucket` and `plain`). The hosts of a run's sandbox come from it, with the host of `git.site` and the package
indexes of the packs ([Sandboxing the agent runs](#sandboxing-the-agent-runs)). `orchestrator.sandbox` in `harness.yaml`
sets whether the sandbox is `required`.

The `plan-questions` section of `app.yaml` holds the patterns the questions of a plan are matched with: `requirements`
(the ID prefixes that count as a requirement), `storage`, `data-model`, `image` and `compose`. Each pattern is an
`fnmatch` pattern matched against `/` followed by the path in lower case, with `/` for every backslash, so `*/models/*`
matches a file below any folder named `models`.

## ✅ Testing

The tests of the module are in `tests/module/ticket/`, mirroring this folder, and the command tests in
`tests/command/ticket/`. The run has its tests in `tests/module/ticket/run/`, one folder per class that needs several
test classes. They run with:

```bash
uv run pytest tests/module/ticket -n 2
```

## 📖 Related documentation

- [F5, tickets](../../../../docs/specs/02-functional/f05-tickets/README.md): the specification of the module.
- [Roadmap](../../../../docs/specs/00-vision/roadmap/README.md): the phases, epics and tickets that the rows come from.
- [Repository layout](../../../../docs/specs/03-technical/repository-layout.md): where the module sits in the package.
- [BR-F5-08, the start rule](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md) and
  [BR-F5-17, the largest set](../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-17-a-group-starts-the-largest-set-of-tickets-that-can-run-together.md):
  the rules of the start of a group.
- [UC-F5-09, plan and run a group](../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md)
  and [UC-F7-06, the efficiency report of a phase](../../../../docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md).
- [D63, the bootstrap harness's improvements become the engine's](../../../../docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).
- [Rule module](../rule/README.md): the sibling module that writes the project's rules.
