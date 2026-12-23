🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎤 [F11 Requirements interview](../README.md) › 🔀 [Flows](README.md) › 🔀 FL-F11-02 From the technical answers to the project setup

# 🔀 FL-F11-02 From the technical answers to the project setup

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

From the technical answers of the interview to a set-up project: the answers that set up the harness are written to `harness.yaml`, `hscaffold init` (or `adopt`) reads them, asks only what is missing, shows the summary and generates the skeleton and the harness.

## 👤 Personas

[U01](../../../01-users/personas/u01-team-lead.md), [U02](../../../01-users/personas/u02-developer.md), [U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md) (existing project).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["A technical topic with a harness key is answered"] --> B{"Valid against the model?"}
    B -- "No" --> X1["Error: ask again, write nothing"]
    X1 --> A
    B -- "A secret" --> X2["Error: ask for a variable or keyring name"]
    X2 --> A
    B -- "Yes" --> C["Write the record and harness.yaml"]
    C --> D{"More topics?"}
    D -- "Yes" --> A
    D -- "No" --> E["Run hscaffold init or adopt"]
    E --> F["Load harness.yaml"]
    F --> G{"Valid?"}
    G -- "No" --> X3["Error: field, value, expected values, exit 2"]
    G -- "Yes" --> H{"Each wizard step has its key?"}
    H -- "Yes" --> I["Skip the step, show it as from the interview"]
    H -- "No" --> J["Ask the step"]
    I --> K["Summary of everything to write"]
    J --> K
    K --> L{"The person confirms?"}
    L -- "No" --> X4["Nothing is written"]
    L -- "Yes" --> M["Generate the skeleton and the harness"]
    M --> N["The project is set up"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Person
    participant T as AI coding tool
    participant R as INTERVIEW.md
    participant Y as harness.yaml
    participant H as hscaffold
    participant E as Engine
    P->>T: answers a technical topic
    T->>R: write the answer
    T->>Y: write the key
    P->>H: hscaffold init
    H->>Y: load and validate
    Y-->>H: keys already answered
    H->>P: only the missing questions
    P->>H: answers, confirms the summary
    H->>E: generate the skeleton and the harness
    E-->>P: done and next steps
```

## 👣 Steps

1. **Answer.** The person answers a technical topic that has a `harness.yaml` key ([UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md)).
2. **Write the key.** The value is validated, then written to the record and to `harness.yaml` ([BR-F11-07](../../../02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md), [E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md)).
3. **Init.** The person runs `hscaffold init` ([UC-F1-01](../../../02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md)). A folder that holds only `harness.yaml`, `INTERVIEW.md` and Git data counts as empty (Proposed, [BR-F1-04](../../../02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md)).
4. **Skip the answered steps.** Each wizard step whose key is in `harness.yaml` is not asked and is shown as "from the interview" (Proposed). The wizard asks the others ([UC-F1-02](../../../02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md) to [UC-F1-05](../../../02-functional/f01-project-setup/use-cases/uc-f1-05-choose-the-modules.md)).
5. **Confirm the summary.** Nothing is written before the person confirms, answered steps included ([UC-F1-06](../../../02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md), [BR-F1-01](../../../02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md)).
6. **Generate.** The skeleton and the harness are written ([UC-F1-07](../../../02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md)).
7. **Existing project.** `hscaffold adopt` reads the same keys and proposes the rest from its scan ([UC-F2-01](../../../02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [UC-F11-07](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md)).
8. **Replay.** `hscaffold init --config harness.yaml` asks nothing ([UC-F1-08](../../../02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md), [BR-F1-03](../../../02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md)).

## 🚨 Errors

- **A value in `harness.yaml` is invalid:** the wizard prints the field, the value and the expected values, and exits with code 2 ([REQ-T09-06](../../../03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md)).
- **The file and the record differ:** the interview asks which value stands ([UC-F11-04](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md)). `harness.yaml` is what the generation reads.
- **A topic left open:** its key is absent, and the wizard asks it ([BR-F11-01](../../../02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md)).
- **A credential in an answer:** refused, and the person gives a variable or keyring name instead ([BR-F1-06](../../../02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md), [D19](../../../06-decisions/technical/d19-os-keyring-and-environment-variables.md)).
- **The summary is refused:** nothing is written, and the keys stay in `harness.yaml` for the next run.

## ❓ Open questions

[Q7](../../../07-questions/q7-several-language-packs-in-one-project.md) (several language packs in one project, for a `languages` list of more than one).

---

⬅️ [FL-F11-01 From the interview to the specifications](fl-f11-01-from-the-interview-to-the-specifications.md) · ⬆️ [Up](README.md)
