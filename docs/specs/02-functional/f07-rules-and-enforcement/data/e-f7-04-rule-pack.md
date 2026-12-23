🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📏 [F7 Rules and enforcement](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F7-04 Rule pack

# 🗃️ E-F7-04 Rule pack

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

A rule pack is a versioned set of rule files, from a Git repository or the engine's registry, pinned in `harness.yaml`. The engine needs it to add the rules of a team or of a language, to update them, and to remember which pack rules a project turned off and why.

## 🏷️ Fields

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `name` | string | yes | Kebab-case, unique in the project | `acme-conventions` |
| `version` | string | yes | A version of the pack | `1.2.0` |
| `source` | string | yes | A Git address, a path or `registry` | `git@host:acme/rules.git` |
| `signature` | string | for a pack from Git | Checked before install ([REQ-T01-07](../../../03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md)) | `sha256:...` |
| `rules` | list of [E-F7-01](e-f7-01-rule.md) | yes | The pack's rule files, each with its examples | `["PY-1", "PY-2"]` |
| `off` | list of objects | no | Each `{rule, reason}`. A reason is required | `[{"rule": "PY-3", "reason": "generated code"}]` |

## 🧬 Relations

- A pack holds rules ([E-F7-01](e-f7-01-rule.md)).
- A pack is pinned in the lock like any pack ([E-F3-04](../../../02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md)).
- The language packs are rule packs whose rules come on by default ([BR-F7-05](../business-rules/br-f7-05-language-rules-come-from-the-language-packs.md)).

## ♻️ Lifecycle

Added, updated with the person's confirmation, and removed. A rule turned off keeps its entry in `off` with its reason, until it is turned on again.

## 📍 Where it is stored

The pack's files under `rules.dir` (Proposed), and its pin in `harness.yaml` and the lock.

## 🛂 Format and validation

YAML for the pack's description and its rule files (names in kebab-case). `hscaffold rule check` reports a pack whose signature, version or `engine` range is not valid, a rule turned off with no reason, and a rule that does not prove itself ([BR-F7-06](../business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md)).

## 🔗 Used by

- [📝 UC-F7-09](../use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md)
- [📝 UC-F7-03](../use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md)
- [📝 UC-F3-09](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md)

## ❓ Open questions

None.

---

⬅️ [E-F7-03 Efficiency report](e-f7-03-efficiency-report.md) · ⬆️ [Up](README.md)
