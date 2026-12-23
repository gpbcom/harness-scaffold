🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🧰 [F1 Project setup](../README.md) › 🔀 [Flows](README.md) › 🔀 FL-F1-01 Set up an empty project

# 🔀 FL-F1-01 Set up an empty project

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

From an empty folder to a working project with its harness: the wizard asks the choices, the summary is confirmed, `harness.yaml` is saved, the steps generate the skeleton and the harness with progress bars, and the done screen shows the next steps. A stop at any point is resumed.

## 👤 Personas

[U01](../../../01-users/personas/u01-team-lead.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["hscaffold init"] --> B["Welcome and machine check"]
    B --> C{"Git present, folder writable and accepted?"}
    C -- "No" --> X1["Stop: name the cause, folder unchanged"]
    C -- "Interrupted setup" --> R["Resume: UC-F1-09"]
    C -- "Yes" --> C2["Read answers from the interview, if any"]
    C2 --> D["Languages"]
    D --> E["Git host and project management"]
    E --> F["AI coding tools and scope"]
    F --> G["Modules"]
    G --> H["Summary"]
    H --> I{"Confirmed?"}
    I -- "Edit" --> D
    I -- "No or Ctrl+C" --> X2["Stop: nothing written"]
    I -- "Yes" --> J["Save harness.yaml and the setup state"]
    J --> K["Generate each step with a progress bar"]
    K --> L{"A step fails or the run is stopped?"}
    L -- "Yes" --> R
    L -- "No" --> M["Verify like doctor"]
    M --> N{"Problems?"}
    N -- "Yes" --> X3["Finished with problems, exit 1"]
    N -- "No" --> O["Done and next steps, exit 0"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Team lead
    participant H as hscaffold
    participant E as Engine
    participant K as Packs
    participant A as Adapters
    participant F as Folder
    P->>H: hscaffold init
    H->>E: start
    E->>F: check the folder
    H->>P: welcome and questions
    P-->>H: answers
    E->>K: list files of each pack
    E->>A: list files of each adapter
    E-->>H: summary
    H-->>P: confirm
    P-->>H: yes
    E->>F: save harness.yaml and the setup state
    loop each step
        E->>F: write files and the manifest
        H-->>P: progress bar
    end
    E->>F: verify, remove the setup state
    H-->>P: done and next steps
```

## 👣 Steps

1. The persona starts the wizard and sees the machine check: [UC-F1-01](../../../02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md).
2. The persona chooses the languages: [UC-F1-02](../../../02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md).
3. The persona chooses the Git host and the project-management tool: [UC-F1-03](../../../02-functional/f01-project-setup/use-cases/uc-f1-03-choose-the-git-host-and-the-project-management-tool.md).
4. The persona chooses the AI coding tools and their scope: [UC-F1-04](../../../02-functional/f01-project-setup/use-cases/uc-f1-04-choose-the-ai-coding-tools-and-their-scope.md).
5. The persona chooses the modules: [UC-F1-05](../../../02-functional/f01-project-setup/use-cases/uc-f1-05-choose-the-modules.md).
6. The persona confirms the summary and `harness.yaml` is saved: [UC-F1-06](../../../02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md).
7. The tool generates the skeleton and the harness: [UC-F1-07](../../../02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md).
8. If a step stops, the persona runs `hscaffold init` again: [UC-F1-09](../../../02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md).

If the requirements interview of [UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md), which may come before `init`, ran first, its answers are already in `harness.yaml`: steps 2 to 5 show them pre-filled and ask only to keep them, and the summary marks them "from the interview" ([BR-F11-07](../../../02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md), [FL-F11-02](../../../02-functional/f11-requirements-interview/flows/fl-f11-02-from-the-technical-answers-to-the-project-setup.md)).

The rules that hold along the flow: [BR-F1-01](../../../02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), [BR-F1-02](../../../02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md), [BR-F1-04](../../../02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md), [BR-F1-05](../../../02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md), [BR-F1-06](../../../02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md). The screens: [S-F1-01](../../../02-functional/f01-project-setup/screens/s-f1-01-welcome-and-machine-check.md), [S-F1-02](../../../02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md), [S-F1-03](../../../02-functional/f01-project-setup/screens/s-f1-03-summary.md), [S-F1-04](../../../02-functional/f01-project-setup/screens/s-f1-04-generation-progress.md), [S-F1-05](../../../02-functional/f01-project-setup/screens/s-f1-05-done-and-next-steps.md).

## 🚨 Errors

- **A missing tool, a folder that cannot be written, or a folder that holds a project** stops the flow before the first question, with the folder unchanged ([UC-F1-01](../../../02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md)).
- **A refusal or Ctrl+C before the confirmation** leaves the folder unchanged ([BR-F1-01](../../../02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md)).
- **A step failure or a kill** keeps the steps done, removes the half-written files of the failing step, and is resumed by the next run ([BR-F1-05](../../../02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md)).
- **A problem found by the verification** is listed and the exit code is 1, with the files kept.
- **A choice whose adapter is not built yet** is saved and its generation step is skipped with the reason.

## ❓ Open questions

[Q7](../../../07-questions/q7-several-language-packs-in-one-project.md), [Q1](../../../07-questions/q1-minimum-python-version.md).

---

⬆️ [Up](README.md) · ➡️ [FL-F1-02 Replay a setup in CI](fl-f1-02-replay-a-setup-in-ci.md)
