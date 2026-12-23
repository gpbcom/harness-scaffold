**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [🖥️ S-F1-01 Welcome and machine check](../../specs/02-functional/f01-project-setup/screens/s-f1-01-welcome-and-machine-check.md#mock-up)
- [📝 UC-F1-01 Start the setup wizard](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md#main-flow)
- [📝 UC-F1-02 Choose the languages](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md#main-flow)
- [📜 D39](../../specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md#choice)
- [🖥️ S-F1-02 Wizard step](../../specs/02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md#prompts-and-fields)
- [📏 BR-F11-07](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md#statement)
- [📏 BR-F1-04](../../specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md#statement)
- [📝 UC-F1-01 Start the setup wizard](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md)
- [📝 UC-F1-02 Choose the languages](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md)
- [📝 UC-F1-03 Choose the Git host and the project-management tool](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-03-choose-the-git-host-and-the-project-management-tool.md)
- [📝 UC-F1-04 Choose the AI coding tools and their scope](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-04-choose-the-ai-coding-tools-and-their-scope.md)
- [📝 UC-F1-05 Choose the modules](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-05-choose-the-modules.md)
- [📏 BR-F1-04 `init` refuses a folder that holds a project](../../specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md)
- [📏 BR-F11-07 A technical answer already given is not asked again by the setup wizard](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md)
- [📏 BR-F1-01 Nothing is written before the summary is confirmed](../../specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md)
- [📏 BR-F1-02 Every answer is saved in `harness.yaml`](../../specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md)
- [📏 BR-F1-06 No credential is ever written to `harness.yaml`](../../specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)
- [🗃️ E-F1-01 Harness configuration (`harness.yaml`)](../../specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md)
- [📌 REQ-T02-05 Variants of a pack for other tools](../../specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md)
- [📌 REQ-T01-05 Packs and adapters found through a registry, third-party ones included](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
- [📌 REQ-T09-02 Non-interactive mode asks nothing](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)
- [📜 D12 Wizard and configuration file, equal paths](../../specs/06-decisions/product/d12-wizard-and-configuration-file.md)
- [📜 D39 The toolchain of each language pack is chosen in the wizard](../../specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md)
- [🔌 I-T01-03 Registry of packs and adapters](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#operations)
- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md#operations)
- [🔌 I-T01-02 `harness.yaml` schema](../../specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md)
- [Performance](../../specs/05-non-functional/performance.md#measure)
- [Accessibility](../../specs/05-non-functional/accessibility.md#measure)
- [🧹 Maintainability](../../specs/05-non-functional/maintainability.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T2.05 plan: the `hscaffold init` wizard up to the end of the modules step. It covers the welcome screen with the machine check and the folder check (S-F1-01, BR-F1-04), then the five steps: project, languages with one toolchain question per pack that declares several (D39), Git host and project management, AI coding tools with their scope, and modules (S-F1-02, UC-F1-01 to UC-F1-05). Answers the interview already wrote to `harness.yaml` are reused instead of asked again (BR-F11-07). No terminal means exit 2 (REQ-T09-02), and no file is written (BR-F1-01).

The plan has 22 tasks:
- **Wave 1 (9 test-writer tasks):** setup models; `HarnessConfigFile.read_data`; `ExitCode.CANCELLED`; folder, machine, welcome and token checks; interview reader and step base; language step and toolchain question; project, Git host and project-management steps; AI tools and modules steps; wizard and init command.
- **Implementer tasks:**
  - `models/setup` (CheckResult, LanguageChoice, WizardAnswers)
  - the `config` method
  - the exit code
  - the checks and the setup errors
  - the interview reader and the `WizardStep` base
  - the language step
  - the three single-choice steps
  - the AI tools and modules steps
  - `SetupWizard`
  - `InitCommand`, in a new `commands/init/` sub-folder because `commands/` already holds 5 of its 5 files, registered in `hscaffold.py`
- **Doc-writer tasks:** the READMEs of `modules/setup`, `commands`, `config` and `exceptions`, with their graphs.

Each test-writer task and its implementer task carry the same full interface. The engine holds no pack name: the steps list what the registry and `describe()` give. Two prerequisites matter here: T2.02 and T2.03 must be merged for the end-to-end wizard tests, which use the real Python and TypeScript packs.

## 🧐 Assumptions

- TICKET.md was absent (set aside after D39 replaced D22) and was written again from the roadmap row and the specifications. PROGRESS.md and tests-evidences/ already existed and were kept unchanged, so its specs block may need `ticket_refs.py sync`.
- check_ticket.py was not run, because no shell was available in this session. Links and anchors were taken from the page headings and from T2.01's TICKET.md.
- The roadmap row cites UC-F1-01 to UC-F1-05, S-F1-01, S-F1-02, BR-F1-04, BR-F11-07 and D39. BR-F1-01, BR-F1-02, BR-F1-06, E-F1-01, REQ-T01-05, REQ-T02-05, REQ-T09-02 and D12 come from those pages. The criteria keep to the part of each that applies before the summary exists.
- The Git host and project-management steps save the choice only, because their adapters come in P4. A choice whose adapter or module is not built is shown as '(not available yet)' and cannot be selected.
- T2.01 to T2.04, T2.10 and T2.11 are not on origin/develop, so the registry and pack call names are read from I-T01-03 and I-T02-01 and checked at planning.
- The items marked Proposed in UC-F1-01, UC-F1-02 and S-F1-02 (the 'from the interview' mark, tool warnings, exit codes, no language after confirming 'no skeleton') are taken as written and left for the reviewer to check.
- The keys skipped for the interview are those named in the F1 pages (project.name, project.description, languages, git.host, project-management.tool, ai-tools, modules). The catalogue of T2.10 gives any others.
- Passing on Windows, macOS and Linux is judged by CI, not by this ticket.
- T2.02 and T2.03 are prerequisites but not yet committed, so their pack classes are unknown. The wizard reaches packs only through the registry (`names`, `get`) and the `LanguagePack` interface of T2.01. The end-to-end wizard tests (K09) use the real registry, so they need the Python and TypeScript packs of T2.02 and T2.03 installed when this ticket runs; the step tests use fake packs.
- I-T02-01 gives a toolchain's name but no list of its tools. The tools shown beside a toolchain are therefore the distinct first arguments of `pack.commands(toolchain)`, in order: the programs it runs. This shows less than the Proposed mock-up "uv, ruff, mypy, pytest" when a package manager runs the other tools.
- `HarnessConfig.languages` stays `List[str]`. T2.05 holds the D39 entry `{id, toolchain}` in memory, in the new model `LanguageChoice` of `models/setup/`, and T2.06 writes it to `harness.yaml`. `toolchain` is None for the pack's default, its first declared toolchain.
- The models domain `src/hscaffold/models/setup/` is added beyond the two folders TICKET.md names, because D37 puts every Pydantic model under `models/`. Its README folder is `models/`, a container, so it gets no README task.
- The interview may write a partial `harness.yaml`, which `HarnessConfigFile.load` would refuse. So `HarnessConfigFile` gains `read_data(path)`, a read without validation (in `src/hscaffold/config/`, held by no open ticket), and each key is validated with its own section model. Every key of `WizardAnswers.INTERVIEW_KEYS` present in the file is taken as written by the interview; other keys are left alone.
- TICKET.md says a choice whose adapter is not built cannot be selected, but UC-F1-03 and the phase's risks say the Git host and project-management choices are saved while their adapters wait for P4. The Git hosts and project-management tools offered are therefore the values of the P0 enums `GitHost` and `ProjectManagementTool`, each marked "(adapter arrives in a later release)" when the registry holds no adapter, and still selectable. "(not available yet)", not selectable and held false, applies to the modules (UC-F1-05 1a).
- No module's phase is built in P2, so `ModuleStep.BUILT_MODULES` is empty: every module is shown "(not available yet)" and held false. The step takes `built_modules` so that the defaults (tickets, specs, board, rules on, QA off) and the dependencies are tested and work once a module is built.
- The default languages choice is the first pack the registry lists. Its names are sorted, so this is Python as S-F1-02 says, with no pack name written in the engine. The default Git host is the first `GitHost` member (GitHub). The project-management default follows the host, as UC-F1-03 step 4 (Proposed) states.
- A value that "is a token" (BR-F1-06, acceptance criterion 8) is one that starts with a known token prefix (`ghp_`, `gho_`, `ghu_`, `ghs_`, `ghr_`, `github_pat_`, `glpat-`, `xoxb-`, `xoxp-`, `ATATT`), or is one word of at least 32 characters, made of letters, digits, `_` and `-`, holding both letters and digits. The specifications give no detection rule.
- Until the summary of T2.06 exists, `hscaffold init` ends after the modules step with exit code 0, the answers held in memory and no file written (BR-F1-01).
- `--config` is T2.08's, so T2.05's `init` has no such option. With no terminal it still exits with code 2 and the message "No terminal found. Give `--config harness.yaml`." (S-F1-01).
- The interrupted-setup detection of UC-F1-01 step 5 and BR-F1-04's "unfinished setup state" row are T2.09's, and the folders each pack owns (UC-F1-02 step 5) are T2.04's. T2.05 refuses any file outside `.git`, `.DS_Store`, `Thumbs.db`, `INTERVIEW.md` and `harness.yaml`, as BR-F1-04's conservative rule says.
- The exit code 130 for Ctrl+C (UC-F1-01, Proposed) needs a new member, `ExitCode.CANCELLED = 130`, in `src/hscaffold/exceptions/enums.py`.
- `src/hscaffold/commands/` holds 5 of its 5 Python files. `InitCommand` goes in the sub-folder `commands/init/init.py` and the existing command files are not moved. `InitCommand` subclasses `LifecycleCommand` because it shares `register` and `callback` with the other commands.
- The Git host step and the project-management step both carry the number 3, since S-F1-02 counts 5 steps, Languages being 2 and AI coding tools 4.
- Sub-folder names avoid the sibling-folder rule: the project-management step is in `management_tools/`, not `project_managements/` beside `projects/`, and the wizard base class `WizardStep` is in `steps/`, not `wizard_steps/` beside `wizards/`.
- No relayed user request reached this planner. The plan follows TICKET.md and the planner facts only, and changes no file.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09) | 8 of 9 |
| 2 | [K10](#k10), [K11](#k11), [K12](#k12) | 3 of 3 |
| 3 | [K13](#k13), [K22](#k22) | 2 of 2 |
| 4 | [K14](#k14) | 1 of 1 |
| 5 | [K15](#k15), [K16](#k16), [K17](#k17) | 3 of 3 |
| 6 | [K18](#k18) | 1 of 1 |
| 7 | [K19](#k19), [K20](#k20) | 2 of 2 |
| 8 | [K21](#k21) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the setup models: CheckResult, CheckStatus, LanguageChoice, WizardAnswers | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K02](#k02) Tests of HarnessConfigFile.read_data, the partial read of harness.yaml | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K03](#k03) Tests of ExitCode.CANCELLED (130) | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K04](#k04) Tests of the setup errors, the folder check, the machine check, the welcome screen and the token check | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K05](#k05) Tests of the interview answers reader and of the WizardStep base | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K06](#k06) Tests of the languages step and the toolchain question, with fake packs and a third-party pack | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K07](#k07) Tests of the project, Git host and project-management steps | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K08](#k08) Tests of the AI coding tools step and the modules step | 🧪 test-writer | none | [K17](#k17) |
| 1 | [K09](#k09) Tests of the setup wizard flow and of the hscaffold init command | 🧪 test-writer | none | [K18](#k18), [K19](#k19) |
| 2 | [K10](#k10) Setup models: CheckResult, CheckStatus, LanguageChoice, WizardAnswers | 🐍 implementer | [K01](#k01) | [K13](#k13), [K14](#k14) |
| 2 | [K11](#k11) HarnessConfigFile.read_data: read harness.yaml without validating it | 🐍 implementer | [K02](#k02) | [K22](#k22), [K14](#k14) |
| 2 | [K12](#k12) ExitCode.CANCELLED = 130 | 🐍 implementer | [K03](#k03) | [K22](#k22), [K18](#k18) |
| 3 | [K13](#k13) Setup errors, folder check, machine check, welcome screen and token check | 🐍 implementer | [K04](#k04), [K10](#k10) | [K14](#k14), [K16](#k16), [K18](#k18) |
| 3 | [K22](#k22) READMEs of src/hscaffold/config and src/hscaffold/exceptions with their graphs | 📝 doc-writer | [K11](#k11), [K12](#k12) | none |
| 4 | [K14](#k14) Interview answers reader and the WizardStep base | 🐍 implementer | [K05](#k05), [K10](#k10), [K11](#k11), [K13](#k13) | [K15](#k15), [K16](#k16), [K17](#k17), [K18](#k18) |
| 5 | [K15](#k15) Languages step and toolchain question | 🐍 implementer | [K06](#k06), [K14](#k14) | [K18](#k18) |
| 5 | [K16](#k16) Project, Git host and project-management steps | 🐍 implementer | [K07](#k07), [K13](#k13), [K14](#k14) | [K18](#k18) |
| 5 | [K17](#k17) AI coding tools step and modules step | 🐍 implementer | [K08](#k08), [K14](#k14) | [K18](#k18) |
| 6 | [K18](#k18) SetupWizard: the init flow from the welcome screen to the modules step | 🐍 implementer | [K09](#k09), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17) | [K19](#k19), [K20](#k20) |
| 7 | [K19](#k19) InitCommand in commands/init/ and its registration in hscaffold | 🐍 implementer | [K09](#k09), [K18](#k18) | [K21](#k21) |
| 7 | [K20](#k20) README of src/hscaffold/modules/setup with its graph | 📝 doc-writer | [K18](#k18) | none |
| 8 | [K21](#k21) README of src/hscaffold/commands with its graph | 📝 doc-writer | [K19](#k19) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the setup models: CheckResult, CheckStatus, LanguageChoice, WizardAnswers"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of HarnessConfigFile.read_data, the partial read of harness.yaml"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of ExitCode.CANCELLED (130)"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the setup errors, the folder check, the machine check, the welcome screen and the token check"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the interview answers reader and of the WizardStep base"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the languages step and the toolchain question, with fake packs and a third-party pack"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the project, Git host and project-management steps"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of the AI coding tools step and the modules step"]:::test_writer
    K09["K09 · 🧪 test-writer<br/>Tests of the setup wizard flow and of the hscaffold init command"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K10["K10 · 🐍 implementer<br/>Setup models: CheckResult, CheckStatus, LanguageChoice, WizardAnswers"]:::implementer
    K11["K11 · 🐍 implementer<br/>HarnessConfigFile.read_data: read harness.yaml without validating it"]:::implementer
    K12["K12 · 🐍 implementer<br/>ExitCode.CANCELLED = 130"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K13["K13 · 🐍 implementer<br/>Setup errors, folder check, machine check, welcome screen and token check"]:::implementer
    K22["K22 · 📝 doc-writer<br/>READMEs of src/hscaffold/config and src/hscaffold/exceptions with their graphs"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K14["K14 · 🐍 implementer<br/>Interview answers reader and the WizardStep base"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K15["K15 · 🐍 implementer<br/>Languages step and toolchain question"]:::implementer
    K16["K16 · 🐍 implementer<br/>Project, Git host and project-management steps"]:::implementer
    K17["K17 · 🐍 implementer<br/>AI coding tools step and modules step"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K18["K18 · 🐍 implementer<br/>SetupWizard: the init flow from the welcome screen to the modules step"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K19["K19 · 🐍 implementer<br/>InitCommand in commands/init/ and its registration in hscaffold"]:::implementer
    K20["K20 · 📝 doc-writer<br/>README of src/hscaffold/modules/setup with its graph"]:::doc_writer
  end
  subgraph W8["Wave 8"]
    direction TB
    K21["K21 · 📝 doc-writer<br/>README of src/hscaffold/commands with its graph"]:::doc_writer
  end
  K01 --> K10
  K02 --> K11
  K03 --> K12
  K04 --> K13
  K10 --> K13
  K11 --> K22
  K12 --> K22
  K05 --> K14
  K10 --> K14
  K11 --> K14
  K13 --> K14
  K06 --> K15
  K14 --> K15
  K07 --> K16
  K13 --> K16
  K14 --> K16
  K08 --> K17
  K14 --> K17
  K09 --> K18
  K12 --> K18
  K13 --> K18
  K14 --> K18
  K15 --> K18
  K16 --> K18
  K17 --> K18
  K09 --> K19
  K18 --> K19
  K18 --> K20
  K19 --> K21
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the setup models: CheckResult, CheckStatus, LanguageChoice, WizardAnswers

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/models/setup/check_results/test_check_result.py`
- `tests/models/setup/check_results/test_enums.py`
- `tests/models/setup/language_choices/test_language_choice.py`
- `tests/models/setup/wizard_answers/test_wizard_answers.py`

**Done when:** `uv run pytest --collect-only -q tests/models/setup` collects every test; the only collection errors allowed are imports of the `hscaffold.models.setup` modules pinned below, which are not written yet.

**Brief:**

Write the tests of the new Pydantic models of `hscaffold.models.setup`, the in-memory holders of the wizard's answers and of the machine check, before the code exists. Pin them on the interface below exactly.

Applies: [UC-F1-02](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md) (an entry is the pack id, or `{id, toolchain}` when the toolchain is not the default), [D39](docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md), [E-F1-01](docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md) (the keys), [BR-F11-07](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md) (`from_interview`), [S-F1-01](docs/specs/02-functional/f01-project-setup/screens/s-f1-01-welcome-and-machine-check.md) (a check result is a word: ok, warn, fail), [Repository layout](docs/specs/03-technical/repository-layout.md#rules-of-the-layout).

Rules (AGENT.md, Tests): each model gets a `Test<Model>` class with the six tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`, plus a good-value and a bad-value case for every field (`pytest.mark.parametrize`). Assert the specific exception (`pytest.raises(SELanguageChoiceInvalidToolchain)`), imported from the `exceptions` package. `test_enums.py` holds one `TestEnums` class for `CheckStatus`: values, `@unique`, kebab-case. Add `LanguageChoice` cases for `model_validate("python")`, the `entry()` of a default and of a non-default toolchain, and a non-string, non-mapping entry refused. Add `WizardAnswers` cases for duplicate language ids, duplicate AI tool ids, and a `from_interview` key outside `INTERVIEW_KEYS`, each refused. No `__init__.py`, no `unittest.mock`.

Interface (the tests and the code meet on it): Package hscaffold.models.setup (new). Its models import only hscaffold.models and hscaffold.exceptions, never log, are Pydantic, and have no @classmethod. Every exception takes (cause: str, action: str) from SEException, and SEInvalidModelException has EXIT_CODE = ExitCode.USAGE.

hscaffold.models.setup.check_results.enums:
  @unique class CheckStatus(StrEnum): FAIL = "fail"; OK = "ok"; WARN = "warn"

hscaffold.models.setup.check_results.check_result:
  class CheckResult(BaseModel), model_config = ConfigDict(extra="forbid", frozen=True)
    name: str              required, stripped, non-empty, else SECheckResultInvalidName
    status: CheckStatus    required, a CheckStatus or its value, else SECheckResultInvalidStatus
    detail: str = ""       a string, stripped, may be empty; None becomes ""; else SECheckResultInvalidDetail
    required: bool = True  a bool only (an int is refused); None becomes True; else SECheckResultInvalidRequired
hscaffold.models.setup.check_results.exceptions re-exports, in a sorted __all__, from check_result_exceptions.py: SEInvalidCheckResultException(SEInvalidModelException), and SECheckResultInvalidDetail, SECheckResultInvalidName, SECheckResultInvalidRequired and SECheckResultInvalidStatus, each a subclass of SEInvalidCheckResultException.

hscaffold.models.setup.language_choices.language_choice:
  class LanguageChoice(BaseModel), model_config = ConfigDict(extra="forbid", frozen=True)
    id: str                          required, stripped, non-empty, else SELanguageChoiceInvalidId
    toolchain: Optional[str] = None  None means the pack's default (its first declared toolchain); else a stripped, non-empty string, else SELanguageChoiceInvalidToolchain
    @model_validator(mode="before") validate_entry: a str value becomes {"id": value}; a mapping passes; anything else raises SELanguageChoiceInvalidEntry
    def entry(self) -> Union[str, Dict[str, str]]: the harness.yaml entry, the id when toolchain is None, else {"id": id, "toolchain": toolchain}
  So LanguageChoice.model_validate("python") == LanguageChoice(id="python"), and LanguageChoice(id="typescript", toolchain="npm").entry() == {"id": "typescript", "toolchain": "npm"}.
hscaffold.models.setup.language_choices.exceptions re-exports, in a sorted __all__, from language_choice_exceptions.py: SEInvalidLanguageChoiceException(SEInvalidModelException), and SELanguageChoiceInvalidEntry, SELanguageChoiceInvalidId and SELanguageChoiceInvalidToolchain, each a subclass of it.

hscaffold.models.setup.wizard_answers.wizard_answers:
  class WizardAnswers(BaseModel), model_config = ConfigDict(extra="forbid", frozen=True)
    INTERVIEW_KEYS: ClassVar[Tuple[str, ...]] = ("project", "languages", "git", "project-management", "ai-tools", "modules")
    project: Optional[ProjectConfig] = None
    languages: List[LanguageChoice] = []      None becomes []; the ids must be distinct, else SEWizardAnswersInvalidLanguages
    git: Optional[GitConfig] = None
    project_management: Optional[ProjectManagementConfig] = None
    ai_tools: List[AiToolConfig] = []         None becomes []; the ids must be distinct, else SEWizardAnswersInvalidAiTools
    modules: Optional[ModulesConfig] = None
    from_interview: List[str] = []            None becomes []; distinct values, each in INTERVIEW_KEYS, else SEWizardAnswersInvalidFromInterview
  The imports: ProjectConfig from hscaffold.models.config.project.project_config, GitConfig from hscaffold.models.config.git.git_config, ProjectManagementConfig from hscaffold.models.config.project_management.project_management_config, AiToolConfig from hscaffold.models.config.ai_tools.ai_tool_config, ModulesConfig from hscaffold.models.config.modules.modules_config, LanguageChoice from hscaffold.models.setup.language_choices.language_choice.
hscaffold.models.setup.wizard_answers.exceptions re-exports, in a sorted __all__, from wizard_answers_exceptions.py: SEInvalidWizardAnswersException(SEInvalidModelException), and SEWizardAnswersInvalidAiTools, SEWizardAnswersInvalidFromInterview and SEWizardAnswersInvalidLanguages, each a subclass of it.

### <a id="k02"></a>K02: Tests of HarnessConfigFile.read_data, the partial read of harness.yaml

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/config/test_harness_config_file.py`

**Done when:** `uv run pytest --collect-only -q tests/config/test_harness_config_file.py` collects; the new tests fail only because `read_data` does not exist yet.

**Brief:**

Add tests to the existing `TestHarnessConfigFile` class in `tests/config/test_harness_config_file.py` for the new public method `read_data`. The wizard needs it to read, key by key, a partial `harness.yaml` that the requirements interview wrote before `init` (`load` refuses a file with missing keys).

Applies: [BR-F11-07](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md), [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), [E-F1-01](docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md).

Cases, written in `tmp_path`:
- A file holding only `git: {host: gitlab}` is returned as that mapping, with no `SEInvalidHarnessConfigException`.
- An empty file gives `None`.
- A missing path raises `SEHarnessFileMissing`.
- A folder, or bytes that are not UTF-8, raise `SEHarnessFileUnreadable`.
- Invalid YAML raises `SEHarnessFileUnparsable`.
- The file is not changed.

Import the exceptions from `hscaffold.config.exceptions`. Keep one test class per file, name tests as sentences, and use no mocks.

Interface (the tests and the code meet on it): hscaffold.config.harness_config_file.HarnessConfigFile gains one public sync method, beside load, validate, dump and write, under "Publicly Exposed Methods":
  def read_data(self, path: Path) -> JsonValue
    Reads and parses harness.yaml without validating it against HarnessConfig, so that a partial file (the keys the requirements interview wrote) can be read key by key.
    Returns: the parsed YAML, a dict for a mapping file and None for an empty file. The file is never changed.
    Raises, as load does, from hscaffold.config.exceptions: SEHarnessFileMissing when the path does not exist; SEHarnessFileUnreadable when it is a folder, cannot be read or is not UTF-8; SEHarnessFileUnparsable when the YAML is invalid.
    Logs the path at DEBUG, and never a value of the file.

### <a id="k03"></a>K03: Tests of ExitCode.CANCELLED (130)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/exceptions/test_enums.py`

**Done when:** `uv run pytest --collect-only -q tests/exceptions/test_enums.py` collects; the new case fails only because the member is missing.

**Brief:**

Extend the `TestEnums` class of `tests/exceptions/test_enums.py` so that it requires the new member `ExitCode.CANCELLED == 130`, with the existing members unchanged and the enum still `@unique`. The wizard returns it when the person presses Ctrl+C: "Setup cancelled. Nothing was written." and exit code 130.

Applies: [UC-F1-01](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md#error-flows) (Ctrl+C, exit code 130, Proposed, taken as written as TICKET.md assumes) and [S-F1-01](docs/specs/02-functional/f01-project-setup/screens/s-f1-01-welcome-and-machine-check.md#actions).

Interface (the tests and the code meet on it): hscaffold.exceptions.enums.ExitCode(IntEnum) gains CANCELLED = 130, documented under Attributes: as "The person cancelled the command with Ctrl+C, and nothing was written." FAILURE = 1, SUCCESS = 0 and USAGE = 2 are unchanged, and @unique is kept.

### <a id="k04"></a>K04: Tests of the setup errors, the folder check, the machine check, the welcome screen and the token check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/setup/exceptions/test_setup_errors.py`
- `tests/setup/folders/test_folder_check.py`
- `tests/setup/machines/test_machine_check.py`
- `tests/setup/welcomes/test_welcome_screen.py`
- `tests/setup/tokens/test_token_check.py`

**Done when:** `uv run pytest --collect-only -q tests/setup/exceptions tests/setup/folders tests/setup/machines tests/setup/welcomes tests/setup/tokens` collects; the only errors allowed are imports of the pinned `hscaffold.modules.setup` and `hscaffold.models.setup` modules not written yet.

**Brief:**

Write the tests of the first screen of `hscaffold init` and its checks, pinned on the interface below.

Applies:
- [🖥️ S-F1-01 Welcome and machine check](docs/specs/02-functional/f01-project-setup/screens/s-f1-01-welcome-and-machine-check.md): the mock-up, the states, and the words ok, warn and fail.
- [📝 UC-F1-01](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md#main-flow): the OS, the terminal, git and write access; "Git was not found. Install Git, then run `hscaffold init` again."
- [📏 BR-F1-04](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md#examples): every row of its Examples table but `--config` and the unfinished setup state, which come with T2.08 and T2.09.
- [📏 BR-F1-06](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md): a value that is a token.
- [📏 BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md): the checks write nothing; assert the folder is unchanged.
- [Accessibility](docs/specs/05-non-functional/accessibility.md#measure): a result is a word, and no escape code is printed under NO_COLOR.

How to test:
- Build consoles with the real `TerminalConsole` over `tests.lifecycle.tty.TtyProbe` (import it by its full path), and read `probe.output`.
- Test git missing with `MachineCheck(..., environment={"PATH": ""})`. Test an unwritable folder with `chmod` in `tmp_path`, skipped when running as root or on Windows.
- Test the manifest refusal with a file at `ManifestFile.FOLDER_NAME/ManifestFile.FILE_NAME` (from `hscaffold.managed.manifests.manifest_file`).
- `test_setup_errors.py` checks each class's base and `EXIT_CODE`, and the sorted `__all__` of the package.
- `TokenCheck` takes good and bad values by parametrize: `ghp_...`, `glpat-...`, a 40-character mixed word, `https://acme.atlassian.net`, `ACME` and an empty value.
- One `Test<Subject>` class per file, no `__init__.py`, no mocks.

Interface (the tests and the code meet on it): hscaffold.modules.setup.exceptions is a package whose __init__ re-exports, in a sorted __all__, from setup_errors.py (base class first). Every class takes (cause: str, action: str) from SEException:
  class SESetupError(SEError), EXIT_CODE = ExitCode.FAILURE
  class SESetupFolderAlreadySetUpError(SESetupError), FAILURE: the folder holds the manifest of a finished setup; the action names `hscaffold upgrade`
  class SESetupFolderHoldsProjectError(SESetupError), FAILURE: the cause names the folder and the entry found; the action names `hscaffold adopt`
  class SESetupFolderUnwritableError(SESetupError), FAILURE: names the folder
  class SESetupGitMissingError(SESetupError), FAILURE: cause "Git was not found.", action "Install Git, then run `hscaffold init` again."
  class SESetupInterviewAnswerInvalidError(SESetupError), EXIT_CODE = ExitCode.USAGE
  class SESetupNoAiToolError(SESetupError), FAILURE: no AI coding tool adapter is installed
  class SESetupNoPackError(SESetupError), FAILURE: cause "No pack installed.", action "Install one, then run `hscaffold init` again."
  class SESetupNoTerminalError(SESetupError), EXIT_CODE = ExitCode.USAGE: cause "No terminal found.", action "Give `--config harness.yaml`."
  class SESetupToolchainUnknownError(SESetupError), EXIT_CODE = ExitCode.USAGE: names the pack, the toolchain and every declared toolchain

hscaffold.modules.setup.folders.folder_check:
  class FolderCheck
    IGNORED_NAMES: ClassVar[FrozenSet[str]] = frozenset({".git", ".DS_Store", "Thumbs.db"})
    INTERVIEW_NAMES: ClassVar[FrozenSet[str]] = frozenset({"INTERVIEW.md", "harness.yaml"})
    def __init__(self, logger: Optional[Logger] = None) -> None
    def check(self, folder: Path) -> CheckResult
      Returns CheckResult(name="Folder", status=CheckStatus.OK, detail=&lt;text naming the folder>) for a folder that does not exist, an empty one, or one holding only IGNORED_NAMES and INTERVIEW_NAMES entries.
      Raises SESetupFolderAlreadySetUpError when the manifest (ManifestFile.FOLDER_NAME / ManifestFile.FILE_NAME, from hscaffold.managed.manifests.manifest_file) exists. Raises SESetupFolderHoldsProjectError otherwise, naming the folder and the first other entry, in sorted order (a lone README.md counts).
      Reads only and writes nothing.

hscaffold.modules.setup.machines.machine_check:
  class MachineCheck
    GIT_EXECUTABLE: ClassVar[str] = "git"
    VERSION_TIMEOUT_S: ClassVar[int] = 10
    def __init__(self, folder: Path, probe: ModeProbe, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None
      environment is os.environ when None, and its PATH is where git is looked up.
    def check(self) -> List[CheckResult]
      Returns four results, all required=True, in this order and with these names:
        "Operating system": OK, the system, its release and the machine.
        "Terminal": OK, interactive or not, the width and colour or plain, read from the probe.
        "Git": OK with the version read from `git --version`, or FAIL with detail "not found" when git is not on PATH.
        "Write access": OK naming the folder, or FAIL when the folder (or its nearest existing parent, when it does not exist yet) is not writable.
      Never raises, and writes nothing.
    def require(self, results: Sequence[CheckResult]) -> None
      Raises SESetupGitMissingError when "Git" failed, and SESetupFolderUnwritableError naming the folder when "Write access" failed. Returns when no required result failed.

hscaffold.modules.setup.welcomes.welcome_screen:
  class WelcomeScreen
    TITLE: ClassVar[str] = "Harness-Scaffold project setup"
    START_LINE: ClassVar[str] = "Press Enter to start, Ctrl+C to cancel."
    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None
    def show(self, version: str, results: Sequence[CheckResult]) -> None
      Writes a header with "hscaffold &lt;version>" and TITLE, then the lines "Set up the harness and the skeleton of a new project." and "Nothing is written until you confirm the summary.", then "Machine check" and one line per result: its word (ok, warn or fail), its name and its detail. The line kind is chosen with match/case: OK is LineKind.DONE, WARN is LineKind.WARNING, FAIL is LineKind.FAILED.
    def show_folder(self, result: CheckResult) -> None
      Writes "Folder check" and the result's line.
    def wait(self) -> None
      Writes START_LINE and reads one line through console.read.

hscaffold.modules.setup.tokens.token_check:
  class TokenCheck
    TOKEN_PREFIXES: ClassVar[Tuple[str, ...]] = ("ghp_", "gho_", "ghu_", "ghs_", "ghr_", "github_pat_", "glpat-", "xoxb-", "xoxp-", "ATATT")
    TOKEN_CHARS_MIN: ClassVar[int] = 32
    def __init__(self, logger: Optional[Logger] = None) -> None
    def looks_like_token(self, value: str) -> bool
      True when the stripped value starts with one of TOKEN_PREFIXES, or is one word of at least TOKEN_CHARS_MIN characters, made only of letters, digits, "_" and "-", holding both letters and digits.
      False for an address holding "://", for an empty value, and for a short project key such as "ACME".

The other names used: CheckResult from hscaffold.models.setup.check_results.check_result; CheckStatus from hscaffold.models.setup.check_results.enums; ModeProbe from hscaffold.terminal.modes.mode; TerminalConsole from hscaffold.terminal.consoles.console; LineKind from hscaffold.terminal.themes.enums; ExitCode from hscaffold.exceptions.enums.

### <a id="k05"></a>K05: Tests of the interview answers reader and of the WizardStep base

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/setup/interviews/test_interview_answers.py`
- `tests/setup/steps/test_step.py`
- `tests/setup/steps/fixed_step.py`

**Done when:** `uv run pytest --collect-only -q tests/setup/interviews tests/setup/steps` collects; the only errors allowed are imports of the pinned modules not written yet.

**Brief:**

Write the tests of two pieces: the reader of the answers the requirements interview already wrote to `harness.yaml`, and the base class every wizard step shares (header, the "from the interview" mark with "Keep it? [Y/n]", the done line). Pin them on the interface below.

Applies:
- [📏 BR-F11-07](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md#examples): a key present is not asked, an absent key is asked, and an invalid value exits with code 2 naming the field.
- [📝 UC-F1-01](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md#alternative-flows), alternative flow 6b.
- [🖥️ S-F1-02](docs/specs/02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md#mock-up): "Step n of 5" first, the `[from the interview]` mock-up, and the Done state "Step 2 of 5 Languages: Python".
- [🗃️ E-F1-01](docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md): the keys.
- [📏 BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md): nothing is written.

How to test:
- `fixed_step.py` holds one stand-in class, `FixedStep(WizardStep)`, with NUMBER 2, TITLE "Languages" and KEY "languages". Its `_ask` sets fixed languages and counts its calls, and its `_shown` joins the ids.
- Use the real `TerminalConsole` over `tests.lifecycle.tty.TtyProbe` with scripted answers ("\n" keeps, "n\n" changes).
- For `InterviewAnswers`, write YAML files in `tmp_path`: none; only `git: {host: gitlab}`; `languages: [python, {id: typescript, toolchain: npm}]`; an invalid `git.host`; a non-mapping file; invalid YAML; an unknown top-level key, which is left alone. Assert `from_interview` and the specific `SESetupInterviewAnswerInvalidError` with its exit code 2.
- One class per test file, no mocks.

Interface (the tests and the code meet on it): hscaffold.modules.setup.interviews.interview_answers:
  class InterviewAnswers
    CONFIG_FILE: ClassVar[str] = "harness.yaml"
    def __init__(self, logger: Optional[Logger] = None) -> None
    def read(self, folder: Path) -> WizardAnswers
      Returns WizardAnswers() when the folder holds no harness.yaml.
      Otherwise reads the file with HarnessConfigFile().read_data(path) (hscaffold.config.harness_config_file) and takes each key of WizardAnswers.INTERVIEW_KEYS present at the top level:
        "project": ProjectConfig.model_validate
        "languages": a list of LanguageChoice.model_validate(entry)
        "git": GitConfig.model_validate
        "project-management": ProjectManagementConfig.model_validate
        "ai-tools": a list of AiToolConfig.model_validate(entry)
        "modules": ModulesConfig.model_validate
      Returns WizardAnswers with those fields set, and from_interview = the keys taken, in INTERVIEW_KEYS order. Other top-level keys are left alone, with a DEBUG log.
      Raises SESetupInterviewAnswerInvalidError (EXIT_CODE ExitCode.USAGE), naming the key and keeping the cause with `from error`, when the file cannot be read or parsed (SEHarnessFileError), is not a mapping, or a key's value is refused (SEInvalidModelException, or pydantic ValidationError). Never logs a value.

hscaffold.modules.setup.steps.step:
  class WizardStep(ABC)
    STEP_COUNT: ClassVar[int] = 5
    FROM_INTERVIEW: ClassVar[str] = "[from the interview]"
    NUMBER: ClassVar[int]   set by each step: 1 project, 2 languages, 3 Git host and project management, 4 AI coding tools, 5 modules
    TITLE: ClassVar[str]    set by each step
    KEY: ClassVar[str]      the WizardAnswers.INTERVIEW_KEYS entry the step answers
    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None   (sets self.console and self.logger)
    Internal and abstract, written by each step:
      def _ask(self, answers: WizardAnswers) -> WizardAnswers: asks the step's questions and returns the answers with the step's field set
      def _shown(self, answers: WizardAnswers) -> str: the step's answer in words, such as "Python, TypeScript"
    Internal and concrete:
      def _check(self, answers: WizardAnswers) -> WizardAnswers: checks an answer kept from the interview; by default returns it unchanged
      def _header(self, subtitle: Optional[str] = None) -> None: writes "Step {NUMBER} of {STEP_COUNT}   {TITLE}", followed by " · {subtitle}" when one is given
    def answer(self, answers: WizardAnswers) -> WizardAnswers
      Writes the header first.
      When KEY is in answers.from_interview: runs _check, writes the _shown value with FROM_INTERVIEW and "(answered in INTERVIEW.md)", then asks ConfirmPrompt(console, "Keep it?", KEY, default=True). Yes keeps the answers and asks nothing else. No removes KEY from from_interview and calls _ask.
      Otherwise it calls _ask.
      Ends with the line "Step {NUMBER} of {STEP_COUNT} {TITLE}: {shown}", and returns the new WizardAnswers (built with model_copy(update=...)). Never writes a file.

The other names used: WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers (fields project, languages, git, project_management, ai_tools, modules, from_interview, and INTERVIEW_KEYS); LanguageChoice from hscaffold.models.setup.language_choices.language_choice; SESetupInterviewAnswerInvalidError from hscaffold.modules.setup.exceptions; ConfirmPrompt from hscaffold.terminal.prompts.prompt_confirm; TerminalConsole from hscaffold.terminal.consoles.console.

### <a id="k06"></a>K06: Tests of the languages step and the toolchain question, with fake packs and a third-party pack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/setup/languages/conftest.py`
- `tests/setup/languages/fakes/multi_toolchain_pack.py`
- `tests/setup/languages/fakes/single_toolchain_pack.py`
- `tests/setup/languages/test_language_step.py`
- `tests/setup/languages/test_language_registration.py`
- `tests/setup/toolchains/test_toolchain_question.py`

**Done when:** `uv run pytest --collect-only -q tests/setup/languages tests/setup/toolchains` collects; the only errors allowed are imports of the pinned modules not written yet.

**Brief:**

Write the tests of the languages step and of the toolchain question asked right after it, pinned on the interface below.

Applies:
- [📝 UC-F1-02](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md): main flow, alternative flows 2a, 2b, 2c and 3a, error flow 2 (no pack), and acceptance criteria 1, 2, 4, 5, 6 and 7.
- [📜 D39](docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md#choice) and [REQ-T02-05](docs/specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md): `default` preselected; a pack with one toolchain is not asked about and its entry is its id.
- [📌 REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md): a pack registered by a test package through an entry point is listed with no change to the engine.
- [🔌 I-T01-03](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#operations) and [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md#operations).
- [🖥️ S-F1-02](docs/specs/02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md#mock-up): `[x]`, `(o)` and `( )` marks, the Loading and Empty states, and the warning line for a missing tool.
- [Maintainability](docs/specs/05-non-functional/maintainability.md#measure): no pack name in the engine.

Fakes:
- `fakes/multi_toolchain_pack.py` holds one `LanguagePack` subclass with three toolchains, `default`, `npm` and `jest`, whose commands start with different programs.
- `fakes/single_toolchain_pack.py` holds one with only `default`.
- Model both on `tests/contracts/language_packs/fakes/fake_language_pack.py`, and keep one class per file.

The registry:
- `conftest.py` builds a real `Registry` whose language packs are these fakes.
- `test_language_registration.py` registers a pack through a real entry point of a throw-away package, as `tests/registry/conftest.py` and `tests/registry/throw_away_package.py` do, and asserts it is listed.

Consoles: use the real `TerminalConsole` over `tests.lifecycle.tty.TtyProbe` (full-path import) with scripted answers.

Cases:
- Both packs are listed with the tools of their default toolchain, and the first pack is the default.
- The answer `npm` is held as `LanguageChoice(id=..., toolchain="npm")`, and its `entry()` is `{id, toolchain}`.
- The single-toolchain pack gets no question, and its entry is its id.
- A typed `yarn` is refused with the declared names and asked again.
- `ToolchainQuestion.validate` raises `SESetupToolchainUnknownError` naming the declared toolchains.
- An interview entry naming an undeclared toolchain is refused by `_check` through `answer()`.
- An empty registry raises `SESetupNoPackError`.
- No language is accepted only after the confirmation.
- `environment={"PATH": ""}` gives a warning naming the missing tool, and the step continues.
- Under NO_COLOR there is no `\x1b[` in the output.
- No file is written.

Interface (the tests and the code meet on it): hscaffold.modules.setup.toolchains.toolchain_question:
  class ToolchainQuestion
    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None
    def tools(self, pack: LanguagePack, toolchain: str) -> List[str]
      Returns the distinct first arguments of pack.commands(toolchain), in order: the programs the toolchain runs.
    def validate(self, pack: LanguagePack, toolchain: str) -> str
      Returns toolchain when it is in pack.describe().toolchains. Otherwise raises SESetupToolchainUnknownError (EXIT_CODE ExitCode.USAGE), naming the pack id, the toolchain and every declared toolchain.
    def choose(self, pack: LanguagePack) -> LanguageChoice
      A pack with one toolchain is not asked about and gives LanguageChoice(id=&lt;pack id>).
      With several, it writes "Which toolchain should the &lt;name> pack use?", then one line per toolchain: "(o) &lt;toolchain>   &lt;tools joined by ', '>" for the first (the default) and "( ) ..." for the others. It then asks ChoicePrompt(console, &lt;question>, "languages", choices=&lt;toolchain names>, default=&lt;first toolchain>).
      The first toolchain gives LanguageChoice(id=&lt;pack id>); another gives LanguageChoice(id=&lt;pack id>, toolchain=&lt;name>).
      A typed name the pack does not declare is refused by the prompt, which lists the declared names, and asked again.

hscaffold.modules.setup.languages.language_step:
  class LanguageStep(WizardStep), with NUMBER = 2, TITLE = "Languages", KEY = "languages"
    LOADING_LINE: ClassVar[str] = "Reading the installed packs and adapters..."
    def __init__(self, console: TerminalConsole, registry: Registry, toolchains: Optional[ToolchainQuestion] = None, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None
      toolchains is a new ToolchainQuestion(console) when None; environment is os.environ when None, and its PATH is used to warn about missing tools.
    def packs(self) -> List[LanguagePack]
      Returns one instance per name of registry.names(RegistryKind.LANGUAGE_PACK), each loaded with registry.get and built with no argument. A name that fails with a registry error (hscaffold.registry.exceptions) is named in a WARNING line and left out.
    _ask(answers):
      1. Writes LOADING_LINE, and raises SESetupNoPackError when packs() is empty.
      2. Writes one line per pack: describe().name and the tools of its first toolchain.
      3. Asks MultipleChoicePrompt(answer_from "languages"), whose default is the first pack listed. No choice is accepted only after ConfirmPrompt "Set up the harness without a skeleton?"; a no asks again.
      4. Calls ToolchainQuestion.choose for each chosen pack, in order.
      5. Writes one WARNING line "&lt;tool> was not found, needed by the &lt;name> pack." per tool of a chosen toolchain missing from PATH, and continues.
      Returns the answers with languages set.
    _check(answers): each LanguageChoice of the interview must name an installed pack (else SESetupInterviewAnswerInvalidError) and a declared toolchain (ToolchainQuestion.validate, else SESetupToolchainUnknownError).
    _shown(answers): the pack names joined by ", ", with " (&lt;toolchain>)" after a non-default one, or "none" when empty.
  The engine holds no pack name: everything listed comes from the registry and describe().

WizardStep, from hscaffold.modules.setup.steps.step, is the shared base:
  STEP_COUNT = 5; FROM_INTERVIEW = "[from the interview]"; NUMBER, TITLE and KEY are set by each step.
  __init__(console, logger=None).
  Abstract _ask and _shown; _check (by default returns the answers) and _header(subtitle=None).
  answer(answers) -> WizardAnswers: writes the header; when KEY is in from_interview, runs _check, shows the value with the mark and asks "Keep it?"; otherwise it calls _ask. Ends with the line "Step n of 5 &lt;TITLE>: &lt;shown>".

The other names used: LanguagePack from hscaffold.packs.language_pack (describe() -> PackDescription with id, name and toolchains; commands(toolchain) -> List[ToolchainCommand] with arguments); Registry from hscaffold.registry.registry (names, get); RegistryKind from hscaffold.models.registry.enums; LanguageChoice from hscaffold.models.setup.language_choices.language_choice; WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers; SESetupNoPackError, SESetupToolchainUnknownError and SESetupInterviewAnswerInvalidError from hscaffold.modules.setup.exceptions; ChoicePrompt from hscaffold.terminal.prompts.choices.prompt_choice; MultipleChoicePrompt from hscaffold.terminal.prompts.choices.prompt_multiple_choice; ConfirmPrompt from hscaffold.terminal.prompts.prompt_confirm.

### <a id="k07"></a>K07: Tests of the project, Git host and project-management steps

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/setup/projects/test_project_step.py`
- `tests/setup/git_hosts/test_git_host_step.py`
- `tests/setup/management_tools/test_management_tool_step.py`

**Done when:** `uv run pytest --collect-only -q tests/setup/projects tests/setup/git_hosts tests/setup/management_tools` collects; the only errors allowed are imports of the pinned modules not written yet.

**Brief:**

Write the tests of three single-question wizard steps, pinned on the interface below.

Applies:
- [📝 UC-F1-01](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md#main-flow), step 6: the project name defaults to the folder's name, plus a one-line description.
- [📝 UC-F1-03](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-03-choose-the-git-host-and-the-project-management-tool.md): the default host GitHub, the branches `main` and `develop`, the project-management default following the host, plain Git offering only Jira and none, site and project for Jira, never a token, and the adapter not built yet (the choice is kept and the step says it arrives later).
- [🖥️ S-F1-02](docs/specs/02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md#prompts-and-fields): name 1 to 100 characters, description at most 200, the Error state line under the field.
- [📏 BR-F1-06](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md): a token typed into the site or project field is refused (acceptance criterion 8 of TICKET.md).
- [📏 BR-F11-07](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md): a `git` answer kept from the interview is not asked.
- [📏 BR-F1-02](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md): each answer under its key.

How to test:
- Use the real `TerminalConsole` over `tests.lifecycle.tty.TtyProbe` (full-path import) with scripted answers, and a real `Registry()`: it holds no Git host or project-management adapter until P4, so every host shows `(adapter arrives in a later release)`.
- Give each field a good-value and a bad-value case: an empty name, a name of 101 characters, a branch `my branch`, the same branch twice, a site `not-a-url`, and a site and a project that are tokens (`ghp_` plus 36 characters).
- Each refusal is asked again, and its answer is held.
- `ManagementToolStep` defaults by host (parametrize the four hosts).
- Assert that no file is written.

Interface (the tests and the code meet on it): hscaffold.modules.setup.projects.project_step:
  class ProjectStep(WizardStep), with NUMBER = 1, TITLE = "Project", KEY = "project"
    def __init__(self, console: TerminalConsole, folder: Path, logger: Optional[Logger] = None) -> None
    _ask(answers):
      Asks TextPrompt(console, "Project name", "project.name", default=folder.name) again, with a WARNING line holding the model's cause, until ProjectConfig accepts it (1 to 100 characters, stripped).
      Then asks TextPrompt(console, "One-line description", "project.description", default=""), at most 200 characters; empty gives None.
      Sets answers.project = ProjectConfig.
    _shown(answers): the name, followed by " - &lt;description>" when there is one.

hscaffold.modules.setup.git_hosts.git_host_step:
  class GitHostStep(WizardStep), with NUMBER = 3, TITLE = "Git host", KEY = "git"
    NOT_BUILT: ClassVar[str] = "(adapter arrives in a later release)"
    def __init__(self, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None
    _ask(answers):
      Writes one line per GitHost value, in enum order, followed by NOT_BUILT when registry.names(RegistryKind.GIT_HOST) does not hold it.
      Asks ChoicePrompt(console, "Which Git host?", "git.host", choices=&lt;GitHost values>, default=&lt;first GitHost member>). A host without an adapter is still taken, and an INFORMATION line says its adapter and CI file arrive in a later release.
      Then asks TextPrompt "Main branch" (default "main", answer_from "git.main-branch") and "Development branch" (default "develop", answer_from "git.development-branch"), again with the model's rule while GitConfig refuses them (no spaces, no "..", not empty, the two different).
      Sets answers.git = GitConfig.
    _shown(answers): the host and the two branches.

hscaffold.modules.setup.management_tools.management_tool_step:
  class ManagementToolStep(WizardStep), with NUMBER = 3, TITLE = "Project management", KEY = "project-management"
    DEFAULT_TOOLS: ClassVar[Dict[GitHost, ProjectManagementTool]] = {GitHost.GITHUB: ProjectManagementTool.GITHUB_PROJECTS, GitHost.GITLAB: ProjectManagementTool.GITLAB, GitHost.BITBUCKET: ProjectManagementTool.JIRA, GitHost.PLAIN: ProjectManagementTool.NONE}
    PLAIN_TOOLS: ClassVar[Tuple[ProjectManagementTool, ...]] = (ProjectManagementTool.JIRA, ProjectManagementTool.NONE)
    SITE_TOOLS: ClassVar[Tuple[ProjectManagementTool, ...]] = (ProjectManagementTool.JIRA,)
    NOT_BUILT: ClassVar[str] = "(adapter arrives in a later release)"
    TOKEN_REFUSED: ClassVar[str] = "Tokens are never saved to harness.yaml."
    def __init__(self, console: TerminalConsole, registry: Registry, tokens: Optional[TokenCheck] = None, logger: Optional[Logger] = None) -> None   (tokens is TokenCheck() when None)
    _ask(answers):
      The choices are every ProjectManagementTool value, or PLAIN_TOOLS when answers.git.host is GitHost.PLAIN. Each is followed by NOT_BUILT when registry.names(RegistryKind.PM_TOOL) does not hold it; NONE needs no adapter.
      Asks ChoicePrompt(console, "Which project-management tool?", "project-management.tool", choices=..., default=DEFAULT_TOOLS[answers.git.host], or ProjectManagementTool.GITHUB_PROJECTS when answers.git is None).
      For a SITE_TOOLS tool, asks TextPrompt "Site address" (answer_from "project-management.site") and "Project key" (answer_from "project-management.project"). A value that TokenCheck.looks_like_token accepts is refused with a WARNING line holding TOKEN_REFUSED, and asked again. A site the model refuses (not an http or https address) is refused with the model's rule and an example, and asked again.
      Then writes an INFORMATION line saying credentials are kept in the operating system's keyring, or read from environment variables, when the adapters first need them.
      Sets answers.project_management = ProjectManagementConfig.
    _shown(answers): the tool, with its site and project when set.

WizardStep, from hscaffold.modules.setup.steps.step, is the shared base:
  STEP_COUNT = 5; FROM_INTERVIEW = "[from the interview]"; NUMBER, TITLE and KEY are set by each step.
  __init__(console, logger=None).
  Abstract _ask and _shown; _check (by default returns the answers) and _header(subtitle=None).
  answer(answers) -> WizardAnswers: writes the header; when KEY is in from_interview, runs _check, shows the value with the mark and asks "Keep it?"; otherwise it calls _ask. Ends with the line "Step n of 5 &lt;TITLE>: &lt;shown>".

The other names used: WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers; ProjectConfig, GitConfig and ProjectManagementConfig of hscaffold.models.config (project.project_config, git.git_config, project_management.project_management_config); GitHost from hscaffold.models.config.git.enums; ProjectManagementTool from hscaffold.models.config.project_management.enums; TokenCheck from hscaffold.modules.setup.tokens.token_check (looks_like_token(value) -> bool); Registry from hscaffold.registry.registry; RegistryKind from hscaffold.models.registry.enums; TextPrompt from hscaffold.terminal.prompts.prompt_text; ChoicePrompt from hscaffold.terminal.prompts.choices.prompt_choice.

### <a id="k08"></a>K08: Tests of the AI coding tools step and the modules step

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/setup/ai_tools/test_ai_tool_step.py`
- `tests/setup/modules/test_module_step.py`

**Done when:** `uv run pytest --collect-only -q tests/setup/ai_tools tests/setup/modules` collects; the only errors allowed are imports of the pinned modules not written yet.

**Brief:**

Write the tests of the AI coding tools step and the modules step, pinned on the interface below.

Applies:
- [📝 UC-F1-04](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-04-choose-the-ai-coding-tools-and-their-scope.md): each adapter listed with its scopes; the tools found preselected; a scope question only for a tool that supports both; the global target folder and what stays in the project; what a tool lacks; no tool only after a confirmation; error flow 2 when no adapter is registered.
- [📝 UC-F1-05](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-05-choose-the-modules.md): the defaults tickets, specs, board and rules on and QA off; a module not built shown as not available and kept false; the dependencies applied and reported; the board with no project-management tool.
- [🖥️ S-F1-02](docs/specs/02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md#states): the Not available state with the words `(not available yet)`.
- [📏 BR-F1-02](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md) and [BR-F11-07](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md): `ai-tools` and `modules` kept from the interview are not asked.

How to test:
- Use the real `Registry()`. It holds the installed AI coding tool adapters: Claude Code, Codex, Gemini CLI, Cursor and Antigravity.
- Acceptance criterion 7 of TICKET.md: every adapter is listed with its supported scopes, and choosing a project-only adapter (look its scopes up with `scopes()` rather than hard-coding which) asks no scope question.
- For no adapter, build a `Registry` over an empty entry-point scanner, as `tests/registry/conftest.py` does.
- Use the real `TerminalConsole` over `tests.lifecycle.tty.TtyProbe` (full-path import) with scripted answers.
- Build `ModuleStep` with `built_modules=("tickets", "specs", "board", "rules", "qa")` to test the defaults, toggling and dependencies. With the default (none built), every module shows `(not available yet)` and is held false.
- Assert that no file is written.

Interface (the tests and the code meet on it): hscaffold.modules.setup.ai_tools.ai_tool_step:
  class AiToolStep(WizardStep), with NUMBER = 4, TITLE = "AI coding tools", KEY = "ai-tools"
    STAYS_IN_PROJECT: ClassVar[str] = "Specifications, the rule index, hooks and CI always stay in the project."
    def __init__(self, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None
    def adapters(self) -> List[AiToolAdapter]
      Returns one instance per name of registry.names(RegistryKind.AI_TOOL), each loaded with registry.get and built with no argument. One that fails with a registry error (hscaffold.registry.exceptions) is named in a WARNING line and left out.
    _ask(answers):
      1. Raises SESetupNoAiToolError when adapters() is empty.
      2. Writes one line per adapter: its DISPLAY_NAME, its scopes from scopes() ("project or global", or "project"), and "found: &lt;version>" or "not found" from check_available().
      3. Asks MultipleChoicePrompt(answer_from "ai-tools"), whose defaults are the adapters found installed. No tool is accepted only after a ConfirmPrompt.
      4. For each chosen adapter whose scopes() hold both AiToolScope.PROJECT and AiToolScope.GLOBAL, asks ChoicePrompt(console, "&lt;DISPLAY_NAME> scope", "ai-tools[].scope", choices=["project", "global"], default="project"). A project-only adapter is not asked and gets AiToolScope.PROJECT.
      5. For a global choice, writes the adapter's global root and STAYS_IN_PROJECT.
      6. For each chosen adapter, writes one WARNING line per lacks() entry.
      Sets answers.ai_tools = [AiToolConfig(id=&lt;adapter ID>, scope=&lt;scope>)] in the order listed.
    _shown(answers): each chosen tool with its scope, or "none".

hscaffold.modules.setup.modules.module_step:
  class ModuleStep(WizardStep), with NUMBER = 5, TITLE = "Modules", KEY = "modules"
    BUILT_MODULES: ClassVar[Tuple[str, ...]] = ()   the modules the engine has built; P2 builds none
    NOT_BUILT: ClassVar[str] = "(not available yet)"
    MODULE_HELP: ClassVar[Dict[str, str]] = {"tickets": "Tickets, plan and run.", "specs": "Specifications and retro-specs.", "board": "Board, GitFlow and release.", "rules": "Rules and enforcement.", "qa": "QA persona fleet."}
    REQUIRES: ClassVar[Tuple[Tuple[str, str], ...]] = (("board", "tickets"), ("tickets", "rules"))
    def __init__(self, console: TerminalConsole, built_modules: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None   (BUILT_MODULES when None)
    _ask(answers):
      1. Writes one line per field of ModulesConfig, in its order, with its MODULE_HELP, followed by NOT_BUILT for a module not built.
      2. Asks MultipleChoicePrompt(answer_from "modules") over the built modules only. Its defaults are the built ones that ModulesConfig() switches on.
      3. Applies REQUIRES: a chosen module switches on the module it needs when that one is built, or is switched off when it is not. Writes one INFORMATION line per module switched.
      4. A module not built stays False.
      5. When answers.project_management is set, its tool is ProjectManagementTool.NONE and board is on, writes an INFORMATION line that the board keeps its state in the repository only.
      Sets answers.modules = ModulesConfig(...).
    _shown(answers): the modules switched on, or "none".

WizardStep, from hscaffold.modules.setup.steps.step, is the shared base:
  STEP_COUNT = 5; FROM_INTERVIEW = "[from the interview]"; NUMBER, TITLE and KEY are set by each step.
  __init__(console, logger=None).
  Abstract _ask and _shown; _check (by default returns the answers) and _header(subtitle=None).
  answer(answers) -> WizardAnswers: writes the header; when KEY is in from_interview, runs _check, shows the value with the mark and asks "Keep it?"; otherwise it calls _ask. Ends with the line "Step n of 5 &lt;TITLE>: &lt;shown>".

The other names used: AiToolAdapter from hscaffold.adapters.ai.ai_tool (ID, DISPLAY_NAME, scopes() -> List[ScopeSpec] with name and root, check_available() -> ToolAvailability with installed and version, lacks()); AiToolConfig from hscaffold.models.config.ai_tools.ai_tool_config; AiToolScope from hscaffold.models.config.ai_tools.enums; ModulesConfig from hscaffold.models.config.modules.modules_config; ProjectManagementTool from hscaffold.models.config.project_management.enums; WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers; SESetupNoAiToolError from hscaffold.modules.setup.exceptions; Registry from hscaffold.registry.registry; RegistryKind from hscaffold.models.registry.enums.

### <a id="k09"></a>K09: Tests of the setup wizard flow and of the hscaffold init command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K18](#k18), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/setup/wizards/wizard/conftest.py`
- `tests/setup/wizards/wizard/test_wizard_flow.py`
- `tests/setup/wizards/wizard/test_wizard_refusals.py`
- `tests/setup/wizards/wizard/test_wizard_interview.py`
- `tests/setup/commands/test_init.py`
- `tests/commands/test_hscaffold.py`

**Done when:** `uv run pytest --collect-only -q tests/setup/wizards tests/setup/commands tests/commands/test_hscaffold.py` collects; the only errors allowed are imports of the pinned modules not written yet.

**Brief:**

Write the end-to-end tests of the wizard up to the end of the modules step, and of the `hscaffold init` command, pinned on the interface below. The wizard file has several test classes, so they go in `tests/setup/wizards/wizard/` with a shared `conftest.py`.

Applies:
- [📝 UC-F1-01](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md#acceptance-criteria), acceptance criteria 1 to 5.
- [🖥️ S-F1-01](docs/specs/02-functional/f01-project-setup/screens/s-f1-01-welcome-and-machine-check.md) and [S-F1-02](docs/specs/02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md): the step order project, languages, Git host, project management, AI coding tools, modules; "Step n of 5".
- [📏 BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md): no file written.
- [📏 BR-F1-04](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md): exits non-zero before any question and names the folder.
- [📏 BR-F11-07](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md): a key from the interview is shown "from the interview" and not asked.
- [📌 REQ-T09-02](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md): no terminal and no `--config` exits non-zero and asks nothing.
- [📌 REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md), [D39](docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md), [D12](docs/specs/06-decisions/product/d12-wizard-and-configuration-file.md).
- [Repository layout](docs/specs/03-technical/repository-layout.md#rules-of-the-layout).
- TICKET.md acceptance criteria 1, 2, 3, 4, 9 and 10.

Wizard tests:
- Use the real `Registry()`, which holds the Python and TypeScript packs of T2.02 and T2.03 and the AI coding tool adapters, and `SetupWizard(folder=tmp_path / ..., version="0.1.0", console=<TerminalConsole over tests.lifecycle.tty.TtyProbe>)`.
- Script every answer. Assert the welcome screen and the machine check come first and the first question is the project name.
- Assert that `answers.languages` holds `{id: typescript, toolchain: npm}` for the answer `npm`, and that the folder holds no new file.
- Test a folder holding `pyproject.toml`: `SESetupFolderHoldsProjectError` naming the folder, with nothing read from stdin.
- Test a folder holding the manifest (`SESetupFolderAlreadySetUpError`), a non-interactive probe (`SESetupNoTerminalError`, exit code 2, nothing written), `environment={"PATH": ""}` (`SESetupGitMissingError`), and a `harness.yaml` with `git: {host: gitlab}` (the Git host question not asked, the mark shown).
- Test Ctrl+C: a stand-in console whose read raises `KeyboardInterrupt` (its own class, in `conftest.py` or a file of its own) makes `init()` return `ExitCode.CANCELLED` and print "Setup cancelled. Nothing was written."

Command tests (`tests/setup/commands/test_init.py`):
- Run the console script as a child process (`uv run hscaffold init <folder>` or `python -m` through `HscaffoldCommand.main`) with no terminal: exit code 2, "No terminal found" on the output, no question, no file written.
- `hscaffold --help` lists `init`.
- Through a pseudo-terminal (`pty`, skipped where it is not available), a folder holding `pyproject.toml` exits 1 and names the folder.

Update `tests/commands/test_hscaffold.py` only if it lists the registered commands. No mocks.

Interface (the tests and the code meet on it): hscaffold.modules.setup.wizards.wizard:
  class SetupWizard
    CANCELLED_LINE: ClassVar[str] = "Setup cancelled. Nothing was written."
    def __init__(self, folder: Optional[Path] = None, version: str = "", registry: Optional[Registry] = None, console: Optional[TerminalConsole] = None, environment: Optional[Mapping[str, str]] = None, built_modules: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None
      folder is Path.cwd() when None; registry is Registry() when None; console is TerminalConsole() when None; environment is os.environ when None and is passed to MachineCheck and LanguageStep; built_modules is passed to ModuleStep.
    answers: WizardAnswers, which is WizardAnswers() until init() has run, then the answers held in memory.
    def init(self) -> ExitCode
      1. Raises SESetupNoTerminalError (EXIT_CODE ExitCode.USAGE) when console.probe.is_interactive() is False, before anything else and with nothing asked or written.
      2. Calls WelcomeScreen(console).show(version, MachineCheck(folder, console.probe, environment).check()), then MachineCheck.require, which raises SESetupGitMissingError or SESetupFolderUnwritableError.
      3. Calls FolderCheck().check(folder), which raises SESetupFolderAlreadySetUpError or SESetupFolderHoldsProjectError before any question. Then WelcomeScreen.show_folder(result) and WelcomeScreen.wait().
      4. Calls InterviewAnswers().read(folder), which raises SESetupInterviewAnswerInvalidError (exit code 2).
      5. Calls answer() of ProjectStep(console, folder), LanguageStep(console, registry, environment=environment), GitHostStep(console, registry), ManagementToolStep(console, registry), AiToolStep(console, registry) and ModuleStep(console, built_modules), in this order, each on the answers the previous one returned.
      6. Returns ExitCode.SUCCESS with self.answers set, and writes no file: the summary and harness.yaml come with T2.06.
      A KeyboardInterrupt at any point writes CANCELLED_LINE and returns ExitCode.CANCELLED (130).

hscaffold.commands.init.init:
  class InitCommand(LifecycleCommand), where LifecycleCommand from hscaffold.commands.lifecycle gives register(app), the abstract callback() and _leave(ctx, code)
    NAME: ClassVar[str] = "init"
    HELP: ClassVar[str] = "Set up the harness and the skeleton of a new project."
    FOLDER_HELP: ClassVar[str] = "Folder of the new project, the current folder when omitted."
    def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None
    def callback(self) -> Callable[..., None]: returns self.init
    def init(self, ctx: typer.Context, folder: Annotated[Optional[Path], typer.Argument(help=InitCommand.FOLDER_HELP)] = None) -> None
      Calls SetupWizard(folder, self.version.read()).init() and leaves with its code through _leave. It holds no branch, loop, try, with or comprehension.
  hscaffold.commands.hscaffold.HscaffoldCommand.application() registers InitCommand(version=self.version) beside upgrade, uninstall and doctor. An SE exception the wizard raises reaches ErrorReport.guard, which prints its cause and action and exits with its EXIT_CODE.

The other names used: WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers (languages: List[LanguageChoice], whose entry() gives the harness.yaml entry); ExitCode from hscaffold.exceptions.enums (CANCELLED = 130, FAILURE = 1, SUCCESS = 0, USAGE = 2); the errors SESetupNoTerminalError, SESetupGitMissingError, SESetupFolderUnwritableError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError and SESetupInterviewAnswerInvalidError from hscaffold.modules.setup.exceptions; Registry from hscaffold.registry.registry; TerminalConsole from hscaffold.terminal.consoles.console; PackageVersion from hscaffold.terminal.package_version.

### <a id="k10"></a>K10: Setup models: CheckResult, CheckStatus, LanguageChoice, WizardAnswers

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K13](#k13), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/models/setup/__init__.py`
- `src/hscaffold/models/setup/check_results/__init__.py`
- `src/hscaffold/models/setup/check_results/check_result.py`
- `src/hscaffold/models/setup/check_results/enums.py`
- `src/hscaffold/models/setup/check_results/exceptions/__init__.py`
- `src/hscaffold/models/setup/check_results/exceptions/check_result_exceptions.py`
- `src/hscaffold/models/setup/language_choices/__init__.py`
- `src/hscaffold/models/setup/language_choices/language_choice.py`
- `src/hscaffold/models/setup/language_choices/exceptions/__init__.py`
- `src/hscaffold/models/setup/language_choices/exceptions/language_choice_exceptions.py`
- `src/hscaffold/models/setup/wizard_answers/__init__.py`
- `src/hscaffold/models/setup/wizard_answers/wizard_answers.py`
- `src/hscaffold/models/setup/wizard_answers/exceptions/__init__.py`
- `src/hscaffold/models/setup/wizard_answers/exceptions/wizard_answers_exceptions.py`

**Done when:** `uv run pytest tests/models/setup -n 2` passes, `uv run pytest tests/conventions -n 2` passes, and `uv run ruff check src/hscaffold/models/setup` and `uv run mypy src` report nothing.

**Brief:**

Create the models domain `hscaffold.models.setup` with the three Pydantic models of the interface below, their enum and their exceptions. These are the in-memory answers of the wizard: nothing is written before the summary.

Applies: [UC-F1-02](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md) (`languages` entries), [D39](docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md#choice) (`{id, toolchain}`), [E-F1-01](docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md), [BR-F11-07](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md), [S-F1-01](docs/specs/02-functional/f01-project-setup/screens/s-f1-01-welcome-and-machine-check.md), [BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), [Repository layout](docs/specs/03-technical/repository-layout.md#rules-of-the-layout).

Rules (AGENT.md, top section and Pydantic models):
- `models/` imports only `hscaffold.models` and `hscaffold.exceptions`, never logs, and has no `@classmethod`.
- Every field has `Field(description=...)` and a `validate_<field>` validator in `mode="before"` that raises its own exception with `Invalid <field>: {value!r}.` then `Must be ...` (message-lines rule).
- Reject `bool` where a number is expected, strip strings, and use `extra="forbid"` and `frozen=True`.
- `enums.py` holds `CheckStatus` with `@unique`, its members under `Attributes:`.
- Each `exceptions/__init__.py` re-exports a sorted `__all__`, base class first in the grouped file.
- Google docstrings everywhere, British English, at most five Python files per folder.

Do not change `HarnessConfig`: it keeps `languages: List[str]`. Writing `{id, toolchain}` to `harness.yaml` is T2.06's.

Interface (the tests and the code meet on it): Package hscaffold.models.setup (new). Its models import only hscaffold.models and hscaffold.exceptions, never log, are Pydantic, and have no @classmethod. Every exception takes (cause: str, action: str) from SEException, and SEInvalidModelException has EXIT_CODE = ExitCode.USAGE.

hscaffold.models.setup.check_results.enums:
  @unique class CheckStatus(StrEnum): FAIL = "fail"; OK = "ok"; WARN = "warn"

hscaffold.models.setup.check_results.check_result:
  class CheckResult(BaseModel), model_config = ConfigDict(extra="forbid", frozen=True)
    name: str              required, stripped, non-empty, else SECheckResultInvalidName
    status: CheckStatus    required, a CheckStatus or its value, else SECheckResultInvalidStatus
    detail: str = ""       a string, stripped, may be empty; None becomes ""; else SECheckResultInvalidDetail
    required: bool = True  a bool only (an int is refused); None becomes True; else SECheckResultInvalidRequired
hscaffold.models.setup.check_results.exceptions re-exports, in a sorted __all__, from check_result_exceptions.py: SEInvalidCheckResultException(SEInvalidModelException), and SECheckResultInvalidDetail, SECheckResultInvalidName, SECheckResultInvalidRequired and SECheckResultInvalidStatus, each a subclass of SEInvalidCheckResultException.

hscaffold.models.setup.language_choices.language_choice:
  class LanguageChoice(BaseModel), model_config = ConfigDict(extra="forbid", frozen=True)
    id: str                          required, stripped, non-empty, else SELanguageChoiceInvalidId
    toolchain: Optional[str] = None  None means the pack's default (its first declared toolchain); else a stripped, non-empty string, else SELanguageChoiceInvalidToolchain
    @model_validator(mode="before") validate_entry: a str value becomes {"id": value}; a mapping passes; anything else raises SELanguageChoiceInvalidEntry
    def entry(self) -> Union[str, Dict[str, str]]: the harness.yaml entry, the id when toolchain is None, else {"id": id, "toolchain": toolchain}
  So LanguageChoice.model_validate("python") == LanguageChoice(id="python"), and LanguageChoice(id="typescript", toolchain="npm").entry() == {"id": "typescript", "toolchain": "npm"}.
hscaffold.models.setup.language_choices.exceptions re-exports, in a sorted __all__, from language_choice_exceptions.py: SEInvalidLanguageChoiceException(SEInvalidModelException), and SELanguageChoiceInvalidEntry, SELanguageChoiceInvalidId and SELanguageChoiceInvalidToolchain, each a subclass of it.

hscaffold.models.setup.wizard_answers.wizard_answers:
  class WizardAnswers(BaseModel), model_config = ConfigDict(extra="forbid", frozen=True)
    INTERVIEW_KEYS: ClassVar[Tuple[str, ...]] = ("project", "languages", "git", "project-management", "ai-tools", "modules")
    project: Optional[ProjectConfig] = None
    languages: List[LanguageChoice] = []      None becomes []; the ids must be distinct, else SEWizardAnswersInvalidLanguages
    git: Optional[GitConfig] = None
    project_management: Optional[ProjectManagementConfig] = None
    ai_tools: List[AiToolConfig] = []         None becomes []; the ids must be distinct, else SEWizardAnswersInvalidAiTools
    modules: Optional[ModulesConfig] = None
    from_interview: List[str] = []            None becomes []; distinct values, each in INTERVIEW_KEYS, else SEWizardAnswersInvalidFromInterview
  The imports: ProjectConfig from hscaffold.models.config.project.project_config, GitConfig from hscaffold.models.config.git.git_config, ProjectManagementConfig from hscaffold.models.config.project_management.project_management_config, AiToolConfig from hscaffold.models.config.ai_tools.ai_tool_config, ModulesConfig from hscaffold.models.config.modules.modules_config, LanguageChoice from hscaffold.models.setup.language_choices.language_choice.
hscaffold.models.setup.wizard_answers.exceptions re-exports, in a sorted __all__, from wizard_answers_exceptions.py: SEInvalidWizardAnswersException(SEInvalidModelException), and SEWizardAnswersInvalidAiTools, SEWizardAnswersInvalidFromInterview and SEWizardAnswersInvalidLanguages, each a subclass of it.

### <a id="k11"></a>K11: HarnessConfigFile.read_data: read harness.yaml without validating it

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K22](#k22), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/config/harness_config_file.py`

**Done when:** `uv run pytest tests/config -n 2` and `uv run pytest tests/conventions -n 2` pass, and `uv run ruff check src/hscaffold/config` and `uv run mypy src` report nothing.

**Brief:**

Add the public method `read_data` to `HarnessConfigFile`. The class that reads and writes `harness.yaml` must also be the one that reads a partial file key by key (AGENT.md, "One class and one file per entity"). The wizard uses it to reuse the answers the requirements interview wrote before `init`.

Reuse the private `_read` and `_parse`. Put the method under "Publicly Exposed Methods", with sync methods before async ones, and give it a Google docstring with `Args:`, `Returns:` and `Raises:`. Log the path at DEBUG and never a value.

Applies: [BR-F11-07](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md), [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), [E-F1-01](docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md).

Interface (the tests and the code meet on it): hscaffold.config.harness_config_file.HarnessConfigFile gains one public sync method, beside load, validate, dump and write, under "Publicly Exposed Methods":
  def read_data(self, path: Path) -> JsonValue
    Reads and parses harness.yaml without validating it against HarnessConfig, so that a partial file (the keys the requirements interview wrote) can be read key by key.
    Returns: the parsed YAML, a dict for a mapping file and None for an empty file. The file is never changed.
    Raises, as load does, from hscaffold.config.exceptions: SEHarnessFileMissing when the path does not exist; SEHarnessFileUnreadable when it is a folder, cannot be read or is not UTF-8; SEHarnessFileUnparsable when the YAML is invalid.
    Logs the path at DEBUG, and never a value of the file.

### <a id="k12"></a>K12: ExitCode.CANCELLED = 130

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K22](#k22), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/exceptions/enums.py`

**Done when:** `uv run pytest tests/exceptions -n 2` and `uv run pytest tests/conventions -n 2` pass, and `uv run mypy src` reports nothing.

**Brief:**

Add the member `CANCELLED = 130` to `ExitCode` and document it under `Attributes:`. The wizard returns it on Ctrl+C.

Applies: [UC-F1-01](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md#error-flows) (exit code 130, Proposed, taken as written as TICKET.md assumes) and [S-F1-01](docs/specs/02-functional/f01-project-setup/screens/s-f1-01-welcome-and-machine-check.md#actions). Keep `@unique` and the other members.

Interface (the tests and the code meet on it): hscaffold.exceptions.enums.ExitCode(IntEnum) gains CANCELLED = 130, documented under Attributes: as "The person cancelled the command with Ctrl+C, and nothing was written." FAILURE = 1, SUCCESS = 0 and USAGE = 2 are unchanged, and @unique is kept.

### <a id="k13"></a>K13: Setup errors, folder check, machine check, welcome screen and token check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K10](#k10) | [K14](#k14), [K16](#k16), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/exceptions/__init__.py`
- `src/hscaffold/modules/setup/exceptions/setup_errors.py`
- `src/hscaffold/modules/setup/folders/__init__.py`
- `src/hscaffold/modules/setup/folders/folder_check.py`
- `src/hscaffold/modules/setup/machines/__init__.py`
- `src/hscaffold/modules/setup/machines/machine_check.py`
- `src/hscaffold/modules/setup/welcomes/__init__.py`
- `src/hscaffold/modules/setup/welcomes/welcome_screen.py`
- `src/hscaffold/modules/setup/tokens/__init__.py`
- `src/hscaffold/modules/setup/tokens/token_check.py`

**Done when:** `uv run pytest tests/setup/exceptions tests/setup/folders tests/setup/machines tests/setup/welcomes tests/setup/tokens -n 2` passes, `uv run pytest tests/conventions -n 2` passes, and `uv run ruff check src/hscaffold/modules/setup` and `uv run mypy src` report nothing.

**Brief:**

Implement, in `src/hscaffold/modules/setup/`, the error family of the setup and the four pieces of the first screen of `hscaffold init`, exactly as the interface below pins them.

Applies:
- [🖥️ S-F1-01](docs/specs/02-functional/f01-project-setup/screens/s-f1-01-welcome-and-machine-check.md): the mock-up and the states.
- [📝 UC-F1-01](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md): the main flow, steps 2 to 4, and the error flows.
- [📏 BR-F1-04](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md#examples): the ignored operating-system files are fixed in the engine.
- [📏 BR-F1-06](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md).
- [📏 BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md): read only.
- [Accessibility](docs/specs/05-non-functional/accessibility.md#measure) and [Performance](docs/specs/05-non-functional/performance.md#measure): the checks run in under one second, with no network.
- [Repository layout](docs/specs/03-technical/repository-layout.md#rules-of-the-layout).

Rules (AGENT.md):
- Each folder is one entity (`folders/folder_check.py`...), with one class per file.
- Each class stores its own logger (`self.logger = logger if logger else getLogger(__name__)`). Log at ERROR just before each raise, with lazy arguments and the message-lines shape, and never log a value that may be a secret.
- `match`/`case` on `CheckStatus`. Subprocess `git --version` uses `VERSION_TIMEOUT_S` and the `environment` PATH (`shutil.which(..., path=...)`).
- Open files with `encoding="utf-8"`. No module-level code. Google docstrings.
- `exceptions/__init__.py` re-exports a sorted `__all__`.

Interface (the tests and the code meet on it): hscaffold.modules.setup.exceptions is a package whose __init__ re-exports, in a sorted __all__, from setup_errors.py (base class first). Every class takes (cause: str, action: str) from SEException:
  class SESetupError(SEError), EXIT_CODE = ExitCode.FAILURE
  class SESetupFolderAlreadySetUpError(SESetupError), FAILURE: the folder holds the manifest of a finished setup; the action names `hscaffold upgrade`
  class SESetupFolderHoldsProjectError(SESetupError), FAILURE: the cause names the folder and the entry found; the action names `hscaffold adopt`
  class SESetupFolderUnwritableError(SESetupError), FAILURE: names the folder
  class SESetupGitMissingError(SESetupError), FAILURE: cause "Git was not found.", action "Install Git, then run `hscaffold init` again."
  class SESetupInterviewAnswerInvalidError(SESetupError), EXIT_CODE = ExitCode.USAGE
  class SESetupNoAiToolError(SESetupError), FAILURE: no AI coding tool adapter is installed
  class SESetupNoPackError(SESetupError), FAILURE: cause "No pack installed.", action "Install one, then run `hscaffold init` again."
  class SESetupNoTerminalError(SESetupError), EXIT_CODE = ExitCode.USAGE: cause "No terminal found.", action "Give `--config harness.yaml`."
  class SESetupToolchainUnknownError(SESetupError), EXIT_CODE = ExitCode.USAGE: names the pack, the toolchain and every declared toolchain

hscaffold.modules.setup.folders.folder_check:
  class FolderCheck
    IGNORED_NAMES: ClassVar[FrozenSet[str]] = frozenset({".git", ".DS_Store", "Thumbs.db"})
    INTERVIEW_NAMES: ClassVar[FrozenSet[str]] = frozenset({"INTERVIEW.md", "harness.yaml"})
    def __init__(self, logger: Optional[Logger] = None) -> None
    def check(self, folder: Path) -> CheckResult
      Returns CheckResult(name="Folder", status=CheckStatus.OK, detail=&lt;text naming the folder>) for a folder that does not exist, an empty one, or one holding only IGNORED_NAMES and INTERVIEW_NAMES entries.
      Raises SESetupFolderAlreadySetUpError when the manifest (ManifestFile.FOLDER_NAME / ManifestFile.FILE_NAME, from hscaffold.managed.manifests.manifest_file) exists. Raises SESetupFolderHoldsProjectError otherwise, naming the folder and the first other entry, in sorted order (a lone README.md counts).
      Reads only and writes nothing.

hscaffold.modules.setup.machines.machine_check:
  class MachineCheck
    GIT_EXECUTABLE: ClassVar[str] = "git"
    VERSION_TIMEOUT_S: ClassVar[int] = 10
    def __init__(self, folder: Path, probe: ModeProbe, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None
      environment is os.environ when None, and its PATH is where git is looked up.
    def check(self) -> List[CheckResult]
      Returns four results, all required=True, in this order and with these names:
        "Operating system": OK, the system, its release and the machine.
        "Terminal": OK, interactive or not, the width and colour or plain, read from the probe.
        "Git": OK with the version read from `git --version`, or FAIL with detail "not found" when git is not on PATH.
        "Write access": OK naming the folder, or FAIL when the folder (or its nearest existing parent, when it does not exist yet) is not writable.
      Never raises, and writes nothing.
    def require(self, results: Sequence[CheckResult]) -> None
      Raises SESetupGitMissingError when "Git" failed, and SESetupFolderUnwritableError naming the folder when "Write access" failed. Returns when no required result failed.

hscaffold.modules.setup.welcomes.welcome_screen:
  class WelcomeScreen
    TITLE: ClassVar[str] = "Harness-Scaffold project setup"
    START_LINE: ClassVar[str] = "Press Enter to start, Ctrl+C to cancel."
    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None
    def show(self, version: str, results: Sequence[CheckResult]) -> None
      Writes a header with "hscaffold &lt;version>" and TITLE, then the lines "Set up the harness and the skeleton of a new project." and "Nothing is written until you confirm the summary.", then "Machine check" and one line per result: its word (ok, warn or fail), its name and its detail. The line kind is chosen with match/case: OK is LineKind.DONE, WARN is LineKind.WARNING, FAIL is LineKind.FAILED.
    def show_folder(self, result: CheckResult) -> None
      Writes "Folder check" and the result's line.
    def wait(self) -> None
      Writes START_LINE and reads one line through console.read.

hscaffold.modules.setup.tokens.token_check:
  class TokenCheck
    TOKEN_PREFIXES: ClassVar[Tuple[str, ...]] = ("ghp_", "gho_", "ghu_", "ghs_", "ghr_", "github_pat_", "glpat-", "xoxb-", "xoxp-", "ATATT")
    TOKEN_CHARS_MIN: ClassVar[int] = 32
    def __init__(self, logger: Optional[Logger] = None) -> None
    def looks_like_token(self, value: str) -> bool
      True when the stripped value starts with one of TOKEN_PREFIXES, or is one word of at least TOKEN_CHARS_MIN characters, made only of letters, digits, "_" and "-", holding both letters and digits.
      False for an address holding "://", for an empty value, and for a short project key such as "ACME".

The other names used: CheckResult from hscaffold.models.setup.check_results.check_result; CheckStatus from hscaffold.models.setup.check_results.enums; ModeProbe from hscaffold.terminal.modes.mode; TerminalConsole from hscaffold.terminal.consoles.console; LineKind from hscaffold.terminal.themes.enums; ExitCode from hscaffold.exceptions.enums.

### <a id="k22"></a>K22: READMEs of src/hscaffold/config and src/hscaffold/exceptions with their graphs

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K11](#k11), [K12](#k12) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/config/README.md`
- `src/hscaffold/config/.graphify/graph.svg`
- `src/hscaffold/config/.graphify/GRAPH_REPORT.md`
- `src/hscaffold/exceptions/README.md`
- `src/hscaffold/exceptions/.graphify/graph.svg`
- `src/hscaffold/exceptions/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/config` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/exceptions` print nothing.

**Brief:**

Update two READMEs.
- **`src/hscaffold/config/README.md`:** describe the new `HarnessConfigFile.read_data(path)`. It reads and parses `harness.yaml` without validating it, so that the setup wizard reuses, key by key, the answers the requirements interview wrote ([BR-F11-07](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md), [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md)).
- **`src/hscaffold/exceptions/README.md`:** add the exit code `ExitCode.CANCELLED` (130), returned when the person presses Ctrl+C ([UC-F1-01](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md#error-flows)).

Keep the root README's shape (the `readme` skill, TKT-29). Redraw both graphs with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Write in British English, with no em dash.

### <a id="k14"></a>K14: Interview answers reader and the WizardStep base

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K05](#k05), [K10](#k10), [K11](#k11), [K13](#k13) | [K15](#k15), [K16](#k16), [K17](#k17), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/interviews/__init__.py`
- `src/hscaffold/modules/setup/interviews/interview_answers.py`
- `src/hscaffold/modules/setup/steps/__init__.py`
- `src/hscaffold/modules/setup/steps/step.py`

**Done when:** `uv run pytest tests/setup/interviews tests/setup/steps -n 2` passes, `uv run pytest tests/conventions -n 2` passes, and `uv run ruff check src/hscaffold/modules/setup` and `uv run mypy src` report nothing.

**Brief:**

Implement `InterviewAnswers`, which turns the keys the requirements interview wrote to `harness.yaml` into prefilled `WizardAnswers`, and the abstract `WizardStep`, which every wizard step subclasses (header, `[from the interview]` with "Keep it? [Y/n]", done line). Follow the interface below exactly.

Applies:
- [📏 BR-F11-07](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md#examples): a key present is used, an absent key is asked, and an invalid value exits with code 2 naming the field.
- [📝 UC-F1-01](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md#alternative-flows), alternative flow 6b, and the 2c, 2d and 3b alternative flows of UC-F1-02 to UC-F1-05.
- [🖥️ S-F1-02](docs/specs/02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md#actions): the pre-filled step, the Done state and the accessibility notes.
- [🗃️ E-F1-01](docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md).
- [📏 BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md): nothing written.
- [📜 D12](docs/specs/06-decisions/product/d12-wizard-and-configuration-file.md).

Rules (AGENT.md):
- Catch specific exceptions and keep the cause (`raise ... from error`). Log at ERROR before raising, never a value of the file.
- `match`/`case` where you branch on an enum.
- The internal helpers start with an underscore, under the Internal banner. The abstract helpers have docstrings.
- Each class stores its own logger.

Interface (the tests and the code meet on it): hscaffold.modules.setup.interviews.interview_answers:
  class InterviewAnswers
    CONFIG_FILE: ClassVar[str] = "harness.yaml"
    def __init__(self, logger: Optional[Logger] = None) -> None
    def read(self, folder: Path) -> WizardAnswers
      Returns WizardAnswers() when the folder holds no harness.yaml.
      Otherwise reads the file with HarnessConfigFile().read_data(path) (hscaffold.config.harness_config_file) and takes each key of WizardAnswers.INTERVIEW_KEYS present at the top level:
        "project": ProjectConfig.model_validate
        "languages": a list of LanguageChoice.model_validate(entry)
        "git": GitConfig.model_validate
        "project-management": ProjectManagementConfig.model_validate
        "ai-tools": a list of AiToolConfig.model_validate(entry)
        "modules": ModulesConfig.model_validate
      Returns WizardAnswers with those fields set, and from_interview = the keys taken, in INTERVIEW_KEYS order. Other top-level keys are left alone, with a DEBUG log.
      Raises SESetupInterviewAnswerInvalidError (EXIT_CODE ExitCode.USAGE), naming the key and keeping the cause with `from error`, when the file cannot be read or parsed (SEHarnessFileError), is not a mapping, or a key's value is refused (SEInvalidModelException, or pydantic ValidationError). Never logs a value.

hscaffold.modules.setup.steps.step:
  class WizardStep(ABC)
    STEP_COUNT: ClassVar[int] = 5
    FROM_INTERVIEW: ClassVar[str] = "[from the interview]"
    NUMBER: ClassVar[int]   set by each step: 1 project, 2 languages, 3 Git host and project management, 4 AI coding tools, 5 modules
    TITLE: ClassVar[str]    set by each step
    KEY: ClassVar[str]      the WizardAnswers.INTERVIEW_KEYS entry the step answers
    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None   (sets self.console and self.logger)
    Internal and abstract, written by each step:
      def _ask(self, answers: WizardAnswers) -> WizardAnswers: asks the step's questions and returns the answers with the step's field set
      def _shown(self, answers: WizardAnswers) -> str: the step's answer in words, such as "Python, TypeScript"
    Internal and concrete:
      def _check(self, answers: WizardAnswers) -> WizardAnswers: checks an answer kept from the interview; by default returns it unchanged
      def _header(self, subtitle: Optional[str] = None) -> None: writes "Step {NUMBER} of {STEP_COUNT}   {TITLE}", followed by " · {subtitle}" when one is given
    def answer(self, answers: WizardAnswers) -> WizardAnswers
      Writes the header first.
      When KEY is in answers.from_interview: runs _check, writes the _shown value with FROM_INTERVIEW and "(answered in INTERVIEW.md)", then asks ConfirmPrompt(console, "Keep it?", KEY, default=True). Yes keeps the answers and asks nothing else. No removes KEY from from_interview and calls _ask.
      Otherwise it calls _ask.
      Ends with the line "Step {NUMBER} of {STEP_COUNT} {TITLE}: {shown}", and returns the new WizardAnswers (built with model_copy(update=...)). Never writes a file.

The other names used: WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers (fields project, languages, git, project_management, ai_tools, modules, from_interview, and INTERVIEW_KEYS); LanguageChoice from hscaffold.models.setup.language_choices.language_choice; SESetupInterviewAnswerInvalidError from hscaffold.modules.setup.exceptions; ConfirmPrompt from hscaffold.terminal.prompts.prompt_confirm; TerminalConsole from hscaffold.terminal.consoles.console.

### <a id="k15"></a>K15: Languages step and toolchain question

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K06](#k06), [K14](#k14) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/languages/__init__.py`
- `src/hscaffold/modules/setup/languages/language_step.py`
- `src/hscaffold/modules/setup/toolchains/__init__.py`
- `src/hscaffold/modules/setup/toolchains/toolchain_question.py`

**Done when:** `uv run pytest tests/setup/languages tests/setup/toolchains -n 2` passes, `uv run pytest tests/conventions -n 2` passes, and `uv run ruff check src/hscaffold/modules/setup` and `uv run mypy src` report nothing.

**Brief:**

Implement the languages step and the toolchain question exactly as the interface below pins them. The packs come from the registry at run time, and the engine holds no pack name.

Applies:
- [📝 UC-F1-02](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md): main flow steps 1 to 4, alternative flows 2a, 2b, 2c and 3a, and error flow 2.
- [📜 D39](docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md#choice) and [REQ-T02-05](docs/specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md).
- [📌 REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md), [I-T01-03](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#operations) and [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md#operations): toolchains by name, default first; `commands(toolchain)`.
- [🖥️ S-F1-02](docs/specs/02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md#mock-up): the two languages mock-ups, the Loading and Empty states, and `[x]` and `(o)` rather than colour.
- [Maintainability](docs/specs/05-non-functional/maintainability.md#measure).

Rules (AGENT.md):
- Registry errors are caught by type, named in a WARNING line and left out, as UC-F1-03's error flow does for adapters.
- The registry's classes are built with no argument (`src/` never passes a logger).
- Look tools up with `shutil.which(tool, path=environment PATH)`.
- Lazy logging, ERROR before raise, Google docstrings, each class its own logger.

The folders each pack owns (UC-F1-02 step 5) are left to T2.04, an assumption of the plan.

Interface (the tests and the code meet on it): hscaffold.modules.setup.toolchains.toolchain_question:
  class ToolchainQuestion
    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None
    def tools(self, pack: LanguagePack, toolchain: str) -> List[str]
      Returns the distinct first arguments of pack.commands(toolchain), in order: the programs the toolchain runs.
    def validate(self, pack: LanguagePack, toolchain: str) -> str
      Returns toolchain when it is in pack.describe().toolchains. Otherwise raises SESetupToolchainUnknownError (EXIT_CODE ExitCode.USAGE), naming the pack id, the toolchain and every declared toolchain.
    def choose(self, pack: LanguagePack) -> LanguageChoice
      A pack with one toolchain is not asked about and gives LanguageChoice(id=&lt;pack id>).
      With several, it writes "Which toolchain should the &lt;name> pack use?", then one line per toolchain: "(o) &lt;toolchain>   &lt;tools joined by ', '>" for the first (the default) and "( ) ..." for the others. It then asks ChoicePrompt(console, &lt;question>, "languages", choices=&lt;toolchain names>, default=&lt;first toolchain>).
      The first toolchain gives LanguageChoice(id=&lt;pack id>); another gives LanguageChoice(id=&lt;pack id>, toolchain=&lt;name>).
      A typed name the pack does not declare is refused by the prompt, which lists the declared names, and asked again.

hscaffold.modules.setup.languages.language_step:
  class LanguageStep(WizardStep), with NUMBER = 2, TITLE = "Languages", KEY = "languages"
    LOADING_LINE: ClassVar[str] = "Reading the installed packs and adapters..."
    def __init__(self, console: TerminalConsole, registry: Registry, toolchains: Optional[ToolchainQuestion] = None, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None
      toolchains is a new ToolchainQuestion(console) when None; environment is os.environ when None, and its PATH is used to warn about missing tools.
    def packs(self) -> List[LanguagePack]
      Returns one instance per name of registry.names(RegistryKind.LANGUAGE_PACK), each loaded with registry.get and built with no argument. A name that fails with a registry error (hscaffold.registry.exceptions) is named in a WARNING line and left out.
    _ask(answers):
      1. Writes LOADING_LINE, and raises SESetupNoPackError when packs() is empty.
      2. Writes one line per pack: describe().name and the tools of its first toolchain.
      3. Asks MultipleChoicePrompt(answer_from "languages"), whose default is the first pack listed. No choice is accepted only after ConfirmPrompt "Set up the harness without a skeleton?"; a no asks again.
      4. Calls ToolchainQuestion.choose for each chosen pack, in order.
      5. Writes one WARNING line "&lt;tool> was not found, needed by the &lt;name> pack." per tool of a chosen toolchain missing from PATH, and continues.
      Returns the answers with languages set.
    _check(answers): each LanguageChoice of the interview must name an installed pack (else SESetupInterviewAnswerInvalidError) and a declared toolchain (ToolchainQuestion.validate, else SESetupToolchainUnknownError).
    _shown(answers): the pack names joined by ", ", with " (&lt;toolchain>)" after a non-default one, or "none" when empty.
  The engine holds no pack name: everything listed comes from the registry and describe().

WizardStep, from hscaffold.modules.setup.steps.step, is the shared base:
  STEP_COUNT = 5; FROM_INTERVIEW = "[from the interview]"; NUMBER, TITLE and KEY are set by each step.
  __init__(console, logger=None).
  Abstract _ask and _shown; _check (by default returns the answers) and _header(subtitle=None).
  answer(answers) -> WizardAnswers: writes the header; when KEY is in from_interview, runs _check, shows the value with the mark and asks "Keep it?"; otherwise it calls _ask. Ends with the line "Step n of 5 &lt;TITLE>: &lt;shown>".

The other names used: LanguagePack from hscaffold.packs.language_pack (describe() -> PackDescription with id, name and toolchains; commands(toolchain) -> List[ToolchainCommand] with arguments); Registry from hscaffold.registry.registry (names, get); RegistryKind from hscaffold.models.registry.enums; LanguageChoice from hscaffold.models.setup.language_choices.language_choice; WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers; SESetupNoPackError, SESetupToolchainUnknownError and SESetupInterviewAnswerInvalidError from hscaffold.modules.setup.exceptions; ChoicePrompt from hscaffold.terminal.prompts.choices.prompt_choice; MultipleChoicePrompt from hscaffold.terminal.prompts.choices.prompt_multiple_choice; ConfirmPrompt from hscaffold.terminal.prompts.prompt_confirm.

### <a id="k16"></a>K16: Project, Git host and project-management steps

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K07](#k07), [K13](#k13), [K14](#k14) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/projects/__init__.py`
- `src/hscaffold/modules/setup/projects/project_step.py`
- `src/hscaffold/modules/setup/git_hosts/__init__.py`
- `src/hscaffold/modules/setup/git_hosts/git_host_step.py`
- `src/hscaffold/modules/setup/management_tools/__init__.py`
- `src/hscaffold/modules/setup/management_tools/management_tool_step.py`

**Done when:** `uv run pytest tests/setup/projects tests/setup/git_hosts tests/setup/management_tools -n 2` passes, `uv run pytest tests/conventions -n 2` passes, and `uv run ruff check src/hscaffold/modules/setup` and `uv run mypy src` report nothing.

**Brief:**

Implement the project step, the Git host step and the project-management step exactly as the interface below pins them. Their validation reuses the models of P0 (`ProjectConfig`, `GitConfig`, `ProjectManagementConfig`): catch their `SEInvalid...Exception`, print the cause in a WARNING line under the field, and ask again.

Applies:
- [📝 UC-F1-01](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md#main-flow), step 6.
- [📝 UC-F1-03](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-03-choose-the-git-host-and-the-project-management-tool.md): main flow, alternative flows 2a, 4a and "Adapter not built yet", and error flows.
- [🖥️ S-F1-02](docs/specs/02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md#prompts-and-fields).
- [📏 BR-F1-06](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md): never ask for a token, and refuse a value that looks like one.
- [📏 BR-F1-02](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md) and [E-F1-01](docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md).
- [🔌 I-T01-03](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#operations).

The Git hosts and project-management tools offered are the values of the P0 models' enums. Each is marked when the registry holds no adapter for it, and still selectable: their adapters come in P4, an assumption of the plan.

Rules (AGENT.md): `match`/`case` on enums where you branch, each class its own logger, lazy logs that never hold a typed value, Google docstrings, the message-lines shape.

Interface (the tests and the code meet on it): hscaffold.modules.setup.projects.project_step:
  class ProjectStep(WizardStep), with NUMBER = 1, TITLE = "Project", KEY = "project"
    def __init__(self, console: TerminalConsole, folder: Path, logger: Optional[Logger] = None) -> None
    _ask(answers):
      Asks TextPrompt(console, "Project name", "project.name", default=folder.name) again, with a WARNING line holding the model's cause, until ProjectConfig accepts it (1 to 100 characters, stripped).
      Then asks TextPrompt(console, "One-line description", "project.description", default=""), at most 200 characters; empty gives None.
      Sets answers.project = ProjectConfig.
    _shown(answers): the name, followed by " - &lt;description>" when there is one.

hscaffold.modules.setup.git_hosts.git_host_step:
  class GitHostStep(WizardStep), with NUMBER = 3, TITLE = "Git host", KEY = "git"
    NOT_BUILT: ClassVar[str] = "(adapter arrives in a later release)"
    def __init__(self, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None
    _ask(answers):
      Writes one line per GitHost value, in enum order, followed by NOT_BUILT when registry.names(RegistryKind.GIT_HOST) does not hold it.
      Asks ChoicePrompt(console, "Which Git host?", "git.host", choices=&lt;GitHost values>, default=&lt;first GitHost member>). A host without an adapter is still taken, and an INFORMATION line says its adapter and CI file arrive in a later release.
      Then asks TextPrompt "Main branch" (default "main", answer_from "git.main-branch") and "Development branch" (default "develop", answer_from "git.development-branch"), again with the model's rule while GitConfig refuses them (no spaces, no "..", not empty, the two different).
      Sets answers.git = GitConfig.
    _shown(answers): the host and the two branches.

hscaffold.modules.setup.management_tools.management_tool_step:
  class ManagementToolStep(WizardStep), with NUMBER = 3, TITLE = "Project management", KEY = "project-management"
    DEFAULT_TOOLS: ClassVar[Dict[GitHost, ProjectManagementTool]] = {GitHost.GITHUB: ProjectManagementTool.GITHUB_PROJECTS, GitHost.GITLAB: ProjectManagementTool.GITLAB, GitHost.BITBUCKET: ProjectManagementTool.JIRA, GitHost.PLAIN: ProjectManagementTool.NONE}
    PLAIN_TOOLS: ClassVar[Tuple[ProjectManagementTool, ...]] = (ProjectManagementTool.JIRA, ProjectManagementTool.NONE)
    SITE_TOOLS: ClassVar[Tuple[ProjectManagementTool, ...]] = (ProjectManagementTool.JIRA,)
    NOT_BUILT: ClassVar[str] = "(adapter arrives in a later release)"
    TOKEN_REFUSED: ClassVar[str] = "Tokens are never saved to harness.yaml."
    def __init__(self, console: TerminalConsole, registry: Registry, tokens: Optional[TokenCheck] = None, logger: Optional[Logger] = None) -> None   (tokens is TokenCheck() when None)
    _ask(answers):
      The choices are every ProjectManagementTool value, or PLAIN_TOOLS when answers.git.host is GitHost.PLAIN. Each is followed by NOT_BUILT when registry.names(RegistryKind.PM_TOOL) does not hold it; NONE needs no adapter.
      Asks ChoicePrompt(console, "Which project-management tool?", "project-management.tool", choices=..., default=DEFAULT_TOOLS[answers.git.host], or ProjectManagementTool.GITHUB_PROJECTS when answers.git is None).
      For a SITE_TOOLS tool, asks TextPrompt "Site address" (answer_from "project-management.site") and "Project key" (answer_from "project-management.project"). A value that TokenCheck.looks_like_token accepts is refused with a WARNING line holding TOKEN_REFUSED, and asked again. A site the model refuses (not an http or https address) is refused with the model's rule and an example, and asked again.
      Then writes an INFORMATION line saying credentials are kept in the operating system's keyring, or read from environment variables, when the adapters first need them.
      Sets answers.project_management = ProjectManagementConfig.
    _shown(answers): the tool, with its site and project when set.

WizardStep, from hscaffold.modules.setup.steps.step, is the shared base:
  STEP_COUNT = 5; FROM_INTERVIEW = "[from the interview]"; NUMBER, TITLE and KEY are set by each step.
  __init__(console, logger=None).
  Abstract _ask and _shown; _check (by default returns the answers) and _header(subtitle=None).
  answer(answers) -> WizardAnswers: writes the header; when KEY is in from_interview, runs _check, shows the value with the mark and asks "Keep it?"; otherwise it calls _ask. Ends with the line "Step n of 5 &lt;TITLE>: &lt;shown>".

The other names used: WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers; ProjectConfig, GitConfig and ProjectManagementConfig of hscaffold.models.config (project.project_config, git.git_config, project_management.project_management_config); GitHost from hscaffold.models.config.git.enums; ProjectManagementTool from hscaffold.models.config.project_management.enums; TokenCheck from hscaffold.modules.setup.tokens.token_check (looks_like_token(value) -> bool); Registry from hscaffold.registry.registry; RegistryKind from hscaffold.models.registry.enums; TextPrompt from hscaffold.terminal.prompts.prompt_text; ChoicePrompt from hscaffold.terminal.prompts.choices.prompt_choice.

### <a id="k17"></a>K17: AI coding tools step and modules step

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K08](#k08), [K14](#k14) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/ai_tools/__init__.py`
- `src/hscaffold/modules/setup/ai_tools/ai_tool_step.py`
- `src/hscaffold/modules/setup/modules/__init__.py`
- `src/hscaffold/modules/setup/modules/module_step.py`

**Done when:** `uv run pytest tests/setup/ai_tools tests/setup/modules -n 2` passes, `uv run pytest tests/conventions -n 2` passes, and `uv run ruff check src/hscaffold/modules/setup` and `uv run mypy src` report nothing.

**Brief:**

Implement the AI coding tools step and the modules step exactly as the interface below pins them. The AI coding tools listed are the adapters the registry holds, first-party and third-party alike.

Applies:
- [📝 UC-F1-04](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-04-choose-the-ai-coding-tools-and-their-scope.md): main flow steps 1 to 5, alternative flows 2a, 2b, 2c and 3a, and error flow 2.
- [📝 UC-F1-05](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-05-choose-the-modules.md): main flow steps 1 to 5 and alternative flows 1a, 3a and 3b.
- [🖥️ S-F1-02](docs/specs/02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md): the AI coding tools mock-up and the Not available state.
- [📏 BR-F1-02](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md) and [E-F1-01](docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md): `ai-tools` and `modules`.
- [🔌 I-T01-03](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#operations).
- [Maintainability](docs/specs/05-non-functional/maintainability.md#measure).

Notes:
- `ModuleStep.BUILT_MODULES` is empty in P2, because no module's phase is built yet. Every module is then shown `(not available yet)` and held false, as TICKET.md and UC-F1-05 1a state; the ticket that builds a module adds it.
- The module names come from `ModulesConfig`'s fields, not from a list in the step.

Rules (AGENT.md):
- Registry errors are caught by type, named in a WARNING line and left out.
- The registry's classes are built with no argument.
- `match`/`case` on `AiToolScope`.
- Each class its own logger, lazy logs, Google docstrings.

Interface (the tests and the code meet on it): hscaffold.modules.setup.ai_tools.ai_tool_step:
  class AiToolStep(WizardStep), with NUMBER = 4, TITLE = "AI coding tools", KEY = "ai-tools"
    STAYS_IN_PROJECT: ClassVar[str] = "Specifications, the rule index, hooks and CI always stay in the project."
    def __init__(self, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None
    def adapters(self) -> List[AiToolAdapter]
      Returns one instance per name of registry.names(RegistryKind.AI_TOOL), each loaded with registry.get and built with no argument. One that fails with a registry error (hscaffold.registry.exceptions) is named in a WARNING line and left out.
    _ask(answers):
      1. Raises SESetupNoAiToolError when adapters() is empty.
      2. Writes one line per adapter: its DISPLAY_NAME, its scopes from scopes() ("project or global", or "project"), and "found: &lt;version>" or "not found" from check_available().
      3. Asks MultipleChoicePrompt(answer_from "ai-tools"), whose defaults are the adapters found installed. No tool is accepted only after a ConfirmPrompt.
      4. For each chosen adapter whose scopes() hold both AiToolScope.PROJECT and AiToolScope.GLOBAL, asks ChoicePrompt(console, "&lt;DISPLAY_NAME> scope", "ai-tools[].scope", choices=["project", "global"], default="project"). A project-only adapter is not asked and gets AiToolScope.PROJECT.
      5. For a global choice, writes the adapter's global root and STAYS_IN_PROJECT.
      6. For each chosen adapter, writes one WARNING line per lacks() entry.
      Sets answers.ai_tools = [AiToolConfig(id=&lt;adapter ID>, scope=&lt;scope>)] in the order listed.
    _shown(answers): each chosen tool with its scope, or "none".

hscaffold.modules.setup.modules.module_step:
  class ModuleStep(WizardStep), with NUMBER = 5, TITLE = "Modules", KEY = "modules"
    BUILT_MODULES: ClassVar[Tuple[str, ...]] = ()   the modules the engine has built; P2 builds none
    NOT_BUILT: ClassVar[str] = "(not available yet)"
    MODULE_HELP: ClassVar[Dict[str, str]] = {"tickets": "Tickets, plan and run.", "specs": "Specifications and retro-specs.", "board": "Board, GitFlow and release.", "rules": "Rules and enforcement.", "qa": "QA persona fleet."}
    REQUIRES: ClassVar[Tuple[Tuple[str, str], ...]] = (("board", "tickets"), ("tickets", "rules"))
    def __init__(self, console: TerminalConsole, built_modules: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None   (BUILT_MODULES when None)
    _ask(answers):
      1. Writes one line per field of ModulesConfig, in its order, with its MODULE_HELP, followed by NOT_BUILT for a module not built.
      2. Asks MultipleChoicePrompt(answer_from "modules") over the built modules only. Its defaults are the built ones that ModulesConfig() switches on.
      3. Applies REQUIRES: a chosen module switches on the module it needs when that one is built, or is switched off when it is not. Writes one INFORMATION line per module switched.
      4. A module not built stays False.
      5. When answers.project_management is set, its tool is ProjectManagementTool.NONE and board is on, writes an INFORMATION line that the board keeps its state in the repository only.
      Sets answers.modules = ModulesConfig(...).
    _shown(answers): the modules switched on, or "none".

WizardStep, from hscaffold.modules.setup.steps.step, is the shared base:
  STEP_COUNT = 5; FROM_INTERVIEW = "[from the interview]"; NUMBER, TITLE and KEY are set by each step.
  __init__(console, logger=None).
  Abstract _ask and _shown; _check (by default returns the answers) and _header(subtitle=None).
  answer(answers) -> WizardAnswers: writes the header; when KEY is in from_interview, runs _check, shows the value with the mark and asks "Keep it?"; otherwise it calls _ask. Ends with the line "Step n of 5 &lt;TITLE>: &lt;shown>".

The other names used: AiToolAdapter from hscaffold.adapters.ai.ai_tool (ID, DISPLAY_NAME, scopes() -> List[ScopeSpec] with name and root, check_available() -> ToolAvailability with installed and version, lacks()); AiToolConfig from hscaffold.models.config.ai_tools.ai_tool_config; AiToolScope from hscaffold.models.config.ai_tools.enums; ModulesConfig from hscaffold.models.config.modules.modules_config; ProjectManagementTool from hscaffold.models.config.project_management.enums; WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers; SESetupNoAiToolError from hscaffold.modules.setup.exceptions; Registry from hscaffold.registry.registry; RegistryKind from hscaffold.models.registry.enums.

### <a id="k18"></a>K18: SetupWizard: the init flow from the welcome screen to the modules step

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K09](#k09), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17) | [K19](#k19), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/wizards/__init__.py`
- `src/hscaffold/modules/setup/wizards/wizard.py`

**Done when:** `uv run pytest tests/setup/wizards -n 2` passes, `uv run pytest tests/setup -n 2` passes, `uv run pytest tests/conventions -n 2` passes, and `uv run ruff check src/hscaffold/modules/setup` and `uv run mypy src` report nothing.

**Brief:**

Implement `SetupWizard`, the flow of `hscaffold init` that `InitCommand` calls, exactly as the interface below pins it.

What it does: the terminal check, then the welcome screen with the machine check, then the folder check before any question, then the interview answers, then the six steps in order, holding the answers in memory. It writes no file, and Ctrl+C gives exit code 130.

Applies:
- [📝 UC-F1-01](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md): the flowchart order and the error flows.
- [🖥️ S-F1-01](docs/specs/02-functional/f01-project-setup/screens/s-f1-01-welcome-and-machine-check.md) and [S-F1-02](docs/specs/02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md).
- [📏 BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md) and [BR-F1-04](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md).
- [📏 BR-F11-07](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md).
- [📌 REQ-T09-02](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md).
- [📜 D12](docs/specs/06-decisions/product/d12-wizard-and-configuration-file.md) and [D39](docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md).
- [📝 UC-F1-02](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md) to [UC-F1-05](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-05-choose-the-modules.md).
- [Repository layout](docs/specs/03-technical/repository-layout.md#rules-of-the-layout): `modules/setup/` holds the wizard.

Rules (AGENT.md):
- The class does not subclass `Runnable` and has no `run`, `start` or `stop` method: like the lifecycle flows (`Doctor.doctor()`), its public method is `init()`.
- Catch `KeyboardInterrupt` only, at the top of `init`.
- Each class its own logger, lazy logs, Google docstrings. Build the steps in `src/` without passing a logger.

Interface (the tests and the code meet on it): hscaffold.modules.setup.wizards.wizard:
  class SetupWizard
    CANCELLED_LINE: ClassVar[str] = "Setup cancelled. Nothing was written."
    def __init__(self, folder: Optional[Path] = None, version: str = "", registry: Optional[Registry] = None, console: Optional[TerminalConsole] = None, environment: Optional[Mapping[str, str]] = None, built_modules: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None
      folder is Path.cwd() when None; registry is Registry() when None; console is TerminalConsole() when None; environment is os.environ when None and is passed to MachineCheck and LanguageStep; built_modules is passed to ModuleStep.
    answers: WizardAnswers, which is WizardAnswers() until init() has run, then the answers held in memory.
    def init(self) -> ExitCode
      1. Raises SESetupNoTerminalError (EXIT_CODE ExitCode.USAGE) when console.probe.is_interactive() is False, before anything else and with nothing asked or written.
      2. Calls WelcomeScreen(console).show(version, MachineCheck(folder, console.probe, environment).check()), then MachineCheck.require, which raises SESetupGitMissingError or SESetupFolderUnwritableError.
      3. Calls FolderCheck().check(folder), which raises SESetupFolderAlreadySetUpError or SESetupFolderHoldsProjectError before any question. Then WelcomeScreen.show_folder(result) and WelcomeScreen.wait().
      4. Calls InterviewAnswers().read(folder), which raises SESetupInterviewAnswerInvalidError (exit code 2).
      5. Calls answer() of ProjectStep(console, folder), LanguageStep(console, registry, environment=environment), GitHostStep(console, registry), ManagementToolStep(console, registry), AiToolStep(console, registry) and ModuleStep(console, built_modules), in this order, each on the answers the previous one returned.
      6. Returns ExitCode.SUCCESS with self.answers set, and writes no file: the summary and harness.yaml come with T2.06.
      A KeyboardInterrupt at any point writes CANCELLED_LINE and returns ExitCode.CANCELLED (130).

hscaffold.commands.init.init:
  class InitCommand(LifecycleCommand), where LifecycleCommand from hscaffold.commands.lifecycle gives register(app), the abstract callback() and _leave(ctx, code)
    NAME: ClassVar[str] = "init"
    HELP: ClassVar[str] = "Set up the harness and the skeleton of a new project."
    FOLDER_HELP: ClassVar[str] = "Folder of the new project, the current folder when omitted."
    def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None
    def callback(self) -> Callable[..., None]: returns self.init
    def init(self, ctx: typer.Context, folder: Annotated[Optional[Path], typer.Argument(help=InitCommand.FOLDER_HELP)] = None) -> None
      Calls SetupWizard(folder, self.version.read()).init() and leaves with its code through _leave. It holds no branch, loop, try, with or comprehension.
  hscaffold.commands.hscaffold.HscaffoldCommand.application() registers InitCommand(version=self.version) beside upgrade, uninstall and doctor. An SE exception the wizard raises reaches ErrorReport.guard, which prints its cause and action and exits with its EXIT_CODE.

The other names used: WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers (languages: List[LanguageChoice], whose entry() gives the harness.yaml entry); ExitCode from hscaffold.exceptions.enums (CANCELLED = 130, FAILURE = 1, SUCCESS = 0, USAGE = 2); the errors SESetupNoTerminalError, SESetupGitMissingError, SESetupFolderUnwritableError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError and SESetupInterviewAnswerInvalidError from hscaffold.modules.setup.exceptions; Registry from hscaffold.registry.registry; TerminalConsole from hscaffold.terminal.consoles.console; PackageVersion from hscaffold.terminal.package_version.

### <a id="k19"></a>K19: InitCommand in commands/init/ and its registration in hscaffold

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 7 | [K09](#k09), [K18](#k18) | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/commands/init/__init__.py`
- `src/hscaffold/commands/init/init.py`
- `src/hscaffold/commands/hscaffold.py`

**Done when:** `uv run pytest tests/setup/commands tests/commands -n 2` passes, `uv run pytest tests/conventions -n 2` passes, `uv run hscaffold --help` lists `init`, and `uv run ruff check src/hscaffold/commands` and `uv run mypy src` report nothing.

**Brief:**

Create the `hscaffold init [FOLDER]` command class and register it, exactly as the interface below pins it. `src/hscaffold/commands/` already holds five Python files, its limit, so the new class goes in the sub-folder `commands/init/` (entity `init`, file `init.py`). The existing files stay where they are.

`InitCommand` subclasses `LifecycleCommand` because it shares `register` and `callback` with the other command classes (AGENT.md: classes that share a public method name share a base class). It holds no logic: no branch, loop, `try`, `with` or comprehension, as the `command-logic` convention test checks. It calls `SetupWizard` and leaves with its exit code.

Applies:
- [Repository layout](docs/specs/03-technical/repository-layout.md#rules-of-the-layout): `commands/` holds no logic, and each command class calls a module.
- [📝 UC-F1-01](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md#commands-and-configuration): `hscaffold init [FOLDER]`, the current folder by default.
- [📌 REQ-T09-02](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md).
- [📏 BR-F1-04](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md).
- [📜 D12](docs/specs/06-decisions/product/d12-wizard-and-configuration-file.md).

The `--config` option is T2.08's. Typer is imported only in `commands/`. Keep `HscaffoldCommand` free of logic, adding only the registration line.

Interface (the tests and the code meet on it): hscaffold.modules.setup.wizards.wizard:
  class SetupWizard
    CANCELLED_LINE: ClassVar[str] = "Setup cancelled. Nothing was written."
    def __init__(self, folder: Optional[Path] = None, version: str = "", registry: Optional[Registry] = None, console: Optional[TerminalConsole] = None, environment: Optional[Mapping[str, str]] = None, built_modules: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None
      folder is Path.cwd() when None; registry is Registry() when None; console is TerminalConsole() when None; environment is os.environ when None and is passed to MachineCheck and LanguageStep; built_modules is passed to ModuleStep.
    answers: WizardAnswers, which is WizardAnswers() until init() has run, then the answers held in memory.
    def init(self) -> ExitCode
      1. Raises SESetupNoTerminalError (EXIT_CODE ExitCode.USAGE) when console.probe.is_interactive() is False, before anything else and with nothing asked or written.
      2. Calls WelcomeScreen(console).show(version, MachineCheck(folder, console.probe, environment).check()), then MachineCheck.require, which raises SESetupGitMissingError or SESetupFolderUnwritableError.
      3. Calls FolderCheck().check(folder), which raises SESetupFolderAlreadySetUpError or SESetupFolderHoldsProjectError before any question. Then WelcomeScreen.show_folder(result) and WelcomeScreen.wait().
      4. Calls InterviewAnswers().read(folder), which raises SESetupInterviewAnswerInvalidError (exit code 2).
      5. Calls answer() of ProjectStep(console, folder), LanguageStep(console, registry, environment=environment), GitHostStep(console, registry), ManagementToolStep(console, registry), AiToolStep(console, registry) and ModuleStep(console, built_modules), in this order, each on the answers the previous one returned.
      6. Returns ExitCode.SUCCESS with self.answers set, and writes no file: the summary and harness.yaml come with T2.06.
      A KeyboardInterrupt at any point writes CANCELLED_LINE and returns ExitCode.CANCELLED (130).

hscaffold.commands.init.init:
  class InitCommand(LifecycleCommand), where LifecycleCommand from hscaffold.commands.lifecycle gives register(app), the abstract callback() and _leave(ctx, code)
    NAME: ClassVar[str] = "init"
    HELP: ClassVar[str] = "Set up the harness and the skeleton of a new project."
    FOLDER_HELP: ClassVar[str] = "Folder of the new project, the current folder when omitted."
    def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None
    def callback(self) -> Callable[..., None]: returns self.init
    def init(self, ctx: typer.Context, folder: Annotated[Optional[Path], typer.Argument(help=InitCommand.FOLDER_HELP)] = None) -> None
      Calls SetupWizard(folder, self.version.read()).init() and leaves with its code through _leave. It holds no branch, loop, try, with or comprehension.
  hscaffold.commands.hscaffold.HscaffoldCommand.application() registers InitCommand(version=self.version) beside upgrade, uninstall and doctor. An SE exception the wizard raises reaches ErrorReport.guard, which prints its cause and action and exits with its EXIT_CODE.

The other names used: WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers (languages: List[LanguageChoice], whose entry() gives the harness.yaml entry); ExitCode from hscaffold.exceptions.enums (CANCELLED = 130, FAILURE = 1, SUCCESS = 0, USAGE = 2); the errors SESetupNoTerminalError, SESetupGitMissingError, SESetupFolderUnwritableError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError and SESetupInterviewAnswerInvalidError from hscaffold.modules.setup.exceptions; Registry from hscaffold.registry.registry; TerminalConsole from hscaffold.terminal.consoles.console; PackageVersion from hscaffold.terminal.package_version.

### <a id="k20"></a>K20: README of src/hscaffold/modules/setup with its graph

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K18](#k18) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/README.md`
- `src/hscaffold/modules/setup/.graphify/graph.svg`
- `src/hscaffold/modules/setup/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/modules/setup` prints nothing.

**Brief:**

Rewrite `src/hscaffold/modules/setup/README.md` for the wizard this ticket builds, in the shape of the root README (the `readme` skill in `.claude/skills/readme/`, TKT-29).

The README covers:
- What the folder does now: `SetupWizard`; the welcome screen with the machine and folder checks; the interview answers reused; the six steps and the toolchain question; the token check; the setup errors and their exit codes.
- How it works, in prose, with a Mermaid diagram of the flow: terminal check, welcome, machine check, folder check, interview answers, steps, answers held in memory, nothing written.
- How it is used: `hscaffold init [FOLDER]`.
- What comes next: the summary and `harness.yaml` (T2.06), generation (T2.07), replay (T2.08) and resume (T2.09).

Then draw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/modules/setup`.

Link: [UC-F1-01](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md), [UC-F1-02](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md), [UC-F1-03](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-03-choose-the-git-host-and-the-project-management-tool.md), [UC-F1-04](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-04-choose-the-ai-coding-tools-and-their-scope.md), [UC-F1-05](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-05-choose-the-modules.md), [S-F1-01](docs/specs/02-functional/f01-project-setup/screens/s-f1-01-welcome-and-machine-check.md), [S-F1-02](docs/specs/02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md), [BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), [BR-F1-04](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md), [BR-F11-07](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md), [D39](docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md), [Repository layout](docs/specs/03-technical/repository-layout.md).

Write in plain British English, with no em dash. Do not touch the container READMEs (`src/hscaffold/modules/README.md`, `src/hscaffold/README.md`), which the integration redraws.

### <a id="k21"></a>K21: README of src/hscaffold/commands with its graph

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 8 | [K19](#k19) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/commands/README.md`
- `src/hscaffold/commands/.graphify/graph.svg`
- `src/hscaffold/commands/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/commands` prints nothing.

**Brief:**

Update `src/hscaffold/commands/README.md` for the new `hscaffold init [FOLDER]` command. Cover:
- `InitCommand` in the sub-folder `commands/init/`, created because `commands/` reached its five files, and its registration in `HscaffoldCommand`.
- That it holds no logic and calls `SetupWizard` of `modules/setup/`.
- Its exit codes: 0, 1 for a folder that holds a project or a missing Git, 2 for no terminal or an invalid interview answer, and 130 on Ctrl+C.

Keep the root README's shape (the `readme` skill, TKT-29) and update the Mermaid diagram. Then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/commands`.

Link: [UC-F1-01](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md), [REQ-T09-02](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md), [BR-F1-04](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md), [Repository layout](docs/specs/03-technical/repository-layout.md#rules-of-the-layout).

Write in British English, with no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the setup models: CheckResult, CheckStatus, LanguageChoice, WizardAnswers",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/models/setup/check_results/test_check_result.py",
      "tests/models/setup/check_results/test_enums.py",
      "tests/models/setup/language_choices/test_language_choice.py",
      "tests/models/setup/wizard_answers/test_wizard_answers.py"
    ],
    "brief": "Write the tests of the new Pydantic models of `hscaffold.models.setup`, the in-memory holders of the wizard's answers and of the machine check, before the code exists. Pin them on the interface below exactly.\n\nApplies: [UC-F1-02](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md) (an entry is the pack id, or `{id, toolchain}` when the toolchain is not the default), [D39](docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md), [E-F1-01](docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md) (the keys), [BR-F11-07](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md) (`from_interview`), [S-F1-01](docs/specs/02-functional/f01-project-setup/screens/s-f1-01-welcome-and-machine-check.md) (a check result is a word: ok, warn, fail), [Repository layout](docs/specs/03-technical/repository-layout.md#rules-of-the-layout).\n\nRules (AGENT.md, Tests): each model gets a `Test<Model>` class with the six tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`, plus a good-value and a bad-value case for every field (`pytest.mark.parametrize`). Assert the specific exception (`pytest.raises(SELanguageChoiceInvalidToolchain)`), imported from the `exceptions` package. `test_enums.py` holds one `TestEnums` class for `CheckStatus`: values, `@unique`, kebab-case. Add `LanguageChoice` cases for `model_validate(\"python\")`, the `entry()` of a default and of a non-default toolchain, and a non-string, non-mapping entry refused. Add `WizardAnswers` cases for duplicate language ids, duplicate AI tool ids, and a `from_interview` key outside `INTERVIEW_KEYS`, each refused. No `__init__.py`, no `unittest.mock`.\n\nInterface (the tests and the code meet on it): Package hscaffold.models.setup (new). Its models import only hscaffold.models and hscaffold.exceptions, never log, are Pydantic, and have no @classmethod. Every exception takes (cause: str, action: str) from SEException, and SEInvalidModelException has EXIT_CODE = ExitCode.USAGE.\n\nhscaffold.models.setup.check_results.enums:\n  @unique class CheckStatus(StrEnum): FAIL = \"fail\"; OK = \"ok\"; WARN = \"warn\"\n\nhscaffold.models.setup.check_results.check_result:\n  class CheckResult(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    name: str              required, stripped, non-empty, else SECheckResultInvalidName\n    status: CheckStatus    required, a CheckStatus or its value, else SECheckResultInvalidStatus\n    detail: str = \"\"       a string, stripped, may be empty; None becomes \"\"; else SECheckResultInvalidDetail\n    required: bool = True  a bool only (an int is refused); None becomes True; else SECheckResultInvalidRequired\nhscaffold.models.setup.check_results.exceptions re-exports, in a sorted __all__, from check_result_exceptions.py: SEInvalidCheckResultException(SEInvalidModelException), and SECheckResultInvalidDetail, SECheckResultInvalidName, SECheckResultInvalidRequired and SECheckResultInvalidStatus, each a subclass of SEInvalidCheckResultException.\n\nhscaffold.models.setup.language_choices.language_choice:\n  class LanguageChoice(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    id: str                          required, stripped, non-empty, else SELanguageChoiceInvalidId\n    toolchain: Optional[str] = None  None means the pack's default (its first declared toolchain); else a stripped, non-empty string, else SELanguageChoiceInvalidToolchain\n    @model_validator(mode=\"before\") validate_entry: a str value becomes {\"id\": value}; a mapping passes; anything else raises SELanguageChoiceInvalidEntry\n    def entry(self) -> Union[str, Dict[str, str]]: the harness.yaml entry, the id when toolchain is None, else {\"id\": id, \"toolchain\": toolchain}\n  So LanguageChoice.model_validate(\"python\") == LanguageChoice(id=\"python\"), and LanguageChoice(id=\"typescript\", toolchain=\"npm\").entry() == {\"id\": \"typescript\", \"toolchain\": \"npm\"}.\nhscaffold.models.setup.language_choices.exceptions re-exports, in a sorted __all__, from language_choice_exceptions.py: SEInvalidLanguageChoiceException(SEInvalidModelException), and SELanguageChoiceInvalidEntry, SELanguageChoiceInvalidId and SELanguageChoiceInvalidToolchain, each a subclass of it.\n\nhscaffold.models.setup.wizard_answers.wizard_answers:\n  class WizardAnswers(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    INTERVIEW_KEYS: ClassVar[Tuple[str, ...]] = (\"project\", \"languages\", \"git\", \"project-management\", \"ai-tools\", \"modules\")\n    project: Optional[ProjectConfig] = None\n    languages: List[LanguageChoice] = []      None becomes []; the ids must be distinct, else SEWizardAnswersInvalidLanguages\n    git: Optional[GitConfig] = None\n    project_management: Optional[ProjectManagementConfig] = None\n    ai_tools: List[AiToolConfig] = []         None becomes []; the ids must be distinct, else SEWizardAnswersInvalidAiTools\n    modules: Optional[ModulesConfig] = None\n    from_interview: List[str] = []            None becomes []; distinct values, each in INTERVIEW_KEYS, else SEWizardAnswersInvalidFromInterview\n  The imports: ProjectConfig from hscaffold.models.config.project.project_config, GitConfig from hscaffold.models.config.git.git_config, ProjectManagementConfig from hscaffold.models.config.project_management.project_management_config, AiToolConfig from hscaffold.models.config.ai_tools.ai_tool_config, ModulesConfig from hscaffold.models.config.modules.modules_config, LanguageChoice from hscaffold.models.setup.language_choices.language_choice.\nhscaffold.models.setup.wizard_answers.exceptions re-exports, in a sorted __all__, from wizard_answers_exceptions.py: SEInvalidWizardAnswersException(SEInvalidModelException), and SEWizardAnswersInvalidAiTools, SEWizardAnswersInvalidFromInterview and SEWizardAnswersInvalidLanguages, each a subclass of it.",
    "done_when": "`uv run pytest --collect-only -q tests/models/setup` collects every test; the only collection errors allowed are imports of the `hscaffold.models.setup` modules pinned below, which are not written yet.",
    "interface": "Package hscaffold.models.setup (new). Its models import only hscaffold.models and hscaffold.exceptions, never log, are Pydantic, and have no @classmethod. Every exception takes (cause: str, action: str) from SEException, and SEInvalidModelException has EXIT_CODE = ExitCode.USAGE.\n\nhscaffold.models.setup.check_results.enums:\n  @unique class CheckStatus(StrEnum): FAIL = \"fail\"; OK = \"ok\"; WARN = \"warn\"\n\nhscaffold.models.setup.check_results.check_result:\n  class CheckResult(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    name: str              required, stripped, non-empty, else SECheckResultInvalidName\n    status: CheckStatus    required, a CheckStatus or its value, else SECheckResultInvalidStatus\n    detail: str = \"\"       a string, stripped, may be empty; None becomes \"\"; else SECheckResultInvalidDetail\n    required: bool = True  a bool only (an int is refused); None becomes True; else SECheckResultInvalidRequired\nhscaffold.models.setup.check_results.exceptions re-exports, in a sorted __all__, from check_result_exceptions.py: SEInvalidCheckResultException(SEInvalidModelException), and SECheckResultInvalidDetail, SECheckResultInvalidName, SECheckResultInvalidRequired and SECheckResultInvalidStatus, each a subclass of SEInvalidCheckResultException.\n\nhscaffold.models.setup.language_choices.language_choice:\n  class LanguageChoice(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    id: str                          required, stripped, non-empty, else SELanguageChoiceInvalidId\n    toolchain: Optional[str] = None  None means the pack's default (its first declared toolchain); else a stripped, non-empty string, else SELanguageChoiceInvalidToolchain\n    @model_validator(mode=\"before\") validate_entry: a str value becomes {\"id\": value}; a mapping passes; anything else raises SELanguageChoiceInvalidEntry\n    def entry(self) -> Union[str, Dict[str, str]]: the harness.yaml entry, the id when toolchain is None, else {\"id\": id, \"toolchain\": toolchain}\n  So LanguageChoice.model_validate(\"python\") == LanguageChoice(id=\"python\"), and LanguageChoice(id=\"typescript\", toolchain=\"npm\").entry() == {\"id\": \"typescript\", \"toolchain\": \"npm\"}.\nhscaffold.models.setup.language_choices.exceptions re-exports, in a sorted __all__, from language_choice_exceptions.py: SEInvalidLanguageChoiceException(SEInvalidModelException), and SELanguageChoiceInvalidEntry, SELanguageChoiceInvalidId and SELanguageChoiceInvalidToolchain, each a subclass of it.\n\nhscaffold.models.setup.wizard_answers.wizard_answers:\n  class WizardAnswers(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    INTERVIEW_KEYS: ClassVar[Tuple[str, ...]] = (\"project\", \"languages\", \"git\", \"project-management\", \"ai-tools\", \"modules\")\n    project: Optional[ProjectConfig] = None\n    languages: List[LanguageChoice] = []      None becomes []; the ids must be distinct, else SEWizardAnswersInvalidLanguages\n    git: Optional[GitConfig] = None\n    project_management: Optional[ProjectManagementConfig] = None\n    ai_tools: List[AiToolConfig] = []         None becomes []; the ids must be distinct, else SEWizardAnswersInvalidAiTools\n    modules: Optional[ModulesConfig] = None\n    from_interview: List[str] = []            None becomes []; distinct values, each in INTERVIEW_KEYS, else SEWizardAnswersInvalidFromInterview\n  The imports: ProjectConfig from hscaffold.models.config.project.project_config, GitConfig from hscaffold.models.config.git.git_config, ProjectManagementConfig from hscaffold.models.config.project_management.project_management_config, AiToolConfig from hscaffold.models.config.ai_tools.ai_tool_config, ModulesConfig from hscaffold.models.config.modules.modules_config, LanguageChoice from hscaffold.models.setup.language_choices.language_choice.\nhscaffold.models.setup.wizard_answers.exceptions re-exports, in a sorted __all__, from wizard_answers_exceptions.py: SEInvalidWizardAnswersException(SEInvalidModelException), and SEWizardAnswersInvalidAiTools, SEWizardAnswersInvalidFromInterview and SEWizardAnswersInvalidLanguages, each a subclass of it.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of HarnessConfigFile.read_data, the partial read of harness.yaml",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/config/test_harness_config_file.py"
    ],
    "brief": "Add tests to the existing `TestHarnessConfigFile` class in `tests/config/test_harness_config_file.py` for the new public method `read_data`. The wizard needs it to read, key by key, a partial `harness.yaml` that the requirements interview wrote before `init` (`load` refuses a file with missing keys).\n\nApplies: [BR-F11-07](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md), [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), [E-F1-01](docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md).\n\nCases, written in `tmp_path`:\n- A file holding only `git: {host: gitlab}` is returned as that mapping, with no `SEInvalidHarnessConfigException`.\n- An empty file gives `None`.\n- A missing path raises `SEHarnessFileMissing`.\n- A folder, or bytes that are not UTF-8, raise `SEHarnessFileUnreadable`.\n- Invalid YAML raises `SEHarnessFileUnparsable`.\n- The file is not changed.\n\nImport the exceptions from `hscaffold.config.exceptions`. Keep one test class per file, name tests as sentences, and use no mocks.\n\nInterface (the tests and the code meet on it): hscaffold.config.harness_config_file.HarnessConfigFile gains one public sync method, beside load, validate, dump and write, under \"Publicly Exposed Methods\":\n  def read_data(self, path: Path) -> JsonValue\n    Reads and parses harness.yaml without validating it against HarnessConfig, so that a partial file (the keys the requirements interview wrote) can be read key by key.\n    Returns: the parsed YAML, a dict for a mapping file and None for an empty file. The file is never changed.\n    Raises, as load does, from hscaffold.config.exceptions: SEHarnessFileMissing when the path does not exist; SEHarnessFileUnreadable when it is a folder, cannot be read or is not UTF-8; SEHarnessFileUnparsable when the YAML is invalid.\n    Logs the path at DEBUG, and never a value of the file.",
    "done_when": "`uv run pytest --collect-only -q tests/config/test_harness_config_file.py` collects; the new tests fail only because `read_data` does not exist yet.",
    "interface": "hscaffold.config.harness_config_file.HarnessConfigFile gains one public sync method, beside load, validate, dump and write, under \"Publicly Exposed Methods\":\n  def read_data(self, path: Path) -> JsonValue\n    Reads and parses harness.yaml without validating it against HarnessConfig, so that a partial file (the keys the requirements interview wrote) can be read key by key.\n    Returns: the parsed YAML, a dict for a mapping file and None for an empty file. The file is never changed.\n    Raises, as load does, from hscaffold.config.exceptions: SEHarnessFileMissing when the path does not exist; SEHarnessFileUnreadable when it is a folder, cannot be read or is not UTF-8; SEHarnessFileUnparsable when the YAML is invalid.\n    Logs the path at DEBUG, and never a value of the file.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of ExitCode.CANCELLED (130)",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/exceptions/test_enums.py"
    ],
    "brief": "Extend the `TestEnums` class of `tests/exceptions/test_enums.py` so that it requires the new member `ExitCode.CANCELLED == 130`, with the existing members unchanged and the enum still `@unique`. The wizard returns it when the person presses Ctrl+C: \"Setup cancelled. Nothing was written.\" and exit code 130.\n\nApplies: [UC-F1-01](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md#error-flows) (Ctrl+C, exit code 130, Proposed, taken as written as TICKET.md assumes) and [S-F1-01](docs/specs/02-functional/f01-project-setup/screens/s-f1-01-welcome-and-machine-check.md#actions).\n\nInterface (the tests and the code meet on it): hscaffold.exceptions.enums.ExitCode(IntEnum) gains CANCELLED = 130, documented under Attributes: as \"The person cancelled the command with Ctrl+C, and nothing was written.\" FAILURE = 1, SUCCESS = 0 and USAGE = 2 are unchanged, and @unique is kept.",
    "done_when": "`uv run pytest --collect-only -q tests/exceptions/test_enums.py` collects; the new case fails only because the member is missing.",
    "interface": "hscaffold.exceptions.enums.ExitCode(IntEnum) gains CANCELLED = 130, documented under Attributes: as \"The person cancelled the command with Ctrl+C, and nothing was written.\" FAILURE = 1, SUCCESS = 0 and USAGE = 2 are unchanged, and @unique is kept.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the setup errors, the folder check, the machine check, the welcome screen and the token check",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/exceptions/test_setup_errors.py",
      "tests/setup/folders/test_folder_check.py",
      "tests/setup/machines/test_machine_check.py",
      "tests/setup/welcomes/test_welcome_screen.py",
      "tests/setup/tokens/test_token_check.py"
    ],
    "brief": "Write the tests of the first screen of `hscaffold init` and its checks, pinned on the interface below.\n\nApplies:\n- [S-F1-01 Welcome and machine check](docs/specs/02-functional/f01-project-setup/screens/s-f1-01-welcome-and-machine-check.md): the mock-up, the states, and the words ok, warn and fail.\n- [UC-F1-01](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md#main-flow): the OS, the terminal, git and write access; \"Git was not found. Install Git, then run `hscaffold init` again.\"\n- [BR-F1-04](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md#examples): every row of its Examples table but `--config` and the unfinished setup state, which come with T2.08 and T2.09.\n- [BR-F1-06](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md): a value that is a token.\n- [BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md): the checks write nothing; assert the folder is unchanged.\n- [Accessibility](docs/specs/05-non-functional/accessibility.md#measure): a result is a word, and no escape code is printed under NO_COLOR.\n\nHow to test:\n- Build consoles with the real `TerminalConsole` over `tests.lifecycle.tty.TtyProbe` (import it by its full path), and read `probe.output`.\n- Test git missing with `MachineCheck(..., environment={\"PATH\": \"\"})`. Test an unwritable folder with `chmod` in `tmp_path`, skipped when running as root or on Windows.\n- Test the manifest refusal with a file at `ManifestFile.FOLDER_NAME/ManifestFile.FILE_NAME` (from `hscaffold.managed.manifests.manifest_file`).\n- `test_setup_errors.py` checks each class's base and `EXIT_CODE`, and the sorted `__all__` of the package.\n- `TokenCheck` takes good and bad values by parametrize: `ghp_...`, `glpat-...`, a 40-character mixed word, `https://acme.atlassian.net`, `ACME` and an empty value.\n- One `Test<Subject>` class per file, no `__init__.py`, no mocks.\n\nInterface (the tests and the code meet on it): hscaffold.modules.setup.exceptions is a package whose __init__ re-exports, in a sorted __all__, from setup_errors.py (base class first). Every class takes (cause: str, action: str) from SEException:\n  class SESetupError(SEError), EXIT_CODE = ExitCode.FAILURE\n  class SESetupFolderAlreadySetUpError(SESetupError), FAILURE: the folder holds the manifest of a finished setup; the action names `hscaffold upgrade`\n  class SESetupFolderHoldsProjectError(SESetupError), FAILURE: the cause names the folder and the entry found; the action names `hscaffold adopt`\n  class SESetupFolderUnwritableError(SESetupError), FAILURE: names the folder\n  class SESetupGitMissingError(SESetupError), FAILURE: cause \"Git was not found.\", action \"Install Git, then run `hscaffold init` again.\"\n  class SESetupInterviewAnswerInvalidError(SESetupError), EXIT_CODE = ExitCode.USAGE\n  class SESetupNoAiToolError(SESetupError), FAILURE: no AI coding tool adapter is installed\n  class SESetupNoPackError(SESetupError), FAILURE: cause \"No pack installed.\", action \"Install one, then run `hscaffold init` again.\"\n  class SESetupNoTerminalError(SESetupError), EXIT_CODE = ExitCode.USAGE: cause \"No terminal found.\", action \"Give `--config harness.yaml`.\"\n  class SESetupToolchainUnknownError(SESetupError), EXIT_CODE = ExitCode.USAGE: names the pack, the toolchain and every declared toolchain\n\nhscaffold.modules.setup.folders.folder_check:\n  class FolderCheck\n    IGNORED_NAMES: ClassVar[FrozenSet[str]] = frozenset({\".git\", \".DS_Store\", \"Thumbs.db\"})\n    INTERVIEW_NAMES: ClassVar[FrozenSet[str]] = frozenset({\"INTERVIEW.md\", \"harness.yaml\"})\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def check(self, folder: Path) -> CheckResult\n      Returns CheckResult(name=\"Folder\", status=CheckStatus.OK, detail=<text naming the folder>) for a folder that does not exist, an empty one, or one holding only IGNORED_NAMES and INTERVIEW_NAMES entries.\n      Raises SESetupFolderAlreadySetUpError when the manifest (ManifestFile.FOLDER_NAME / ManifestFile.FILE_NAME, from hscaffold.managed.manifests.manifest_file) exists. Raises SESetupFolderHoldsProjectError otherwise, naming the folder and the first other entry, in sorted order (a lone README.md counts).\n      Reads only and writes nothing.\n\nhscaffold.modules.setup.machines.machine_check:\n  class MachineCheck\n    GIT_EXECUTABLE: ClassVar[str] = \"git\"\n    VERSION_TIMEOUT_S: ClassVar[int] = 10\n    def __init__(self, folder: Path, probe: ModeProbe, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None\n      environment is os.environ when None, and its PATH is where git is looked up.\n    def check(self) -> List[CheckResult]\n      Returns four results, all required=True, in this order and with these names:\n        \"Operating system\": OK, the system, its release and the machine.\n        \"Terminal\": OK, interactive or not, the width and colour or plain, read from the probe.\n        \"Git\": OK with the version read from `git --version`, or FAIL with detail \"not found\" when git is not on PATH.\n        \"Write access\": OK naming the folder, or FAIL when the folder (or its nearest existing parent, when it does not exist yet) is not writable.\n      Never raises, and writes nothing.\n    def require(self, results: Sequence[CheckResult]) -> None\n      Raises SESetupGitMissingError when \"Git\" failed, and SESetupFolderUnwritableError naming the folder when \"Write access\" failed. Returns when no required result failed.\n\nhscaffold.modules.setup.welcomes.welcome_screen:\n  class WelcomeScreen\n    TITLE: ClassVar[str] = \"Harness-Scaffold project setup\"\n    START_LINE: ClassVar[str] = \"Press Enter to start, Ctrl+C to cancel.\"\n    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    def show(self, version: str, results: Sequence[CheckResult]) -> None\n      Writes a header with \"hscaffold <version>\" and TITLE, then the lines \"Set up the harness and the skeleton of a new project.\" and \"Nothing is written until you confirm the summary.\", then \"Machine check\" and one line per result: its word (ok, warn or fail), its name and its detail. The line kind is chosen with match/case: OK is LineKind.DONE, WARN is LineKind.WARNING, FAIL is LineKind.FAILED.\n    def show_folder(self, result: CheckResult) -> None\n      Writes \"Folder check\" and the result's line.\n    def wait(self) -> None\n      Writes START_LINE and reads one line through console.read.\n\nhscaffold.modules.setup.tokens.token_check:\n  class TokenCheck\n    TOKEN_PREFIXES: ClassVar[Tuple[str, ...]] = (\"ghp_\", \"gho_\", \"ghu_\", \"ghs_\", \"ghr_\", \"github_pat_\", \"glpat-\", \"xoxb-\", \"xoxp-\", \"ATATT\")\n    TOKEN_CHARS_MIN: ClassVar[int] = 32\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def looks_like_token(self, value: str) -> bool\n      True when the stripped value starts with one of TOKEN_PREFIXES, or is one word of at least TOKEN_CHARS_MIN characters, made only of letters, digits, \"_\" and \"-\", holding both letters and digits.\n      False for an address holding \"://\", for an empty value, and for a short project key such as \"ACME\".\n\nThe other names used: CheckResult from hscaffold.models.setup.check_results.check_result; CheckStatus from hscaffold.models.setup.check_results.enums; ModeProbe from hscaffold.terminal.modes.mode; TerminalConsole from hscaffold.terminal.consoles.console; LineKind from hscaffold.terminal.themes.enums; ExitCode from hscaffold.exceptions.enums.",
    "done_when": "`uv run pytest --collect-only -q tests/setup/exceptions tests/setup/folders tests/setup/machines tests/setup/welcomes tests/setup/tokens` collects; the only errors allowed are imports of the pinned `hscaffold.modules.setup` and `hscaffold.models.setup` modules not written yet.",
    "interface": "hscaffold.modules.setup.exceptions is a package whose __init__ re-exports, in a sorted __all__, from setup_errors.py (base class first). Every class takes (cause: str, action: str) from SEException:\n  class SESetupError(SEError), EXIT_CODE = ExitCode.FAILURE\n  class SESetupFolderAlreadySetUpError(SESetupError), FAILURE: the folder holds the manifest of a finished setup; the action names `hscaffold upgrade`\n  class SESetupFolderHoldsProjectError(SESetupError), FAILURE: the cause names the folder and the entry found; the action names `hscaffold adopt`\n  class SESetupFolderUnwritableError(SESetupError), FAILURE: names the folder\n  class SESetupGitMissingError(SESetupError), FAILURE: cause \"Git was not found.\", action \"Install Git, then run `hscaffold init` again.\"\n  class SESetupInterviewAnswerInvalidError(SESetupError), EXIT_CODE = ExitCode.USAGE\n  class SESetupNoAiToolError(SESetupError), FAILURE: no AI coding tool adapter is installed\n  class SESetupNoPackError(SESetupError), FAILURE: cause \"No pack installed.\", action \"Install one, then run `hscaffold init` again.\"\n  class SESetupNoTerminalError(SESetupError), EXIT_CODE = ExitCode.USAGE: cause \"No terminal found.\", action \"Give `--config harness.yaml`.\"\n  class SESetupToolchainUnknownError(SESetupError), EXIT_CODE = ExitCode.USAGE: names the pack, the toolchain and every declared toolchain\n\nhscaffold.modules.setup.folders.folder_check:\n  class FolderCheck\n    IGNORED_NAMES: ClassVar[FrozenSet[str]] = frozenset({\".git\", \".DS_Store\", \"Thumbs.db\"})\n    INTERVIEW_NAMES: ClassVar[FrozenSet[str]] = frozenset({\"INTERVIEW.md\", \"harness.yaml\"})\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def check(self, folder: Path) -> CheckResult\n      Returns CheckResult(name=\"Folder\", status=CheckStatus.OK, detail=<text naming the folder>) for a folder that does not exist, an empty one, or one holding only IGNORED_NAMES and INTERVIEW_NAMES entries.\n      Raises SESetupFolderAlreadySetUpError when the manifest (ManifestFile.FOLDER_NAME / ManifestFile.FILE_NAME, from hscaffold.managed.manifests.manifest_file) exists. Raises SESetupFolderHoldsProjectError otherwise, naming the folder and the first other entry, in sorted order (a lone README.md counts).\n      Reads only and writes nothing.\n\nhscaffold.modules.setup.machines.machine_check:\n  class MachineCheck\n    GIT_EXECUTABLE: ClassVar[str] = \"git\"\n    VERSION_TIMEOUT_S: ClassVar[int] = 10\n    def __init__(self, folder: Path, probe: ModeProbe, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None\n      environment is os.environ when None, and its PATH is where git is looked up.\n    def check(self) -> List[CheckResult]\n      Returns four results, all required=True, in this order and with these names:\n        \"Operating system\": OK, the system, its release and the machine.\n        \"Terminal\": OK, interactive or not, the width and colour or plain, read from the probe.\n        \"Git\": OK with the version read from `git --version`, or FAIL with detail \"not found\" when git is not on PATH.\n        \"Write access\": OK naming the folder, or FAIL when the folder (or its nearest existing parent, when it does not exist yet) is not writable.\n      Never raises, and writes nothing.\n    def require(self, results: Sequence[CheckResult]) -> None\n      Raises SESetupGitMissingError when \"Git\" failed, and SESetupFolderUnwritableError naming the folder when \"Write access\" failed. Returns when no required result failed.\n\nhscaffold.modules.setup.welcomes.welcome_screen:\n  class WelcomeScreen\n    TITLE: ClassVar[str] = \"Harness-Scaffold project setup\"\n    START_LINE: ClassVar[str] = \"Press Enter to start, Ctrl+C to cancel.\"\n    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    def show(self, version: str, results: Sequence[CheckResult]) -> None\n      Writes a header with \"hscaffold <version>\" and TITLE, then the lines \"Set up the harness and the skeleton of a new project.\" and \"Nothing is written until you confirm the summary.\", then \"Machine check\" and one line per result: its word (ok, warn or fail), its name and its detail. The line kind is chosen with match/case: OK is LineKind.DONE, WARN is LineKind.WARNING, FAIL is LineKind.FAILED.\n    def show_folder(self, result: CheckResult) -> None\n      Writes \"Folder check\" and the result's line.\n    def wait(self) -> None\n      Writes START_LINE and reads one line through console.read.\n\nhscaffold.modules.setup.tokens.token_check:\n  class TokenCheck\n    TOKEN_PREFIXES: ClassVar[Tuple[str, ...]] = (\"ghp_\", \"gho_\", \"ghu_\", \"ghs_\", \"ghr_\", \"github_pat_\", \"glpat-\", \"xoxb-\", \"xoxp-\", \"ATATT\")\n    TOKEN_CHARS_MIN: ClassVar[int] = 32\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def looks_like_token(self, value: str) -> bool\n      True when the stripped value starts with one of TOKEN_PREFIXES, or is one word of at least TOKEN_CHARS_MIN characters, made only of letters, digits, \"_\" and \"-\", holding both letters and digits.\n      False for an address holding \"://\", for an empty value, and for a short project key such as \"ACME\".\n\nThe other names used: CheckResult from hscaffold.models.setup.check_results.check_result; CheckStatus from hscaffold.models.setup.check_results.enums; ModeProbe from hscaffold.terminal.modes.mode; TerminalConsole from hscaffold.terminal.consoles.console; LineKind from hscaffold.terminal.themes.enums; ExitCode from hscaffold.exceptions.enums.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the interview answers reader and of the WizardStep base",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/interviews/test_interview_answers.py",
      "tests/setup/steps/test_step.py",
      "tests/setup/steps/fixed_step.py"
    ],
    "brief": "Write the tests of two pieces: the reader of the answers the requirements interview already wrote to `harness.yaml`, and the base class every wizard step shares (header, the \"from the interview\" mark with \"Keep it? [Y/n]\", the done line). Pin them on the interface below.\n\nApplies:\n- [BR-F11-07](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md#examples): a key present is not asked, an absent key is asked, and an invalid value exits with code 2 naming the field.\n- [UC-F1-01](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md#alternative-flows), alternative flow 6b.\n- [S-F1-02](docs/specs/02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md#mock-up): \"Step n of 5\" first, the `[from the interview]` mock-up, and the Done state \"Step 2 of 5 Languages: Python\".\n- [E-F1-01](docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md): the keys.\n- [BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md): nothing is written.\n\nHow to test:\n- `fixed_step.py` holds one stand-in class, `FixedStep(WizardStep)`, with NUMBER 2, TITLE \"Languages\" and KEY \"languages\". Its `_ask` sets fixed languages and counts its calls, and its `_shown` joins the ids.\n- Use the real `TerminalConsole` over `tests.lifecycle.tty.TtyProbe` with scripted answers (\"\\n\" keeps, \"n\\n\" changes).\n- For `InterviewAnswers`, write YAML files in `tmp_path`: none; only `git: {host: gitlab}`; `languages: [python, {id: typescript, toolchain: npm}]`; an invalid `git.host`; a non-mapping file; invalid YAML; an unknown top-level key, which is left alone. Assert `from_interview` and the specific `SESetupInterviewAnswerInvalidError` with its exit code 2.\n- One class per test file, no mocks.\n\nInterface (the tests and the code meet on it): hscaffold.modules.setup.interviews.interview_answers:\n  class InterviewAnswers\n    CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def read(self, folder: Path) -> WizardAnswers\n      Returns WizardAnswers() when the folder holds no harness.yaml.\n      Otherwise reads the file with HarnessConfigFile().read_data(path) (hscaffold.config.harness_config_file) and takes each key of WizardAnswers.INTERVIEW_KEYS present at the top level:\n        \"project\": ProjectConfig.model_validate\n        \"languages\": a list of LanguageChoice.model_validate(entry)\n        \"git\": GitConfig.model_validate\n        \"project-management\": ProjectManagementConfig.model_validate\n        \"ai-tools\": a list of AiToolConfig.model_validate(entry)\n        \"modules\": ModulesConfig.model_validate\n      Returns WizardAnswers with those fields set, and from_interview = the keys taken, in INTERVIEW_KEYS order. Other top-level keys are left alone, with a DEBUG log.\n      Raises SESetupInterviewAnswerInvalidError (EXIT_CODE ExitCode.USAGE), naming the key and keeping the cause with `from error`, when the file cannot be read or parsed (SEHarnessFileError), is not a mapping, or a key's value is refused (SEInvalidModelException, or pydantic ValidationError). Never logs a value.\n\nhscaffold.modules.setup.steps.step:\n  class WizardStep(ABC)\n    STEP_COUNT: ClassVar[int] = 5\n    FROM_INTERVIEW: ClassVar[str] = \"[from the interview]\"\n    NUMBER: ClassVar[int]   set by each step: 1 project, 2 languages, 3 Git host and project management, 4 AI coding tools, 5 modules\n    TITLE: ClassVar[str]    set by each step\n    KEY: ClassVar[str]      the WizardAnswers.INTERVIEW_KEYS entry the step answers\n    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None   (sets self.console and self.logger)\n    Internal and abstract, written by each step:\n      def _ask(self, answers: WizardAnswers) -> WizardAnswers: asks the step's questions and returns the answers with the step's field set\n      def _shown(self, answers: WizardAnswers) -> str: the step's answer in words, such as \"Python, TypeScript\"\n    Internal and concrete:\n      def _check(self, answers: WizardAnswers) -> WizardAnswers: checks an answer kept from the interview; by default returns it unchanged\n      def _header(self, subtitle: Optional[str] = None) -> None: writes \"Step {NUMBER} of {STEP_COUNT}   {TITLE}\", followed by \" · {subtitle}\" when one is given\n    def answer(self, answers: WizardAnswers) -> WizardAnswers\n      Writes the header first.\n      When KEY is in answers.from_interview: runs _check, writes the _shown value with FROM_INTERVIEW and \"(answered in INTERVIEW.md)\", then asks ConfirmPrompt(console, \"Keep it?\", KEY, default=True). Yes keeps the answers and asks nothing else. No removes KEY from from_interview and calls _ask.\n      Otherwise it calls _ask.\n      Ends with the line \"Step {NUMBER} of {STEP_COUNT} {TITLE}: {shown}\", and returns the new WizardAnswers (built with model_copy(update=...)). Never writes a file.\n\nThe other names used: WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers (fields project, languages, git, project_management, ai_tools, modules, from_interview, and INTERVIEW_KEYS); LanguageChoice from hscaffold.models.setup.language_choices.language_choice; SESetupInterviewAnswerInvalidError from hscaffold.modules.setup.exceptions; ConfirmPrompt from hscaffold.terminal.prompts.prompt_confirm; TerminalConsole from hscaffold.terminal.consoles.console.",
    "done_when": "`uv run pytest --collect-only -q tests/setup/interviews tests/setup/steps` collects; the only errors allowed are imports of the pinned modules not written yet.",
    "interface": "hscaffold.modules.setup.interviews.interview_answers:\n  class InterviewAnswers\n    CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def read(self, folder: Path) -> WizardAnswers\n      Returns WizardAnswers() when the folder holds no harness.yaml.\n      Otherwise reads the file with HarnessConfigFile().read_data(path) (hscaffold.config.harness_config_file) and takes each key of WizardAnswers.INTERVIEW_KEYS present at the top level:\n        \"project\": ProjectConfig.model_validate\n        \"languages\": a list of LanguageChoice.model_validate(entry)\n        \"git\": GitConfig.model_validate\n        \"project-management\": ProjectManagementConfig.model_validate\n        \"ai-tools\": a list of AiToolConfig.model_validate(entry)\n        \"modules\": ModulesConfig.model_validate\n      Returns WizardAnswers with those fields set, and from_interview = the keys taken, in INTERVIEW_KEYS order. Other top-level keys are left alone, with a DEBUG log.\n      Raises SESetupInterviewAnswerInvalidError (EXIT_CODE ExitCode.USAGE), naming the key and keeping the cause with `from error`, when the file cannot be read or parsed (SEHarnessFileError), is not a mapping, or a key's value is refused (SEInvalidModelException, or pydantic ValidationError). Never logs a value.\n\nhscaffold.modules.setup.steps.step:\n  class WizardStep(ABC)\n    STEP_COUNT: ClassVar[int] = 5\n    FROM_INTERVIEW: ClassVar[str] = \"[from the interview]\"\n    NUMBER: ClassVar[int]   set by each step: 1 project, 2 languages, 3 Git host and project management, 4 AI coding tools, 5 modules\n    TITLE: ClassVar[str]    set by each step\n    KEY: ClassVar[str]      the WizardAnswers.INTERVIEW_KEYS entry the step answers\n    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None   (sets self.console and self.logger)\n    Internal and abstract, written by each step:\n      def _ask(self, answers: WizardAnswers) -> WizardAnswers: asks the step's questions and returns the answers with the step's field set\n      def _shown(self, answers: WizardAnswers) -> str: the step's answer in words, such as \"Python, TypeScript\"\n    Internal and concrete:\n      def _check(self, answers: WizardAnswers) -> WizardAnswers: checks an answer kept from the interview; by default returns it unchanged\n      def _header(self, subtitle: Optional[str] = None) -> None: writes \"Step {NUMBER} of {STEP_COUNT}   {TITLE}\", followed by \" · {subtitle}\" when one is given\n    def answer(self, answers: WizardAnswers) -> WizardAnswers\n      Writes the header first.\n      When KEY is in answers.from_interview: runs _check, writes the _shown value with FROM_INTERVIEW and \"(answered in INTERVIEW.md)\", then asks ConfirmPrompt(console, \"Keep it?\", KEY, default=True). Yes keeps the answers and asks nothing else. No removes KEY from from_interview and calls _ask.\n      Otherwise it calls _ask.\n      Ends with the line \"Step {NUMBER} of {STEP_COUNT} {TITLE}: {shown}\", and returns the new WizardAnswers (built with model_copy(update=...)). Never writes a file.\n\nThe other names used: WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers (fields project, languages, git, project_management, ai_tools, modules, from_interview, and INTERVIEW_KEYS); LanguageChoice from hscaffold.models.setup.language_choices.language_choice; SESetupInterviewAnswerInvalidError from hscaffold.modules.setup.exceptions; ConfirmPrompt from hscaffold.terminal.prompts.prompt_confirm; TerminalConsole from hscaffold.terminal.consoles.console.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the languages step and the toolchain question, with fake packs and a third-party pack",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/languages/conftest.py",
      "tests/setup/languages/fakes/multi_toolchain_pack.py",
      "tests/setup/languages/fakes/single_toolchain_pack.py",
      "tests/setup/languages/test_language_step.py",
      "tests/setup/languages/test_language_registration.py",
      "tests/setup/toolchains/test_toolchain_question.py"
    ],
    "brief": "Write the tests of the languages step and of the toolchain question asked right after it, pinned on the interface below.\n\nApplies:\n- [UC-F1-02](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md): main flow, alternative flows 2a, 2b, 2c and 3a, error flow 2 (no pack), and acceptance criteria 1, 2, 4, 5, 6 and 7.\n- [D39](docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md#choice) and [REQ-T02-05](docs/specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md): `default` preselected; a pack with one toolchain is not asked about and its entry is its id.\n- [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md): a pack registered by a test package through an entry point is listed with no change to the engine.\n- [I-T01-03](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#operations) and [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md#operations).\n- [S-F1-02](docs/specs/02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md#mock-up): `[x]`, `(o)` and `( )` marks, the Loading and Empty states, and the warning line for a missing tool.\n- [Maintainability](docs/specs/05-non-functional/maintainability.md#measure): no pack name in the engine.\n\nFakes:\n- `fakes/multi_toolchain_pack.py` holds one `LanguagePack` subclass with three toolchains, `default`, `npm` and `jest`, whose commands start with different programs.\n- `fakes/single_toolchain_pack.py` holds one with only `default`.\n- Model both on `tests/contracts/language_packs/fakes/fake_language_pack.py`, and keep one class per file.\n\nThe registry:\n- `conftest.py` builds a real `Registry` whose language packs are these fakes.\n- `test_language_registration.py` registers a pack through a real entry point of a throw-away package, as `tests/registry/conftest.py` and `tests/registry/throw_away_package.py` do, and asserts it is listed.\n\nConsoles: use the real `TerminalConsole` over `tests.lifecycle.tty.TtyProbe` (full-path import) with scripted answers.\n\nCases:\n- Both packs are listed with the tools of their default toolchain, and the first pack is the default.\n- The answer `npm` is held as `LanguageChoice(id=..., toolchain=\"npm\")`, and its `entry()` is `{id, toolchain}`.\n- The single-toolchain pack gets no question, and its entry is its id.\n- A typed `yarn` is refused with the declared names and asked again.\n- `ToolchainQuestion.validate` raises `SESetupToolchainUnknownError` naming the declared toolchains.\n- An interview entry naming an undeclared toolchain is refused by `_check` through `answer()`.\n- An empty registry raises `SESetupNoPackError`.\n- No language is accepted only after the confirmation.\n- `environment={\"PATH\": \"\"}` gives a warning naming the missing tool, and the step continues.\n- Under NO_COLOR there is no `\\x1b[` in the output.\n- No file is written.\n\nInterface (the tests and the code meet on it): hscaffold.modules.setup.toolchains.toolchain_question:\n  class ToolchainQuestion\n    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    def tools(self, pack: LanguagePack, toolchain: str) -> List[str]\n      Returns the distinct first arguments of pack.commands(toolchain), in order: the programs the toolchain runs.\n    def validate(self, pack: LanguagePack, toolchain: str) -> str\n      Returns toolchain when it is in pack.describe().toolchains. Otherwise raises SESetupToolchainUnknownError (EXIT_CODE ExitCode.USAGE), naming the pack id, the toolchain and every declared toolchain.\n    def choose(self, pack: LanguagePack) -> LanguageChoice\n      A pack with one toolchain is not asked about and gives LanguageChoice(id=<pack id>).\n      With several, it writes \"Which toolchain should the <name> pack use?\", then one line per toolchain: \"(o) <toolchain>   <tools joined by ', '>\" for the first (the default) and \"( ) ...\" for the others. It then asks ChoicePrompt(console, <question>, \"languages\", choices=<toolchain names>, default=<first toolchain>).\n      The first toolchain gives LanguageChoice(id=<pack id>); another gives LanguageChoice(id=<pack id>, toolchain=<name>).\n      A typed name the pack does not declare is refused by the prompt, which lists the declared names, and asked again.\n\nhscaffold.modules.setup.languages.language_step:\n  class LanguageStep(WizardStep), with NUMBER = 2, TITLE = \"Languages\", KEY = \"languages\"\n    LOADING_LINE: ClassVar[str] = \"Reading the installed packs and adapters...\"\n    def __init__(self, console: TerminalConsole, registry: Registry, toolchains: Optional[ToolchainQuestion] = None, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None\n      toolchains is a new ToolchainQuestion(console) when None; environment is os.environ when None, and its PATH is used to warn about missing tools.\n    def packs(self) -> List[LanguagePack]\n      Returns one instance per name of registry.names(RegistryKind.LANGUAGE_PACK), each loaded with registry.get and built with no argument. A name that fails with a registry error (hscaffold.registry.exceptions) is named in a WARNING line and left out.\n    _ask(answers):\n      1. Writes LOADING_LINE, and raises SESetupNoPackError when packs() is empty.\n      2. Writes one line per pack: describe().name and the tools of its first toolchain.\n      3. Asks MultipleChoicePrompt(answer_from \"languages\"), whose default is the first pack listed. No choice is accepted only after ConfirmPrompt \"Set up the harness without a skeleton?\"; a no asks again.\n      4. Calls ToolchainQuestion.choose for each chosen pack, in order.\n      5. Writes one WARNING line \"<tool> was not found, needed by the <name> pack.\" per tool of a chosen toolchain missing from PATH, and continues.\n      Returns the answers with languages set.\n    _check(answers): each LanguageChoice of the interview must name an installed pack (else SESetupInterviewAnswerInvalidError) and a declared toolchain (ToolchainQuestion.validate, else SESetupToolchainUnknownError).\n    _shown(answers): the pack names joined by \", \", with \" (<toolchain>)\" after a non-default one, or \"none\" when empty.\n  The engine holds no pack name: everything listed comes from the registry and describe().\n\nWizardStep, from hscaffold.modules.setup.steps.step, is the shared base:\n  STEP_COUNT = 5; FROM_INTERVIEW = \"[from the interview]\"; NUMBER, TITLE and KEY are set by each step.\n  __init__(console, logger=None).\n  Abstract _ask and _shown; _check (by default returns the answers) and _header(subtitle=None).\n  answer(answers) -> WizardAnswers: writes the header; when KEY is in from_interview, runs _check, shows the value with the mark and asks \"Keep it?\"; otherwise it calls _ask. Ends with the line \"Step n of 5 <TITLE>: <shown>\".\n\nThe other names used: LanguagePack from hscaffold.packs.language_pack (describe() -> PackDescription with id, name and toolchains; commands(toolchain) -> List[ToolchainCommand] with arguments); Registry from hscaffold.registry.registry (names, get); RegistryKind from hscaffold.models.registry.enums; LanguageChoice from hscaffold.models.setup.language_choices.language_choice; WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers; SESetupNoPackError, SESetupToolchainUnknownError and SESetupInterviewAnswerInvalidError from hscaffold.modules.setup.exceptions; ChoicePrompt from hscaffold.terminal.prompts.choices.prompt_choice; MultipleChoicePrompt from hscaffold.terminal.prompts.choices.prompt_multiple_choice; ConfirmPrompt from hscaffold.terminal.prompts.prompt_confirm.",
    "done_when": "`uv run pytest --collect-only -q tests/setup/languages tests/setup/toolchains` collects; the only errors allowed are imports of the pinned modules not written yet.",
    "interface": "hscaffold.modules.setup.toolchains.toolchain_question:\n  class ToolchainQuestion\n    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    def tools(self, pack: LanguagePack, toolchain: str) -> List[str]\n      Returns the distinct first arguments of pack.commands(toolchain), in order: the programs the toolchain runs.\n    def validate(self, pack: LanguagePack, toolchain: str) -> str\n      Returns toolchain when it is in pack.describe().toolchains. Otherwise raises SESetupToolchainUnknownError (EXIT_CODE ExitCode.USAGE), naming the pack id, the toolchain and every declared toolchain.\n    def choose(self, pack: LanguagePack) -> LanguageChoice\n      A pack with one toolchain is not asked about and gives LanguageChoice(id=<pack id>).\n      With several, it writes \"Which toolchain should the <name> pack use?\", then one line per toolchain: \"(o) <toolchain>   <tools joined by ', '>\" for the first (the default) and \"( ) ...\" for the others. It then asks ChoicePrompt(console, <question>, \"languages\", choices=<toolchain names>, default=<first toolchain>).\n      The first toolchain gives LanguageChoice(id=<pack id>); another gives LanguageChoice(id=<pack id>, toolchain=<name>).\n      A typed name the pack does not declare is refused by the prompt, which lists the declared names, and asked again.\n\nhscaffold.modules.setup.languages.language_step:\n  class LanguageStep(WizardStep), with NUMBER = 2, TITLE = \"Languages\", KEY = \"languages\"\n    LOADING_LINE: ClassVar[str] = \"Reading the installed packs and adapters...\"\n    def __init__(self, console: TerminalConsole, registry: Registry, toolchains: Optional[ToolchainQuestion] = None, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None\n      toolchains is a new ToolchainQuestion(console) when None; environment is os.environ when None, and its PATH is used to warn about missing tools.\n    def packs(self) -> List[LanguagePack]\n      Returns one instance per name of registry.names(RegistryKind.LANGUAGE_PACK), each loaded with registry.get and built with no argument. A name that fails with a registry error (hscaffold.registry.exceptions) is named in a WARNING line and left out.\n    _ask(answers):\n      1. Writes LOADING_LINE, and raises SESetupNoPackError when packs() is empty.\n      2. Writes one line per pack: describe().name and the tools of its first toolchain.\n      3. Asks MultipleChoicePrompt(answer_from \"languages\"), whose default is the first pack listed. No choice is accepted only after ConfirmPrompt \"Set up the harness without a skeleton?\"; a no asks again.\n      4. Calls ToolchainQuestion.choose for each chosen pack, in order.\n      5. Writes one WARNING line \"<tool> was not found, needed by the <name> pack.\" per tool of a chosen toolchain missing from PATH, and continues.\n      Returns the answers with languages set.\n    _check(answers): each LanguageChoice of the interview must name an installed pack (else SESetupInterviewAnswerInvalidError) and a declared toolchain (ToolchainQuestion.validate, else SESetupToolchainUnknownError).\n    _shown(answers): the pack names joined by \", \", with \" (<toolchain>)\" after a non-default one, or \"none\" when empty.\n  The engine holds no pack name: everything listed comes from the registry and describe().\n\nWizardStep, from hscaffold.modules.setup.steps.step, is the shared base:\n  STEP_COUNT = 5; FROM_INTERVIEW = \"[from the interview]\"; NUMBER, TITLE and KEY are set by each step.\n  __init__(console, logger=None).\n  Abstract _ask and _shown; _check (by default returns the answers) and _header(subtitle=None).\n  answer(answers) -> WizardAnswers: writes the header; when KEY is in from_interview, runs _check, shows the value with the mark and asks \"Keep it?\"; otherwise it calls _ask. Ends with the line \"Step n of 5 <TITLE>: <shown>\".\n\nThe other names used: LanguagePack from hscaffold.packs.language_pack (describe() -> PackDescription with id, name and toolchains; commands(toolchain) -> List[ToolchainCommand] with arguments); Registry from hscaffold.registry.registry (names, get); RegistryKind from hscaffold.models.registry.enums; LanguageChoice from hscaffold.models.setup.language_choices.language_choice; WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers; SESetupNoPackError, SESetupToolchainUnknownError and SESetupInterviewAnswerInvalidError from hscaffold.modules.setup.exceptions; ChoicePrompt from hscaffold.terminal.prompts.choices.prompt_choice; MultipleChoicePrompt from hscaffold.terminal.prompts.choices.prompt_multiple_choice; ConfirmPrompt from hscaffold.terminal.prompts.prompt_confirm.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the project, Git host and project-management steps",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/projects/test_project_step.py",
      "tests/setup/git_hosts/test_git_host_step.py",
      "tests/setup/management_tools/test_management_tool_step.py"
    ],
    "brief": "Write the tests of three single-question wizard steps, pinned on the interface below.\n\nApplies:\n- [UC-F1-01](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md#main-flow), step 6: the project name defaults to the folder's name, plus a one-line description.\n- [UC-F1-03](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-03-choose-the-git-host-and-the-project-management-tool.md): the default host GitHub, the branches `main` and `develop`, the project-management default following the host, plain Git offering only Jira and none, site and project for Jira, never a token, and the adapter not built yet (the choice is kept and the step says it arrives later).\n- [S-F1-02](docs/specs/02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md#prompts-and-fields): name 1 to 100 characters, description at most 200, the Error state line under the field.\n- [BR-F1-06](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md): a token typed into the site or project field is refused (acceptance criterion 8 of TICKET.md).\n- [BR-F11-07](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md): a `git` answer kept from the interview is not asked.\n- [BR-F1-02](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md): each answer under its key.\n\nHow to test:\n- Use the real `TerminalConsole` over `tests.lifecycle.tty.TtyProbe` (full-path import) with scripted answers, and a real `Registry()`: it holds no Git host or project-management adapter until P4, so every host shows `(adapter arrives in a later release)`.\n- Give each field a good-value and a bad-value case: an empty name, a name of 101 characters, a branch `my branch`, the same branch twice, a site `not-a-url`, and a site and a project that are tokens (`ghp_` plus 36 characters).\n- Each refusal is asked again, and its answer is held.\n- `ManagementToolStep` defaults by host (parametrize the four hosts).\n- Assert that no file is written.\n\nInterface (the tests and the code meet on it): hscaffold.modules.setup.projects.project_step:\n  class ProjectStep(WizardStep), with NUMBER = 1, TITLE = \"Project\", KEY = \"project\"\n    def __init__(self, console: TerminalConsole, folder: Path, logger: Optional[Logger] = None) -> None\n    _ask(answers):\n      Asks TextPrompt(console, \"Project name\", \"project.name\", default=folder.name) again, with a WARNING line holding the model's cause, until ProjectConfig accepts it (1 to 100 characters, stripped).\n      Then asks TextPrompt(console, \"One-line description\", \"project.description\", default=\"\"), at most 200 characters; empty gives None.\n      Sets answers.project = ProjectConfig.\n    _shown(answers): the name, followed by \" - <description>\" when there is one.\n\nhscaffold.modules.setup.git_hosts.git_host_step:\n  class GitHostStep(WizardStep), with NUMBER = 3, TITLE = \"Git host\", KEY = \"git\"\n    NOT_BUILT: ClassVar[str] = \"(adapter arrives in a later release)\"\n    def __init__(self, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None\n    _ask(answers):\n      Writes one line per GitHost value, in enum order, followed by NOT_BUILT when registry.names(RegistryKind.GIT_HOST) does not hold it.\n      Asks ChoicePrompt(console, \"Which Git host?\", \"git.host\", choices=<GitHost values>, default=<first GitHost member>). A host without an adapter is still taken, and an INFORMATION line says its adapter and CI file arrive in a later release.\n      Then asks TextPrompt \"Main branch\" (default \"main\", answer_from \"git.main-branch\") and \"Development branch\" (default \"develop\", answer_from \"git.development-branch\"), again with the model's rule while GitConfig refuses them (no spaces, no \"..\", not empty, the two different).\n      Sets answers.git = GitConfig.\n    _shown(answers): the host and the two branches.\n\nhscaffold.modules.setup.management_tools.management_tool_step:\n  class ManagementToolStep(WizardStep), with NUMBER = 3, TITLE = \"Project management\", KEY = \"project-management\"\n    DEFAULT_TOOLS: ClassVar[Dict[GitHost, ProjectManagementTool]] = {GitHost.GITHUB: ProjectManagementTool.GITHUB_PROJECTS, GitHost.GITLAB: ProjectManagementTool.GITLAB, GitHost.BITBUCKET: ProjectManagementTool.JIRA, GitHost.PLAIN: ProjectManagementTool.NONE}\n    PLAIN_TOOLS: ClassVar[Tuple[ProjectManagementTool, ...]] = (ProjectManagementTool.JIRA, ProjectManagementTool.NONE)\n    SITE_TOOLS: ClassVar[Tuple[ProjectManagementTool, ...]] = (ProjectManagementTool.JIRA,)\n    NOT_BUILT: ClassVar[str] = \"(adapter arrives in a later release)\"\n    TOKEN_REFUSED: ClassVar[str] = \"Tokens are never saved to harness.yaml.\"\n    def __init__(self, console: TerminalConsole, registry: Registry, tokens: Optional[TokenCheck] = None, logger: Optional[Logger] = None) -> None   (tokens is TokenCheck() when None)\n    _ask(answers):\n      The choices are every ProjectManagementTool value, or PLAIN_TOOLS when answers.git.host is GitHost.PLAIN. Each is followed by NOT_BUILT when registry.names(RegistryKind.PM_TOOL) does not hold it; NONE needs no adapter.\n      Asks ChoicePrompt(console, \"Which project-management tool?\", \"project-management.tool\", choices=..., default=DEFAULT_TOOLS[answers.git.host], or ProjectManagementTool.GITHUB_PROJECTS when answers.git is None).\n      For a SITE_TOOLS tool, asks TextPrompt \"Site address\" (answer_from \"project-management.site\") and \"Project key\" (answer_from \"project-management.project\"). A value that TokenCheck.looks_like_token accepts is refused with a WARNING line holding TOKEN_REFUSED, and asked again. A site the model refuses (not an http or https address) is refused with the model's rule and an example, and asked again.\n      Then writes an INFORMATION line saying credentials are kept in the operating system's keyring, or read from environment variables, when the adapters first need them.\n      Sets answers.project_management = ProjectManagementConfig.\n    _shown(answers): the tool, with its site and project when set.\n\nWizardStep, from hscaffold.modules.setup.steps.step, is the shared base:\n  STEP_COUNT = 5; FROM_INTERVIEW = \"[from the interview]\"; NUMBER, TITLE and KEY are set by each step.\n  __init__(console, logger=None).\n  Abstract _ask and _shown; _check (by default returns the answers) and _header(subtitle=None).\n  answer(answers) -> WizardAnswers: writes the header; when KEY is in from_interview, runs _check, shows the value with the mark and asks \"Keep it?\"; otherwise it calls _ask. Ends with the line \"Step n of 5 <TITLE>: <shown>\".\n\nThe other names used: WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers; ProjectConfig, GitConfig and ProjectManagementConfig of hscaffold.models.config (project.project_config, git.git_config, project_management.project_management_config); GitHost from hscaffold.models.config.git.enums; ProjectManagementTool from hscaffold.models.config.project_management.enums; TokenCheck from hscaffold.modules.setup.tokens.token_check (looks_like_token(value) -> bool); Registry from hscaffold.registry.registry; RegistryKind from hscaffold.models.registry.enums; TextPrompt from hscaffold.terminal.prompts.prompt_text; ChoicePrompt from hscaffold.terminal.prompts.choices.prompt_choice.",
    "done_when": "`uv run pytest --collect-only -q tests/setup/projects tests/setup/git_hosts tests/setup/management_tools` collects; the only errors allowed are imports of the pinned modules not written yet.",
    "interface": "hscaffold.modules.setup.projects.project_step:\n  class ProjectStep(WizardStep), with NUMBER = 1, TITLE = \"Project\", KEY = \"project\"\n    def __init__(self, console: TerminalConsole, folder: Path, logger: Optional[Logger] = None) -> None\n    _ask(answers):\n      Asks TextPrompt(console, \"Project name\", \"project.name\", default=folder.name) again, with a WARNING line holding the model's cause, until ProjectConfig accepts it (1 to 100 characters, stripped).\n      Then asks TextPrompt(console, \"One-line description\", \"project.description\", default=\"\"), at most 200 characters; empty gives None.\n      Sets answers.project = ProjectConfig.\n    _shown(answers): the name, followed by \" - <description>\" when there is one.\n\nhscaffold.modules.setup.git_hosts.git_host_step:\n  class GitHostStep(WizardStep), with NUMBER = 3, TITLE = \"Git host\", KEY = \"git\"\n    NOT_BUILT: ClassVar[str] = \"(adapter arrives in a later release)\"\n    def __init__(self, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None\n    _ask(answers):\n      Writes one line per GitHost value, in enum order, followed by NOT_BUILT when registry.names(RegistryKind.GIT_HOST) does not hold it.\n      Asks ChoicePrompt(console, \"Which Git host?\", \"git.host\", choices=<GitHost values>, default=<first GitHost member>). A host without an adapter is still taken, and an INFORMATION line says its adapter and CI file arrive in a later release.\n      Then asks TextPrompt \"Main branch\" (default \"main\", answer_from \"git.main-branch\") and \"Development branch\" (default \"develop\", answer_from \"git.development-branch\"), again with the model's rule while GitConfig refuses them (no spaces, no \"..\", not empty, the two different).\n      Sets answers.git = GitConfig.\n    _shown(answers): the host and the two branches.\n\nhscaffold.modules.setup.management_tools.management_tool_step:\n  class ManagementToolStep(WizardStep), with NUMBER = 3, TITLE = \"Project management\", KEY = \"project-management\"\n    DEFAULT_TOOLS: ClassVar[Dict[GitHost, ProjectManagementTool]] = {GitHost.GITHUB: ProjectManagementTool.GITHUB_PROJECTS, GitHost.GITLAB: ProjectManagementTool.GITLAB, GitHost.BITBUCKET: ProjectManagementTool.JIRA, GitHost.PLAIN: ProjectManagementTool.NONE}\n    PLAIN_TOOLS: ClassVar[Tuple[ProjectManagementTool, ...]] = (ProjectManagementTool.JIRA, ProjectManagementTool.NONE)\n    SITE_TOOLS: ClassVar[Tuple[ProjectManagementTool, ...]] = (ProjectManagementTool.JIRA,)\n    NOT_BUILT: ClassVar[str] = \"(adapter arrives in a later release)\"\n    TOKEN_REFUSED: ClassVar[str] = \"Tokens are never saved to harness.yaml.\"\n    def __init__(self, console: TerminalConsole, registry: Registry, tokens: Optional[TokenCheck] = None, logger: Optional[Logger] = None) -> None   (tokens is TokenCheck() when None)\n    _ask(answers):\n      The choices are every ProjectManagementTool value, or PLAIN_TOOLS when answers.git.host is GitHost.PLAIN. Each is followed by NOT_BUILT when registry.names(RegistryKind.PM_TOOL) does not hold it; NONE needs no adapter.\n      Asks ChoicePrompt(console, \"Which project-management tool?\", \"project-management.tool\", choices=..., default=DEFAULT_TOOLS[answers.git.host], or ProjectManagementTool.GITHUB_PROJECTS when answers.git is None).\n      For a SITE_TOOLS tool, asks TextPrompt \"Site address\" (answer_from \"project-management.site\") and \"Project key\" (answer_from \"project-management.project\"). A value that TokenCheck.looks_like_token accepts is refused with a WARNING line holding TOKEN_REFUSED, and asked again. A site the model refuses (not an http or https address) is refused with the model's rule and an example, and asked again.\n      Then writes an INFORMATION line saying credentials are kept in the operating system's keyring, or read from environment variables, when the adapters first need them.\n      Sets answers.project_management = ProjectManagementConfig.\n    _shown(answers): the tool, with its site and project when set.\n\nWizardStep, from hscaffold.modules.setup.steps.step, is the shared base:\n  STEP_COUNT = 5; FROM_INTERVIEW = \"[from the interview]\"; NUMBER, TITLE and KEY are set by each step.\n  __init__(console, logger=None).\n  Abstract _ask and _shown; _check (by default returns the answers) and _header(subtitle=None).\n  answer(answers) -> WizardAnswers: writes the header; when KEY is in from_interview, runs _check, shows the value with the mark and asks \"Keep it?\"; otherwise it calls _ask. Ends with the line \"Step n of 5 <TITLE>: <shown>\".\n\nThe other names used: WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers; ProjectConfig, GitConfig and ProjectManagementConfig of hscaffold.models.config (project.project_config, git.git_config, project_management.project_management_config); GitHost from hscaffold.models.config.git.enums; ProjectManagementTool from hscaffold.models.config.project_management.enums; TokenCheck from hscaffold.modules.setup.tokens.token_check (looks_like_token(value) -> bool); Registry from hscaffold.registry.registry; RegistryKind from hscaffold.models.registry.enums; TextPrompt from hscaffold.terminal.prompts.prompt_text; ChoicePrompt from hscaffold.terminal.prompts.choices.prompt_choice.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of the AI coding tools step and the modules step",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/ai_tools/test_ai_tool_step.py",
      "tests/setup/modules/test_module_step.py"
    ],
    "brief": "Write the tests of the AI coding tools step and the modules step, pinned on the interface below.\n\nApplies:\n- [UC-F1-04](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-04-choose-the-ai-coding-tools-and-their-scope.md): each adapter listed with its scopes; the tools found preselected; a scope question only for a tool that supports both; the global target folder and what stays in the project; what a tool lacks; no tool only after a confirmation; error flow 2 when no adapter is registered.\n- [UC-F1-05](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-05-choose-the-modules.md): the defaults tickets, specs, board and rules on and QA off; a module not built shown as not available and kept false; the dependencies applied and reported; the board with no project-management tool.\n- [S-F1-02](docs/specs/02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md#states): the Not available state with the words `(not available yet)`.\n- [BR-F1-02](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md) and [BR-F11-07](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md): `ai-tools` and `modules` kept from the interview are not asked.\n\nHow to test:\n- Use the real `Registry()`. It holds the installed AI coding tool adapters: Claude Code, Codex, Gemini CLI, Cursor and Antigravity.\n- Acceptance criterion 7 of TICKET.md: every adapter is listed with its supported scopes, and choosing a project-only adapter (look its scopes up with `scopes()` rather than hard-coding which) asks no scope question.\n- For no adapter, build a `Registry` over an empty entry-point scanner, as `tests/registry/conftest.py` does.\n- Use the real `TerminalConsole` over `tests.lifecycle.tty.TtyProbe` (full-path import) with scripted answers.\n- Build `ModuleStep` with `built_modules=(\"tickets\", \"specs\", \"board\", \"rules\", \"qa\")` to test the defaults, toggling and dependencies. With the default (none built), every module shows `(not available yet)` and is held false.\n- Assert that no file is written.\n\nInterface (the tests and the code meet on it): hscaffold.modules.setup.ai_tools.ai_tool_step:\n  class AiToolStep(WizardStep), with NUMBER = 4, TITLE = \"AI coding tools\", KEY = \"ai-tools\"\n    STAYS_IN_PROJECT: ClassVar[str] = \"Specifications, the rule index, hooks and CI always stay in the project.\"\n    def __init__(self, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None\n    def adapters(self) -> List[AiToolAdapter]\n      Returns one instance per name of registry.names(RegistryKind.AI_TOOL), each loaded with registry.get and built with no argument. One that fails with a registry error (hscaffold.registry.exceptions) is named in a WARNING line and left out.\n    _ask(answers):\n      1. Raises SESetupNoAiToolError when adapters() is empty.\n      2. Writes one line per adapter: its DISPLAY_NAME, its scopes from scopes() (\"project or global\", or \"project\"), and \"found: <version>\" or \"not found\" from check_available().\n      3. Asks MultipleChoicePrompt(answer_from \"ai-tools\"), whose defaults are the adapters found installed. No tool is accepted only after a ConfirmPrompt.\n      4. For each chosen adapter whose scopes() hold both AiToolScope.PROJECT and AiToolScope.GLOBAL, asks ChoicePrompt(console, \"<DISPLAY_NAME> scope\", \"ai-tools[].scope\", choices=[\"project\", \"global\"], default=\"project\"). A project-only adapter is not asked and gets AiToolScope.PROJECT.\n      5. For a global choice, writes the adapter's global root and STAYS_IN_PROJECT.\n      6. For each chosen adapter, writes one WARNING line per lacks() entry.\n      Sets answers.ai_tools = [AiToolConfig(id=<adapter ID>, scope=<scope>)] in the order listed.\n    _shown(answers): each chosen tool with its scope, or \"none\".\n\nhscaffold.modules.setup.modules.module_step:\n  class ModuleStep(WizardStep), with NUMBER = 5, TITLE = \"Modules\", KEY = \"modules\"\n    BUILT_MODULES: ClassVar[Tuple[str, ...]] = ()   the modules the engine has built; P2 builds none\n    NOT_BUILT: ClassVar[str] = \"(not available yet)\"\n    MODULE_HELP: ClassVar[Dict[str, str]] = {\"tickets\": \"Tickets, plan and run.\", \"specs\": \"Specifications and retro-specs.\", \"board\": \"Board, GitFlow and release.\", \"rules\": \"Rules and enforcement.\", \"qa\": \"QA persona fleet.\"}\n    REQUIRES: ClassVar[Tuple[Tuple[str, str], ...]] = ((\"board\", \"tickets\"), (\"tickets\", \"rules\"))\n    def __init__(self, console: TerminalConsole, built_modules: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None   (BUILT_MODULES when None)\n    _ask(answers):\n      1. Writes one line per field of ModulesConfig, in its order, with its MODULE_HELP, followed by NOT_BUILT for a module not built.\n      2. Asks MultipleChoicePrompt(answer_from \"modules\") over the built modules only. Its defaults are the built ones that ModulesConfig() switches on.\n      3. Applies REQUIRES: a chosen module switches on the module it needs when that one is built, or is switched off when it is not. Writes one INFORMATION line per module switched.\n      4. A module not built stays False.\n      5. When answers.project_management is set, its tool is ProjectManagementTool.NONE and board is on, writes an INFORMATION line that the board keeps its state in the repository only.\n      Sets answers.modules = ModulesConfig(...).\n    _shown(answers): the modules switched on, or \"none\".\n\nWizardStep, from hscaffold.modules.setup.steps.step, is the shared base:\n  STEP_COUNT = 5; FROM_INTERVIEW = \"[from the interview]\"; NUMBER, TITLE and KEY are set by each step.\n  __init__(console, logger=None).\n  Abstract _ask and _shown; _check (by default returns the answers) and _header(subtitle=None).\n  answer(answers) -> WizardAnswers: writes the header; when KEY is in from_interview, runs _check, shows the value with the mark and asks \"Keep it?\"; otherwise it calls _ask. Ends with the line \"Step n of 5 <TITLE>: <shown>\".\n\nThe other names used: AiToolAdapter from hscaffold.adapters.ai.ai_tool (ID, DISPLAY_NAME, scopes() -> List[ScopeSpec] with name and root, check_available() -> ToolAvailability with installed and version, lacks()); AiToolConfig from hscaffold.models.config.ai_tools.ai_tool_config; AiToolScope from hscaffold.models.config.ai_tools.enums; ModulesConfig from hscaffold.models.config.modules.modules_config; ProjectManagementTool from hscaffold.models.config.project_management.enums; WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers; SESetupNoAiToolError from hscaffold.modules.setup.exceptions; Registry from hscaffold.registry.registry; RegistryKind from hscaffold.models.registry.enums.",
    "done_when": "`uv run pytest --collect-only -q tests/setup/ai_tools tests/setup/modules` collects; the only errors allowed are imports of the pinned modules not written yet.",
    "interface": "hscaffold.modules.setup.ai_tools.ai_tool_step:\n  class AiToolStep(WizardStep), with NUMBER = 4, TITLE = \"AI coding tools\", KEY = \"ai-tools\"\n    STAYS_IN_PROJECT: ClassVar[str] = \"Specifications, the rule index, hooks and CI always stay in the project.\"\n    def __init__(self, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None\n    def adapters(self) -> List[AiToolAdapter]\n      Returns one instance per name of registry.names(RegistryKind.AI_TOOL), each loaded with registry.get and built with no argument. One that fails with a registry error (hscaffold.registry.exceptions) is named in a WARNING line and left out.\n    _ask(answers):\n      1. Raises SESetupNoAiToolError when adapters() is empty.\n      2. Writes one line per adapter: its DISPLAY_NAME, its scopes from scopes() (\"project or global\", or \"project\"), and \"found: <version>\" or \"not found\" from check_available().\n      3. Asks MultipleChoicePrompt(answer_from \"ai-tools\"), whose defaults are the adapters found installed. No tool is accepted only after a ConfirmPrompt.\n      4. For each chosen adapter whose scopes() hold both AiToolScope.PROJECT and AiToolScope.GLOBAL, asks ChoicePrompt(console, \"<DISPLAY_NAME> scope\", \"ai-tools[].scope\", choices=[\"project\", \"global\"], default=\"project\"). A project-only adapter is not asked and gets AiToolScope.PROJECT.\n      5. For a global choice, writes the adapter's global root and STAYS_IN_PROJECT.\n      6. For each chosen adapter, writes one WARNING line per lacks() entry.\n      Sets answers.ai_tools = [AiToolConfig(id=<adapter ID>, scope=<scope>)] in the order listed.\n    _shown(answers): each chosen tool with its scope, or \"none\".\n\nhscaffold.modules.setup.modules.module_step:\n  class ModuleStep(WizardStep), with NUMBER = 5, TITLE = \"Modules\", KEY = \"modules\"\n    BUILT_MODULES: ClassVar[Tuple[str, ...]] = ()   the modules the engine has built; P2 builds none\n    NOT_BUILT: ClassVar[str] = \"(not available yet)\"\n    MODULE_HELP: ClassVar[Dict[str, str]] = {\"tickets\": \"Tickets, plan and run.\", \"specs\": \"Specifications and retro-specs.\", \"board\": \"Board, GitFlow and release.\", \"rules\": \"Rules and enforcement.\", \"qa\": \"QA persona fleet.\"}\n    REQUIRES: ClassVar[Tuple[Tuple[str, str], ...]] = ((\"board\", \"tickets\"), (\"tickets\", \"rules\"))\n    def __init__(self, console: TerminalConsole, built_modules: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None   (BUILT_MODULES when None)\n    _ask(answers):\n      1. Writes one line per field of ModulesConfig, in its order, with its MODULE_HELP, followed by NOT_BUILT for a module not built.\n      2. Asks MultipleChoicePrompt(answer_from \"modules\") over the built modules only. Its defaults are the built ones that ModulesConfig() switches on.\n      3. Applies REQUIRES: a chosen module switches on the module it needs when that one is built, or is switched off when it is not. Writes one INFORMATION line per module switched.\n      4. A module not built stays False.\n      5. When answers.project_management is set, its tool is ProjectManagementTool.NONE and board is on, writes an INFORMATION line that the board keeps its state in the repository only.\n      Sets answers.modules = ModulesConfig(...).\n    _shown(answers): the modules switched on, or \"none\".\n\nWizardStep, from hscaffold.modules.setup.steps.step, is the shared base:\n  STEP_COUNT = 5; FROM_INTERVIEW = \"[from the interview]\"; NUMBER, TITLE and KEY are set by each step.\n  __init__(console, logger=None).\n  Abstract _ask and _shown; _check (by default returns the answers) and _header(subtitle=None).\n  answer(answers) -> WizardAnswers: writes the header; when KEY is in from_interview, runs _check, shows the value with the mark and asks \"Keep it?\"; otherwise it calls _ask. Ends with the line \"Step n of 5 <TITLE>: <shown>\".\n\nThe other names used: AiToolAdapter from hscaffold.adapters.ai.ai_tool (ID, DISPLAY_NAME, scopes() -> List[ScopeSpec] with name and root, check_available() -> ToolAvailability with installed and version, lacks()); AiToolConfig from hscaffold.models.config.ai_tools.ai_tool_config; AiToolScope from hscaffold.models.config.ai_tools.enums; ModulesConfig from hscaffold.models.config.modules.modules_config; ProjectManagementTool from hscaffold.models.config.project_management.enums; WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers; SESetupNoAiToolError from hscaffold.modules.setup.exceptions; Registry from hscaffold.registry.registry; RegistryKind from hscaffold.models.registry.enums.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Tests of the setup wizard flow and of the hscaffold init command",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/wizards/wizard/conftest.py",
      "tests/setup/wizards/wizard/test_wizard_flow.py",
      "tests/setup/wizards/wizard/test_wizard_refusals.py",
      "tests/setup/wizards/wizard/test_wizard_interview.py",
      "tests/setup/commands/test_init.py",
      "tests/commands/test_hscaffold.py"
    ],
    "brief": "Write the end-to-end tests of the wizard up to the end of the modules step, and of the `hscaffold init` command, pinned on the interface below. The wizard file has several test classes, so they go in `tests/setup/wizards/wizard/` with a shared `conftest.py`.\n\nApplies:\n- [UC-F1-01](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md#acceptance-criteria), acceptance criteria 1 to 5.\n- [S-F1-01](docs/specs/02-functional/f01-project-setup/screens/s-f1-01-welcome-and-machine-check.md) and [S-F1-02](docs/specs/02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md): the step order project, languages, Git host, project management, AI coding tools, modules; \"Step n of 5\".\n- [BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md): no file written.\n- [BR-F1-04](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md): exits non-zero before any question and names the folder.\n- [BR-F11-07](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md): a key from the interview is shown \"from the interview\" and not asked.\n- [REQ-T09-02](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md): no terminal and no `--config` exits non-zero and asks nothing.\n- [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md), [D39](docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md), [D12](docs/specs/06-decisions/product/d12-wizard-and-configuration-file.md).\n- [Repository layout](docs/specs/03-technical/repository-layout.md#rules-of-the-layout).\n- TICKET.md acceptance criteria 1, 2, 3, 4, 9 and 10.\n\nWizard tests:\n- Use the real `Registry()`, which holds the Python and TypeScript packs of T2.02 and T2.03 and the AI coding tool adapters, and `SetupWizard(folder=tmp_path / ..., version=\"0.1.0\", console=<TerminalConsole over tests.lifecycle.tty.TtyProbe>)`.\n- Script every answer. Assert the welcome screen and the machine check come first and the first question is the project name.\n- Assert that `answers.languages` holds `{id: typescript, toolchain: npm}` for the answer `npm`, and that the folder holds no new file.\n- Test a folder holding `pyproject.toml`: `SESetupFolderHoldsProjectError` naming the folder, with nothing read from stdin.\n- Test a folder holding the manifest (`SESetupFolderAlreadySetUpError`), a non-interactive probe (`SESetupNoTerminalError`, exit code 2, nothing written), `environment={\"PATH\": \"\"}` (`SESetupGitMissingError`), and a `harness.yaml` with `git: {host: gitlab}` (the Git host question not asked, the mark shown).\n- Test Ctrl+C: a stand-in console whose read raises `KeyboardInterrupt` (its own class, in `conftest.py` or a file of its own) makes `init()` return `ExitCode.CANCELLED` and print \"Setup cancelled. Nothing was written.\"\n\nCommand tests (`tests/setup/commands/test_init.py`):\n- Run the console script as a child process (`uv run hscaffold init <folder>` or `python -m` through `HscaffoldCommand.main`) with no terminal: exit code 2, \"No terminal found\" on the output, no question, no file written.\n- `hscaffold --help` lists `init`.\n- Through a pseudo-terminal (`pty`, skipped where it is not available), a folder holding `pyproject.toml` exits 1 and names the folder.\n\nUpdate `tests/commands/test_hscaffold.py` only if it lists the registered commands. No mocks.\n\nInterface (the tests and the code meet on it): hscaffold.modules.setup.wizards.wizard:\n  class SetupWizard\n    CANCELLED_LINE: ClassVar[str] = \"Setup cancelled. Nothing was written.\"\n    def __init__(self, folder: Optional[Path] = None, version: str = \"\", registry: Optional[Registry] = None, console: Optional[TerminalConsole] = None, environment: Optional[Mapping[str, str]] = None, built_modules: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None\n      folder is Path.cwd() when None; registry is Registry() when None; console is TerminalConsole() when None; environment is os.environ when None and is passed to MachineCheck and LanguageStep; built_modules is passed to ModuleStep.\n    answers: WizardAnswers, which is WizardAnswers() until init() has run, then the answers held in memory.\n    def init(self) -> ExitCode\n      1. Raises SESetupNoTerminalError (EXIT_CODE ExitCode.USAGE) when console.probe.is_interactive() is False, before anything else and with nothing asked or written.\n      2. Calls WelcomeScreen(console).show(version, MachineCheck(folder, console.probe, environment).check()), then MachineCheck.require, which raises SESetupGitMissingError or SESetupFolderUnwritableError.\n      3. Calls FolderCheck().check(folder), which raises SESetupFolderAlreadySetUpError or SESetupFolderHoldsProjectError before any question. Then WelcomeScreen.show_folder(result) and WelcomeScreen.wait().\n      4. Calls InterviewAnswers().read(folder), which raises SESetupInterviewAnswerInvalidError (exit code 2).\n      5. Calls answer() of ProjectStep(console, folder), LanguageStep(console, registry, environment=environment), GitHostStep(console, registry), ManagementToolStep(console, registry), AiToolStep(console, registry) and ModuleStep(console, built_modules), in this order, each on the answers the previous one returned.\n      6. Returns ExitCode.SUCCESS with self.answers set, and writes no file: the summary and harness.yaml come with T2.06.\n      A KeyboardInterrupt at any point writes CANCELLED_LINE and returns ExitCode.CANCELLED (130).\n\nhscaffold.commands.init.init:\n  class InitCommand(LifecycleCommand), where LifecycleCommand from hscaffold.commands.lifecycle gives register(app), the abstract callback() and _leave(ctx, code)\n    NAME: ClassVar[str] = \"init\"\n    HELP: ClassVar[str] = \"Set up the harness and the skeleton of a new project.\"\n    FOLDER_HELP: ClassVar[str] = \"Folder of the new project, the current folder when omitted.\"\n    def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None\n    def callback(self) -> Callable[..., None]: returns self.init\n    def init(self, ctx: typer.Context, folder: Annotated[Optional[Path], typer.Argument(help=InitCommand.FOLDER_HELP)] = None) -> None\n      Calls SetupWizard(folder, self.version.read()).init() and leaves with its code through _leave. It holds no branch, loop, try, with or comprehension.\n  hscaffold.commands.hscaffold.HscaffoldCommand.application() registers InitCommand(version=self.version) beside upgrade, uninstall and doctor. An SE exception the wizard raises reaches ErrorReport.guard, which prints its cause and action and exits with its EXIT_CODE.\n\nThe other names used: WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers (languages: List[LanguageChoice], whose entry() gives the harness.yaml entry); ExitCode from hscaffold.exceptions.enums (CANCELLED = 130, FAILURE = 1, SUCCESS = 0, USAGE = 2); the errors SESetupNoTerminalError, SESetupGitMissingError, SESetupFolderUnwritableError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError and SESetupInterviewAnswerInvalidError from hscaffold.modules.setup.exceptions; Registry from hscaffold.registry.registry; TerminalConsole from hscaffold.terminal.consoles.console; PackageVersion from hscaffold.terminal.package_version.",
    "done_when": "`uv run pytest --collect-only -q tests/setup/wizards tests/setup/commands tests/commands/test_hscaffold.py` collects; the only errors allowed are imports of the pinned modules not written yet.",
    "interface": "hscaffold.modules.setup.wizards.wizard:\n  class SetupWizard\n    CANCELLED_LINE: ClassVar[str] = \"Setup cancelled. Nothing was written.\"\n    def __init__(self, folder: Optional[Path] = None, version: str = \"\", registry: Optional[Registry] = None, console: Optional[TerminalConsole] = None, environment: Optional[Mapping[str, str]] = None, built_modules: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None\n      folder is Path.cwd() when None; registry is Registry() when None; console is TerminalConsole() when None; environment is os.environ when None and is passed to MachineCheck and LanguageStep; built_modules is passed to ModuleStep.\n    answers: WizardAnswers, which is WizardAnswers() until init() has run, then the answers held in memory.\n    def init(self) -> ExitCode\n      1. Raises SESetupNoTerminalError (EXIT_CODE ExitCode.USAGE) when console.probe.is_interactive() is False, before anything else and with nothing asked or written.\n      2. Calls WelcomeScreen(console).show(version, MachineCheck(folder, console.probe, environment).check()), then MachineCheck.require, which raises SESetupGitMissingError or SESetupFolderUnwritableError.\n      3. Calls FolderCheck().check(folder), which raises SESetupFolderAlreadySetUpError or SESetupFolderHoldsProjectError before any question. Then WelcomeScreen.show_folder(result) and WelcomeScreen.wait().\n      4. Calls InterviewAnswers().read(folder), which raises SESetupInterviewAnswerInvalidError (exit code 2).\n      5. Calls answer() of ProjectStep(console, folder), LanguageStep(console, registry, environment=environment), GitHostStep(console, registry), ManagementToolStep(console, registry), AiToolStep(console, registry) and ModuleStep(console, built_modules), in this order, each on the answers the previous one returned.\n      6. Returns ExitCode.SUCCESS with self.answers set, and writes no file: the summary and harness.yaml come with T2.06.\n      A KeyboardInterrupt at any point writes CANCELLED_LINE and returns ExitCode.CANCELLED (130).\n\nhscaffold.commands.init.init:\n  class InitCommand(LifecycleCommand), where LifecycleCommand from hscaffold.commands.lifecycle gives register(app), the abstract callback() and _leave(ctx, code)\n    NAME: ClassVar[str] = \"init\"\n    HELP: ClassVar[str] = \"Set up the harness and the skeleton of a new project.\"\n    FOLDER_HELP: ClassVar[str] = \"Folder of the new project, the current folder when omitted.\"\n    def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None\n    def callback(self) -> Callable[..., None]: returns self.init\n    def init(self, ctx: typer.Context, folder: Annotated[Optional[Path], typer.Argument(help=InitCommand.FOLDER_HELP)] = None) -> None\n      Calls SetupWizard(folder, self.version.read()).init() and leaves with its code through _leave. It holds no branch, loop, try, with or comprehension.\n  hscaffold.commands.hscaffold.HscaffoldCommand.application() registers InitCommand(version=self.version) beside upgrade, uninstall and doctor. An SE exception the wizard raises reaches ErrorReport.guard, which prints its cause and action and exits with its EXIT_CODE.\n\nThe other names used: WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers (languages: List[LanguageChoice], whose entry() gives the harness.yaml entry); ExitCode from hscaffold.exceptions.enums (CANCELLED = 130, FAILURE = 1, SUCCESS = 0, USAGE = 2); the errors SESetupNoTerminalError, SESetupGitMissingError, SESetupFolderUnwritableError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError and SESetupInterviewAnswerInvalidError from hscaffold.modules.setup.exceptions; Registry from hscaffold.registry.registry; TerminalConsole from hscaffold.terminal.consoles.console; PackageVersion from hscaffold.terminal.package_version.",
    "wave": 1
  },
  {
    "id": "K10",
    "title": "Setup models: CheckResult, CheckStatus, LanguageChoice, WizardAnswers",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/models/setup/__init__.py",
      "src/hscaffold/models/setup/check_results/__init__.py",
      "src/hscaffold/models/setup/check_results/check_result.py",
      "src/hscaffold/models/setup/check_results/enums.py",
      "src/hscaffold/models/setup/check_results/exceptions/__init__.py",
      "src/hscaffold/models/setup/check_results/exceptions/check_result_exceptions.py",
      "src/hscaffold/models/setup/language_choices/__init__.py",
      "src/hscaffold/models/setup/language_choices/language_choice.py",
      "src/hscaffold/models/setup/language_choices/exceptions/__init__.py",
      "src/hscaffold/models/setup/language_choices/exceptions/language_choice_exceptions.py",
      "src/hscaffold/models/setup/wizard_answers/__init__.py",
      "src/hscaffold/models/setup/wizard_answers/wizard_answers.py",
      "src/hscaffold/models/setup/wizard_answers/exceptions/__init__.py",
      "src/hscaffold/models/setup/wizard_answers/exceptions/wizard_answers_exceptions.py"
    ],
    "brief": "Create the models domain `hscaffold.models.setup` with the three Pydantic models of the interface below, their enum and their exceptions. These are the in-memory answers of the wizard: nothing is written before the summary.\n\nApplies: [UC-F1-02](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md) (`languages` entries), [D39](docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md#choice) (`{id, toolchain}`), [E-F1-01](docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md), [BR-F11-07](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md), [S-F1-01](docs/specs/02-functional/f01-project-setup/screens/s-f1-01-welcome-and-machine-check.md), [BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), [Repository layout](docs/specs/03-technical/repository-layout.md#rules-of-the-layout).\n\nRules (AGENT.md, top section and Pydantic models):\n- `models/` imports only `hscaffold.models` and `hscaffold.exceptions`, never logs, and has no `@classmethod`.\n- Every field has `Field(description=...)` and a `validate_<field>` validator in `mode=\"before\"` that raises its own exception with `Invalid <field>: {value!r}.` then `Must be ...` (message-lines rule).\n- Reject `bool` where a number is expected, strip strings, and use `extra=\"forbid\"` and `frozen=True`.\n- `enums.py` holds `CheckStatus` with `@unique`, its members under `Attributes:`.\n- Each `exceptions/__init__.py` re-exports a sorted `__all__`, base class first in the grouped file.\n- Google docstrings everywhere, British English, at most five Python files per folder.\n\nDo not change `HarnessConfig`: it keeps `languages: List[str]`. Writing `{id, toolchain}` to `harness.yaml` is T2.06's.\n\nInterface (the tests and the code meet on it): Package hscaffold.models.setup (new). Its models import only hscaffold.models and hscaffold.exceptions, never log, are Pydantic, and have no @classmethod. Every exception takes (cause: str, action: str) from SEException, and SEInvalidModelException has EXIT_CODE = ExitCode.USAGE.\n\nhscaffold.models.setup.check_results.enums:\n  @unique class CheckStatus(StrEnum): FAIL = \"fail\"; OK = \"ok\"; WARN = \"warn\"\n\nhscaffold.models.setup.check_results.check_result:\n  class CheckResult(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    name: str              required, stripped, non-empty, else SECheckResultInvalidName\n    status: CheckStatus    required, a CheckStatus or its value, else SECheckResultInvalidStatus\n    detail: str = \"\"       a string, stripped, may be empty; None becomes \"\"; else SECheckResultInvalidDetail\n    required: bool = True  a bool only (an int is refused); None becomes True; else SECheckResultInvalidRequired\nhscaffold.models.setup.check_results.exceptions re-exports, in a sorted __all__, from check_result_exceptions.py: SEInvalidCheckResultException(SEInvalidModelException), and SECheckResultInvalidDetail, SECheckResultInvalidName, SECheckResultInvalidRequired and SECheckResultInvalidStatus, each a subclass of SEInvalidCheckResultException.\n\nhscaffold.models.setup.language_choices.language_choice:\n  class LanguageChoice(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    id: str                          required, stripped, non-empty, else SELanguageChoiceInvalidId\n    toolchain: Optional[str] = None  None means the pack's default (its first declared toolchain); else a stripped, non-empty string, else SELanguageChoiceInvalidToolchain\n    @model_validator(mode=\"before\") validate_entry: a str value becomes {\"id\": value}; a mapping passes; anything else raises SELanguageChoiceInvalidEntry\n    def entry(self) -> Union[str, Dict[str, str]]: the harness.yaml entry, the id when toolchain is None, else {\"id\": id, \"toolchain\": toolchain}\n  So LanguageChoice.model_validate(\"python\") == LanguageChoice(id=\"python\"), and LanguageChoice(id=\"typescript\", toolchain=\"npm\").entry() == {\"id\": \"typescript\", \"toolchain\": \"npm\"}.\nhscaffold.models.setup.language_choices.exceptions re-exports, in a sorted __all__, from language_choice_exceptions.py: SEInvalidLanguageChoiceException(SEInvalidModelException), and SELanguageChoiceInvalidEntry, SELanguageChoiceInvalidId and SELanguageChoiceInvalidToolchain, each a subclass of it.\n\nhscaffold.models.setup.wizard_answers.wizard_answers:\n  class WizardAnswers(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    INTERVIEW_KEYS: ClassVar[Tuple[str, ...]] = (\"project\", \"languages\", \"git\", \"project-management\", \"ai-tools\", \"modules\")\n    project: Optional[ProjectConfig] = None\n    languages: List[LanguageChoice] = []      None becomes []; the ids must be distinct, else SEWizardAnswersInvalidLanguages\n    git: Optional[GitConfig] = None\n    project_management: Optional[ProjectManagementConfig] = None\n    ai_tools: List[AiToolConfig] = []         None becomes []; the ids must be distinct, else SEWizardAnswersInvalidAiTools\n    modules: Optional[ModulesConfig] = None\n    from_interview: List[str] = []            None becomes []; distinct values, each in INTERVIEW_KEYS, else SEWizardAnswersInvalidFromInterview\n  The imports: ProjectConfig from hscaffold.models.config.project.project_config, GitConfig from hscaffold.models.config.git.git_config, ProjectManagementConfig from hscaffold.models.config.project_management.project_management_config, AiToolConfig from hscaffold.models.config.ai_tools.ai_tool_config, ModulesConfig from hscaffold.models.config.modules.modules_config, LanguageChoice from hscaffold.models.setup.language_choices.language_choice.\nhscaffold.models.setup.wizard_answers.exceptions re-exports, in a sorted __all__, from wizard_answers_exceptions.py: SEInvalidWizardAnswersException(SEInvalidModelException), and SEWizardAnswersInvalidAiTools, SEWizardAnswersInvalidFromInterview and SEWizardAnswersInvalidLanguages, each a subclass of it.",
    "done_when": "`uv run pytest tests/models/setup -n 2` passes, `uv run pytest tests/conventions -n 2` passes, and `uv run ruff check src/hscaffold/models/setup` and `uv run mypy src` report nothing.",
    "interface": "Package hscaffold.models.setup (new). Its models import only hscaffold.models and hscaffold.exceptions, never log, are Pydantic, and have no @classmethod. Every exception takes (cause: str, action: str) from SEException, and SEInvalidModelException has EXIT_CODE = ExitCode.USAGE.\n\nhscaffold.models.setup.check_results.enums:\n  @unique class CheckStatus(StrEnum): FAIL = \"fail\"; OK = \"ok\"; WARN = \"warn\"\n\nhscaffold.models.setup.check_results.check_result:\n  class CheckResult(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    name: str              required, stripped, non-empty, else SECheckResultInvalidName\n    status: CheckStatus    required, a CheckStatus or its value, else SECheckResultInvalidStatus\n    detail: str = \"\"       a string, stripped, may be empty; None becomes \"\"; else SECheckResultInvalidDetail\n    required: bool = True  a bool only (an int is refused); None becomes True; else SECheckResultInvalidRequired\nhscaffold.models.setup.check_results.exceptions re-exports, in a sorted __all__, from check_result_exceptions.py: SEInvalidCheckResultException(SEInvalidModelException), and SECheckResultInvalidDetail, SECheckResultInvalidName, SECheckResultInvalidRequired and SECheckResultInvalidStatus, each a subclass of SEInvalidCheckResultException.\n\nhscaffold.models.setup.language_choices.language_choice:\n  class LanguageChoice(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    id: str                          required, stripped, non-empty, else SELanguageChoiceInvalidId\n    toolchain: Optional[str] = None  None means the pack's default (its first declared toolchain); else a stripped, non-empty string, else SELanguageChoiceInvalidToolchain\n    @model_validator(mode=\"before\") validate_entry: a str value becomes {\"id\": value}; a mapping passes; anything else raises SELanguageChoiceInvalidEntry\n    def entry(self) -> Union[str, Dict[str, str]]: the harness.yaml entry, the id when toolchain is None, else {\"id\": id, \"toolchain\": toolchain}\n  So LanguageChoice.model_validate(\"python\") == LanguageChoice(id=\"python\"), and LanguageChoice(id=\"typescript\", toolchain=\"npm\").entry() == {\"id\": \"typescript\", \"toolchain\": \"npm\"}.\nhscaffold.models.setup.language_choices.exceptions re-exports, in a sorted __all__, from language_choice_exceptions.py: SEInvalidLanguageChoiceException(SEInvalidModelException), and SELanguageChoiceInvalidEntry, SELanguageChoiceInvalidId and SELanguageChoiceInvalidToolchain, each a subclass of it.\n\nhscaffold.models.setup.wizard_answers.wizard_answers:\n  class WizardAnswers(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    INTERVIEW_KEYS: ClassVar[Tuple[str, ...]] = (\"project\", \"languages\", \"git\", \"project-management\", \"ai-tools\", \"modules\")\n    project: Optional[ProjectConfig] = None\n    languages: List[LanguageChoice] = []      None becomes []; the ids must be distinct, else SEWizardAnswersInvalidLanguages\n    git: Optional[GitConfig] = None\n    project_management: Optional[ProjectManagementConfig] = None\n    ai_tools: List[AiToolConfig] = []         None becomes []; the ids must be distinct, else SEWizardAnswersInvalidAiTools\n    modules: Optional[ModulesConfig] = None\n    from_interview: List[str] = []            None becomes []; distinct values, each in INTERVIEW_KEYS, else SEWizardAnswersInvalidFromInterview\n  The imports: ProjectConfig from hscaffold.models.config.project.project_config, GitConfig from hscaffold.models.config.git.git_config, ProjectManagementConfig from hscaffold.models.config.project_management.project_management_config, AiToolConfig from hscaffold.models.config.ai_tools.ai_tool_config, ModulesConfig from hscaffold.models.config.modules.modules_config, LanguageChoice from hscaffold.models.setup.language_choices.language_choice.\nhscaffold.models.setup.wizard_answers.exceptions re-exports, in a sorted __all__, from wizard_answers_exceptions.py: SEInvalidWizardAnswersException(SEInvalidModelException), and SEWizardAnswersInvalidAiTools, SEWizardAnswersInvalidFromInterview and SEWizardAnswersInvalidLanguages, each a subclass of it.",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "HarnessConfigFile.read_data: read harness.yaml without validating it",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/config/harness_config_file.py"
    ],
    "brief": "Add the public method `read_data` to `HarnessConfigFile`. The class that reads and writes `harness.yaml` must also be the one that reads a partial file key by key (AGENT.md, \"One class and one file per entity\"). The wizard uses it to reuse the answers the requirements interview wrote before `init`.\n\nReuse the private `_read` and `_parse`. Put the method under \"Publicly Exposed Methods\", with sync methods before async ones, and give it a Google docstring with `Args:`, `Returns:` and `Raises:`. Log the path at DEBUG and never a value.\n\nApplies: [BR-F11-07](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md), [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), [E-F1-01](docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md).\n\nInterface (the tests and the code meet on it): hscaffold.config.harness_config_file.HarnessConfigFile gains one public sync method, beside load, validate, dump and write, under \"Publicly Exposed Methods\":\n  def read_data(self, path: Path) -> JsonValue\n    Reads and parses harness.yaml without validating it against HarnessConfig, so that a partial file (the keys the requirements interview wrote) can be read key by key.\n    Returns: the parsed YAML, a dict for a mapping file and None for an empty file. The file is never changed.\n    Raises, as load does, from hscaffold.config.exceptions: SEHarnessFileMissing when the path does not exist; SEHarnessFileUnreadable when it is a folder, cannot be read or is not UTF-8; SEHarnessFileUnparsable when the YAML is invalid.\n    Logs the path at DEBUG, and never a value of the file.",
    "done_when": "`uv run pytest tests/config -n 2` and `uv run pytest tests/conventions -n 2` pass, and `uv run ruff check src/hscaffold/config` and `uv run mypy src` report nothing.",
    "interface": "hscaffold.config.harness_config_file.HarnessConfigFile gains one public sync method, beside load, validate, dump and write, under \"Publicly Exposed Methods\":\n  def read_data(self, path: Path) -> JsonValue\n    Reads and parses harness.yaml without validating it against HarnessConfig, so that a partial file (the keys the requirements interview wrote) can be read key by key.\n    Returns: the parsed YAML, a dict for a mapping file and None for an empty file. The file is never changed.\n    Raises, as load does, from hscaffold.config.exceptions: SEHarnessFileMissing when the path does not exist; SEHarnessFileUnreadable when it is a folder, cannot be read or is not UTF-8; SEHarnessFileUnparsable when the YAML is invalid.\n    Logs the path at DEBUG, and never a value of the file.",
    "wave": 2
  },
  {
    "id": "K12",
    "title": "ExitCode.CANCELLED = 130",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/exceptions/enums.py"
    ],
    "brief": "Add the member `CANCELLED = 130` to `ExitCode` and document it under `Attributes:`. The wizard returns it on Ctrl+C.\n\nApplies: [UC-F1-01](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md#error-flows) (exit code 130, Proposed, taken as written as TICKET.md assumes) and [S-F1-01](docs/specs/02-functional/f01-project-setup/screens/s-f1-01-welcome-and-machine-check.md#actions). Keep `@unique` and the other members.\n\nInterface (the tests and the code meet on it): hscaffold.exceptions.enums.ExitCode(IntEnum) gains CANCELLED = 130, documented under Attributes: as \"The person cancelled the command with Ctrl+C, and nothing was written.\" FAILURE = 1, SUCCESS = 0 and USAGE = 2 are unchanged, and @unique is kept.",
    "done_when": "`uv run pytest tests/exceptions -n 2` and `uv run pytest tests/conventions -n 2` pass, and `uv run mypy src` reports nothing.",
    "interface": "hscaffold.exceptions.enums.ExitCode(IntEnum) gains CANCELLED = 130, documented under Attributes: as \"The person cancelled the command with Ctrl+C, and nothing was written.\" FAILURE = 1, SUCCESS = 0 and USAGE = 2 are unchanged, and @unique is kept.",
    "wave": 2
  },
  {
    "id": "K13",
    "title": "Setup errors, folder check, machine check, welcome screen and token check",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K10"
    ],
    "files": [
      "src/hscaffold/modules/setup/exceptions/__init__.py",
      "src/hscaffold/modules/setup/exceptions/setup_errors.py",
      "src/hscaffold/modules/setup/folders/__init__.py",
      "src/hscaffold/modules/setup/folders/folder_check.py",
      "src/hscaffold/modules/setup/machines/__init__.py",
      "src/hscaffold/modules/setup/machines/machine_check.py",
      "src/hscaffold/modules/setup/welcomes/__init__.py",
      "src/hscaffold/modules/setup/welcomes/welcome_screen.py",
      "src/hscaffold/modules/setup/tokens/__init__.py",
      "src/hscaffold/modules/setup/tokens/token_check.py"
    ],
    "brief": "Implement, in `src/hscaffold/modules/setup/`, the error family of the setup and the four pieces of the first screen of `hscaffold init`, exactly as the interface below pins them.\n\nApplies:\n- [S-F1-01](docs/specs/02-functional/f01-project-setup/screens/s-f1-01-welcome-and-machine-check.md): the mock-up and the states.\n- [UC-F1-01](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md): the main flow, steps 2 to 4, and the error flows.\n- [BR-F1-04](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md#examples): the ignored operating-system files are fixed in the engine.\n- [BR-F1-06](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md).\n- [BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md): read only.\n- [Accessibility](docs/specs/05-non-functional/accessibility.md#measure) and [Performance](docs/specs/05-non-functional/performance.md#measure): the checks run in under one second, with no network.\n- [Repository layout](docs/specs/03-technical/repository-layout.md#rules-of-the-layout).\n\nRules (AGENT.md):\n- Each folder is one entity (`folders/folder_check.py`...), with one class per file.\n- Each class stores its own logger (`self.logger = logger if logger else getLogger(__name__)`). Log at ERROR just before each raise, with lazy arguments and the message-lines shape, and never log a value that may be a secret.\n- `match`/`case` on `CheckStatus`. Subprocess `git --version` uses `VERSION_TIMEOUT_S` and the `environment` PATH (`shutil.which(..., path=...)`).\n- Open files with `encoding=\"utf-8\"`. No module-level code. Google docstrings.\n- `exceptions/__init__.py` re-exports a sorted `__all__`.\n\nInterface (the tests and the code meet on it): hscaffold.modules.setup.exceptions is a package whose __init__ re-exports, in a sorted __all__, from setup_errors.py (base class first). Every class takes (cause: str, action: str) from SEException:\n  class SESetupError(SEError), EXIT_CODE = ExitCode.FAILURE\n  class SESetupFolderAlreadySetUpError(SESetupError), FAILURE: the folder holds the manifest of a finished setup; the action names `hscaffold upgrade`\n  class SESetupFolderHoldsProjectError(SESetupError), FAILURE: the cause names the folder and the entry found; the action names `hscaffold adopt`\n  class SESetupFolderUnwritableError(SESetupError), FAILURE: names the folder\n  class SESetupGitMissingError(SESetupError), FAILURE: cause \"Git was not found.\", action \"Install Git, then run `hscaffold init` again.\"\n  class SESetupInterviewAnswerInvalidError(SESetupError), EXIT_CODE = ExitCode.USAGE\n  class SESetupNoAiToolError(SESetupError), FAILURE: no AI coding tool adapter is installed\n  class SESetupNoPackError(SESetupError), FAILURE: cause \"No pack installed.\", action \"Install one, then run `hscaffold init` again.\"\n  class SESetupNoTerminalError(SESetupError), EXIT_CODE = ExitCode.USAGE: cause \"No terminal found.\", action \"Give `--config harness.yaml`.\"\n  class SESetupToolchainUnknownError(SESetupError), EXIT_CODE = ExitCode.USAGE: names the pack, the toolchain and every declared toolchain\n\nhscaffold.modules.setup.folders.folder_check:\n  class FolderCheck\n    IGNORED_NAMES: ClassVar[FrozenSet[str]] = frozenset({\".git\", \".DS_Store\", \"Thumbs.db\"})\n    INTERVIEW_NAMES: ClassVar[FrozenSet[str]] = frozenset({\"INTERVIEW.md\", \"harness.yaml\"})\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def check(self, folder: Path) -> CheckResult\n      Returns CheckResult(name=\"Folder\", status=CheckStatus.OK, detail=<text naming the folder>) for a folder that does not exist, an empty one, or one holding only IGNORED_NAMES and INTERVIEW_NAMES entries.\n      Raises SESetupFolderAlreadySetUpError when the manifest (ManifestFile.FOLDER_NAME / ManifestFile.FILE_NAME, from hscaffold.managed.manifests.manifest_file) exists. Raises SESetupFolderHoldsProjectError otherwise, naming the folder and the first other entry, in sorted order (a lone README.md counts).\n      Reads only and writes nothing.\n\nhscaffold.modules.setup.machines.machine_check:\n  class MachineCheck\n    GIT_EXECUTABLE: ClassVar[str] = \"git\"\n    VERSION_TIMEOUT_S: ClassVar[int] = 10\n    def __init__(self, folder: Path, probe: ModeProbe, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None\n      environment is os.environ when None, and its PATH is where git is looked up.\n    def check(self) -> List[CheckResult]\n      Returns four results, all required=True, in this order and with these names:\n        \"Operating system\": OK, the system, its release and the machine.\n        \"Terminal\": OK, interactive or not, the width and colour or plain, read from the probe.\n        \"Git\": OK with the version read from `git --version`, or FAIL with detail \"not found\" when git is not on PATH.\n        \"Write access\": OK naming the folder, or FAIL when the folder (or its nearest existing parent, when it does not exist yet) is not writable.\n      Never raises, and writes nothing.\n    def require(self, results: Sequence[CheckResult]) -> None\n      Raises SESetupGitMissingError when \"Git\" failed, and SESetupFolderUnwritableError naming the folder when \"Write access\" failed. Returns when no required result failed.\n\nhscaffold.modules.setup.welcomes.welcome_screen:\n  class WelcomeScreen\n    TITLE: ClassVar[str] = \"Harness-Scaffold project setup\"\n    START_LINE: ClassVar[str] = \"Press Enter to start, Ctrl+C to cancel.\"\n    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    def show(self, version: str, results: Sequence[CheckResult]) -> None\n      Writes a header with \"hscaffold <version>\" and TITLE, then the lines \"Set up the harness and the skeleton of a new project.\" and \"Nothing is written until you confirm the summary.\", then \"Machine check\" and one line per result: its word (ok, warn or fail), its name and its detail. The line kind is chosen with match/case: OK is LineKind.DONE, WARN is LineKind.WARNING, FAIL is LineKind.FAILED.\n    def show_folder(self, result: CheckResult) -> None\n      Writes \"Folder check\" and the result's line.\n    def wait(self) -> None\n      Writes START_LINE and reads one line through console.read.\n\nhscaffold.modules.setup.tokens.token_check:\n  class TokenCheck\n    TOKEN_PREFIXES: ClassVar[Tuple[str, ...]] = (\"ghp_\", \"gho_\", \"ghu_\", \"ghs_\", \"ghr_\", \"github_pat_\", \"glpat-\", \"xoxb-\", \"xoxp-\", \"ATATT\")\n    TOKEN_CHARS_MIN: ClassVar[int] = 32\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def looks_like_token(self, value: str) -> bool\n      True when the stripped value starts with one of TOKEN_PREFIXES, or is one word of at least TOKEN_CHARS_MIN characters, made only of letters, digits, \"_\" and \"-\", holding both letters and digits.\n      False for an address holding \"://\", for an empty value, and for a short project key such as \"ACME\".\n\nThe other names used: CheckResult from hscaffold.models.setup.check_results.check_result; CheckStatus from hscaffold.models.setup.check_results.enums; ModeProbe from hscaffold.terminal.modes.mode; TerminalConsole from hscaffold.terminal.consoles.console; LineKind from hscaffold.terminal.themes.enums; ExitCode from hscaffold.exceptions.enums.",
    "done_when": "`uv run pytest tests/setup/exceptions tests/setup/folders tests/setup/machines tests/setup/welcomes tests/setup/tokens -n 2` passes, `uv run pytest tests/conventions -n 2` passes, and `uv run ruff check src/hscaffold/modules/setup` and `uv run mypy src` report nothing.",
    "interface": "hscaffold.modules.setup.exceptions is a package whose __init__ re-exports, in a sorted __all__, from setup_errors.py (base class first). Every class takes (cause: str, action: str) from SEException:\n  class SESetupError(SEError), EXIT_CODE = ExitCode.FAILURE\n  class SESetupFolderAlreadySetUpError(SESetupError), FAILURE: the folder holds the manifest of a finished setup; the action names `hscaffold upgrade`\n  class SESetupFolderHoldsProjectError(SESetupError), FAILURE: the cause names the folder and the entry found; the action names `hscaffold adopt`\n  class SESetupFolderUnwritableError(SESetupError), FAILURE: names the folder\n  class SESetupGitMissingError(SESetupError), FAILURE: cause \"Git was not found.\", action \"Install Git, then run `hscaffold init` again.\"\n  class SESetupInterviewAnswerInvalidError(SESetupError), EXIT_CODE = ExitCode.USAGE\n  class SESetupNoAiToolError(SESetupError), FAILURE: no AI coding tool adapter is installed\n  class SESetupNoPackError(SESetupError), FAILURE: cause \"No pack installed.\", action \"Install one, then run `hscaffold init` again.\"\n  class SESetupNoTerminalError(SESetupError), EXIT_CODE = ExitCode.USAGE: cause \"No terminal found.\", action \"Give `--config harness.yaml`.\"\n  class SESetupToolchainUnknownError(SESetupError), EXIT_CODE = ExitCode.USAGE: names the pack, the toolchain and every declared toolchain\n\nhscaffold.modules.setup.folders.folder_check:\n  class FolderCheck\n    IGNORED_NAMES: ClassVar[FrozenSet[str]] = frozenset({\".git\", \".DS_Store\", \"Thumbs.db\"})\n    INTERVIEW_NAMES: ClassVar[FrozenSet[str]] = frozenset({\"INTERVIEW.md\", \"harness.yaml\"})\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def check(self, folder: Path) -> CheckResult\n      Returns CheckResult(name=\"Folder\", status=CheckStatus.OK, detail=<text naming the folder>) for a folder that does not exist, an empty one, or one holding only IGNORED_NAMES and INTERVIEW_NAMES entries.\n      Raises SESetupFolderAlreadySetUpError when the manifest (ManifestFile.FOLDER_NAME / ManifestFile.FILE_NAME, from hscaffold.managed.manifests.manifest_file) exists. Raises SESetupFolderHoldsProjectError otherwise, naming the folder and the first other entry, in sorted order (a lone README.md counts).\n      Reads only and writes nothing.\n\nhscaffold.modules.setup.machines.machine_check:\n  class MachineCheck\n    GIT_EXECUTABLE: ClassVar[str] = \"git\"\n    VERSION_TIMEOUT_S: ClassVar[int] = 10\n    def __init__(self, folder: Path, probe: ModeProbe, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None\n      environment is os.environ when None, and its PATH is where git is looked up.\n    def check(self) -> List[CheckResult]\n      Returns four results, all required=True, in this order and with these names:\n        \"Operating system\": OK, the system, its release and the machine.\n        \"Terminal\": OK, interactive or not, the width and colour or plain, read from the probe.\n        \"Git\": OK with the version read from `git --version`, or FAIL with detail \"not found\" when git is not on PATH.\n        \"Write access\": OK naming the folder, or FAIL when the folder (or its nearest existing parent, when it does not exist yet) is not writable.\n      Never raises, and writes nothing.\n    def require(self, results: Sequence[CheckResult]) -> None\n      Raises SESetupGitMissingError when \"Git\" failed, and SESetupFolderUnwritableError naming the folder when \"Write access\" failed. Returns when no required result failed.\n\nhscaffold.modules.setup.welcomes.welcome_screen:\n  class WelcomeScreen\n    TITLE: ClassVar[str] = \"Harness-Scaffold project setup\"\n    START_LINE: ClassVar[str] = \"Press Enter to start, Ctrl+C to cancel.\"\n    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    def show(self, version: str, results: Sequence[CheckResult]) -> None\n      Writes a header with \"hscaffold <version>\" and TITLE, then the lines \"Set up the harness and the skeleton of a new project.\" and \"Nothing is written until you confirm the summary.\", then \"Machine check\" and one line per result: its word (ok, warn or fail), its name and its detail. The line kind is chosen with match/case: OK is LineKind.DONE, WARN is LineKind.WARNING, FAIL is LineKind.FAILED.\n    def show_folder(self, result: CheckResult) -> None\n      Writes \"Folder check\" and the result's line.\n    def wait(self) -> None\n      Writes START_LINE and reads one line through console.read.\n\nhscaffold.modules.setup.tokens.token_check:\n  class TokenCheck\n    TOKEN_PREFIXES: ClassVar[Tuple[str, ...]] = (\"ghp_\", \"gho_\", \"ghu_\", \"ghs_\", \"ghr_\", \"github_pat_\", \"glpat-\", \"xoxb-\", \"xoxp-\", \"ATATT\")\n    TOKEN_CHARS_MIN: ClassVar[int] = 32\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def looks_like_token(self, value: str) -> bool\n      True when the stripped value starts with one of TOKEN_PREFIXES, or is one word of at least TOKEN_CHARS_MIN characters, made only of letters, digits, \"_\" and \"-\", holding both letters and digits.\n      False for an address holding \"://\", for an empty value, and for a short project key such as \"ACME\".\n\nThe other names used: CheckResult from hscaffold.models.setup.check_results.check_result; CheckStatus from hscaffold.models.setup.check_results.enums; ModeProbe from hscaffold.terminal.modes.mode; TerminalConsole from hscaffold.terminal.consoles.console; LineKind from hscaffold.terminal.themes.enums; ExitCode from hscaffold.exceptions.enums.",
    "wave": 3
  },
  {
    "id": "K22",
    "title": "READMEs of src/hscaffold/config and src/hscaffold/exceptions with their graphs",
    "agent": "doc-writer",
    "depends_on": [
      "K11",
      "K12"
    ],
    "files": [
      "src/hscaffold/config/README.md",
      "src/hscaffold/config/.graphify/graph.svg",
      "src/hscaffold/config/.graphify/GRAPH_REPORT.md",
      "src/hscaffold/exceptions/README.md",
      "src/hscaffold/exceptions/.graphify/graph.svg",
      "src/hscaffold/exceptions/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Update two READMEs.\n- **`src/hscaffold/config/README.md`:** describe the new `HarnessConfigFile.read_data(path)`. It reads and parses `harness.yaml` without validating it, so that the setup wizard reuses, key by key, the answers the requirements interview wrote ([BR-F11-07](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md), [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md)).\n- **`src/hscaffold/exceptions/README.md`:** add the exit code `ExitCode.CANCELLED` (130), returned when the person presses Ctrl+C ([UC-F1-01](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md#error-flows)).\n\nKeep the root README's shape (the `readme` skill, TKT-29). Redraw both graphs with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Write in British English, with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/config` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/exceptions` print nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K14",
    "title": "Interview answers reader and the WizardStep base",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K10",
      "K11",
      "K13"
    ],
    "files": [
      "src/hscaffold/modules/setup/interviews/__init__.py",
      "src/hscaffold/modules/setup/interviews/interview_answers.py",
      "src/hscaffold/modules/setup/steps/__init__.py",
      "src/hscaffold/modules/setup/steps/step.py"
    ],
    "brief": "Implement `InterviewAnswers`, which turns the keys the requirements interview wrote to `harness.yaml` into prefilled `WizardAnswers`, and the abstract `WizardStep`, which every wizard step subclasses (header, `[from the interview]` with \"Keep it? [Y/n]\", done line). Follow the interface below exactly.\n\nApplies:\n- [BR-F11-07](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md#examples): a key present is used, an absent key is asked, and an invalid value exits with code 2 naming the field.\n- [UC-F1-01](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md#alternative-flows), alternative flow 6b, and the 2c, 2d and 3b alternative flows of UC-F1-02 to UC-F1-05.\n- [S-F1-02](docs/specs/02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md#actions): the pre-filled step, the Done state and the accessibility notes.\n- [E-F1-01](docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md).\n- [BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md): nothing written.\n- [D12](docs/specs/06-decisions/product/d12-wizard-and-configuration-file.md).\n\nRules (AGENT.md):\n- Catch specific exceptions and keep the cause (`raise ... from error`). Log at ERROR before raising, never a value of the file.\n- `match`/`case` where you branch on an enum.\n- The internal helpers start with an underscore, under the Internal banner. The abstract helpers have docstrings.\n- Each class stores its own logger.\n\nInterface (the tests and the code meet on it): hscaffold.modules.setup.interviews.interview_answers:\n  class InterviewAnswers\n    CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def read(self, folder: Path) -> WizardAnswers\n      Returns WizardAnswers() when the folder holds no harness.yaml.\n      Otherwise reads the file with HarnessConfigFile().read_data(path) (hscaffold.config.harness_config_file) and takes each key of WizardAnswers.INTERVIEW_KEYS present at the top level:\n        \"project\": ProjectConfig.model_validate\n        \"languages\": a list of LanguageChoice.model_validate(entry)\n        \"git\": GitConfig.model_validate\n        \"project-management\": ProjectManagementConfig.model_validate\n        \"ai-tools\": a list of AiToolConfig.model_validate(entry)\n        \"modules\": ModulesConfig.model_validate\n      Returns WizardAnswers with those fields set, and from_interview = the keys taken, in INTERVIEW_KEYS order. Other top-level keys are left alone, with a DEBUG log.\n      Raises SESetupInterviewAnswerInvalidError (EXIT_CODE ExitCode.USAGE), naming the key and keeping the cause with `from error`, when the file cannot be read or parsed (SEHarnessFileError), is not a mapping, or a key's value is refused (SEInvalidModelException, or pydantic ValidationError). Never logs a value.\n\nhscaffold.modules.setup.steps.step:\n  class WizardStep(ABC)\n    STEP_COUNT: ClassVar[int] = 5\n    FROM_INTERVIEW: ClassVar[str] = \"[from the interview]\"\n    NUMBER: ClassVar[int]   set by each step: 1 project, 2 languages, 3 Git host and project management, 4 AI coding tools, 5 modules\n    TITLE: ClassVar[str]    set by each step\n    KEY: ClassVar[str]      the WizardAnswers.INTERVIEW_KEYS entry the step answers\n    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None   (sets self.console and self.logger)\n    Internal and abstract, written by each step:\n      def _ask(self, answers: WizardAnswers) -> WizardAnswers: asks the step's questions and returns the answers with the step's field set\n      def _shown(self, answers: WizardAnswers) -> str: the step's answer in words, such as \"Python, TypeScript\"\n    Internal and concrete:\n      def _check(self, answers: WizardAnswers) -> WizardAnswers: checks an answer kept from the interview; by default returns it unchanged\n      def _header(self, subtitle: Optional[str] = None) -> None: writes \"Step {NUMBER} of {STEP_COUNT}   {TITLE}\", followed by \" · {subtitle}\" when one is given\n    def answer(self, answers: WizardAnswers) -> WizardAnswers\n      Writes the header first.\n      When KEY is in answers.from_interview: runs _check, writes the _shown value with FROM_INTERVIEW and \"(answered in INTERVIEW.md)\", then asks ConfirmPrompt(console, \"Keep it?\", KEY, default=True). Yes keeps the answers and asks nothing else. No removes KEY from from_interview and calls _ask.\n      Otherwise it calls _ask.\n      Ends with the line \"Step {NUMBER} of {STEP_COUNT} {TITLE}: {shown}\", and returns the new WizardAnswers (built with model_copy(update=...)). Never writes a file.\n\nThe other names used: WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers (fields project, languages, git, project_management, ai_tools, modules, from_interview, and INTERVIEW_KEYS); LanguageChoice from hscaffold.models.setup.language_choices.language_choice; SESetupInterviewAnswerInvalidError from hscaffold.modules.setup.exceptions; ConfirmPrompt from hscaffold.terminal.prompts.prompt_confirm; TerminalConsole from hscaffold.terminal.consoles.console.",
    "done_when": "`uv run pytest tests/setup/interviews tests/setup/steps -n 2` passes, `uv run pytest tests/conventions -n 2` passes, and `uv run ruff check src/hscaffold/modules/setup` and `uv run mypy src` report nothing.",
    "interface": "hscaffold.modules.setup.interviews.interview_answers:\n  class InterviewAnswers\n    CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def read(self, folder: Path) -> WizardAnswers\n      Returns WizardAnswers() when the folder holds no harness.yaml.\n      Otherwise reads the file with HarnessConfigFile().read_data(path) (hscaffold.config.harness_config_file) and takes each key of WizardAnswers.INTERVIEW_KEYS present at the top level:\n        \"project\": ProjectConfig.model_validate\n        \"languages\": a list of LanguageChoice.model_validate(entry)\n        \"git\": GitConfig.model_validate\n        \"project-management\": ProjectManagementConfig.model_validate\n        \"ai-tools\": a list of AiToolConfig.model_validate(entry)\n        \"modules\": ModulesConfig.model_validate\n      Returns WizardAnswers with those fields set, and from_interview = the keys taken, in INTERVIEW_KEYS order. Other top-level keys are left alone, with a DEBUG log.\n      Raises SESetupInterviewAnswerInvalidError (EXIT_CODE ExitCode.USAGE), naming the key and keeping the cause with `from error`, when the file cannot be read or parsed (SEHarnessFileError), is not a mapping, or a key's value is refused (SEInvalidModelException, or pydantic ValidationError). Never logs a value.\n\nhscaffold.modules.setup.steps.step:\n  class WizardStep(ABC)\n    STEP_COUNT: ClassVar[int] = 5\n    FROM_INTERVIEW: ClassVar[str] = \"[from the interview]\"\n    NUMBER: ClassVar[int]   set by each step: 1 project, 2 languages, 3 Git host and project management, 4 AI coding tools, 5 modules\n    TITLE: ClassVar[str]    set by each step\n    KEY: ClassVar[str]      the WizardAnswers.INTERVIEW_KEYS entry the step answers\n    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None   (sets self.console and self.logger)\n    Internal and abstract, written by each step:\n      def _ask(self, answers: WizardAnswers) -> WizardAnswers: asks the step's questions and returns the answers with the step's field set\n      def _shown(self, answers: WizardAnswers) -> str: the step's answer in words, such as \"Python, TypeScript\"\n    Internal and concrete:\n      def _check(self, answers: WizardAnswers) -> WizardAnswers: checks an answer kept from the interview; by default returns it unchanged\n      def _header(self, subtitle: Optional[str] = None) -> None: writes \"Step {NUMBER} of {STEP_COUNT}   {TITLE}\", followed by \" · {subtitle}\" when one is given\n    def answer(self, answers: WizardAnswers) -> WizardAnswers\n      Writes the header first.\n      When KEY is in answers.from_interview: runs _check, writes the _shown value with FROM_INTERVIEW and \"(answered in INTERVIEW.md)\", then asks ConfirmPrompt(console, \"Keep it?\", KEY, default=True). Yes keeps the answers and asks nothing else. No removes KEY from from_interview and calls _ask.\n      Otherwise it calls _ask.\n      Ends with the line \"Step {NUMBER} of {STEP_COUNT} {TITLE}: {shown}\", and returns the new WizardAnswers (built with model_copy(update=...)). Never writes a file.\n\nThe other names used: WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers (fields project, languages, git, project_management, ai_tools, modules, from_interview, and INTERVIEW_KEYS); LanguageChoice from hscaffold.models.setup.language_choices.language_choice; SESetupInterviewAnswerInvalidError from hscaffold.modules.setup.exceptions; ConfirmPrompt from hscaffold.terminal.prompts.prompt_confirm; TerminalConsole from hscaffold.terminal.consoles.console.",
    "wave": 4
  },
  {
    "id": "K15",
    "title": "Languages step and toolchain question",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K14"
    ],
    "files": [
      "src/hscaffold/modules/setup/languages/__init__.py",
      "src/hscaffold/modules/setup/languages/language_step.py",
      "src/hscaffold/modules/setup/toolchains/__init__.py",
      "src/hscaffold/modules/setup/toolchains/toolchain_question.py"
    ],
    "brief": "Implement the languages step and the toolchain question exactly as the interface below pins them. The packs come from the registry at run time, and the engine holds no pack name.\n\nApplies:\n- [UC-F1-02](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md): main flow steps 1 to 4, alternative flows 2a, 2b, 2c and 3a, and error flow 2.\n- [D39](docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md#choice) and [REQ-T02-05](docs/specs/03-technical/t02-language-packs/requirements/req-t02-05-variants-of-a-pack-for-other-tools.md).\n- [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md), [I-T01-03](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#operations) and [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md#operations): toolchains by name, default first; `commands(toolchain)`.\n- [S-F1-02](docs/specs/02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md#mock-up): the two languages mock-ups, the Loading and Empty states, and `[x]` and `(o)` rather than colour.\n- [Maintainability](docs/specs/05-non-functional/maintainability.md#measure).\n\nRules (AGENT.md):\n- Registry errors are caught by type, named in a WARNING line and left out, as UC-F1-03's error flow does for adapters.\n- The registry's classes are built with no argument (`src/` never passes a logger).\n- Look tools up with `shutil.which(tool, path=environment PATH)`.\n- Lazy logging, ERROR before raise, Google docstrings, each class its own logger.\n\nThe folders each pack owns (UC-F1-02 step 5) are left to T2.04, an assumption of the plan.\n\nInterface (the tests and the code meet on it): hscaffold.modules.setup.toolchains.toolchain_question:\n  class ToolchainQuestion\n    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    def tools(self, pack: LanguagePack, toolchain: str) -> List[str]\n      Returns the distinct first arguments of pack.commands(toolchain), in order: the programs the toolchain runs.\n    def validate(self, pack: LanguagePack, toolchain: str) -> str\n      Returns toolchain when it is in pack.describe().toolchains. Otherwise raises SESetupToolchainUnknownError (EXIT_CODE ExitCode.USAGE), naming the pack id, the toolchain and every declared toolchain.\n    def choose(self, pack: LanguagePack) -> LanguageChoice\n      A pack with one toolchain is not asked about and gives LanguageChoice(id=<pack id>).\n      With several, it writes \"Which toolchain should the <name> pack use?\", then one line per toolchain: \"(o) <toolchain>   <tools joined by ', '>\" for the first (the default) and \"( ) ...\" for the others. It then asks ChoicePrompt(console, <question>, \"languages\", choices=<toolchain names>, default=<first toolchain>).\n      The first toolchain gives LanguageChoice(id=<pack id>); another gives LanguageChoice(id=<pack id>, toolchain=<name>).\n      A typed name the pack does not declare is refused by the prompt, which lists the declared names, and asked again.\n\nhscaffold.modules.setup.languages.language_step:\n  class LanguageStep(WizardStep), with NUMBER = 2, TITLE = \"Languages\", KEY = \"languages\"\n    LOADING_LINE: ClassVar[str] = \"Reading the installed packs and adapters...\"\n    def __init__(self, console: TerminalConsole, registry: Registry, toolchains: Optional[ToolchainQuestion] = None, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None\n      toolchains is a new ToolchainQuestion(console) when None; environment is os.environ when None, and its PATH is used to warn about missing tools.\n    def packs(self) -> List[LanguagePack]\n      Returns one instance per name of registry.names(RegistryKind.LANGUAGE_PACK), each loaded with registry.get and built with no argument. A name that fails with a registry error (hscaffold.registry.exceptions) is named in a WARNING line and left out.\n    _ask(answers):\n      1. Writes LOADING_LINE, and raises SESetupNoPackError when packs() is empty.\n      2. Writes one line per pack: describe().name and the tools of its first toolchain.\n      3. Asks MultipleChoicePrompt(answer_from \"languages\"), whose default is the first pack listed. No choice is accepted only after ConfirmPrompt \"Set up the harness without a skeleton?\"; a no asks again.\n      4. Calls ToolchainQuestion.choose for each chosen pack, in order.\n      5. Writes one WARNING line \"<tool> was not found, needed by the <name> pack.\" per tool of a chosen toolchain missing from PATH, and continues.\n      Returns the answers with languages set.\n    _check(answers): each LanguageChoice of the interview must name an installed pack (else SESetupInterviewAnswerInvalidError) and a declared toolchain (ToolchainQuestion.validate, else SESetupToolchainUnknownError).\n    _shown(answers): the pack names joined by \", \", with \" (<toolchain>)\" after a non-default one, or \"none\" when empty.\n  The engine holds no pack name: everything listed comes from the registry and describe().\n\nWizardStep, from hscaffold.modules.setup.steps.step, is the shared base:\n  STEP_COUNT = 5; FROM_INTERVIEW = \"[from the interview]\"; NUMBER, TITLE and KEY are set by each step.\n  __init__(console, logger=None).\n  Abstract _ask and _shown; _check (by default returns the answers) and _header(subtitle=None).\n  answer(answers) -> WizardAnswers: writes the header; when KEY is in from_interview, runs _check, shows the value with the mark and asks \"Keep it?\"; otherwise it calls _ask. Ends with the line \"Step n of 5 <TITLE>: <shown>\".\n\nThe other names used: LanguagePack from hscaffold.packs.language_pack (describe() -> PackDescription with id, name and toolchains; commands(toolchain) -> List[ToolchainCommand] with arguments); Registry from hscaffold.registry.registry (names, get); RegistryKind from hscaffold.models.registry.enums; LanguageChoice from hscaffold.models.setup.language_choices.language_choice; WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers; SESetupNoPackError, SESetupToolchainUnknownError and SESetupInterviewAnswerInvalidError from hscaffold.modules.setup.exceptions; ChoicePrompt from hscaffold.terminal.prompts.choices.prompt_choice; MultipleChoicePrompt from hscaffold.terminal.prompts.choices.prompt_multiple_choice; ConfirmPrompt from hscaffold.terminal.prompts.prompt_confirm.",
    "done_when": "`uv run pytest tests/setup/languages tests/setup/toolchains -n 2` passes, `uv run pytest tests/conventions -n 2` passes, and `uv run ruff check src/hscaffold/modules/setup` and `uv run mypy src` report nothing.",
    "interface": "hscaffold.modules.setup.toolchains.toolchain_question:\n  class ToolchainQuestion\n    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    def tools(self, pack: LanguagePack, toolchain: str) -> List[str]\n      Returns the distinct first arguments of pack.commands(toolchain), in order: the programs the toolchain runs.\n    def validate(self, pack: LanguagePack, toolchain: str) -> str\n      Returns toolchain when it is in pack.describe().toolchains. Otherwise raises SESetupToolchainUnknownError (EXIT_CODE ExitCode.USAGE), naming the pack id, the toolchain and every declared toolchain.\n    def choose(self, pack: LanguagePack) -> LanguageChoice\n      A pack with one toolchain is not asked about and gives LanguageChoice(id=<pack id>).\n      With several, it writes \"Which toolchain should the <name> pack use?\", then one line per toolchain: \"(o) <toolchain>   <tools joined by ', '>\" for the first (the default) and \"( ) ...\" for the others. It then asks ChoicePrompt(console, <question>, \"languages\", choices=<toolchain names>, default=<first toolchain>).\n      The first toolchain gives LanguageChoice(id=<pack id>); another gives LanguageChoice(id=<pack id>, toolchain=<name>).\n      A typed name the pack does not declare is refused by the prompt, which lists the declared names, and asked again.\n\nhscaffold.modules.setup.languages.language_step:\n  class LanguageStep(WizardStep), with NUMBER = 2, TITLE = \"Languages\", KEY = \"languages\"\n    LOADING_LINE: ClassVar[str] = \"Reading the installed packs and adapters...\"\n    def __init__(self, console: TerminalConsole, registry: Registry, toolchains: Optional[ToolchainQuestion] = None, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None\n      toolchains is a new ToolchainQuestion(console) when None; environment is os.environ when None, and its PATH is used to warn about missing tools.\n    def packs(self) -> List[LanguagePack]\n      Returns one instance per name of registry.names(RegistryKind.LANGUAGE_PACK), each loaded with registry.get and built with no argument. A name that fails with a registry error (hscaffold.registry.exceptions) is named in a WARNING line and left out.\n    _ask(answers):\n      1. Writes LOADING_LINE, and raises SESetupNoPackError when packs() is empty.\n      2. Writes one line per pack: describe().name and the tools of its first toolchain.\n      3. Asks MultipleChoicePrompt(answer_from \"languages\"), whose default is the first pack listed. No choice is accepted only after ConfirmPrompt \"Set up the harness without a skeleton?\"; a no asks again.\n      4. Calls ToolchainQuestion.choose for each chosen pack, in order.\n      5. Writes one WARNING line \"<tool> was not found, needed by the <name> pack.\" per tool of a chosen toolchain missing from PATH, and continues.\n      Returns the answers with languages set.\n    _check(answers): each LanguageChoice of the interview must name an installed pack (else SESetupInterviewAnswerInvalidError) and a declared toolchain (ToolchainQuestion.validate, else SESetupToolchainUnknownError).\n    _shown(answers): the pack names joined by \", \", with \" (<toolchain>)\" after a non-default one, or \"none\" when empty.\n  The engine holds no pack name: everything listed comes from the registry and describe().\n\nWizardStep, from hscaffold.modules.setup.steps.step, is the shared base:\n  STEP_COUNT = 5; FROM_INTERVIEW = \"[from the interview]\"; NUMBER, TITLE and KEY are set by each step.\n  __init__(console, logger=None).\n  Abstract _ask and _shown; _check (by default returns the answers) and _header(subtitle=None).\n  answer(answers) -> WizardAnswers: writes the header; when KEY is in from_interview, runs _check, shows the value with the mark and asks \"Keep it?\"; otherwise it calls _ask. Ends with the line \"Step n of 5 <TITLE>: <shown>\".\n\nThe other names used: LanguagePack from hscaffold.packs.language_pack (describe() -> PackDescription with id, name and toolchains; commands(toolchain) -> List[ToolchainCommand] with arguments); Registry from hscaffold.registry.registry (names, get); RegistryKind from hscaffold.models.registry.enums; LanguageChoice from hscaffold.models.setup.language_choices.language_choice; WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers; SESetupNoPackError, SESetupToolchainUnknownError and SESetupInterviewAnswerInvalidError from hscaffold.modules.setup.exceptions; ChoicePrompt from hscaffold.terminal.prompts.choices.prompt_choice; MultipleChoicePrompt from hscaffold.terminal.prompts.choices.prompt_multiple_choice; ConfirmPrompt from hscaffold.terminal.prompts.prompt_confirm.",
    "wave": 5
  },
  {
    "id": "K16",
    "title": "Project, Git host and project-management steps",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K13",
      "K14"
    ],
    "files": [
      "src/hscaffold/modules/setup/projects/__init__.py",
      "src/hscaffold/modules/setup/projects/project_step.py",
      "src/hscaffold/modules/setup/git_hosts/__init__.py",
      "src/hscaffold/modules/setup/git_hosts/git_host_step.py",
      "src/hscaffold/modules/setup/management_tools/__init__.py",
      "src/hscaffold/modules/setup/management_tools/management_tool_step.py"
    ],
    "brief": "Implement the project step, the Git host step and the project-management step exactly as the interface below pins them. Their validation reuses the models of P0 (`ProjectConfig`, `GitConfig`, `ProjectManagementConfig`): catch their `SEInvalid...Exception`, print the cause in a WARNING line under the field, and ask again.\n\nApplies:\n- [UC-F1-01](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md#main-flow), step 6.\n- [UC-F1-03](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-03-choose-the-git-host-and-the-project-management-tool.md): main flow, alternative flows 2a, 4a and \"Adapter not built yet\", and error flows.\n- [S-F1-02](docs/specs/02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md#prompts-and-fields).\n- [BR-F1-06](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md): never ask for a token, and refuse a value that looks like one.\n- [BR-F1-02](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md) and [E-F1-01](docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md).\n- [I-T01-03](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#operations).\n\nThe Git hosts and project-management tools offered are the values of the P0 models' enums. Each is marked when the registry holds no adapter for it, and still selectable: their adapters come in P4, an assumption of the plan.\n\nRules (AGENT.md): `match`/`case` on enums where you branch, each class its own logger, lazy logs that never hold a typed value, Google docstrings, the message-lines shape.\n\nInterface (the tests and the code meet on it): hscaffold.modules.setup.projects.project_step:\n  class ProjectStep(WizardStep), with NUMBER = 1, TITLE = \"Project\", KEY = \"project\"\n    def __init__(self, console: TerminalConsole, folder: Path, logger: Optional[Logger] = None) -> None\n    _ask(answers):\n      Asks TextPrompt(console, \"Project name\", \"project.name\", default=folder.name) again, with a WARNING line holding the model's cause, until ProjectConfig accepts it (1 to 100 characters, stripped).\n      Then asks TextPrompt(console, \"One-line description\", \"project.description\", default=\"\"), at most 200 characters; empty gives None.\n      Sets answers.project = ProjectConfig.\n    _shown(answers): the name, followed by \" - <description>\" when there is one.\n\nhscaffold.modules.setup.git_hosts.git_host_step:\n  class GitHostStep(WizardStep), with NUMBER = 3, TITLE = \"Git host\", KEY = \"git\"\n    NOT_BUILT: ClassVar[str] = \"(adapter arrives in a later release)\"\n    def __init__(self, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None\n    _ask(answers):\n      Writes one line per GitHost value, in enum order, followed by NOT_BUILT when registry.names(RegistryKind.GIT_HOST) does not hold it.\n      Asks ChoicePrompt(console, \"Which Git host?\", \"git.host\", choices=<GitHost values>, default=<first GitHost member>). A host without an adapter is still taken, and an INFORMATION line says its adapter and CI file arrive in a later release.\n      Then asks TextPrompt \"Main branch\" (default \"main\", answer_from \"git.main-branch\") and \"Development branch\" (default \"develop\", answer_from \"git.development-branch\"), again with the model's rule while GitConfig refuses them (no spaces, no \"..\", not empty, the two different).\n      Sets answers.git = GitConfig.\n    _shown(answers): the host and the two branches.\n\nhscaffold.modules.setup.management_tools.management_tool_step:\n  class ManagementToolStep(WizardStep), with NUMBER = 3, TITLE = \"Project management\", KEY = \"project-management\"\n    DEFAULT_TOOLS: ClassVar[Dict[GitHost, ProjectManagementTool]] = {GitHost.GITHUB: ProjectManagementTool.GITHUB_PROJECTS, GitHost.GITLAB: ProjectManagementTool.GITLAB, GitHost.BITBUCKET: ProjectManagementTool.JIRA, GitHost.PLAIN: ProjectManagementTool.NONE}\n    PLAIN_TOOLS: ClassVar[Tuple[ProjectManagementTool, ...]] = (ProjectManagementTool.JIRA, ProjectManagementTool.NONE)\n    SITE_TOOLS: ClassVar[Tuple[ProjectManagementTool, ...]] = (ProjectManagementTool.JIRA,)\n    NOT_BUILT: ClassVar[str] = \"(adapter arrives in a later release)\"\n    TOKEN_REFUSED: ClassVar[str] = \"Tokens are never saved to harness.yaml.\"\n    def __init__(self, console: TerminalConsole, registry: Registry, tokens: Optional[TokenCheck] = None, logger: Optional[Logger] = None) -> None   (tokens is TokenCheck() when None)\n    _ask(answers):\n      The choices are every ProjectManagementTool value, or PLAIN_TOOLS when answers.git.host is GitHost.PLAIN. Each is followed by NOT_BUILT when registry.names(RegistryKind.PM_TOOL) does not hold it; NONE needs no adapter.\n      Asks ChoicePrompt(console, \"Which project-management tool?\", \"project-management.tool\", choices=..., default=DEFAULT_TOOLS[answers.git.host], or ProjectManagementTool.GITHUB_PROJECTS when answers.git is None).\n      For a SITE_TOOLS tool, asks TextPrompt \"Site address\" (answer_from \"project-management.site\") and \"Project key\" (answer_from \"project-management.project\"). A value that TokenCheck.looks_like_token accepts is refused with a WARNING line holding TOKEN_REFUSED, and asked again. A site the model refuses (not an http or https address) is refused with the model's rule and an example, and asked again.\n      Then writes an INFORMATION line saying credentials are kept in the operating system's keyring, or read from environment variables, when the adapters first need them.\n      Sets answers.project_management = ProjectManagementConfig.\n    _shown(answers): the tool, with its site and project when set.\n\nWizardStep, from hscaffold.modules.setup.steps.step, is the shared base:\n  STEP_COUNT = 5; FROM_INTERVIEW = \"[from the interview]\"; NUMBER, TITLE and KEY are set by each step.\n  __init__(console, logger=None).\n  Abstract _ask and _shown; _check (by default returns the answers) and _header(subtitle=None).\n  answer(answers) -> WizardAnswers: writes the header; when KEY is in from_interview, runs _check, shows the value with the mark and asks \"Keep it?\"; otherwise it calls _ask. Ends with the line \"Step n of 5 <TITLE>: <shown>\".\n\nThe other names used: WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers; ProjectConfig, GitConfig and ProjectManagementConfig of hscaffold.models.config (project.project_config, git.git_config, project_management.project_management_config); GitHost from hscaffold.models.config.git.enums; ProjectManagementTool from hscaffold.models.config.project_management.enums; TokenCheck from hscaffold.modules.setup.tokens.token_check (looks_like_token(value) -> bool); Registry from hscaffold.registry.registry; RegistryKind from hscaffold.models.registry.enums; TextPrompt from hscaffold.terminal.prompts.prompt_text; ChoicePrompt from hscaffold.terminal.prompts.choices.prompt_choice.",
    "done_when": "`uv run pytest tests/setup/projects tests/setup/git_hosts tests/setup/management_tools -n 2` passes, `uv run pytest tests/conventions -n 2` passes, and `uv run ruff check src/hscaffold/modules/setup` and `uv run mypy src` report nothing.",
    "interface": "hscaffold.modules.setup.projects.project_step:\n  class ProjectStep(WizardStep), with NUMBER = 1, TITLE = \"Project\", KEY = \"project\"\n    def __init__(self, console: TerminalConsole, folder: Path, logger: Optional[Logger] = None) -> None\n    _ask(answers):\n      Asks TextPrompt(console, \"Project name\", \"project.name\", default=folder.name) again, with a WARNING line holding the model's cause, until ProjectConfig accepts it (1 to 100 characters, stripped).\n      Then asks TextPrompt(console, \"One-line description\", \"project.description\", default=\"\"), at most 200 characters; empty gives None.\n      Sets answers.project = ProjectConfig.\n    _shown(answers): the name, followed by \" - <description>\" when there is one.\n\nhscaffold.modules.setup.git_hosts.git_host_step:\n  class GitHostStep(WizardStep), with NUMBER = 3, TITLE = \"Git host\", KEY = \"git\"\n    NOT_BUILT: ClassVar[str] = \"(adapter arrives in a later release)\"\n    def __init__(self, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None\n    _ask(answers):\n      Writes one line per GitHost value, in enum order, followed by NOT_BUILT when registry.names(RegistryKind.GIT_HOST) does not hold it.\n      Asks ChoicePrompt(console, \"Which Git host?\", \"git.host\", choices=<GitHost values>, default=<first GitHost member>). A host without an adapter is still taken, and an INFORMATION line says its adapter and CI file arrive in a later release.\n      Then asks TextPrompt \"Main branch\" (default \"main\", answer_from \"git.main-branch\") and \"Development branch\" (default \"develop\", answer_from \"git.development-branch\"), again with the model's rule while GitConfig refuses them (no spaces, no \"..\", not empty, the two different).\n      Sets answers.git = GitConfig.\n    _shown(answers): the host and the two branches.\n\nhscaffold.modules.setup.management_tools.management_tool_step:\n  class ManagementToolStep(WizardStep), with NUMBER = 3, TITLE = \"Project management\", KEY = \"project-management\"\n    DEFAULT_TOOLS: ClassVar[Dict[GitHost, ProjectManagementTool]] = {GitHost.GITHUB: ProjectManagementTool.GITHUB_PROJECTS, GitHost.GITLAB: ProjectManagementTool.GITLAB, GitHost.BITBUCKET: ProjectManagementTool.JIRA, GitHost.PLAIN: ProjectManagementTool.NONE}\n    PLAIN_TOOLS: ClassVar[Tuple[ProjectManagementTool, ...]] = (ProjectManagementTool.JIRA, ProjectManagementTool.NONE)\n    SITE_TOOLS: ClassVar[Tuple[ProjectManagementTool, ...]] = (ProjectManagementTool.JIRA,)\n    NOT_BUILT: ClassVar[str] = \"(adapter arrives in a later release)\"\n    TOKEN_REFUSED: ClassVar[str] = \"Tokens are never saved to harness.yaml.\"\n    def __init__(self, console: TerminalConsole, registry: Registry, tokens: Optional[TokenCheck] = None, logger: Optional[Logger] = None) -> None   (tokens is TokenCheck() when None)\n    _ask(answers):\n      The choices are every ProjectManagementTool value, or PLAIN_TOOLS when answers.git.host is GitHost.PLAIN. Each is followed by NOT_BUILT when registry.names(RegistryKind.PM_TOOL) does not hold it; NONE needs no adapter.\n      Asks ChoicePrompt(console, \"Which project-management tool?\", \"project-management.tool\", choices=..., default=DEFAULT_TOOLS[answers.git.host], or ProjectManagementTool.GITHUB_PROJECTS when answers.git is None).\n      For a SITE_TOOLS tool, asks TextPrompt \"Site address\" (answer_from \"project-management.site\") and \"Project key\" (answer_from \"project-management.project\"). A value that TokenCheck.looks_like_token accepts is refused with a WARNING line holding TOKEN_REFUSED, and asked again. A site the model refuses (not an http or https address) is refused with the model's rule and an example, and asked again.\n      Then writes an INFORMATION line saying credentials are kept in the operating system's keyring, or read from environment variables, when the adapters first need them.\n      Sets answers.project_management = ProjectManagementConfig.\n    _shown(answers): the tool, with its site and project when set.\n\nWizardStep, from hscaffold.modules.setup.steps.step, is the shared base:\n  STEP_COUNT = 5; FROM_INTERVIEW = \"[from the interview]\"; NUMBER, TITLE and KEY are set by each step.\n  __init__(console, logger=None).\n  Abstract _ask and _shown; _check (by default returns the answers) and _header(subtitle=None).\n  answer(answers) -> WizardAnswers: writes the header; when KEY is in from_interview, runs _check, shows the value with the mark and asks \"Keep it?\"; otherwise it calls _ask. Ends with the line \"Step n of 5 <TITLE>: <shown>\".\n\nThe other names used: WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers; ProjectConfig, GitConfig and ProjectManagementConfig of hscaffold.models.config (project.project_config, git.git_config, project_management.project_management_config); GitHost from hscaffold.models.config.git.enums; ProjectManagementTool from hscaffold.models.config.project_management.enums; TokenCheck from hscaffold.modules.setup.tokens.token_check (looks_like_token(value) -> bool); Registry from hscaffold.registry.registry; RegistryKind from hscaffold.models.registry.enums; TextPrompt from hscaffold.terminal.prompts.prompt_text; ChoicePrompt from hscaffold.terminal.prompts.choices.prompt_choice.",
    "wave": 5
  },
  {
    "id": "K17",
    "title": "AI coding tools step and modules step",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K14"
    ],
    "files": [
      "src/hscaffold/modules/setup/ai_tools/__init__.py",
      "src/hscaffold/modules/setup/ai_tools/ai_tool_step.py",
      "src/hscaffold/modules/setup/modules/__init__.py",
      "src/hscaffold/modules/setup/modules/module_step.py"
    ],
    "brief": "Implement the AI coding tools step and the modules step exactly as the interface below pins them. The AI coding tools listed are the adapters the registry holds, first-party and third-party alike.\n\nApplies:\n- [UC-F1-04](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-04-choose-the-ai-coding-tools-and-their-scope.md): main flow steps 1 to 5, alternative flows 2a, 2b, 2c and 3a, and error flow 2.\n- [UC-F1-05](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-05-choose-the-modules.md): main flow steps 1 to 5 and alternative flows 1a, 3a and 3b.\n- [S-F1-02](docs/specs/02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md): the AI coding tools mock-up and the Not available state.\n- [BR-F1-02](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md) and [E-F1-01](docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md): `ai-tools` and `modules`.\n- [I-T01-03](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#operations).\n- [Maintainability](docs/specs/05-non-functional/maintainability.md#measure).\n\nNotes:\n- `ModuleStep.BUILT_MODULES` is empty in P2, because no module's phase is built yet. Every module is then shown `(not available yet)` and held false, as TICKET.md and UC-F1-05 1a state; the ticket that builds a module adds it.\n- The module names come from `ModulesConfig`'s fields, not from a list in the step.\n\nRules (AGENT.md):\n- Registry errors are caught by type, named in a WARNING line and left out.\n- The registry's classes are built with no argument.\n- `match`/`case` on `AiToolScope`.\n- Each class its own logger, lazy logs, Google docstrings.\n\nInterface (the tests and the code meet on it): hscaffold.modules.setup.ai_tools.ai_tool_step:\n  class AiToolStep(WizardStep), with NUMBER = 4, TITLE = \"AI coding tools\", KEY = \"ai-tools\"\n    STAYS_IN_PROJECT: ClassVar[str] = \"Specifications, the rule index, hooks and CI always stay in the project.\"\n    def __init__(self, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None\n    def adapters(self) -> List[AiToolAdapter]\n      Returns one instance per name of registry.names(RegistryKind.AI_TOOL), each loaded with registry.get and built with no argument. One that fails with a registry error (hscaffold.registry.exceptions) is named in a WARNING line and left out.\n    _ask(answers):\n      1. Raises SESetupNoAiToolError when adapters() is empty.\n      2. Writes one line per adapter: its DISPLAY_NAME, its scopes from scopes() (\"project or global\", or \"project\"), and \"found: <version>\" or \"not found\" from check_available().\n      3. Asks MultipleChoicePrompt(answer_from \"ai-tools\"), whose defaults are the adapters found installed. No tool is accepted only after a ConfirmPrompt.\n      4. For each chosen adapter whose scopes() hold both AiToolScope.PROJECT and AiToolScope.GLOBAL, asks ChoicePrompt(console, \"<DISPLAY_NAME> scope\", \"ai-tools[].scope\", choices=[\"project\", \"global\"], default=\"project\"). A project-only adapter is not asked and gets AiToolScope.PROJECT.\n      5. For a global choice, writes the adapter's global root and STAYS_IN_PROJECT.\n      6. For each chosen adapter, writes one WARNING line per lacks() entry.\n      Sets answers.ai_tools = [AiToolConfig(id=<adapter ID>, scope=<scope>)] in the order listed.\n    _shown(answers): each chosen tool with its scope, or \"none\".\n\nhscaffold.modules.setup.modules.module_step:\n  class ModuleStep(WizardStep), with NUMBER = 5, TITLE = \"Modules\", KEY = \"modules\"\n    BUILT_MODULES: ClassVar[Tuple[str, ...]] = ()   the modules the engine has built; P2 builds none\n    NOT_BUILT: ClassVar[str] = \"(not available yet)\"\n    MODULE_HELP: ClassVar[Dict[str, str]] = {\"tickets\": \"Tickets, plan and run.\", \"specs\": \"Specifications and retro-specs.\", \"board\": \"Board, GitFlow and release.\", \"rules\": \"Rules and enforcement.\", \"qa\": \"QA persona fleet.\"}\n    REQUIRES: ClassVar[Tuple[Tuple[str, str], ...]] = ((\"board\", \"tickets\"), (\"tickets\", \"rules\"))\n    def __init__(self, console: TerminalConsole, built_modules: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None   (BUILT_MODULES when None)\n    _ask(answers):\n      1. Writes one line per field of ModulesConfig, in its order, with its MODULE_HELP, followed by NOT_BUILT for a module not built.\n      2. Asks MultipleChoicePrompt(answer_from \"modules\") over the built modules only. Its defaults are the built ones that ModulesConfig() switches on.\n      3. Applies REQUIRES: a chosen module switches on the module it needs when that one is built, or is switched off when it is not. Writes one INFORMATION line per module switched.\n      4. A module not built stays False.\n      5. When answers.project_management is set, its tool is ProjectManagementTool.NONE and board is on, writes an INFORMATION line that the board keeps its state in the repository only.\n      Sets answers.modules = ModulesConfig(...).\n    _shown(answers): the modules switched on, or \"none\".\n\nWizardStep, from hscaffold.modules.setup.steps.step, is the shared base:\n  STEP_COUNT = 5; FROM_INTERVIEW = \"[from the interview]\"; NUMBER, TITLE and KEY are set by each step.\n  __init__(console, logger=None).\n  Abstract _ask and _shown; _check (by default returns the answers) and _header(subtitle=None).\n  answer(answers) -> WizardAnswers: writes the header; when KEY is in from_interview, runs _check, shows the value with the mark and asks \"Keep it?\"; otherwise it calls _ask. Ends with the line \"Step n of 5 <TITLE>: <shown>\".\n\nThe other names used: AiToolAdapter from hscaffold.adapters.ai.ai_tool (ID, DISPLAY_NAME, scopes() -> List[ScopeSpec] with name and root, check_available() -> ToolAvailability with installed and version, lacks()); AiToolConfig from hscaffold.models.config.ai_tools.ai_tool_config; AiToolScope from hscaffold.models.config.ai_tools.enums; ModulesConfig from hscaffold.models.config.modules.modules_config; ProjectManagementTool from hscaffold.models.config.project_management.enums; WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers; SESetupNoAiToolError from hscaffold.modules.setup.exceptions; Registry from hscaffold.registry.registry; RegistryKind from hscaffold.models.registry.enums.",
    "done_when": "`uv run pytest tests/setup/ai_tools tests/setup/modules -n 2` passes, `uv run pytest tests/conventions -n 2` passes, and `uv run ruff check src/hscaffold/modules/setup` and `uv run mypy src` report nothing.",
    "interface": "hscaffold.modules.setup.ai_tools.ai_tool_step:\n  class AiToolStep(WizardStep), with NUMBER = 4, TITLE = \"AI coding tools\", KEY = \"ai-tools\"\n    STAYS_IN_PROJECT: ClassVar[str] = \"Specifications, the rule index, hooks and CI always stay in the project.\"\n    def __init__(self, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None\n    def adapters(self) -> List[AiToolAdapter]\n      Returns one instance per name of registry.names(RegistryKind.AI_TOOL), each loaded with registry.get and built with no argument. One that fails with a registry error (hscaffold.registry.exceptions) is named in a WARNING line and left out.\n    _ask(answers):\n      1. Raises SESetupNoAiToolError when adapters() is empty.\n      2. Writes one line per adapter: its DISPLAY_NAME, its scopes from scopes() (\"project or global\", or \"project\"), and \"found: <version>\" or \"not found\" from check_available().\n      3. Asks MultipleChoicePrompt(answer_from \"ai-tools\"), whose defaults are the adapters found installed. No tool is accepted only after a ConfirmPrompt.\n      4. For each chosen adapter whose scopes() hold both AiToolScope.PROJECT and AiToolScope.GLOBAL, asks ChoicePrompt(console, \"<DISPLAY_NAME> scope\", \"ai-tools[].scope\", choices=[\"project\", \"global\"], default=\"project\"). A project-only adapter is not asked and gets AiToolScope.PROJECT.\n      5. For a global choice, writes the adapter's global root and STAYS_IN_PROJECT.\n      6. For each chosen adapter, writes one WARNING line per lacks() entry.\n      Sets answers.ai_tools = [AiToolConfig(id=<adapter ID>, scope=<scope>)] in the order listed.\n    _shown(answers): each chosen tool with its scope, or \"none\".\n\nhscaffold.modules.setup.modules.module_step:\n  class ModuleStep(WizardStep), with NUMBER = 5, TITLE = \"Modules\", KEY = \"modules\"\n    BUILT_MODULES: ClassVar[Tuple[str, ...]] = ()   the modules the engine has built; P2 builds none\n    NOT_BUILT: ClassVar[str] = \"(not available yet)\"\n    MODULE_HELP: ClassVar[Dict[str, str]] = {\"tickets\": \"Tickets, plan and run.\", \"specs\": \"Specifications and retro-specs.\", \"board\": \"Board, GitFlow and release.\", \"rules\": \"Rules and enforcement.\", \"qa\": \"QA persona fleet.\"}\n    REQUIRES: ClassVar[Tuple[Tuple[str, str], ...]] = ((\"board\", \"tickets\"), (\"tickets\", \"rules\"))\n    def __init__(self, console: TerminalConsole, built_modules: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None   (BUILT_MODULES when None)\n    _ask(answers):\n      1. Writes one line per field of ModulesConfig, in its order, with its MODULE_HELP, followed by NOT_BUILT for a module not built.\n      2. Asks MultipleChoicePrompt(answer_from \"modules\") over the built modules only. Its defaults are the built ones that ModulesConfig() switches on.\n      3. Applies REQUIRES: a chosen module switches on the module it needs when that one is built, or is switched off when it is not. Writes one INFORMATION line per module switched.\n      4. A module not built stays False.\n      5. When answers.project_management is set, its tool is ProjectManagementTool.NONE and board is on, writes an INFORMATION line that the board keeps its state in the repository only.\n      Sets answers.modules = ModulesConfig(...).\n    _shown(answers): the modules switched on, or \"none\".\n\nWizardStep, from hscaffold.modules.setup.steps.step, is the shared base:\n  STEP_COUNT = 5; FROM_INTERVIEW = \"[from the interview]\"; NUMBER, TITLE and KEY are set by each step.\n  __init__(console, logger=None).\n  Abstract _ask and _shown; _check (by default returns the answers) and _header(subtitle=None).\n  answer(answers) -> WizardAnswers: writes the header; when KEY is in from_interview, runs _check, shows the value with the mark and asks \"Keep it?\"; otherwise it calls _ask. Ends with the line \"Step n of 5 <TITLE>: <shown>\".\n\nThe other names used: AiToolAdapter from hscaffold.adapters.ai.ai_tool (ID, DISPLAY_NAME, scopes() -> List[ScopeSpec] with name and root, check_available() -> ToolAvailability with installed and version, lacks()); AiToolConfig from hscaffold.models.config.ai_tools.ai_tool_config; AiToolScope from hscaffold.models.config.ai_tools.enums; ModulesConfig from hscaffold.models.config.modules.modules_config; ProjectManagementTool from hscaffold.models.config.project_management.enums; WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers; SESetupNoAiToolError from hscaffold.modules.setup.exceptions; Registry from hscaffold.registry.registry; RegistryKind from hscaffold.models.registry.enums.",
    "wave": 5
  },
  {
    "id": "K18",
    "title": "SetupWizard: the init flow from the welcome screen to the modules step",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K12",
      "K13",
      "K14",
      "K15",
      "K16",
      "K17"
    ],
    "files": [
      "src/hscaffold/modules/setup/wizards/__init__.py",
      "src/hscaffold/modules/setup/wizards/wizard.py"
    ],
    "brief": "Implement `SetupWizard`, the flow of `hscaffold init` that `InitCommand` calls, exactly as the interface below pins it.\n\nWhat it does: the terminal check, then the welcome screen with the machine check, then the folder check before any question, then the interview answers, then the six steps in order, holding the answers in memory. It writes no file, and Ctrl+C gives exit code 130.\n\nApplies:\n- [UC-F1-01](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md): the flowchart order and the error flows.\n- [S-F1-01](docs/specs/02-functional/f01-project-setup/screens/s-f1-01-welcome-and-machine-check.md) and [S-F1-02](docs/specs/02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md).\n- [BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md) and [BR-F1-04](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md).\n- [BR-F11-07](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md).\n- [REQ-T09-02](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md).\n- [D12](docs/specs/06-decisions/product/d12-wizard-and-configuration-file.md) and [D39](docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md).\n- [UC-F1-02](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md) to [UC-F1-05](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-05-choose-the-modules.md).\n- [Repository layout](docs/specs/03-technical/repository-layout.md#rules-of-the-layout): `modules/setup/` holds the wizard.\n\nRules (AGENT.md):\n- The class does not subclass `Runnable` and has no `run`, `start` or `stop` method: like the lifecycle flows (`Doctor.doctor()`), its public method is `init()`.\n- Catch `KeyboardInterrupt` only, at the top of `init`.\n- Each class its own logger, lazy logs, Google docstrings. Build the steps in `src/` without passing a logger.\n\nInterface (the tests and the code meet on it): hscaffold.modules.setup.wizards.wizard:\n  class SetupWizard\n    CANCELLED_LINE: ClassVar[str] = \"Setup cancelled. Nothing was written.\"\n    def __init__(self, folder: Optional[Path] = None, version: str = \"\", registry: Optional[Registry] = None, console: Optional[TerminalConsole] = None, environment: Optional[Mapping[str, str]] = None, built_modules: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None\n      folder is Path.cwd() when None; registry is Registry() when None; console is TerminalConsole() when None; environment is os.environ when None and is passed to MachineCheck and LanguageStep; built_modules is passed to ModuleStep.\n    answers: WizardAnswers, which is WizardAnswers() until init() has run, then the answers held in memory.\n    def init(self) -> ExitCode\n      1. Raises SESetupNoTerminalError (EXIT_CODE ExitCode.USAGE) when console.probe.is_interactive() is False, before anything else and with nothing asked or written.\n      2. Calls WelcomeScreen(console).show(version, MachineCheck(folder, console.probe, environment).check()), then MachineCheck.require, which raises SESetupGitMissingError or SESetupFolderUnwritableError.\n      3. Calls FolderCheck().check(folder), which raises SESetupFolderAlreadySetUpError or SESetupFolderHoldsProjectError before any question. Then WelcomeScreen.show_folder(result) and WelcomeScreen.wait().\n      4. Calls InterviewAnswers().read(folder), which raises SESetupInterviewAnswerInvalidError (exit code 2).\n      5. Calls answer() of ProjectStep(console, folder), LanguageStep(console, registry, environment=environment), GitHostStep(console, registry), ManagementToolStep(console, registry), AiToolStep(console, registry) and ModuleStep(console, built_modules), in this order, each on the answers the previous one returned.\n      6. Returns ExitCode.SUCCESS with self.answers set, and writes no file: the summary and harness.yaml come with T2.06.\n      A KeyboardInterrupt at any point writes CANCELLED_LINE and returns ExitCode.CANCELLED (130).\n\nhscaffold.commands.init.init:\n  class InitCommand(LifecycleCommand), where LifecycleCommand from hscaffold.commands.lifecycle gives register(app), the abstract callback() and _leave(ctx, code)\n    NAME: ClassVar[str] = \"init\"\n    HELP: ClassVar[str] = \"Set up the harness and the skeleton of a new project.\"\n    FOLDER_HELP: ClassVar[str] = \"Folder of the new project, the current folder when omitted.\"\n    def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None\n    def callback(self) -> Callable[..., None]: returns self.init\n    def init(self, ctx: typer.Context, folder: Annotated[Optional[Path], typer.Argument(help=InitCommand.FOLDER_HELP)] = None) -> None\n      Calls SetupWizard(folder, self.version.read()).init() and leaves with its code through _leave. It holds no branch, loop, try, with or comprehension.\n  hscaffold.commands.hscaffold.HscaffoldCommand.application() registers InitCommand(version=self.version) beside upgrade, uninstall and doctor. An SE exception the wizard raises reaches ErrorReport.guard, which prints its cause and action and exits with its EXIT_CODE.\n\nThe other names used: WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers (languages: List[LanguageChoice], whose entry() gives the harness.yaml entry); ExitCode from hscaffold.exceptions.enums (CANCELLED = 130, FAILURE = 1, SUCCESS = 0, USAGE = 2); the errors SESetupNoTerminalError, SESetupGitMissingError, SESetupFolderUnwritableError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError and SESetupInterviewAnswerInvalidError from hscaffold.modules.setup.exceptions; Registry from hscaffold.registry.registry; TerminalConsole from hscaffold.terminal.consoles.console; PackageVersion from hscaffold.terminal.package_version.",
    "done_when": "`uv run pytest tests/setup/wizards -n 2` passes, `uv run pytest tests/setup -n 2` passes, `uv run pytest tests/conventions -n 2` passes, and `uv run ruff check src/hscaffold/modules/setup` and `uv run mypy src` report nothing.",
    "interface": "hscaffold.modules.setup.wizards.wizard:\n  class SetupWizard\n    CANCELLED_LINE: ClassVar[str] = \"Setup cancelled. Nothing was written.\"\n    def __init__(self, folder: Optional[Path] = None, version: str = \"\", registry: Optional[Registry] = None, console: Optional[TerminalConsole] = None, environment: Optional[Mapping[str, str]] = None, built_modules: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None\n      folder is Path.cwd() when None; registry is Registry() when None; console is TerminalConsole() when None; environment is os.environ when None and is passed to MachineCheck and LanguageStep; built_modules is passed to ModuleStep.\n    answers: WizardAnswers, which is WizardAnswers() until init() has run, then the answers held in memory.\n    def init(self) -> ExitCode\n      1. Raises SESetupNoTerminalError (EXIT_CODE ExitCode.USAGE) when console.probe.is_interactive() is False, before anything else and with nothing asked or written.\n      2. Calls WelcomeScreen(console).show(version, MachineCheck(folder, console.probe, environment).check()), then MachineCheck.require, which raises SESetupGitMissingError or SESetupFolderUnwritableError.\n      3. Calls FolderCheck().check(folder), which raises SESetupFolderAlreadySetUpError or SESetupFolderHoldsProjectError before any question. Then WelcomeScreen.show_folder(result) and WelcomeScreen.wait().\n      4. Calls InterviewAnswers().read(folder), which raises SESetupInterviewAnswerInvalidError (exit code 2).\n      5. Calls answer() of ProjectStep(console, folder), LanguageStep(console, registry, environment=environment), GitHostStep(console, registry), ManagementToolStep(console, registry), AiToolStep(console, registry) and ModuleStep(console, built_modules), in this order, each on the answers the previous one returned.\n      6. Returns ExitCode.SUCCESS with self.answers set, and writes no file: the summary and harness.yaml come with T2.06.\n      A KeyboardInterrupt at any point writes CANCELLED_LINE and returns ExitCode.CANCELLED (130).\n\nhscaffold.commands.init.init:\n  class InitCommand(LifecycleCommand), where LifecycleCommand from hscaffold.commands.lifecycle gives register(app), the abstract callback() and _leave(ctx, code)\n    NAME: ClassVar[str] = \"init\"\n    HELP: ClassVar[str] = \"Set up the harness and the skeleton of a new project.\"\n    FOLDER_HELP: ClassVar[str] = \"Folder of the new project, the current folder when omitted.\"\n    def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None\n    def callback(self) -> Callable[..., None]: returns self.init\n    def init(self, ctx: typer.Context, folder: Annotated[Optional[Path], typer.Argument(help=InitCommand.FOLDER_HELP)] = None) -> None\n      Calls SetupWizard(folder, self.version.read()).init() and leaves with its code through _leave. It holds no branch, loop, try, with or comprehension.\n  hscaffold.commands.hscaffold.HscaffoldCommand.application() registers InitCommand(version=self.version) beside upgrade, uninstall and doctor. An SE exception the wizard raises reaches ErrorReport.guard, which prints its cause and action and exits with its EXIT_CODE.\n\nThe other names used: WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers (languages: List[LanguageChoice], whose entry() gives the harness.yaml entry); ExitCode from hscaffold.exceptions.enums (CANCELLED = 130, FAILURE = 1, SUCCESS = 0, USAGE = 2); the errors SESetupNoTerminalError, SESetupGitMissingError, SESetupFolderUnwritableError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError and SESetupInterviewAnswerInvalidError from hscaffold.modules.setup.exceptions; Registry from hscaffold.registry.registry; TerminalConsole from hscaffold.terminal.consoles.console; PackageVersion from hscaffold.terminal.package_version.",
    "wave": 6
  },
  {
    "id": "K19",
    "title": "InitCommand in commands/init/ and its registration in hscaffold",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K18"
    ],
    "files": [
      "src/hscaffold/commands/init/__init__.py",
      "src/hscaffold/commands/init/init.py",
      "src/hscaffold/commands/hscaffold.py"
    ],
    "brief": "Create the `hscaffold init [FOLDER]` command class and register it, exactly as the interface below pins it. `src/hscaffold/commands/` already holds five Python files, its limit, so the new class goes in the sub-folder `commands/init/` (entity `init`, file `init.py`). The existing files stay where they are.\n\n`InitCommand` subclasses `LifecycleCommand` because it shares `register` and `callback` with the other command classes (AGENT.md: classes that share a public method name share a base class). It holds no logic: no branch, loop, `try`, `with` or comprehension, as the `command-logic` convention test checks. It calls `SetupWizard` and leaves with its exit code.\n\nApplies:\n- [Repository layout](docs/specs/03-technical/repository-layout.md#rules-of-the-layout): `commands/` holds no logic, and each command class calls a module.\n- [UC-F1-01](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md#commands-and-configuration): `hscaffold init [FOLDER]`, the current folder by default.\n- [REQ-T09-02](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md).\n- [BR-F1-04](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md).\n- [D12](docs/specs/06-decisions/product/d12-wizard-and-configuration-file.md).\n\nThe `--config` option is T2.08's. Typer is imported only in `commands/`. Keep `HscaffoldCommand` free of logic, adding only the registration line.\n\nInterface (the tests and the code meet on it): hscaffold.modules.setup.wizards.wizard:\n  class SetupWizard\n    CANCELLED_LINE: ClassVar[str] = \"Setup cancelled. Nothing was written.\"\n    def __init__(self, folder: Optional[Path] = None, version: str = \"\", registry: Optional[Registry] = None, console: Optional[TerminalConsole] = None, environment: Optional[Mapping[str, str]] = None, built_modules: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None\n      folder is Path.cwd() when None; registry is Registry() when None; console is TerminalConsole() when None; environment is os.environ when None and is passed to MachineCheck and LanguageStep; built_modules is passed to ModuleStep.\n    answers: WizardAnswers, which is WizardAnswers() until init() has run, then the answers held in memory.\n    def init(self) -> ExitCode\n      1. Raises SESetupNoTerminalError (EXIT_CODE ExitCode.USAGE) when console.probe.is_interactive() is False, before anything else and with nothing asked or written.\n      2. Calls WelcomeScreen(console).show(version, MachineCheck(folder, console.probe, environment).check()), then MachineCheck.require, which raises SESetupGitMissingError or SESetupFolderUnwritableError.\n      3. Calls FolderCheck().check(folder), which raises SESetupFolderAlreadySetUpError or SESetupFolderHoldsProjectError before any question. Then WelcomeScreen.show_folder(result) and WelcomeScreen.wait().\n      4. Calls InterviewAnswers().read(folder), which raises SESetupInterviewAnswerInvalidError (exit code 2).\n      5. Calls answer() of ProjectStep(console, folder), LanguageStep(console, registry, environment=environment), GitHostStep(console, registry), ManagementToolStep(console, registry), AiToolStep(console, registry) and ModuleStep(console, built_modules), in this order, each on the answers the previous one returned.\n      6. Returns ExitCode.SUCCESS with self.answers set, and writes no file: the summary and harness.yaml come with T2.06.\n      A KeyboardInterrupt at any point writes CANCELLED_LINE and returns ExitCode.CANCELLED (130).\n\nhscaffold.commands.init.init:\n  class InitCommand(LifecycleCommand), where LifecycleCommand from hscaffold.commands.lifecycle gives register(app), the abstract callback() and _leave(ctx, code)\n    NAME: ClassVar[str] = \"init\"\n    HELP: ClassVar[str] = \"Set up the harness and the skeleton of a new project.\"\n    FOLDER_HELP: ClassVar[str] = \"Folder of the new project, the current folder when omitted.\"\n    def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None\n    def callback(self) -> Callable[..., None]: returns self.init\n    def init(self, ctx: typer.Context, folder: Annotated[Optional[Path], typer.Argument(help=InitCommand.FOLDER_HELP)] = None) -> None\n      Calls SetupWizard(folder, self.version.read()).init() and leaves with its code through _leave. It holds no branch, loop, try, with or comprehension.\n  hscaffold.commands.hscaffold.HscaffoldCommand.application() registers InitCommand(version=self.version) beside upgrade, uninstall and doctor. An SE exception the wizard raises reaches ErrorReport.guard, which prints its cause and action and exits with its EXIT_CODE.\n\nThe other names used: WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers (languages: List[LanguageChoice], whose entry() gives the harness.yaml entry); ExitCode from hscaffold.exceptions.enums (CANCELLED = 130, FAILURE = 1, SUCCESS = 0, USAGE = 2); the errors SESetupNoTerminalError, SESetupGitMissingError, SESetupFolderUnwritableError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError and SESetupInterviewAnswerInvalidError from hscaffold.modules.setup.exceptions; Registry from hscaffold.registry.registry; TerminalConsole from hscaffold.terminal.consoles.console; PackageVersion from hscaffold.terminal.package_version.",
    "done_when": "`uv run pytest tests/setup/commands tests/commands -n 2` passes, `uv run pytest tests/conventions -n 2` passes, `uv run hscaffold --help` lists `init`, and `uv run ruff check src/hscaffold/commands` and `uv run mypy src` report nothing.",
    "interface": "hscaffold.modules.setup.wizards.wizard:\n  class SetupWizard\n    CANCELLED_LINE: ClassVar[str] = \"Setup cancelled. Nothing was written.\"\n    def __init__(self, folder: Optional[Path] = None, version: str = \"\", registry: Optional[Registry] = None, console: Optional[TerminalConsole] = None, environment: Optional[Mapping[str, str]] = None, built_modules: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None\n      folder is Path.cwd() when None; registry is Registry() when None; console is TerminalConsole() when None; environment is os.environ when None and is passed to MachineCheck and LanguageStep; built_modules is passed to ModuleStep.\n    answers: WizardAnswers, which is WizardAnswers() until init() has run, then the answers held in memory.\n    def init(self) -> ExitCode\n      1. Raises SESetupNoTerminalError (EXIT_CODE ExitCode.USAGE) when console.probe.is_interactive() is False, before anything else and with nothing asked or written.\n      2. Calls WelcomeScreen(console).show(version, MachineCheck(folder, console.probe, environment).check()), then MachineCheck.require, which raises SESetupGitMissingError or SESetupFolderUnwritableError.\n      3. Calls FolderCheck().check(folder), which raises SESetupFolderAlreadySetUpError or SESetupFolderHoldsProjectError before any question. Then WelcomeScreen.show_folder(result) and WelcomeScreen.wait().\n      4. Calls InterviewAnswers().read(folder), which raises SESetupInterviewAnswerInvalidError (exit code 2).\n      5. Calls answer() of ProjectStep(console, folder), LanguageStep(console, registry, environment=environment), GitHostStep(console, registry), ManagementToolStep(console, registry), AiToolStep(console, registry) and ModuleStep(console, built_modules), in this order, each on the answers the previous one returned.\n      6. Returns ExitCode.SUCCESS with self.answers set, and writes no file: the summary and harness.yaml come with T2.06.\n      A KeyboardInterrupt at any point writes CANCELLED_LINE and returns ExitCode.CANCELLED (130).\n\nhscaffold.commands.init.init:\n  class InitCommand(LifecycleCommand), where LifecycleCommand from hscaffold.commands.lifecycle gives register(app), the abstract callback() and _leave(ctx, code)\n    NAME: ClassVar[str] = \"init\"\n    HELP: ClassVar[str] = \"Set up the harness and the skeleton of a new project.\"\n    FOLDER_HELP: ClassVar[str] = \"Folder of the new project, the current folder when omitted.\"\n    def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None\n    def callback(self) -> Callable[..., None]: returns self.init\n    def init(self, ctx: typer.Context, folder: Annotated[Optional[Path], typer.Argument(help=InitCommand.FOLDER_HELP)] = None) -> None\n      Calls SetupWizard(folder, self.version.read()).init() and leaves with its code through _leave. It holds no branch, loop, try, with or comprehension.\n  hscaffold.commands.hscaffold.HscaffoldCommand.application() registers InitCommand(version=self.version) beside upgrade, uninstall and doctor. An SE exception the wizard raises reaches ErrorReport.guard, which prints its cause and action and exits with its EXIT_CODE.\n\nThe other names used: WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers (languages: List[LanguageChoice], whose entry() gives the harness.yaml entry); ExitCode from hscaffold.exceptions.enums (CANCELLED = 130, FAILURE = 1, SUCCESS = 0, USAGE = 2); the errors SESetupNoTerminalError, SESetupGitMissingError, SESetupFolderUnwritableError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError and SESetupInterviewAnswerInvalidError from hscaffold.modules.setup.exceptions; Registry from hscaffold.registry.registry; TerminalConsole from hscaffold.terminal.consoles.console; PackageVersion from hscaffold.terminal.package_version.",
    "wave": 7
  },
  {
    "id": "K20",
    "title": "README of src/hscaffold/modules/setup with its graph",
    "agent": "doc-writer",
    "depends_on": [
      "K18"
    ],
    "files": [
      "src/hscaffold/modules/setup/README.md",
      "src/hscaffold/modules/setup/.graphify/graph.svg",
      "src/hscaffold/modules/setup/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Rewrite `src/hscaffold/modules/setup/README.md` for the wizard this ticket builds, in the shape of the root README (the `readme` skill in `.claude/skills/readme/`, TKT-29).\n\nThe README covers:\n- What the folder does now: `SetupWizard`; the welcome screen with the machine and folder checks; the interview answers reused; the six steps and the toolchain question; the token check; the setup errors and their exit codes.\n- How it works, in prose, with a Mermaid diagram of the flow: terminal check, welcome, machine check, folder check, interview answers, steps, answers held in memory, nothing written.\n- How it is used: `hscaffold init [FOLDER]`.\n- What comes next: the summary and `harness.yaml` (T2.06), generation (T2.07), replay (T2.08) and resume (T2.09).\n\nThen draw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/modules/setup`.\n\nLink: [UC-F1-01](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md), [UC-F1-02](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md), [UC-F1-03](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-03-choose-the-git-host-and-the-project-management-tool.md), [UC-F1-04](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-04-choose-the-ai-coding-tools-and-their-scope.md), [UC-F1-05](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-05-choose-the-modules.md), [S-F1-01](docs/specs/02-functional/f01-project-setup/screens/s-f1-01-welcome-and-machine-check.md), [S-F1-02](docs/specs/02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md), [BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), [BR-F1-04](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md), [BR-F11-07](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md), [D39](docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md), [Repository layout](docs/specs/03-technical/repository-layout.md).\n\nWrite in plain British English, with no em dash. Do not touch the container READMEs (`src/hscaffold/modules/README.md`, `src/hscaffold/README.md`), which the integration redraws.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/modules/setup` prints nothing.",
    "interface": "",
    "wave": 7
  },
  {
    "id": "K21",
    "title": "README of src/hscaffold/commands with its graph",
    "agent": "doc-writer",
    "depends_on": [
      "K19"
    ],
    "files": [
      "src/hscaffold/commands/README.md",
      "src/hscaffold/commands/.graphify/graph.svg",
      "src/hscaffold/commands/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Update `src/hscaffold/commands/README.md` for the new `hscaffold init [FOLDER]` command. Cover:\n- `InitCommand` in the sub-folder `commands/init/`, created because `commands/` reached its five files, and its registration in `HscaffoldCommand`.\n- That it holds no logic and calls `SetupWizard` of `modules/setup/`.\n- Its exit codes: 0, 1 for a folder that holds a project or a missing Git, 2 for no terminal or an invalid interview answer, and 130 on Ctrl+C.\n\nKeep the root README's shape (the `readme` skill, TKT-29) and update the Mermaid diagram. Then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/commands`.\n\nLink: [UC-F1-01](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md), [REQ-T09-02](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md), [BR-F1-04](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md), [Repository layout](docs/specs/03-technical/repository-layout.md#rules-of-the-layout).\n\nWrite in British English, with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/commands` prints nothing.",
    "interface": "",
    "wave": 8
  }
]
```

</details>
