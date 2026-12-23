🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F4-07 Every use case and every flow has its flowchart

# 📏 BR-F4-07 Every use case and every flow has its flowchart

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Every use case and every flow has a Mermaid `flowchart` of its main flow, its alternative flows and its error flows, each error a node, and a Mermaid `sequenceDiagram`; the specification check refuses a page without them.

## 💭 Why

The owner stated, on 2026-12-03, that flowcharts are mandatory ([D29](../../../06-decisions/product/d29-flowcharts-are-mandatory.md)). A flowchart shows at a glance the branch a reader missed in the text, and an error with no node is an error nobody planned for. The sequence diagram shows who calls whom.

## 🔎 Examples

| Case | Result |
| --- | --- |
| `## Flowchart` holds a ```` ```mermaid ```` block starting `flowchart TD`, with a node per error | Passes |
| `## Flowchart` reads "None" | Fails: a flowchart is mandatory |
| The block starts `graph TD` | Fails: it must start `flowchart TD` or `flowchart LR` |
| `## Sequence diagram` holds a `sequenceDiagram` block | Passes |
| A flow with only a flowchart | Fails: no sequence diagram |
| A flowchart missing one error flow of the page | Passes the check, and a reviewer fails it (the check cannot read the text) |

## 📍 Applies to

[UC-F4-02](../../../02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md), [UC-F4-03](../../../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md), [UC-F4-04](../../../02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md), [UC-F4-05](../../../02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md), [FL-F4-01](../../../02-functional/f04-specifications/flows/fl-f4-01-specify-a-project.md), [FL-F4-02](../../../02-functional/f04-specifications/flows/fl-f4-02-specify-code-from-the-code.md).

## 🚧 Exceptions

None: the template cannot be overridden to leave the diagrams out ([BR-F4-06](../../../02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md)). Business rules, entities, screens, requirements and interfaces have no flowchart.

## 🎛️ Configurable

No: the owner decided it ([D29](../../../06-decisions/product/d29-flowcharts-are-mandatory.md)).

## ❓ Open questions

None. What the check proves is the presence and the opening keyword of each block; that every error has its node is judged by a reviewer, which the reviewer agents' brief names (Proposed).

---

⬅️ [BR-F4-06 A project may override the templates](br-f4-06-a-project-may-override-the-templates.md) · ⬆️ [Up](README.md) · ➡️ [BR-F4-08 The semantic checks ask, and never change the behaviour](br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)
