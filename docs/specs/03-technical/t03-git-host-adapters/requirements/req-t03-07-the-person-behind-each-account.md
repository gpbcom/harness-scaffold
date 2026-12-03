🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🌿 [T3 Git host adapters](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T03-07 The person behind each account

# 📌 REQ-T03-07 The person behind each account

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## Statement

The Git host adapters must know the person behind each account: they must report which account a credential belongs to and whether it is a person or an automation, and match an account to a person named in `harness.yaml`.

## Why

[D27](../../../06-decisions/product/d27-several-people-work-with-the-tool.md): several people work on one project, each claim and each approval records who gave it ([F9](../../../02-functional/f09-team-collaboration/README.md)), and an approval by an automation's account must be refused ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)). The engine cannot tell who a token is without the host.

## Acceptance criteria

1. Given a credential, when `current_account()` is asked, then the adapter returns the account's login, its display name and its kind (person or automation), with no token in the answer.
2. Given `team.people` in `harness.yaml` (Proposed) with a Git account for each person, when an account is resolved, then the person is returned, or none when the account is not named.
3. Given an account that is not named in `team.people`, when it gives an approval, then the approval is refused and the message names the account ([BR-F9-02](../../../02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md)).
4. Given a pull request, when its approvals are read, then each carries the account that gave it and the time.
5. Given plain Git, when the account is asked, then the answer is the Git user name and email of the clone, marked unverified (Proposed).
6. Given two people on two machines, when each runs `current_account()`, then each gets their own account from their own credential ([UC-F9-04](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md)).

## Measure

Approvals with a recorded account: 100 %. Answers of `current_account()` that hold a token: 0.

## Priority

Should.

## Capabilities served

[F9](../../../02-functional/f09-team-collaboration/README.md), [F6](../../../02-functional/f06-board-gitflow-and-release/README.md) (claims shown on the board), [F5](../../../02-functional/f05-tickets/README.md) (who approves a plan and a push).

## Tests

`tests/contracts/` calls `current_account` and `find_account` on each adapter's recorded API, and on plain Git with a configured user. Run on the three systems ([P6](../../../00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md), ticket T6.08).

## Open questions

None.

---

⬅️ [REQ-T03-06 The CI pipeline of each host](req-t03-06-the-ci-pipeline-of-each-host.md) · ⬆️ [Up](README.md)
