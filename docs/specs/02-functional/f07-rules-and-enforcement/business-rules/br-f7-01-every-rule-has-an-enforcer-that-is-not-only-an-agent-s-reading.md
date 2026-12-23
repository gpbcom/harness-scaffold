🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📏 [F7 Rules and enforcement](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F7-01 Every rule has an enforcer that is not only an agent's reading

# 📏 BR-F7-01 Every rule has an enforcer that is not only an agent's reading

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Every rule has an entry in the enforcement registry, every path it names exists, and at least one enforcer is not an agent's reading: a test, a script, a hook, a workflow or a CI job.

## 💭 Why

A rule checked by reading only is a wish. In SimpleERP, a rule with no enforcer was found missing only when it had already failed, as a front-end ticket merged with its screens untested (its TKT-22). The owner's rule is the same here: no rule is accepted that nothing can fail.

## 🔎 Examples

| Case | Registry entry | Verdict |
| --- | --- | --- |
| A rule with a test and a reviewer agent | `test` + `agent` | Passes |
| A rule with a script only | `script` | Passes |
| A rule with a reviewer agent only | `agent` | Fails: "reading only" |
| A rule with no entry | none | Fails: unenforced |
| A rule whose test file was deleted | `test` with a missing path | Fails: names the path |
| A registry entry for a rule not in the index | entry with no rule | Fails: names the entry |
| An adopted rule with no enforcer | none | Listed as unenforced when adopted ([BR-F2-04](../../../02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md)), fails the check until enforced |

## 📍 Applies to

[UC-F7-02](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-02-name-the-enforcers-of-a-rule.md), [UC-F7-05](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md), [UC-F7-03](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md), [UC-F2-06](../../../02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md); entities [E-F7-01](../../../02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md) and [E-F7-02](../../../02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md). Checked by `hscaffold rule check` ([S-F7-01](../../../02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md)).

## 🚧 Exceptions

None for a rule of the index. A rule extracted by adoption is shown as unenforced and not hidden, so that the team sees what remains to enforce; the check still fails on it once the rule is confirmed ([UC-F2-06](../../../02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md)).

## 🎛️ Configurable

No. A project may add enforcer kinds only through the engine's interface, and the rule "not only an agent's reading" cannot be switched off.

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [BR-F7-02 What every session loads stays under its byte budget](br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md)
