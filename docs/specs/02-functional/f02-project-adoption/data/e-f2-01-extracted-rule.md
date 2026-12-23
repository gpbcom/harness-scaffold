🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🔍 [F2 Project adoption](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F2-01 Extracted rule

# 🗃️ E-F2-01 Extracted rule

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

One rule proposed by adoption, before and after the maintainer's decision. The review screen, the installation and the report all work on this entity.

## 🏷️ Fields

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `id` | string | yes | Stable within a run: `AR-<nn>`, never reused (Proposed) | `AR-07` |
| `statement` | string | yes | One sentence, stripped, not empty, no secret value | `Lines are at most 120 characters.` |
| `original-statement` | string | no | Set when the maintainer edits `statement` | `Keep lines short.` |
| `origin` | enum | yes | `instruction`, `linter`, `ci`, `hook`, `codeowners`, `branch-protection`, `inferred` | `linter` |
| `status` | enum | yes | `extracted`, `proposed`, `confirmed`, `edited`, `rejected` ([BR-F2-03](../../../02-functional/f02-project-adoption/business-rules/br-f2-03-an-inferred-convention-stays-proposed-until-confirmed.md)) | `extracted` |
| `sources` | list of [E-F2-02](../../../02-functional/f02-project-adoption/data/e-f2-02-rule-source.md) | yes | At least one ([BR-F2-02](../../../02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md)) | `pyproject.toml:38` |
| `enforcers` | list | yes | May be empty; entries are the setting, job, hook or protection and the command | `ruff line-length` |
| `enforced` | boolean | yes | False when no enforcer other than an agent's reading ([BR-F2-04](../../../02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md)) | `true` |
| `language` | string | no | The pack that read it | `python` |
| `conflicts-with` | list of ids | no | Rules with another value, never merged | `AR-09` |
| `decided-by` | string | no | The person's name from Git configuration (Proposed) | `A. Maintainer` |

## 🧬 Relations

Has one or more [E-F2-02](../../../02-functional/f02-project-adoption/data/e-f2-02-rule-source.md) sources. Is listed in one [E-F2-03](../../../02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md). Becomes, once installed, a rule of [E-F7-01](../../../02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md) with its enforcers of [E-F7-02](../../../02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md).

## ♻️ Lifecycle

`extracted` (read from a file) or `proposed` (inferred) then, by the maintainer's decision in [UC-F2-06](../../../02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md), `confirmed`, `edited` or `rejected`. Only `confirmed` and `edited` rules are installed ([UC-F2-07](../../../02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md)). A rule left undecided stays as it was.

## 📍 Where it is stored

In memory during the run and, with the decisions, in `.hscaffold/adoption/review.yaml` (Proposed). Installed rules are in the rule index, pages and registry of [F7](../../../02-functional/f07-rules-and-enforcement/README.md); the report keeps every rule, rejected ones included.

## 🛂 Format and validation

YAML. A field with a wrong value, an empty `sources` list or an unknown `status` is refused with the field name and the allowed values ([REQ-T01-02](../../../03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md)). A statement that holds a secret pattern is refused.

## 🔗 Used by

[UC-F2-02](../../../02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md), [UC-F2-03](../../../02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md), [UC-F2-04](../../../02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md), [UC-F2-05](../../../02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md), [UC-F2-06](../../../02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md), [UC-F2-07](../../../02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md).

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [E-F2-02 Rule source](e-f2-02-rule-source.md)
