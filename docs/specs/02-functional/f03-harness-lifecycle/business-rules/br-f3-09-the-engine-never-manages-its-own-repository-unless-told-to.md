🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › ♻️ [F3 Harness lifecycle](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F3-09 The engine never manages its own repository unless told to

# 📏 BR-F3-09 The engine never manages its own repository unless told to

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The engine refuses to generate, upgrade or remove managed files in its own repository, Harness-Scaffold's, unless a maintainer has turned dogfooding on in the project's `harness.yaml` (Proposed key `dogfooding: true`), which is allowed only once P5 has replaced the bootstrap harness.

## 💭 Why

The owner decided it on 2026-12-11 ([D49](../../../06-decisions/product/d49-nothing-written-without-the-person-s-approval.md)). Until P5, this repository is worked by its own bootstrap harness ([D34](../../../06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)), and a stray `hscaffold upgrade` run in it would overwrite files that harness owns. After P5 the engine runs its own tickets, and a maintainer may then choose to let it manage its own files.

## 🔎 Examples

| Case | Result |
| --- | --- |
| `hscaffold upgrade` in this repository, dogfooding off | Refused: the message names the repository and `dogfooding`, nothing is written, exit `1` |
| The same after P5, with `dogfooding: true` set by a maintainer | Allowed, with the preview and the confirmation of [BR-F3-08](br-f3-08-nothing-is-written-without-the-person-s-approval.md) |
| `hscaffold upgrade` in any other project | Not affected |
| An agent sets `dogfooding: true` | The change is a write to `harness.yaml` and needs the person's approval ([BR-F3-08](br-f3-08-nothing-is-written-without-the-person-s-approval.md)) |

## 📍 Applies to

[UC-F3-01](../use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), [UC-F3-03](../use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md), [UC-F3-06](../use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md), [UC-F3-07](../use-cases/uc-f3-07-add-or-remove-a-language-an-adapter-or-a-module.md), [UC-F3-08](../use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md), [UC-F3-09](../use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md).

## 🚧 Exceptions

None. How the engine recognises its own repository is Proposed: the project name in `pyproject.toml` and the `origin` remote.

## 🎛️ Configurable

Yes, only by a maintainer, only after P5: `dogfooding` (Proposed), default `false`.

## ❓ Open questions

None.

---

⬅️ [BR-F3-08 Nothing is written without the person's approval](br-f3-08-nothing-is-written-without-the-person-s-approval.md) · ⬆️ [Up](README.md) · ➡️ [BR-F3-10 An overridden managed file is merged three ways](br-f3-10-an-overridden-managed-file-is-merged-three-ways.md)
