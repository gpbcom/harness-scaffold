# 🎫 T9.60: Finish and the fix-up commit

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.60](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S26](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26), no fixed dates: every new epic starts.
- **Epic:** [E9.7](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the improvements this repository's bootstrap harness made while building the engine, each with its requirement or rule, and the failing rows of the parity checklist.

## 🔭 What it delivers

- A finished ticket whose pull request goes red is fixed by one fix-up commit of its own files on the same pull request, after its checks, as [📝 UC-F5-13](../../specs/02-functional/f05-tickets/use-cases/uc-f5-13-fix-a-finished-ticket-on-its-open-pull-request.md) says.
- The checks run again before the commit when the code changed since the last pass, as [📝 UC-F5-08](../../specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md) says.
- The person can see the diff of one ticket's files only, as [📝 UC-F5-07](../../specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md) says.
- Its rows of the parity checklist turn from `failing` to `carried`, as [📌 REQ-T06-19](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md) and [📜 D63](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md) require.

## 📚 Features, use cases and business rules

- [📝 UC-F5-13: Fix a finished ticket on its open pull request](../../specs/02-functional/f05-tickets/use-cases/uc-f5-13-fix-a-finished-ticket-on-its-open-pull-request.md): "A developer fixes it with one command that commits only the files named, as a second commit of the ticket, after the checks pass, and pushes it to the same pull request."
- [📝 UC-F5-07: Review the code and approve the push](../../specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md): "The person reads the diff of this ticket's files only: `hscaffold ticket diff <ID>`".
- [📝 UC-F5-08: Finish a ticket with one commit and its pull request](../../specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md): "The engine reads the `Push` line and runs the checks again if the code changed since the last pass".
- [📏 BR-F5-05: One commit per ticket, with only its own files](../../specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md): "A finished ticket whose pull request is still open may get one fix-up commit of its own files on the same pull request, after its checks pass".
- [📏 BR-F5-07: A person reviews the code before the push](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md): the person reads the fix and runs the command; no agent runs it.
- [📏 BR-F5-08: The start rule](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md): no path of a fix-up is held by another open ticket.
- [📜 D63: The bootstrap harness's improvements become the engine's](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md): "A finished ticket whose pull request goes red is fixed by a second commit of its own files on the same pull request, after its checks".
- [📌 REQ-T06-19: The engine does everything the bootstrap does before replacing it](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md): a parity checklist, each item proved by a test.

## 🏗️ Technical pages it builds on

- [🏗️ Parity checklist](../../technical/parity.md): the rows "a done check of the approved code before commit" (`TKT-18`) and "a command that shows the changes of one ticket" (`ticket-tree-diff`), both `failing`, with their tests.
- [🏗️ Git host interface](../../technical/interfaces/git-host.md): `push_branch`, `find_pull_request` and `get_pull_request`, through which the fix-up reads and pushes to the ticket's pull request.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes no front end, and the use case of the fix-up says of its terminal screens "None: the command prints the checks it ran and what it pushed".

## 📊 Budgets touched

- [⏱️ Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): files changed by a second run, 0 (NFR-REL-01), and a Git host call with a time limit, retried at most once (NFR-REL-06).
- [⏱️ Platforms](../../specs/05-non-functional/platforms.md#measure): the same behaviour on Windows, macOS and Linux (NFR-PLAT-01).

## ☑️ Acceptance criteria

1. **Given** a finished ticket whose pull request has a failing check and a fix in one test file, **when** the fix-up command runs, **then** the branch holds one more commit with only that file, its subject `<ID>: <subject>`, pushed to the same pull request, and the ticket's first commit is unchanged. ([📏 BR-F5-05](../../specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md), [📝 UC-F5-13](../../specs/02-functional/f05-tickets/use-cases/uc-f5-13-fix-a-finished-ticket-on-its-open-pull-request.md))
2. **Given** a path held by another open ticket, or a path with no change, **when** the command runs, **then** it refuses, names it, and commits nothing. ([📏 BR-F5-08](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), [📝 UC-F5-13](../../specs/02-functional/f05-tickets/use-cases/uc-f5-13-fix-a-finished-ticket-on-its-open-pull-request.md))
3. **Given** a fix that fails the done check on the merged result, **when** the command runs, **then** nothing is committed or pushed. ([📏 BR-F5-05](../../specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md), [📝 UC-F5-13](../../specs/02-functional/f05-tickets/use-cases/uc-f5-13-fix-a-finished-ticket-on-its-open-pull-request.md))
4. **Given** a ticket already merged, never pushed, or whose pull request is closed, **when** the command runs, **then** it refuses and says the ticket is merged or not finished. ([📏 BR-F5-05](../../specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md), [📝 UC-F5-13](../../specs/02-functional/f05-tickets/use-cases/uc-f5-13-fix-a-finished-ticket-on-its-open-pull-request.md))
5. **Given** a remote branch that moved since the fetch, **when** the command runs, **then** it refuses before any push. ([📏 BR-F5-05](../../specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md), [📝 UC-F5-13](../../specs/02-functional/f05-tickets/use-cases/uc-f5-13-fix-a-finished-ticket-on-its-open-pull-request.md))
6. **Given** a fix-up whose push failed, or one already pushed, **when** the command runs again, **then** it pushes the kept commit with no second commit, or pushes nothing and says so. ([📏 BR-F5-05](../../specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md), [📝 UC-F5-13](../../specs/02-functional/f05-tickets/use-cases/uc-f5-13-fix-a-finished-ticket-on-its-open-pull-request.md))
7. **Given** a pull request that conflicts with the development branch, **when** the command runs, **then** the development branch is merged into the ticket's branch and the merge commit is pushed with the fix-up commit above it, never rebuilding or force-pushing the branch. ([📏 BR-F5-05](../../specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md), [📝 UC-F5-13](../../specs/02-functional/f05-tickets/use-cases/uc-f5-13-fix-a-finished-ticket-on-its-open-pull-request.md))
8. **Given** a ticket in its own worktree, **when** the command runs from the main checkout, **then** it finds and uses the ticket's own worktree and branch. ([📏 BR-F5-05](../../specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md), [📝 UC-F5-13](../../specs/02-functional/f05-tickets/use-cases/uc-f5-13-fix-a-finished-ticket-on-its-open-pull-request.md))
9. **Given** the same sample on Windows, macOS and Linux, **when** the command runs, **then** it gives the same commit. ([📏 BR-F5-05](../../specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md), [📝 UC-F5-13](../../specs/02-functional/f05-tickets/use-cases/uc-f5-13-fix-a-finished-ticket-on-its-open-pull-request.md))
10. **Given** an approved push and code that changed since the last pass, **when** the next run finishes the ticket, **then** every check runs again before the commit. ([📏 BR-F5-07](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [📝 UC-F5-07](../../specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md))
11. **Given** a ticket with changes and another ticket's changes in the same checkout, **when** the person asks for the ticket's diff, **then** it shows the ticket's own files only. ([📏 BR-F5-05](../../specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md), [📝 UC-F5-07](../../specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md))
12. **Given** the parity checklist, **when** its tests run, **then** the rows of this ticket are `carried`, their `xfail` marks removed. ([📏 BR-F5-05](../../specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md), [📝 UC-F5-08](../../specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md))

## 🚫 Out of scope

- The reuse of a passed verdict, the verdict a code change voids and the confirm-only review, see [T9.59](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- The comment fixer, which builds on the fix-up commit, see [T9.33](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s31).
- The Git calls, the branch sync and the board refresh, see [T9.61](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27).
- The removal of the bootstrap harness, which stays a step of its own, see [📜 D63](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).

## 🧐 Assumptions

- The roadmap says "its rows of the parity checklist" without naming them. They are taken to be `TKT-18` (done check of the approved code before commit) and `ticket-tree-diff` (changes of one ticket), the failing rows that match what the row delivers. No parity row names the fix-up.
- [📝 UC-F5-13](../../specs/02-functional/f05-tickets/use-cases/uc-f5-13-fix-a-finished-ticket-on-its-open-pull-request.md) is proposed, waiting for the owner's confirmation: the command `hscaffold ticket fixup <ID> --subject <text> <path>... [--dry-run]` is marked "(Proposed)" and is taken as written.
- The area of the ticket graph lists only `module/ticket/finish/`, `module/ticket/push/` and their tests. The commands `ticket fixup` and `ticket diff`, the parity tests and `docs/technical/parity.md` are outside it, and are taken as needed to meet the criteria.
