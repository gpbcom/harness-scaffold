🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 👥 [F9 Team collaboration](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F9-02 Join a project already on the harness

# 📝 UC-F9-02 Join a project already on the harness

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A newcomer joins a project already on the harness: they install `hscaffold`, clone, store their own credentials and check with `hscaffold doctor` that they are ready.

## 👤 Personas

[U02 Developer](../../../01-users/personas/u02-developer.md), [U01 Team lead](../../../01-users/personas/u01-team-lead.md).

## 🎯 Goal

The newcomer can claim and run a ticket from their own machine, with their own identity and no shared secret ([D27](../../../06-decisions/product/d27-several-people-work-with-the-tool.md)).

## ⚡ Trigger

The lead has added the newcomer to `team.people` ([UC-F9-01](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-01-name-the-people-of-the-project-and-their-roles.md)) and told them to clone the repository.

## ⏰ Frequency

Once per person per machine.

## 🛫 Preconditions

- The newcomer is in `team.people` and has an account on the Git host and the project-management tool.
- The newcomer can create a token on each tool.

## 🛬 Postconditions

- **Success:** the newcomer's keyring holds their credentials, their personal settings exist, and `hscaffold doctor` shows them ready, with their person and roles.
- **Failure:** `doctor` says what is missing and the command to fix it. Nothing shared is changed.

## 👣 Main flow

1. The newcomer installs `hscaffold` by a channel of [D17](../../../06-decisions/distribution/d17-install-channels.md) (binary, PyPI, Homebrew, winget or script) and clones the repository.
2. They run `hscaffold doctor`.
3. `doctor` reads `harness.yaml`, finds no credential for the Git host, and prints the command: `hscaffold credentials set github`.
4. They run it and paste their token, which is not echoed ([REQ-T08-01](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md)).
5. They run `hscaffold doctor` again. It finds the account, matches it to `ben` in `team.people`, and records `team.me: ben` in their personal settings ([E-F9-05](../../../02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md)).
6. `doctor` checks the same for the project-management tool, the AI coding tool and the language pack toolchain.
7. It prints the report with the person and roles ([S-F3-02](../../../02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md) with a team block, Proposed) and says `Ready. Next: hscaffold board`.

## 🛤️ Alternative flows

- **2a. Global AI tool scope.** The newcomer chooses the global scope for their AI coding tool files ([UC-F3-03](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md)), recorded in their personal settings.
- **4a. CI or a container.** The credential is an environment variable, and nothing is stored ([REQ-T08-02](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md)).
- **5a. Several accounts.** The credential matches more than one person: `doctor` asks which one, in a terminal, and `team.me` is the answer.

## 🚨 Error flows

- **3a. Token refused.** `doctor` names the adapter and the scopes the token needs, and prints no secret ([REQ-T08-05](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)).
- **5b. The account is in no `team.people` entry.** `doctor` says so, names the lead's command (`hscaffold team add`) and stops the claim.
- **6a. A tool is missing.** `doctor` names it and the install command for the platform.
- **7a. The keyring is unavailable (a server with no desktop).** `doctor` says to use the environment variable instead.

## 📏 Business rules

[BR-F9-06](../../../02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md), [BR-F9-02](../../../02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md).

## 🗃️ Entities

[E-F9-01](../../../02-functional/f09-team-collaboration/data/e-f9-01-person.md), [E-F9-05](../../../02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md).

## 🎛️ Commands and configuration

- `hscaffold credentials set <adapter>`, `hscaffold doctor`, `hscaffold team whoami` (Proposed).
- `harness.yaml`: `team.people` (read). Personal settings: `team.me`.

## 📁 Files written

The operating system's keyring entry, and the personal settings file in the user's scope ([E-F9-05](../../../02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md)). Nothing in the repository.

## 🪛 Adapters involved

Git host, project-management and AI coding tool adapters (each checks its own credential), the language packs (toolchain check).

## 🤖 AI involvement

None: an agent never stores or reads a credential ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md), [REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).

## 🖥️ Terminal screens

[S-F3-02](../../../02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md) (the `doctor` report, with the team block).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Clone and install hscaffold"] --> B["hscaffold doctor"]
    B --> C{"Credential for the host?"}
    C -->|"no"| D["credentials set"]
    D --> E{"Token accepted?"}
    E -->|"no"| X1["Error: token refused"]
    E -->|"yes"| B2["doctor again"]
    C -->|"env var"| B2
    C -->|"yes"| B2
    B2 --> F{"Account in team.people?"}
    F -->|"no"| X2["Error: not in the team"]
    F -->|"several people"| G["Alternative: choose the person"]
    G --> H
    F -->|"yes"| H["Write team.me"]
    H --> I{"Keyring available?"}
    I -->|"no"| X3["Error: use an env var"]
    I -->|"yes"| J{"Tools present?"}
    J -->|"no"| X4["Error: tool missing"]
    J -->|"yes"| K["Ready"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor New as Newcomer
    participant HS as hscaffold
    participant EN as Engine
    participant KR as Keyring
    participant GH as Git host adapter
    New->>HS: doctor
    HS->>KR: read host credential
    KR-->>HS: none
    HS-->>New: run hscaffold credentials set github
    New->>HS: credentials set github
    HS->>KR: store token
    New->>HS: doctor
    HS->>GH: who is this account
    GH-->>EN: ben-r
    EN-->>HS: person ben, roles developer
    HS-->>New: Ready
```

## ☑️ Acceptance criteria

1. Given a clone and no credential, when `doctor` runs, then it prints `hscaffold credentials set <adapter>` and exits non-zero.
2. Given a valid token stored, when `doctor` runs, then it prints the person and roles and exits zero.
3. Given a token of an account that is not in `team.people`, when `doctor` runs, then it says so and the claim is refused.
4. Given an environment variable for the token, when `doctor` runs, then no keyring entry is written.
5. Given `doctor` run on Windows, macOS and Linux, then the keyring backend of each system is used.
6. Given the log folder after the run, when searched for the token, then nothing is found.

## 🎚️ Non-functional notes

- Under a minute from install to ready, on a normal connection.
- No secret is printed, logged or put in an error message.
- The report uses plain text when there is no TTY.

## 📝 Related use cases

[UC-F9-01](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-01-name-the-people-of-the-project-and-their-roles.md), [UC-F9-03](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md), [UC-F3-05](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md) (diagnose an installation), [UC-F3-03](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md).

## ❓ Open questions

None.

---

⬅️ [UC-F9-01 Name the people of the project and their roles](uc-f9-01-name-the-people-of-the-project-and-their-roles.md) · ⬆️ [Up](README.md) · ➡️ [UC-F9-03 Claim a ticket](uc-f9-03-claim-a-ticket.md)
