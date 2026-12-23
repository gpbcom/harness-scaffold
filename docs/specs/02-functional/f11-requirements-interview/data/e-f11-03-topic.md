🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎤 [F11 Requirements interview](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F11-03 Topic

# 🗃️ E-F11-03 Topic

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

A topic: one subject of the interview, functional or technical, with its questions and its state in the record. The topics are defined by the [question catalogue](../question-catalogue.md) and their state is kept in the interview record ([E-F11-01](../../../02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md)).

## 🏷️ Fields

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `id` | string | yes | `FT-nn` for a functional topic, `TT-nn` for a technical one, two digits at least, unique, never changed or reused | `TT-02` |
| `kind` | `functional`, `technical` | yes | Follows the ID's prefix | `technical` |
| `title` | string | yes | One line, at most 80 characters | `Git host` |
| `questions` | list of questions | yes | At least one; each has an ID `<topic>.<n>`, its text, its options and its default | `TT-02.1` |
| `depends-on` | list of topic IDs | no | Topics whose answer this one needs; no cycle | `[TT-01]` |
| `applies-when` | condition | no | A fact of the record or of `harness.yaml`, such as `gui.interfaces` not empty ([BR-F11-05](../../../02-functional/f11-requirements-interview/business-rules/br-f11-05-graphical-interface-topics-are-asked-only-of-a-project-that-has-one.md)) | `gui.interfaces` |
| `harness-key` | string | no | A key of `harness.yaml` that the topic's answer sets | `git.host` |
| `state` | `pending`, `in-progress`, `answered`, `proposed`, `open`, `not-applicable`, `to-review`, `retired` | yes | See the lifecycle | `answered` |
| `reason` | string | when `open` or `not-applicable` | One line ([BR-F11-01](../../../02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md)) | `no graphical interface` |

The topics themselves, their questions and their options are in the [question catalogue](../question-catalogue.md). This page does not list them.

## 🧬 Relations

- Belongs to [E-F11-01](../../../02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md) and is defined by [E-F11-02](../../../02-functional/f11-requirements-interview/data/e-f11-02-question-catalogue.md).
- Has many [E-F11-04](../../../02-functional/f11-requirements-interview/data/e-f11-04-answer.md) answers.
- Is covered by [E-F11-05](../../../02-functional/f11-requirements-interview/data/e-f11-05-technical-coverage.md) when it is technical.
- Sets a key of [E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md) when it has `harness-key`.

## ♻️ Lifecycle

- **pending:** in the record, not asked.
- **in-progress:** at least one question answered, not all.
- **answered:** every question has an answer, and the person confirmed the topic's summary.
- **proposed:** at least one answer is a proposal not yet chosen. It counts as unanswered.
- **open:** left for later with a reason. It is an open question of the specifications.
- **not-applicable:** its condition is false, or the person said so, with a reason.
- **to-review:** an answer it depends on changed ([UC-F11-06](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md)).
- **retired:** the catalogue no longer has it. It is kept for its history.
- Only a topic `answered`, `open` or `not-applicable` lets the record be confirmed ([BR-F11-01](../../../02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md)).

## 📍 Where it is stored

Its definition is in the catalogue that ships with the tool and is rendered with the skill ([REQ-T07-01](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md)). Its state and answers are in the record, at `specs.interview.record` ([E-F11-01](../../../02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md)).

## 🛂 Format and validation

A section `## <ID> <title>` of the record and an entry of the machine-readable block. An ID not in the catalogue, a state outside the list, a cycle in `depends-on` and a missing reason are refused. An error names the topic and the field ([REQ-T09-06](../../../03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md)).

## 🔗 Used by

[UC-F11-02](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md), [UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md), [UC-F11-04](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md), [UC-F11-05](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md), [UC-F11-06](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md), [BR-F11-01](../../../02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md), [BR-F11-05](../../../02-functional/f11-requirements-interview/business-rules/br-f11-05-graphical-interface-topics-are-asked-only-of-a-project-that-has-one.md).

## ❓ Open questions

None: no choice of this page is waiting for an answer, apart from its "(Proposed)" items.

---

⬅️ [E-F11-02 Question catalogue](e-f11-02-question-catalogue.md) · ⬆️ [Up](README.md) · ➡️ [E-F11-04 Answer](e-f11-04-answer.md)
