🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎤 [F11 Requirements interview](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F11-04 One question at a time, with its options and the recommended one first

# 📏 BR-F11-04 One question at a time, with its options and the recommended one first

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The interview asks one question at a time, with two to four proposed options, the recommended one first and marked "(Recommended)", and always a free answer. Several questions are grouped only when they are independent.

## 💭 Why

This is how the founding interview of Harness-Scaffold was run: with the AskUserQuestion tool of Claude Code, one decision at a time, the recommended option first and an "Other" answer always possible. It keeps each answer a single decision, easy to record and to revisit ([D30](../../../06-decisions/product/d30-requirements-interview-skill.md)).

## 🔎 Examples

| Case | Passes | Result |
| --- | --- | --- |
| One question, three options, the first "(Recommended)", plus a free answer | Yes | Shown as is |
| One question, one option | No | At least two options, or an open question with a free answer only (Proposed) |
| One question, six options | No | Cut to four, or split into two questions |
| Two independent questions (the Git host and the licence) in one screen | Yes | Grouped, at most four (Proposed) |
| A question whose options depend on the answer to another, in one screen | No | Asked one after the other |
| A tool with no structured questions | Yes | The same options, numbered in plain text, "0" or typing for a free answer (Proposed) |
| The recommended option is not first | No | Reordered |

## 📍 Applies to

[UC-F11-01](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md), [UC-F11-02](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md), [UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md), [UC-F11-07](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md), [S-F11-01](../../../02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md), [E-F11-02](../../../02-functional/f11-requirements-interview/data/e-f11-02-question-catalogue.md).

## 🚧 Exceptions

A question that has no options, such as a project name, is a free answer only. A confirmation ("Is this summary right?") has two options.

## 🎛️ Configurable

No for the rule. The catalogue sets each question's options, and a language pack may add options to its own topic ([D3](../../../06-decisions/product/d3-language-packs.md)).

## ❓ Open questions

None: no choice of this page is waiting for an answer, apart from its "(Proposed)" items.

---

⬅️ [BR-F11-03 Only the person answers: a proposal stays a proposal until chosen](br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md) · ⬆️ [Up](README.md) · ➡️ [BR-F11-05 Graphical-interface topics are asked only of a project that has one](br-f11-05-graphical-interface-topics-are-asked-only-of-a-project-that-has-one.md)
