🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F5-08 Finish a ticket with one commit and its pull request

# 📝 UC-F5-08 Finish a ticket with one commit and its pull request

**Status:** ✅ specified

**Built:** ⬜ not yet: `git.pull-request.labels`.

## 📑 Summary

After the push is approved, the run makes one commit with only the ticket's own files and opens its pull request through the Git host adapter, labelled for automerge where the host has it.

## 👤 Personas

- [👤 U02 Developer](../../../01-users/personas/u02-developer.md)
- [👤 U01 Team lead](../../../01-users/personas/u01-team-lead.md)

## 🎯 Goal

One commit and one pull request per ticket, containing exactly its files, merged by the host once CI passes.

## ⚡ Trigger

`hscaffold ticket run <ID>` with `**Push:** 🟢 Approved` ([UC-F5-07](../../../02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md)).

## ⏰ Frequency

Once per ticket. A run again on a finished ticket does nothing.

## 🛫 Preconditions

- Every task is integrated and the review approved.
- The Git host adapter has a credential in the keyring or the environment ([REQ-T08-01](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md)).

## 🛬 Postconditions

- Success: one commit holds the ticket's files and its documents, its branch is pushed, and one pull request to the development branch is open.
- Failure: the commit stays local and the next run publishes it instead of refusing for want of changes.

## 👣 Main flow

1. The engine reads the `Push` line and runs the checks again if the ticket's own files or the checks' own code changed since the last pass, and otherwise checks the merge, the documents and the conventions only ([UC-F5-05](../../../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [REQ-T06-32](../../../03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md)).
2. It checks that every file to commit is one of the ticket's own files, those of the tasks and the ticket's folder.
3. It rebuilds the ticket's changes on top of the current main development branch (`origin/develop`), regenerating the generated files and the statuses of the specifications that its merge makes true ([REQ-T06-38](../../../03-technical/t06-orchestrator/requirements/req-t06-38-a-merged-ticket-updates-the-statuses-of-the-specifications.md)), then makes one commit on the work branch with only those files. The message is the ticket ID and title. The result is still one commit, now on a base that includes what was merged meanwhile.
4. It pushes the branch and opens the pull request through the Git host adapter ([I-T03-01](../../../03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)), with the ticket's description and the `automerge` label where the host has it.
5. It writes the pull request's address to `PROGRESS.md`, moves the card when the board is on ([F6](../../../02-functional/f06-board-gitflow-and-release/README.md)), and cleans every worktree and temporary file.
6. It prints the address of the pull request.

## 🛤️ Alternative flows

1. The host is plain Git ([REQ-T03-05](../../../03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md)): the branch is pushed and no pull request is opened. The run says so.
2. The push failed on an earlier run: the commit is on the work branch, so the run pushes it and opens the pull request without a second commit.
3. The host deleted the remote branch after an automatic merge: the push is tried again after a fetch, making the branch again.
4. At step 3, another ticket merged meanwhile also changed a mergeable file: the lines both added are kept and the generated files are written again, with no agent ([D52](../../../06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md)).
5. At step 3, the rebuild meets any other conflict: the `integrator` agent resolves it before the commit, and the checks run again.

## 🚨 Error flows

1. The line says awaiting (step 1): nothing is committed.
2. A file outside the ticket's list is modified in the checkout (step 2): it is not committed, and the run names it.
3. Another running ticket's file is in the list (step 2): the run refuses, since a file has one owner, but a mergeable one held in another worktree ([BR-F5-08](../../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)).
4. The credential is missing or refused (step 4): the commit stays, the error says which variable or keyring entry to set, and no secret is printed.
5. The pull request cannot be opened: the branch stays pushed and the run says how to open it. No agent merges, ever ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).

## 📏 Business rules

- [📏 BR-F5-05](../../../02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md)
- [📏 BR-F5-07](../../../02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)
- [📏 BR-F5-08](../../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)

## 🗃️ Entities

- [🗃️ E-F5-01](../../../02-functional/f05-tickets/data/e-f5-01-ticket.md)
- [🗃️ E-F5-03](../../../02-functional/f05-tickets/data/e-f5-03-run-journal.md)

## 🎛️ Commands and configuration

