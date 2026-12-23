🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F4-04 Glossary term

# 🗃️ E-F4-04 Glossary term

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

A glossary term is one word the specifications use for one thing, with its definition and the other words that mean it. The glossary and drift checks read it to ask about a missing term or a second word ([BR-F4-10](../business-rules/br-f4-10-one-term-one-word.md)).

## 🏷️ Fields

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `term` | Text | Yes | One word or phrase, unique in the glossary | `installation scope` |
| `definition` | Text | Yes | One or two sentences | `The place the managed files are written: the project or the user's folder` |
| `aliases` | List of text | No | Other words that mean it, recorded by an answer of the person | `install scope` |
| `pages` | List of IDs | No | The pages that use it, computed by the check | `E-F3-03, UC-F3-03` |

The field names are Proposed.

## 🧬 Relations

- Listed on the glossary page of the specifications (`specs.glossary`, Proposed).
- Cited by [E-F4-06](e-f4-06-clarification-question.md) when a question is about a term.

## ♻️ Lifecycle

| State | Meaning | Moved by |
| --- | --- | --- |
| Proposed | A question asked to add it | `hscaffold spec check` |
| Defined | The person added it | The person, with approval |
| Aliased | A second word was recorded for it | The person, with approval |

## 📍 Where it is stored

The glossary page of the specifications, as a table with the columns `Term`, `Definition`, `Also called`.

## 🛂 Format and validation

Markdown table. A duplicate term, or an alias that is also a term, is reported as a finding of the glossary check, as a question and never as a failure ([BR-F4-08](../business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)).

## 🔗 Used by

[UC-F4-08](../use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md), [BR-F4-10](../business-rules/br-f4-10-one-term-one-word.md).

## ❓ Open questions

None.

---

⬅️ [E-F4-03 Coverage row](e-f4-03-coverage-row.md) · ⬆️ [Up](README.md) · ➡️ [E-F4-05 Change proposal](e-f4-05-change-proposal.md)
