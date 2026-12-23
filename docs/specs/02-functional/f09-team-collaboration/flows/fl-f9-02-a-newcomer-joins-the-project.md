🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 👥 [F9 Team collaboration](../README.md) › 🔀 [Flows](README.md) › 🔀 FL-F9-02 A newcomer joins the project

# 🔀 FL-F9-02 A newcomer joins the project

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A newcomer joins the project: the lead names them, they install the tool and clone, store their own credentials, check with `doctor`, and claim their first ticket.

## 👤 Personas

[U01 Team lead](../../../01-users/personas/u01-team-lead.md), [U02 Developer](../../../01-users/personas/u02-developer.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Lead adds the person by pull request"] --> B{"Merged?"}
    B -->|"no"| X1["Error: review waits"]
    B -->|"yes"| C["Newcomer installs hscaffold and clones"]
    C --> D["credentials set for each adapter"]
    D --> E{"Token accepted?"}
    E -->|"no"| X2["Error: token refused, retry"]
    E -->|"yes"| F["hscaffold doctor"]
    F --> G{"Account in team.people?"}
    G -->|"no"| X3["Error: ask the lead"]
    G -->|"yes"| H{"All checks pass?"}
    H -->|"no"| X4["Error: fix what doctor lists"]
    X4 --> F
    H -->|"yes"| I["Ready"]
    I --> J["board --team, then ticket claim"]
    D -->|"CI or a container"| K["Alternative: environment variables"]
    K --> F
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Lead
    actor New as Newcomer
    participant HS as hscaffold
    participant KR as Keyring
    participant GH as Git host adapter
    Lead->>GH: pull request adds Ben
    GH-->>Lead: merged
    New->>HS: install and clone
    New->>HS: credentials set github
    HS->>KR: store token
    New->>HS: doctor
    HS->>GH: who is this account
    GH-->>HS: ben-r, person ben
    HS-->>New: Ready
    New->>HS: board --team
    New->>HS: ticket claim T6.12
```

## 👣 Steps

1. The lead adds the newcomer to `team.people` and opens the pull request ([UC-F9-01](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-01-name-the-people-of-the-project-and-their-roles.md), [UC-F9-08](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-08-change-the-shared-configuration-through-a-pull-request.md)).
2. Once merged, the newcomer installs `hscaffold` and clones the repository ([UC-F9-02](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-02-join-a-project-already-on-the-harness.md)).
3. They store their credentials in their own keyring, or as environment variables in CI ([BR-F9-06](../../../02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md)).
4. They run `hscaffold doctor`, which matches their account to their person, and records it in their personal settings ([E-F9-05](../../../02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md)).
5. They look at the team's work with `hscaffold board --team` ([UC-F9-07](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-07-see-everyone-s-work-in-progress.md)).
6. They claim a ticket ([UC-F9-03](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md)) and start as in [FL-F9-01](../../../02-functional/f09-team-collaboration/flows/fl-f9-01-two-people-work-the-same-phase.md).

## 🚨 Errors

- **The pull request is not merged.** The newcomer is not yet in the shared file: `doctor` says so.
- **A token refused.** `doctor` names the adapter and the scopes needed, and prints no secret.
- **The account matches no person.** The newcomer asks the lead, who corrects the account by pull request.
- **No keyring on the machine.** `doctor` suggests the environment variable.
- **A tool missing.** `doctor` prints the install command for the platform.

## ❓ Open questions

None.

---

⬅️ [FL-F9-01 Two people work the same phase](fl-f9-01-two-people-work-the-same-phase.md) · ⬆️ [Up](README.md)
