🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📏 [F7 Rules and enforcement](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F7-06 Every rule proves itself on its examples

# 📏 BR-F7-06 Every rule proves itself on its examples

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

A rule written in the rule file format carries a broken example and a clean one. `hscaffold rule check` runs its enforcer on both: it must fail on the broken one, naming the file, and pass on the clean one. `rule-add` saves no rule until it does.

## 💭 Why

A rule whose enforcer never fails passes for nothing and gives a false assurance. It is the method of this repository's convention tests, generalised to any language ([D45](../../../06-decisions/product/d45-rules-in-any-language-and-rule-packs.md)).

## 🔎 Examples

| Case | Result |
|---|---|
| A `pattern` rule whose broken example holds the forbidden text and whose clean one does not | Proved |
| An enforcer that passes on the broken example | Not saved by `rule-add`. In `rule check`, the rule is listed as not proving itself |
| An enforcer that fails on the clean example | The same, naming the file it wrongly flagged |
| A rule of today's format, with no examples | Not refused. `rule check` asks the person whether to add examples, as a clarification question, and its exit code is unchanged ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)) |
| A language pack's convention test | Proved by its own broken and clean fixtures, as today |

## 📍 Applies to

- [📝 UC-F7-08](../use-cases/uc-f7-08-add-a-rule-from-the-chat.md)
- [📝 UC-F7-09](../use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md)
- [🗃️ E-F7-01](../data/e-f7-01-rule.md)
- [🗃️ E-F7-02](../data/e-f7-02-enforcer.md)
- [🖥️ S-F7-01](../screens/s-f7-01-rules-check-report.md)

## 🚧 Exceptions

A rule whose only enforcer is a `review` has nothing to run: it is not a rule on its own ([BR-F7-01](br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md)).

## 🎛️ Configurable

No. The examples are part of the rule.

## ❓ Open questions

None.

---

⬅️ [BR-F7-05 Language rules come from the language packs](br-f7-05-language-rules-come-from-the-language-packs.md) · ⬆️ [Up](README.md) · ➡️ [BR-F7-07 A project's own rules come in any language](br-f7-07-a-project-s-own-rules-come-in-any-language.md)
