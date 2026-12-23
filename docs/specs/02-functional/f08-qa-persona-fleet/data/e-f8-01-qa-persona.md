🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🕵️ [F8 QA persona fleet](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F8-01 QA persona

# 🗃️ E-F8-01 QA persona

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

A QA persona is one kind of user of the product under test, drawn from its specifications. It tells the fleet who to play, with which skill, vocabulary and device, and which specification items its work uses. It is the product's persona, never one of Harness-Scaffold's.

## 🏷️ Fields

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `id` | string | yes | Lower-case kebab-case, stable forever, unique | `field-technician` |
| `spec-name` | string | yes | The name the specifications use | `Field technician` |
| `spec-refs` | list of specification IDs | yes | At least one, every ID exists in the specifications | `[U03, UC-A1-04]` |
| `kind` | `direct` or `indirect` | yes | `indirect` for people or systems that never use the interface | `direct` |
| `surfaces` | list of `gui`, `api`, `cli` | yes | At least one, each one the product offers | `[gui]` |
| `skill` | `novice`, `intermediate` or `expert` | yes | Sets the patience (Proposed: 2, 4 and 6 dead ends) | `intermediate` |
| `language` | string | no | A language tag, default the project's | `en-GB` |
| `device` | object | no | Viewport or terminal size, for a graphical product | `{viewport: [1366, 768]}` |
| `vocabulary` | list of strings | no | Words the persona uses | `["work order"]` |
| `never-does` | list of strings | no | Things the persona does not do, such as reading code | `["use the console"]` |
| `habits` | list of strings | no | How the persona works | `["keyboard first"]` |
| `priority` | `pilot`, `wave2` or `later` | no | The order of the personas (Proposed) | `pilot` |
| `status` | `draft` or `approved` | yes | `draft` makes the persona's verdicts provisional (Proposed) | `approved` |

## 🧬 Relations

- Cites the specification items it uses, from [F4](../../../02-functional/f04-specifications/README.md).
- Acts in many [E-F8-02](../../../02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md) scenarios, each naming it.
- Owns the verdict of [E-F8-03](../../../02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md) for the persona.
- Is the persona of the bug reports of [E-F8-04](../../../02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md).

## ♻️ Lifecycle

`draft` after the agent draws it ([UC-F8-01](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md)), `approved` when the QA lead accepts it (Proposed), and `retired` when its specification disappears (Proposed). The `id` is never reused.

## 📍 Where it is stored

In the project, versioned with it: `<qa.personas-dir>/<id>.yaml` and `index.yaml` (Proposed). There is no user-scope copy, because a persona belongs to one product.

## 🛂 Format and validation

YAML, UTF-8. A model validates it: every field has a rule, an unknown key is refused, an empty string is refused, and `spec-refs` must name existing IDs, so a persona with no specification reference, or one that cites a missing ID, is refused with the field named. A JSON Schema file and an example ship with the module (T8.01).

## 🔗 Used by

- [📝 UC-F8-01](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md) (created), [UC-F8-02](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md), [UC-F8-03](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md), [UC-F8-04](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md) (read).

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [E-F8-02 Scenario](e-f8-02-scenario.md)
