🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F4-06 Clarification question

# 🗃️ E-F4-06 Clarification question

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

A clarification question is what a semantic check produces when it finds something fishy: the finding, the options with the recommended one first, and the person's answer. It is the only effect of those checks ([BR-F4-08](../business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)).

## 🏷️ Fields

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `id` | Text | Yes | Unique in the run | `Q-001` |
| `check` | `wording`, `glossary`, `drift`, `contradiction`, `measure`, `data-model` | Yes | The check that raised it | `wording` |
| `page` | Path | Yes | The page concerned | `02-functional/f05-tickets/business-rules/br-f5-09-x.md` |
| `line` | Number | Yes | The first line concerned | `14` |
| `finding` | Text | Yes | What looks fishy, in one sentence | `"quickly" is on the vague-word list.` |
| `options` | List of 2 or more | Yes | Each with a label and the edit it would make. The first is the recommended one | `Within 5 seconds` |
| `recommended` | Number | Yes | Always `1`: the recommended option is listed first ([BR-F11-04](../../f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)) | `1` |
| `mode` | `asked` or `warning` | Yes | `warning` when there is no terminal | `asked` |
| `answer` | Number or `skip` or `keep` | No | The person's choice | `1` |
| `answered-at` | Date and time | When answered | Written with the answer | `2026-12-11T10:04:00Z` |
| `applied` | Boolean | Yes | True only when the person approved the edit and it was written | `false` |

The field names are Proposed.

## 🧬 Relations

- Raised by a check of [UC-F4-08](../use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md), [UC-F4-09](../use-cases/uc-f4-09-find-contradictions-across-the-specifications.md), [UC-F4-12](../use-cases/uc-f4-12-check-that-every-persona-and-entity-is-used-and-named-once.md) or [BR-F4-12](../business-rules/br-f4-12-the-data-model-is-enforced.md).
- May cite a term ([E-F4-04](e-f4-04-glossary-term.md)) and the pages ([E-F4-01](e-f4-01-specification-page.md)).
- Shown on [S-F4-02](../screens/s-f4-02-clarification-questions.md).

## ♻️ Lifecycle

| State | Meaning | Moved by |
| --- | --- | --- |
| Raised | A check found something | `hscaffold spec check` |
| Asked | Shown in a terminal | The question screen |
| Warned | Printed as a warning, no terminal | The report |
| Answered | The person chose an option, skipped or kept | The person |
| Applied | The person approved the edit and it was written | The person's approval |
| Closed | Answered "keep", or applied | The answer |

A skipped or warned question is raised again at the next run. A closed one is not raised again unless the text changes.

## 📍 Where it is stored

In the project, beside the check cache (Proposed: `.hscaffold/clarifications/<run>.json`). It holds no secret and no code.

## 🛂 Format and validation

JSON with sorted keys. A question with fewer than two options, or whose recommended option is not first, is refused by the engine, because that is a bug of the check.

## 🔗 Used by

[UC-F4-08](../use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md), [UC-F4-09](../use-cases/uc-f4-09-find-contradictions-across-the-specifications.md), [UC-F4-12](../use-cases/uc-f4-12-check-that-every-persona-and-entity-is-used-and-named-once.md), [BR-F4-08](../business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [S-F4-02](../screens/s-f4-02-clarification-questions.md), [FL-F4-03](../flows/fl-f4-03-from-a-change-to-its-clarifications.md).

## ❓ Open questions

None.

---

⬅️ [E-F4-05 Change proposal](e-f4-05-change-proposal.md) · ⬆️ [Up](README.md)
