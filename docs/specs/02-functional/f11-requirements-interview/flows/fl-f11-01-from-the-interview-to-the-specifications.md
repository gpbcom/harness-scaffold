🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎤 [F11 Requirements interview](../README.md) › 🔀 [Flows](README.md) › 🔀 FL-F11-01 From the interview to the specifications

# 🔀 FL-F11-01 From the interview to the specifications

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

From an idea or an existing project to a set of specification pages: the person is interviewed on the functional and the technical requirements, reviews and confirms the record `INTERVIEW.md`, and the specifications are generated from the record alone ([UC-F4-04](../../../02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md)).

## 👤 Personas

[U05](../../../01-users/personas/u05-product-owner.md), [U01](../../../01-users/personas/u01-team-lead.md), [U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md) (existing project).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Start the interview"] --> B{"The folder holds a project?"}
    B -- "Yes" --> B1["Scan and propose answers, UC-F11-07"]
    B -- "No" --> C["Functional part, UC-F11-02"]
    B1 --> C
    C --> D["Technical part, UC-F11-03"]
    D --> E{"Every topic has a state?"}
    E -- "No" --> X1["Error: list the pending topics and go back"]
    X1 --> C
    E -- "Yes" --> F["Review and confirm, UC-F11-05"]
    F --> G{"The record is confirmed?"}
    G -- "No" --> X2["Stop: the record stays in review"]
    G -- "Yes" --> H["Generate the specifications from the record, UC-F4-04"]
    H --> I{"The generator reads only INTERVIEW.md?"}
    I -- "Yes" --> J["Check the specifications, UC-F4-03"]
    J --> K{"The check prints nothing?"}
    K -- "No" --> X3["Error: findings go back to the generator"]
    X3 --> J
    K -- "Yes" --> L["Specifications ready, open topics are open questions"]
    L --> M["A change later: revisit a topic, UC-F11-06"]
    M --> F
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Person
    participant T as AI coding tool
    participant H as hscaffold
    participant R as INTERVIEW.md
    participant G as Generator of UC-F4-04
    participant S as Specifications folder
    P->>T: interview
    loop each topic
        T->>P: question with options
        P->>T: answer
        T->>R: write the answer
    end
    P->>T: review and confirm
    T->>R: status confirmed
    P->>H: generate the specifications
    H->>R: read the confirmed record
    H->>G: record, templates
    G->>S: one page per item, open topics as questions
    H->>S: check the specifications
    S-->>P: findings, or nothing
```

## 👣 Steps

1. **Start.** The person starts the interview, and the skill is rendered if it is missing ([UC-F11-01](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md)).
2. **Propose, on an existing project.** The adoption scan proposes answers, each "(Proposed)" ([UC-F11-07](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md)).
3. **Functional requirements.** Vision, users, capabilities, use cases, rules, data and screens, one question at a time ([UC-F11-02](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md)).
4. **Technical requirements.** The topics of the catalogue, with the harness answers written to `harness.yaml` ([UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md), [FL-F11-02](../../../02-functional/f11-requirements-interview/flows/fl-f11-02-from-the-technical-answers-to-the-project-setup.md)).
5. **Pause and resume** as often as needed ([UC-F11-04](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md)).
6. **Review and confirm.** Proposals confirmed, open topics settled or left open, the record confirmed ([UC-F11-05](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md)).
7. **Generate.** The specifications are generated from the confirmed record, and only from it: each answer becomes a decision, each open topic an open question ([UC-F4-04](../../../02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md), [BR-F11-06](../../../02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md)). This flow links the generation and does not specify it.
8. **Check.** The generated pages are checked ([UC-F4-03](../../../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md)).
9. **Change.** A later change reopens a topic and returns to step 6 ([UC-F11-06](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md)).

## 🚨 Errors

- **Topics still pending at the review:** the review lists them and goes back to the questions ([BR-F11-01](../../../02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md)).
- **The record is not confirmed:** the generation refuses it and says to confirm it first (Proposed, [BR-F11-06](../../../02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md)).
- **The record no longer parses:** the generation names the line and writes nothing.
- **The check of the generated pages fails:** the findings go back to the generator ([UC-F4-04](../../../02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md)). The record is not changed by it.
- **The session ends at any step:** the record keeps every answer, and the flow resumes ([UC-F11-04](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md)).

## ❓ Open questions

None: [Q6](../../../07-questions/q6-specification-interview-module.md) is answered by [D30](../../../06-decisions/product/d30-requirements-interview-skill.md). The "(Proposed)" items of the steps wait for the owner.

---

⬆️ [Up](README.md) · ➡️ [FL-F11-02 From the technical answers to the project setup](fl-f11-02-from-the-technical-answers-to-the-project-setup.md)
