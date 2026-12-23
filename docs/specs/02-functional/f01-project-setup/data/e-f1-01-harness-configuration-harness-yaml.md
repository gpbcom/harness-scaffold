🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🧰 [F1 Project setup](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F1-01 Harness configuration (`harness.yaml`)

# 🗃️ E-F1-01 Harness configuration (`harness.yaml`)

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

The project's configuration: every answer of the wizard, in the one file that replays the setup ([D12](../../../06-decisions/product/d12-wizard-and-configuration-file.md)). Every other command of the tool (`upgrade`, `doctor`, `adopt`, the modules) reads it, and its model is the one of [I-T01-02](../../../03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md) and [REQ-T01-02](../../../03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md). The keys below are Proposed except where a roadmap page already names them.

## 🏷️ Fields

Any key may be written by the requirements interview of [UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md), which may come before `init`, for the technical answers that set up the harness ([UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md)); the wizard then shows it as "from the interview" and does not ask it again ([BR-F11-07](../../../02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md)). The keys below are those of the setup.

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `project.name` | string | yes | 1 to 100 characters, stripped, not empty | `acme-api` |
| `project.description` | string | no | One line, at most 200 characters | `Billing API for Acme` |
| `languages` | list of pack ids | yes | Each id is in the registry; may be empty; no duplicates; an entry is a pack id, which takes the pack's default toolchain, or `{id, toolchain}` with a toolchain the pack declares ([REQ-T02-05](../../../03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md), [D39](../../../06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md)) | `[python, {id: typescript, toolchain: npm}]` |
| `git.host` | `github`, `gitlab`, `bitbucket`, `plain` | yes | Registered Git host adapter | `github` |
| `git.main-branch` | string | no | A valid branch name; default `main` | `main` |
| `git.development-branch` | string | no | A valid branch name different from the main one; default `develop` | `develop` |
| `project-management.tool` | `github-projects`, `jira`, `gitlab`, `none` | yes | Registered adapter, or `none` | `github-projects` |
| `project-management.site` | string | no | A URL; only for a tool that needs one | `https://acme.atlassian.net` |
| `project-management.project` | string | no | The tool's own project name or key; never a secret | `PRJ` |
| `ai-tools` | list of `{id, scope}` | yes | `id` in `claude-code`, `codex`, `gemini`, `cursor`; `scope` in `project`, `global`, supported by the adapter; no duplicate id | `[{id: claude-code, scope: project}]` |
| `modules.tickets`, `modules.specs`, `modules.board`, `modules.rules`, `modules.qa` | boolean | no | Defaults `true`, `true`, `true`, `true`, `false`; dependencies checked ([UC-F1-05](../../../02-functional/f01-project-setup/use-cases/uc-f1-05-choose-the-modules.md)) | `true` |

Other top-level keys (`team`, `gui`, `specs`, `rules`, `tickets`, `orchestrator`, `board`, `release`, `qa`) belong to later capabilities and are validated by their own models. A key of the file that no model knows is refused.

## 🧬 Relations

- Read by every capability: [F2](../../../02-functional/f02-project-adoption/README.md), [F3](../../../02-functional/f03-harness-lifecycle/README.md), [F5](../../../02-functional/f05-tickets/README.md), [F6](../../../02-functional/f06-board-gitflow-and-release/README.md), [F7](../../../02-functional/f07-rules-and-enforcement/README.md).
- Names packs and adapters that the registry holds ([I-T01-03](../../../03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)).
- Produces the steps of [E-F1-02](../../../02-functional/f01-project-setup/data/e-f1-02-setup-step.md) and the files of the manifest ([E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)).

## ♻️ Lifecycle

- **Absent**, then **pre-filled** by the interview if it ran first, then **written** at the confirmation of the summary ([BR-F1-01](../../../02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md)).
- **Valid** while the model accepts it; read by `init --config`, `upgrade` and `doctor`.
- **Changed** by later commands, such as adding a language ([UC-F3-07](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-07-add-or-remove-a-language-an-adapter-or-a-module.md)); never by hand during a setup that is resuming ([UC-F1-09](../../../02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md)).

## 📍 Where it is stored

`harness.yaml` at the root of the project, versioned with the code. It is a project file in every scope. The global scope holds no copy: a global file never decides what a repository contains ([BR-F3-05](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)).

## 🛂 Format and validation

- YAML, UTF-8, with a line ending of the platform's choice on read and `\n` on write ([REQ-T07-05](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md)), written with sorted, stable key order so that two writes give the same bytes (Proposed).
- Validated by the engine's model ([REQ-T01-02](../../../03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md), [Q8](../../../07-questions/q8-pydantic-in-the-engine.md)): an unknown key, a wrong type, a value outside its list and a field that would hold a secret ([BR-F1-06](../../../02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)) are refused.
- An error names the field, the value and the expected values, and says what to do ([REQ-T09-06](../../../03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md)). Exit code 2.

## 🔗 Used by

[UC-F1-01](../../../02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md), [UC-F1-02](../../../02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md), [UC-F1-03](../../../02-functional/f01-project-setup/use-cases/uc-f1-03-choose-the-git-host-and-the-project-management-tool.md), [UC-F1-04](../../../02-functional/f01-project-setup/use-cases/uc-f1-04-choose-the-ai-coding-tools-and-their-scope.md), [UC-F1-05](../../../02-functional/f01-project-setup/use-cases/uc-f1-05-choose-the-modules.md), [UC-F1-06](../../../02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md), [UC-F1-07](../../../02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md), [UC-F1-08](../../../02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md), [UC-F1-09](../../../02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md).

## ❓ Open questions

[Q7](../../../07-questions/q7-several-language-packs-in-one-project.md) (several packs in `languages`).

---

⬆️ [Up](README.md) · ➡️ [E-F1-02 Setup step](e-f1-02-setup-step.md)
