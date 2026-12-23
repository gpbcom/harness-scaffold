🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 👥 [F9 Team collaboration](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F9-05 The shared configuration changes only through a pull request

# 📏 BR-F9-05 The shared configuration changes only through a pull request

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The shared configuration (`harness.yaml`, the overrides folder, and the people and roles in them) changes only through a pull request to the development branch, reviewed by a person named for it.

## 💭 Why

A shared file changed in one clone and pushed silently would change the rules for everyone: who approves, which branches are protected, which agents run. [BR-F6-01](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md) already forbids a commit to a long-lived branch. This rule names the files that every person shares, and says that the person who changes them is not the only one who sees the change ([D27](../../../06-decisions/product/d27-several-people-work-with-the-tool.md), [D15](../../../06-decisions/product/d15-managed-files-plus-overrides.md)).

## 🔎 Examples

| Case | Result |
|---|---|
| Ana adds Ben to `team.people` on a `feature/` branch and publishes it | A pull request is opened, and it waits for a reviewer |
| A commit of `harness.yaml` straight on the development branch | Refused by the hook and by the branch rule |
| Ben changes his own personal settings | No pull request: the file is not shared ([BR-F9-06](../../../02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md)) |
| A pull request that changes `team.approvers` is merged by its author | Refused if the author is the only approver named (Proposed) |
| A change to `harness.yaml` that fails validation | The pull request fails the configuration check in CI |

## 📍 Applies to

- [📝 UC-F9-08](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-08-change-the-shared-configuration-through-a-pull-request.md)
- [📝 UC-F9-01](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-01-name-the-people-of-the-project-and-their-roles.md)
- [🗃️ E-F9-01](../../../02-functional/f09-team-collaboration/data/e-f9-01-person.md)
- [🗃️ E-F9-02](../../../02-functional/f09-team-collaboration/data/e-f9-02-role.md)
- [🗃️ E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md)
- [📝 UC-F3-02](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md)

## 🚧 Exceptions

None. The first `hscaffold init` of a project writes `harness.yaml` before the host exists, and is the one change that needs no pull request.

## 🎛️ Configurable

The reviewers are the project's: its Git host's code owners or branch protection. `hscaffold doctor` reports when `harness.yaml` is not covered by one (Proposed). Whether the pull request carries the automerge label is a choice: by default a change to `team` and `rules` is published without it (Proposed).

## ❓ Open questions

None.

---

⬅️ [BR-F9-04 The start rule holds across every person's open tickets](br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md) · ⬆️ [Up](README.md) · ➡️ [BR-F9-06 Each person keeps their own credentials and personal settings](br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md)
