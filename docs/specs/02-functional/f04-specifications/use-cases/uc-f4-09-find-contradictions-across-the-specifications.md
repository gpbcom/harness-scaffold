🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F4-09 Find contradictions across the specifications

# 📝 UC-F4-09 Find contradictions across the specifications

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A [U05](../../../01-users/personas/u05-product-owner.md), a [U02](../../../01-users/personas/u02-developer.md) or the CI looks for pages that cite the same IDs and state different values, limits or rules. The candidates are found from the ID graph, confirmed by an agent when an AI coding tool is set up, and shown to the person as clarification questions. The search never refuses a change and never edits a page ([BR-F4-08](../business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)).

## 👤 Personas

[U05](../../../01-users/personas/u05-product-owner.md), [U02](../../../01-users/personas/u02-developer.md), [U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md).

## 🎯 Goal

The person learns, before a change is merged, that two pages disagree, sees both statements side by side, and chooses which one holds.

## ⚡ Trigger

`hscaffold spec check`, which runs the contradiction search on the pages a change touches, or `hscaffold spec contradictions` (Proposed) over the whole corpus. Phase P3 (T3.36).

## ⏰ Frequency

On every change of the specifications, and over the whole corpus before a release.

## 🛫 Preconditions

- The ID graph can be built: the IDs check passes ([E-F4-02](../data/e-f4-02-specification-id.md)).
- Optional: an AI coding tool is set up, to confirm the candidates.

## 🛬 Postconditions

- **Always:** no page changed and the exit code is the structural one ([BR-F4-08](../business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)).
- **With candidates:** one clarification question each ([E-F4-06](../data/e-f4-06-clarification-question.md)).

## 👣 Main flow

1. The person runs `hscaffold spec check`, or `hscaffold spec contradictions`.
2. The engine builds the ID graph: each page and the IDs it cites.
3. For each changed page, the engine finds the pages that cite at least two of the same IDs ([UC-F4-10](uc-f4-10-list-what-a-change-touches.md)).
4. For each pair, it extracts the numbers, limits, units, enum values and modal verbs next to the shared IDs, and keeps the pairs whose values differ.
5. When an AI coding tool is set up, an agent reads each pair and says whether the two statements really contradict. A pair it clears is dropped. Without a tool, the candidates are kept as "possible".
6. Each remaining pair becomes a clarification question: the two statements with their pages and lines, and the options (the first page holds, the second holds, both hold for different cases, neither: write a new value), the recommended one first.
7. In a terminal the questions are asked, and with no terminal they are warnings ([S-F4-02](../screens/s-f4-02-clarification-questions.md)).
8. An answer is applied only as a proposed edit, with the person's approval ([BR-F3-08](../../f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)).

## 🛤️ Alternative flows

- **A1, from step 1: JSON.** `--format json` lists the candidates apart from the findings.
- **A2, from step 5: the agent cannot be reached.** The candidates are kept as "possible" and a warning says so.
- **A3, from step 6: the person answers "both hold".** The answer is recorded and the pair is not asked again unless a statement changes.

## 🚨 Error flows

- **E1, step 2: the IDs check fails.** The search is skipped for the pages concerned, a warning names them, and the structural report lists the breach as before.
- **E2, step 5: the agent answers outside its brief.** The answer is dropped and the candidate is kept as "possible".
- **E3, step 8: an approved edit cannot be applied.** Nothing is written and the question stays open.

## 📏 Business rules

[BR-F4-08](../business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [BR-F4-04](../business-rules/br-f4-04-nothing-is-invented.md), [BR-F11-03](../../f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md).

## 🗃️ Entities

[E-F4-06](../data/e-f4-06-clarification-question.md), written. [E-F4-02](../data/e-f4-02-specification-id.md), [E-F4-01](../data/e-f4-01-specification-page.md), read.

## 🎛️ Commands and configuration

- `hscaffold spec contradictions [--format json]` (Proposed), and the contradiction check of `hscaffold spec check`, listed in `specs.checks` (Proposed).
- `harness.yaml`: `ai-tools`, to confirm candidates ([E-F1-01](../../f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md)).

## 📁 Files written

None by the search. The record of the questions: `.hscaffold/clarifications/` (Proposed).

## 🪛 Adapters involved

An AI coding tool adapter of `ai-tools`, only to confirm a candidate.

## 🤖 AI involvement

An agent reads two statements and says whether they contradict. It never decides which one holds, never edits a page and never changes the exit code. The person decides ([BR-F11-03](../../f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)).

## 🖥️ Terminal screens

[S-F4-02](../screens/s-f4-02-clarification-questions.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run the contradiction search"] --> B{"IDs check passes?"}
    B -->|no| E1["Warning: pages skipped"]
    B -->|yes| C["Build the ID graph"]
    E1 --> C
    C --> D["Find pages citing the same IDs"]
    D --> E["Compare values, limits and rules next to the IDs"]
    E --> F{"Values differ?"}
    F -->|no| Z["Print the structural result"]
    F -->|yes| G{"An AI tool set up?"}
    G -->|yes| H["Agent confirms or clears the pair"]
    G -->|no| I["Keep the pair as possible"]
    H -->|"agent unreachable"| I
    H --> J["Build one clarification question per pair"]
    I --> J
    J --> K{"A terminal?"}
    K -->|no| L["Print each as a warning"]
    K -->|yes| M["Ask, with the recommended option first"]
    M --> N["Proposed edit, applied only if approved"]
    L --> Z
    N --> Z
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Person
    participant H as hscaffold
    participant E as Engine specs module
    participant A as Agent
    participant F as Specifications folder
    P->>H: hscaffold spec contradictions
    H->>E: search
    E->>F: read pages and IDs
    F-->>E: ID graph
    E->>E: pair pages, compare values
    E->>A: confirm each candidate pair
    A-->>E: contradiction or not
    E-->>H: questions
    H-->>P: both statements and the options
    P-->>H: answer
    H->>P: proposed edit, to approve
    H->>F: write only an approved edit
```

## ☑️ Acceptance criteria

1. Given two pages that cite the same two IDs and give a timeout of 5 seconds and of 10 seconds, when the search runs, then one question shows both statements with their pages and lines.
2. Given no AI coding tool, when the search runs, then the pair is kept as "possible" and shown.
3. Given an agent that clears a pair, when the search runs, then that pair is not shown.
4. Given no terminal, when the search runs, then each question is a warning and the exit code is unchanged.
5. Given the answer "both hold", when the search runs again, then the pair is not asked again.
6. Given a corpus with contradictions only, when `hscaffold spec check` runs, then the exit code is `0`.
7. Given any run, when it ends, then no page changed.

## 🎚️ Non-functional notes

- Candidates come from the graph, so the cost grows with the pages that share IDs, not with the square of the corpus (Proposed target: under 30 seconds for 1 000 pages without an agent).
- The agent receives only the two statements, never the rest of the corpus (Proposed).

## 📝 Related use cases

[UC-F4-03](uc-f4-03-check-the-specifications.md), [UC-F4-08](uc-f4-08-check-the-wording-and-terminology-of-a-change.md), [UC-F4-10](uc-f4-10-list-what-a-change-touches.md).

## ❓ Open questions

None.

---

⬅️ [UC-F4-08 Check the wording and terminology of a change](uc-f4-08-check-the-wording-and-terminology-of-a-change.md) · ⬆️ [Up](README.md) · ➡️ [UC-F4-10 List what a change touches](uc-f4-10-list-what-a-change-touches.md)
