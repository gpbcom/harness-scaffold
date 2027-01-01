🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 👥 [F9 Team collaboration](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F9-08 Change the shared configuration through a pull request

# 📝 UC-F9-08 Change the shared configuration through a pull request

**Status:** ✅ specified

**Built:** ⬜ not yet: `git.branch-prefixes`, `git.pull-request.labels`, `hscaffold team`.

## 📑 Summary

A person changes the shared configuration, such as the people, the roles or a rule, on a branch and publishes it as a pull request that a named reviewer merges.

## 👤 Personas

[U01 Team lead](../../../01-users/personas/u01-team-lead.md), [U04 Platform engineer](../../../01-users/personas/u04-platform-engineer.md), [U02 Developer](../../../01-users/personas/u02-developer.md).

## 🎯 Goal

The change reaches everyone only after someone else saw it ([BR-F9-05](../../../02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md)), and no personal setting or credential travels with it ([BR-F9-06](../../../02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md)).

## ⚡ Trigger

An edit of `harness.yaml` or of the overrides folder, followed by `hscaffold board publish`, or a command such as `hscaffold team add` that wrote the change.

## ⏰ Frequency

A few times a month per project.

## 🛫 Preconditions

- The change is on a branch with a `git.branch-prefixes` prefix, not on the development branch.
- The person has a Git host credential that may open a pull request.

## 🛬 Postconditions

- **Success:** a pull request is open, validated by CI, waiting for a reviewer. Once merged, `hscaffold upgrade` or the next pull brings it to each clone.
- **Failure:** nothing is pushed.

## 👣 Main flow

1. The lead edits `harness.yaml` on `feature/team-add-ben`.
2. They type `hscaffold board publish --title "Team: add Ben"` ([UC-F6-04](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md)).
3. The engine validates `harness.yaml` ([REQ-T01-02](../../../03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md)).
4. It checks that no credential and no personal key is in the change ([BR-F9-06](../../../02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md)).
5. It pushes the branch and opens the pull request through the Git host adapter.
6. It leaves the pull request without the `automerge` label, because the change touches `team` or `rules`.
7. It prints the pull request address and who may review it.
8. A named reviewer reads and merges the pull request. CI runs the configuration check first.

## 🛤️ Alternative flows

- **2a. A change outside `team` and `rules`.** For other keys (for example `orchestrator.report-interval-s`), the pull request carries the `automerge` label (`git.automerge-label`), as in [UC-F6-04](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md).
- **2b. An override.** A change to the overrides folder ([UC-F3-02](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md)) follows the same path.
- **8a. The reviewer asks for changes.** The lead amends the branch and pushes again, and the same pull request is updated.

## 🚨 Error flows

- **3a. The file is invalid.** The command prints the key and the line, and pushes nothing.
- **4a. A credential or a personal key is found.** The command refuses and names the line ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
- **1a. The change is on the development branch.** Refused by the hook ([BR-F6-01](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)).
- **5a. The host refuses.** The reason is printed and the branch stays local.
- **8b. The author is the only approver.** The pull request is not merged by its author, and `hscaffold doctor` reports the project.

## 📏 Business rules

[BR-F9-05](../../../02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md), [BR-F9-06](../../../02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md), [BR-F6-01](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md).

## 🗃️ Entities

[E-F9-01](../../../02-functional/f09-team-collaboration/data/e-f9-01-person.md), [E-F9-02](../../../02-functional/f09-team-collaboration/data/e-f9-02-role.md), [E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md), [E-F9-05](../../../02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md).

## 🎛️ Commands and configuration

- `hscaffold board publish`, `hscaffold team add`, `hscaffold doctor`.
- `harness.yaml`: `git.branch-prefixes`, `git.automerge-label`, `git.pull-request.labels`, `team.*`.

## 📁 Files written

`harness.yaml` or the overrides folder, on a branch. Nothing in the user's scope.

## 🪛 Adapters involved

Git host adapter (push, pull request, labels, code owners).

## 🤖 AI involvement

An agent may draft the change and the pull request description. It never merges it, never removes a label and never approves it ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).

## 🖥️ Terminal screens

None: the command prints the pull request address.

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Edit harness.yaml on a branch"] --> B{"On the development branch?"}
    B -->|"yes"| X1["Error: refused by the hook"]
    B -->|"no"| C["board publish"]
    C --> D{"File valid?"}
    D -->|"no"| X2["Error: key and line shown"]
    D -->|"yes"| E{"Credential or personal key in it?"}
    E -->|"yes"| X3["Error: refused"]
    E -->|"no"| F["Push and open the pull request"]
    F --> G{"Host accepts?"}
    G -->|"no"| X4["Error: branch stays local"]
    G -->|"yes"| H{"Touches team or rules?"}
    H -->|"yes"| I["No automerge label, wait for a reviewer"]
    H -->|"no"| J["Alternative: automerge label"]
    I --> K{"Reviewer is not the author?"}
    K -->|"no"| X5["Error: not merged by its author"]
    K -->|"yes"| L["Merged and brought to every clone"]
    J --> L
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Lead
    participant HS as hscaffold
    participant EN as Engine
    participant GH as Git host adapter
    actor Rev as Reviewer
    Lead->>HS: board publish --title Team add Ben
    HS->>EN: validate harness.yaml
    EN-->>HS: valid, no credential
    HS->>GH: push branch and open pull request
    GH-->>Lead: pull request address
    Rev->>GH: review and merge
    GH-->>Lead: merged
```

## ☑️ Acceptance criteria

1. Given a valid change on a feature branch, when `board publish` runs, then a pull request is open and carries no `automerge` label when it touches `team`.
2. Given a token in the change, when `board publish` runs, then it is refused and the line is named.
3. Given an invalid `harness.yaml`, when it runs, then nothing is pushed.
4. Given a commit on the development branch, when attempted, then the hook refuses.
5. Given a change to `orchestrator.report-interval-s` only, when published, then the pull request carries the label.
6. Given the three systems, when run, then the same branch and request are produced.

## 🎚️ Non-functional notes

- The validation runs before any network call.
- The pull request holds no personal path or machine name.
- A generated file edited by hand is a drift, reported by `hscaffold doctor` ([UC-F3-04](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md)).

## 📝 Related use cases

[UC-F9-01](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-01-name-the-people-of-the-project-and-their-roles.md), [UC-F6-04](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md), [UC-F3-02](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md), [UC-F3-04](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md).

## ❓ Open questions

None.

---

⬅️ [UC-F9-07 See everyone's work in progress](uc-f9-07-see-everyone-s-work-in-progress.md) · ⬆️ [Up](README.md)
