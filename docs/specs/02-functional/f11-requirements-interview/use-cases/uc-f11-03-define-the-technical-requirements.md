🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎤 [F11 Requirements interview](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F11-03 Define the technical requirements

# 📝 UC-F11-03 Define the technical requirements

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

The person answers the technical topics of the [question catalogue](../question-catalogue.md) one question at a time: stack, architecture, data, security, quality, delivery and the harness's own set-up. The answers that set up the harness (languages, Git host, project management, AI tools and scope, modules, team, GUI) also go to `harness.yaml`, so that `hscaffold init` does not ask them again.

## 👤 Personas

[U01](../../../01-users/personas/u01-team-lead.md) (answers), [U02](../../../01-users/personas/u02-developer.md) (answers the topics about the code and its tooling), [U05](../../../01-users/personas/u05-product-owner.md) (confirms what touches the product).

## 🎯 Goal

Every technical topic is `answered`, `open` or `not-applicable` with its reason, and every harness answer is in `harness.yaml` with a valid value ([BR-F11-07](../../../02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md)).

## ⚡ Trigger

The person goes on from the functional part ([UC-F11-02](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md)), starts with the technical part, or runs `hscaffold interview --topic TT-02` (Proposed option).

## ⏰ Frequency

Once per project, then once per change of the stack ([UC-F11-06](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md)).

## 🛫 Preconditions

- The interview is started ([UC-F11-01](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md)).
- The technical topics `TT-nn` of the catalogue are loaded, with their options and their `harness.yaml` keys ([E-F11-02](../../../02-functional/f11-requirements-interview/data/e-f11-02-question-catalogue.md)). The options of a language topic come from the language packs of the registry ([D3](../../../06-decisions/product/d3-language-packs.md)).

## 🛬 Postconditions

- **Success:** each technical topic has a state and each answer is in the record. Each answer that has a `harness.yaml` key is also written there, validated by the model of [E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md). `INTERVIEW.md` names the key beside the answer. The technical coverage of SimpleERP's topics stays complete because the catalogue holds them all ([BR-F11-02](../../../02-functional/f11-requirements-interview/business-rules/br-f11-02-the-technical-catalogue-covers-every-technical-topic-simpleerp-covers.md), [technical coverage](../technical-coverage.md)).
- **Failure or stop:** the answers given stay in the record and in `harness.yaml`. A value that fails validation is in neither.

## 👣 Main flow

1. The tool takes the next technical topic. It asks first the harness topics, in this order (Proposed): languages, Git host and branches, project management, AI coding tools and scope, modules, team, graphical interface.
2. The tool asks one question with its options, the recommended one first. A language topic lists the packs of the registry, with the default toolchain of each ([D3](../../../06-decisions/product/d3-language-packs.md)).
3. The person answers.
4. The tool checks the answer against the model of `harness.yaml` when the topic has a key. A valid one is written to the record and to `harness.yaml` with the same value ([BR-F11-07](../../../02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md)).
5. When the person says the project has a graphical interface, the tool turns on the topics of screens, devices, themes and mock-ups. When it has none, they are `not-applicable` ([BR-F11-05](../../../02-functional/f11-requirements-interview/business-rules/br-f11-05-graphical-interface-topics-are-asked-only-of-a-project-that-has-one.md), [D28](../../../06-decisions/product/d28-gui-mock-ups-and-screenshots.md)).
6. The tool goes on through the architecture, data, security, quality, delivery and operation topics, none of which sets a key, with the same questions and states as the functional part ([UC-F11-02](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md)).
7. At the end of each topic the tool summarises it and asks to confirm.
8. When every technical topic has a state, the tool shows the coverage ([S-F11-02](../../../02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md)), says what `harness.yaml` now holds, and says that `hscaffold init` will not ask it again ([FL-F11-02](../../../02-functional/f11-requirements-interview/flows/fl-f11-02-from-the-technical-answers-to-the-project-setup.md)).

## 🛤️ Alternative flows

- **2a. An option of the catalogue is not available yet.** A tool, a Git host or a pack that no adapter provides is shown as `(not available yet)` and cannot be chosen (the way [UC-F1-04](../../../02-functional/f01-project-setup/use-cases/uc-f1-04-choose-the-ai-coding-tools-and-their-scope.md) shows it). The person may still answer freely, and the answer is recorded without a key (Proposed).
- **3a. "Propose".** On an existing project the proposal comes from the adoption scan ([UC-F11-07](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md)). On an empty one it is the recommended option, marked "(Proposed)". It is written to `harness.yaml` only when the person chooses it.
- **3b. "Later" or "not applicable".** As in [UC-F11-02](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md). A harness topic left open writes no key, and `hscaffold init` will ask it.
- **4a. The key already holds a value.** The tool shows it as the current answer and asks to keep it or change it ([BR-F11-07](../../../02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md)).
- **5a. The graphical interface is declared later.** See [UC-F11-06](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md).
- **6a. Several packs.** More than one language is answered as a list. How several packs share a project is open ([Q7](../../../07-questions/q7-several-language-packs-in-one-project.md)).

## 🚨 Error flows

- **4. The value is invalid.** The tool prints the field, the value and the expected values, and asks again, as [REQ-T09-06](../../../03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md) says. Neither the record nor `harness.yaml` changes.
- **4. The answer would hold a secret.** A token, a password or a key is refused, and the tool asks for the name of the environment variable or the keyring entry instead ([BR-F1-06](../../../02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md), [D19](../../../06-decisions/technical/d19-os-keyring-and-environment-variables.md)).
- **4. `harness.yaml` cannot be written, or holds a key no model knows.** The tool names the file and the line, keeps the answer in the record marked "not yet in harness.yaml" and says to fix the file (Proposed).
- **4. `harness.yaml` is invalid before the interview.** The tool prints the model's error and does not touch the file. The interview goes on with the record only.
- **Any step. The session ends.** The record and the file keep what was answered ([UC-F11-04](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md)).

## 📏 Business rules

[BR-F11-01](../../../02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md), [BR-F11-02](../../../02-functional/f11-requirements-interview/business-rules/br-f11-02-the-technical-catalogue-covers-every-technical-topic-simpleerp-covers.md), [BR-F11-03](../../../02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md), [BR-F11-04](../../../02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md), [BR-F11-05](../../../02-functional/f11-requirements-interview/business-rules/br-f11-05-graphical-interface-topics-are-asked-only-of-a-project-that-has-one.md), [BR-F11-07](../../../02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md), [BR-F1-02](../../../02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md), [BR-F1-06](../../../02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md).

## 🗃️ Entities

[E-F11-01](../../../02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md), [E-F11-02](../../../02-functional/f11-requirements-interview/data/e-f11-02-question-catalogue.md), [E-F11-03](../../../02-functional/f11-requirements-interview/data/e-f11-03-topic.md), [E-F11-04](../../../02-functional/f11-requirements-interview/data/e-f11-04-answer.md), [E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md), [E-F11-05](../../../02-functional/f11-requirements-interview/data/e-f11-05-technical-coverage.md).

## 🎛️ Commands and configuration

- The skill `interview`, or `hscaffold interview [--topic <id>]` (Proposed).
- `harness.yaml`, written by the interview (every key Proposed except those a phase page already names): `languages`, `git.host`, `git.main-branch`, `git.development-branch`, `project-management.tool`, `ai-tools`, `modules.*`, `team.*`, `gui.*` (Proposed: `gui.interfaces[]` with each interface's `name` and `kind`, web, mobile or desktop, absent for none).

## 📁 Files written

`INTERVIEW.md` after each answer, and `harness.yaml` (created if absent, with the keys answered, in sorted order) after each answer that has a key. No other file.

## 🪛 Adapters involved

The AI coding tool adapter in use ([I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)). The language packs of the registry, read for their options. No Git host or project-management adapter is called: the interview only records the choice.

## 🤖 AI involvement

The agent asks, proposes and writes. It must never write a key to `harness.yaml` from an answer the person did not give, never invent an option that is not in the catalogue, the packs or the adapters, and never ask for a credential ([BR-F11-03](../../../02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md), [BR-F1-06](../../../02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)).

## 🖥️ Terminal screens

[S-F11-01](../../../02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md), [S-F11-02](../../../02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Take the next technical topic"] --> B{"Its condition holds?"}
    B -- "No" --> B1["Mark not applicable with the reason"]
    B1 --> Z
    B -- "Yes" --> C["Ask one question with its options"]
    C --> D{"What does the person answer?"}
    D -- "Option or free answer" --> E{"The topic has a harness.yaml key?"}
    D -- "Propose" --> P["Propose, state proposed, no key written"]
    D -- "Later" --> L["Topic open, no key written"]
    D -- "Not applicable" --> N["Reason recorded, no key written"]
    E -- "No" --> W["Write the answer to the record"]
    E -- "Yes" --> V{"Valid against the model?"}
    V -- "No" --> X1["Error: field, value, expected values, ask again"]
    X1 --> C
    V -- "A secret" --> X2["Error: ask for the variable or keyring name"]
    X2 --> C
    V -- "Yes" --> Y["Write the record and harness.yaml"]
    Y --> F{"harness.yaml written?"}
    F -- "No" --> X3["Error: keep it in the record, not yet in harness.yaml"]
    F -- "Yes" --> G
    X3 --> G
    W --> G{"More questions in the topic?"}
    P --> G
    G -- "Yes" --> C
    G -- "No" --> H["Summarise and confirm"]
    L --> Z
    N --> Z
    H --> Z{"More topics?"}
    Z -- "Yes" --> A
    Z -- "No" --> I["Show the coverage and what harness.yaml holds"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Person
    participant T as AI coding tool
    participant H as hscaffold
    participant R as INTERVIEW.md
    participant Y as harness.yaml
    T->>H: next technical topic
    H-->>T: question, options from the packs and adapters
    T->>P: question, recommended option first
    P->>T: answer
    T->>H: validate the value for its key
    H-->>T: valid
    T->>R: write the answer, key named
    H->>Y: write the key
    T->>P: next question
    P->>T: later
    T->>R: topic open
```

## ☑️ Acceptance criteria

1. Given the answer "Python" to the languages topic, when it is given, then the record holds it and `harness.yaml` holds `languages: [python]`.
2. Given the Git host answer "gitlab", when `hscaffold init` runs afterwards, then the wizard does not ask the host again and the summary shows it as taken from `harness.yaml`.
3. Given an invalid value for a key, when it is typed, then the field, the value and the expected values are printed, and neither file changes.
4. Given an answer that looks like a token, when it is typed, then it is refused and not written to any file.
5. Given the answer "later" to a harness topic, when the interview ends, then `harness.yaml` holds no key for it and the init wizard asks it.
6. Given a project with no graphical interface, when the technical part runs, then the screens, devices, themes and mock-up topics are `not-applicable` and no `gui` key beyond the empty list is written.
7. Given a language pack added to the registry, when the languages topic is shown, then the pack is an option with its default toolchain.
8. Given `harness.yaml` written by the interview, when it is loaded by the model, then it is valid, and writing it twice gives the same bytes.

## 🎚️ Non-functional notes

- `harness.yaml` is written atomically, so that a stop never leaves a half-written file (Proposed).
- No answer is sent to a network service by the tool. Only the AI coding tool the person chose sees the conversation.
- On Windows, macOS and Linux the files have the same content, and paths in answers are stored with `/`.

## 📝 Related use cases

Before: [UC-F11-01](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md), [UC-F11-02](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md). After: [UC-F11-05](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md), then [UC-F1-01](../../../02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md). Instead on an existing project: [UC-F11-07](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md).

## ❓ Open questions

[Q7](../../../07-questions/q7-several-language-packs-in-one-project.md) (several packs in one project), [Q9](../../../07-questions/q9-cursor-headless-runs.md) (Cursor headless runs, for the way its session is started).

---

⬅️ [UC-F11-02 Define the functional requirements](uc-f11-02-define-the-functional-requirements.md) · ⬆️ [Up](README.md) · ➡️ [UC-F11-04 Pause and resume an interview](uc-f11-04-pause-and-resume-an-interview.md)
