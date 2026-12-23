🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 👥 [F9 Team collaboration](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F9-06 Each person keeps their own credentials and personal settings

# 📏 BR-F9-06 Each person keeps their own credentials and personal settings

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Credentials and personal settings stay with each person, on their machine, and are never written to the shared configuration, the repository or a log.

## 💭 Why

A token in `harness.yaml` would give its owner's rights to everyone who clones. A personal preference (a colour, a CPU limit) in the shared file would give every person the settings of the last one who committed. [BR-F1-06](../../../02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md) already forbids credentials in `harness.yaml`. This rule adds the personal settings and the team's side of it ([D19](../../../06-decisions/technical/d19-os-keyring-and-environment-variables.md), [D27](../../../06-decisions/product/d27-several-people-work-with-the-tool.md)).

## 🔎 Examples

| Case | Result |
|---|---|
| Ben stores a GitHub token with `hscaffold credentials set github` | It goes to his operating system's keyring |
| In CI, `HSCAFFOLD_GITHUB_TOKEN` is set | The variable wins over the keyring |
| `harness.yaml` holds a field that looks like a token | Refused at load ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)) |
| Ben sets `orchestrator.max-agents` to 2 in his personal settings | Applies on his machine only |
| Ben sets `team.approvers.plan` in his personal settings | Refused: a shared key cannot be set personally (Proposed) |
| Two people use the same machine | Each has their own user account, keyring and personal file |

## 📍 Applies to

- [📝 UC-F9-02](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-02-join-a-project-already-on-the-harness.md)
- [📝 UC-F9-08](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-08-change-the-shared-configuration-through-a-pull-request.md)
- [🗃️ E-F9-05](../../../02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md)
- [🗃️ E-F9-01](../../../02-functional/f09-team-collaboration/data/e-f9-01-person.md)
- [🔀 FL-F9-02](../../../02-functional/f09-team-collaboration/flows/fl-f9-02-a-newcomer-joins-the-project.md)

## 🚧 Exceptions

None. The global scope of an AI coding tool ([D24](../../../06-decisions/product/d24-project-or-global-scope.md)) is already personal and is never read for a shared rule.

## 🎛️ Configurable

No. Which keys a person may set in their personal file is a closed list, in [E-F9-05](../../../02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md) (Proposed).

## ❓ Open questions

None.

---

⬅️ [BR-F9-05 The shared configuration changes only through a pull request](br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md) · ⬆️ [Up](README.md) · ➡️ [BR-F9-07 A claim left idle is released after a set time](br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md)
