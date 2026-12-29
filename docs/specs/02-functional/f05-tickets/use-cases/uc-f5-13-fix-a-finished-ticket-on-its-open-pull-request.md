🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F5-13 Fix a finished ticket on its open pull request

# 📝 UC-F5-13 Fix a finished ticket on its open pull request

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A ticket is finished and its pull request is open, but it went red: a check fails on the host, or the development
branch moved and the pull request no longer merges. A developer fixes it with one command that commits only the files
named, as a second commit of the ticket, after the checks pass, and pushes it to the same pull request.

## 👤 Personas

- [👤 U02 Developer](../../../01-users/personas/u02-developer.md)
- [👤 U01 Team lead](../../../01-users/personas/u01-team-lead.md)

## 🎯 Goal

The ticket's pull request goes green again and merges, with no second pull request, no rewritten history and no file
of another ticket.

## ⚡ Trigger

The person types `hscaffold ticket fixup <ID> --subject "<what it fixes>" <path>...` (Proposed), once the fix is made
in the ticket's checkout, by hand or by a fix round. A run of `hscaffold ticket run <ID>` on a finished ticket whose
pull request is red stops and names that command as the next step.

## ⏰ Frequency

Rare: per finished ticket whose pull request fails on the host after its own checks passed. A few times per phase.

## 🛫 Preconditions

- The ticket is finished: its commit is pushed and its pull request is open to the development branch
  ([UC-F5-08](uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md)).
- The pull request has a failing or cancelled check, or a conflict with the development branch
  ([REQ-T06-29](../../../03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md)).
- The fix is in the ticket's checkout: the main checkout on the shared work branch, or the ticket's own worktree.
- The person is the ticket's verified assignee ([BR-F5-11](../business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md)).

## 🛬 Postconditions

- **Succeeded:** the branch of the pull request holds one more commit, `<ID>: <subject>`, with only the paths named,
  pushed to the same pull request; the event is in `PROGRESS.md`; the host runs its checks again.
- **Failed:** nothing is committed or pushed, and the message names what refused the fix.

## 👣 Main flow

1. The developer types `hscaffold ticket fixup T5.10 --subject "Pin the clock in the timing test" tests/module/ticket/timing/test_timing.py`.
2. The engine finds the ticket's checkout and branch, fetches, and checks that the branch has the ticket's commit, that
   its pull request is open, and that the remote branch has not moved since the fetch.
3. It checks that each path named has a change, and that no other open ticket holds it
   ([BR-F5-08](../business-rules/br-f5-08-the-start-rule.md)).
4. It runs the done check on the ticket's changes with the fix, merged onto the development branch
   ([UC-F5-05](uc-f5-05-verify-a-ticket.md)).
5. It commits only those paths, as `<ID>: <subject>`, under the finish lock, and pushes the branch to the same pull
   request, without rewriting its commits.
6. It records the fix-up in `PROGRESS.md` and prints what it pushed: the old and new head and the pull request.
7. The host runs its checks again, and merges once they pass, as for any pull request
   ([UC-F6-04](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md)).

## 🛤️ Alternative flows

1. At step 1, the person asks an agent for the fix: a fix round of the ticket's flow writes it in the ticket's
   checkout, with its tests, and the person runs the command once they have read it
   ([UC-F5-07](uc-f5-07-review-the-code-and-approve-the-push.md)). The fixes of pull request comments of
   [UC-F6-09](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-09-fix-a-pull-request-s-simple-comments.md)
   reach the pull request the same way.
2. At step 2, the pull request conflicts with the development branch: the development branch is merged into the
   ticket's branch, the README and generated files merged with no agent ([D52](../../../06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md)),
   and that merge commit is pushed with the fix-up commit above it. The branch is never rebuilt nor force-pushed
   (decided by the owner on 2026-12-29, [D60](../../../06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md)).
