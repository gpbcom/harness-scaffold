🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎤 [F11 Requirements interview](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F11-09 Draft the data model from the personas and entities

# 📝 UC-F11-09 Draft the data model from the personas and entities

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

Once the person has confirmed the personas and the entities, an agent drafts the data model from them: entities, fields, relations, states and invariants, as specification pages the person approves. The personas and the entities stay the person's to confirm.

## 👤 Personas

[U05](../../../01-users/personas/u05-product-owner.md), [U01](../../../01-users/personas/u01-team-lead.md).

## 🎯 Goal

A data model the person has read and approved, drafted from what they said, and checked from then on throughout the project ([BR-F4-12](../../../02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md)).

## ⚡ Trigger

The person confirms that the personas and the entities are complete ([BR-F11-09](../business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md)), and chooses "Draft the data model" at the storage topics, or runs `hscaffold interview --topic TT-35` (Proposed option).

## ⏰ Frequency

Once per project, and again when the entities change ([UC-F11-06](uc-f11-06-revisit-a-topic-after-a-change.md)).

## 🛫 Preconditions

- The topics FT-06 (users and personas) and FT-11 (entities) are `answered` and the person said they are complete.
- An AI coding tool is set up.

## 🛬 Postconditions

- **Succeeded:** the data model pages exist as proposals, then as pages once the person approves them ([UC-F4-04](../../../02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md)).
- **Failed:** nothing is written, and the person answers the storage topics by hand.

## 👣 Main flow

1. The tool checks that the personas and the entities are confirmed complete.
2. An agent reads the confirmed personas and entities, the use cases and the business rules of the record.
3. It drafts, for each entity, its fields with their types, its relations, its states and its invariants, and the questions it could not settle.
4. The tool shows the draft entity by entity, with the options and the recommended one first ([BR-F11-04](../business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)).
5. The person approves, changes or rejects each entity. An approved entity is an answer of the person ([BR-F11-03](../business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)).
6. The tool asks the storage topics TT-34 and TT-35 with the approved model in view.
7. The approved model goes into the record, and its pages are generated with the other specifications ([BR-F11-06](../business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md)).

## 🛤️ Alternative flows

1. At step 1, the person asks for the storage topics before confirming: they are asked, with the gate lifted ([BR-F11-09](../business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md)).
2. At step 3, the person gives their own model: the agent only checks it against the entities and lists the gaps as questions.
3. At step 5, the person changes an entity: the agent redrafts what depends on it.

## 🚨 Error flows

1. The personas or the entities are not complete (step 1): the draft is not offered, and the tool says what is missing.
2. The AI tool call fails (step 2): the error is printed and nothing is written.
3. The draft names an entity that is not in the record (step 3): it is shown as a proposal to add, never written on its own.

## 📏 Business rules

- [📏 BR-F11-03](../business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)
- [📏 BR-F11-09](../business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md)
- [📏 BR-F4-12](../../../02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md)

## 🗃️ Entities

- [🗃️ E-F11-01](../data/e-f11-01-interview-record.md) (changed)
- [🗃️ E-F11-04](../data/e-f11-04-answer.md) (created)

## 🎛️ Commands and configuration

- `hscaffold interview --topic TT-35` (Proposed option).

## 📁 Files written

- `INTERVIEW.md`: the approved model. The pages come with the specifications.

## 🪛 Adapters involved

- The AI coding tool adapter ([T5](../../../03-technical/t05-ai-coding-tool-adapters/README.md)).

## 🤖 AI involvement

- The agent drafts and never decides. It never changes a persona or an entity, which stay the person's to confirm.

## 🖥️ Terminal screens

- [🖥️ S-F11-01](../screens/s-f11-01-interview-question.md)

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Person asks for the data model draft"] --> B{"Personas and entities confirmed complete?"}
    B -->|"no"| X1["Error: say what is missing"]
    B -->|"yes"| C["Agent drafts entities, fields, relations, states, invariants"]
    C -->|"AI tool call fails"| X2["Error: nothing written"]
    C --> D["Show each entity, recommended option first"]
    D --> E{"Person approves?"}
    E -->|"changes"| C
    E -->|"rejects"| F["Person gives their own model"]
    E -->|"yes"| G["Ask storage topics TT-34 and TT-35"]
    F --> G
    G --> H["Record the model, generate its pages with the specifications"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Person
    participant H as hscaffold
    participant T as AI coding tool
    participant R as INTERVIEW.md
    P->>H: draft the data model
    H->>H: check the personas and entities are confirmed
    H->>T: draft from the personas, entities, use cases and rules
    T-->>H: entities with fields, relations, states, invariants
    H-->>P: one entity at a time
    P->>H: approve, change or reject
    H->>R: write the approved model
```

## ☑️ Acceptance criteria

1. Given personas and entities not confirmed complete, when the draft is asked for, then it is not made and the missing part is named.
2. Given confirmed personas and entities, when the draft is made, then each entity has its fields, relations, states and invariants.
3. Given a draft entity the person rejects, when the interview ends, then it is not in the record.
4. Given an agent, when it drafts, then it changes no persona and no entity.
5. Given an approved model, when the specifications are generated, then its pages exist and are checked against each other.

## 🎚️ Non-functional notes

- One agent call per draft, on request.

## 📝 Related use cases

- [📝 UC-F11-02](uc-f11-02-define-the-functional-requirements.md), [UC-F11-03](uc-f11-03-define-the-technical-requirements.md), [UC-F11-08](uc-f11-08-facilitate-the-interview.md)

## ❓ Open questions

None.

---

⬅️ [UC-F11-08 Facilitate the interview](uc-f11-08-facilitate-the-interview.md) · ⬆️ [Up](README.md)
