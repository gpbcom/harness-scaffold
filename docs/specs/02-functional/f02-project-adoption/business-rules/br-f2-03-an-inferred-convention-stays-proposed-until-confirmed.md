🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🔍 [F2 Project adoption](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F2-03 An inferred convention stays "(Proposed)" until confirmed

# 📏 BR-F2-03 An inferred convention stays "(Proposed)" until confirmed

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

A convention inferred by an agent stays "(Proposed)" until a person confirms it, and an unconfirmed rule is never installed.

## 💭 Why

The agent may invent a convention the code does not follow, and a wrong rule entering the harness would bind every later agent. [D11](../../../06-decisions/product/d11-adopt-extracts-from-four-sources.md) says inferred rules wait for the team to confirm, and the project's own rule is that nothing is invented.

## 🔎 Examples

| Case | Result |
| --- | --- |
| The agent proposes "Services have one class per file" with three files | Rule created, status `proposed`, label "(Proposed)" on every screen and in the report |
| The maintainer confirms it | Status `confirmed`, the label goes, it is installed |
| The maintainer edits it | Status `edited`, installed with the new statement, the original kept in the report |
| The maintainer rejects it | Status `rejected`, not installed, listed in the report |
| Non-interactive run with no decision in the review file | Stays `proposed`, not installed, the run names how many wait |
| An answer with no file as evidence | Dropped, never shown |
| An agent claims a rule is "confirmed" | Ignored: only a person's decision sets the status |

## 📍 Applies to

[UC-F2-05](../../../02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md), [UC-F2-06](../../../02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md), [UC-F2-07](../../../02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md), [E-F2-01](../../../02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md).

## 🚧 Exceptions

None. Rules extracted deterministically from a file are also reviewed before installation ([UC-F2-06](../../../02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md)), but they are not labelled "(Proposed)", because their text exists in the project.

## 🎛️ Configurable

No. The inference itself can be switched off (`rules.adoption.inference.enabled`, Proposed), the confirmation cannot.

## ❓ Open questions

None.

---

⬅️ [BR-F2-02 Every extracted rule cites its source file and line](br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md) · ⬆️ [Up](README.md) · ➡️ [BR-F2-04 A rule with no enforcer is listed as unenforced](br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md)
