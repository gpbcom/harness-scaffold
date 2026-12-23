🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › ⚙️ [T1 Engine core](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T01-02 `harness.yaml` validated with clear errors

# 📌 REQ-T01-02 `harness.yaml` validated with clear errors

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The engine must load, validate and write `harness.yaml` through typed models, and every refusal must name the file, the field, the value and the values expected, say what to do, and exit with code 2.

## 💭 Why

`harness.yaml` holds every answer of the wizard and is read by every command ([E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md), [D12](../../../06-decisions/product/d12-wizard-and-configuration-file.md)). A silent mistake in it would generate the wrong harness, and a secret in it would be published ([BR-F1-06](../../../02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)).

## ☑️ Acceptance criteria

1. Given a valid `harness.yaml`, when it is loaded and written back, then the bytes are the same: keys in the model's stable order, UTF-8, `\n` line ends (Proposed).
2. Given a key no model knows, when the file is loaded, then it is refused and the message names the key and the keys that are allowed there.
3. Given a value outside its list, such as `git.host: svn`, when the file is loaded, then the message names `git.host`, the value `svn` and the values `github`, `gitlab`, `bitbucket`, `plain`.
4. Given a wrong type, such as a string where a list is expected, when the file is loaded, then the field and the expected type are named.
5. Given a field that would hold a credential, when the file is loaded or written, then it is refused ([BR-F1-06](../../../02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md), [REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)) and the value is never printed or logged.
6. Given YAML that does not parse, when the file is loaded, then the message holds the file, the line and the column, and what to fix (Proposed).
7. Given a section added by a later phase (`board`, `release`, `team`, `qa`), when the file is loaded, then that section is validated by its own model and the others are untouched.
8. Given any of these refusals, when the command ends, then the exit code is 2 and nothing was written to the project.

## 📊 Measure

Every field of every model has a test that refuses a bad value and a test that accepts a good one: 100 % of the fields. Every refusal message holds the four parts (field, value, expected, action).

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F1](../../../02-functional/f01-project-setup/README.md) (the wizard and the replay), [F3](../../../02-functional/f03-harness-lifecycle/README.md), [F5](../../../02-functional/f05-tickets/README.md), [F6](../../../02-functional/f06-board-gitflow-and-release/README.md), [F7](../../../02-functional/f07-rules-and-enforcement/README.md), [F9](../../../02-functional/f09-team-collaboration/README.md). It is the base of [I-T01-02](../../../03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md) and [E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md).

## 🧪 Tests

`tests/core/config/` loads valid, unknown-key, wrong-value, wrong-type, secret and malformed files, on Windows, macOS and Linux, and compares the messages' parts. A round trip test runs on each model ([P0](../../../00-vision/roadmap/phases/01-p0-foundations.md), ticket T0.06).

## ❓ Open questions

None: [Q8](../../../07-questions/q8-pydantic-in-the-engine.md) is answered by [D37](../../../06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md) (Pydantic models in `src/hscaffold/model/`).

---

⬅️ [REQ-T01-01 One installable package with one command](req-t01-01-one-installable-package-with-one-command.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T01-03 Every command can run again and does nothing twice](req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)
