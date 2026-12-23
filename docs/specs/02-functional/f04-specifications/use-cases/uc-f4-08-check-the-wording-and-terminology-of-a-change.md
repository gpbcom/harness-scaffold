🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F4-08 Check the wording and terminology of a change

# 📝 UC-F4-08 Check the wording and terminology of a change

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A [U05](../../../01-users/personas/u05-product-owner.md), a [U02](../../../01-users/personas/u02-developer.md) or the CI changes the specifications, and `hscaffold spec check` also reads the wording and the terminology of what changed: requirement words, vague words, terms missing from the glossary, two words for one term, drift across the whole corpus and quality words with no measure. Every finding is a clarification question to the person. None refuses the change, rewrites a page or changes the exit code ([BR-F4-08](../business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)).

## 👤 Personas

[U05](../../../01-users/personas/u05-product-owner.md), [U02](../../../01-users/personas/u02-developer.md), [U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md).

## 🎯 Goal

The person is asked about every ambiguous or inconsistent word of a change before it is merged, with the options and the recommended one first, and the behaviour of the check is otherwise exactly what it was ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## ⚡ Trigger

Every run of `hscaffold spec check` ([UC-F4-03](uc-f4-03-check-the-specifications.md)), so on every change of the specifications: by hand, by a hook, by CI and by the done check of a ticket ([UC-F5-05](../../f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)). Phase P3 (T3.33, T3.34).

## ⏰ Frequency

After every page edit and in every pull request that touches `docs/specs/`.

## 🛫 Preconditions

- The specifications folder exists and its pages follow their templates ([UC-F4-01](uc-f4-01-create-the-specifications-folder.md)).
- Optional: a glossary page (`specs.glossary`, Proposed) and a list of vague words (`specs.wording`, Proposed). Without them, the glossary check has no term to compare and the wording check uses the default list (Proposed).

## 🛬 Postconditions

- **Always:** the exit code is the one the structural checks give, and no page changed ([BR-F4-08](../business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)).
- **With findings:** each one is a clarification question ([E-F4-06](../data/e-f4-06-clarification-question.md)) shown to the person, or a warning in the report when there is no terminal.

## 👣 Main flow

1. The person runs `hscaffold spec check`, or a hook or CI does.
2. The structural checks run as before ([UC-F4-03](uc-f4-03-check-the-specifications.md)).
3. The wording check reads each changed page. A requirement must use SHALL or MUST and have a scenario, no `TBD` may be left, a statement must stay under a length limit (Proposed: 60 words), and the words of the vague list are flagged ("quickly", "user-friendly", "etc.", "as appropriate").
4. The measure check reads each non-functional requirement and each quality word: a requirement with no measure and no target is flagged ([BR-F4-09](../business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md)).
5. The glossary check reads each term the changed pages use: a term absent from the glossary, or a second word for a term the glossary defines, is flagged ([BR-F4-10](../business-rules/br-f4-10-one-term-one-word.md), [E-F4-04](../data/e-f4-04-glossary-term.md)).
6. The drift check compares the words of the changed pages with the whole corpus: a word the corpus uses in another sense, or another spelling of a term, is flagged.
7. Each finding becomes one clarification question with its options, the recommended one first ([E-F4-06](../data/e-f4-06-clarification-question.md)).
8. In a terminal, the questions are asked one at a time after the report ([S-F4-02](../screens/s-f4-02-clarification-questions.md)). With no terminal, each becomes a warning line of the report.
9. An answer is applied only with the person's approval, as a proposed edit shown in a preview ([BR-F3-08](../../f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)). The command exits with the structural result.

## 🛤️ Alternative flows

- **A1, from step 1: JSON.** `--format json` prints the findings and, apart, the questions, as lists of objects. The exit code is the same.
- **A2, from step 3: switched off.** A project may list the checks it runs in `specs.checks`. A check not listed does not run and asks nothing.
- **A3, from step 1: changed pages only.** `--changed --base <ref>` reads the changed pages, while the glossary and the drift check still read the whole corpus.
- **A4, from step 8: the person answers "keep as it is".** The answer is recorded, and the same finding on the same text is not asked again ([E-F4-06](../data/e-f4-06-clarification-question.md)).
- **A5, from step 8: the person skips.** The question stays open and is raised again at the next run.

## 🚨 Error flows

- **E1, step 3: the glossary page is unreadable.** The glossary and drift checks are skipped, one warning names the page, and the other checks run.
- **E2, step 3: the vague-word list names a word twice or is not a list.** `harness.yaml` is refused as for any invalid key, with exit `2` ([REQ-T01-02](../../../03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md)).
- **E3, step 9: the approved edit cannot be applied** (the line moved). The edit is not applied, the question stays open, and nothing is written.
- **E4, step 8: the terminal is closed during the questions.** The unanswered ones become warnings, and the exit code is unchanged.

## 📏 Business rules

