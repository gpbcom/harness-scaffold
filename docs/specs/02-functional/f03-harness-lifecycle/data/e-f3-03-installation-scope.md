🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › ♻️ [F3 Harness lifecycle](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F3-03 Installation scope

# 🗃️ E-F3-03 Installation scope

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

An installation scope says where an AI coding tool's files are installed: the project, in the repository and shared by the team, or global, in the user's own configuration ([D24](../../../06-decisions/product/d24-project-or-global-scope.md)). It decides the root of the files, the manifest and the overrides folder.

## 🏷️ Fields

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `name` | enum | yes | `project` or `global` | `global` |
| `tool` | string | yes | The AI coding tool (`ai-tools[].id` of `harness.yaml`) | `claude-code` |
| `root` | path | yes | Declared by the adapter for the scope | `~/.claude/` |
| `supported` | boolean | yes | Whether the adapter declares the scope ([REQ-T05-06](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md)) | `true` |
| `kinds` | list | yes | The kinds of file that may be installed there, `repository-only` kinds excluded at global scope ([BR-F3-05](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)) | `agent`, `skill` |
| `manifest` | path | yes | The manifest of the scope ([E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)) | `~/.hscaffold/manifest.json` |

| Tool | Project root | Global root |
| --- | --- | --- |
| Claude Code | `.claude/`, `CLAUDE.md` | `~/.claude/` |
| Gemini CLI | `.gemini/`, `GEMINI.md` | `~/.gemini/` |
| Codex | its files in the repository | `~/.codex/` (Proposed) |
| Cursor | its rules in the repository | none declared (Proposed) |

## 🧬 Relations

- Chosen in `harness.yaml` (`ai-tools[].scope`, [E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md)).
- Has one manifest ([E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)) and one overrides folder ([E-F3-02](../../../02-functional/f03-harness-lifecycle/data/e-f3-02-override.md)).
- Governed by [BR-F3-04](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-04-a-project-file-wins-over-the-global-file-of-the-same-name.md) and [BR-F3-05](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md).

## ♻️ Lifecycle

Chosen in the wizard or `harness.yaml`; installed by `upgrade`; changed by editing the key and upgrading, which moves the files; ended by `uninstall --scope <name>`.

## 📍 Where it is stored

In `harness.yaml`, under `ai-tools`, as the entry's `scope` (default `project`, Proposed). The roots are declared by the adapters, not stored.

## 🛂 Format and validation

An enum validated with `harness.yaml` ([REQ-T01-02](../../../03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md)). A scope the adapter does not support is refused with the scope and the supported ones named; an unknown scope is refused with the expected values.

## 🔗 Used by

[UC-F3-01](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), [UC-F3-03](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md), [UC-F3-05](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md), [UC-F3-06](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md), [UC-F3-07](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-07-add-or-remove-a-language-an-adapter-or-a-module.md), [FL-F3-02](../../../02-functional/f03-harness-lifecycle/flows/fl-f3-02-install-the-harness-at-global-scope.md).

## ❓ Open questions

None.

---

⬅️ [E-F3-02 Override](e-f3-02-override.md) · ⬆️ [Up](README.md) · ➡️ [E-F3-04 Pack pin and lock](e-f3-04-pack-pin-and-lock.md)
