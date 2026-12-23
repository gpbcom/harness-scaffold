🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎤 [F11 Requirements interview](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F11-04 Answer

# 🗃️ E-F11-04 Answer

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

An answer: what the person said to one question of a topic, with the date, who said it and what it set. It is the unit that becomes a decision of the specifications, and the unit that [BR-F11-03](../../../02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md) protects: no answer without a person behind it.

## 🏷️ Fields

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `id` | string | yes | `<topic ID>.<n>`, unique in the record | `TT-02.1` |
| `question` | string | yes | The question as it was asked | `Which Git host?` |
| `answer` | string | when `answered` or `proposed` | Not empty, stripped, never a secret ([BR-F1-06](../../../02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)) | `gitlab` |
| `option` | string | no | The id of the option chosen, or `free` for a free answer | `gitlab` |
| `state` | `answered`, `proposed`, `open`, `not-applicable` | yes | `proposed` becomes `answered` only when the person chooses it ([BR-F11-03](../../../02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)) | `answered` |
| `given-by` | string | yes | The person's name (Proposed: Git user name, or the name given), never the agent | `Ana` |
| `proposed-by` | string | when `proposed` | The source: `agent`, `scan` or a pack | `scan` |
| `source` | string | when from a scan or a document | A file and line | `pyproject.toml:1` |
| `on` | date | yes | ISO 8601 date of the answer (Proposed: UTC) | `2026-12-03` |
| `harness-key` | string | no | The `harness.yaml` key the answer set | `git.host` |
| `reason` | string | when `open` or `not-applicable` | One line | `waiting for the budget` |
| `history` | list | no | The earlier answers of this question with their date and author ([UC-F11-06](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md)) | |

## 🧬 Relations

- Belongs to a topic ([E-F11-03](../../../02-functional/f11-requirements-interview/data/e-f11-03-topic.md)) of the record ([E-F11-01](../../../02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md)).
- Sets a key of [E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md) when it has `harness-key`.
- Becomes a decision, or an open question, in the generated specifications ([UC-F4-04](../../../02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md)).

## ♻️ Lifecycle

- **proposed:** created by the agent, the scan or a pack, on request, marked "(Proposed)".
- **answered:** the person chose it, or typed it. The date and the name are set.
- **open** and **not-applicable:** the person said "later" or "not applicable", with a reason.
- A change keeps the old answer in `history`. An answer is never deleted ([UC-F11-06](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md)).

## 📍 Where it is stored

In its topic's table and in the machine-readable block of the record ([E-F11-01](../../../02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md)). Its `harness-key` value is also in `harness.yaml`.

## 🛂 Format and validation

A row of the topic's table and an item of the block. The tool refuses an `answered` answer with no `given-by`, no `on` or no text, a `proposed` answer with no source, and a value that is invalid for its `harness-key` ([REQ-T09-06](../../../03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md)). Free text is kept as typed, only stripped.

## 🔗 Used by

[UC-F11-02](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md), [UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md), [UC-F11-05](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md), [UC-F11-06](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md), [UC-F11-07](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md), [BR-F11-03](../../../02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md), [BR-F11-06](../../../02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md).

## ❓ Open questions

None: no choice of this page is waiting for an answer, apart from its "(Proposed)" items.

---

⬅️ [E-F11-03 Topic](e-f11-03-topic.md) · ⬆️ [Up](README.md) · ➡️ [E-F11-05 Technical coverage](e-f11-05-technical-coverage.md)
