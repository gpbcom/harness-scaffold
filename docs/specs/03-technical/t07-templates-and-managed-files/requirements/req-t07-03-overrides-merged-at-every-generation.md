🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📄 [T7 Templates and managed files](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T07-03 Overrides merged at every generation

# 📌 REQ-T07-03 Overrides merged at every generation

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

A team's changes must live in an overrides folder that is merged into the render at every generation, and no generation, upgrade or uninstall may change a file of the overrides folder.

## 💭 Why

[D15](../../../06-decisions/product/d15-managed-files-plus-overrides.md) and [BR-F3-02](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md): teams customise through the configuration and the overrides folder, so that an upgrade never loses their changes and no three-way merge is needed. [UC-F3-02](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md) is the person's side.

## ☑️ Acceptance criteria

1. Given a file at the same relative path in the overrides folder (`.hscaffold/overrides/` at project scope, `~/.hscaffold/overrides/` at global scope, Proposed), when the file is generated, then the override replaces the generated content, or extends it when the override asks for it ([I-T07-01](../../../03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md)).
2. Given the override, when the generation runs again or a newer template is installed, then the merged file is rewritten and the override file is byte-identical.
3. Given an override whose path leaves the overrides folder, whose encoding is not valid UTF-8 or whose merged result is not valid for a structured target (JSON, YAML), when it is read, then that file's render is skipped and the error names the file and the problem.
4. Given an override whose target is no longer generated, when the generation runs, then it is kept and listed as an orphan, never deleted.
5. Given an `extend` override whose anchor is not in a newer template, when `upgrade` runs, then the file is marked as needing review and the merged render is not written (Proposed).
6. Given the manifest, when an override is merged, then the manifest entry holds the override's path and the hash of the merged content.
7. Given the overrides folder is set by `project.overrides-dir` (Proposed), when it is not the default, then every command reads that one.

## 📊 Measure

Override files changed by a generation: 0. Orphans deleted: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [F4 Specifications](../../../02-functional/f04-specifications/README.md) (the specification templates of a project), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md).

## 🧪 Tests

A test writes an override, runs the generation twice and installs a newer template, and compares the override's bytes; tests of an invalid, an orphan and an unanchored override; on Windows, macOS and Linux.

## ❓ Open questions

None.

---

⬅️ [REQ-T07-02 Manifest of managed files](req-t07-02-manifest-of-managed-files.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T07-04 Drift check](req-t07-04-drift-check.md)
