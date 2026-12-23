🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🕵️ [F8 QA persona fleet](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F8-02 Scenario

# 🗃️ E-F8-02 Scenario

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

A scenario is one test design tied to one rule of the specifications, for one persona and one release: what is given, what is done and what the specification says must happen. It makes the fleet's checks readable by the product team and traceable to the specifications.

## 🏷️ Fields

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `id` | string | yes | Unique, stable | `SC-1.4-TECH-0042` |
| `title` | string | yes | A sentence | `A closed order refuses new lines` |
| `kind` | `rule`, `journey`, `ux` or `upgrade` | yes | `upgrade` is for products with persistent data (Proposed) | `rule` |
| `persona` | persona id | yes | An existing [E-F8-01](../../../02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md) | `field-technician` |
| `release` | string | yes | The release that delivered the main item | `1.4` |
| `spec-refs` | list of specification IDs | yes | At least one, every ID in the release manifest | `[UC-A1-04]` |
| `rule-refs` | list of strings | yes | The rules the scenario checks | `[R-A1-07]` |
| `fixtures` | list of strings | yes | Declared, no dependence on another scenario | `[company-small]` |
| `clock` | date and time with offset | no | The product's test clock for the run | `2027-03-02T09:30:00+01:00` |
| `surface` | `gui`, `api` or `cli` | yes | One the product offers | `gui` |
| `given`, `when` | lists of sentences | yes | Functional language, names as the specifications give them | `["The technician is signed in"]` |
| `then` | list of sentences | yes | Each ends with its specification citation | `["The order is refused (UC-A1-04)"]` |
| `oracle` | `exact`, `invariant`, `state`, `permission`, `document` or `judge` | yes | `judge` only for `ux` | `state` |
| `severity-if-failed` | `S1` to `S4` | yes | The severity table of [E-F8-04](../../../02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md) | `S1` |
| `ambiguity` | object or null | no | A question, the specification IDs, the options | `null` |
| `script` | path | when accepted | Points to the generated script | `qa/scripts/1.4/test_sc_0042.py` |
| `status` | `draft`, `candidate`, `accepted` or `retired` | yes | See the lifecycle | `candidate` |

## 🧬 Relations

- Belongs to one persona ([E-F8-01](../../../02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md)) and one release manifest.
- Raises results of [E-F8-03](../../../02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md) and, through a failed result, a bug of [E-F8-04](../../../02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md).
- Cites specification items of [F4](../../../02-functional/f04-specifications/README.md) ([BR-F8-03](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md)).

## ♻️ Lifecycle

`draft` (written, or waiting on an ambiguity), `candidate` (compiled, its script passes lint), `accepted` (its script has run green on its own pre-check and a person or the policy accepted it), `retired` (its specification text changed and it was recompiled, or the item was removed). Only an accepted scenario can create a bug.

## 📍 Where it is stored

In the project: `<qa.scenarios-dir>/<release>/<id>.yaml` and the script under `<qa.scripts-dir>/<release>/` (Proposed paths).

## 🛂 Format and validation

YAML, UTF-8, sorted keys, so compiling twice gives identical bytes. A model refuses a `then` with no citation, a `judge` oracle outside a `ux` scenario, a citation to an ID that is not in the manifest, and a missing fixture or clock. A JSON Schema and an example ship with the module (T8.01).

## 🔗 Used by

- [📝 UC-F8-02](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md) (created), [UC-F8-03](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md), [UC-F8-04](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md), [UC-F8-06](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md).

## ❓ Open questions

None.

---

⬅️ [E-F8-01 QA persona](e-f8-01-qa-persona.md) · ⬆️ [Up](README.md) · ➡️ [E-F8-03 Verdict](e-f8-03-verdict.md)
