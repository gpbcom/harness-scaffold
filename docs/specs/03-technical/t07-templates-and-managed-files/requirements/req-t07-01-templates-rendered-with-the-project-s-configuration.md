🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📄 [T7 Templates and managed files](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T07-01 Templates rendered with the project's configuration

# 📌 REQ-T07-01 Templates rendered with the project's configuration

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Every file the tool writes must come from a template rendered with the project's `harness.yaml`, the same input must give the same bytes on every system, and a variable the configuration does not hold must be an error that names it.

## 💭 Why

[D15](../../../06-decisions/product/d15-managed-files-plus-overrides.md): generated files belong to the tool and are written again by `upgrade`, so they must be reproducible from a template and a configuration. A rendering that depends on the machine would make the drift check ([REQ-T07-04](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md)) fail on a colleague's laptop.

## ☑️ Acceptance criteria

1. Given a template and a `harness.yaml`, when the file is rendered on Windows, macOS and Linux, then the bytes are the same.
2. Given a template that uses a variable the configuration does not hold, when it is rendered, then rendering stops, the error names the variable and the template, and no file is written.
3. Given a template, when it is rendered, then it can read the configuration and nothing else: no file, no environment variable, no clock and no command (Proposed).
4. Given each template has an id and a version, when a file is rendered, then the id and version are returned for the manifest ([E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)).
5. Given a language pack, a Git host adapter or an AI coding tool adapter holds templates, when the engine looks for them, then it finds the shipped ones in `src/hscaffold/conf/templates/<owner>/` ([D56](../../../06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md)) and a third party's in a `templates/` folder beside its module, and nowhere else ([I-T07-01](../../../03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md)).
6. Given rendering the same input twice, when the second render is compared with the first, then they are identical.

## 📊 Measure

Differences between the bytes of the three systems for the same input: 0. Missing variables that reach a written file: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F1 Project setup](../../../02-functional/f01-project-setup/README.md), [F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [F4 Specifications](../../../02-functional/f04-specifications/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md).

## 🧪 Tests

Golden-file tests render each template of each adapter and pack from a sample `harness.yaml` and compare the bytes, on the three systems in CI. A test removes a key from the configuration for each variable the template uses.

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [REQ-T07-02 Manifest of managed files](req-t07-02-manifest-of-managed-files.md)
