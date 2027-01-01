🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › ⚙️ [T1 Engine core](../README.md) › 🔌 [Interfaces](README.md) › 🔌 I-T01-02 `harness.yaml` schema

# 🔌 I-T01-02 `harness.yaml` schema

**Status:** ✅ specified

**Built:** ⬜ not yet: `project.config-version`, `specs.wording`.

## 🧭 Purpose

The schema of `harness.yaml`: the one file that holds every answer of the wizard and the settings of every module ([E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md), [D12](../../../06-decisions/product/d12-wizard-and-configuration-file.md)). The engine's `config` package implements it and every command reads it. A pack, an adapter or a module adds a section only through a model the engine registers, so that the file stays validated as a whole.

## 🕹️ Operations

| Operation | Inputs | Output | Errors |
| --- | --- | --- | --- |
| `load(path)` | The path of `harness.yaml` | The validated configuration, one model per top-level key | File missing or not parseable, unknown key, wrong type, value outside its list, a secret: the file, field, value, expected and action named |
| `validate(data)` | A dictionary, as the wizard builds it | The same models, or the list of every fault at once | As `load` |
| `dump(config)` | The models | The text of the file, keys in the model's order, UTF-8, `\n` line ends | A field that would hold a credential is refused |
| `section(name)` | A top-level key | The model of that section | A key no model is registered for |
| `register_section(name, model)` | A top-level key and its model, from a module or a pack | The section is validated like the others | A name already taken, or outside the list of top-level keys |
| `check_registry(config)` | The configuration and the registry | Every name the file uses (`languages`, `git.host`, `project-management.tool`, `ai-tools`) is installed, and every toolchain a `languages` entry names is one its pack declares ([D39](../../../06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md)) | The name, and the installed names of that kind ([I-T01-03](../../../03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)) |

A load or a validation never writes anything. `dump` is the only writer, and it is called by the commands that own the file ([F1](../../../02-functional/f01-project-setup/README.md), [F3](../../../02-functional/f03-harness-lifecycle/README.md)).

## 🏷️ Data exchanged

| Top-level key | Holds | Defined by |
| --- | --- | --- |
| `project` | `name`, `description`; `config-version` (Proposed) | [E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md) |
| `languages` | The list of languages: each entry a pack id, which takes the pack's default toolchain, or `{id, toolchain}` with a toolchain the pack declares ([D39](../../../06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md)) | [E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md), [T2](../../../03-technical/t02-language-packs/README.md) |
| `git` | `host`, `main-branch`, `development-branch`, `branch-prefixes`, `keep-branches`, `automerge-label`, `pull-request` | [E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md), [UC-F6-04](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md), [T3](../../../03-technical/t03-git-host-adapters/README.md) |
| `project-management` | `tool`, `site`, `project`, `columns` | [E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md), [REQ-T04-05](../../../03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md), [T4](../../../03-technical/t04-project-management-adapters/README.md) |
| `ai-tools` | A list of `{id, scope}` | [E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md), [T5](../../../03-technical/t05-ai-coding-tool-adapters/README.md) |
| `modules` | `tickets`, `specs`, `board`, `rules`, `qa`, each true or false | [E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md) |
| `team` | The people, their accounts and their approval roles, such as `approvers` | [F9](../../../02-functional/f09-team-collaboration/README.md) |
| `gui` | The settings of mock-ups and screenshots, among them `gui.capture.driver`, the capture driver (Proposed, default `playwright`) | [F10](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md), [REQ-T12-08](../../t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) |
| `specs`, `rules`, `tickets` | The settings of the modules of the same name, among them `specs.change-format` (the delta format of changes, in place by default) and `specs.wording` (the vague words the wording check looks for), and `rules.packs` (the rule packs and the rules turned off with their reason) | [F4](../../../02-functional/f04-specifications/README.md), [F7](../../../02-functional/f07-rules-and-enforcement/README.md), [F5](../../../02-functional/f05-tickets/README.md) |
| `orchestrator` | The limits of agent runs: concurrency, CPU and memory; `ci-roles`, each agent role's tools in CI (Proposed, [REQ-T13-05](../../t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md)); `workflow`, the workflow pack and its version, such as `default@1.0.0`, and `routing`, the AI coding tool of each agent kind (both Proposed, [REQ-T06-14](../../../03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), [REQ-T06-16](../../../03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md)); `notify`, the notification sinks (Proposed, [REQ-T06-25](../../../03-technical/t06-orchestrator/requirements/req-t06-25-the-notification-sink.md)); `throttle` (`max-running`, `max-starts-per-minute`, `start-window-s`, `max-hold-s`, `wait-limit-s`), `stall-after-s` and `hand-back-wait-s` (Proposed, [REQ-T06-28](../../../03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md), [REQ-T06-29](../../../03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md), [REQ-T06-31](../../../03-technical/t06-orchestrator/requirements/req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md)) | [T6](../../../03-technical/t06-orchestrator/README.md) |
| `board` | `close-done`, `backup-dir`, `cache-file`, `ids-file`, `issue-labels`, `issue-forms`, `approval-label`; `watch`: `review-bots`, `max-comments`, `max-files`, `max-lines` (Proposed, [E-F6-04](../../../02-functional/f06-board-gitflow-and-release/data/e-f6-04-pull-request-watch.md)); `calibration-min-tickets` (Proposed, [REQ-T04-12](../../../03-technical/t04-project-management-adapters/requirements/req-t04-12-the-roadmap-s-parallel-plan-calibrated-from-the-time-measured.md)) | [F6](../../../02-functional/f06-board-gitflow-and-release/README.md) |
| `release` | `notes-dir`, `groups`, `first-version`; `definitions-file`, `artefacts`, `artefacts-dir` (Proposed, [E-F6-05](../../../02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md), [BR-F6-11](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md)) | [F6](../../../02-functional/f06-board-gitflow-and-release/README.md) |
| `qa` | The settings of the QA persona fleet, among them `build-environment`, the command that starts the test environment of a commit (Proposed, [UC-F6-09](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-09-fix-a-pull-request-s-simple-comments.md)) | [F8](../../../02-functional/f08-qa-persona-fleet/README.md) |
| `packs` | The sources and the pins of the packs installed from a Git repository or the registry: kind, name, source, version, and `packs.index`, the pack indexes names are resolved through (Proposed, [REQ-T01-11](../requirements/req-t01-11-the-pack-index-and-pack-licences.md)) | [REQ-T01-07](../../../03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md), [E-F3-04](../../../02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md) |
| `catalogues` | The pinned version of the model catalogue of each provider, such as `anthropic: 2026.12` | [REQ-T05-10](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md) |
| `telemetry` | Whether telemetry is on, off by default | [REQ-T01-08](../../../03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md) |
| `extends` | The company configuration the project extends, a Git URL at an exact version (Proposed) | [REQ-T01-13](../requirements/req-t01-13-a-company-level-by-source.md) |

