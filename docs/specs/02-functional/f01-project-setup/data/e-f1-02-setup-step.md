🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🧰 [F1 Project setup](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F1-02 Setup step

# 🗃️ E-F1-02 Setup step

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

One step of the generation, recorded as it ends, so that an interrupted setup resumes where it stopped ([BR-F1-05](../../../02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md)). The list of steps is the setup state, kept only while a setup is under way.

## 🏷️ Fields

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `id` | string | yes | `<kind>` or `<kind>:<name>`, unique in the state; kinds `git-init`, `skeleton`, `module`, `harness`, `ci`, `verify` | `skeleton:python` |
| `title` | string | yes | What the progress bar shows | `Python skeleton` |
| `order` | integer | yes | Position in the run, from 1 | `2` |
| `state` | `pending`, `running`, `done`, `failed`, `skipped` | yes | See Lifecycle | `done` |
| `files` | list of paths | yes | Relative to the folder, or to the scope's folder for a global file | `pyproject.toml` |
| `started-at` | timestamp | no | UTC, set at `running` | `2026-12-03T10:00:00Z` |
| `ended-at` | timestamp | no | UTC, set at `done`, `failed` or `skipped` | `2026-12-03T10:00:02Z` |
| `reason` | string | no | The cause of `failed` or `skipped`; no secret | `adapter not available yet` |

The state also holds `config-hash`, the hash of `harness.yaml` at the confirmation, and the engine version (Proposed).

## 🧬 Relations

- Built from [E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md): one `skeleton` step per language, one `module` step per module that is on, one `harness` step per AI coding tool, and one `ci` step.
- Its `files` appear in the manifest once the step is `done` ([E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)).

## ♻️ Lifecycle

`pending` becomes `running` when the step starts. `running` becomes `done` once every file is written and in the manifest, `failed` on an error, and `skipped` when the step does not apply (the folder is already a Git repository, or an adapter is not built). A `running` or `failed` step is treated as `pending` by the next run. When the last step is `done`, the whole state is removed.

## 📍 Where it is stored

`.hscaffold/setup.json` in the project folder, until the setup ends (Proposed). It is not a managed file and not in the manifest, and it is removed at the end, so two setups leave identical folders.

## 🛂 Format and validation

- JSON, UTF-8, written to a temporary name and renamed after each change.
- Validated on read by the engine. A file that does not parse, or whose `config-hash` differs from `harness.yaml`, is reported with its path and refused ([UC-F1-09](../../../02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md)).
- It holds no credential ([BR-F1-06](../../../02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)).

## 🔗 Used by

[UC-F1-06](../../../02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md) (created), [UC-F1-07](../../../02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md) (updated and removed), [UC-F1-09](../../../02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md) (read), [UC-F1-01](../../../02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md) (read to find an interrupted setup).

## ❓ Open questions

None.

---

⬅️ [E-F1-01 Harness configuration (`harness.yaml`)](e-f1-01-harness-configuration-harness-yaml.md) · ⬆️ [Up](README.md)
