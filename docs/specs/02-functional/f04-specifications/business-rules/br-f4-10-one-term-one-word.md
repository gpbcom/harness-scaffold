🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F4-10 One term, one word

# 📏 BR-F4-10 One term, one word

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Every term the specifications use is in the glossary, with one word for it. A term the glossary does not hold, or a second word for a term it holds, is asked about: add it, use the glossary's word, or record the new word as an alias.

## 💭 Why

The owner's request of 2026-12-11, from the benchmark of BMAD and OpenSpec (2026-12-03): two words for one thing are how two pages come to contradict each other, and a reader cannot tell whether "scope" and "installation scope" are one thing. The check asks and never refuses ([BR-F4-08](br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)).

## 🔎 Examples

| Case | Result |
| --- | --- |
| A page says "installation scope", the glossary term | Passes |
| A page says "install scope" | One question: use "installation scope", record "install scope" as an alias, or keep it as a new term |
| A page uses "bounded context", not in the glossary | One question: add it to the glossary, or use the nearest term |
| A word the glossary lists as an alias | Passes, and a hint suggests the main word |
| No terminal | The question is a warning, and the exit code is unchanged |

## 📍 Applies to

[UC-F4-08](../use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md), [E-F4-04](../data/e-f4-04-glossary-term.md), [BR-F4-08](br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [E-F4-06](../data/e-f4-06-clarification-question.md).

## 🚧 Exceptions

Words of ordinary English are not terms. The glossary page lists the exceptions (Proposed).

## 🎛️ Configurable

The glossary page is `specs.glossary` (Proposed). The check can be switched off in `specs.checks`.

## ❓ Open questions

None.

---

⬅️ [BR-F4-09 A quality requirement gives its measure and its target](br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md) · ⬆️ [Up](README.md) · ➡️ [BR-F4-11 In-place editing stays the default](br-f4-11-in-place-editing-stays-the-default.md)
