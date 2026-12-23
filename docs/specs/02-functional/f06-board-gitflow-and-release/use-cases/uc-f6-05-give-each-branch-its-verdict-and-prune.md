🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🗂️ [F6 Board, GitFlow and release](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F6-05 Give each branch its verdict and prune

# 📝 UC-F6-05 Give each branch its verdict and prune

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

Every branch, local and on the host, gets one verdict against the development branch. Only a live branch is rebased onto it, and `prune` deletes the others after writing a backup bundle that restores them.

## 👤 Personas

[U02 Developer](../../../01-users/personas/u02-developer.md), [U01 Team lead](../../../01-users/personas/u01-team-lead.md).

## 🎯 Goal

A repository where branches live as long as their work, and where nothing is deleted without a way back.

## ⚡ Trigger

The person types `hscaffold board branches` to list the verdicts, or `hscaffold board prune` to delete (both names Proposed). The ticket commands call the same code when a ticket is merged.

## ⏰ Frequency

After each merge, and weekly on an active repository.

## 🛫 Preconditions

- A Git repository with a remote, or a local one only. A missing development branch or a shallow clone is allowed.
- For deleting on the host, the credentials of the Git host adapter.

## 🛬 Postconditions

- **Succeeded:** each branch has one verdict. After `prune`, the branches whose verdict allows deletion are gone, with their worktrees, and the backup bundle exists and its restore command is printed.
- **Failed:** no branch is deleted when the backup cannot be written.

## 👣 Main flow

1. The person types `hscaffold board branches`.
2. The engine lists the local branches and the host's branches, and fetches the remote's state without rewriting anything.
3. For each branch, it compares the branch with the development branch and with the open tickets, and gives it one verdict ([E-F6-02](../../../02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md)): protected, open, merged, integrated, superseded or live.
4. The terminal prints the table of verdicts and what would happen to each.
5. The person types `hscaffold board prune`.
6. The engine writes one backup bundle holding every branch it will delete, and, under a reserved reference namespace, the uncommitted work of every worktree and folder it will remove ([BR-F6-04](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md)).
7. It deletes each branch whose verdict allows it, locally and on the host, with its worktree.
8. It prints the deleted branches and the one command that restores them from the bundle.
9. It rebases the live branches onto the development branch, and only those (Proposed: with `--rebase-live`).

## 🛤️ Alternative flows

- **A1. `--dry-run`.** `prune` prints what it would delete, writes no bundle and deletes nothing.
- **A2. A branch is checked out in the main checkout or belongs to an open ticket.** Its verdict is to keep, with the reason open, and it is left alone ([BR-F5-08](../../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)).
- **A3. No development branch** (a repository with only a main branch, or a fresh clone). The verdicts are given against the main branch, and the command says so.
- **A4. Shallow clone.** The engine deepens what it needs, or says that a branch cannot be judged and leaves it as live.
- **A5. Plain Git.** Branches on the remote are listed through Git alone. Deleting on the host is a plain `git push --delete`, and the command says there is no pull request to consult ([REQ-T03-05](../../../03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md)).
- **A6. Several people.** A branch another person's open ticket uses is to keep, and a branch of another person's claim is never deleted by this person's `prune` ([UC-F9-04](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md), [E-F9-03](../../../02-functional/f09-team-collaboration/data/e-f9-03-claim.md)).
- **A7. The host already deleted the merged branch.** The local branch is judged on its own and deleted if merged.

## 🚨 Error flows

- **2a. The remote is unreachable.** Only local branches are judged, and the output says the host's branches were not read.
- **3a. A branch cannot be compared** (no common history). It is live, and the reason is printed.
- **6a. The bundle cannot be written** (no space, no rights). Nothing is deleted and the exit code is non-zero.
- **6b. A worktree holds uncommitted work.** It is saved in the bundle first. The backup reads each worktree without running a large-file filter on every file, so that it keeps the pointers a worker holds.
- **7a. The host refuses a deletion.** The branch is reported and kept, and the others go on.
- **7b. The person asks to delete a protected branch (`--force`).** The command refuses: the main branch and the development branch are never rebased, reset, force-pushed or deleted ([BR-F6-01](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)).

## 📏 Business rules

[BR-F6-04](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md), [BR-F6-01](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md).

## 🗃️ Entities

[E-F6-02](../../../02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md), [E-F5-01 Ticket](../../../02-functional/f05-tickets/data/e-f5-01-ticket.md).

## 🎛️ Commands and configuration

- `hscaffold board branches` and `hscaffold board prune [--dry-run] [--rebase-live]` (names and the option Proposed).
- `git.main-branch`, `git.development-branch`, `git.branch-prefixes` (Proposed).
- `board.backup-dir`: where the bundle is written, `.git/hscaffold/backups/` by default (Proposed).

## 📁 Files written

A backup bundle in the backup folder, untracked, never in `/tmp`. Nothing else in the project.

## 🪛 Adapters involved

The Git host adapter ([I-T03-01](../../../03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)) lists and deletes the host's branches. Plain Git uses Git alone.

## 🤖 AI involvement

An agent may run `branches` and `prune --dry-run`. `prune` itself is run by the ticket commands after a merge, or by a person. An agent never rebases, resets or force-pushes a long-lived branch ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).

