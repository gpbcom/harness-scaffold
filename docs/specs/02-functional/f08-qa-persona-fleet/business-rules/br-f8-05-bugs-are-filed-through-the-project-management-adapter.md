🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🕵️ [F8 QA persona fleet](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F8-05 Bugs are filed through the project-management adapter

# 📏 BR-F8-05 Bugs are filed through the project-management adapter

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Bugs, usability issues and ambiguities are filed only through the project-management adapter, or the file sink when there is none, once per fingerprint, with secrets redacted and at most a configured number of new items per run.

## 💭 Why

One path to the team's tool keeps the credentials in one place, makes the filing testable with a fake adapter, and stops a faulty fingerprint from flooding the board. A repeat of the same bug adds an occurrence and not another item.

## 🔎 Examples

| Case | Result |
| --- | --- |
| A new bug is filed by the adapter | Passes |
| The same bug is seen on the next run | One occurrence added, nothing new filed |
| No adapter is configured | Files go to the file sink, and the report says so |
| An agent calls a tool's web API directly to file a bug | Fails: refused, only the adapter writes |
| A token in a trace file | Redacted before upload, or the file is left out |
| Five failures and a cap of two | Two filed, the report says the cap was reached |
| A test defect | Never filed on the product's board (Proposed) |

## 📍 Applies to

- [📝 UC-F8-05](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-05-report-bugs-and-usability-issues.md), [UC-F8-06](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md) (a passing replay proposes a close).
- [🗃️ E-F8-04](../../../02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md).

## 🚧 Exceptions

None for the product's board. The file sink serves dry runs, tests and projects with no adapter.

## 🎛️ Configurable

`qa.max-new-items` (Proposed, default 50), `qa.sink` (Proposed) and the labels or fields that carry the fingerprint (Proposed). The adapter itself is `project-management`.

## ❓ Open questions

None.

---

⬅️ [BR-F8-04 The fleet runs isolated](br-f8-04-the-fleet-runs-isolated.md) · ⬆️ [Up](README.md)
