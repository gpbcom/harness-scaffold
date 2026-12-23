🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎤 [F11 Requirements interview](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F11-01 Every topic is answered, left open or not applicable with its reason

# 📏 BR-F11-01 Every topic is answered, left open or not applicable with its reason

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Every topic of the catalogue ends the interview in one of three states: answered, left open with its reason, or not applicable with its reason. No topic is skipped without a state, and a record with a topic that has none cannot be confirmed.

## 💭 Why

An interview whose silences are not recorded looks complete when it is not. A topic left open becomes an open question of the specifications and a topic that does not apply is explained, so the generated specifications state nothing the person did not decide ([D30](../../../06-decisions/product/d30-requirements-interview-skill.md), [BR-F4-04](../../../02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)).

## 🔎 Examples

| Case | Passes | Result |
| --- | --- | --- |
| Topic answered with an option | Yes | `answered` |
| Topic answered "later", reason "waiting for the budget" | Yes | `open`, listed as an open question |
| Topic answered "later", no reason | Yes | `open`, reason "to be decided" |
| Screens topic of a project with no graphical interface | Yes | `not-applicable`, reason "no graphical interface" |
| "Not applicable" with no reason | No | The tool asks for a reason |
| A topic never reached | No | `pending`: the review refuses to confirm |
| A topic stopped in the middle | No | `in-progress`: the review refuses to confirm |
| A topic whose dependency changed | No | `to-review`: the review refuses to confirm |

## 📍 Applies to

[UC-F11-02](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md), [UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md), [UC-F11-05](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md), [UC-F11-06](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md), [E-F11-01](../../../02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md), [E-F11-03](../../../02-functional/f11-requirements-interview/data/e-f11-03-topic.md).

## 🚧 Exceptions

None for the confirmation. A project may mark a whole group of topics `not-applicable` in one answer, and each topic then holds the reason (Proposed).

## 🎛️ Configurable

No. The states are fixed. Which topics exist is the catalogue's, and a project cannot remove a topic from it, only mark it `not-applicable` with a reason.

## ❓ Open questions

None: no choice of this page is waiting for an answer, apart from its "(Proposed)" items.

---

⬆️ [Up](README.md) · ➡️ [BR-F11-02 The technical catalogue covers every technical topic SimpleERP covers](br-f11-02-the-technical-catalogue-covers-every-technical-topic-simpleerp-covers.md)
