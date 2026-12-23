🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🧰 [F1 Project setup](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F1-03 Choose the Git host and the project-management tool

# 📝 UC-F1-03 Choose the Git host and the project-management tool

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

The team lead chooses the Git host and the project-management tool of the project. The choices are saved; their adapters generate the CI file and the board settings.

## 👤 Personas

[U01](../../../01-users/personas/u01-team-lead.md).

## 🎯 Goal

The persona has a Git host and a project-management tool (or none), with the non-secret details each needs, held for the summary.

## ⚡ Trigger

The wizard reaches its Git host step, after [UC-F1-02](../../../02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md).

## ⏰ Frequency

Once per project.

## 🛫 Preconditions

- The languages are chosen ([UC-F1-02](../../../02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md)).
- The registry holds the Git host adapters ([D5](../../../06-decisions/product/d5-git-hosts-of-the-first-release.md)) and the project-management adapters ([D6](../../../06-decisions/product/d6-project-management-tools-of-the-first-release.md)).

## 🛬 Postconditions

- **Success:** `git.host` holds `github`, `gitlab`, `bitbucket` or `plain`, and `project-management.tool` holds `github-projects`, `jira`, `gitlab` or `none` (Proposed). Nothing is written.
- **Failure:** the answer is not kept and the persona stays on the step.

## 👣 Main flow

1. The tool lists the Git hosts of the registry: GitHub, GitLab, Bitbucket, and plain Git (no hosting features) ([S-F1-02](../../../02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md)). The default is GitHub (Proposed).
2. The persona picks one.
3. The tool asks the names of the main branch and the development branch, with `main` and `develop` as defaults (Proposed), saved as `git.main-branch` and `git.development-branch`.
4. The tool lists the project-management tools: GitHub Projects, Jira, GitLab issues and boards, and none. The default follows the host: GitHub Projects for GitHub, GitLab for GitLab, Jira for Bitbucket, none for plain Git (Proposed).
5. The persona picks one.
6. If the tool needs a site or a project, the tool asks it: for Jira, the site address and the project key (Proposed keys `project-management.site` and `project-management.project`). The tool never asks for a token ([BR-F1-06](../../../02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)).
7. The tool says that credentials are stored in the operating system's keyring or read from environment variables when the adapters first need them ([REQ-T08-01](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md), [REQ-T08-02](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md)).
8. The wizard moves to [UC-F1-04](../../../02-functional/f01-project-setup/use-cases/uc-f1-04-choose-the-ai-coding-tools-and-their-scope.md).

## 🛤️ Alternative flows

- **2a. Plain Git is chosen.** The project-management step offers only "none" and the tools that do not need the host (Jira) (Proposed).
- **4a. "None" is chosen.** The board and tickets are kept in the repository only, and step 6 is skipped.
- **Adapter not built yet.** The step says that the adapter and its CI file arrive in a later release, saves the choice, and the generation reports the step as skipped (Proposed, see the roadmap phase P2).

- **2d. The answer is already in `harness.yaml`.** The requirements interview of [UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md), which may come before `init`, may have written `git` and `project-management`. The step shows it pre-filled with the mark "from the interview" (Proposed) and, in a terminal, asks only "Keep it? [Y/n]"; with `--config` it is used without a question ([BR-F11-07](../../../02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md), [FL-F11-02](../../../02-functional/f11-requirements-interview/flows/fl-f11-02-from-the-technical-answers-to-the-project-setup.md)).

## 🚨 Error flows

- **3. A branch name is invalid.** The tool prints the rule (no spaces, no `..`, not empty) and asks again.
- **6. The site address is not a URL.** The tool names the field and shows an example.
- **Any. A value looks like a secret.** The tool refuses it and says tokens are never saved to `harness.yaml` ([BR-F1-06](../../../02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)).
- **Any. An adapter of the registry fails to describe itself.** The tool names the adapter, hides it, and continues with the others.

## 📏 Business rules

[BR-F1-02](../../../02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md), [BR-F1-06](../../../02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md).

## 🗃️ Entities

[E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md) (`git`, `project-management`).

## 🎛️ Commands and configuration

- `harness.yaml` keys: `git.host`, `git.main-branch`, `git.development-branch`, `project-management.tool`, `project-management.site`, `project-management.project` (Proposed).

## 📁 Files written

None at this step. The Git host adapter later renders the CI file (for GitHub, a workflow in `.github/workflows/`) in [UC-F1-07](../../../02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md).

## 🪛 Adapters involved

The Git host adapters [T03](../../../03-technical/t03-git-host-adapters/README.md) and the project-management adapters [T04](../../../03-technical/t04-project-management-adapters/README.md).

## 🤖 AI involvement

None: no agent runs, and no network call is made at this step.

## 🖥️ Terminal screens

[S-F1-02](../../../02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md), the Git host and project-management steps.

## 🔀 Flowchart

```mermaid
flowchart TD
    A["List Git hosts"] --> B["Persona picks a host"]
    B --> C["Ask branch names"]
    C --> D{"Branch names valid?"}
    D -- "No" --> E1["Print the rule, ask again"]
    E1 --> C
    D -- "Yes" --> F["List project-management tools"]
    F --> G["Persona picks a tool"]
    G --> H{"Tool is none?"}
    H -- "Yes" --> L["Hold the answers"]
    H -- "No" --> I{"Site or project needed?"}
    I -- "Yes" --> J["Ask site and project"]
    J --> K{"Value valid and not a secret?"}
    K -- "No" --> E2["Refuse, name the field"]
    E2 --> J
    K -- "Yes" --> L
    I -- "No" --> L
    L --> M["Say where credentials will live"]
    M --> N["Go to UC-F1-04"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Team lead
    participant H as hscaffold
    participant E as Engine
    participant G as Git host adapters
    participant M as Project-management adapters
    H->>E: Git host step
    E->>G: describe the adapters
    G-->>E: names, defaults, fields
    H->>P: S-F1-02
    P-->>H: host, branches
    H->>E: project-management step
    E->>M: describe the adapters
    M-->>E: names, fields
    H->>P: S-F1-02
    P-->>H: tool, site, project
    E->>E: refuse any secret-looking value
    E-->>H: hold the answers
```

## ☑️ Acceptance criteria

1. Given the registry holds the four Git hosts, when the step shows, then GitHub, GitLab, Bitbucket and plain Git are listed.
2. Given the host `gitlab`, when the next step shows, then the default tool is GitLab issues and boards.
3. Given the tool `jira`, when the persona gives a site and a project, then both are held and no token is asked.
4. Given a value typed into a site field that is a token, when the persona confirms, then the tool refuses it and names [BR-F1-06](../../../02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md).
5. Given plain Git, when the wizard ends, then `git.host` is `plain` and no CI file is planned.

## 🎚️ Non-functional notes

- The step makes no network call, so it runs offline.
- No token is typed in the terminal, so none can be echoed or kept in the shell history.

## 📝 Related use cases

Before: [UC-F1-02](../../../02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md). After: [UC-F1-04](../../../02-functional/f01-project-setup/use-cases/uc-f1-04-choose-the-ai-coding-tools-and-their-scope.md). Later: [UC-F3-07](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-07-add-or-remove-a-language-an-adapter-or-a-module.md).

## ❓ Open questions

None.

---

⬅️ [UC-F1-02 Choose the languages](uc-f1-02-choose-the-languages.md) · ⬆️ [Up](README.md) · ➡️ [UC-F1-04 Choose the AI coding tools and their scope](uc-f1-04-choose-the-ai-coding-tools-and-their-scope.md)
