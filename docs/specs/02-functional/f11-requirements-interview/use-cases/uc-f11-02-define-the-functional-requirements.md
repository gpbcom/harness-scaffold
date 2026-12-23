🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎤 [F11 Requirements interview](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F11-02 Define the functional requirements

# 📝 UC-F11-02 Define the functional requirements

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

The person answers the functional topics of the [question catalogue](../question-catalogue.md) one question at a time: vision, users, capabilities, use cases, rules, data and screens. Each answer is written to `INTERVIEW.md` as it is given.

## 👤 Personas

[U05](../../../01-users/personas/u05-product-owner.md) (answers), [U01](../../../01-users/personas/u01-team-lead.md) (answers what concerns the team), [U08](../../../01-users/personas/u08-product-designer.md) (answers the screens topics, if the project has a graphical interface).

## 🎯 Goal

Every functional topic is `answered`, `open` or `not-applicable` with its reason ([BR-F11-01](../../../02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md)), so that the specifications can later be generated from the record ([UC-F4-04](../../../02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md)).

## ⚡ Trigger

The interview is started ([UC-F11-01](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md)) and the person begins with the functional part, or `hscaffold interview --topic FT-03` (Proposed option) opens one functional topic.

## ⏰ Frequency

Once per project, in one sitting or several ([UC-F11-04](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md)). The functional part takes about 30 to 90 minutes for a small product (Proposed).

## 🛫 Preconditions

- The interview is started and `INTERVIEW.md` exists ([UC-F11-01](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md)).
- The catalogue is loaded, with its functional topics `FT-nn` ([E-F11-02](../../../02-functional/f11-requirements-interview/data/e-f11-02-question-catalogue.md)).

## 🛬 Postconditions

- **Success:** each functional topic has a state. Each answer holds its text, its date and who gave it ([E-F11-04](../../../02-functional/f11-requirements-interview/data/e-f11-04-answer.md)). The record is saved after every answer, never only at the end.
- **Failure or stop:** the answers already given stay in the record, the topic being answered stays `in-progress`, and the interview can resume ([UC-F11-04](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md)).

## 👣 Main flow

1. The tool takes the next topic of the catalogue's order, skipping those whose condition is false, for example the screens topics of a project with no graphical interface ([BR-F11-05](../../../02-functional/f11-requirements-interview/business-rules/br-f11-05-graphical-interface-topics-are-asked-only-of-a-project-that-has-one.md)).
2. The tool introduces the topic in one sentence and says what it will be used for in the specifications.
3. The tool asks one question with two to four proposed options, the recommended one first and marked "(Recommended)", and always a free answer ([BR-F11-04](../../../02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md), [S-F11-01](../../../02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md)).
4. The person chooses an option or types a free answer.
5. The tool writes the answer to the topic's section of `INTERVIEW.md` with the date and the person's name, in state `answered` ([E-F11-04](../../../02-functional/f11-requirements-interview/data/e-f11-04-answer.md)).
6. The tool repeats steps 3 to 5 for the topic's remaining questions. A question whose answer depends on an earlier one is asked after it, and an answer that makes later questions useless removes them with a one-line note.
7. At the end of the topic the tool shows a summary of its answers in two to five lines and asks the person to confirm it or correct it. The topic becomes `answered`.
8. The tool moves to the next topic. When every functional topic has a state, it shows the coverage ([S-F11-02](../../../02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md)) and offers the technical part ([UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md)) or the review ([UC-F11-05](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md)).

## 🛤️ Alternative flows

- **4a. The person answers "propose".** The tool proposes an answer from what is already in the record, and, on an existing project, from the adoption scan ([UC-F11-07](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md)). The answer is written in state `proposed`, marked "(Proposed)", with its source. It stays a proposal until the person chooses it ([BR-F11-03](../../../02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)).
- **4b. The person answers "later".** The tool asks for a reason in one line, or writes "to be decided" when none is given. The topic becomes `open`, and the review will list it as an open question ([BR-F11-01](../../../02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md)).
- **4c. The person answers "not applicable".** The tool asks why and records the reason. The topic becomes `not-applicable`.
- **4d. The person asks for help.** The tool explains the question with an example and asks it again. It adds no option of its own to the record.
- **4e. The person gives several answers in one message.** The tool splits them across the questions they answer, shows the split and asks to confirm it (Proposed).
- **5a. The person goes back.** "Back" (Proposed) re-opens the previous answer. Changing it keeps the old one in the topic's history ([E-F11-04](../../../02-functional/f11-requirements-interview/data/e-f11-04-answer.md)).
- **6a. Independent questions.** Two to four questions that do not depend on each other may be shown together ([BR-F11-04](../../../02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)).

## 🚨 Error flows

- **4. The person gives an empty answer.** The tool says that an answer, "later" or "not applicable" is needed, and asks again. Nothing is written.
- **4. The answer contradicts an earlier one.** The tool shows both and asks which one stands. It never picks one itself ([BR-F11-03](../../../02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)).
- **5. The record cannot be written.** The tool names the file and the reason, keeps the answer in the conversation and asks again to save it. It does not go on to the next topic until the answer is saved.
- **5. The record was edited by hand and no longer parses.** The tool names the line, keeps the person's text, and stops. It never rewrites a file it cannot read ([E-F11-01](../../../02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md)).
- **Any step. The AI coding tool session ends.** The record keeps the answers given. The next start offers to resume ([UC-F11-04](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md)).

## 📏 Business rules

[BR-F11-01](../../../02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md), [BR-F11-03](../../../02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md), [BR-F11-04](../../../02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md), [BR-F11-05](../../../02-functional/f11-requirements-interview/business-rules/br-f11-05-graphical-interface-topics-are-asked-only-of-a-project-that-has-one.md), [BR-F11-06](../../../02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md), [BR-F4-04](../../../02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md).

## 🗃️ Entities

[E-F11-01](../../../02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md), [E-F11-02](../../../02-functional/f11-requirements-interview/data/e-f11-02-question-catalogue.md), [E-F11-03](../../../02-functional/f11-requirements-interview/data/e-f11-03-topic.md), [E-F11-04](../../../02-functional/f11-requirements-interview/data/e-f11-04-answer.md).

## 🎛️ Commands and configuration

- The skill `interview`, or `hscaffold interview [--topic <id>]` (Proposed).
- `harness.yaml`: `specs.interview.record` (Proposed). The functional answers set no other key.

## 📁 Files written

`INTERVIEW.md` only, after each answer. Nothing in the user's scope, and no specification page: the generation is [UC-F4-04](../../../02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md).

## 🪛 Adapters involved

The AI coding tool adapter of the tool in use ([I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)), for structured questions where the tool has them and numbered options in plain text where it has not ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).

