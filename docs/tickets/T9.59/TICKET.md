# 🎫 T9.59: Review and verdicts

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.59](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S26](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26), no fixed dates: every new epic starts
- **Epic:** [E9.7 The bootstrap harness's improvements in the engine](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the improvements this repository's bootstrap harness made while building the engine, each with its requirement or rule, and the failing rows of the parity checklist

## 🔭 What it delivers

- The reuse of a passed verdict while the code is unchanged since the last passing run, only the documents being checked, one changed byte running every check again, as [📝 UC-F5-05 Verify a ticket](../../specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md).
- A passed verdict voided once the code it judged changes, one of the features [📜 D63](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md) lists as already required and built in P9.
- The confirm-only review: after the fixes, and on a re-run after a stop on blocking findings, only the fixes of those findings are reviewed, as [📝 UC-F5-06 Review a ticket](../../specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md).
- The explanation documents `EXPLAIN.md` and `IMPLEMENTATION.md`, written by the `explainer` agent once the review approves, before the done check runs again, as [📝 UC-F5-06 Review a ticket](../../specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md).
- The review and verdict rows of the parity checklist turned from `failing` to `carried`, as [📌 REQ-T06-19](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md).

## 📚 Features, use cases and business rules

- [📝 UC-F5-05 Verify a ticket](../../specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md): "the code is unchanged since the last passing run: the engine reuses that verdict and checks only the documents. One changed byte runs every check."
- [📝 UC-F5-06 Review a ticket](../../specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md): "Blocking findings are fixed, follow-ups are listed, and later rounds only confirm the fixes."
- [📏 BR-F5-04 Workers hand off uncommitted patches from their own worktrees](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md): the rule under which a failure goes to the task that owns the file.
- [📏 BR-F5-07 A person reviews the code before the push](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md): after the documents and the done check, the run stops awaiting the code review.
- [📜 D63 The bootstrap harness's improvements become the engine's](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md): "the reuse of a passed verdict and the verdict a code change voids", "the confirm-only review and the explanation documents".
- [📌 REQ-T06-19 The engine does everything the bootstrap does before replacing it](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md): each row's test "proves the engine's feature on a sample project and not only that it exists".

## 🏗️ Technical pages it builds on

- [🏗️ Parity checklist](../../technical/parity.md#the-checklist): the rows of `TKT-6`, `TKT-12`, `TKT-14`, `checks.py` and `verification.py` and their tests in `tests/e2e/parity/review/`.
- [📌 REQ-T06-03 Fixed commands run by the engine, their exit code deciding](../../specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md): a verdict is the exit code of its command.
- [📌 REQ-T06-17 Review lenses run in parallel](../../specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md): the reviewers of the lenses whose findings the confirm-only review follows.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes the engine's ticket modules and their tests, and no front end.

## 📊 Budgets touched

- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): a second run on the same input changes no file (NFR-REL-01), and a failed or killed run leaves no temporary file behind (NFR-REL-08).
- [⏱️ Performance](../../specs/05-non-functional/performance.md#measure): heavy runs stay limited by `orchestrator.heavy-slots` and at most 8 agents run at once (NFR-PERF-07).
- [🔒 Security](../../specs/05-non-functional/security.md#measure): the reviewer agent has no write tool (NFR-SEC-06).

## ☑️ Acceptance criteria

1. **Given** code unchanged since the last passing run, **when** the done check runs again, **then** the verdict is reused and only the documents are checked. ([📏 BR-F5-07](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [📝 UC-F5-05](../../specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md))
2. **Given** a passed verdict, **when** one byte of the code it judged changes, **then** the verdict no longer stands and every check runs again. ([📏 BR-F5-07](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [📝 UC-F5-05](../../specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md))
3. **Given** a stand-in reviewer that returns one blocking and one follow-up finding, **when** the review runs, **then** the blocking one gets one fix round and is confirmed by a review of the diff of the fixes only, and the follow-up is listed without holding the ticket. ([📏 BR-F5-04](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [📝 UC-F5-06](../../specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md))
4. **Given** a re-run after a stop on blocking findings, **when** the review runs, **then** it is confirm-only on those findings, from the tree the last review saw, and not a new full review. ([📏 BR-F5-04](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [📝 UC-F5-06](../../specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md))
5. **Given** an approved review, **when** the run continues, **then** `REVIEW.md`, `EXPLAIN.md` and `IMPLEMENTATION.md` exist, every link in them resolves, the done check runs again and the run stops awaiting the code review. ([📏 BR-F5-07](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [📝 UC-F5-06](../../specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md))
6. **Given** the parity suite on a sample project, **when** the tests of the rows of the reused verdict, the voided verdict, the confirm review and the explanation documents run on Windows, macOS and Linux, **then** they pass without an `xfail` mark and their rows read `carried`. ([📏 BR-F5-07](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [📝 UC-F5-06](../../specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), [📌 REQ-T06-19](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md))

## 🚫 Out of scope

- The checks run again before the commit and the diff of one ticket, see [T9.60](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- The watch, the progress source, the review timer and the hand stop, see [T9.54](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- Running again only a materially changed task, see [T9.55](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- The start gate on a phase's efficiency report, see [T9.57](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- The removal of the bootstrap harness, a step of its own, see [📜 D63](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).

## 🧐 Assumptions

- The roadmap row names no parity row by name. The rows taken are those whose missing feature D63 gives to UC-F5-05 and UC-F5-06: `TKT-6`, `TKT-12`, `TKT-14`, `.claude/scripts/tickets/checks.py` and `.claude/scripts/verification/verification.py`.
- `tests/e2e/parity/review/test_done.py` also holds `xfail` tests of a finder of weakened tests and of an image build and scan, whose docstrings name `TKT-6`, `checks.py` or `verification.py`. Neither UC-F5-05, UC-F5-06 nor D63 states these features, so they are not built here and keep their marks. Whether the rows can then read `carried` is for the person to decide.
- The `xfail` test of a ticket without its documents not being committed (`TKT-14`, `test_review.py`) concerns the check before the commit, so it is left to T9.60.
- The parity tests in `tests/e2e/parity/review/` and `docs/technical/parity.md` are outside the area the roadmap row names. They are changed only for the rows of this ticket, since the row asks for those rows to pass.
