🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🕵️ [F8 QA persona fleet](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F8-03 Verdict

# 🗃️ E-F8-03 Verdict

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

A verdict is what the fleet concludes: a script result, a persona's verdict and a release's status. It records how the conclusion was reached so that the same inputs give the same verdict.

## 🏷️ Fields

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `run-id` | string | yes | `<release>-<run-key>-a<attempt>` | `1.4-7c21e0a94b1f-a1` |
| `run-key` | string | yes | First 12 hex characters of a SHA-256 of the release, build identifier, specification export checksum, fleet version and seed version | `7c21e0a94b1f` |
| `script-results` | list | yes | Per scenario: id, status (`pass`, `fail`, `flaky`), attempts, failed `then` index, evidence paths | |
| `persona-verdicts` | map persona id to verdict | yes | `usable`, `usable-with-workarounds`, `not-usable`, `not-applicable` | `usable` |
| `provisional` | list of persona ids | no | Personas not approved ([E-F8-01](../../../02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md)) | `[]` |
| `release-status` | `pass`, `pass-with-findings`, `blocked` or `aborted` | yes | By the rules below | `blocked` |
| `degraded` | boolean | yes | True without a test-environment contract; the status cannot be `pass` | `false` |
| `counts` | object | yes | Findings by kind and severity | `{bug: {S1: 1}}` |
| `coverage` | object | yes | Delivered items with an accepted scenario, over delivered items | `0.88` |
| `cost` | object | no | Tokens by stage and model | |

The rules:

| Verdict | Rule (Proposed defaults, from the design) |
| --- | --- |
| `usable` | The persona's day-in-the-life mission succeeded and no S1 or S2 bug is open on its delivered items |
| `usable-with-workarounds` | The mission succeeded or partly, with workaround friction or S2 bugs, and no S1 |
| `not-usable` | The mission failed or was blocked, or any S1 bug is open on its delivered items |
| `not-applicable` | No delivered item for this persona |
| `pass` | No open S1 bug and every applicable persona usable |
| `pass-with-findings` | No open S1 bug and some persona usable with workarounds |
| `blocked` | Any open S1 bug on delivered items or any applicable persona not usable |
| `aborted` | The run stopped for its environment or an isolation incident |

## 🧬 Relations

- Computed from [E-F8-02](../../../02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md) results and [E-F8-04](../../../02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md) findings, for the personas of [E-F8-01](../../../02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md).
- Sent to the release pipeline as a small event: its status, the persona verdicts, the counts and a link to the report (Proposed).

## ♻️ Lifecycle

Written once at the end of a run and never edited. A run again with `--force` writes the next attempt. A replay adds entries to a finding, not to the verdict.

## 📍 Where it is stored

`<qa.runs-dir>/<run-id>/verdicts.json` in the project, with the run folder (Proposed). Whether `blocked` stops a release is the project's decision, taken in its release rules, not the fleet's.

## 🛂 Format and validation

JSON, UTF-8. A model refuses a `pass` when `degraded` is true, a status that disagrees with the findings under the rules above, and a missing `run-key`. A JSON Schema and an example ship with the module (T8.01).

## 🔗 Used by

- [📝 UC-F8-03](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md) (the run key), [UC-F8-04](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md) (created), [UC-F8-05](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-05-report-bugs-and-usability-issues.md), [S-F8-01](../../../02-functional/f08-qa-persona-fleet/screens/s-f8-01-qa-run-report.md).

## ❓ Open questions

- [❓ Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md) (a cost limit may abort a run).

---

⬅️ [E-F8-02 Scenario](e-f8-02-scenario.md) · ⬆️ [Up](README.md) · ➡️ [E-F8-04 Bug report](e-f8-04-bug-report.md)
