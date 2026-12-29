🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🗂️ [F6 Board, GitFlow and release](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F6-09 Every fix goes through the ticket flow, its tests and the QA fleet

# 📏 BR-F6-09 Every fix goes through the ticket flow, its tests and the QA fleet

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Every change the babysitting makes to a pull request goes through the flow of the pull request's ticket, each time: a fix plan the person approves, worktrees and uncommitted hand-offs, tests first, every check of the done check, the review, a run of the QA fleet on the fixed build, and the person's code review before the push (decided by the owner on 2026-12-29). The fix reaches the pull request as one fix-up commit of the ticket's own files, never squashed and never a rewrite of history ([UC-F5-13](../../f05-tickets/use-cases/uc-f5-13-fix-a-finished-ticket-on-its-open-pull-request.md)). A fix that fails one of them, or that the person declines, is never pushed: it is kept and reported.

## 💭 Why

The owner asked that each modification "respect the dev workflow and re-run the tests (QA fleet is needed) each time" ([D60](../../../06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md)). The ticket flow is that workflow, and no pack, setting or skill removes the person's controls in it ([BR-F5-12](../../f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)). A fix pushed to an open pull request is merged by the host as soon as CI passes ([BR-F5-07](../../f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)), so the person's look must come before the push.

What the round does, in order (Proposed):

1. A fix plan in the ticket's plan, one task per comment, tests first where behaviour changes ([BR-F5-02](../../f05-tickets/business-rules/br-f5-02-tests-come-first.md)), approved by the person ([BR-F5-01](../../f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [UC-F5-03](../../f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)).
2. The run in worktrees, handed off uncommitted ([BR-F5-04](../../f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md)), under the start rule ([BR-F5-08](../../f05-tickets/business-rules/br-f5-08-the-start-rule.md)) and the shared credit check ([REQ-T06-09](../../../03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md)).
3. The done check on the ticket's changes merged onto the development branch ([REQ-T06-12](../../../03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md)), then a review round that confirms the fixes ([UC-F5-06](../../f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)).
4. The bounds of a simple fix measured on the diff ([BR-F6-08](br-f6-08-only-the-comments-of-the-team-s-people-are-acted-on.md)).
5. A run of the QA fleet against the fixed build ([UC-F8-03](../../f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md), [UC-F8-04](../../f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md)). It passes when the release status is `pass`, or `pass-with-findings` with no finding whose fingerprint the fleet's last run on the pull request's head before the fix did not have.
6. The person's code review and push approval ([UC-F5-07](../../f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md)), decided by the owner on 2026-12-29, then the fix committed as one fix-up commit of the ticket's own files, the exception of [BR-F5-05](../../f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md) for an open pull request ([UC-F5-13](../../f05-tickets/use-cases/uc-f5-13-fix-a-finished-ticket-on-its-open-pull-request.md)), and pushed to the pull request's branch without rewriting its history, the push refused if the branch moved since it was read.

## 🔎 Examples

| Case | Result |
|---|---|
| Two simple comments, plan approved, every check green, QA fleet `pass`, push approved | Pushed to the same pull request, each comment answered |
| The person declines the fix plan | Nothing built. The comments are marked declined and reported, and not offered again until they change |
| A test fails, and still fails after the one retry ([REQ-T06-11](../../../03-technical/t06-orchestrator/requirements/req-t06-11-an-agent-that-ends-without-its-result-is-retried-once.md)) | Not pushed. The round stops and is reported with the failing check |
| The QA fleet's status is `blocked`, or a new finding appears | Not pushed. Reported with the fleet's report |
| The project has no QA fleet set up (`modules.qa` off, or no `qa.build-environment` command, Proposed) | The fix is prepared and checked, never pushed, and the report says the QA fleet is needed |
| Every check passes, but the person has not reviewed the code | Not pushed. The round waits at `**Push:** 🟡 Awaiting code review` |
| Someone pushed to the pull request's branch during the round | The push is refused, nothing is overwritten, and the next round reads the branch again |
| The pull request's branch also holds another ticket's commit | Not pushed (a fix-up commit holds only the ticket's own files, [UC-F5-13](../../f05-tickets/use-cases/uc-f5-13-fix-a-finished-ticket-on-its-open-pull-request.md)). Reported |
| The pull request was merged or closed during the round | The round is dropped, its worktrees removed |

## 📍 Applies to

- [📝 UC-F6-09](../use-cases/uc-f6-09-fix-a-pull-request-s-simple-comments.md)
- [📝 UC-F6-08](../use-cases/uc-f6-08-babysit-the-open-pull-requests-on-a-schedule.md)
- [🗃️ E-F6-04](../data/e-f6-04-pull-request-watch.md)
- [🗃️ E-F5-01](../../f05-tickets/data/e-f5-01-ticket.md)
- [🗃️ E-F5-03](../../f05-tickets/data/e-f5-03-run-journal.md)

## 🚧 Exceptions

None. A person who fixes a comment by hand, in their own session, works under the same ticket rules as any other change.

## 🎛️ Configurable

No. The QA fleet's own settings stay under `qa` ([F8](../../f08-qa-persona-fleet/README.md)), and a workflow pack may add checks to a fix round, never remove one.

## ❓ Open questions

None. The owner decided on 2026-12-29 to keep the person's code review before the push: a fix pushed without it is the option not taken in [D60](../../../06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md).

---

⬅️ [BR-F6-08 Only the comments of the team's people are acted on](br-f6-08-only-the-comments-of-the-team-s-people-are-acted-on.md) · ⬆️ [Up](README.md) · ➡️ [BR-F6-10 A release is optional, and reached when its step is reached](br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md)
