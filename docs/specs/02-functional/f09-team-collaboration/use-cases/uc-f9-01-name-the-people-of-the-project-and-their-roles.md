🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 👥 [F9 Team collaboration](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F9-01 Name the people of the project and their roles

# 📝 UC-F9-01 Name the people of the project and their roles

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

The team lead names the people of the project, matches each to their Git host account and gives them roles, so that approvals and claims know who may do what.

## 👤 Personas

[U01 Team lead](../../../01-users/personas/u01-team-lead.md), [U04 Platform engineer](../../../01-users/personas/u04-platform-engineer.md).

## 🎯 Goal

`harness.yaml` lists every person with their accounts and roles, and says which roles approve plans, pushes and releases ([D27](../../../06-decisions/product/d27-several-people-work-with-the-tool.md)).

## ⚡ Trigger

The lead runs `hscaffold team add <id>` (Proposed), or edits `team.people` by hand and publishes it ([UC-F9-08](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-08-change-the-shared-configuration-through-a-pull-request.md)).

## ⏰ Frequency

Once at set-up, then each time someone joins, leaves or changes role. Rarely more than once a month per project.

## 🛫 Preconditions

- A project with `harness.yaml` ([E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md)) and a Git host configured.
- The lead holds a credential that can read accounts on the host ([REQ-T03-07](../../../03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md)).
- The lead holds a role that may approve the `config` change, or the pull request will wait for one ([BR-F9-05](../../../02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md)).

## 🛬 Postconditions

- **Success:** `team.people`, `team.roles` and `team.approvers` are on a branch with a pull request, validated. Once merged, every clone reads them.
- **Failure:** nothing is written, and the message names the unknown account or role.

## 👣 Main flow

1. The lead types `hscaffold team add ben --git-account ben-r --roles developer`.
2. `hscaffold` reads `harness.yaml` and checks that `ben` is new.
3. It asks the Git host adapter for the account `ben-r` and shows the name the host holds.
4. It checks every role against `team.roles`.
5. It writes the person to `team.people` on a `feature/` branch.
6. It validates the whole `team` section: each approval kind has a role, each role is held.
7. It shows the people table ([S-F9-01](../../../02-functional/f09-team-collaboration/screens/s-f9-01-who-works-on-what.md) in its list form) and the next step: publish the change.
8. The lead publishes it with `hscaffold board publish`, as in [UC-F9-08](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-08-change-the-shared-configuration-through-a-pull-request.md).

## 🛤️ Alternative flows

- **1a. First person.** On a project with no `team` section, `hscaffold team init` (Proposed) writes the lead with every role and the default approvers.
- **1b. Several people from a file.** `hscaffold team add --from people.yaml` (Proposed) adds many at once.
- **3a. Plain Git.** There is no account to look up, so the engine asks for the commit email, and says the match is by email.
- **5a. A person who leaves.** `hscaffold team remove ben` sets `active: false`, and refuses while Ben holds a claim ([E-F9-01](../../../02-functional/f09-team-collaboration/data/e-f9-01-person.md)).

## 🚨 Error flows

- **2a. The identifier exists.** The command names the line of the existing person and stops.
- **3b. The host does not know the account.** The command says so and writes nothing.
- **3c. The host is unreachable.** The command stops with the reason, and offers `--no-check` (Proposed), which writes the person and marks the match unchecked for `hscaffold doctor`.
- **4a. An unknown role.** The command lists the roles that exist.
- **6a. An approval kind with no holder.** The command stops: it would leave a plan nobody may approve.

## 📏 Business rules

[BR-F9-02](../../../02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md), [BR-F9-05](../../../02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md), [BR-F9-06](../../../02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md).

## 🗃️ Entities

[E-F9-01](../../../02-functional/f09-team-collaboration/data/e-f9-01-person.md), [E-F9-02](../../../02-functional/f09-team-collaboration/data/e-f9-02-role.md).

## 🎛️ Commands and configuration

- `hscaffold team add <id>`, `hscaffold team remove <id>`, `hscaffold team list`, `hscaffold team init` (all Proposed).
- `harness.yaml`: `team.people`, `team.roles`, `team.approvers` (Proposed; `team.approvers` is already named in [UC-F5-03](../../../02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)), `git.host`.

## 📁 Files written

`harness.yaml`, on a `feature/` branch. Nothing in the user's scope.

## 🪛 Adapters involved

The Git host adapter (look up an account, [REQ-T03-07](../../../03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md)); the project-management adapter, when `pm-account` differs ([REQ-T04-07](../../../03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)).

## 🤖 AI involvement

An agent may draft the people list from the repository's code owners file and the commit history (Proposed). It never publishes the change and never approves it ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).

## 🖥️ Terminal screens

[S-F9-01](../../../02-functional/f09-team-collaboration/screens/s-f9-01-who-works-on-what.md) (list form).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["hscaffold team add"] --> B{"Id is new?"}
    B -->|"no"| E1["Error: id exists"]
    B -->|"yes"| C{"Host knows the account?"}
    C -->|"unreachable"| E3["Error: host unreachable"]
    C -->|"unknown"| E2["Error: unknown account"]
    C -->|"yes"| D{"Roles exist?"}
    D -->|"no"| E4["Error: unknown role"]
    D -->|"yes"| F["Write the person on a branch"]
    F --> G{"Every approval kind has a holder?"}
    G -->|"no"| E5["Error: no holder"]
    G -->|"yes"| H["Show the people table"]
    H --> I["Publish through a pull request"]
    A -->|"no team section"| J["Alternative: team init"]
    J --> F
    A -->|"plain Git"| K["Alternative: match by email"]
    K --> F
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Lead
    participant HS as hscaffold
    participant EN as Engine
    participant GH as Git host adapter
    Lead->>HS: team add ben --git-account ben-r
    HS->>EN: load harness.yaml
    EN->>GH: find account ben-r
    GH-->>EN: Ben R, found
    EN->>EN: check roles and approvers
    EN-->>HS: person written on a branch
    HS-->>Lead: people table and next step
```

## ☑️ Acceptance criteria

1. Given a project with one person, when the lead adds `ben` with a known account and a known role, then `team.people` holds two people and validation passes.
2. Given an account the stand-in host does not know, when `team add` runs, then it exits non-zero and writes nothing.
3. Given a role that does not exist, when `team add` runs, then the message lists the roles that exist.
4. Given the only holder of `release-manager` is removed, when `team remove` runs, then it is refused.
5. Given a person who holds a claim, when `team remove` runs, then it is refused and names the ticket.
6. Given Windows, macOS and Linux, when the command runs, then the YAML written is identical.

## 🎚️ Non-functional notes

- One host call per person; under 2 seconds on a normal connection.
- `team list` prints no email in the plain form unless `--emails` is given (Proposed).
- The change is validated before it is written, so a bad file never reaches the branch.

## 📝 Related use cases

[UC-F9-02](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-02-join-a-project-already-on-the-harness.md) (the newcomer's side), [UC-F9-08](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-08-change-the-shared-configuration-through-a-pull-request.md) (the pull request), [UC-F9-05](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md) (what the roles allow).

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [UC-F9-02 Join a project already on the harness](uc-f9-02-join-a-project-already-on-the-harness.md)