These are the only top-level keys. The sub-keys marked in a functional page as Proposed stay Proposed. Every key added for V2 (`orchestrator.workflow`, `orchestrator.routing`, `catalogues`, `packs`, `telemetry`, `specs.change-format`, `specs.wording`, `rules.packs`, and the `commands` of a generic language pack, [REQ-T02-06](../../../03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md)) is optional, and a file without it behaves as today ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)). A key ending `-key` names an entry of the keyring and never holds a secret ([BR-F1-06](../../../02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)).

## 🚨 Errors

A refusal is `SEInvalidHarnessConfigException` or a subclass for one field (following the `SE` rules of the engine's coding rules). A command that loads the file turns it into the message of [REQ-T01-02](../../../03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md) and exits 2. Several faults are reported together by `validate` so that the person fixes them in one pass. A failure to read the file (permissions, a folder instead of a file) is exit 1 and names the path.

## 🪛 Implementations

One implementation, in `src/hscaffold/core/config/`, one class per model ([REQ-T01-06](../../../03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md)). The first release has no alternative schema. A module adds its section with `register_section` from its own package, so the schema grows in P1 to P4 without a change to the others ([P0](../../../00-vision/roadmap/phases/01-p0-foundations.md)).

## 🔖 Versioning

The file carries `project.config-version` (Proposed). The engine reads the current version and the one before it. A change that renames or removes a key raises the version, and `hscaffold upgrade` migrates the file with a preview and a backup before it writes ([F3](../../../02-functional/f03-harness-lifecycle/README.md)). A key added with a default is not a new version. A third-party pack or adapter reads its own section only.

## <a id="tests"></a>🧪 Tests

`tests/core/config/` loads a file with none of the keys added for V2 and checks that it is valid and gives today's defaults, and holds the six tests of every model of the coding rules (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`) and a test that a file with each secret-looking field is refused. All run on the three systems.

## ❓ Open questions

[Q7](../../../07-questions/q7-several-language-packs-in-one-project.md) (several packs in `languages`).

---

⬅️ [I-T01-01 Command line](i-t01-01-command-line.md) · ⬆️ [Up](README.md) · ➡️ [I-T01-03 Registry of packs and adapters](i-t01-03-registry-of-packs-and-adapters.md)
