# 🎫 T9.61: Git calls, the branch sync and the board refresh

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.61](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S27](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27), no fixed dates: one path for one-off agent calls, the HTTP exchange on httpx, the other runnables, the neutral agent pack, the blocker claims, Git calls and hooks, and no model field a dictionary.
- **Epic:** [E9.7](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the improvements this repository's bootstrap harness made while building the engine, each with its requirement or rule, and the failing rows of the parity checklist.

## 🔭 What it delivers

- Every Git call runs untranslated and never prompts, through `GitCommand` only, as [📌 REQ-T03-09](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md) says.
- The session sync brings the shared work branch up to the development branch when it holds no commit of its own, the changed row of [📌 REQ-T13-01](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md).
- The board refresh, which creates the new items of the roadmap and updates the items whose pages changed, as [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md) says.
- Its rows of the parity checklist turn from `failing` to `carried`, as [📌 REQ-T06-19](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md) and [📜 D63](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md) require.

## 📚 Features, use cases and business rules

- [📌 REQ-T03-09: Every Git call runs untranslated and never prompts](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md): "Every Git command the engine runs, in the engine, its modules and the Git host adapters, must go through one class of `core`".
- [📌 REQ-T13-01: One catalogue of hooks, run through hscaffold](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md): `sync-branches` "Prunes and rebases the local branches in the background, fast-forwards the shared work branch to the development branch when it holds no commit of its own".
- [📏 BR-F5-16: A ticket starts only in a checkout that holds its merged prerequisites](../../specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md): "The work branch holds no commit of its own and is behind: The sync brings it up to the development branch, then the ticket starts".
- [📝 UC-F6-05: Give each branch its verdict and prune](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md): "It rebases the live branches onto the development branch, and only those (with `--rebase-live`)."
- [📝 UC-F6-01: Create the board from the roadmap](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md): "`hscaffold board refresh` is the same command run again after the roadmap changed."
- [📏 BR-F6-05: One board item per phase, epic and ticket](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md): "A new ticket added to the roadmap: `hscaffold board refresh` creates its item and link".
- [📜 D63: The bootstrap harness's improvements become the engine's](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md): "Every Git call runs with untranslated messages and never prompts", and "The session sync also brings the shared work branch up to the development branch when it holds no commit of its own".
- [📌 REQ-T06-19: The engine does everything the bootstrap does before replacing it](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md): the parity checklist, each item proved by a test.

## 🏗️ Technical pages it builds on

- [🏗️ Parity checklist](../../technical/parity.md): the `failing` rows `board-refresh` ("a board refresh that updates the items whose roadmap pages changed"), `tickets-sync` ("a fast-forward of the checked-out branch to the development branch") and `.claude/hooks/session/sync_branches.py` ("a synchronisation command that the sync-branches hook starts"), with their tests.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes no front end, and the use case of the board says of its terminal screens "None: the command prints a count and an address".

## 📊 Budgets touched

- [⏱️ Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): files changed by a second run, 0 (NFR-REL-01).
- [⏱️ Platforms](../../specs/05-non-functional/platforms.md#measure): the same behaviour on Windows, macOS and Linux (NFR-PLAT-01).

## ☑️ Acceptance criteria

1. **Given** any Git call of `src/hscaffold/`, **when** it is started, **then** it goes through the one Git command class of `core`, and a test fails on a module that starts `git` in any other way. ([📌 REQ-T03-09](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md))
2. **Given** a Git call, **when** it runs, **then** its environment holds `LC_ALL=C`, `LANGUAGE=C` and `GIT_TERMINAL_PROMPT=0` over the process's variables and the caller's, and it has no standard input. ([📌 REQ-T03-09](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md))
3. **Given** a machine whose locale translates Git's messages, **when** a Git call fails, **then** the engine recognises the same error as under the `C` locale and quotes the same line. ([📌 REQ-T03-09](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md))
4. **Given** a file name with non-ASCII characters, **when** Git lists it, **then** the engine reads it with its UTF-8 bytes unchanged. ([📌 REQ-T03-09](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md))
5. **Given** a Git call that would ask for a credential, **when** it runs, **then** it fails at once with Git's message, never waits, and the engine names the credential to set. ([📌 REQ-T03-09](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md))
6. **Given** the person's own Git commands in their terminal, **when** the engine runs, **then** their locale and prompts are untouched. ([📌 REQ-T03-09](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md))
7. **Given** a clean shared work branch behind the development branch with no commit of its own, **when** the sync runs, **then** the branch is fast-forwarded to the development branch. ([📏 BR-F5-16](../../specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md), [📝 UC-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md))
8. **Given** a shared work branch that holds commits of its own, **when** the sync runs, **then** it is not fast-forwarded, and the main and development branches are never rebased, reset or force-pushed. ([📏 BR-F5-16](../../specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md), [📝 UC-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md))
9. **Given** a session that starts, **when** the `sync-branches` hook runs, **then** it starts the synchronisation in the background, which prunes and rebases the local branches, and returns at once. ([📏 BR-F5-16](../../specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md), [📝 UC-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md))
10. **Given** a board already created and a roadmap whose ticket title or body changed, or that gained a ticket, **when** `hscaffold board refresh` runs, **then** the changed item is updated, the new item and its link are created, and the labels and assignees a person added are kept. ([📏 BR-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
11. **Given** a board just refreshed, **when** `hscaffold board refresh` runs again, **then** nothing is created twice, and with `--dry-run` the tool receives no write call. ([📏 BR-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
12. **Given** the parity checklist, **when** its tests run, **then** the rows of this ticket are `carried`, their `xfail` marks removed. ([📏 BR-F5-16](../../specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))

## 🚫 Out of scope

- The Git hooks, the agent hooks, the automerge workflow and the role guard, see [T9.62](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27).
- The start rule that holds a ticket in a checkout lacking its merged prerequisites, and the groups, see [T9.57](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- The removal of the bootstrap harness, which stays a step of its own, see [📜 D63](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).

## 🧐 Assumptions

- The roadmap says "its rows of the parity checklist" without naming them. They are taken to be `board-refresh`, `tickets-sync` and `.claude/hooks/session/sync_branches.py`, the failing rows that match what the row delivers.
- [📌 REQ-T03-09](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md) and [📏 BR-F5-16](../../specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md) are proposed, waiting for the owner's confirmation of their "(Proposed)" items. They are taken as written.
- The area of the ticket graph does not list the `sync-branches` hook (`src/hscaffold/module/rule/hook/`, which is in the area of T9.62), the board's command, the parity tests or `docs/technical/parity.md`. The changes to them that the criteria need are taken as part of the ticket.
- A module that starts `git` outside the folders of the area is converted too, since the first criterion of [📌 REQ-T03-09](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md) covers all of `src/hscaffold/`.
- No page says what the sync does with a behind work branch that holds uncommitted changes. The most conservative option is taken: the sync never discards or overwrites them, and leaves the branch as it is when a fast-forward would.
- No page says what a refresh does with the item of a page removed from the roadmap. The most conservative option is taken: it is neither deleted nor closed by the refresh.
