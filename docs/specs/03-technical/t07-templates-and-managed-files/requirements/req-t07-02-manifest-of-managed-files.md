🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📄 [T7 Templates and managed files](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T07-02 Manifest of managed files

# 📌 REQ-T07-02 Manifest of managed files

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The tool must write, for each scope, a manifest that lists every file it generated there with its path, its template, its scope and its hash, and must write it so that a second generation of the same input changes nothing.

## 💭 Why

[D15](../../../06-decisions/product/d15-managed-files-plus-overrides.md): the manifest is how the tool knows what it owns ([BR-F3-01](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-01-a-managed-file-belongs-to-the-tool.md)), what an upgrade may rewrite, what the drift check compares and what an uninstall removes ([BR-F3-06](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-06-uninstall-removes-only-the-files-of-the-manifest.md)). The entry's fields are those of [E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md).

## ☑️ Acceptance criteria

1. Given a generation, when it ends, then the manifest of the scope lists every file written, with `path`, `tool`, `kind`, `template` and `hash`, sorted by `path`.
2. Given the project scope, when the manifest is written, then it is `.hscaffold/manifest.json` in the project, and at global scope `~/.hscaffold/manifest.json` (Proposed), each in JSON with sorted keys, `\n` line endings and UTF-8 without a byte order mark.
3. Given a second generation of the same input, when it ends, then no file and not the manifest is changed ([REQ-T01-03](../../../03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).
4. Given a manifest with an unknown `manifest-version`, a path outside `root`, a duplicate path or a malformed hash, when a command reads it, then the command refuses it, names the file and the field, and writes nothing.
5. Given a generation fails halfway, when it ends, then the manifest lists only the files that are really written, and the files it created before the failure are removed.
6. Given a team removes a file from the manifest (`hscaffold unmanage <path>`, Proposed), when the next upgrade runs, then the file is not touched.
7. Given any manifest, when it is searched, then it holds no credential.

## 📊 Measure

Files written and absent from the manifest: 0. Manifest bytes that differ between two generations of one input: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F1 Project setup](../../../02-functional/f01-project-setup/README.md), [F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md).

## 🧪 Tests

Tests write, rewrite and corrupt a manifest in a temporary project and a temporary home folder, and compare the bytes of two generations, on Windows, macOS and Linux.

## ❓ Open questions

None.

---

⬅️ [REQ-T07-01 Templates rendered with the project's configuration](req-t07-01-templates-rendered-with-the-project-s-configuration.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T07-03 Overrides merged at every generation](req-t07-03-overrides-merged-at-every-generation.md)