## 🖥️ Terminal screens

None: a table of verdicts is printed by the terminal kit, in the same plain form as [S-F6-01](../../../02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Person types hscaffold board branches"] --> B["List local and host branches"]
    B -->|"Remote unreachable"| W1["Judge local branches only, say so"]
    B --> C["Compare each with the development branch and open tickets"]
    W1 --> C
    C -->|"Cannot compare"| W2["Verdict live with the reason"]
    C --> D["Print the table of verdicts"]
    W2 --> D
    D --> E["Person types hscaffold board prune"]
    E --> F{"Dry run?"}
    F -->|"Yes"| G["Print what would go, delete nothing"]
    F -->|"No"| H["Write the backup bundle"]
    H -->|"Cannot write"| E1["Error: delete nothing, exit non-zero"]
    H --> I{"Verdict allows deletion?"}
    I -->|"Protected or open"| K["Leave it alone"]
    I -->|"Merged, integrated or superseded"| J["Delete branch and worktree"]
    J -->|"Host refuses"| E2["Error: report, keep the branch, go on"]
    J --> L["Print the restore command"]
    E --> M{"--force on a protected branch?"}
    M -->|"Yes"| E3["Error: refuse, never delete protected"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor D as Developer
    participant H as hscaffold
    participant E as Engine
    participant G as Git host adapter
    participant B as Backup folder
    D->>H: board branches
    H->>E: judge branches
    E->>G: list host branches
    G-->>E: branches
    E-->>H: verdicts
    H-->>D: table
    D->>H: board prune
    H->>E: prune
    E->>B: write bundle and saved worktree work
    B-->>E: bundle path
    E->>G: delete host branches that may go
    G-->>E: deleted
    E->>E: delete local branches and worktrees
    E-->>H: deleted list and restore command
    H-->>D: result
```

## ☑️ Acceptance criteria

1. Given a sample repository with a merged, a live, a protected and an open branch, when `hscaffold board branches` runs, then each has its verdict: to keep for the protected and the open one, merged, and live.
2. Given `prune`, then the backup bundle exists before any deletion, and restoring it brings a deleted branch back with its commits.
3. Given `prune --force`, then the main branch and the development branch survive.
4. Given a repository with no development branch, then the command works and judges against the main branch.
5. Given a shallow clone, then the command finishes with no error and each branch it could not judge is live.
6. Given `--dry-run`, then no branch is deleted and no bundle is written.
7. Given a worktree with uncommitted work, then that work is in the bundle after `prune`.
8. Given the bundle cannot be written, then no branch is deleted and the exit code is non-zero.
9. Given a branch of an open ticket, then its verdict is to keep with the reason open, and it is not deleted.
10. Given the same repository on Windows, macOS and Linux, then the verdicts are identical.

## 🎚️ Non-functional notes

- The verdicts read Git only (ancestry and patch equivalence), so they cost no host call but the list of branches.
- Paths of the bundle and worktrees are handled with long paths and case-insensitive file systems in mind (Windows, macOS).

## 📝 Related use cases

[UC-F6-04](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md), [UC-F5-08](../../../02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md), [UC-F5-11](../../../02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md).

## ❓ Open questions

None: the verdict names are Proposed and wait for the owner's confirmation.

---

⬅️ [UC-F6-04 Publish a branch with its automerge pull request](uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md) · ⬆️ [Up](README.md) · ➡️ [UC-F6-06 Release a version](uc-f6-06-release-a-version.md)
