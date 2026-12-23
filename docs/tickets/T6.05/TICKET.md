# 🎫 T6.05: Branch verdicts and prune

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T6.05](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18) in [🛣️ P6: Board, GitFlow and release](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md)
- **Phase:** [🛣️ P6: Board, GitFlow and release](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md)
- **Sprint:** [S18](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18), no fixed dates (sprints are ordering groups): branches, release, customer issues and teamwork
- **Epic:** [E6.2 GitFlow and release](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#epics): publishing, branch verdicts, the release and the customer issue forms

## 🔭 What it delivers

- Every branch, local and on the host, gets one verdict against the development branch: live, merged, abandoned or to keep (names Proposed), as [E-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md) states. The code is in `src/hscaffold/module/board/branch/`, with its tests in `tests/module/board/branch/`.
- The command `hscaffold board branches` (name Proposed) in `src/hscaffold/command/board/branches.py`, which prints the table of verdicts, as [UC-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) states.
- Only a live branch is rebased onto the base branch.
- `prune` deletes the other branches whose verdict allows it, after writing a backup bundle that restores them, as [BR-F6-04](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md) states.
- The long-lived branches (the main and development branches) are never rewritten or deleted, even by `prune --force`, as [BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md) states.
- A repository with no development branch and a shallow clone both work.

## 📚 Features, use cases and business rules

- [📝 UC-F6-05 Give each branch its verdict and prune](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md)
- [🗃️ E-F6-02 Branch verdict](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md)
- [📏 BR-F6-04 A branch is deleted only after a backup](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md)
- [📏 BR-F6-01 Long-lived branches change only through pull requests](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)

## 🏗️ Technical pages it builds on

- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md): `src/hscaffold/module/board/` holds the board, GitFlow and release code (F6), where the branch code of this ticket sits.
- [📌 REQ-T03-05 Plain Git, with the hosting features off](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md): on plain Git, branches are listed and deleted through Git alone.

## 🖥️ Screens touched

- ➖ No screen: `branches` prints a table of verdicts with the terminal kit, and its use case lists no terminal screen ("Terminal screens: None").

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the verdicts are identical on Windows, macOS and Linux, and the tests pass on the three systems.

## ☑️ Acceptance criteria

1. **Given** a sample repository with four kinds of branch (a protected one, an open one, a merged one and a live one), **when** `hscaffold board branches` runs, **then** each has its verdict. ([📏 BR-F6-04](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md), [📝 UC-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md))
2. **Given** `prune`, **when** it deletes branches, **then** the backup bundle exists before any deletion and restores a deleted branch with its commits. ([📏 BR-F6-04](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md), [📝 UC-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md))
3. **Given** `prune --force`, **when** it runs, **then** `develop` and the main branch survive. ([📏 BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md), [📝 UC-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md))
4. **Given** a repository with no `develop`, **when** the command runs, **then** it works and judges against the main branch. ([📝 UC-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md), [🗃️ E-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md))
5. **Given** a shallow clone, **when** the command runs, **then** it finishes with no error and a branch it cannot judge is live. ([📝 UC-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md), [🗃️ E-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md))
6. **Given** the backup bundle cannot be written, **when** `prune` runs, **then** no branch is deleted and the exit code is non-zero. ([📏 BR-F6-04](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md), [📝 UC-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md))
7. **Given** `--dry-run`, **when** `prune` runs, **then** no branch is deleted and no bundle is written. ([📏 BR-F6-04](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-04-a-branch-is-deleted-only-after-a-backup.md), [📝 UC-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md))
8. **Given** the same repository on Windows, macOS and Linux, **when** the verdicts are given, **then** they are identical. ([📝 UC-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md))

## 🚫 Out of scope

- Publishing a branch with its automerge pull request, see [T6.04](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17).
- The release, see [T6.06](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18).
- The Git host adapter interface it calls, see [P4](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md).

## 🧐 Assumptions

- The verdict names (live, merged, abandoned, keep), the command names `board branches` and `board prune`, `--dry-run` and the option `--rebase-live` are Proposed in the specifications; the ticket builds them as the roadmap row says.
- [📝 UC-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md) lists six verdict reasons (protected, open, merged, integrated, superseded, live) while [E-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md) groups them in four verdicts; the entity page is followed.
- The backup folder `board.backup-dir` and the keep list `git.keep-branches` are Proposed; the default `.git/hscaffold/backups/` is used.
- `docs/technical/` holds no design page for branch verdicts; the repository layout and the requirement above are the technical pages.
- Keeping a branch of another person's claim (A6 of the use case) depends on the claim of T6.09, which is not a prerequisite here; it is left out unless that ticket is merged.
