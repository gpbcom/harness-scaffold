🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F4-14 Two pages never describe one persona or one entity

# 📏 BR-F4-14 Two pages never describe one persona or one entity

**Status:** ✅ specified

**Built:** ⬜ not yet: `specs.checks`, `specs.duplicates`.

## 🗣️ Statement

Each persona and each entity has one page. Two persona pages, or two entity pages, that look like two names for the same thing are asked about: merge them into one page, keep both and say on each how they differ, or record one name as an alias of the other in the glossary. While no option is picked, the finding refuses the change: `hscaffold spec check` fails ([D58](../../../06-decisions/product/d58-an-unclear-persona-or-entity-refuses-the-change.md)).

## 💭 Why

The owner's request of 2026-12-22. The glossary check compares words ([BR-F4-10](br-f4-10-one-term-one-word.md)): it catches "install scope" beside "installation scope", but not a "Buyer" page and a "Purchaser" page that describe the same person, nor a "Customer" and a "Client" entity with the same fields. Two pages for one thing split its use cases and its rules between them, and the two drift apart.

## 🔎 Examples

| Case | Result |
| --- | --- |
| Two persona pages whose names are the same once case, plural and punctuation are set aside | One question naming both pages |
| An entity page whose name is a glossary alias of another entity ([E-F4-04](../data/e-f4-04-glossary-term.md)) | One question naming both pages |
| Two entity pages that share most of their field names (80 %) | One question naming both pages and the shared fields |
| Two persona pages cited by exactly the same use cases | One question naming both pages and the use cases |
| An agent, when one is set up, reads the two pages and clears the pair | The pair is not asked about |
| The answer "merge" | The edit is shown first and written only with the person's approval ([BR-F3-08](../../f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)); the ID of the page merged away is never reused ([BR-F4-02](br-f4-02-ids-never-change-and-are-never-reused.md)) |
| The answer "they differ" | Recorded, and the pair is not asked about again until one of the two pages changes |
| No answer picked, or a free answer that picks no option | The change is refused: the finding is a failure of the report and `spec check` exits `1` ([D58](../../../06-decisions/product/d58-an-unclear-persona-or-entity-refuses-the-change.md)) |
| No terminal | An answer recorded by an earlier run is used. With none, the finding is a failure, never a warning, and `spec check` exits `1` |

## 📍 Applies to

[UC-F4-12](../use-cases/uc-f4-12-check-that-every-persona-and-entity-is-used-and-named-once.md), [BR-F4-08](br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [BR-F4-10](br-f4-10-one-term-one-word.md), [E-F4-04](../data/e-f4-04-glossary-term.md), [E-F4-06](../data/e-f4-06-clarification-question.md).

## 🚧 Exceptions

A persona and an entity may share a name (a "Customer" persona and a "Customer" entity): only two persona pages, or two entity pages, are compared.

## 🎛️ Configurable

The share of fields that marks two entities (80 %) is data, set in `specs.duplicates`. The check can be switched off in `specs.checks`. Switched on, it asks first and refuses the change while the answer is not clear, an exception to [BR-F4-08](br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md) decided by the owner ([D58](../../../06-decisions/product/d58-an-unclear-persona-or-entity-refuses-the-change.md)). An agent may clear a candidate pair, but never picks an option.

## ❓ Open questions

None.

---

⬅️ [BR-F4-13 Every persona and every entity is used](br-f4-13-every-persona-and-every-entity-is-used.md) · ⬆️ [Up](README.md) · ➡️ [BR-F4-15 The specifications name only what the code has](br-f4-15-the-specifications-name-only-what-the-code-has.md)
