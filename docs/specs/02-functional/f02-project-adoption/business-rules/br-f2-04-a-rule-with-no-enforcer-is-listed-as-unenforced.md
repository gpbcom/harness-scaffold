🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🔍 [F2 Project adoption](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F2-04 A rule with no enforcer is listed as unenforced

# 📏 BR-F2-04 A rule with no enforcer is listed as unenforced

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

A rule with no enforcer other than an agent's reading is listed as unenforced, on the review screen and in the adoption report.

## 💭 Why

A rule that nothing checks holds only while an agent remembers it. The harness requires an enforcer that is not only an agent's reading ([BR-F7-01](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md)); adoption must show the maintainer which existing rules fall short, instead of hiding it.

## 🔎 Examples

| Rule | Enforcer found | Listed as |
| --- | --- | --- |
| "Lines are at most 120 characters" | The ruff setting and the CI job that runs it | Enforced |
| "Use British English in docs" in `CLAUDE.md` | None | Unenforced |
| "Every PR needs two approvals" | The branch protection setting | Enforced |
| "Never edit generated files" | A hook that blocks it | Enforced |
| "Prefer small functions" inferred by the agent | None | Unenforced and "(Proposed)" |
| Branch protection could not be read | Not read, so the rule is not guessed | Listed under not read, not as unenforced |

## 📍 Applies to

[UC-F2-02](../../../02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md), [UC-F2-03](../../../02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md), [UC-F2-04](../../../02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md), [UC-F2-06](../../../02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md), [UC-F2-07](../../../02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md), [E-F2-01](../../../02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md), [E-F2-03](../../../02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md).

## 🚧 Exceptions

None. Adoption does not refuse an unenforced rule: it installs it flagged, and the rules check of [F7](../../../02-functional/f07-rules-and-enforcement/README.md) reports it until an enforcer is added (Proposed).

## 🎛️ Configurable

No.

## ❓ Open questions

None.

---

⬅️ [BR-F2-03 An inferred convention stays "(Proposed)" until confirmed](br-f2-03-an-inferred-convention-stays-proposed-until-confirmed.md) · ⬆️ [Up](README.md) · ➡️ [BR-F2-05 The same rule from several sources is one rule with all its sources](br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md)
