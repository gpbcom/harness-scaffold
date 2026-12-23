🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F4-09 A quality requirement gives its measure and its target

# 📏 BR-F4-09 A quality requirement gives its measure and its target

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

A non-functional requirement states what is measured and the value to reach. A quality word with no measure and no target ("fast", "secure", "reliable") is asked about. For an objective, the three bands of [BR-F11-08](../../f11-requirements-interview/business-rules/br-f11-08-objectives-are-stated-in-three-bands.md) (Passable, Good, Excellent) are asked, and a single value given is kept.

## 💭 Why

The owner's request of 2026-12-11, from the benchmark of BMAD and OpenSpec (2026-12-03): a quality word that nobody can measure cannot be tested, and a requirement that cannot be tested is not accepted by anyone. The question keeps the decision with the person ([BR-F4-08](br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)).

## 🔎 Examples

| Case | Result |
| --- | --- |
| "The preview appears in under 3 seconds for 300 files" | Passes: a measure and a target |
| "The tool is fast" | One question: which measure, which target. The options come from the page's other numbers, the recommended one first |
| "Under 3 seconds" with no measure | One question: measured on what |
| An objective with one value | Kept. One question asks for the other two bands, and "keep one value" is an option |
| No terminal | The question is a warning, and the exit code is unchanged |

## 📍 Applies to

[UC-F4-08](../use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md), [BR-F4-08](br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [E-F4-06](../data/e-f4-06-clarification-question.md).

## 🚧 Exceptions

A requirement that a test proves true or false (a count, an identity, a refusal) needs no target.

## 🎛️ Configurable

The quality words are the list `specs.wording` (Proposed). The check can be switched off in `specs.checks`.

## ❓ Open questions

None.

---

⬅️ [BR-F4-08 The semantic checks ask, and never change the behaviour](br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md) · ⬆️ [Up](README.md) · ➡️ [BR-F4-10 One term, one word](br-f4-10-one-term-one-word.md)
