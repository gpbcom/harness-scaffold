🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎤 [F11 Requirements interview](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F11-04 Pause and resume an interview

# 📝 UC-F11-04 Pause and resume an interview

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

The person stops an interview, in the middle of a topic or between two, and later resumes it from the record. The record is the only state: nothing is lost, and nothing is asked twice.

## 👤 Personas

[U05](../../../01-users/personas/u05-product-owner.md), [U01](../../../01-users/personas/u01-team-lead.md), [U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md).

## 🎯 Goal

The person continues at the first unanswered question, with every earlier answer intact, on the same machine or another one that holds the project.

## ⚡ Trigger

- A stop: Ctrl+C, the closing of the AI coding tool, or the person saying "pause".
- A resume: `/interview` or `hscaffold interview --resume` (Proposed option) in a project whose record is not finished. `hscaffold interview` without the option offers it.

## ⏰ Frequency

An interview of a real project is stopped and resumed several times (Proposed): a few times per project.

## 🛫 Preconditions

- `INTERVIEW.md` exists and at least one topic is not `answered`, `open` or `not-applicable`.
- For a resume, the `interview` skill is installed for the tool in use, or can be rendered ([UC-F11-01](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md)).

## 🛬 Postconditions

- **Stop:** the record holds every answer given up to the last saved one, with the topic being answered in state `in-progress` and the next question noted in the record's header (Proposed). `harness.yaml` holds the keys answered.
- **Resume:** the interview is on the first question without an answer, and the record's header is updated with the date of the resume.
- **Failure:** nothing is lost, and the record is not changed by the failed resume.

## 👣 Main flow

1. The person stops the interview. The tool saves nothing more: each answer was saved when it was given ([UC-F11-02](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md)).
2. Later, the person starts the interview again in the same project.
3. The tool finds the record at `specs.interview.record` and reads it ([E-F11-01](../../../02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md)).
4. The tool shows where the interview stood: the coverage ([S-F11-02](../../../02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md)), the last answer and its date, and the next topic.
5. The tool asks "Resume where you stopped?" and the person confirms.
6. The tool checks that the record is still valid: its machine-readable part parses, its topics match the catalogue of the installed version, and `harness.yaml` still holds the values the record says it holds.
7. The tool shows the first unanswered question, or the one of the topic that was `in-progress`, with the answers of that topic so far.

## 🛤️ Alternative flows

- **1a. The person says "pause" in the conversation.** The tool writes a line "Paused on <date>" in the record's header and ends the session politely.
- **5a. The person prefers another topic.** The tool opens it (`--topic <id>`, Proposed). The paused topic stays `in-progress`.
- **5b. The person wants the review instead.** The tool goes to [UC-F11-05](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md).
- **6a. The catalogue changed.** After `hscaffold upgrade`, new topics are added to the record as `pending` and listed. A topic that no longer exists is kept in the record under its old ID, marked `retired`, never deleted (Proposed).
- **6b. `harness.yaml` changed since the stop.** The tool lists the differing keys and asks, for each, which value stands. The record or the file is then updated to match ([BR-F11-07](../../../02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md)).
- **6c. Another person answered meanwhile.** The record may be pulled from Git with new answers. The tool reads them as given by that person and shows them ([D27](../../../06-decisions/product/d27-several-people-work-with-the-tool.md)).

## 🚨 Error flows

- **3. There is no record.** The tool says so and offers to start ([UC-F11-01](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md)).
- **3. The record no longer parses.** The tool names the file, the line and the reason, and does not change it. The person fixes it, or restores it from Git, and resumes.
- **3. The record has Git conflict markers.** The tool says so and stops, because it must not guess which answer stands.
- **6. The record is finished and confirmed.** The tool says that the interview is confirmed and offers [UC-F11-06](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md) to revisit a topic.
- **7. The skill is missing.** The tool renders it ([UC-F11-01](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md)). If that fails, it names the path and stops.

## 📏 Business rules

[BR-F11-01](../../../02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md), [BR-F11-03](../../../02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md), [BR-F11-07](../../../02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md).

## 🗃️ Entities

[E-F11-01](../../../02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md), [E-F11-03](../../../02-functional/f11-requirements-interview/data/e-f11-03-topic.md), [E-F11-04](../../../02-functional/f11-requirements-interview/data/e-f11-04-answer.md), [E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md).

## 🎛️ Commands and configuration

- `hscaffold interview --resume` (Proposed) and the skill.
- `harness.yaml`: `specs.interview.record` (Proposed).

## 📁 Files written

`INTERVIEW.md` (its header at a pause or a resume, and the topics added by a catalogue upgrade). `harness.yaml` only when the person settles a difference of step 6b.

## 🪛 Adapters involved

The AI coding tool adapter in use ([I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)).

## 🤖 AI involvement

The agent reads the record and asks the next question. It must never use a memory of the earlier conversation in place of the record, and never re-ask an answered question, so that two sessions of different tools give the same interview ([BR-F11-06](../../../02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md)).

## 🖥️ Terminal screens

[S-F11-02](../../../02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md) (the coverage on resume), [S-F11-01](../../../02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md) (the question).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["The person stops the interview"] --> B["Every answer is already saved"]
    B --> C["The person starts it again"]
    C --> D{"A record exists?"}
    D -- "No" --> E1["Error: say so and offer UC-F11-01"]
    D -- "Yes" --> F{"The record parses?"}
    F -- "No" --> E2["Error: name the line and stop"]
    F -- "Conflict markers" --> E3["Error: ask to resolve the conflict and stop"]
    F -- "Yes" --> G{"The record is confirmed?"}
    G -- "Yes" --> E4["Offer UC-F11-06 to revisit a topic"]
    G -- "No" --> H["Show the coverage and the next topic"]
    H --> I{"The catalogue changed?"}
    I -- "Yes" --> I1["Add new topics as pending, retire the removed ones"]
    I -- "No" --> J
    I1 --> J{"harness.yaml still matches the record?"}
    J -- "No" --> J1["Ask which value stands for each difference"]
    J -- "Yes" --> K
    J1 --> K["Ask: resume where you stopped?"]
    K -- "Another topic" --> K1["Open the chosen topic"]
    K -- "Review" --> K2["UC-F11-05"]
    K -- "Yes" --> L["Show the first unanswered question"]
    K1 --> L
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Person
    participant T as AI coding tool
    participant H as hscaffold
    participant R as INTERVIEW.md
    participant Y as harness.yaml
    P->>T: stop the session
    Note over R: every answer was saved when given
    P->>H: hscaffold interview --resume
    H->>R: read and validate
    R-->>H: coverage, last answer, next topic
    H->>Y: read the keys
    Y-->>H: values
    H->>H: compare the record and harness.yaml
    H->>T: start the session on the skill
    T->>P: resume where you stopped
    P->>T: yes
    T->>P: first unanswered question
```

## ☑️ Acceptance criteria

1. Given an interview closed after five answers, when it is resumed, then the five answers are in the record unchanged and the sixth question is shown, on every platform.
2. Given a topic stopped in the middle, when the interview resumes, then the topic's earlier answers are shown and only its unanswered questions are asked.
3. Given a record with an unparsable machine-readable part, when the interview resumes, then the tool names the line, changes nothing and stops.
4. Given a `harness.yaml` key changed by hand since the stop, when the interview resumes, then the tool lists the difference and asks which value stands before going on.
5. Given a record with Git conflict markers, when the interview resumes, then it stops with a message and does not write.
6. Given a catalogue with two new topics after an upgrade, when the interview resumes, then the two appear as `pending` and no answered topic changes.
7. Given a confirmed record, when `--resume` is used, then the tool offers to revisit a topic and does not reopen the interview by itself.

## 🎚️ Non-functional notes

- The resume reads a record of 200 topics in under 500 ms (Proposed).
- Records pulled from Git by two people can differ: the tool never merges them, it only reads the file as it is.
- The stop is safe at any instant: a write of the record is atomic (Proposed), so a killed process leaves the old or the new file, never half of one.

## 📝 Related use cases

Before: [UC-F11-01](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md), [UC-F11-02](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md), [UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md). After: [UC-F11-05](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md). Setup resume of the wizard, a different record: [UC-F1-09](../../../02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md).

## ❓ Open questions

None: no choice of this page is waiting for an answer, apart from its "(Proposed)" items.

---

⬅️ [UC-F11-03 Define the technical requirements](uc-f11-03-define-the-technical-requirements.md) · ⬆️ [Up](README.md) · ➡️ [UC-F11-05 Review and confirm the interview record](uc-f11-05-review-and-confirm-the-interview-record.md)
