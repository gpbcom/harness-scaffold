🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📏 [F7 Rules and enforcement](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F7-07 A project's own rules come in any language

# 📏 BR-F7-07 A project's own rules come in any language

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

A project's own rules are data, and each names an enforcer of one of five kinds that work for any language: `command`, `pattern`, `structure`, `test` and `review`. A `review` never stands alone, since a rule needs one enforcer that is not an agent ([BR-F7-01](br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md)).

## 💭 Why

A team that wants a rule of its own must not write a test framework for it, and a project must not get a style that is not its own ([D45](../../../06-decisions/product/d45-rules-in-any-language-and-rule-packs.md)).

## 🔎 Examples

| Kind | What it does | Example |
|---|---|---|
| `command` | Runs a tool the team already uses. Its exit code decides, and its findings are read from SARIF, JSON or a line pattern | A rule of ESLint, Checkstyle, golangci-lint, RuboCop or Clippy |
| `pattern` | A text or path pattern that must, or must not, appear in the files of the scope | No `console.log` in `src/`, every folder of `migrations/` numbered |
| `structure` | A query on the syntax tree, through a multi-language engine ([Q15](../../../07-questions/q15-syntax-tree-engine-of-structural-rules.md)) | A controller never calls a SQL client |
| `test` | A test in the project's own framework, run by its pack's test command | A rule only code can judge |
| `review` | A checklist item for the reviewer agent | A new endpoint says who may call it. Never alone |

## 📍 Applies to

- [📝 UC-F7-08](../use-cases/uc-f7-08-add-a-rule-from-the-chat.md)
- [📝 UC-F7-03](../use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md)
- [🗃️ E-F7-01](../data/e-f7-01-rule.md)
- [🗃️ E-F7-02](../data/e-f7-02-enforcer.md)

## 🚧 Exceptions

The `structure` kind waits for the choice of the syntax-tree engine. Until then the other four kinds work.

## 🎛️ Configurable

Yes. The team picks the kind of each rule, and the engine proposes the simplest one that can judge it.

## ❓ Open questions

[Q15](../../../07-questions/q15-syntax-tree-engine-of-structural-rules.md) (which syntax-tree engine the `structure` kind uses).

---

⬅️ [BR-F7-06 Every rule proves itself on its examples](br-f7-06-every-rule-proves-itself-on-its-examples.md) · ⬆️ [Up](README.md) · ➡️ [BR-F7-08 A new rule on existing code starts as a warning](br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md)
