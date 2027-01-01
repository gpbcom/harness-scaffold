🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › ♻️ [F3 Harness lifecycle](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F3-02 Override

# 🗃️ E-F3-02 Override

**Status:** ✅ specified

**Built:** ⬜ not yet: `hscaffold override`, `project.overrides-dir`.

## 🧭 Purpose

An override is a team's change to one managed file, kept in the overrides folder and merged into the render at every generation, so that an upgrade never loses it ([D15](../../../06-decisions/product/d15-managed-files-plus-overrides.md)).

## 🏷️ Fields

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `path` | string | yes | The path of the managed file it targets, relative to the scope's root, mirrored under the overrides folder | `.claude/agents/planner.md` |
| `mode` | enum | no | `replace` (default) or `extend` | `extend` |
| `content` | text | yes | The text that replaces or extends the generated file | |
| `scope` | enum | yes | The scope of the target, from the folder it sits in | `project` |

How an override is merged, and its layout, are in [I-T07-01](../../../03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md).

## 🧬 Relations

- Targets one managed file of [E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md), which records it in `files[].override`.
- Belongs to one scope ([E-F3-03](../../../02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md)).

## ♻️ Lifecycle

| State | Meaning | Moved by |
| --- | --- | --- |
| Created | The person adds the file | The person, or `hscaffold override add` |
| Applied | Merged at the last generation | `hscaffold upgrade` |
| Orphan | Its target is no longer generated | A template or configuration change |
| Needs review | Its `extend` anchor is gone from a newer template | `hscaffold upgrade` |
| Deleted | The person removes the file | The person; `uninstall --purge-overrides` |

No generation changes an override file ([BR-F3-02](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md)).

## 📍 Where it is stored

- Project scope: the overrides folder in the repository, versioned with the code (Proposed: `.hscaffold/overrides/`, the folder is `project.overrides-dir` in `harness.yaml`).
- Global scope: the user's own overrides folder (`~/.hscaffold/overrides/`).

## 🛂 Format and validation

A plain file of the same type as its target (Markdown, JSON, YAML, TOML), UTF-8. The engine checks that the path stays inside the overrides folder, that the target exists in the manifest or the templates and is not a team-owned file, which the team edits directly ([REQ-T07-10](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md)), that the encoding is valid and that, for a structured target, the merged result is still valid. An error names the file and the problem, and that file's render is skipped ([UC-F3-02](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md) E2).

## 🔗 Used by

[UC-F3-01](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), [UC-F3-02](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md), [UC-F3-04](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md), [UC-F3-05](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md), [UC-F3-06](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md), [UC-F3-07](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-07-add-or-remove-a-language-an-adapter-or-a-module.md).

## ❓ Open questions

None.

---

⬅️ [E-F3-01 Manifest of managed files](e-f3-01-manifest-of-managed-files.md) · ⬆️ [Up](README.md) · ➡️ [E-F3-03 Installation scope](e-f3-03-installation-scope.md)