[BR-F4-08](../business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [BR-F4-09](../business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md), [BR-F4-10](../business-rules/br-f4-10-one-term-one-word.md), [BR-F4-03](../business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md), [BR-F4-04](../business-rules/br-f4-04-nothing-is-invented.md), [BR-F11-04](../../f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md) (the way a question is asked).

## 🗃️ Entities

[E-F4-04](../data/e-f4-04-glossary-term.md), read. [E-F4-06](../data/e-f4-06-clarification-question.md), written. [E-F4-01](../data/e-f4-01-specification-page.md), read.

## 🎛️ Commands and configuration

- `hscaffold spec check [--format text|json]` (Proposed, as in [UC-F4-03](uc-f4-03-check-the-specifications.md)).
- `harness.yaml`: `specs.wording` (the vague words, the length limit), `specs.glossary` (the glossary page), `specs.checks` (the checks switched on, all by default). All optional (Proposed names).

## 📁 Files written

None by the check. An approved edit of a page is written by the person's confirmation, as a proposed change shown first. The record of the questions: `.hscaffold/clarifications/` (Proposed).

## 🪛 Adapters involved

None. The checks are deterministic. An AI coding tool adapter is used only to word the options when one is set up.

## 🤖 AI involvement

The detection is deterministic. An agent, when one is set up, may word the options of a question and propose the recommended one. It never answers the question, never edits a page without the person's approval and never changes the exit code ([BR-F4-08](../business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [BR-F11-03](../../f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)).

## 🖥️ Terminal screens

[S-F4-01](../screens/s-f4-01-specification-check-report.md) (the report), [S-F4-02](../screens/s-f4-02-clarification-questions.md) (the questions).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run hscaffold spec check"] --> B["Run the structural checks"]
    B --> C["Wording check on the changed pages"]
    C --> D["Measure check on quality words"]
    D --> E["Glossary check"]
    E -->|"glossary unreadable"| E1["Warning: glossary and drift skipped"]
    E --> F["Drift check over the corpus"]
    E1 --> G
    F --> G{"Any finding?"}
    G -->|no| H["Print the structural result"]
    G -->|yes| I["Build one clarification question per finding"]
    I --> J{"A terminal?"}
    J -->|no| K["Print each question as a warning"]
    J -->|yes| L["Ask one question at a time"]
    L -->|"person skips or closes"| M["Question stays open, warning"]
    L -->|answer| N["Show the proposed edit"]
    N -->|approved| O["Apply the edit"]
    N -->|"not approved"| P["Nothing written"]
    K --> H
    M --> H
    O --> H
    P --> H
    H --> Q["Exit with the structural exit code"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Person
    participant H as hscaffold
    participant E as Engine specs module
    participant F as Specifications folder
    P->>H: hscaffold spec check
    H->>E: run the checks
    E->>F: read changed pages, glossary, corpus
    F-->>E: pages, terms, IDs
    E->>E: structural checks, then wording, measure, glossary, drift
    E-->>H: findings, questions
    H-->>P: report with the structural result
    H->>P: question 1 with its options, recommended first
    P-->>H: answer
    H->>P: proposed edit
    P-->>H: approve or decline
    H->>F: write only an approved edit
    H-->>P: exit code of the structural checks
```

## ☑️ Acceptance criteria

1. Given a requirement that says "SHOULD respond quickly" with no scenario, when `hscaffold spec check` runs, then it raises questions for the missing SHALL or MUST, the missing scenario and the word "quickly", and the exit code is the one the structural checks give.
2. Given a page with `TBD`, when the check runs, then a question is raised and no page changes.
3. Given a term absent from the glossary, when the check runs, then a question lists the options, with "add it to the glossary" or the closest term first as the recommended one.
4. Given two words for one glossary term, when the check runs, then a question names both pages.
5. Given no terminal, when the check runs, then each question is a warning line and the exit code is unchanged.
6. Given `--format json`, when the check runs, then the questions are a list apart from the findings.
7. Given a tree with only semantic findings, when the check runs, then the exit code is `0` ([BR-F4-08](../business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)).
8. Given the answer "keep as it is", when the check runs again on the same text, then the question is not asked again.
9. Given a check not listed in `specs.checks`, when `hscaffold spec check` runs, then it does not run.

## 🎚️ Non-functional notes

- The checks read only: about 1 000 pages in under 20 seconds (Proposed).
- The vague-word list and the length limit are data, never code ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- Questions are sorted by page then line, so two runs print the same text.

## 📝 Related use cases

[UC-F4-03](uc-f4-03-check-the-specifications.md), [UC-F4-09](uc-f4-09-find-contradictions-across-the-specifications.md), [UC-F4-10](uc-f4-10-list-what-a-change-touches.md), [UC-F5-05](../../f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md).

## ❓ Open questions

None.

---

⬅️ [UC-F4-07 Collect the findings of a retro-spec run](uc-f4-07-collect-the-findings-of-a-retro-spec-run.md) · ⬆️ [Up](README.md) · ➡️ [UC-F4-09 Find contradictions across the specifications](uc-f4-09-find-contradictions-across-the-specifications.md)
