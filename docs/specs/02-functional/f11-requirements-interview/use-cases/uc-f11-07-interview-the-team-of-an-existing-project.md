🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎤 [F11 Requirements interview](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F11-07 Interview the team of an existing project

# 📝 UC-F11-07 Interview the team of an existing project

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

On an existing project, the interview starts from what the adoption scan found: each technical answer the scan can give is proposed and marked "(Proposed)", and the team confirms, changes or rejects it. The functional part is proposed from the project's own documents where they exist.

## 👤 Personas

[U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md) (starts it), [U01](../../../01-users/personas/u01-team-lead.md) (confirms the technical answers for the team), [U05](../../../01-users/personas/u05-product-owner.md) (confirms the functional ones).

## 🎯 Goal

An interview record of an existing project in which every answer is either given by a person or a proposal the person confirmed, with nothing asked that the repository already shows.

## ⚡ Trigger

`hscaffold interview` or `/interview` in a folder that holds a project ([UC-F11-01](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md), alternative 3a), or the choice "Use the scan" after `hscaffold adopt --scan-only` ([UC-F2-01](../../../02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md)).

## ⏰ Frequency

Once at adoption, by one or several people ([D27](../../../06-decisions/product/d27-several-people-work-with-the-tool.md)).

## 🛫 Preconditions

- The folder holds code ([UC-F2-01](../../../02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md)). An empty folder goes through [UC-F11-01](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md) with no scan.
- The scan is read-only: it changes no file of the project ([BR-F2-01](../../../02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md)).

## 🛬 Postconditions

- **Success:** the record holds, for each topic the scan could answer, a proposal in state `proposed` with its source file and line. Each proposal the team confirmed is `answered`, by name. Each topic the scan could not answer is asked as a normal question. The harness keys answered are in `harness.yaml`.
- **Failure or stop:** the proposals made stay in the record as `proposed`, and the interview can resume ([UC-F11-04](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md)).

## 👣 Main flow

1. The tool runs the adoption scan of [UC-F2-01](../../../02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), or reads its result if it is in the adoption report ([E-F2-03](../../../02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md)). It changes no file.
2. The tool maps each finding to a topic of the catalogue, with the topic's `harness.yaml` key where it has one: languages found to `languages`, the Git host to `git.host`, the AI tool files to `ai-tools`, the CI to its topic, the specifications folder to the specifications topic (Proposed mapping).
3. The tool writes each as a proposal with its source and marks it "(Proposed)" in the record ([BR-F11-03](../../../02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)).
4. The tool shows the proposals topic by topic, and asks for each: confirm, change or reject. A proposal is shown first as the "(Proposed)" option of the question, then the other options, then a free answer ([BR-F11-04](../../../02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md), [S-F11-01](../../../02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md)).
5. A confirmed proposal becomes `answered`, given by the person who confirmed. A harness answer is then written to `harness.yaml` ([UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md)).
6. For the topics the scan did not answer, the tool asks the question as usual. For the functional topics it may propose from the README and the documents of the project, each with its source (Proposed).
7. The tool goes to the review ([UC-F11-05](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md)).

## 🛤️ Alternative flows

- **4a. Several people.** Each answer records who gave it. A proposal confirmed by one person is not re-asked of the others, and a different answer from another person is shown for the team to settle (Proposed, [D27](../../../06-decisions/product/d27-several-people-work-with-the-tool.md)).
- **4b. The person rejects a proposal.** The topic becomes a normal question, and the rejected text is kept in its history.
- **6a. The project has specifications already.** The tool proposes the functional answers from them, each with the page it comes from, and says the generation will not overwrite pages that exist ([UC-F4-04](../../../02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md)).
- **6b. The project is in no Git repository.** The Git host is proposed as `plain`.

## 🚨 Error flows

- **1. The scan finds nothing it recognises.** The tool says so and runs the interview with no proposals.
- **1. The scan cannot read a file.** The tool lists the file, proposes nothing from it and goes on.
- **3. Two sources disagree**, for example two languages in the build files and one in the CI. The tool proposes both, as a list, with each source, and asks.
- **5. A proposed value is invalid for its key.** The tool shows it as a proposal in the record only, writes no key and asks the question ([UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md)).
- **Any step. The session ends.** The record keeps the proposals ([UC-F11-04](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md)).

## 📏 Business rules

[BR-F11-01](../../../02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md), [BR-F11-03](../../../02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md), [BR-F11-04](../../../02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md), [BR-F11-07](../../../02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md), [BR-F2-03](../../../02-functional/f02-project-adoption/business-rules/br-f2-03-an-inferred-convention-stays-proposed-until-confirmed.md), [BR-F4-04](../../../02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md).

## 🗃️ Entities

[E-F11-01](../../../02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md), [E-F11-03](../../../02-functional/f11-requirements-interview/data/e-f11-03-topic.md), [E-F11-04](../../../02-functional/f11-requirements-interview/data/e-f11-04-answer.md), [E-F2-03](../../../02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md), [E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md).

## 🎛️ Commands and configuration

- `hscaffold interview` and the skill, with the scan run first (Proposed). `hscaffold adopt --scan-only` is the command of [UC-F2-01](../../../02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md).
- `harness.yaml`: the keys confirmed, and `specs.interview.record` (Proposed).

## 📁 Files written

`INTERVIEW.md` and `harness.yaml`. The scan writes nothing in the project, and the adoption report is only read ([E-F2-03](../../../02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md)).

## 🪛 Adapters involved

The AI coding tool adapter in use ([I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)). The scan's own readers: the Git host and language detectors of [UC-F2-01](../../../02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md).

## 🤖 AI involvement

The agent may propose answers from what the scan and the documents show, each with its source. It must never record a proposal as an answer, never read secrets, and never invent a fact the sources do not state ([BR-F11-03](../../../02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md), [BR-F4-04](../../../02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)).

## 🖥️ Terminal screens

[S-F11-01](../../../02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md) (a question with a proposed option), [S-F11-02](../../../02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md) (the coverage with its proposals).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Start the interview in a folder that holds a project"] --> B["Run or read the adoption scan"]
    B --> C{"The scan found something?"}
    C -- "No" --> E1["Say so, interview with no proposals"]
    C -- "Yes" --> D["Map each finding to a topic"]
    D --> E{"Two sources disagree?"}
    E -- "Yes" --> E2["Propose both with their sources"]
    E -- "No" --> F["Write each as a proposal with its source"]
    E2 --> F
    F --> G["Show the proposals topic by topic"]
    G --> H{"What does the person decide?"}
    H -- "Confirm" --> I["Proposal becomes answered, by name"]
    H -- "Change" --> J["Ask the question, record the new answer"]
    H -- "Reject" --> K["Ask the question, keep the rejected text"]
    I --> L{"The topic has a harness key?"}
    L -- "Yes, valid" --> M["Write harness.yaml"]
    L -- "Yes, invalid" --> E3["Error: keep it in the record only"]
    L -- "No" --> N
    M --> N{"More proposals?"}
    E3 --> N
    J --> N
    K --> N
    N -- "Yes" --> G
    N -- "No" --> O["Ask the topics the scan did not answer"]
    O --> P["Go to the review, UC-F11-05"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Person
    participant T as AI coding tool
    participant H as hscaffold
    participant S as Adoption scan
    participant R as INTERVIEW.md
    participant Y as harness.yaml
    P->>H: hscaffold interview
    H->>S: scan the project, read only
    S-->>H: languages, host, CI, AI tool files
    H->>R: write the proposals with their sources
    H->>T: start the session on the skill
    T->>P: Python found in pyproject.toml, confirm
    P->>T: confirm
    T->>R: proposed becomes answered
    H->>Y: write languages
    T->>P: next question
```

## ☑️ Acceptance criteria

1. Given a repository with a `pyproject.toml`, when the interview starts, then the languages topic shows Python as "(Proposed)" with `pyproject.toml` as its source, and `harness.yaml` has no `languages` key until the person confirms.
2. Given a confirmed proposal, when it is saved, then the record shows the person's name and the date, and the source is kept.
3. Given a rejected proposal, when it is rejected, then the question is asked normally and the rejected text is in the history.
4. Given a folder with no recognised file, when the interview starts, then it runs with no proposal and says so.
5. Given the scan, when it ends, then the hash of the project's files is the same as before.
6. Given two files that name different languages, when the proposals are made, then both are proposed with their sources and none is chosen.

## 🎚️ Non-functional notes

- The scan reads files only and makes no network call.
- The scan of a repository of 100,000 files ends in under 30 seconds (Proposed).
- No secret found by the scan is shown, proposed or written ([BR-F1-06](../../../02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)).

## 📝 Related use cases

Before: [UC-F2-01](../../../02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [UC-F11-01](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md). After: [UC-F11-05](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md), [UC-F2-06](../../../02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md). Instead for an empty project: [UC-F11-02](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md) and [UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md).

## ❓ Open questions

None: no choice of this page is waiting for an answer, apart from its "(Proposed)" items.

---

⬅️ [UC-F11-06 Revisit a topic after a change](uc-f11-06-revisit-a-topic-after-a-change.md) · ⬆️ [Up](README.md) · ➡️ [UC-F11-08 Facilitate the interview](uc-f11-08-facilitate-the-interview.md)
