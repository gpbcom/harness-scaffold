🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📏 [F7 Rules and enforcement](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F7-02 Enforcer

# 🗃️ E-F7-02 Enforcer

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## Purpose

What makes a rule hold: one test, script, hook, workflow, CI job or agent, with what it checks. The tool needs it to prove, with files and not with words, that a rule is enforced.

## Fields

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `rule` | string | yes | The ID of a rule of the index | `RULE-3` |
| `kind` | enum | yes | `test`, `script`, `hook`, `workflow`, `ci` or `agent` | `test` |
| `path` | string | yes | A path in the project, with forward slashes, that exists | `tests/rules/test_index.py` |
| `what` | string | yes | What it checks, in one sentence | `the index lists every page` |

## Relations

Each enforcer belongs to one rule ([E-F7-01](../../../02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md)). A pack's enforcers belong to the pack's rules ([BR-F7-05](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md)).

## Lifecycle

Created by [UC-F7-02](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-02-name-the-enforcers-of-a-rule.md) (or shipped by a pack, [UC-F7-03](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md)), changed when its file moves, and removed with `--remove` or with its rule. It is **broken** when its path no longer exists, which the check reports.

## Where it is stored

In the registry, `rules.registry-path` (Proposed, a JSON file beside the index): `{"rules": {"<id>": [{"kind": ..., "path": ..., "what": ...}]}}`, as SimpleERP's `enforcement.json`.

## Format and validation

- JSON, keys sorted by rule ID, the enforcers of a rule in the order added.
- Every `kind` is one of the six; every `path` exists; at least one enforcer of each rule is not of kind `agent` ([BR-F7-01](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md)).
- Invalid JSON, an unknown kind or an entry for an unknown rule is reported with its line ([S-F7-01](../../../02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md)).

## Used by

[UC-F7-02](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-02-name-the-enforcers-of-a-rule.md), [UC-F7-03](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md), [UC-F7-05](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md), [UC-F2-06](../../../02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md).

## Open questions

None.

---

⬅️ [E-F7-01 Rule](e-f7-01-rule.md) · ⬆️ [Up](README.md) · ➡️ [E-F7-03 Efficiency report](e-f7-03-efficiency-report.md)
