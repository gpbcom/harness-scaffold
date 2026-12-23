🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🕵️ [F8 QA persona fleet](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F8-04 Bug report

# 🗃️ E-F8-04 Bug report

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

A bug report is one finding of a run, once classified: a bug, a usability issue, an ambiguity, a test defect or an item not yet delivered. It carries what a developer needs to act, and a stable fingerprint to deduplicate.

## 🏷️ Fields

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `fingerprint` | string | yes | `bug`, `ux`, `amb` or `td`, an underscore and the first 16 hex characters of a SHA-256 of the kind, the primary reference, the persona scope, the surface and the symptom class, after normalisation | `bug-5c0d2f19a7e3b641` |
| `kind` | `bug`, `usability-issue`, `ambiguity`, `test-defect` or `not-yet-delivered` | yes | Set by triage ([UC-F8-04](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md)) | `bug` |
| `severity` | `S1` to `S4` | for a bug | See below | `S1` |
| `impact` | `low`, `medium` or `high` | for a usability issue | | `medium` |
| `persona` | persona id or `*` | yes | `*` for a rule common to every persona | `field-technician` |
| `spec-refs` | list of specification IDs | for a bug | At least one, delivered in the manifest ([BR-F8-03](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md)) | `[UC-A1-04]` |
| `quote` | string | for a bug | At most 25 words, a line of the specification | |
| `expected`, `actual` | strings | yes | Behaviour only, no guess at the implementation | |
| `steps` | list of strings | yes | Reproducible, on a restored environment | |
| `script` | path | for a bug | The script that reproduces it | |
| `scenario`, `rule-refs` | ids | yes | | `SC-1.4-TECH-0042` |
| `evidence` | list of links | yes | Redacted traces, screenshots, response logs | |
| `intermittent` | boolean | no | True when the outcome differed between attempts | `false` |
| `occurrences` | list | yes | Run, build and date of each sighting | |
| `remote` | reference | no | The item the adapter created | `PROJ-132` |
| `replay` | string | yes | The command that replays it | `hscaffold qa replay bug-5c0d2f19a7e3b641` |
| `state` | see the lifecycle | yes | | `reported` |

The surface of a fingerprint is `ui:<screen>#<role>:<name>`, `api:<METHOD> <path-template>`, `cli:<command>` or `document:<type>`. Normalisation lower-cases and collapses spaces, and replaces numbers, dates, amounts, identifiers and the run tag by placeholders, so one broken common rule seen by four personas is one bug with four occurrences.

| Severity | Definition |
| --- | --- |
| S1 | Wrong or lost data, a broken permission rule, a core journey impossible, a legal or safety breach on a delivered item |
| S2 | A feature broken with a hard workaround, or a wrong result the persona would notice |
| S3 | A feature works with an easy workaround |
| S4 | A visual or wording issue with no effect on the outcome |

## 🧬 Relations

- Comes from a failed result of [E-F8-02](../../../02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md) and is counted in [E-F8-03](../../../02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md).
- Belongs to a persona of [E-F8-01](../../../02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md).
- Is mirrored by one item of the project-management tool ([BR-F8-05](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md)).

## ♻️ Lifecycle

`new`, `reported` (item created, and again on each sighting), `passing-once` (passes on a build), `close-proposed` (passes on two consecutive builds), `closed` (the team closed the item), `reopened` (fails again after a close), `wont-fix` and `duplicate` (read from the tool). The team's decisions in the tool win: the ledger follows them at each report.

## 📍 Where it is stored

The ledger: `<qa.ledger-dir>/<fingerprint>.json` in the project, written only by the engine and committed with the project (Proposed path). The item's text in the tool is a rendering of it.

## 🛂 Format and validation

JSON, UTF-8. A model refuses a bug without `spec-refs`, `quote` or `script`, a quote of more than 25 words, a fingerprint that does not match its parts, and any value that looks like a token, a cookie or an authorisation header. A JSON Schema and an example ship with the module (T8.01).

## 🔗 Used by

- [📝 UC-F8-04](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md) (created), [UC-F8-05](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-05-report-bugs-and-usability-issues.md) (filed, updated), [UC-F8-06](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md) (read, a replay added), [S-F8-01](../../../02-functional/f08-qa-persona-fleet/screens/s-f8-01-qa-run-report.md).

## ❓ Open questions

None.

---

⬅️ [E-F8-03 Verdict](e-f8-03-verdict.md) · ⬆️ [Up](README.md)
