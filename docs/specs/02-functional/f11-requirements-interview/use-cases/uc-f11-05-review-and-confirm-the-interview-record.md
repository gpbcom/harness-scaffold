🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎤 [F11 Requirements interview](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F11-05 Review and confirm the interview record

# 📝 UC-F11-05 Review and confirm the interview record

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

The person reviews the whole interview record, confirms or changes each proposal, settles each open topic or leaves it open on purpose, and confirms the record. Only a confirmed record is given to the generation of the specifications ([UC-F4-04](../../../02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md)).

## 👤 Personas

[U05](../../../01-users/personas/u05-product-owner.md) (confirms), [U01](../../../01-users/personas/u01-team-lead.md) (confirms the technical part).

## 🎯 Goal

The record is `confirmed`: every topic has a state, no proposal is left unconfirmed, and each open topic is a deliberate open question.

## ⚡ Trigger

The coverage shown at the end of the interview, or `hscaffold interview --review` (Proposed option), or `/interview` and the choice "Review".

## ⏰ Frequency

Once when the first interview ends, then after each revisit ([UC-F11-06](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md)).

## 🛫 Preconditions

- The record exists and every topic has a state other than `pending` or `in-progress` ([BR-F11-01](../../../02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md)).
- The person who confirms can write to the project.

## 🛬 Postconditions

- **Success:** the record's status is `confirmed`, with the date and the name of the person who confirmed it. Each confirmed proposal is `answered`, with its source kept. Each open topic stays `open` with its reason, and is passed to the generation as an open question.
- **Failure or stop:** the record stays `draft` or `in-review`, and every answer already given stays.

## 👣 Main flow

1. The person asks for the review.
2. The tool refuses to go on if a topic is `pending` or `in-progress`, and lists them. Otherwise it shows the coverage ([S-F11-02](../../../02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md)): the number of topics per state, the technical coverage of the catalogue and the keys written to `harness.yaml`.
3. The tool sets the record's status to `in-review`.
4. The tool lists each proposal, with its source, and asks for each: confirm, change, or reject ([BR-F11-03](../../../02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)). It offers "confirm all proposals from the adoption scan" for an existing project, after showing them (Proposed).
5. The tool lists each open topic with its reason and asks whether to answer it now, keep it open or mark it not applicable.
6. The tool lists each `not-applicable` topic with its reason, in one view, for a last look.
7. The tool shows the decisions table of the record, one line per decision, and asks the person to confirm the record.
8. On confirmation the tool writes the status `confirmed`, the date and the name, and the line "Next step" naming the generation of the specifications ([UC-F4-04](../../../02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md)) and `hscaffold init` ([UC-F1-01](../../../02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md)).

## 🛤️ Alternative flows

- **4a. A proposal is changed.** The tool asks the new answer as a normal question and records it as given by the person ([UC-F11-02](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md)).
- **4b. A proposal is rejected.** The topic becomes `open` with the reason "proposal rejected" and the rejected text is kept in its history.
- **5a. The person answers an open topic.** The tool asks it as in [UC-F11-02](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md) or [UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md), then returns to the review.
- **7a. The person declines to confirm.** The record stays `in-review`. The person can come back later.
- **7b. The person asks for the record as a file.** The tool prints the path. It never copies the record elsewhere.

## 🚨 Error flows

- **2. A topic is `pending` or `in-progress`.** The tool lists the topics and offers to go and answer them. It does not confirm ([BR-F11-01](../../../02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md)).
- **4. A proposal came from a source that no longer exists.** The tool says so and asks the person to treat it as a free answer or to reject it.
- **7. A harness answer in the record differs from `harness.yaml`.** The tool lists the difference and asks which value stands before confirming ([BR-F11-07](../../../02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md)).
- **8. The record cannot be written.** The tool names the file and keeps the status unchanged.
- **Any step. The session ends.** The status stays `in-review`, and the review can resume ([UC-F11-04](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md)).

## 📏 Business rules

[BR-F11-01](../../../02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md), [BR-F11-03](../../../02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md), [BR-F11-06](../../../02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md), [BR-F11-07](../../../02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md).

## 🗃️ Entities

[E-F11-01](../../../02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md), [E-F11-03](../../../02-functional/f11-requirements-interview/data/e-f11-03-topic.md), [E-F11-04](../../../02-functional/f11-requirements-interview/data/e-f11-04-answer.md).

## 🎛️ Commands and configuration

- `hscaffold interview --review` (Proposed) and the skill.
- `harness.yaml`: `specs.interview.record` (Proposed).

## 📁 Files written

`INTERVIEW.md` (statuses, confirmations, the decisions table and the "Next step" line). `harness.yaml` only when the person settles a difference of step 7.

## 🪛 Adapters involved

The AI coding tool adapter in use ([I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)).

## 🤖 AI involvement

The agent lists, asks and writes the person's choices. It must never confirm a proposal or the record itself, and never remove a topic to make the coverage look complete ([BR-F11-03](../../../02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)).

## 🖥️ Terminal screens

[S-F11-02](../../../02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md) (the coverage), [S-F11-01](../../../02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md) (each confirmation, as a question).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["The person asks for the review"] --> B{"Every topic has a state?"}
    B -- "No" --> E1["Error: list the topics pending or in progress"]
    E1 --> E1a["Go and answer them"]
    B -- "Yes" --> C["Show the coverage"]
    C --> D["Set the status to in review"]
    D --> F{"Proposals left?"}
    F -- "Yes" --> G["Ask: confirm, change or reject each one"]
    G --> F
    F -- "No" --> H{"Open topics left?"}
    H -- "Yes" --> I["Ask: answer now, keep open or not applicable"]
    I --> H
    H -- "No" --> J["Show the not applicable topics"]
    J --> K{"harness.yaml matches the record?"}
    K -- "No" --> E2["Error: ask which value stands"]
    E2 --> K
    K -- "Yes" --> L["Show the decisions and ask to confirm"]
    L -- "No" --> M["Keep the status in review"]
    L -- "Yes" --> N{"The record can be written?"}
    N -- "No" --> E3["Error: name the file, status unchanged"]
    N -- "Yes" --> O["Status confirmed, date, name, next step"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Person
    participant T as AI coding tool
    participant H as hscaffold
    participant R as INTERVIEW.md
    P->>T: review
    T->>H: coverage of the record
    H-->>T: counts, proposals, open topics
    T->>R: status in review
    loop each proposal
        T->>P: confirm, change or reject
        P->>T: confirm
        T->>R: proposed becomes answered
    end
    loop each open topic
        T->>P: answer now, keep open or not applicable
        P->>T: keep open
    end
    T->>P: confirm the record
    P->>T: yes
    T->>R: status confirmed, date, name
```

## ☑️ Acceptance criteria

1. Given a record with a `pending` topic, when the review is asked, then the tool lists it and does not confirm.
2. Given three proposals, when the person confirms two and rejects one, then two become `answered` with their source kept, and one becomes `open` with its rejected text in its history.
3. Given a record with no proposal and some open topics left open on purpose, when the person confirms, then the status is `confirmed` and each open topic is still `open` with its reason.
4. Given a confirmation, when it is written, then the record holds the date and the name of the person who confirmed.
5. Given a `harness.yaml` key that differs from the record, when the person confirms, then the tool asks which value stands first.
6. Given a confirmed record, when a topic is changed afterwards ([UC-F11-06](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md)), then the status returns to `in-review`.
7. Given the review run twice with no change, when it finishes, then the file is unchanged byte for byte.

## 🎚️ Non-functional notes

- The review of 200 topics fits in 10 screens of 80 columns, and the lists page through (Proposed).
- Confirming is a person's act: it works only in an attached terminal or a tool session, never from a script ([BR-F11-03](../../../02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)).
- The decisions table is sorted by topic ID so that a Git diff of two reviews is small.

## 📝 Related use cases

Before: [UC-F11-02](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md), [UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md), [UC-F11-04](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md). After: [UC-F4-04](../../../02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md) (the specifications), [UC-F1-01](../../../02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md) (the setup). Later change: [UC-F11-06](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md). Review of proposed rules of an adoption, a different record: [UC-F2-06](../../../02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md).

## ❓ Open questions

None: no choice of this page is waiting for an answer, apart from its "(Proposed)" items.

---

⬅️ [UC-F11-04 Pause and resume an interview](uc-f11-04-pause-and-resume-an-interview.md) · ⬆️ [Up](README.md) · ➡️ [UC-F11-06 Revisit a topic after a change](uc-f11-06-revisit-a-topic-after-a-change.md)
