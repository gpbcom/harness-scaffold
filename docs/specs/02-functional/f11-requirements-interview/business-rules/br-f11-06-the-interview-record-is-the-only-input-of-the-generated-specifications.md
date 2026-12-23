🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎤 [F11 Requirements interview](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F11-06 The interview record is the only input of the generated specifications

# 📏 BR-F11-06 The interview record is the only input of the generated specifications

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

`INTERVIEW.md` is the only input from which the specifications are generated. The generation reads the confirmed record and the templates, and nothing from the conversation, the agent's memory or any other file.

## 💭 Why

A specification that depends on a chat that nobody can read again cannot be checked or regenerated. With one input, two runs give the same pages, a reviewer reads the record and each page has a decision behind it ([D30](../../../06-decisions/product/d30-requirements-interview-skill.md), [BR-F4-04](../../../02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)).

## 🔎 Examples

| Case | Passes | Result |
| --- | --- | --- |
| A page states a fact that is in the record | Yes | Generated, with the topic it comes from |
| A page states a fact that was said in the chat and not recorded | No | Not generated: it is not in the record |
| An open topic | Yes | Generated as an open question ([UC-F4-04](../../../02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md)) |
| A proposal not yet confirmed | No | Not generated as a decision: listed as "(Proposed)" or left out (Proposed) |
| A `draft` record given to the generation | No | Refused: confirm it first ([UC-F11-05](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md)) |
| The same confirmed record generated twice | Yes | The same pages |

## 📍 Applies to

[UC-F11-05](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md), [UC-F4-04](../../../02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md), [FL-F11-01](../../../02-functional/f11-requirements-interview/flows/fl-f11-01-from-the-interview-to-the-specifications.md), [E-F11-01](../../../02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md).

## 🚧 Exceptions

None. The adoption scan feeds the interview only as proposals in the record ([UC-F11-07](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md)), never the generation directly.

## 🎛️ Configurable

No. The path of the record is configurable (`specs.interview.record`, Proposed), the rule is not.

## ❓ Open questions

None: no choice of this page is waiting for an answer, apart from its "(Proposed)" items.

---

⬅️ [BR-F11-05 Graphical-interface topics are asked only of a project that has one](br-f11-05-graphical-interface-topics-are-asked-only-of-a-project-that-has-one.md) · ⬆️ [Up](README.md) · ➡️ [BR-F11-07 A technical answer already given is not asked again by the setup wizard](br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md)
