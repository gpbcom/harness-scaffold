🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 👥 [F9 Team collaboration](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F9-02 Only the people named for an approval may give it

# 📏 BR-F9-02 Only the people named for an approval may give it

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

An approval is given only by a person who holds a role named for it in `team.approvers`: the approval of a plan, of a push, and of a release.

## 💭 Why

SimpleERP's person approves everything, because there is one. In a team, the one who builds is not always the one who decides. An agent never approves ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)), and a developer who is not named for releases must not release. The named people are in the shared configuration, so every machine reads the same answer ([D27](../../../06-decisions/product/d27-several-people-work-with-the-tool.md)).

## 🔎 Examples

| Case | Result |
|---|---|
| Ana holds `lead`, and `team.approvers.plan` is `[lead]` | Her approval of a plan counts |
| Ben holds only `developer` and approves a plan | Refused, the ticket does not move, the line names the roles that may |
| A hand-written `**Plan:** 🟢 Approved` by Ben | The next run reads the identity of the machine, finds Ben, and refuses |
| The release asks `team.approvers.release` | Only a `release-manager` approves it |
| An agent writes the approval line | Refused ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)) |
| `team.approvers.push` names a role nobody holds | `hscaffold doctor` reports it, and the push waits (Proposed) |
| A one-person project | The one person holds every role, so nothing changes from F5 |

## 📍 Applies to

- [📝 UC-F9-05](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md)
- [📝 UC-F9-01](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-01-name-the-people-of-the-project-and-their-roles.md)
- [📝 UC-F5-03](../../../02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)
- [📝 UC-F5-07](../../../02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md)
- [📝 UC-F6-06](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md)
- [🗃️ E-F9-02](../../../02-functional/f09-team-collaboration/data/e-f9-02-role.md)
- [🗃️ E-F9-04](../../../02-functional/f09-team-collaboration/data/e-f9-04-approval.md)

## 🚧 Exceptions

None for the approval itself. A project may name the author of a ticket as an approver of its own plan, which is the default for a one-person project; a team that wants a second pair of eyes names different roles for planning and for review (Proposed).

## 🎛️ Configurable

Yes: who holds which role is `team.people`, and which roles approve what is `team.approvers`, both in `harness.yaml` and changed by pull request ([BR-F9-05](../../../02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md)). The three kinds (`plan`, `push`, `release`) are fixed. The key names are Proposed.

## ❓ Open questions

None.

---

⬅️ [BR-F9-01 One person per ticket at a time](br-f9-01-one-person-per-ticket-at-a-time.md) · ⬆️ [Up](README.md) · ➡️ [BR-F9-03 Every approval records who gave it and when](br-f9-03-every-approval-records-who-gave-it-and-when.md)
