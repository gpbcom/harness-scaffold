🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎤 [F11 Requirements interview](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F11-06 Revisit a topic after a change

# 📝 UC-F11-06 Revisit a topic after a change

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

After a change in the project (a new capability, another Git host, a graphical interface added), the person reopens one topic of the confirmed record, changes the answer, and sees which other topics and files the change touches.

## 👤 Personas

[U05](../../../01-users/personas/u05-product-owner.md) (a product change), [U01](../../../01-users/personas/u01-team-lead.md) (a technical change), [U02](../../../01-users/personas/u02-developer.md) (a change of tooling).

## 🎯 Goal

The record and `harness.yaml` reflect the project as it now is, the old answer is kept in the history, and the person knows what to regenerate.

## ⚡ Trigger

`hscaffold interview --topic <id>` (Proposed), or `/interview` and the choice "Revisit a topic". An answer is always given in the conversation, never as an option of the command ([BR-F11-03](../../../02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)).

## ⏰ Frequency

A few times a year per project, usually after a decision or a release.

## 🛫 Preconditions

- A record exists, confirmed or not ([UC-F11-05](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md)).
- The topic exists in the catalogue of the installed version.

## 🛬 Postconditions

- **Success:** the topic holds the new answer, with its date and the person's name. The old answer is in the topic's history. The topics that depended on the answer are `to-review`. The record's status is `in-review`. A harness answer is changed in `harness.yaml` too. The tool names what to regenerate: `hscaffold upgrade` for the harness files ([UC-F3-07](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-07-add-or-remove-a-language-an-adapter-or-a-module.md)) and the generation of [UC-F4-04](../../../02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md) for the specifications.
- **Failure or stop:** the old answer stands, in the record and in `harness.yaml`.

## 👣 Main flow

1. The person names the topic, or chooses it from the coverage ([S-F11-02](../../../02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md)).
2. The tool shows the topic with its current answers, their dates and who gave them.
3. The tool asks the topic's questions again, with the current answer shown and offered as the first option, "Keep" (Proposed).
4. The person gives a new answer to one or more questions.
5. The tool writes the new answer. It moves the previous one to the answer's history with the date of the change ([E-F11-04](../../../02-functional/f11-requirements-interview/data/e-f11-04-answer.md)).
6. The tool finds the topics that depend on this answer (the catalogue's `depends-on`, [E-F11-03](../../../02-functional/f11-requirements-interview/data/e-f11-03-topic.md)) and sets them `to-review`. When a condition turns true, the topics it gates become `pending`, for example the screens topics when a graphical interface is added ([BR-F11-05](../../../02-functional/f11-requirements-interview/business-rules/br-f11-05-graphical-interface-topics-are-asked-only-of-a-project-that-has-one.md)).
7. The tool asks whether to go through the topics `to-review` now or later.
8. The tool sets the record to `in-review` and shows what to run next.

## 🛤️ Alternative flows

- **3a. The person changes nothing.** The tool leaves the record untouched, with no new date.
- **4a. The change makes a topic not applicable.** For example, the interface is removed: the screens topics become `not-applicable` with the reason, their answers are kept in the history, and the person is asked to confirm.
- **4b. The change is in a harness topic.** The new value is validated and written to `harness.yaml` ([UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md)). The tool warns that the change touches managed files and that `hscaffold upgrade` shows them first ([REQ-T07-06](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md)).
- **7a. The person goes through the dependent topics now.** Each is asked as in [UC-F11-02](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md) or [UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md), with its previous answer offered first.
- **7b. Later.** The topics stay `to-review` and block the confirmation ([BR-F11-01](../../../02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md)).

## 🚨 Error flows

- **1. The topic does not exist.** The tool lists the nearest IDs and titles, and writes nothing.
- **5. The new value is invalid for its key.** As in [UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md): field, value and expected values, no change.
- **5. The topic was changed by another person in the meantime.** The tool shows the other answer and asks which stands (Proposed).
- **8. The record cannot be written.** The tool names the file. The old answer stands.

## 📏 Business rules

[BR-F11-01](../../../02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md), [BR-F11-03](../../../02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md), [BR-F11-05](../../../02-functional/f11-requirements-interview/business-rules/br-f11-05-graphical-interface-topics-are-asked-only-of-a-project-that-has-one.md), [BR-F11-06](../../../02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md), [BR-F11-07](../../../02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md).

## 🗃️ Entities

[E-F11-01](../../../02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md), [E-F11-03](../../../02-functional/f11-requirements-interview/data/e-f11-03-topic.md), [E-F11-04](../../../02-functional/f11-requirements-interview/data/e-f11-04-answer.md), [E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md).

## 🎛️ Commands and configuration

- `hscaffold interview --topic <id>` (Proposed) and the skill.
- `harness.yaml`: the key of the topic changed, and `specs.interview.record` (Proposed).

## 📁 Files written

`INTERVIEW.md` (answer, history, statuses) and, for a harness topic, `harness.yaml`. The generated files are not touched: the tool names the command that regenerates them.

## 🪛 Adapters involved

The AI coding tool adapter in use ([I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)).

## 🤖 AI involvement

The agent shows the earlier answer, asks again and writes the change. It must never edit a past answer without the person's new answer, and never regenerate anything by itself ([BR-F11-03](../../../02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md), [BR-F11-06](../../../02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md)).

## 🖥️ Terminal screens

[S-F11-01](../../../02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md), [S-F11-02](../../../02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["The person names a topic to revisit"] --> B{"The topic exists?"}
    B -- "No" --> E1["Error: list the nearest topics, write nothing"]
    B -- "Yes" --> C["Show the current answers, dates and authors"]
    C --> D["Ask again, current answer first as Keep"]
    D --> E{"The answer changed?"}
    E -- "No" --> E0["Leave the record untouched"]
    E -- "Yes" --> F{"Valid for its key?"}
    F -- "No" --> E2["Error: field, value, expected values"]
    E2 --> D
    F -- "Yes" --> G["Move the old answer to the history, write the new one"]
    G --> H["Set the dependent topics to review"]
    H --> I{"A condition turned true or false?"}
    I -- "True" --> I1["Gated topics become pending"]
    I -- "False" --> I2["Gated topics become not applicable"]
    I -- "No" --> J
    I1 --> J
    I2 --> J["Set the record to in review"]
    J --> K{"The record can be written?"}
    K -- "No" --> E3["Error: name the file, the old answer stands"]
    K -- "Yes" --> L["Show what to regenerate"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Person
    participant T as AI coding tool
    participant H as hscaffold
    participant R as INTERVIEW.md
    participant Y as harness.yaml
    P->>T: revisit TT-03
    T->>R: read the topic
    R-->>T: current answers
    T->>P: question, Keep first
    P->>T: new answer
    T->>H: validate for the key
    H-->>T: valid
    T->>R: old answer to history, new answer written
    H->>Y: write the key
    T->>R: dependent topics to review, status in review
    T->>P: run hscaffold upgrade and the generation
```

## ☑️ Acceptance criteria

1. Given a confirmed record, when a topic is changed, then the new answer is written, the old one is in the history with its date, and the status is `in-review`.
2. Given an answer that others depend on, when it changes, then the topics that depend on it are `to-review`.
3. Given a project that had no interface and now has one, when the `gui` answer changes, then the screens topics become `pending` and are asked.
4. Given a harness answer changed to an invalid value, when it is typed, then neither the record nor `harness.yaml` changes.
5. Given the person keeps every current answer, when the revisit ends, then the file is unchanged byte for byte.
6. Given a topic left `to-review`, when the review is asked, then the record cannot be confirmed.

## 🎚️ Non-functional notes

- The history keeps every previous answer, so the record grows; it is text and stays under 1 MB for a normal project (Proposed).
- Dates are ISO 8601 in UTC (Proposed), the same on every platform.

## 📝 Related use cases

Before: [UC-F11-05](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md). After: [UC-F11-05](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md) again, then [UC-F4-04](../../../02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md). Related: [UC-F11-04](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md).

## ❓ Open questions

None: no choice of this page is waiting for an answer, apart from its "(Proposed)" items.

---

⬅️ [UC-F11-05 Review and confirm the interview record](uc-f11-05-review-and-confirm-the-interview-record.md) · ⬆️ [Up](README.md) · ➡️ [UC-F11-07 Interview the team of an existing project](uc-f11-07-interview-the-team-of-an-existing-project.md)
