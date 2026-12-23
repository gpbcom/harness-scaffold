🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🔍 [F2 Project adoption](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F2-02 Rule source

# 🗃️ E-F2-02 Rule source

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

Where a rule comes from: one file and line, one host setting, or one piece of inferred evidence. A rule has one or more of them.

## 🏷️ Fields

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `kind` | enum | yes | `ai-instruction`, `linter-config`, `ci`, `hook`, `codeowners`, `branch-protection`, `inferred` | `ai-instruction` |
| `path` | string | yes | Relative to the project root, with forward slashes; or the host resource for branch protection | `CLAUDE.md` |
| `line-start` | integer | no | 1 or more; absent for a host setting | `42` |
| `line-end` | integer | no | At least `line-start` | `44` |
| `setting` | string | no | Key path of a configuration setting | `tool.ruff.line-length` |
| `excerpt` | string | no | At most 200 characters, with any secret removed ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)) | `Lines are at most 120 characters` |
| `read-by` | string | yes | The pack or adapter id | `claude-code` |
| `tool` | string | no | The tool whose file it is | `ruff` |

## 🧬 Relations

Belongs to one or more [E-F2-01](../../../02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md) (the same source may justify several rules). A source that could not be read is not an `E-F2-02`: it is listed under "not read" in [E-F2-03](../../../02-functional/f02-project-adoption/data/e-f2-03-adoption-report.md).

## ♻️ Lifecycle

Created when a reader reads a file; never changed by the review. Dropped when its only rule is rejected, but kept in the report.

## 📍 Where it is stored

Inside its rule, in the review file and in the report.

## 🛂 Format and validation

YAML. `path` must exist in the project at the time of the run, except for host resources. `line-start` must exist in the file. A source with no `path` is refused ([BR-F2-02](../../../02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md)).

## 🔗 Used by

[UC-F2-01](../../../02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [UC-F2-02](../../../02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md), [UC-F2-03](../../../02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md), [UC-F2-04](../../../02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md), [UC-F2-05](../../../02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md), [UC-F2-06](../../../02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md).

## ❓ Open questions

None.

---

⬅️ [E-F2-01 Extracted rule](e-f2-01-extracted-rule.md) · ⬆️ [Up](README.md) · ➡️ [E-F2-03 Adoption report](e-f2-03-adoption-report.md)
