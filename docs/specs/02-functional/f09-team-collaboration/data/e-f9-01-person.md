🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 👥 [F9 Team collaboration](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F9-01 Person

# 🗃️ E-F9-01 Person

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

A person is one member of the project's team: an identifier, a name, the accounts on the Git host and the project-management tool, and the roles held. The engine needs it to find who is behind an account, to check an approval ([BR-F9-02](../../../02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md)), to show who works on what ([UC-F9-07](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-07-see-everyone-s-work-in-progress.md)) and to answer "who may" in the start rule and the claim.

## 🏷️ Fields

The key names are Proposed. They sit under `team.people` in `harness.yaml`.

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `id` | string | yes | Lower case letters, digits and `-`, unique in the project. Never changes | `ana` |
| `name` | string | yes | The name shown on screens and in approval records | `Ana Martin` |
| `git-account` | string | yes | The login of the person on the Git host (`git.host`). Unique | `ana-martin` |
| `pm-account` | string | no | The login or account id on the project-management tool. Defaults to `git-account` | `ana.martin@example.org` |
| `roles` | list of role `name` | yes | At least one. Each is defined in `team.roles` ([E-F9-02](../../../02-functional/f09-team-collaboration/data/e-f9-02-role.md)) | `["lead", "developer"]` |
| `email` | string | no | Used to match a commit on a host with no account lookup. Not a credential | `ana@example.org` |
| `active` | boolean | no | Default `true`. A person who left stays in the file with `false`, so past approvals keep their name | `true` |

## 🧬 Relations

- Holds roles of [E-F9-02](../../../02-functional/f09-team-collaboration/data/e-f9-02-role.md).
- Is the holder of a claim of [E-F9-03](../../../02-functional/f09-team-collaboration/data/e-f9-03-claim.md), and the author of an approval of [E-F9-04](../../../02-functional/f09-team-collaboration/data/e-f9-04-approval.md).
- Has one set of personal settings and credentials, which are not in this entity ([E-F9-05](../../../02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md)).
- Is shown as the `assignee` of a board item ([E-F6-01](../../../02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md)).

## ♻️ Lifecycle

| State | Meaning | Moved by |
|---|---|---|
| Listed | In `team.people` with `active: true` | A pull request that adds the person ([UC-F9-01](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-01-name-the-people-of-the-project-and-their-roles.md)) |
| Left | `active: false`: cannot claim or approve; past records stay | A pull request |
| Removed | Deleted from the file. Refused while a claim or an open ticket names the person | A pull request, once the claims are released |

## 📍 Where it is stored

- **Project scope, shared:** `harness.yaml`, `team.people`, changed only by pull request ([BR-F9-05](../../../02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md)).
- **Machine scope:** only the choice of who the machine's user is, in the personal settings (`team.me`, see [E-F9-05](../../../02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md)). Never in the shared file.

## 🛂 Format and validation

YAML, validated by a model of the engine when `harness.yaml` is read ([REQ-T01-02](../../../03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md)). A duplicate `id` or `git-account`, an unknown role, a person with no role, or a field that is not listed is reported with the file, the line and the person, and the command stops before it writes. A `git-account` the adapter cannot find on the host is a warning in `hscaffold doctor`, and an error when the person approves ([REQ-T03-07](../../../03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md)).

## 🔗 Used by

[UC-F9-01](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-01-name-the-people-of-the-project-and-their-roles.md), [UC-F9-02](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-02-join-a-project-already-on-the-harness.md), [UC-F9-03](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), [UC-F9-05](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md), [UC-F9-07](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-07-see-everyone-s-work-in-progress.md), [UC-F9-08](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-08-change-the-shared-configuration-through-a-pull-request.md), [FL-F9-02](../../../02-functional/f09-team-collaboration/flows/fl-f9-02-a-newcomer-joins-the-project.md).

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [E-F9-02 Role](e-f9-02-role.md)
