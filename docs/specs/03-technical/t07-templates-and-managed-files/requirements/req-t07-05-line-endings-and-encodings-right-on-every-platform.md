🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📄 [T7 Templates and managed files](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T07-05 Line endings and encodings right on every platform

# 📌 REQ-T07-05 Line endings and encodings right on every platform

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The tool must write every managed text file as UTF-8 with LF line endings and no byte order mark, hash it after the same normalisation, and give the same hash on Windows, macOS and Linux.

## 💭 Why

A project is shared by people on three systems. Git may convert line endings on a checkout, and an editor may add a byte order mark. If the hash depended on either, the drift check ([REQ-T07-04](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md)) would fail for the colleague on another system and the manifest would differ between machines ([REQ-T07-02](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md)).

## ☑️ Acceptance criteria

1. Given a template with any line endings, when it is rendered, then the file is written with `\n` and encoded as UTF-8, with no byte order mark.
2. Given the content of a file, when its hash is computed, then it is the `sha256` of the content after a conversion of CRLF to LF and the removal of a leading byte order mark, with `sha256:` before it ([E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)).
3. Given the same file checked out with CRLF on Windows, when it is hashed, then the hash equals the one in the manifest.
4. Given a path in the manifest, when it is written, then it uses `/` on every system and is relative to the scope's root, and two paths that differ only in case are refused.
5. Given a file mode, when a file is written on macOS or Linux, then its executable bit follows the template, and on Windows it is ignored without error.
6. Given a text that is not valid UTF-8 in a template or an override, when it is read, then the error names the file ([REQ-T07-03](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md)).
7. Given a managed file is not text, when a template declares it, then the declaration is refused: managed files are text (Proposed).

## 📊 Measure

Hash differences between the three systems for one input: 0. Files written with a byte order mark or CRLF: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F1 Project setup](../../../02-functional/f01-project-setup/README.md), [F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md).

## 🧪 Tests

The golden files of [REQ-T07-01](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md) are rendered with each line-ending setting of Git on the three systems and compared byte for byte and hash for hash. Tests with a byte order mark, a CRLF checkout, a non-UTF-8 override, and two paths differing in case.

## ❓ Open questions

None.

---

⬅️ [REQ-T07-04 Drift check](req-t07-04-drift-check.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T07-06 Preview of every change](req-t07-06-preview-of-every-change.md)
