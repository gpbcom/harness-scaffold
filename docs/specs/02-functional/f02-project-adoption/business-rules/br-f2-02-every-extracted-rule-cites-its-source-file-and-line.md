🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🔍 [F2 Project adoption](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F2-02 Every extracted rule cites its source file and line

# 📏 BR-F2-02 Every extracted rule cites its source file and line

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Every rule that adoption extracts or infers cites its source: the file and the line, or the line range, it comes from, and never the value of a secret found there.

## 💭 Why

A maintainer must be able to check any proposed rule against the text it comes from, and a rule with no source cannot be reviewed ([D11](../../../06-decisions/product/d11-adopt-extracts-from-four-sources.md)). A secret in a source must not leak into a rule, the report or a log ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).

## 🔎 Examples

| Source | Citation |
| --- | --- |
| `CLAUDE.md`, third bullet of a list | `CLAUDE.md:42` |
| `pyproject.toml`, `line-length = 120` | `pyproject.toml:38` and the section `tool.ruff` |
| A CI job | `.github/workflows/ci.yml:17-24` |
| A CODEOWNERS entry | `CODEOWNERS:3` |
| Branch protection read from the host | `github:branch-protection/main`, with the setting's name (no line exists) (Proposed form) |
| An inferred convention | The files and lines that show it, at least one |
| A file with a token in a value | Cites the file and line; the rule's statement and excerpt hold the key name, not the token |
| A rule with no file | Refused: a test fails on it |

## 📍 Applies to

[UC-F2-02](../../../02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md), [UC-F2-03](../../../02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md), [UC-F2-04](../../../02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md), [UC-F2-05](../../../02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md), [E-F2-01](../../../02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md), [E-F2-02](../../../02-functional/f02-project-adoption/data/e-f2-02-rule-source.md).

## 🚧 Exceptions

None. A source that has no line (a host setting) cites its API resource instead.

## 🎛️ Configurable

No. A project cannot turn citations off.

## ❓ Open questions

None.

---

⬅️ [BR-F2-01 Adoption changes no existing file without a backup and a confirmation](br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md) · ⬆️ [Up](README.md) · ➡️ [BR-F2-03 An inferred convention stays "(Proposed)" until confirmed](br-f2-03-an-inferred-convention-stays-proposed-until-confirmed.md)
