🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › ♻️ [F3 Harness lifecycle](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F3-01 Manifest of managed files

# 🗃️ E-F3-01 Manifest of managed files

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## Purpose

The manifest lists every file the tool generated in one scope, with the template it came from and its hash. It is how the tool knows what it owns ([BR-F3-01](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md)), what an upgrade may rewrite, what the drift check compares and what an uninstall removes.

## Fields

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `manifest-version` | integer | yes | The schema version, so that a later engine can read an older manifest | `1` |
| `engine-version` | string | yes | The version of `hscaffold` that wrote it | `0.3.0` |
| `scope` | enum | yes | `project` or `global` ([E-F3-03](../../../02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md)) | `project` |
| `root` | string | yes | The folder the paths are relative to | `.` |
| `files` | list | yes | One entry per managed file, sorted by `path` | |
| `files[].path` | string | yes | Relative to `root`, with `/` on every system, inside the scope's root | `.claude/agents/planner.md` |
| `files[].tool` | string | yes | The adapter or pack that generated it | `claude-code` |
| `files[].kind` | enum | yes | `instructions`, `agent`, `skill`, `command`, `hook`, `permissions`, `rule`, `ci`, `skeleton` (Proposed list, [I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)) | `agent` |
| `files[].template` | string | yes | The template id and its version | `claude-code/agents/planner@0.3.0` |
| `files[].hash` | string | yes | `sha256` of the content after the normalisation of [REQ-T07-05](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md) | `sha256:9f2c...` |
| `files[].override` | string | no | The path of the override merged into it, when there is one | `.hscaffold/overrides/.claude/agents/planner.md` |

The field names are Proposed. The content is Proposed except what T7 states: each file with its hash ([D15](../../../06-decisions/product/d15-managed-files-plus-overrides.md)).

## Relations

- One manifest per scope ([E-F3-03](../../../02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md)): the project's and the user's.
- An entry may point to an override ([E-F3-02](../../../02-functional/f03-harness-lifecycle/data/e-f3-02-override.md)).
- Written by `upgrade`, read by `doctor`, the drift check and `uninstall`.

## Lifecycle

| State | Meaning | Moved by |
| --- | --- | --- |
| Absent | Nothing is installed in the scope | |
| Written | After the first generation | `hscaffold upgrade` |
| Updated | After each upgrade or change of `harness.yaml` | `hscaffold upgrade`, `add`, `remove` |
| Deleted | After the uninstall of the scope | `hscaffold uninstall` |

An entry's file is: clean (hash equal), drifted (hash differs), missing, or removed from the manifest (a file the team now owns).

## Where it is stored

- Project scope: beside the project's harness files, committed with them (Proposed: `.hscaffold/manifest.json`).
- Global scope: in the user's folder (Proposed: `~/.hscaffold/manifest.json`).
- It is never stored in `harness.yaml`, and holds no credential.

## Format and validation

JSON (Proposed), written with sorted keys and `\n` line endings, UTF-8 without a byte order mark, so that the same input gives the same bytes on every system. The engine validates it when it reads it: an unknown `manifest-version`, a path outside `root`, a duplicate path or a malformed hash makes the commands refuse it, name the file and the field, and write nothing ([UC-F3-01](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md) E5).

## Used by

[UC-F3-01](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), [UC-F3-02](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md), [UC-F3-03](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md), [UC-F3-04](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md), [UC-F3-05](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md), [UC-F3-06](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-06-uninstall-the-harness-from-a-scope.md), [UC-F3-07](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-07-add-or-remove-a-language-an-adapter-or-a-module.md).

## Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [E-F3-02 Override](e-f3-02-override.md)
