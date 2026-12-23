🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 👥 [F9 Team collaboration](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F9-02 Role

# 🗃️ E-F9-02 Role

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

A role names what a group of people may do: which approvals they may give and whether they may take a ticket over. The engine needs it to answer "may this person approve this" without naming a person in each rule ([BR-F9-02](../../../02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md)).

## 🏷️ Fields

Under `team.roles` and `team.approvers` in `harness.yaml`. Key names are Proposed.

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `name` | string | yes | Lower case letters, digits and `-`, unique | `lead` |
| `description` | string | no | One line shown by `hscaffold team list` | `Approves plans and releases` |
| `approvers.plan` | list of role `name` | yes | The roles that approve a plan ([UC-F5-03](../../../02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)). Under `team.approvers` | `["lead"]` |
| `approvers.push` | list of role `name` | yes | The roles that approve a push after the code review ([UC-F5-07](../../../02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md)) | `["lead", "reviewer"]` |
| `approvers.release` | list of role `name` | yes | The roles that approve a release ([UC-F6-06](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md)) | `["release-manager"]` |
| `take-over` | boolean | no | Whether the role may take a claim over. Default `false`, `true` for `lead` | `true` |

## 🧬 Relations

- Held by people of [E-F9-01](../../../02-functional/f09-team-collaboration/data/e-f9-01-person.md).
- Named by the approvals of [E-F9-04](../../../02-functional/f09-team-collaboration/data/e-f9-04-approval.md), which record the role that made the approval valid.
- Applied by [BR-F9-02](../../../02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md) and [BR-F9-01](../../../02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md).

## ♻️ Lifecycle

Defined, used, retired. A role is retired by removing it from every person and every list of approvers in one pull request. A role that is listed in `team.approvers` and held by nobody is a `hscaffold doctor` error (Proposed).

## 📍 Where it is stored

Project scope, shared: `harness.yaml`, changed only by pull request ([BR-F9-05](../../../02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md)). Never in the personal scope.

## 🛂 Format and validation

YAML, validated when `harness.yaml` is read. A role name that no person holds, an unknown role in a list of approvers, or an approval kind that is not `plan`, `push` or `release` is reported with the key and the line. With no `team` section, the engine behaves as for one person: the person who runs the command holds every role (Proposed).

## 🔗 Used by

[UC-F9-01](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-01-name-the-people-of-the-project-and-their-roles.md), [UC-F9-05](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md), [UC-F9-06](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-06-hand-a-ticket-over-to-another-person.md), [UC-F9-08](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-08-change-the-shared-configuration-through-a-pull-request.md).

## ❓ Open questions

None.

---

⬅️ [E-F9-01 Person](e-f9-01-person.md) · ⬆️ [Up](README.md) · ➡️ [E-F9-03 Claim](e-f9-03-claim.md)
