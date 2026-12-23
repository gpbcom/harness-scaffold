🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🔍 [F2 Project adoption](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F2-05 The same rule from several sources is one rule with all its sources

# 📏 BR-F2-05 The same rule from several sources is one rule with all its sources

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The same rule found in several sources is one rule with all its sources, never several rules.

## 💭 Why

A line length written in `CLAUDE.md`, set in `pyproject.toml` and checked in CI is one rule seen three times. Showing three would make the review long and the harness repeat itself, and the enforcers of one source help another.

## 🔎 Examples

| Found in | Result |
| --- | --- |
| `CLAUDE.md` "lines at most 120" and ruff `line-length = 120` | One rule, two sources, the ruff setting as enforcer |
| Ruff `line-length = 120` and CI job `lint` that runs ruff | One rule, two enforcers |
| `AGENTS.md` and `CLAUDE.md` with the same paragraph | One rule, two sources |
| An inferred convention that restates an extracted rule | The evidence files join that rule as sources |
| `CLAUDE.md` says 100 and ruff says 120 | Two rules marked as a conflict, never merged: the maintainer decides |
| Two rules that look similar but differ | Kept apart; the maintainer may merge them by hand (Proposed) |

## 📍 Applies to

[UC-F2-02](../../../02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md), [UC-F2-03](../../../02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md), [UC-F2-04](../../../02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md), [UC-F2-05](../../../02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md), [UC-F2-06](../../../02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md), [E-F2-01](../../../02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md), [E-F2-02](../../../02-functional/f02-project-adoption/data/e-f2-02-rule-source.md).

## 🚧 Exceptions

A conflict of values is not a same rule.

## 🎛️ Configurable

No. The matching key is the enforcer's identity (tool and setting) or the normalised statement (Proposed); the maintainer may merge or split by hand.

## ❓ Open questions

None.

---

⬅️ [BR-F2-04 A rule with no enforcer is listed as unenforced](br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md) · ⬆️ [Up](README.md) · ➡️ [BR-F2-06 The inference agent only reads the code](br-f2-06-the-inference-agent-only-reads-the-code.md)