## 🤖 AI involvement

The agent asks, explains, proposes options and writes the person's answers. It may offer a proposal when the person asks for one, always marked "(Proposed)". It must never record an answer the person did not give, never merge two answers into a new one, and never state a fact in the record that nobody said ([BR-F4-04](../../../02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)).

## 🖥️ Terminal screens

[S-F11-01](../../../02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md) (each question), [S-F11-02](../../../02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md) (the coverage at the end of the part).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Take the next functional topic"] --> B{"Its condition holds?"}
    B -- "No, no graphical interface" --> B1["Mark the topic not applicable with its reason"]
    B1 --> Z
    B -- "Yes" --> C["Introduce the topic"]
    C --> D["Ask one question with its options"]
    D --> E{"What does the person answer?"}
    E -- "An option or a free answer" --> F["Write the answer, state answered"]
    E -- "Propose" --> G["Propose an answer, state proposed"]
    E -- "Later" --> H["Record the reason, topic open"]
    E -- "Not applicable" --> I["Record the reason, topic not applicable"]
    E -- "Empty" --> X1["Error: ask again, write nothing"]
    X1 --> D
    F --> J{"The answer contradicts an earlier one?"}
    J -- "Yes" --> X2["Show both and ask which stands"]
    X2 --> F
    J -- "No" --> K{"More questions in the topic?"}
    G --> K
    K -- "Yes" --> D
    K -- "No" --> L["Summarise the topic and ask to confirm"]
    H --> Z
    I --> Z
    L --> Z{"More topics?"}
    Z -- "Yes" --> A
    Z -- "No" --> M["Show the coverage and offer the technical part or the review"]
    F --> W{"The record can be written?"}
    W -- "No" --> X3["Error: name the file and ask again to save"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Person
    participant T as AI coding tool
    participant H as hscaffold
    participant R as INTERVIEW.md
    T->>H: next functional topic
    H-->>T: topic, questions, options
    T->>P: question with options, recommended first
    P->>T: answer
    T->>R: write the answer, date, who
    R-->>T: saved
    T->>P: next question
    P->>T: later
    T->>R: topic open with its reason
    T->>P: topic summary, confirm
    P->>T: confirmed
    T->>R: topic answered
```

## ☑️ Acceptance criteria

1. Given a started interview, when the person answers a question, then `INTERVIEW.md` holds the answer with its date and the person's name before the next question is shown.
2. Given a question shown to the person, when it appears, then it has two to four options, the first marked "(Recommended)", and a free answer is accepted.
3. Given the answer "later", when it is given, then the topic is `open` and the review lists it.
4. Given the answer "propose", when it is given, then the recorded answer is in state `proposed`, is marked "(Proposed)" and is not counted as answered until the person chooses it.
5. Given a project with no graphical interface, when the functional part runs, then no topic about screens, devices, themes or mock-ups is asked and each is `not-applicable` with its reason.
6. Given the session is closed after three answers, when the interview is resumed, then the three answers are in the record and the fourth question is shown.
7. Given an answer that contradicts an earlier one, when it is given, then both are shown and neither is written over the other until the person chooses.

## 🎚️ Non-functional notes

- Writing an answer takes under 200 ms on a record of 200 topics (Proposed), so the interview never waits on the file.
- The record is UTF-8, `\n` line endings, on every system ([REQ-T07-05](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md)). Questions are in English in the first release (Proposed).
- The conversation holds the person's words. No answer is sent anywhere but to the AI coding tool the person chose.

## 📝 Related use cases

Before: [UC-F11-01](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md). After: [UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md), [UC-F11-05](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md). Alternative: [UC-F11-07](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md) on an existing project.

## ❓ Open questions

None: the interview is decided ([Q6](../../../07-questions/q6-specification-interview-module.md) is answered by [D30](../../../06-decisions/product/d30-requirements-interview-skill.md)). The "(Proposed)" items wait for the owner.

---

⬅️ [UC-F11-01 Start the requirements interview](uc-f11-01-start-the-requirements-interview.md) · ⬆️ [Up](README.md) · ➡️ [UC-F11-03 Define the technical requirements](uc-f11-03-define-the-technical-requirements.md)
