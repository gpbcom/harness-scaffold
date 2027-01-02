🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🔍 [F2 Project adoption](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F2-10 Carry the open tickets of another harness over

# 📝 UC-F2-10 Carry the open tickets of another harness over

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

**Built:** ⬜ not yet

## 📑 Summary

A [U01](../../../01-users/personas/u01-team-lead.md) whose project already works tickets with another ticket harness runs `hscaffold adopt --tickets` (Proposed name). The harness may be of the bootstrap harness format, read through its built-in [harness profile](../data/e-f2-04-harness-profile.md), or any other, read through a profile the person confirmed ([BR-F2-10](../business-rules/br-f2-10-an-unknown-harness-or-specification-layout-is-read-only-through-a-profile-the-person-confirmed.md), [D70](../../../06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md)). Every open ticket goes on with the engine from the exact step it had reached: its plan, its approvals, its finished tasks, its progress and its card are kept, and nobody plans, approves or builds anything twice ([BR-F2-09](../business-rules/br-f2-09-moving-onto-the-engine-never-restarts-a-ticket.md)).

## 👤 Personas

[U01](../../../01-users/personas/u01-team-lead.md), [U02](../../../01-users/personas/u02-developer.md), [U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md).

## 🎯 Goal

The developers change harness without noticing it in their tickets.

## ⚡ Trigger

The command `hscaffold adopt --tickets`, run in the same change that installs the engine ([UC-F2-07](uc-f2-07-install-the-harness-on-the-adopted-project.md)). Phase P9: T9.80 for the bootstrap harness format, and T9.86 for any harness through its profile. Used again in P10 (T10.07, T10.03).

## ⏰ Frequency

Once per project, rehearsed as often as wanted with `--dry-run`. Run again, it does nothing for a ticket already carried over ([REQ-T01-03](../../../03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).

## 🛫 Preconditions

- The harness is described by a built-in profile or by a profile of the project the person confirmed ([E-F2-04](../data/e-f2-04-harness-profile.md)). None matches: [UC-F2-11](uc-f2-11-draft-the-profile-of-an-unknown-harness-or-specification-layout.md) drafts one first.
- Each open ticket has its folder, with the documents the profile names.
- No run of the other harness is live. Tickets that are open but not running need no preparation.

## 🛬 Postconditions

- **Succeeded:** `hscaffold ticket status` shows each open ticket in the state it had, and the next command of each is the one its developer would have run before.
- **Failed or refused:** nothing changed, and the other harness still works.

## 👣 Main flow

1. The person runs `hscaffold adopt --tickets`.
2. The engine finds the other harness by the markers of the built-in profiles and of the project's confirmed ones, and reads, through the profile alone, its ticket folders, its run state and each open ticket's state: how a state, a plan approval and a push approval are written, which fields of the plan are the engine's task fields, where the integrated tasks are recorded, how a live run is seen and how a pull request link looks on the project's Git host.
3. It maps each ticket:

   | State with the other harness | What the engine does |
   |---|---|
   | Not planned | Nothing to carry: the ticket and its card stay as they are |
   | Planned, awaiting approval | The plan is kept, still awaiting approval |
   | Approved, not started | The plan and its approval are kept, and the ticket may start |
   | Stopped partway | The integrated tasks are recorded as integrated in the run journal ([E-F5-03](../../f05-tickets/data/e-f5-03-run-journal.md)), and the run resumes at the first wave with work left ([UC-F5-11](../../f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md)) |
   | Awaiting the code review, or push approved | The uncommitted code is not touched, the verdict and the approval are kept, and the engine finishes the ticket ([UC-F5-08](../../f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md)) |
   | Pull request open | Nothing changes: it merges as it is |

4. It checks that each plan means the same before and after: the same tasks, files, dependencies, briefs and acceptance.
5. It finds each ticket's existing card and issue on the board, and links them. It creates none.
6. `hscaffold` shows the preview: one line per open ticket, with its state before, its state after and its next command ([BR-F3-08](../../f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)).
7. The person confirms.
8. The engine backs up the ticket folders and the run state, writes the journals, and adds one event to each `PROGRESS.md`: carried over, with the time and the person.

## 🛤️ Alternative flows

- **A1, from step 1: dry run.** `--dry-run` stops after the preview and exits with `0`. It may run while tickets run.
- **A2, from step 2: a run is live.** The command names the run and its ticket, writes nothing and exits with `1`. The person waits for it, or stops it: it is then a ticket stopped partway.
- **A3, from step 8: the specifications move later.** [UC-F2-09](uc-f2-09-convert-existing-specifications-to-the-engine-s-format.md) rewrites the links in the plans. A link that changes its path and not its target is not a change of the plan, and the approval stays.
- **A4, from step 2: no profile matches.** The command names the markers it looked for and offers a draft ([UC-F2-11](uc-f2-11-draft-the-profile-of-an-unknown-harness-or-specification-layout.md)), or the person names a profile with `--profile <name|file>` (Proposed).

## 🚨 Error flows

- **E1, step 2: a ticket cannot be read with the profile.** It is named with the file, the line and the field of the profile, nothing is written for any ticket, and the exit code is `1`. The profile is checked against every open ticket before anything is written.
- **E2, step 4: a plan would not mean the same.** The ticket and the field are named, nothing is written and the exit code is `1`. An approval is never carried to a plan that changed.
- **E3, step 5: a ticket has no card, or two.** It is listed and the person decides. No card is created or closed.
- **E4, step 8: a write fails.** The backups are restored, and the other harness still works.

## 📏 Business rules

[BR-F2-01](../business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md), [BR-F2-09](../business-rules/br-f2-09-moving-onto-the-engine-never-restarts-a-ticket.md), [BR-F2-10](../business-rules/br-f2-10-an-unknown-harness-or-specification-layout-is-read-only-through-a-profile-the-person-confirmed.md), [BR-F3-08](../../f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [BR-F5-01](../../f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [BR-F5-07](../../f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [BR-F5-08](../../f05-tickets/business-rules/br-f5-08-the-start-rule.md).

## 🗃️ Entities

[E-F2-04](../data/e-f2-04-harness-profile.md), [E-F5-01](../../f05-tickets/data/e-f5-01-ticket.md), [E-F5-02](../../f05-tickets/data/e-f5-02-plan-and-task.md), [E-F5-03](../../f05-tickets/data/e-f5-03-run-journal.md).

## 🎛️ Commands and configuration

- `hscaffold adopt --tickets [--profile <name|file>] [--dry-run] [--yes]` (Proposed).
- `harness.yaml`: `tickets.folder`.

## 📁 Files written

The run journals in the Git directory of the main checkout, one event in the `PROGRESS.md` of each open ticket, and the backups (`.hscaffold/backups/<timestamp>/`). Never the code of a ticket.

## 🪛 Adapters involved

The project-management adapter, to find the existing cards, and the Git host adapter, to find the open pull requests. Both only read.

## 🤖 AI involvement

None in the carry-over: a harness no built-in profile describes is read through a profile an agent drafted and the person confirmed ([UC-F2-11](uc-f2-11-draft-the-profile-of-an-unknown-harness-or-specification-layout.md)), and the carry-over itself runs no agent. An agent never gives or carries an approval ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)): the engine keeps the one a person gave, on a plan it proved unchanged.

## 🖥️ Terminal screens

[S-F3-01](../../f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md) (the preview has the same shape).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run hscaffold adopt with --tickets"] --> P{"A profile matches?"}
    P -->|no| A4["Draft a profile, UC-F2-11, or name one"]
    A4 --> P
    P -->|yes| B{"A run is live?"}
    B -->|yes| A2["Run named, nothing written, exit 1"]
    B -->|no| C["Read the state of each open ticket"]
    C --> D{"Every ticket read through the profile, every plan unchanged?"}
    D -->|no| E1["Ticket named, nothing written, exit 1"]
    D -->|yes| F["Find the existing cards"]
    F --> G["Show the preview, one line per ticket"]
    G -->|"dry run"| A1["Stop, exit 0"]
    G --> H{"Confirmed?"}
    H -->|no| N["Nothing written"]
    H -->|yes| I["Back up, write the journals and one event per ticket"]
    I --> J["Each ticket goes on from its step"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Person
    participant H as hscaffold
    participant E as Adoption module
    participant T as Ticket folders and run state
    participant B as Board
    P->>H: hscaffold adopt --tickets
    H->>E: carry over
    E->>T: read each open ticket
    E->>B: find the existing cards
    E->>E: map the states, compare the plans
    E-->>H: preview
    H-->>P: state before, state after, next command
    P->>H: confirm
    H->>E: apply
    E->>T: back up, write journals and events
    H-->>P: every open ticket, exit 0
```

## ☑️ Acceptance criteria

1. Given one ticket in each state of the table, when the carry-over is confirmed, then each is in the same state and its next command succeeds.
2. Given an approved plan, when it is carried over, then it is still approved by the same person and no new approval is asked for.
3. Given a ticket stopped with 3 tasks of 5 integrated, when it runs again, then only the 2 others run.
4. Given a ticket awaiting its code review, when it is carried over, then `git status` and `git diff` give the same output for its files as before, its ticket folder aside.
5. Given a board, when the carry-over ends, then it has the same number of issues and cards, in the same columns.
6. Given a live run, when the command runs without `--dry-run`, then nothing is written and the run is not disturbed.
7. Given a ticket that cannot be read, when the command ends, then no ticket changed.
8. Given a second run, when it ends, then no file changed.
9. Given a sample harness of a third format, described by a confirmed profile, when it is carried over, then criteria 1 to 8 hold for it, and the engine holds no code of its own for that format.
10. Given the same tickets with the pull request links of GitHub, GitLab and Bitbucket, when they are carried over, then each ticket's open pull request is found.
11. Given a sample of the bootstrap harness format, when it is carried over through its built-in profile, then the result is the one T9.80 gives.

## 🎚️ Non-functional notes

- The time the carry-over takes is part of the pause in new runs, so the report gives it.
- The preview is complete with no network, but for the cards and the pull requests, which are then listed as not checked.

## 📝 Related use cases

[UC-F2-07](uc-f2-07-install-the-harness-on-the-adopted-project.md), [UC-F2-09](uc-f2-09-convert-existing-specifications-to-the-engine-s-format.md), [UC-F2-11](uc-f2-11-draft-the-profile-of-an-unknown-harness-or-specification-layout.md), [UC-F5-03](../../f05-tickets/use-cases/uc-f5-03-approve-a-plan.md), [UC-F5-08](../../f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md), [UC-F5-11](../../f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md).

## ❓ Open questions

None.

---

⬅️ [UC-F2-09 Convert existing specifications to the engine's format](uc-f2-09-convert-existing-specifications-to-the-engine-s-format.md) · ⬆️ [Up](README.md) · ➡️ [UC-F2-11 Draft the profile of an unknown harness or specification layout](uc-f2-11-draft-the-profile-of-an-unknown-harness-or-specification-layout.md)
