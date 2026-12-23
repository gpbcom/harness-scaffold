🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🌿 [T3 Git host adapters](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T03-07 The person behind each account

# 📌 REQ-T03-07 The person behind each account

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The Git host adapters must know the person behind each account: they must report which account a credential belongs to and whether it is a person or an automation, and match an account to a person named in `harness.yaml`.

## 💭 Why

[D27](../../../06-decisions/product/d27-several-people-work-with-the-tool.md) and [D44](../../../06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md): several people work on one project, a ticket is assigned to a verified account and never to a guess, each claim and each approval records who gave it ([F9](../../../02-functional/f09-team-collaboration/README.md)), and an approval by an automation's account must be refused ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)). The engine cannot tell who a token is without the host.

## ☑️ Acceptance criteria

1. Given a credential, when `current_account()` is asked, then the adapter returns the account's login, its display name and its kind (person or automation), with no token in the answer.
2. Given `team.people` in `harness.yaml` (Proposed) with a Git account for each person, when an account is resolved, then the person is returned, or none when the account is not named.
3. Given an account that is not named in `team.people`, when it gives an approval, then the approval is refused and the message names the account ([BR-F9-02](../../../02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md)).
4. Given a pull request, when its approvals are read, then each carries the account that gave it and the time.
5. Given plain Git, when the account is asked, then it is never read from the Git user name and email of the clone: it is the handle the person stated once with `hscaffold whoami --set <handle>` (Proposed), a handle among `team.people`, kept in their personal settings ([E-F9-05](../../../02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md)), and until it is stated the account is unknown and the engine asks ([D44](../../../06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)).
6. Given two people on two machines, when each runs `current_account()`, then each gets their own account from their own credential ([UC-F9-04](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md)).
7. Given a CI run, when the account is asked, then it is the verified actor of the run, an automation account never becomes an assignee, and the run works on a ticket already assigned to a person ([D44](../../../06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), [BR-F5-11](../../../02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md)).

## 📊 Measure

Approvals with a recorded account: 100 %. Answers of `current_account()` that hold a token: 0. Accounts read from `git config`: 0.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[F9](../../../02-functional/f09-team-collaboration/README.md), [F6](../../../02-functional/f06-board-gitflow-and-release/README.md) (claims shown on the board), [F5](../../../02-functional/f05-tickets/README.md) (who approves a plan and a push).

## 🧪 Tests

`tests/contract/` calls `current_account` and `find_account` on each adapter's recorded API, and on plain Git with a configured user, which must not be read, and with `whoami --set`. Run on the three systems ([P6](../../../00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md), ticket T6.08).

## ❓ Open questions

None.

---

⬅️ [REQ-T03-06 The CI pipeline of each host](req-t03-06-the-ci-pipeline-of-each-host.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T03-08 Pipelines of projects with images, an API or front ends](req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md)
