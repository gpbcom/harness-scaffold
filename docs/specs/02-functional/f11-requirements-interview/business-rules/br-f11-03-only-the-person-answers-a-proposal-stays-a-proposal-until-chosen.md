🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎤 [F11 Requirements interview](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F11-03 Only the person answers: a proposal stays a proposal until chosen

# 📏 BR-F11-03 Only the person answers: a proposal stays a proposal until chosen

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Only the person answers. A proposal, whoever makes it (the agent, the adoption scan, a language pack), stays a proposal, marked "(Proposed)", until the person chooses it.

## 💭 Why

Agents invent facts when they are left to fill a gap, and an invented answer in the record becomes a decision in the specifications ([BR-F4-04](../../../02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)). The founding interview of Harness-Scaffold marked every proposal "(Proposed)" for the owner to confirm, and the tool keeps that practice ([D30](../../../06-decisions/product/d30-requirements-interview-skill.md), [BR-F2-03](../../../02-functional/f02-project-adoption/business-rules/br-f2-03-an-inferred-convention-stays-proposed-until-confirmed.md)).

## 🔎 Examples

| Case | Passes | Result |
| --- | --- | --- |
| The person picks the recommended option | Yes | `answered`, given by the person |
| The person says "propose" and the agent proposes | Yes | `proposed`, then `answered` only when chosen |
| The scan finds Python and the person confirms | Yes | `answered`, source kept |
| The person does not answer and the session times out | No | No answer is recorded, the topic stays as it was |
| The agent writes an answer the person never gave | No | Refused: a test fails on an answer with no author |
| The "(Recommended)" option is taken as the answer when the person says nothing | No | A recommendation is not an answer |
| The tool runs without a terminal | No | The interview does not start ([UC-F11-01](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md)) |

## 📍 Applies to

[UC-F11-01](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md), [UC-F11-02](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md), [UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md), [UC-F11-05](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md), [UC-F11-07](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md), [E-F11-04](../../../02-functional/f11-requirements-interview/data/e-f11-04-answer.md).

## 🚧 Exceptions

None. Nobody may override it, including the project's configuration.

## 🎛️ Configurable

No.

## ❓ Open questions

None: no choice of this page is waiting for an answer, apart from its "(Proposed)" items.

---

⬅️ [BR-F11-02 The technical catalogue covers every technical topic SimpleERP covers](br-f11-02-the-technical-catalogue-covers-every-technical-topic-simpleerp-covers.md) · ⬆️ [Up](README.md) · ➡️ [BR-F11-04 One question at a time, with its options and the recommended one first](br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)