- `hscaffold ticket run <ID>`.
- `harness.yaml`: `git.host`, `git.development-branch`, `git.pull-request.labels` (default `automerge`), `project-management` for the card.

## 📁 Files written

- One Git commit with the ticket's files.
- `docs/tickets/<ID>/PROGRESS.md`: the pull request address and the commit.

## 🪛 Adapters involved

- Git host adapter ([T3](../../../03-technical/t03-git-host-adapters/README.md)): push, open the pull request, add the label.
- Project-management adapter ([T4](../../../03-technical/t04-project-management-adapters/README.md)): the card of the ticket moves to `In review`.

## 🤖 AI involvement

- The `integrator` agent may resolve a conflict before the commit. It never pushes by hand.
- The commit and the push are made by the engine.

## 🖥️ Terminal screens

None: the command prints the commit and the address of the pull request.

## 🔀 Flowchart

```mermaid
flowchart TD
    A["hscaffold ticket run ID, Push approved"] --> B{"Line says Approved?"}
    B -->|"no"| X1["Error: nothing committed"]
    B -->|"yes"| C{"Code changed since the last pass?"}
    C -->|"yes"| D["Run the checks again"]
    D --> E{"Pass?"}
    E -->|"no"| X2["Stop: back to the fix rounds"]
    E -->|"yes"| F
    C -->|"no"| F["List the files to commit"]
    F --> G{"Only the ticket's own files?"}
    G -->|"no"| X3["Error: foreign file named, not committed"]
    G -->|"yes"| R["Rebuild on the development branch, regenerate generated files"]
    R --> H{"Commit already made?"}
    H -->|"yes"| J
    H -->|"no"| I["One commit"]
    I --> J["Push the branch"]
    J --> K{"Push accepted?"}
    K -->|"no"| X4["Error: commit kept, next run pushes"]
    K -->|"yes"| L{"Host has pull requests?"}
    L -->|"no"| M["Report the pushed branch"]
    L -->|"yes"| N["Open the pull request with the label"]
    N --> O["Move the card, clean the worktrees"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Dev as Developer
    participant HS as hscaffold
    participant EN as Engine
    participant GH as Git host adapter
    participant PM as Project-management adapter
    Dev->>HS: ticket run T1.01
    HS->>EN: finish ticket
    EN->>EN: gate, checks, list of own files
    EN->>EN: rebuild on the development branch, regenerate files
    EN->>EN: one commit
    EN->>GH: push the branch
    EN->>GH: open the pull request with the label
    GH-->>EN: pull request address
    EN->>PM: move the card to In review
    EN-->>HS: address
    HS-->>Dev: pull request address
```

## ☑️ Acceptance criteria

1. Given a sample repository and a stand-in host, when the run finishes an approved ticket, then one commit exists whose files are exactly the ticket's and the adapter is called once to open the pull request.
2. Given a file outside the ticket's list modified in the checkout, when the run finishes, then that file is not committed.
3. Given the run is repeated on a finished ticket, when it runs again, then nothing changes and no second pull request is opened.
4. Given a push that failed once, when the run is repeated, then the existing commit is pushed and no second commit is made.
5. Given a plain Git project, when the run finishes, then the branch is pushed and the output says no pull request was opened.
6. Given any agent, when it tries to merge or push to a long-lived branch, then the engine refuses.
7. Given a development branch that moved since the ticket began, when the run finishes, then the commit sits on top of it with the generated files regenerated, and is still the only commit of the ticket.

## 🎚️ Non-functional notes

- The credential comes from the keyring or the environment and never from a file or a log.
- The same steps run on Windows, macOS and Linux.
- The host call is retried once after a fetch, never in a loop.

## 📝 Related use cases

- Before: [UC-F5-07](../../../02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md)
- Publishing a branch alone: [UC-F6-04](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md)

## ❓ Open questions

None.

---

⬅️ [UC-F5-07 Review the code and approve the push](uc-f5-07-review-the-code-and-approve-the-push.md) · ⬆️ [Up](README.md) · ➡️ [UC-F5-09 Plan and run a group of tickets](uc-f5-09-plan-and-run-a-group-of-tickets.md)
