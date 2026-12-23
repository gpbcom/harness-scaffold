🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 🔀 [Flows](README.md) › 🔀 FL-F4-03 From a change to its clarifications

# 🔀 FL-F4-03 From a change to its clarifications

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A change of the specifications goes through the structural checks, which keep their result, and through the semantic checks, which only ask. The person answers the questions, and only an approved edit is written. With no terminal, the questions are warnings. The exit code is the one of the structural checks throughout ([BR-F4-08](../business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)).

## 👤 Personas

[U05](../../../01-users/personas/u05-product-owner.md), [U02](../../../01-users/personas/u02-developer.md), [U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["A change of the specifications"] --> B["Run hscaffold spec check"]
    B --> C["Structural checks"]
    C --> D["Semantic checks: wording, measure, glossary, drift, contradiction"]
    D --> E{"Any finding?"}
    E -->|no| F["Print the structural result"]
    E -->|yes| G["One clarification question per finding, recommended option first"]
    G --> H{"A terminal?"}
    H -->|no| I["Each question is a warning, nothing changed"]
    H -->|yes| J["Ask one question at a time"]
    J -->|skip or terminal closed| K["Question stays open, warning"]
    J -->|keep as it is| L["Record the answer, not asked again for this text"]
    J -->|a choice| M["Show the proposed edit"]
    M -->|declined| N["Nothing written"]
    M -->|approved| O["Write the edit"]
    O -->|"edit cannot be applied"| P["Nothing written, question stays open"]
    I --> F
    K --> F
    L --> F
    N --> F
    O --> F
    P --> F
    F --> Q["Exit code of the structural checks"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Person
    participant H as hscaffold
    participant E as Engine specs module
    participant F as Specifications folder
    Person->>F: edit a page
    Person->>H: hscaffold spec check
    H->>E: run every check
    E->>F: read pages, glossary, corpus
    F-->>E: pages and IDs
    E->>E: structural, then semantic checks
    E-->>H: findings and questions
    H-->>Person: report, then question 1 with its options
    Person-->>H: answer
    H->>Person: proposed edit
    Person-->>H: approve
    H->>F: write the approved edit
    H-->>Person: exit code of the structural checks
```

## 👣 Steps

1. **Change.** The person or an agent edits a page ([UC-F4-02](../use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md), [UC-F4-11](../use-cases/uc-f4-11-propose-a-change-as-a-delta.md)).
2. **Check.** `hscaffold spec check` runs the structural checks ([UC-F4-03](../use-cases/uc-f4-03-check-the-specifications.md)), then the wording, measure, glossary and drift checks ([UC-F4-08](../use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md)) the contradiction search ([UC-F4-09](../use-cases/uc-f4-09-find-contradictions-across-the-specifications.md)) and the persona and entity usage and duplicate checks ([UC-F4-12](../use-cases/uc-f4-12-check-that-every-persona-and-entity-is-used-and-named-once.md)), which refuse the change while a finding has no option picked ([D58](../../../06-decisions/product/d58-an-unclear-persona-or-entity-refuses-the-change.md)).
3. **Questions.** Each finding becomes a clarification question with its options, the recommended one first ([E-F4-06](../data/e-f4-06-clarification-question.md)).
4. **Report.** The failures and the questions are listed apart, and the exit code is the structural one ([S-F4-01](../screens/s-f4-01-specification-check-report.md)).
5. **Answer.** In a terminal, the person answers each question ([S-F4-02](../screens/s-f4-02-clarification-questions.md)). With no terminal, each is a warning and nothing is asked.
6. **Approve.** An answer becomes a proposed edit. It is written only after the person approves it ([BR-F3-08](../../f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)).
7. **Run again.** An answered question is not asked again for the same text. A skipped one is.

## 🚨 Errors

- **The glossary page is unreadable:** the glossary and drift checks are skipped with one warning, and the other checks run.
- **The agent that words the options is unreachable:** the options come from the engine's own list, and the question is still asked.
- **The terminal closes during the questions:** the unanswered ones become warnings, and nothing is written.
- **An approved edit cannot be applied:** nothing is written and the question stays open.
- **A semantic check crashes:** one warning names the check, the others run, and the exit code is the structural one.

## ❓ Open questions

None.

---

⬅️ [FL-F4-02 Specify code from the code](fl-f4-02-specify-code-from-the-code.md) · ⬆️ [Up](README.md)