3. Run again with nothing left to commit, the command pushes nothing and says so
   ([REQ-T01-03](../../../03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).

## 🚨 Error flows

1. At step 2, the ticket has no commit the development branch lacks, the branch was never pushed, or its pull request
   is closed: the command refuses and says the ticket is merged or not finished.
2. At step 2, the remote branch moved since the fetch: the command refuses, and says to fetch and look at what moved.
3. At step 3, a path has no change, or another open ticket holds it: the command refuses and names it.
4. At step 4, the done check fails: nothing is committed, and the failures are routed as in a fix round
   ([REQ-T06-10](../../../03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md)).
5. At step 5, the push fails: the commit is kept locally, and the command run again pushes it.

## 📏 Business rules

- [📏 BR-F5-05](../business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md): a fix-up is its one
  exception, a second commit of only the paths named, on the same pull request.
- [📏 BR-F5-07](../business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md): the person reads the fix and
  runs the command; no agent runs it.
- [📏 BR-F5-08](../business-rules/br-f5-08-the-start-rule.md)
- [📏 BR-F6-01](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)

## 🗃️ Entities

- [🗃️ E-F5-01](../data/e-f5-01-ticket.md)
- [🗃️ E-F5-03](../data/e-f5-03-run-journal.md)
- [🗃️ E-F6-01](../../../02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md)

## 🎛️ Commands and configuration

- `hscaffold ticket fixup <ID> --subject <text> <path>... [--dry-run]` (Proposed).
- `git.development-branch`, `git.automerge-label`.

## 📁 Files written

- One commit on the ticket's branch, with the paths named, and its push.
- `docs/tickets/<ID>/PROGRESS.md`: a `Fix-up` event with the subject and the pushed head.

## 🪛 Adapters involved

The Git host adapter: the pull request, its checks and its state ([I-T03-01](../../../03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)).
The language packs: the checks of the done check ([I-T02-01](../../../03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)).
The project-management adapter keeps the card In review.

## 🤖 AI involvement

An agent may write the fix in the ticket's checkout, through a fix round, and explain the failure. An agent never
commits, pushes or runs the fix-up command: it is a push, the person's action
([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).

## 🖥️ Terminal screens

None: the command prints the checks it ran and what it pushed. The pull request's state is in the progress report
([S-F5-01](../screens/s-f5-01-progress-report.md)).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Person types hscaffold ticket fixup"] --> B["Find the ticket's branch and fetch"]
    B -->|"No own commit, never pushed or pull request closed"| E1["Error: merged or not finished"]
    B -->|"Remote branch moved"| E2["Error: fetch and look"]
    B -->|"Conflicts with the development branch"| R["Merge the development branch in, push the merge and the fix-up"]
    B --> C["Check each path: changed, held by no other ticket"]
    C -->|"No change or held"| E3["Error: name the path"]
    C --> D["Run the done check with the fix"]
    D -->|"Fails"| E4["Nothing committed, failures routed"]
    D --> F["Commit only the paths as ID: subject"]
    F --> G["Push to the same pull request"]
    G -->|"Push fails"| E5["Commit kept, run again to push"]
    G --> H["Record the event, print the new head"]
    R --> H
    H --> I["Host runs its checks again and merges"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Developer
    participant H as hscaffold
    participant E as Engine
    participant L as Language packs
    participant G as Git host adapter
    P->>H: ticket fixup T5.10 --subject ... path
    H->>E: fix up
    E->>G: fetch, read the pull request
    G-->>E: open, head, checks
    E->>E: paths changed, held by no other ticket
    E->>L: checks for the changed paths
    L-->>E: commands
    E->>E: done check on the merged result
    E->>E: commit the paths
    E->>G: push to the same branch
    G-->>E: new head
    E-->>H: old and new head, pull request
    H-->>P: report
```

## ☑️ Acceptance criteria

1. Given a finished ticket whose pull request has a failing check and a fix in one test file, when the command runs,
   then the branch holds one more commit with only that file, its subject `<ID>: <subject>`, pushed to the same pull
   request, and the ticket's first commit is unchanged.
2. Given a path held by another open ticket, when the command runs, then it refuses, names the ticket, and commits
   nothing.
3. Given a fix that fails the done check, when the command runs, then nothing is committed or pushed.
4. Given a ticket already merged, when the command runs, then it refuses and says so.
5. Given the remote branch moved since the fetch, when the command runs, then it refuses before any push.
6. Given the command run twice, when the second run starts, then it pushes nothing.
7. Given a ticket in its own worktree, when the command runs from the main checkout, then it finds and uses the
   ticket's own worktree and branch.
8. Given the same sample on Windows, macOS and Linux, when the command runs, then it gives the same commit.

## 🎚️ Non-functional notes

- The push never rewrites the published commits of the pull request: a conflict with the development branch is
  solved by merging it in (alternative flow 2), never by rebuilding the branch.
- The command takes the finish lock, so that two finishes or fix-ups of one checkout never push at once.
- Its time is that of the done check on the changed parts.

## 📝 Related use cases

Before: [UC-F5-08](uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md). Beside it:
[UC-F6-04](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md),
[UC-F6-08](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-08-babysit-the-open-pull-requests-on-a-schedule.md),
[UC-F6-09](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-09-fix-a-pull-request-s-simple-comments.md).

## ❓ Open questions

None.

---

⬅️ [UC-F5-12 Choose the workflow pack of a ticket](uc-f5-12-choose-the-workflow-pack-of-a-ticket.md) · ⬆️ [Up](README.md)
