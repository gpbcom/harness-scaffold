# 🎫 T2.13: The `init` command wired end to end, with the resume

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [🔀 FL-F1-01](../../specs/02-functional/f01-project-setup/flows/fl-f1-01-set-up-an-empty-project.md)
- [📜 D10](../../specs/06-decisions/product/d10-init-creates-the-harness-and-the-skeleton.md)
- [📝 UC-F1-09](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md)
- [📏 BR-F1-05](../../specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md)
- [📏 BR-F1-01](../../specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md)
- [📜 D12](../../specs/06-decisions/product/d12-wizard-and-configuration-file.md)
- [📝 UC-F1-01 Start the setup wizard](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md)
- [📝 UC-F1-02 Choose the languages](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md)
- [📝 UC-F1-03 Choose the Git host and the project-management tool](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-03-choose-the-git-host-and-the-project-management-tool.md)
- [📝 UC-F1-04 Choose the AI coding tools and their scope](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-04-choose-the-ai-coding-tools-and-their-scope.md)
- [📝 UC-F1-05 Choose the modules](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-05-choose-the-modules.md)
- [📝 UC-F1-06 Confirm the summary and save `harness.yaml`](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md)
- [📝 UC-F1-07 Generate the skeleton and the harness](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md)
- [📌 REQ-T01-03 Every command can run again and does nothing twice](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)
- [📌 REQ-T09-01 Rich prompts, summaries and progress bars](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md)
- [Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T2.13 wires `hscaffold init` from start to finish. It adds no command file: since T2.08, InitCommand already calls SetupLaunch. In SetupLaunch the plan first runs a new SetupInterruption, which resumes an interrupted setup through T2.09's SetupResume before any question and before a replay. When there is no setup to resume, the wizard path runs a new InitFlow, and the `--config` path stays T2.08's replay. InitFlow runs T2.05's SetupWizard, then a loop: a new WizardConfiguration turns the answers into a HarnessConfig, a new SetupPreview builds the S-F1-03 summary from PackSet, Toolset and SummaryBuilder, and T2.06's SummaryConfirmation asks y, n or e (edit goes back to one wizard step). After a yes it runs T2.07's SetupGeneration, which shows the progress and the done screen. The done screen is written once: SetupGeneration gains a public finish() that both run() and the resume use. The plan has 12 tasks in five waves. Wave 1 is six test-writer tasks: one per new class, the extended SetupLaunch tests, and an end-to-end suite in tests/e2e/inits/ that runs the real console script under a stdlib pseudo-terminal, one test file or more for each acceptance criterion, covering the screen order, the refusal, the kill-then-resume, the second run and the replay byte comparison. Then the implementer tasks in dependency order, and last a doc-writer task for the READMEs of src/hscaffold/modules/setup and tests/e2e. The planner facts found no committed interface for any prerequisite, so the interfaces pinned here come from the approved PLAN.md files of T2.05 to T2.09. The relayed user message "Done" was meant for the coordinator, not this planner: nothing in this plan was changed for it (TKT-19).

## 🧐 Assumptions

- The relayed user request ('Done', with an IDE-opened-file note) was addressed to the coordinator; nothing was done for it.
- No Bash tool was available, so spec_ids.py and check_ticket.py could not be run. Links were built from page titles found by search and are unchecked by the script.
- The roadmap row names UC-F1-01 to UC-F1-07 and UC-F1-09; each is linked. Screens S-F1-01 to S-F1-05 are taken from the phase table, which assigns them to P2 as a whole.
- The ticket wires the pieces of T2.05 to T2.09 and builds none of them again.
- The roadmap row gives no exit code for a refused summary; none is fixed.
- The reliability page is Proposed; the ticket keeps its measures only for the writes of harness.yaml and of the generated files.
- UC-F1-03 and UC-F1-05 choices are saved with their adapters coming later (Proposed in the phase page); init only asks them.
- tests-evidences/ holds an empty .gitkeep so the folder exists.
- The relayed user message "Done" was meant for the coordinator about #217, not for this planner. Nothing was planned or changed for it (TKT-19).
- The planner facts list T2.05, T2.06, T2.07, T2.09 and T2.12 as not committed, so the interfaces pinned here come from their approved PLAN.md files: SetupWizard, the WizardStep subclasses, SummaryBuilder, SummaryConfirmation, PackSet, SetupGeneration, StepPerformer, SetupPlan, CompletionScreen, SetupResume, SetupSequence and SetupStateFile.
- T2.08 is in the same sprint and the same areas, so the start rule (TKT-16) runs it before or after T2.13, never at the same time. Acceptance criterion 4 needs its replay. The plan takes T2.08 as merged first: T2.13 changes T2.08's SetupLaunch (src/hscaffold/modules/setup/launches/launch.py) and leaves InitCommand unchanged. If launch.py is missing when K11 runs, K11 reports it in blocked_by.
- T2.11 holds src/hscaffold/modules/setup/README.md and its .graphify/ today. T2.13 already depends on T2.11 through T2.05, so giving them to K12 adds no wait.
- The resume runs in SetupLaunch before both the wizard path and the --config replay, because UC-F1-09's trigger names both commands. T2.08 and T2.09 both left that wiring to the init ticket.
- No prerequisite turns WizardAnswers into a HarnessConfig, so the new WizardConfiguration does it. Likewise no prerequisite gathers the summary groups of an interactive run, so the new SetupPreview does it from PackSet, Toolset and SummaryBuilder. It is not shared with T2.08's UnattendedSummary, whose pinned interface only displays.
- A refused summary exits 0 (UC-F1-06 flow 4b, S-F1-03). The Proposed offer to save the answers outside the folder is not built.
- Ctrl+C during the generation or the resume exits 130 (S-F1-04, Proposed). It prints "Stopped: finished steps are kept and `hscaffold init` resumes.", whose words come from the footer of S-F1-04. Ctrl+C before the summary answer reuses T2.05's "Setup cancelled. Nothing was written.".
- A declined resume exits 0 with nothing changed (UC-F1-09 flow 4a). A resume shows the same S-F1-04 header as a generation, "Generating <project>", because S-F1-04 is also the screen of a resume.
- HarnessConfigFile.write creates no parent folder. When FOLDER does not exist, InitFlow creates it just before the confirmation and removes what it created unless the answer is yes, so the disk is as it was (BR-F1-01).
- UC-F1-06 error flow 5 (the folder changed while the person read) stays with T2.06's confirmation and is not checked again here.
- The done-screen code of SetupGeneration.run moves into a public SetupGeneration.finish that the resume also calls, so the code is written once (AGENT.md). run() behaves as before.
- No front end changes. S-F1-01 to S-F1-05 are terminal screens, so they are tested end to end under a stdlib pseudo-terminal in tests/e2e/inits/, not with Playwright (TKT-21 is dormant in this repository). No dependency is added, so pyproject.toml and uv.lock, held by T2.03, are untouched.
- The end-to-end tests skip on non-Linux and when git or uv is missing, as T2.07's tests/e2e/generations do. A run is killed while a step after the first is recorded running (the slow verify step), so the kill does not depend on timing.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06) | 6 of 6 |
| 2 | [K07](#k07), [K08](#k08), [K09](#k09) | 3 of 3 |
| 3 | [K10](#k10) | 1 of 1 |
| 4 | [K11](#k11) | 1 of 1 |
| 5 | [K12](#k12) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: WizardConfiguration turns the wizard answers into the HarnessConfig | 🧪 test-writer | none | [K07](#k07) |
| 1 | [K02](#k02) Tests: SetupPreview builds the S-F1-03 summary from the packs and the AI tool adapters | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K03](#k03) Tests: SetupInterruption resumes an interrupted setup, and SetupGeneration.finish | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K04](#k04) Tests: InitFlow runs the wizard, the summary and its confirmation, then the generation | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K05](#k05) Tests: SetupLaunch resumes first, then runs InitFlow or the replay | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K06](#k06) End-to-end tests: a scripted hscaffold init under a pseudo-terminal | 🧪 test-writer | none | [K11](#k11) |
| 2 | [K07](#k07) Build WizardConfiguration and its errors | 🐍 implementer | [K01](#k01) | [K10](#k10) |
| 2 | [K08](#k08) Build SetupPreview, the summary of an interactive init | 🐍 implementer | [K02](#k02) | [K10](#k10) |
| 2 | [K09](#k09) Build SetupInterruption, and SetupGeneration.finish for the done screen | 🐍 implementer | [K03](#k03) | [K10](#k10), [K11](#k11) |
| 3 | [K10](#k10) Build InitFlow: wizard, summary and confirmation, then generation | 🐍 implementer | [K04](#k04), [K07](#k07), [K08](#k08), [K09](#k09) | [K11](#k11) |
| 4 | [K11](#k11) Wire SetupLaunch: the resume first, then InitFlow or the replay | 🐍 implementer | [K05](#k05), [K06](#k06), [K09](#k09), [K10](#k10) | [K12](#k12) |
| 5 | [K12](#k12) READMEs and graphs of src/hscaffold/modules/setup and tests/e2e | 📝 doc-writer | [K11](#k11) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: WizardConfiguration turns the wizard answers into the HarnessConfig"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: SetupPreview builds the S-F1-03 summary from the packs and the AI tool adapters"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: SetupInterruption resumes an interrupted setup, and SetupGeneration.finish"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: InitFlow runs the wizard, the summary and its confirmation, then the generation"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests: SetupLaunch resumes first, then runs InitFlow or the replay"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>End-to-end tests: a scripted hscaffold init under a pseudo-terminal"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K07["K07 · 🐍 implementer<br/>Build WizardConfiguration and its errors"]:::implementer
    K08["K08 · 🐍 implementer<br/>Build SetupPreview, the summary of an interactive init"]:::implementer
    K09["K09 · 🐍 implementer<br/>Build SetupInterruption, and SetupGeneration.finish for the done screen"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K10["K10 · 🐍 implementer<br/>Build InitFlow: wizard, summary and confirmation, then generation"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K11["K11 · 🐍 implementer<br/>Wire SetupLaunch: the resume first, then InitFlow or the replay"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K12["K12 · 📝 doc-writer<br/>READMEs and graphs of src/hscaffold/modules/setup and tests/e2e"]:::doc_writer
  end
  K01 --> K07
  K02 --> K08
  K03 --> K09
  K04 --> K10
  K07 --> K10
  K08 --> K10
  K09 --> K10
  K05 --> K11
  K06 --> K11
  K09 --> K11
  K10 --> K11
  K11 --> K12
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: WizardConfiguration turns the wizard answers into the HarnessConfig

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/setup/configurations/test_configuration.py`
- `tests/setup/configurations/exceptions/test_setup_configuration_errors.py`

**Done when:** `uv run pytest --collect-only -q tests/setup/configurations` loads; the only errors allowed are imports of `hscaffold.modules.setup.configurations` (not written yet), which the hand-off reports.

**Brief:**

Write the tests of WizardConfiguration and its errors before the code, pinned on the interface below. No prerequisite delivers the step from the answers the wizard holds in memory (WizardAnswers, T2.05) to the HarnessConfig that the summary shows and harness.yaml saves (T2.06). This class is that step.

Applies:
- [📝 UC-F1-06](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md): the summary is built from every answer.
- [📏 BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md): building writes nothing.
- [📜 D12](docs/specs/06-decisions/product/d12-wizard-and-configuration-file.md): the wizard and the file are equal paths to the same setup.
- [📝 UC-F1-02](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md) to [UC-F1-05](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-05-choose-the-modules.md): the answers of each step.

Cases:
- Full answers give a config whose project, git, project_management, ai_tools (in order) and modules equal the answers.
- Languages python (no toolchain) and typescript with toolchain npm give [("python", None), ("typescript", "npm")] as (id, toolchain) pairs, in order.
- modules None gives ModulesConfig().
- Each of project, git and project_management left None raises SESetupConfigurationIncompleteError, whose cause names the missing key ("project", "git" or "project-management").
- tmp_path is unchanged after build.
- test_setup_configuration_errors.py checks each class's base, EXIT_CODE (ExitCode.FAILURE) and the sorted __all__ of the package.

Build WizardAnswers and the config models directly. One Test&lt;Subject> class per file, test names as sentences, no __init__.py, no unittest.mock (AGENT.md, Tests).

Interface (the tests and the code meet on it): Module hscaffold.modules.setup.configurations.configuration (new entity folder src/hscaffold/modules/setup/configurations/, empty __init__.py): class WizardConfiguration, which turns the answers the wizard holds in memory into the HarnessConfig that the summary shows and harness.yaml saves.
- __init__(self, logger: Optional[Logger] = None) -> None. Attribute: logger.
- build(self, answers: WizardAnswers) -> HarnessConfig:
  1. When answers.project, answers.git or answers.project_management is None, it logs at ERROR and raises SESetupConfigurationIncompleteError. Its cause names each missing key, in WizardAnswers.INTERVIEW_KEYS spelling and order ("project", "git", "project-management"). Its action is "Answer every step of the wizard, then confirm the summary."
  2. Otherwise it returns a HarnessConfig with:
     - project = answers.project;
     - languages = one entry per LanguageChoice of answers.languages, in order, taken from choice.entry() (the id alone when toolchain is None, else the id and the toolchain), so that [(language.id, language.toolchain) for language in config.languages] lists the same pairs;
     - git = answers.git;
     - project_management = answers.project_management;
     - ai_tools = list(answers.ai_tools), in order;
     - modules = answers.modules, or ModulesConfig() when None.
  3. An SEInvalidModelException raised by HarnessConfig's validation passes unchanged.
  It reads and writes no file, asks nothing, and logs at DEBUG the number of languages and AI tools.
Package hscaffold.modules.setup.configurations.exceptions: grouped file exceptions/setup_configuration_errors.py, re-exported by its __init__ in a sorted __all__. First SESetupConfigurationError(SEError), with the constructor (cause: str, action: str) inherited from SEException and the inherited EXIT_CODE ExitCode.FAILURE. Then SESetupConfigurationIncompleteError(SESetupConfigurationError).
Names used:
- WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers (T2.05): project, languages: List[LanguageChoice], git, project_management, ai_tools, modules, from_interview, INTERVIEW_KEYS.
- LanguageChoice from hscaffold.models.setup.language_choices.language_choice: id, toolchain, entry() -> Union[str, Dict[str, str]].
- HarnessConfig from hscaffold.models.config.harness_config.harness_config, as T2.06 left it: languages is a list of the language model with id and toolchain: Optional[str].
- ModulesConfig from hscaffold.models.config.modules.modules_config.
- SEError and SEInvalidModelException from hscaffold.exceptions.
- ExitCode from hscaffold.exceptions.enums.

### <a id="k02"></a>K02: Tests: SetupPreview builds the S-F1-03 summary from the packs and the AI tool adapters

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/setup/previews/test_preview.py`

**Done when:** `uv run pytest --collect-only -q tests/setup/previews/test_preview.py` loads; the only error allowed is the import of `hscaffold.modules.setup.previews.preview` (not written yet), which the hand-off reports.

**Brief:**

Write the tests of SetupPreview before the code, pinned on the interface below. It builds the summary of what an interactive init will write. The answers become the config; the chosen packs give their skeleton files and the chosen AI tool adapters give theirs. T2.06's SummaryBuilder puts them in groups, in order, with harness.yaml last.

Applies:
- [📝 UC-F1-06](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md): main flow step 1.
- [🖥️ S-F1-03](docs/specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md).
- [📏 BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md).
- [📝 UC-F1-07](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md): what will be written.
- [📌 REQ-T09-01](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md).

Cases, with the real Registry (the Python and TypeScript packs and the first-party AI adapters):
- With languages python and claude-code at project scope, the groups are the python skeleton group (kind skeleton, step languages), then the claude-code group (kind ai-tool, step ai-tools). The summary's last group is harness.yaml.
- file_count equals the sum of the group paths.
- toolchains maps each chosen pack id to its declared toolchains, the default first.
- No language and no AI tool give only the harness group.
- tmp_path (the folder) is unchanged after summary().

Build the HarnessConfig directly. One TestSetupPreview class, test names as sentences, no unittest.mock.

Interface (the tests and the code meet on it): Module hscaffold.modules.setup.previews.preview (new entity folder src/hscaffold/modules/setup/previews/, empty __init__.py): class SetupPreview, the S-F1-03 summary of what an interactive init will write. It is built from the packs and the AI tool adapters before anything is written.
- __init__(self, packs: Optional[PackSet] = None, toolset: Optional[Toolset] = None, builder: Optional[SummaryBuilder] = None, logger: Optional[Logger] = None) -> None. Attributes: packs (PackSet() when None), toolset (Toolset() when None), builder (SummaryBuilder() when None) and logger. Nothing is built with a logger.
- toolchains(self, config: HarnessConfig) -> Dict[str, List[str]]: builder.toolchains(packs.packs(config)). It maps each chosen pack id to its declared toolchains, the default first.
- groups(self, config: HarnessConfig) -> List[SummaryFileGroup]:
  - first, for each pack of packs.packs(config) in order, builder.pack_group(pack, config, packs.folders(config, pack));
  - then, for each tool of config.ai_tools in order, builder.ai_tool_group(adapter, tool, config), where adapter is the adapter of toolset.adapters(config, tool.scope, None) whose ID equals tool.id.value;
  - a tool with no such adapter gives no group, and a WARNING log names the tool id.
- summary(self, config: HarnessConfig, folder: Path) -> SetupSummary: builder.build(config, folder, groups(config)). The harness group (harness.yaml) comes last, and the builder computes the clashes.
It reads only the packs and the adapters: it writes nothing in folder and asks nothing. It logs at DEBUG the number of groups and files.
Names used:
- PackSet from hscaffold.modules.setup.pack_sets.pack_set (T2.07): PackSet(registry=None); packs(config) -> List[LanguagePack]; folders(config, pack) -> List[str].
- Toolset from hscaffold.modules.lifecycle.toolsets.toolset: Toolset(registry=None); adapters(config: HarnessConfig, scope: AiToolScope, chosen: Optional[AiToolScope]) -> List[AiToolAdapter].
- AiToolAdapter from hscaffold.adapters.ai.ai_tool: ID: ClassVar[str].
- SummaryBuilder from hscaffold.modules.setup.summaries.summary_builder (T2.06): toolchains(packs) -> Dict[str, List[str]]; pack_group(pack, config, folders) -> SummaryFileGroup; ai_tool_group(adapter, tool, config) -> SummaryFileGroup; build(config, folder, groups, skipped=(), warnings=()) -> SetupSummary.
- SummaryFileGroup from hscaffold.models.setup.summaries.file_groups.summary_file_group: kind, source, step, paths.
- SetupSummary from hscaffold.models.setup.summaries.summary: folder, answers, groups, clashes, file_count, folders, is_clashing.
- SummaryGroupKind and SummaryStep from hscaffold.models.setup.summaries.enums.
- HarnessConfig from hscaffold.models.config.harness_config.harness_config: ai_tools: List[AiToolConfig], each with id: AiToolId and scope: AiToolScope.

### <a id="k03"></a>K03: Tests: SetupInterruption resumes an interrupted setup, and SetupGeneration.finish

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/setup/interruptions/conftest.py`
- `tests/setup/interruptions/test_interruption.py`
- `tests/setup/interruptions/stand_in_runner.py`
- `tests/setup/generations/test_generation.py`

**Done when:** `uv run pytest --collect-only -q tests/setup/interruptions tests/setup/generations` loads; the only errors allowed are imports of `hscaffold.modules.setup.interruptions` and of the modules of T2.07 and T2.09 if not merged yet, which the hand-off reports.

**Brief:**

Write the tests of SetupInterruption before the code, and add one test of the new SetupGeneration.finish to T2.07's TestSetupGeneration class in tests/setup/generations/test_generation.py. Keep that file's existing tests unchanged. All of it is pinned on the interface below.

Applies:
- [📝 UC-F1-09](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md): the main flow, flows 4a and 2a, error flow 2 and acceptance criteria 1, 3, 4 and 5.
- [📏 BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md).
- [🖥️ S-F1-04](docs/specs/02-functional/f01-project-setup/screens/s-f1-04-generation-progress.md): the Resume state and Ctrl+C with exit code 130.
- [🖥️ S-F1-05](docs/specs/02-functional/f01-project-setup/screens/s-f1-05-done-and-next-steps.md).
- [Reliability and repeatability](docs/specs/05-non-functional/reliability-and-repeatability.md#measure): NFR-REL-04.

How to test:
- Build the console with the real TerminalConsole over tests.lifecycle.tty.TtyProbe(answers, interactive), imported by its full path, and read probe.output.
- conftest.py builds an interrupted setup in tmp_path:
  - harness.yaml written with HarnessConfigFile().write, from a small config: no language, git host plain, project-management none, claude-code at project scope. It needs no uv or pnpm.
  - The state saved by SetupSequence(root, StandInRunner()).begin(SetupPlan(PackSet(), Toolset()).steps(config), "0.1.0").
  - The first step recorded done with SetupStateFile().save(state.with_step(...), root), or a run stopped after step 1.
  - stand_in_runner.py holds StandInRunner(SetupStepRunner), a real subclass: no unittest.mock.
- Skip a test when git is missing.

Cases:
- pending() is False on an empty folder, and resume() returns None with nothing printed or written.
- An interrupted setup with "y" resumes. Expect "Resuming a setup that stopped at step" and "already done, skipped", ExitCode.SUCCESS, "Setup finished", and .hscaffold/setup.json removed.
- config_given=True, or a console that is not interactive, resumes with no question read.
- "n" returns ExitCode.SUCCESS and changes no file (compare bytes before and after).
- A harness.yaml changed since the stop raises SESetupResumeConfigChanged with no file changed. So does a harness.yaml removed since the stop.
- A damaged setup.json raises SESetupResumeStateDamaged.
- finish() shows the done screen and returns its exit code.

Interface (the tests and the code meet on it): Module hscaffold.modules.setup.interruptions.interruption (new entity folder src/hscaffold/modules/setup/interruptions/, empty __init__.py): class SetupInterruption. It finds an interrupted setup in the folder and resumes it through T2.09's SetupResume, before the wizard asks anything and before a replay.
- ClassVars:
  - COMMAND: str = "init";
  - CONFIG_FILE: str = "harness.yaml";
  - CONFIG_ACTION: str = "Restore harness.yaml, or remove .hscaffold/setup.json to start the setup over.";
  - STOPPED_LINE: str = "Stopped: finished steps are kept and `hscaffold init` resumes."
- __init__(self, roots: ScopeRoots, engine_version: Optional[str] = None, config_given: bool = False, packs: Optional[PackSet] = None, toolset: Optional[Toolset] = None, console: Optional[TerminalConsole] = None, clock: Optional[Callable[[], float]] = None, logger: Optional[Logger] = None) -> None. Attributes:
  - roots;
  - engine_version (PackageVersion().read() when None);
  - config_given;
  - packs (PackSet() when None);
  - toolset (Toolset() when None);
  - console (TerminalConsole() when None);
  - clock (time.monotonic when None);
  - state_file (SetupStateFile());
  - config_file (HarnessConfigFile());
  - logger.
  Nothing is built with a logger.
- pending(self) -> bool: state_file.exists(roots.project).
- resume(self) -> Optional[ExitCode]:
  1. When pending() is False, it returns None at once. It prints nothing, asks nothing and writes nothing: a new setup goes on to the wizard or the replay, and their folder check refuses a finished one.
  2. config = config_file.load(roots.project / CONFIG_FILE). An SEHarnessFileError (hscaffold.config.exceptions) or an SEInvalidHarnessConfigException is logged at ERROR. It is raised again from the error as SESetupResumeConfigChanged(f"Cannot resume: {path} is missing or no longer valid.", CONFIG_ACTION), before anything is printed or written.
  3. It prepares the run:
     - steps = SetupPlan(packs, toolset).steps(config);
     - console.header(COMMAND, f"Generating {config.project.name}");
     - tracker = ProgressTracker(console, len(steps), clock);
     - performer = StepPerformer(config, roots, engine_version, tracker, packs, toolset);
     - started = clock();
     - generation = SetupGeneration(roots, engine_version=engine_version, packs=packs, toolset=toolset, console=console, clock=clock).
  4. outcome = SetupResume(roots.project, performer, config_given, console).resume(), then match outcome:
     - ResumeOutcome.DECLINED: it returns ExitCode.SUCCESS, with no file changed (UC-F1-09 flow 4a).
     - ResumeOutcome.NO_SETUP: it returns None.
     - ResumeOutcome.RESUMED: it returns generation.finish(config, performer, started, problems). problems is performer.verification.problems(performer.diagnostic), or [] when performer.diagnostic is None. The result is the done screen of S-F1-05, with ExitCode.SUCCESS when healthy.
  5. An SESetupSequenceStepFailed whose __cause__ is an SESetupVerificationProblems is caught. It returns generation.finish(config, performer, started, problems), which gives ExitCode.FAILURE, and the files and the setup state stay. Any other SESetupSequenceStepFailed is logged at ERROR and raised again (exit code 1, with its cause shown).
  6. A KeyboardInterrupt while the steps run is caught. It calls console.line(LineKind.INFORMATION, STOPPED_LINE) and returns ExitCode.CANCELLED (130). The running step stays running in .hscaffold/setup.json for the next run.
  SESetupResumeStateDamaged and SESetupResumeConfigChanged of SetupResume pass unchanged, raised before any file is written.
SetupGeneration (T2.07, hscaffold.modules.setup.generations.generation) gains one public sync method. run() and SetupInterruption both use it, so that the done screen is written once:
- finish(self, config: HarnessConfig, performer: StepPerformer, started: float, problems: Sequence[Tuple[str, str]]) -> ExitCode returns CompletionScreen(console).show(...) with:
  - project=config.project.name;
  - project_root=roots.project;
  - written=performer.written;
  - seconds=clock() - started;
  - skipped=performer.skipped, plus (config.project_management.tool.value, StepPerformer.ADAPTER_UNAVAILABLE) when the tool is not ProjectManagementTool.NONE;
  - files=key_files(config);
  - commands=next_commands(config);
  - problems=list(problems).
- run() now calls finish for its healthy end and for its verification-problems end. Its behaviour is unchanged.
Names used:
- SetupResume from hscaffold.modules.setup.resumes.resume (T2.09): SetupResume(project_root, runner, config_given=False, console=None); resume() -> ResumeOutcome.
- ResumeOutcome from hscaffold.modules.setup.resumes.enums: DECLINED, NO_SETUP, RESUMED.
- SESetupResumeConfigChanged and SESetupResumeStateDamaged from hscaffold.modules.setup.resumes.exceptions: (cause: str, action: str).
- SetupStateFile from hscaffold.modules.setup.states.state_file: exists(project_root) -> bool.
- SESetupSequenceStepFailed from hscaffold.modules.setup.sequences.exceptions.
- SetupPlan from hscaffold.modules.setup.plans.plan: SetupPlan(packs, toolset).steps(config) -> List[SetupStep].
- StepPerformer from hscaffold.modules.setup.performers.performer: StepPerformer(config, roots, engine_version, tracker, packs, toolset); attributes written, skipped, diagnostic and verification; ADAPTER_UNAVAILABLE.
- SESetupVerificationProblems from hscaffold.modules.setup.verifications.exceptions.
- CompletionScreen from hscaffold.modules.setup.completions.completion_screen.
- SetupGeneration from hscaffold.modules.setup.generations.generation: key_files(config), next_commands(config), run().
- PackSet from hscaffold.modules.setup.pack_sets.pack_set.
- Toolset from hscaffold.modules.lifecycle.toolsets.toolset.
- ProgressTracker from hscaffold.terminal.progress.progress.
- TerminalConsole from hscaffold.terminal.consoles.console: header(command, title), line(kind, text).
- LineKind from hscaffold.terminal.themes.enums.
- PackageVersion from hscaffold.terminal.package_version.
- HarnessConfigFile from hscaffold.config.harness_config_file: load(path) -> HarnessConfig.
- SEHarnessFileError from hscaffold.config.exceptions.
- SEInvalidHarnessConfigException from hscaffold.models.config.harness_config.exceptions.
- ScopeRoots from hscaffold.models.lifecycle.roots.roots: project, home.
- ProjectManagementTool from hscaffold.models.config.project_management.enums.
- ExitCode from hscaffold.exceptions.enums: SUCCESS 0, FAILURE 1, USAGE 2, CANCELLED 130.

### <a id="k04"></a>K04: Tests: InitFlow runs the wizard, the summary and its confirmation, then the generation

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/setup/init_flows/init_flow/conftest.py`
- `tests/setup/init_flows/init_flow/test_init_flow_setup.py`
- `tests/setup/init_flows/init_flow/test_init_flow_refusals.py`
- `tests/setup/init_flows/init_flow/test_init_flow_edits.py`

**Done when:** `uv run pytest --collect-only -q tests/setup/init_flows` loads; the only errors allowed are imports of `hscaffold.modules.setup.init_flows`, `hscaffold.modules.setup.configurations`, `hscaffold.modules.setup.previews`, `hscaffold.modules.setup.interruptions` and of prerequisite modules not merged yet, which the hand-off reports.

**Brief:**

Write the in-process tests of InitFlow before the code, pinned on the interface below. The source file needs several test classes, so its tests go in the folder tests/setup/init_flows/init_flow/ (AGENT.md, Tests), with the shared fixtures in conftest.py.

Applies:
- [🔀 FL-F1-01](docs/specs/02-functional/f01-project-setup/flows/fl-f1-01-set-up-an-empty-project.md): the flowchart and its errors.
- [📝 UC-F1-01](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md).
- [📝 UC-F1-06](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md): flows 4a and 4b, Ctrl+C, and acceptance criterion 2.
- [📝 UC-F1-07](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md).
- [📏 BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md).
- [📜 D10](docs/specs/06-decisions/product/d10-init-creates-the-harness-and-the-skeleton.md).
- [📜 D12](docs/specs/06-decisions/product/d12-wizard-and-configuration-file.md).
- Screens [S-F1-01](docs/specs/02-functional/f01-project-setup/screens/s-f1-01-welcome-and-machine-check.md), [S-F1-02](docs/specs/02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md), [S-F1-03](docs/specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md), [S-F1-04](docs/specs/02-functional/f01-project-setup/screens/s-f1-04-generation-progress.md) and [S-F1-05](docs/specs/02-functional/f01-project-setup/screens/s-f1-05-done-and-next-steps.md).

How to test:
- Build InitFlow(folder=tmp_path / "project" or an empty tmp folder, version="0.1.0", home=tmp_path / "home", console=TerminalConsole over tests.lifecycle.tty.TtyProbe(answers), built_modules=()) with the real Registry.
- Script the answers as newline-separated lines in the order of T2.05's prompts (project name, description, languages, Git host and branches, project-management tool, AI tools and scope, modules), then the summary answer.
- Prefer answers that need no uv or pnpm: no language (confirm "Set up the harness without a skeleton?"), Git host plain, project-management none, claude-code at project scope.
- Skip when git is missing. No unittest.mock.

Cases:
- test_init_flow_setup.py: "y" saves harness.yaml and generates. The output shows, in this order, the welcome, "Step 1 of 5", the summary ("Write these files?"), "Generating", then "Setup finished". The result is ExitCode.SUCCESS and .hscaffold/setup.json is gone. HarnessConfigFile().load(harness.yaml) holds the answers.
- test_init_flow_refusals.py:
  - "n" returns ExitCode.SUCCESS with "Nothing was written." and the folder byte for byte as it was.
  - A folder that did not exist does not exist after a no.
  - A KeyboardInterrupt at the summary question (a stdin stand-in whose readline raises KeyboardInterrupt) returns ExitCode.CANCELLED with CANCELLED_LINE and nothing written.
  - A wizard result other than SUCCESS is returned unchanged, and the wizard's SE exceptions pass (a folder holding a project gives SESetupFolderHoldsProjectError).
- test_init_flow_edits.py:
  - "e" then a step name asks that step again and shows the summary again before "y".
  - step() returns the right WizardStep subclass for each SummaryStep, by parametrize.

Interface (the tests and the code meet on it): Module hscaffold.modules.setup.init_flows.init_flow (new entity folder src/hscaffold/modules/setup/init_flows/, empty __init__.py): class InitFlow, the interactive `hscaffold init` of FL-F1-01 from end to end. It runs T2.05's wizard, then T2.06's summary and its confirmation with harness.yaml saved, then T2.07's generation with its progress and its done screen.
- ClassVars: COMMAND: str = "init"; CANCELLED_LINE: str = "Setup cancelled. Nothing was written."
- __init__(self, folder: Optional[Path] = None, version: str = "", home: Optional[Path] = None, registry: Optional[Registry] = None, console: Optional[TerminalConsole] = None, environment: Optional[Mapping[str, str]] = None, built_modules: Optional[Sequence[str]] = None, clock: Optional[Callable[[], float]] = None, logger: Optional[Logger] = None) -> None. Attributes:
  - folder ((folder if given else Path.cwd()).resolve());
  - version;
  - roots (ScopeRoots(project=self.folder, home=home if home else Path.home()));
  - registry (Registry() when None);
  - console (TerminalConsole() when None);
  - environment (os.environ when None);
  - built_modules (as given);
  - clock (time.monotonic when None);
  - wizard (SetupWizard(self.folder, version, registry, console, environment, built_modules));
  - configuration (WizardConfiguration());
  - preview (SetupPreview(PackSet(registry), Toolset(registry)));
  - confirmation (SummaryConfirmation(console));
  - logger.
  Nothing is built with a logger.
- step(self, choice: SummaryStep) -> WizardStep, with match/case:
  - PROJECT -> ProjectStep(console, folder);
  - LANGUAGES -> LanguageStep(console, registry, environment=environment);
  - GIT -> GitHostStep(console, registry);
  - PROJECT_MANAGEMENT -> ManagementToolStep(console, registry);
  - AI_TOOLS -> AiToolStep(console, registry);
  - MODULES -> ModuleStep(console, built_modules).
- confirm(self, answers: WizardAnswers) -> SummaryChoice. It repeats until the answer is YES or NO:
  - config = configuration.build(answers);
  - summary = preview.summary(config, folder);
  - choice, edited = confirmation.confirm(summary, config, preview.toolchains(config));
  - on SummaryChoice.EDIT, answers = self.step(edited).answer(answers), and the summary is shown again (UC-F1-06 flow 4a).
  It returns YES once harness.yaml is written, or NO, after which nothing is written.
- init(self) -> ExitCode:
  1. code = wizard.init(). When code is not ExitCode.SUCCESS, it is returned unchanged (CANCELLED 130 on Ctrl+C). The exceptions of the wizard (SESetupNoTerminalError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError...) pass unchanged.
  2. When folder does not exist, it creates it and its missing parents just before the confirmation, and records them. Then choice = confirm(wizard.answers). A KeyboardInterrupt before the answer is caught: it calls console.line(LineKind.INFORMATION, CANCELLED_LINE) and returns ExitCode.CANCELLED.
  3. Unless the choice is YES (so on NO, Ctrl+C or an exception), it removes the folders it created, deepest first, each only when empty, so that the disk is as it was (BR-F1-01).
  4. On NO it returns ExitCode.SUCCESS: the confirmation printed "Nothing was written." and the folder is as it was.
  5. On YES it returns SetupGeneration(roots, engine_version=version if version else None, packs=preview.packs, toolset=preview.toolset, console=console, clock=clock).run(). This shows the progress of S-F1-04, then the done screen of S-F1-05, and gives ExitCode.SUCCESS or ExitCode.FAILURE. A KeyboardInterrupt during the generation is caught: it calls console.line(LineKind.INFORMATION, SetupInterruption.STOPPED_LINE) and returns ExitCode.CANCELLED, with the running step left running for the resume.
  This one call shows, in this order, the welcome, the wizard steps, the summary, the progress and the done screen. Nothing is written before the summary is confirmed.
Names used:
- SetupWizard from hscaffold.modules.setup.wizards.wizard (T2.05): SetupWizard(folder, version, registry, console, environment, built_modules); init() -> ExitCode; answers: WizardAnswers.
- WizardStep from hscaffold.modules.setup.steps.step: answer(answers) -> WizardAnswers.
- The six steps: ProjectStep from hscaffold.modules.setup.projects.project_step; LanguageStep from hscaffold.modules.setup.languages.language_step; GitHostStep from hscaffold.modules.setup.git_hosts.git_host_step; ManagementToolStep from hscaffold.modules.setup.management_tools.management_tool_step; AiToolStep from hscaffold.modules.setup.ai_tools.ai_tool_step; ModuleStep from hscaffold.modules.setup.modules.module_step.
- WizardConfiguration from hscaffold.modules.setup.configurations.configuration: build(answers) -> HarnessConfig, raising SESetupConfigurationIncompleteError.
- SetupPreview from hscaffold.modules.setup.previews.preview: SetupPreview(packs, toolset); attributes packs and toolset; toolchains(config) -> Dict[str, List[str]]; summary(config, folder) -> SetupSummary.
- SummaryConfirmation from hscaffold.modules.setup.confirmations.confirmation (T2.06): SummaryConfirmation(console); confirm(summary, config, toolchains) -> Tuple[SummaryChoice, Optional[SummaryStep]].
- SummaryChoice (EDIT, NO, YES) and SummaryStep (AI_TOOLS, GIT, LANGUAGES, MODULES, PROJECT, PROJECT_MANAGEMENT) from hscaffold.models.setup.summaries.enums.
- SetupGeneration from hscaffold.modules.setup.generations.generation: run() -> ExitCode.
- SetupInterruption from hscaffold.modules.setup.interruptions.interruption: STOPPED_LINE.
- PackSet from hscaffold.modules.setup.pack_sets.pack_set.
- Toolset from hscaffold.modules.lifecycle.toolsets.toolset.
- Registry from hscaffold.registry.registry.
- TerminalConsole from hscaffold.terminal.consoles.console.
- LineKind from hscaffold.terminal.themes.enums.
- ScopeRoots from hscaffold.models.lifecycle.roots.roots.
- WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers.
- ExitCode from hscaffold.exceptions.enums: SUCCESS 0, FAILURE 1, USAGE 2, CANCELLED 130.

### <a id="k05"></a>K05: Tests: SetupLaunch resumes first, then runs InitFlow or the replay

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/setup/launches/test_launch.py`

**Done when:** `uv run pytest --collect-only -q tests/setup/launches/test_launch.py` loads; the only errors allowed are imports of `hscaffold.modules.setup.interruptions`, `hscaffold.modules.setup.init_flows` and of prerequisite modules not merged yet, which the hand-off reports.

**Brief:**

Extend T2.08's TestSetupLaunch class in tests/setup/launches/test_launch.py so that it pins the launch order below. Keep its existing tests: with no terminal and no --config the result is still SESetupNoTerminalError, and --config still replays.

Applies:
- [📝 UC-F1-09](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md): the trigger, with or without --config, and acceptance criterion 5.
- [📝 UC-F1-01](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md).
- [📜 D12](docs/specs/06-decisions/product/d12-wizard-and-configuration-file.md).
- [📏 BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md).
- [Repository layout](docs/specs/03-technical/repository-layout.md#rules-of-the-layout): modules/setup/ holds the resume and the wiring, and the command holds no logic.

New cases, in tmp_path:
- A folder holding harness.yaml and an interrupted .hscaffold/setup.json, launched with config_path=folder / "harness.yaml" and no terminal, resumes with no question. Expect ExitCode.SUCCESS and setup.json removed. Build the state as SetupSequence.begin does, with a small config: no language, Git host plain, project-management none, claude-code at project scope.
- The same folder with no --config and no terminal also resumes with no question (UC-F1-09 step 4). It does not raise SESetupNoTerminalError.
- A damaged setup.json raises SESetupResumeStateDamaged before anything is written.
- An empty folder with no terminal and no --config still raises SESetupNoTerminalError (InitFlow's wizard), with nothing written.

Skip when git is missing. No unittest.mock.

Interface (the tests and the code meet on it): Module hscaffold.modules.setup.launches.launch (T2.08's file, changed here): class SetupLaunch, which the init command calls. Since T2.08, InitCommand calls SetupLaunch(folder, config, version).launch(); InitCommand is not changed.
- __init__ is unchanged: (self, folder: Optional[Path] = None, config_path: Optional[Path] = None, version: str = '', logger: Optional[Logger] = None) -> None. Attributes: folder (Path.cwd() when None), config_path, version and logger.
- launch(self) -> ExitCode:
  1. code = SetupInterruption(ScopeRoots(project=self.folder.resolve(), home=Path.home()), engine_version=self.version if self.version else None, config_given=self.config_path is not None).resume(). When code is not None it is returned. So an interrupted setup is resumed before the wizard asks anything and before the replay reads its file (UC-F1-09). With --config, or with no terminal, no question is asked.
  2. Otherwise, when config_path is None, it returns InitFlow(self.folder, self.version).init(): the welcome, the wizard steps, the summary and its confirmation with harness.yaml saved, the generation with its progress, and the done screen.
  3. Otherwise it returns SetupReplay(self.folder, self.config_path, engine_version=self.version if self.version else None).replay(), as T2.08 left it.
  It logs at DEBUG which path it took. The exceptions of the resume, the flow and the replay pass unchanged.
The command line it gives (tests/e2e/inits/ drive it under a pseudo-terminal):
- `hscaffold init [FOLDER]` in an empty folder shows, in this order:
  - the welcome and the machine check (S-F1-01);
  - "Step 1 of 5" to "Step 5 of 5" (S-F1-02);
  - the summary with "Write these files?" (S-F1-03);
  - the progress with the header "Generating &lt;project>" (S-F1-04);
  - then "Setup finished: &lt;project>" (S-F1-05).
  It exits with code 0, harness.yaml is saved, and .hscaffold/setup.json is gone at the end.
- Answering n (or Enter) to "Write these files?" prints "Nothing was written." and exits 0. The folder is exactly as it was: same entries, same bytes.
- Ctrl+C before the answer prints "Setup cancelled. Nothing was written." and exits 130, with the folder as it was.
- A run killed during the generation leaves .hscaffold/setup.json. When `hscaffold init` runs again:
  - it prints "Resuming a setup that stopped at step &lt;n>." and "already done, skipped" for the steps done, before any "Step 1 of 5" line;
  - it asks "Resume the setup?" in a terminal (with --config, no question);
  - it runs the steps left, removes .hscaffold/setup.json, shows "Setup finished" and exits 0.
  The files then equal those of an uninterrupted run: every file outside .git/, byte for byte.
- `hscaffold init` run again on a finished setup is refused (SESetupFolderAlreadySetUpError, exit 1) and changes no file (REQ-T01-03).
- The harness.yaml an init saved, copied into another empty folder and replayed there with `hscaffold init --config harness.yaml`, gives the same files: every file outside .git/, byte for byte.
Names used:
- SetupInterruption from hscaffold.modules.setup.interruptions.interruption: SetupInterruption(roots, engine_version=None, config_given=False, ...); resume() -> Optional[ExitCode]; STOPPED_LINE.
- InitFlow from hscaffold.modules.setup.init_flows.init_flow: InitFlow(folder, version); init() -> ExitCode.
- SetupReplay from hscaffold.modules.setup.replays.replay (T2.08): replay() -> ExitCode.
- ScopeRoots from hscaffold.models.lifecycle.roots.roots.
- ExitCode from hscaffold.exceptions.enums.

### <a id="k06"></a>K06: End-to-end tests: a scripted hscaffold init under a pseudo-terminal

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/e2e/inits/terminal_session.py`
- `tests/e2e/inits/conftest.py`
- `tests/e2e/inits/test_init_setup.py`
- `tests/e2e/inits/test_init_refusals.py`
- `tests/e2e/inits/test_init_resume.py`
- `tests/e2e/inits/test_init_replay.py`

**Done when:** `uv run pytest --collect-only -q tests/e2e/inits` loads with no error (the tests run the console script, so they import no module that is not written yet).

**Brief:**

Write the end-to-end tests of the acceptance criteria of TICKET.md. They run the installed console script `hscaffold` (Path(sys.executable).parent / "hscaffold") as a child process under a real pseudo-terminal, built with the standard library only (os.openpty or pty, subprocess, select, signal). The wizard needs a terminal, so a pipe would get SESetupNoTerminalError.

Applies:
- [🔀 FL-F1-01](docs/specs/02-functional/f01-project-setup/flows/fl-f1-01-set-up-an-empty-project.md).
- [📝 UC-F1-01](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md) to [UC-F1-07](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md).
- [📝 UC-F1-09](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md).
- [📏 BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md).
- [📏 BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md).
- [📜 D10](docs/specs/06-decisions/product/d10-init-creates-the-harness-and-the-skeleton.md).
- [📜 D12](docs/specs/06-decisions/product/d12-wizard-and-configuration-file.md).
- [📌 REQ-T01-03](docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md).
- [📌 REQ-T09-01](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md).
- [Reliability and repeatability](docs/specs/05-non-functional/reliability-and-repeatability.md#measure): NFR-REL-01, NFR-REL-03 and NFR-REL-04.
- Screens S-F1-01 to S-F1-05 (docs/specs/02-functional/f01-project-setup/screens/).

Files:
- terminal_session.py holds one class, TerminalSession. It starts the command in a cwd with an environment of NO_COLOR=1, COLUMNS=120, no CI and HOME in tmp_path. It offers:
  - expect(text, timeout_s), which waits for text in the output and fails with the output so far;
  - send(line);
  - interrupt(), which writes \x03;
  - kill(), SIGKILL to the process group;
  - wait(timeout_s) -> int;
  - output (str).
- conftest.py holds the fixtures and a helper that answers the wizard. It waits for each prompt of T2.05 by its text, never blind input: project name, description, languages (python), toolchain (default), Git host (plain or github) and branches, project-management (none), AI tools (claude-code at project scope), modules. It also compares two folders: every file outside .git/, path and bytes.
- test_init_setup.py, criteria 1 and 5:
  - the screens come in order: welcome, Step 1 of 5 ... Step 5 of 5, "Write these files?", "Generating", "Setup finished";
  - exit 0;
  - harness.yaml loads with HarnessConfigFile;
  - .hscaffold/setup.json is gone;
  - the generated project passed its packs' commands (healthy done screen).
- test_init_refusals.py, criterion 2: answering n gives "Nothing was written.", exit 0 and the folder unchanged. Ctrl+C at the summary gives exit 130 with the folder unchanged.
- test_init_resume.py, criterion 3:
  - start init and confirm;
  - poll .hscaffold/setup.json until a step after the first is recorded running (the verify step runs the pack commands and is slow), then kill();
  - run init again: "Resuming a setup that stopped at step" comes before any "Step 1 of 5"; answer the resume question; exit 0; setup.json gone;
  - the files equal those of an uninterrupted run in another folder;
  - a third run on the finished folder exits 1 and changes no file.
- test_init_replay.py, criterion 4: copy the saved harness.yaml into another empty folder and run `hscaffold init --config harness.yaml` there; the files are the same.

Skip on non-Linux and when git or uv is missing, reusing the skip conditions of T2.07's tests/e2e/generations/helpers.py where they fit. One Test&lt;Subject> class per test file, no unittest.mock, no third-party package (no pexpect: pyproject.toml is not this ticket's).

Interface (the tests and the code meet on it): Module hscaffold.modules.setup.launches.launch (T2.08's file, changed here): class SetupLaunch, which the init command calls. Since T2.08, InitCommand calls SetupLaunch(folder, config, version).launch(); InitCommand is not changed.
- __init__ is unchanged: (self, folder: Optional[Path] = None, config_path: Optional[Path] = None, version: str = '', logger: Optional[Logger] = None) -> None. Attributes: folder (Path.cwd() when None), config_path, version and logger.
- launch(self) -> ExitCode:
  1. code = SetupInterruption(ScopeRoots(project=self.folder.resolve(), home=Path.home()), engine_version=self.version if self.version else None, config_given=self.config_path is not None).resume(). When code is not None it is returned. So an interrupted setup is resumed before the wizard asks anything and before the replay reads its file (UC-F1-09). With --config, or with no terminal, no question is asked.
  2. Otherwise, when config_path is None, it returns InitFlow(self.folder, self.version).init(): the welcome, the wizard steps, the summary and its confirmation with harness.yaml saved, the generation with its progress, and the done screen.
  3. Otherwise it returns SetupReplay(self.folder, self.config_path, engine_version=self.version if self.version else None).replay(), as T2.08 left it.
  It logs at DEBUG which path it took. The exceptions of the resume, the flow and the replay pass unchanged.
The command line it gives (tests/e2e/inits/ drive it under a pseudo-terminal):
- `hscaffold init [FOLDER]` in an empty folder shows, in this order:
  - the welcome and the machine check (S-F1-01);
  - "Step 1 of 5" to "Step 5 of 5" (S-F1-02);
  - the summary with "Write these files?" (S-F1-03);
  - the progress with the header "Generating &lt;project>" (S-F1-04);
  - then "Setup finished: &lt;project>" (S-F1-05).
  It exits with code 0, harness.yaml is saved, and .hscaffold/setup.json is gone at the end.
- Answering n (or Enter) to "Write these files?" prints "Nothing was written." and exits 0. The folder is exactly as it was: same entries, same bytes.
- Ctrl+C before the answer prints "Setup cancelled. Nothing was written." and exits 130, with the folder as it was.
- A run killed during the generation leaves .hscaffold/setup.json. When `hscaffold init` runs again:
  - it prints "Resuming a setup that stopped at step &lt;n>." and "already done, skipped" for the steps done, before any "Step 1 of 5" line;
  - it asks "Resume the setup?" in a terminal (with --config, no question);
  - it runs the steps left, removes .hscaffold/setup.json, shows "Setup finished" and exits 0.
  The files then equal those of an uninterrupted run: every file outside .git/, byte for byte.
- `hscaffold init` run again on a finished setup is refused (SESetupFolderAlreadySetUpError, exit 1) and changes no file (REQ-T01-03).
- The harness.yaml an init saved, copied into another empty folder and replayed there with `hscaffold init --config harness.yaml`, gives the same files: every file outside .git/, byte for byte.
Names used:
- SetupInterruption from hscaffold.modules.setup.interruptions.interruption: SetupInterruption(roots, engine_version=None, config_given=False, ...); resume() -> Optional[ExitCode]; STOPPED_LINE.
- InitFlow from hscaffold.modules.setup.init_flows.init_flow: InitFlow(folder, version); init() -> ExitCode.
- SetupReplay from hscaffold.modules.setup.replays.replay (T2.08): replay() -> ExitCode.
- ScopeRoots from hscaffold.models.lifecycle.roots.roots.
- ExitCode from hscaffold.exceptions.enums.

### <a id="k07"></a>K07: Build WizardConfiguration and its errors

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/configurations/__init__.py`
- `src/hscaffold/modules/setup/configurations/configuration.py`
- `src/hscaffold/modules/setup/configurations/exceptions/__init__.py`
- `src/hscaffold/modules/setup/configurations/exceptions/setup_configuration_errors.py`

**Done when:** `uv run pytest tests/setup/configurations -n 2` and `uv run pytest tests/conventions -n 2` pass, and `uv run ruff check src/hscaffold/modules/setup/configurations` and `uv run mypy src/hscaffold/modules/setup/configurations` report nothing.

**Brief:**

Build WizardConfiguration and its grouped errors exactly as the interface below pins them, so that tests/setup/configurations/ (K01) passes. It turns T2.05's WizardAnswers into the HarnessConfig that T2.06's summary and confirmation take.

Applies:
- [📝 UC-F1-06](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md).
- [📏 BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md).
- [📜 D12](docs/specs/06-decisions/product/d12-wizard-and-configuration-file.md).
- [Repository layout](docs/specs/03-technical/repository-layout.md#rules-of-the-layout): modules/setup/ holds the wizard, the summary, the generation, the replay and the resume.

Rules (AGENT.md):
- Entity folder with an empty __init__.py, and one class per file.
- The exceptions grouped in exceptions/setup_configuration_errors.py, base first, re-exported in a sorted __all__.
- Banners, Google docstrings with Args, Returns and Raises.
- Logging: the logger stored by the class itself, lazy arguments, ERROR just before the raise, no value of an answer logged.
- The exception-and-log-messages skill for the message.
- Never pass a logger when building a class.
- Run `uv run ruff format` on your files only.

Interface (the tests and the code meet on it): Module hscaffold.modules.setup.configurations.configuration (new entity folder src/hscaffold/modules/setup/configurations/, empty __init__.py): class WizardConfiguration, which turns the answers the wizard holds in memory into the HarnessConfig that the summary shows and harness.yaml saves.
- __init__(self, logger: Optional[Logger] = None) -> None. Attribute: logger.
- build(self, answers: WizardAnswers) -> HarnessConfig:
  1. When answers.project, answers.git or answers.project_management is None, it logs at ERROR and raises SESetupConfigurationIncompleteError. Its cause names each missing key, in WizardAnswers.INTERVIEW_KEYS spelling and order ("project", "git", "project-management"). Its action is "Answer every step of the wizard, then confirm the summary."
  2. Otherwise it returns a HarnessConfig with:
     - project = answers.project;
     - languages = one entry per LanguageChoice of answers.languages, in order, taken from choice.entry() (the id alone when toolchain is None, else the id and the toolchain), so that [(language.id, language.toolchain) for language in config.languages] lists the same pairs;
     - git = answers.git;
     - project_management = answers.project_management;
     - ai_tools = list(answers.ai_tools), in order;
     - modules = answers.modules, or ModulesConfig() when None.
  3. An SEInvalidModelException raised by HarnessConfig's validation passes unchanged.
  It reads and writes no file, asks nothing, and logs at DEBUG the number of languages and AI tools.
Package hscaffold.modules.setup.configurations.exceptions: grouped file exceptions/setup_configuration_errors.py, re-exported by its __init__ in a sorted __all__. First SESetupConfigurationError(SEError), with the constructor (cause: str, action: str) inherited from SEException and the inherited EXIT_CODE ExitCode.FAILURE. Then SESetupConfigurationIncompleteError(SESetupConfigurationError).
Names used:
- WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers (T2.05): project, languages: List[LanguageChoice], git, project_management, ai_tools, modules, from_interview, INTERVIEW_KEYS.
- LanguageChoice from hscaffold.models.setup.language_choices.language_choice: id, toolchain, entry() -> Union[str, Dict[str, str]].
- HarnessConfig from hscaffold.models.config.harness_config.harness_config, as T2.06 left it: languages is a list of the language model with id and toolchain: Optional[str].
- ModulesConfig from hscaffold.models.config.modules.modules_config.
- SEError and SEInvalidModelException from hscaffold.exceptions.
- ExitCode from hscaffold.exceptions.enums.

### <a id="k08"></a>K08: Build SetupPreview, the summary of an interactive init

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/previews/__init__.py`
- `src/hscaffold/modules/setup/previews/preview.py`

**Done when:** `uv run pytest tests/setup/previews -n 2` and `uv run pytest tests/conventions -n 2` pass, and `uv run ruff check src/hscaffold/modules/setup/previews` and `uv run mypy src/hscaffold/modules/setup/previews` report nothing.

**Brief:**

Build SetupPreview exactly as the interface below pins it, so that tests/setup/previews/ (K02) passes. It gathers the groups of files the chosen packs and AI tool adapters will write, and builds the SetupSummary with T2.06's SummaryBuilder. T2.06's SummaryConfirmation then displays it and asks.

Applies:
- [📝 UC-F1-06](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md): main flow step 1.
- [🖥️ S-F1-03](docs/specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md).
- [📏 BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md).
- [📝 UC-F1-07](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md).
- [📌 REQ-T09-01](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md).

Rules (AGENT.md):
- Entity folder with an empty __init__.py.
- The engine holds no pack or adapter name: everything comes from the registry through PackSet and Toolset.
- Banners and Google docstrings.
- Lazy logging, with a WARNING for a tool with no adapter.
- Never pass a logger when building a class.
- Run `uv run ruff format` on your files only.

Interface (the tests and the code meet on it): Module hscaffold.modules.setup.previews.preview (new entity folder src/hscaffold/modules/setup/previews/, empty __init__.py): class SetupPreview, the S-F1-03 summary of what an interactive init will write. It is built from the packs and the AI tool adapters before anything is written.
- __init__(self, packs: Optional[PackSet] = None, toolset: Optional[Toolset] = None, builder: Optional[SummaryBuilder] = None, logger: Optional[Logger] = None) -> None. Attributes: packs (PackSet() when None), toolset (Toolset() when None), builder (SummaryBuilder() when None) and logger. Nothing is built with a logger.
- toolchains(self, config: HarnessConfig) -> Dict[str, List[str]]: builder.toolchains(packs.packs(config)). It maps each chosen pack id to its declared toolchains, the default first.
- groups(self, config: HarnessConfig) -> List[SummaryFileGroup]:
  - first, for each pack of packs.packs(config) in order, builder.pack_group(pack, config, packs.folders(config, pack));
  - then, for each tool of config.ai_tools in order, builder.ai_tool_group(adapter, tool, config), where adapter is the adapter of toolset.adapters(config, tool.scope, None) whose ID equals tool.id.value;
  - a tool with no such adapter gives no group, and a WARNING log names the tool id.
- summary(self, config: HarnessConfig, folder: Path) -> SetupSummary: builder.build(config, folder, groups(config)). The harness group (harness.yaml) comes last, and the builder computes the clashes.
It reads only the packs and the adapters: it writes nothing in folder and asks nothing. It logs at DEBUG the number of groups and files.
Names used:
- PackSet from hscaffold.modules.setup.pack_sets.pack_set (T2.07): PackSet(registry=None); packs(config) -> List[LanguagePack]; folders(config, pack) -> List[str].
- Toolset from hscaffold.modules.lifecycle.toolsets.toolset: Toolset(registry=None); adapters(config: HarnessConfig, scope: AiToolScope, chosen: Optional[AiToolScope]) -> List[AiToolAdapter].
- AiToolAdapter from hscaffold.adapters.ai.ai_tool: ID: ClassVar[str].
- SummaryBuilder from hscaffold.modules.setup.summaries.summary_builder (T2.06): toolchains(packs) -> Dict[str, List[str]]; pack_group(pack, config, folders) -> SummaryFileGroup; ai_tool_group(adapter, tool, config) -> SummaryFileGroup; build(config, folder, groups, skipped=(), warnings=()) -> SetupSummary.
- SummaryFileGroup from hscaffold.models.setup.summaries.file_groups.summary_file_group: kind, source, step, paths.
- SetupSummary from hscaffold.models.setup.summaries.summary: folder, answers, groups, clashes, file_count, folders, is_clashing.
- SummaryGroupKind and SummaryStep from hscaffold.models.setup.summaries.enums.
- HarnessConfig from hscaffold.models.config.harness_config.harness_config: ai_tools: List[AiToolConfig], each with id: AiToolId and scope: AiToolScope.

### <a id="k09"></a>K09: Build SetupInterruption, and SetupGeneration.finish for the done screen

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K10](#k10), [K11](#k11) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/interruptions/__init__.py`
- `src/hscaffold/modules/setup/interruptions/interruption.py`
- `src/hscaffold/modules/setup/generations/generation.py`

**Done when:** `uv run pytest tests/setup/interruptions tests/setup/generations tests/setup/resumes -n 2`, `uv run pytest tests/e2e/generations -n 2` (with only the tests whose tool is missing skipped) and `uv run pytest tests/conventions -n 2` pass, and `uv run ruff check src/hscaffold/modules/setup` and `uv run mypy src/hscaffold/modules/setup` report nothing.

**Brief:**

Build SetupInterruption exactly as the interface below pins it, so that tests/setup/interruptions/ (K03) passes. Also move the done-screen code of T2.07's SetupGeneration.run into the new public method finish(), and have run() call it. The done screen of a fresh run and of a resume is then written once (AGENT.md: similar logic is written once). tests/setup/generations and tests/e2e/generations must keep passing.

SetupInterruption is the bridge T2.09 left open: SetupResume needs a SetupStepRunner. SetupInterruption builds T2.07's StepPerformer from the saved harness.yaml, runs SetupResume, then ends like UC-F1-07 with the done screen.

Applies:
- [📝 UC-F1-09](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md): the main flow, flows 4a and 2a, the error flows and its flowchart.
- [📏 BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md).
- [🖥️ S-F1-04](docs/specs/02-functional/f01-project-setup/screens/s-f1-04-generation-progress.md): the Resume state and Ctrl+C (exit code 130, Proposed).
- [🖥️ S-F1-05](docs/specs/02-functional/f01-project-setup/screens/s-f1-05-done-and-next-steps.md).
- [📝 UC-F1-07](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md).
- [📌 REQ-T01-03](docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md).
- [Reliability and repeatability](docs/specs/05-non-functional/reliability-and-repeatability.md#measure).

Rules (AGENT.md):
- The entry method is resume, never run: the runnable-lifecycle convention.
- match/case on ResumeOutcome.
- Catch KeyboardInterrupt and SESetupSequenceStepFailed only.
- `raise ... from error`.
- ERROR just before each raise; paths and type names only in the logs.
- Banners, with the sync methods before the async ones, and Google docstrings.
- Never pass a logger when building a class.
- If a module of T2.07 or T2.09 is missing on the branch, report it in blocked_by rather than working around it (TKT-19).
- Run `uv run ruff format` on your files only.

Interface (the tests and the code meet on it): Module hscaffold.modules.setup.interruptions.interruption (new entity folder src/hscaffold/modules/setup/interruptions/, empty __init__.py): class SetupInterruption. It finds an interrupted setup in the folder and resumes it through T2.09's SetupResume, before the wizard asks anything and before a replay.
- ClassVars:
  - COMMAND: str = "init";
  - CONFIG_FILE: str = "harness.yaml";
  - CONFIG_ACTION: str = "Restore harness.yaml, or remove .hscaffold/setup.json to start the setup over.";
  - STOPPED_LINE: str = "Stopped: finished steps are kept and `hscaffold init` resumes."
- __init__(self, roots: ScopeRoots, engine_version: Optional[str] = None, config_given: bool = False, packs: Optional[PackSet] = None, toolset: Optional[Toolset] = None, console: Optional[TerminalConsole] = None, clock: Optional[Callable[[], float]] = None, logger: Optional[Logger] = None) -> None. Attributes:
  - roots;
  - engine_version (PackageVersion().read() when None);
  - config_given;
  - packs (PackSet() when None);
  - toolset (Toolset() when None);
  - console (TerminalConsole() when None);
  - clock (time.monotonic when None);
  - state_file (SetupStateFile());
  - config_file (HarnessConfigFile());
  - logger.
  Nothing is built with a logger.
- pending(self) -> bool: state_file.exists(roots.project).
- resume(self) -> Optional[ExitCode]:
  1. When pending() is False, it returns None at once. It prints nothing, asks nothing and writes nothing: a new setup goes on to the wizard or the replay, and their folder check refuses a finished one.
  2. config = config_file.load(roots.project / CONFIG_FILE). An SEHarnessFileError (hscaffold.config.exceptions) or an SEInvalidHarnessConfigException is logged at ERROR. It is raised again from the error as SESetupResumeConfigChanged(f"Cannot resume: {path} is missing or no longer valid.", CONFIG_ACTION), before anything is printed or written.
  3. It prepares the run:
     - steps = SetupPlan(packs, toolset).steps(config);
     - console.header(COMMAND, f"Generating {config.project.name}");
     - tracker = ProgressTracker(console, len(steps), clock);
     - performer = StepPerformer(config, roots, engine_version, tracker, packs, toolset);
     - started = clock();
     - generation = SetupGeneration(roots, engine_version=engine_version, packs=packs, toolset=toolset, console=console, clock=clock).
  4. outcome = SetupResume(roots.project, performer, config_given, console).resume(), then match outcome:
     - ResumeOutcome.DECLINED: it returns ExitCode.SUCCESS, with no file changed (UC-F1-09 flow 4a).
     - ResumeOutcome.NO_SETUP: it returns None.
     - ResumeOutcome.RESUMED: it returns generation.finish(config, performer, started, problems). problems is performer.verification.problems(performer.diagnostic), or [] when performer.diagnostic is None. The result is the done screen of S-F1-05, with ExitCode.SUCCESS when healthy.
  5. An SESetupSequenceStepFailed whose __cause__ is an SESetupVerificationProblems is caught. It returns generation.finish(config, performer, started, problems), which gives ExitCode.FAILURE, and the files and the setup state stay. Any other SESetupSequenceStepFailed is logged at ERROR and raised again (exit code 1, with its cause shown).
  6. A KeyboardInterrupt while the steps run is caught. It calls console.line(LineKind.INFORMATION, STOPPED_LINE) and returns ExitCode.CANCELLED (130). The running step stays running in .hscaffold/setup.json for the next run.
  SESetupResumeStateDamaged and SESetupResumeConfigChanged of SetupResume pass unchanged, raised before any file is written.
SetupGeneration (T2.07, hscaffold.modules.setup.generations.generation) gains one public sync method. run() and SetupInterruption both use it, so that the done screen is written once:
- finish(self, config: HarnessConfig, performer: StepPerformer, started: float, problems: Sequence[Tuple[str, str]]) -> ExitCode returns CompletionScreen(console).show(...) with:
  - project=config.project.name;
  - project_root=roots.project;
  - written=performer.written;
  - seconds=clock() - started;
  - skipped=performer.skipped, plus (config.project_management.tool.value, StepPerformer.ADAPTER_UNAVAILABLE) when the tool is not ProjectManagementTool.NONE;
  - files=key_files(config);
  - commands=next_commands(config);
  - problems=list(problems).
- run() now calls finish for its healthy end and for its verification-problems end. Its behaviour is unchanged.
Names used:
- SetupResume from hscaffold.modules.setup.resumes.resume (T2.09): SetupResume(project_root, runner, config_given=False, console=None); resume() -> ResumeOutcome.
- ResumeOutcome from hscaffold.modules.setup.resumes.enums: DECLINED, NO_SETUP, RESUMED.
- SESetupResumeConfigChanged and SESetupResumeStateDamaged from hscaffold.modules.setup.resumes.exceptions: (cause: str, action: str).
- SetupStateFile from hscaffold.modules.setup.states.state_file: exists(project_root) -> bool.
- SESetupSequenceStepFailed from hscaffold.modules.setup.sequences.exceptions.
- SetupPlan from hscaffold.modules.setup.plans.plan: SetupPlan(packs, toolset).steps(config) -> List[SetupStep].
- StepPerformer from hscaffold.modules.setup.performers.performer: StepPerformer(config, roots, engine_version, tracker, packs, toolset); attributes written, skipped, diagnostic and verification; ADAPTER_UNAVAILABLE.
- SESetupVerificationProblems from hscaffold.modules.setup.verifications.exceptions.
- CompletionScreen from hscaffold.modules.setup.completions.completion_screen.
- SetupGeneration from hscaffold.modules.setup.generations.generation: key_files(config), next_commands(config), run().
- PackSet from hscaffold.modules.setup.pack_sets.pack_set.
- Toolset from hscaffold.modules.lifecycle.toolsets.toolset.
- ProgressTracker from hscaffold.terminal.progress.progress.
- TerminalConsole from hscaffold.terminal.consoles.console: header(command, title), line(kind, text).
- LineKind from hscaffold.terminal.themes.enums.
- PackageVersion from hscaffold.terminal.package_version.
- HarnessConfigFile from hscaffold.config.harness_config_file: load(path) -> HarnessConfig.
- SEHarnessFileError from hscaffold.config.exceptions.
- SEInvalidHarnessConfigException from hscaffold.models.config.harness_config.exceptions.
- ScopeRoots from hscaffold.models.lifecycle.roots.roots: project, home.
- ProjectManagementTool from hscaffold.models.config.project_management.enums.
- ExitCode from hscaffold.exceptions.enums: SUCCESS 0, FAILURE 1, USAGE 2, CANCELLED 130.

### <a id="k10"></a>K10: Build InitFlow: wizard, summary and confirmation, then generation

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K07](#k07), [K08](#k08), [K09](#k09) | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/init_flows/__init__.py`
- `src/hscaffold/modules/setup/init_flows/init_flow.py`

**Done when:** `uv run pytest tests/setup/init_flows -n 2`, `uv run pytest tests/setup -n 2` and `uv run pytest tests/conventions -n 2` pass, and `uv run ruff check src/hscaffold/modules/setup/init_flows` and `uv run mypy src/hscaffold/modules/setup` report nothing.

**Brief:**

Build InitFlow exactly as the interface below pins it, so that tests/setup/init_flows/ (K04) passes. It runs, in order, the pieces T2.05, T2.06 and T2.07 built, and builds none of them again:
- the wizard;
- the summary, with the edit loop back to one step;
- the confirmation that saves harness.yaml;
- the generation with its progress and its done screen.

Applies:
- [🔀 FL-F1-01](docs/specs/02-functional/f01-project-setup/flows/fl-f1-01-set-up-an-empty-project.md).
- [📝 UC-F1-01](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md) to [UC-F1-05](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-05-choose-the-modules.md).
- [📝 UC-F1-06](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md): flows 4a and 4b (exit 0), and Ctrl+C before the answer.
- [📝 UC-F1-07](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md).
- [📏 BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md).
- [📜 D10](docs/specs/06-decisions/product/d10-init-creates-the-harness-and-the-skeleton.md).
- [📜 D12](docs/specs/06-decisions/product/d12-wizard-and-configuration-file.md).
- [📌 REQ-T09-01](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md).
- Screens S-F1-01 to S-F1-05 (docs/specs/02-functional/f01-project-setup/screens/).
- [Repository layout](docs/specs/03-technical/repository-layout.md#rules-of-the-layout).

Rules (AGENT.md):
- The entry method is init, never run, as SetupWizard's is.
- match/case on SummaryStep and SummaryChoice.
- Catch KeyboardInterrupt only.
- Banners and Google docstrings.
- Lazy logging: INFO for what was done, DEBUG for each choice; never log an answer's value.
- Never pass a logger when building a class.
- Change no file of T2.05, T2.06 or T2.07: if one of their modules lacks what the interface uses, report it in blocked_by (TKT-19).
- Run `uv run ruff format` on your files only.

Interface (the tests and the code meet on it): Module hscaffold.modules.setup.init_flows.init_flow (new entity folder src/hscaffold/modules/setup/init_flows/, empty __init__.py): class InitFlow, the interactive `hscaffold init` of FL-F1-01 from end to end. It runs T2.05's wizard, then T2.06's summary and its confirmation with harness.yaml saved, then T2.07's generation with its progress and its done screen.
- ClassVars: COMMAND: str = "init"; CANCELLED_LINE: str = "Setup cancelled. Nothing was written."
- __init__(self, folder: Optional[Path] = None, version: str = "", home: Optional[Path] = None, registry: Optional[Registry] = None, console: Optional[TerminalConsole] = None, environment: Optional[Mapping[str, str]] = None, built_modules: Optional[Sequence[str]] = None, clock: Optional[Callable[[], float]] = None, logger: Optional[Logger] = None) -> None. Attributes:
  - folder ((folder if given else Path.cwd()).resolve());
  - version;
  - roots (ScopeRoots(project=self.folder, home=home if home else Path.home()));
  - registry (Registry() when None);
  - console (TerminalConsole() when None);
  - environment (os.environ when None);
  - built_modules (as given);
  - clock (time.monotonic when None);
  - wizard (SetupWizard(self.folder, version, registry, console, environment, built_modules));
  - configuration (WizardConfiguration());
  - preview (SetupPreview(PackSet(registry), Toolset(registry)));
  - confirmation (SummaryConfirmation(console));
  - logger.
  Nothing is built with a logger.
- step(self, choice: SummaryStep) -> WizardStep, with match/case:
  - PROJECT -> ProjectStep(console, folder);
  - LANGUAGES -> LanguageStep(console, registry, environment=environment);
  - GIT -> GitHostStep(console, registry);
  - PROJECT_MANAGEMENT -> ManagementToolStep(console, registry);
  - AI_TOOLS -> AiToolStep(console, registry);
  - MODULES -> ModuleStep(console, built_modules).
- confirm(self, answers: WizardAnswers) -> SummaryChoice. It repeats until the answer is YES or NO:
  - config = configuration.build(answers);
  - summary = preview.summary(config, folder);
  - choice, edited = confirmation.confirm(summary, config, preview.toolchains(config));
  - on SummaryChoice.EDIT, answers = self.step(edited).answer(answers), and the summary is shown again (UC-F1-06 flow 4a).
  It returns YES once harness.yaml is written, or NO, after which nothing is written.
- init(self) -> ExitCode:
  1. code = wizard.init(). When code is not ExitCode.SUCCESS, it is returned unchanged (CANCELLED 130 on Ctrl+C). The exceptions of the wizard (SESetupNoTerminalError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError...) pass unchanged.
  2. When folder does not exist, it creates it and its missing parents just before the confirmation, and records them. Then choice = confirm(wizard.answers). A KeyboardInterrupt before the answer is caught: it calls console.line(LineKind.INFORMATION, CANCELLED_LINE) and returns ExitCode.CANCELLED.
  3. Unless the choice is YES (so on NO, Ctrl+C or an exception), it removes the folders it created, deepest first, each only when empty, so that the disk is as it was (BR-F1-01).
  4. On NO it returns ExitCode.SUCCESS: the confirmation printed "Nothing was written." and the folder is as it was.
  5. On YES it returns SetupGeneration(roots, engine_version=version if version else None, packs=preview.packs, toolset=preview.toolset, console=console, clock=clock).run(). This shows the progress of S-F1-04, then the done screen of S-F1-05, and gives ExitCode.SUCCESS or ExitCode.FAILURE. A KeyboardInterrupt during the generation is caught: it calls console.line(LineKind.INFORMATION, SetupInterruption.STOPPED_LINE) and returns ExitCode.CANCELLED, with the running step left running for the resume.
  This one call shows, in this order, the welcome, the wizard steps, the summary, the progress and the done screen. Nothing is written before the summary is confirmed.
Names used:
- SetupWizard from hscaffold.modules.setup.wizards.wizard (T2.05): SetupWizard(folder, version, registry, console, environment, built_modules); init() -> ExitCode; answers: WizardAnswers.
- WizardStep from hscaffold.modules.setup.steps.step: answer(answers) -> WizardAnswers.
- The six steps: ProjectStep from hscaffold.modules.setup.projects.project_step; LanguageStep from hscaffold.modules.setup.languages.language_step; GitHostStep from hscaffold.modules.setup.git_hosts.git_host_step; ManagementToolStep from hscaffold.modules.setup.management_tools.management_tool_step; AiToolStep from hscaffold.modules.setup.ai_tools.ai_tool_step; ModuleStep from hscaffold.modules.setup.modules.module_step.
- WizardConfiguration from hscaffold.modules.setup.configurations.configuration: build(answers) -> HarnessConfig, raising SESetupConfigurationIncompleteError.
- SetupPreview from hscaffold.modules.setup.previews.preview: SetupPreview(packs, toolset); attributes packs and toolset; toolchains(config) -> Dict[str, List[str]]; summary(config, folder) -> SetupSummary.
- SummaryConfirmation from hscaffold.modules.setup.confirmations.confirmation (T2.06): SummaryConfirmation(console); confirm(summary, config, toolchains) -> Tuple[SummaryChoice, Optional[SummaryStep]].
- SummaryChoice (EDIT, NO, YES) and SummaryStep (AI_TOOLS, GIT, LANGUAGES, MODULES, PROJECT, PROJECT_MANAGEMENT) from hscaffold.models.setup.summaries.enums.
- SetupGeneration from hscaffold.modules.setup.generations.generation: run() -> ExitCode.
- SetupInterruption from hscaffold.modules.setup.interruptions.interruption: STOPPED_LINE.
- PackSet from hscaffold.modules.setup.pack_sets.pack_set.
- Toolset from hscaffold.modules.lifecycle.toolsets.toolset.
- Registry from hscaffold.registry.registry.
- TerminalConsole from hscaffold.terminal.consoles.console.
- LineKind from hscaffold.terminal.themes.enums.
- ScopeRoots from hscaffold.models.lifecycle.roots.roots.
- WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers.
- ExitCode from hscaffold.exceptions.enums: SUCCESS 0, FAILURE 1, USAGE 2, CANCELLED 130.

### <a id="k11"></a>K11: Wire SetupLaunch: the resume first, then InitFlow or the replay

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K05](#k05), [K06](#k06), [K09](#k09), [K10](#k10) | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/launches/launch.py`

**Done when:** `uv run pytest tests/setup/launches tests/setup/commands tests/commands -n 2`, `uv run pytest tests/e2e/inits tests/e2e/replays -n 2` (with only the tests whose tool is missing skipped) and `uv run pytest tests/conventions -n 2` pass, and `uv run ruff check src/hscaffold/modules/setup` and `uv run mypy src` report nothing.

**Brief:**

Change T2.08's SetupLaunch.launch exactly as the interface below pins it. Since T2.08, the init command calls launch.
- An interrupted setup is resumed first, through SetupInterruption.
- The wizard path then runs InitFlow, the whole interactive setup, instead of the bare SetupWizard.
- The --config path stays T2.08's replay.
The command class in src/hscaffold/commands/init/init.py is not changed: it holds no logic and calls this module (AGENT.md, the Harness-Scaffold section).

This task makes the end-to-end tests of tests/e2e/inits/ (K06) and the extended tests/setup/launches/test_launch.py (K05) pass, and keeps T2.08's tests passing: tests/setup/commands and tests/e2e/replays.

Applies:
- [🔀 FL-F1-01](docs/specs/02-functional/f01-project-setup/flows/fl-f1-01-set-up-an-empty-project.md).
- [📝 UC-F1-09](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md): the trigger, with or without --config.
- [📏 BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md).
- [📏 BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md).
- [📜 D10](docs/specs/06-decisions/product/d10-init-creates-the-harness-and-the-skeleton.md).
- [📜 D12](docs/specs/06-decisions/product/d12-wizard-and-configuration-file.md).
- [📌 REQ-T01-03](docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md).
- [Repository layout](docs/specs/03-technical/repository-layout.md#rules-of-the-layout).

Rules (AGENT.md):
- Lazy DEBUG logging of the path taken.
- Update the class and method docstrings: the resume, InitFlow, and exit code 130.
- Never pass a logger when building a class.
- If src/hscaffold/modules/setup/launches/launch.py does not exist on the branch (T2.08 not merged), stop and report it in blocked_by (TKT-19): do not create it, and do not change commands/.
- Run `uv run ruff format` on your file only.

Interface (the tests and the code meet on it): Module hscaffold.modules.setup.launches.launch (T2.08's file, changed here): class SetupLaunch, which the init command calls. Since T2.08, InitCommand calls SetupLaunch(folder, config, version).launch(); InitCommand is not changed.
- __init__ is unchanged: (self, folder: Optional[Path] = None, config_path: Optional[Path] = None, version: str = '', logger: Optional[Logger] = None) -> None. Attributes: folder (Path.cwd() when None), config_path, version and logger.
- launch(self) -> ExitCode:
  1. code = SetupInterruption(ScopeRoots(project=self.folder.resolve(), home=Path.home()), engine_version=self.version if self.version else None, config_given=self.config_path is not None).resume(). When code is not None it is returned. So an interrupted setup is resumed before the wizard asks anything and before the replay reads its file (UC-F1-09). With --config, or with no terminal, no question is asked.
  2. Otherwise, when config_path is None, it returns InitFlow(self.folder, self.version).init(): the welcome, the wizard steps, the summary and its confirmation with harness.yaml saved, the generation with its progress, and the done screen.
  3. Otherwise it returns SetupReplay(self.folder, self.config_path, engine_version=self.version if self.version else None).replay(), as T2.08 left it.
  It logs at DEBUG which path it took. The exceptions of the resume, the flow and the replay pass unchanged.
The command line it gives (tests/e2e/inits/ drive it under a pseudo-terminal):
- `hscaffold init [FOLDER]` in an empty folder shows, in this order:
  - the welcome and the machine check (S-F1-01);
  - "Step 1 of 5" to "Step 5 of 5" (S-F1-02);
  - the summary with "Write these files?" (S-F1-03);
  - the progress with the header "Generating &lt;project>" (S-F1-04);
  - then "Setup finished: &lt;project>" (S-F1-05).
  It exits with code 0, harness.yaml is saved, and .hscaffold/setup.json is gone at the end.
- Answering n (or Enter) to "Write these files?" prints "Nothing was written." and exits 0. The folder is exactly as it was: same entries, same bytes.
- Ctrl+C before the answer prints "Setup cancelled. Nothing was written." and exits 130, with the folder as it was.
- A run killed during the generation leaves .hscaffold/setup.json. When `hscaffold init` runs again:
  - it prints "Resuming a setup that stopped at step &lt;n>." and "already done, skipped" for the steps done, before any "Step 1 of 5" line;
  - it asks "Resume the setup?" in a terminal (with --config, no question);
  - it runs the steps left, removes .hscaffold/setup.json, shows "Setup finished" and exits 0.
  The files then equal those of an uninterrupted run: every file outside .git/, byte for byte.
- `hscaffold init` run again on a finished setup is refused (SESetupFolderAlreadySetUpError, exit 1) and changes no file (REQ-T01-03).
- The harness.yaml an init saved, copied into another empty folder and replayed there with `hscaffold init --config harness.yaml`, gives the same files: every file outside .git/, byte for byte.
Names used:
- SetupInterruption from hscaffold.modules.setup.interruptions.interruption: SetupInterruption(roots, engine_version=None, config_given=False, ...); resume() -> Optional[ExitCode]; STOPPED_LINE.
- InitFlow from hscaffold.modules.setup.init_flows.init_flow: InitFlow(folder, version); init() -> ExitCode.
- SetupReplay from hscaffold.modules.setup.replays.replay (T2.08): replay() -> ExitCode.
- ScopeRoots from hscaffold.models.lifecycle.roots.roots.
- ExitCode from hscaffold.exceptions.enums.

### <a id="k12"></a>K12: READMEs and graphs of src/hscaffold/modules/setup and tests/e2e

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K11](#k11) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/README.md`
- `src/hscaffold/modules/setup/.graphify/`
- `tests/e2e/README.md`
- `tests/e2e/.graphify/`
- `src/hscaffold/commands/README.md`
- `src/hscaffold/commands/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/modules/setup` and `python3 .claude/scripts/docs/readmes.py check --folder tests/e2e` print nothing.

**Brief:**

Update the README of src/hscaffold/modules/setup and the README of tests/e2e, with the shape of the root README given by the `readme` skill (.claude/skills/readme/): header, sections in order, prose on how it works, a Mermaid diagram, and a fresh graph drawn by `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Follow TKT-29 (docs/harness/rules/tkt-29.md).

src/hscaffold/modules/setup/README.md: add how `hscaffold init` now runs from start to finish. Cover:
- SetupLaunch, which resumes first, then runs InitFlow or the replay;
- SetupInterruption, over T2.09's SetupResume, ending with SetupGeneration.finish;
- InitFlow: the wizard, WizardConfiguration, SetupPreview and SummaryConfirmation with the edit loop, then SetupGeneration;
- the exit codes 0, 1, 2 and 130.
Draw the flowchart of [FL-F1-01](docs/specs/02-functional/f01-project-setup/flows/fl-f1-01-set-up-an-empty-project.md) with the resume branch of [UC-F1-09](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md). Link [BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), [BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md), [D10](docs/specs/06-decisions/product/d10-init-creates-the-harness-and-the-skeleton.md) and [D12](docs/specs/06-decisions/product/d12-wizard-and-configuration-file.md).

tests/e2e/README.md: add the suite tests/e2e/inits/. Say:
- that it runs the real console script under a pseudo-terminal (TerminalSession);
- which acceptance criterion each file covers;
- how to run it with `uv run pytest tests/e2e/inits -n 2`;
- what it skips when git or uv is missing.

The container folders' READMEs (src/hscaffold/modules/README.md, src/hscaffold/README.md) belong to no task: `ticket_tree.py integrate` redraws them. Write British English, with no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: WizardConfiguration turns the wizard answers into the HarnessConfig",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/configurations/test_configuration.py",
      "tests/setup/configurations/exceptions/test_setup_configuration_errors.py"
    ],
    "brief": "Write the tests of WizardConfiguration and its errors before the code, pinned on the interface below. No prerequisite delivers the step from the answers the wizard holds in memory (WizardAnswers, T2.05) to the HarnessConfig that the summary shows and harness.yaml saves (T2.06). This class is that step.\n\nApplies:\n- [UC-F1-06](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md): the summary is built from every answer.\n- [BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md): building writes nothing.\n- [D12](docs/specs/06-decisions/product/d12-wizard-and-configuration-file.md): the wizard and the file are equal paths to the same setup.\n- [UC-F1-02](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md) to [UC-F1-05](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-05-choose-the-modules.md): the answers of each step.\n\nCases:\n- Full answers give a config whose project, git, project_management, ai_tools (in order) and modules equal the answers.\n- Languages python (no toolchain) and typescript with toolchain npm give [(\"python\", None), (\"typescript\", \"npm\")] as (id, toolchain) pairs, in order.\n- modules None gives ModulesConfig().\n- Each of project, git and project_management left None raises SESetupConfigurationIncompleteError, whose cause names the missing key (\"project\", \"git\" or \"project-management\").\n- tmp_path is unchanged after build.\n- test_setup_configuration_errors.py checks each class's base, EXIT_CODE (ExitCode.FAILURE) and the sorted __all__ of the package.\n\nBuild WizardAnswers and the config models directly. One Test<Subject> class per file, test names as sentences, no __init__.py, no unittest.mock (AGENT.md, Tests).\n\nInterface (the tests and the code meet on it): Module hscaffold.modules.setup.configurations.configuration (new entity folder src/hscaffold/modules/setup/configurations/, empty __init__.py): class WizardConfiguration, which turns the answers the wizard holds in memory into the HarnessConfig that the summary shows and harness.yaml saves.\n- __init__(self, logger: Optional[Logger] = None) -> None. Attribute: logger.\n- build(self, answers: WizardAnswers) -> HarnessConfig:\n  1. When answers.project, answers.git or answers.project_management is None, it logs at ERROR and raises SESetupConfigurationIncompleteError. Its cause names each missing key, in WizardAnswers.INTERVIEW_KEYS spelling and order (\"project\", \"git\", \"project-management\"). Its action is \"Answer every step of the wizard, then confirm the summary.\"\n  2. Otherwise it returns a HarnessConfig with:\n     - project = answers.project;\n     - languages = one entry per LanguageChoice of answers.languages, in order, taken from choice.entry() (the id alone when toolchain is None, else the id and the toolchain), so that [(language.id, language.toolchain) for language in config.languages] lists the same pairs;\n     - git = answers.git;\n     - project_management = answers.project_management;\n     - ai_tools = list(answers.ai_tools), in order;\n     - modules = answers.modules, or ModulesConfig() when None.\n  3. An SEInvalidModelException raised by HarnessConfig's validation passes unchanged.\n  It reads and writes no file, asks nothing, and logs at DEBUG the number of languages and AI tools.\nPackage hscaffold.modules.setup.configurations.exceptions: grouped file exceptions/setup_configuration_errors.py, re-exported by its __init__ in a sorted __all__. First SESetupConfigurationError(SEError), with the constructor (cause: str, action: str) inherited from SEException and the inherited EXIT_CODE ExitCode.FAILURE. Then SESetupConfigurationIncompleteError(SESetupConfigurationError).\nNames used:\n- WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers (T2.05): project, languages: List[LanguageChoice], git, project_management, ai_tools, modules, from_interview, INTERVIEW_KEYS.\n- LanguageChoice from hscaffold.models.setup.language_choices.language_choice: id, toolchain, entry() -> Union[str, Dict[str, str]].\n- HarnessConfig from hscaffold.models.config.harness_config.harness_config, as T2.06 left it: languages is a list of the language model with id and toolchain: Optional[str].\n- ModulesConfig from hscaffold.models.config.modules.modules_config.\n- SEError and SEInvalidModelException from hscaffold.exceptions.\n- ExitCode from hscaffold.exceptions.enums.",
    "done_when": "`uv run pytest --collect-only -q tests/setup/configurations` loads; the only errors allowed are imports of `hscaffold.modules.setup.configurations` (not written yet), which the hand-off reports.",
    "interface": "Module hscaffold.modules.setup.configurations.configuration (new entity folder src/hscaffold/modules/setup/configurations/, empty __init__.py): class WizardConfiguration, which turns the answers the wizard holds in memory into the HarnessConfig that the summary shows and harness.yaml saves.\n- __init__(self, logger: Optional[Logger] = None) -> None. Attribute: logger.\n- build(self, answers: WizardAnswers) -> HarnessConfig:\n  1. When answers.project, answers.git or answers.project_management is None, it logs at ERROR and raises SESetupConfigurationIncompleteError. Its cause names each missing key, in WizardAnswers.INTERVIEW_KEYS spelling and order (\"project\", \"git\", \"project-management\"). Its action is \"Answer every step of the wizard, then confirm the summary.\"\n  2. Otherwise it returns a HarnessConfig with:\n     - project = answers.project;\n     - languages = one entry per LanguageChoice of answers.languages, in order, taken from choice.entry() (the id alone when toolchain is None, else the id and the toolchain), so that [(language.id, language.toolchain) for language in config.languages] lists the same pairs;\n     - git = answers.git;\n     - project_management = answers.project_management;\n     - ai_tools = list(answers.ai_tools), in order;\n     - modules = answers.modules, or ModulesConfig() when None.\n  3. An SEInvalidModelException raised by HarnessConfig's validation passes unchanged.\n  It reads and writes no file, asks nothing, and logs at DEBUG the number of languages and AI tools.\nPackage hscaffold.modules.setup.configurations.exceptions: grouped file exceptions/setup_configuration_errors.py, re-exported by its __init__ in a sorted __all__. First SESetupConfigurationError(SEError), with the constructor (cause: str, action: str) inherited from SEException and the inherited EXIT_CODE ExitCode.FAILURE. Then SESetupConfigurationIncompleteError(SESetupConfigurationError).\nNames used:\n- WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers (T2.05): project, languages: List[LanguageChoice], git, project_management, ai_tools, modules, from_interview, INTERVIEW_KEYS.\n- LanguageChoice from hscaffold.models.setup.language_choices.language_choice: id, toolchain, entry() -> Union[str, Dict[str, str]].\n- HarnessConfig from hscaffold.models.config.harness_config.harness_config, as T2.06 left it: languages is a list of the language model with id and toolchain: Optional[str].\n- ModulesConfig from hscaffold.models.config.modules.modules_config.\n- SEError and SEInvalidModelException from hscaffold.exceptions.\n- ExitCode from hscaffold.exceptions.enums.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: SetupPreview builds the S-F1-03 summary from the packs and the AI tool adapters",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/previews/test_preview.py"
    ],
    "brief": "Write the tests of SetupPreview before the code, pinned on the interface below. It builds the summary of what an interactive init will write. The answers become the config; the chosen packs give their skeleton files and the chosen AI tool adapters give theirs. T2.06's SummaryBuilder puts them in groups, in order, with harness.yaml last.\n\nApplies:\n- [UC-F1-06](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md): main flow step 1.\n- [S-F1-03](docs/specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md).\n- [BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md).\n- [UC-F1-07](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md): what will be written.\n- [REQ-T09-01](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md).\n\nCases, with the real Registry (the Python and TypeScript packs and the first-party AI adapters):\n- With languages python and claude-code at project scope, the groups are the python skeleton group (kind skeleton, step languages), then the claude-code group (kind ai-tool, step ai-tools). The summary's last group is harness.yaml.\n- file_count equals the sum of the group paths.\n- toolchains maps each chosen pack id to its declared toolchains, the default first.\n- No language and no AI tool give only the harness group.\n- tmp_path (the folder) is unchanged after summary().\n\nBuild the HarnessConfig directly. One TestSetupPreview class, test names as sentences, no unittest.mock.\n\nInterface (the tests and the code meet on it): Module hscaffold.modules.setup.previews.preview (new entity folder src/hscaffold/modules/setup/previews/, empty __init__.py): class SetupPreview, the S-F1-03 summary of what an interactive init will write. It is built from the packs and the AI tool adapters before anything is written.\n- __init__(self, packs: Optional[PackSet] = None, toolset: Optional[Toolset] = None, builder: Optional[SummaryBuilder] = None, logger: Optional[Logger] = None) -> None. Attributes: packs (PackSet() when None), toolset (Toolset() when None), builder (SummaryBuilder() when None) and logger. Nothing is built with a logger.\n- toolchains(self, config: HarnessConfig) -> Dict[str, List[str]]: builder.toolchains(packs.packs(config)). It maps each chosen pack id to its declared toolchains, the default first.\n- groups(self, config: HarnessConfig) -> List[SummaryFileGroup]:\n  - first, for each pack of packs.packs(config) in order, builder.pack_group(pack, config, packs.folders(config, pack));\n  - then, for each tool of config.ai_tools in order, builder.ai_tool_group(adapter, tool, config), where adapter is the adapter of toolset.adapters(config, tool.scope, None) whose ID equals tool.id.value;\n  - a tool with no such adapter gives no group, and a WARNING log names the tool id.\n- summary(self, config: HarnessConfig, folder: Path) -> SetupSummary: builder.build(config, folder, groups(config)). The harness group (harness.yaml) comes last, and the builder computes the clashes.\nIt reads only the packs and the adapters: it writes nothing in folder and asks nothing. It logs at DEBUG the number of groups and files.\nNames used:\n- PackSet from hscaffold.modules.setup.pack_sets.pack_set (T2.07): PackSet(registry=None); packs(config) -> List[LanguagePack]; folders(config, pack) -> List[str].\n- Toolset from hscaffold.modules.lifecycle.toolsets.toolset: Toolset(registry=None); adapters(config: HarnessConfig, scope: AiToolScope, chosen: Optional[AiToolScope]) -> List[AiToolAdapter].\n- AiToolAdapter from hscaffold.adapters.ai.ai_tool: ID: ClassVar[str].\n- SummaryBuilder from hscaffold.modules.setup.summaries.summary_builder (T2.06): toolchains(packs) -> Dict[str, List[str]]; pack_group(pack, config, folders) -> SummaryFileGroup; ai_tool_group(adapter, tool, config) -> SummaryFileGroup; build(config, folder, groups, skipped=(), warnings=()) -> SetupSummary.\n- SummaryFileGroup from hscaffold.models.setup.summaries.file_groups.summary_file_group: kind, source, step, paths.\n- SetupSummary from hscaffold.models.setup.summaries.summary: folder, answers, groups, clashes, file_count, folders, is_clashing.\n- SummaryGroupKind and SummaryStep from hscaffold.models.setup.summaries.enums.\n- HarnessConfig from hscaffold.models.config.harness_config.harness_config: ai_tools: List[AiToolConfig], each with id: AiToolId and scope: AiToolScope.",
    "done_when": "`uv run pytest --collect-only -q tests/setup/previews/test_preview.py` loads; the only error allowed is the import of `hscaffold.modules.setup.previews.preview` (not written yet), which the hand-off reports.",
    "interface": "Module hscaffold.modules.setup.previews.preview (new entity folder src/hscaffold/modules/setup/previews/, empty __init__.py): class SetupPreview, the S-F1-03 summary of what an interactive init will write. It is built from the packs and the AI tool adapters before anything is written.\n- __init__(self, packs: Optional[PackSet] = None, toolset: Optional[Toolset] = None, builder: Optional[SummaryBuilder] = None, logger: Optional[Logger] = None) -> None. Attributes: packs (PackSet() when None), toolset (Toolset() when None), builder (SummaryBuilder() when None) and logger. Nothing is built with a logger.\n- toolchains(self, config: HarnessConfig) -> Dict[str, List[str]]: builder.toolchains(packs.packs(config)). It maps each chosen pack id to its declared toolchains, the default first.\n- groups(self, config: HarnessConfig) -> List[SummaryFileGroup]:\n  - first, for each pack of packs.packs(config) in order, builder.pack_group(pack, config, packs.folders(config, pack));\n  - then, for each tool of config.ai_tools in order, builder.ai_tool_group(adapter, tool, config), where adapter is the adapter of toolset.adapters(config, tool.scope, None) whose ID equals tool.id.value;\n  - a tool with no such adapter gives no group, and a WARNING log names the tool id.\n- summary(self, config: HarnessConfig, folder: Path) -> SetupSummary: builder.build(config, folder, groups(config)). The harness group (harness.yaml) comes last, and the builder computes the clashes.\nIt reads only the packs and the adapters: it writes nothing in folder and asks nothing. It logs at DEBUG the number of groups and files.\nNames used:\n- PackSet from hscaffold.modules.setup.pack_sets.pack_set (T2.07): PackSet(registry=None); packs(config) -> List[LanguagePack]; folders(config, pack) -> List[str].\n- Toolset from hscaffold.modules.lifecycle.toolsets.toolset: Toolset(registry=None); adapters(config: HarnessConfig, scope: AiToolScope, chosen: Optional[AiToolScope]) -> List[AiToolAdapter].\n- AiToolAdapter from hscaffold.adapters.ai.ai_tool: ID: ClassVar[str].\n- SummaryBuilder from hscaffold.modules.setup.summaries.summary_builder (T2.06): toolchains(packs) -> Dict[str, List[str]]; pack_group(pack, config, folders) -> SummaryFileGroup; ai_tool_group(adapter, tool, config) -> SummaryFileGroup; build(config, folder, groups, skipped=(), warnings=()) -> SetupSummary.\n- SummaryFileGroup from hscaffold.models.setup.summaries.file_groups.summary_file_group: kind, source, step, paths.\n- SetupSummary from hscaffold.models.setup.summaries.summary: folder, answers, groups, clashes, file_count, folders, is_clashing.\n- SummaryGroupKind and SummaryStep from hscaffold.models.setup.summaries.enums.\n- HarnessConfig from hscaffold.models.config.harness_config.harness_config: ai_tools: List[AiToolConfig], each with id: AiToolId and scope: AiToolScope.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: SetupInterruption resumes an interrupted setup, and SetupGeneration.finish",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/interruptions/conftest.py",
      "tests/setup/interruptions/test_interruption.py",
      "tests/setup/interruptions/stand_in_runner.py",
      "tests/setup/generations/test_generation.py"
    ],
    "brief": "Write the tests of SetupInterruption before the code, and add one test of the new SetupGeneration.finish to T2.07's TestSetupGeneration class in tests/setup/generations/test_generation.py. Keep that file's existing tests unchanged. All of it is pinned on the interface below.\n\nApplies:\n- [UC-F1-09](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md): the main flow, flows 4a and 2a, error flow 2 and acceptance criteria 1, 3, 4 and 5.\n- [BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md).\n- [S-F1-04](docs/specs/02-functional/f01-project-setup/screens/s-f1-04-generation-progress.md): the Resume state and Ctrl+C with exit code 130.\n- [S-F1-05](docs/specs/02-functional/f01-project-setup/screens/s-f1-05-done-and-next-steps.md).\n- [Reliability and repeatability](docs/specs/05-non-functional/reliability-and-repeatability.md#measure): NFR-REL-04.\n\nHow to test:\n- Build the console with the real TerminalConsole over tests.lifecycle.tty.TtyProbe(answers, interactive), imported by its full path, and read probe.output.\n- conftest.py builds an interrupted setup in tmp_path:\n  - harness.yaml written with HarnessConfigFile().write, from a small config: no language, git host plain, project-management none, claude-code at project scope. It needs no uv or pnpm.\n  - The state saved by SetupSequence(root, StandInRunner()).begin(SetupPlan(PackSet(), Toolset()).steps(config), \"0.1.0\").\n  - The first step recorded done with SetupStateFile().save(state.with_step(...), root), or a run stopped after step 1.\n  - stand_in_runner.py holds StandInRunner(SetupStepRunner), a real subclass: no unittest.mock.\n- Skip a test when git is missing.\n\nCases:\n- pending() is False on an empty folder, and resume() returns None with nothing printed or written.\n- An interrupted setup with \"y\" resumes. Expect \"Resuming a setup that stopped at step\" and \"already done, skipped\", ExitCode.SUCCESS, \"Setup finished\", and .hscaffold/setup.json removed.\n- config_given=True, or a console that is not interactive, resumes with no question read.\n- \"n\" returns ExitCode.SUCCESS and changes no file (compare bytes before and after).\n- A harness.yaml changed since the stop raises SESetupResumeConfigChanged with no file changed. So does a harness.yaml removed since the stop.\n- A damaged setup.json raises SESetupResumeStateDamaged.\n- finish() shows the done screen and returns its exit code.\n\nInterface (the tests and the code meet on it): Module hscaffold.modules.setup.interruptions.interruption (new entity folder src/hscaffold/modules/setup/interruptions/, empty __init__.py): class SetupInterruption. It finds an interrupted setup in the folder and resumes it through T2.09's SetupResume, before the wizard asks anything and before a replay.\n- ClassVars:\n  - COMMAND: str = \"init\";\n  - CONFIG_FILE: str = \"harness.yaml\";\n  - CONFIG_ACTION: str = \"Restore harness.yaml, or remove .hscaffold/setup.json to start the setup over.\";\n  - STOPPED_LINE: str = \"Stopped: finished steps are kept and `hscaffold init` resumes.\"\n- __init__(self, roots: ScopeRoots, engine_version: Optional[str] = None, config_given: bool = False, packs: Optional[PackSet] = None, toolset: Optional[Toolset] = None, console: Optional[TerminalConsole] = None, clock: Optional[Callable[[], float]] = None, logger: Optional[Logger] = None) -> None. Attributes:\n  - roots;\n  - engine_version (PackageVersion().read() when None);\n  - config_given;\n  - packs (PackSet() when None);\n  - toolset (Toolset() when None);\n  - console (TerminalConsole() when None);\n  - clock (time.monotonic when None);\n  - state_file (SetupStateFile());\n  - config_file (HarnessConfigFile());\n  - logger.\n  Nothing is built with a logger.\n- pending(self) -> bool: state_file.exists(roots.project).\n- resume(self) -> Optional[ExitCode]:\n  1. When pending() is False, it returns None at once. It prints nothing, asks nothing and writes nothing: a new setup goes on to the wizard or the replay, and their folder check refuses a finished one.\n  2. config = config_file.load(roots.project / CONFIG_FILE). An SEHarnessFileError (hscaffold.config.exceptions) or an SEInvalidHarnessConfigException is logged at ERROR. It is raised again from the error as SESetupResumeConfigChanged(f\"Cannot resume: {path} is missing or no longer valid.\", CONFIG_ACTION), before anything is printed or written.\n  3. It prepares the run:\n     - steps = SetupPlan(packs, toolset).steps(config);\n     - console.header(COMMAND, f\"Generating {config.project.name}\");\n     - tracker = ProgressTracker(console, len(steps), clock);\n     - performer = StepPerformer(config, roots, engine_version, tracker, packs, toolset);\n     - started = clock();\n     - generation = SetupGeneration(roots, engine_version=engine_version, packs=packs, toolset=toolset, console=console, clock=clock).\n  4. outcome = SetupResume(roots.project, performer, config_given, console).resume(), then match outcome:\n     - ResumeOutcome.DECLINED: it returns ExitCode.SUCCESS, with no file changed (UC-F1-09 flow 4a).\n     - ResumeOutcome.NO_SETUP: it returns None.\n     - ResumeOutcome.RESUMED: it returns generation.finish(config, performer, started, problems). problems is performer.verification.problems(performer.diagnostic), or [] when performer.diagnostic is None. The result is the done screen of S-F1-05, with ExitCode.SUCCESS when healthy.\n  5. An SESetupSequenceStepFailed whose __cause__ is an SESetupVerificationProblems is caught. It returns generation.finish(config, performer, started, problems), which gives ExitCode.FAILURE, and the files and the setup state stay. Any other SESetupSequenceStepFailed is logged at ERROR and raised again (exit code 1, with its cause shown).\n  6. A KeyboardInterrupt while the steps run is caught. It calls console.line(LineKind.INFORMATION, STOPPED_LINE) and returns ExitCode.CANCELLED (130). The running step stays running in .hscaffold/setup.json for the next run.\n  SESetupResumeStateDamaged and SESetupResumeConfigChanged of SetupResume pass unchanged, raised before any file is written.\nSetupGeneration (T2.07, hscaffold.modules.setup.generations.generation) gains one public sync method. run() and SetupInterruption both use it, so that the done screen is written once:\n- finish(self, config: HarnessConfig, performer: StepPerformer, started: float, problems: Sequence[Tuple[str, str]]) -> ExitCode returns CompletionScreen(console).show(...) with:\n  - project=config.project.name;\n  - project_root=roots.project;\n  - written=performer.written;\n  - seconds=clock() - started;\n  - skipped=performer.skipped, plus (config.project_management.tool.value, StepPerformer.ADAPTER_UNAVAILABLE) when the tool is not ProjectManagementTool.NONE;\n  - files=key_files(config);\n  - commands=next_commands(config);\n  - problems=list(problems).\n- run() now calls finish for its healthy end and for its verification-problems end. Its behaviour is unchanged.\nNames used:\n- SetupResume from hscaffold.modules.setup.resumes.resume (T2.09): SetupResume(project_root, runner, config_given=False, console=None); resume() -> ResumeOutcome.\n- ResumeOutcome from hscaffold.modules.setup.resumes.enums: DECLINED, NO_SETUP, RESUMED.\n- SESetupResumeConfigChanged and SESetupResumeStateDamaged from hscaffold.modules.setup.resumes.exceptions: (cause: str, action: str).\n- SetupStateFile from hscaffold.modules.setup.states.state_file: exists(project_root) -> bool.\n- SESetupSequenceStepFailed from hscaffold.modules.setup.sequences.exceptions.\n- SetupPlan from hscaffold.modules.setup.plans.plan: SetupPlan(packs, toolset).steps(config) -> List[SetupStep].\n- StepPerformer from hscaffold.modules.setup.performers.performer: StepPerformer(config, roots, engine_version, tracker, packs, toolset); attributes written, skipped, diagnostic and verification; ADAPTER_UNAVAILABLE.\n- SESetupVerificationProblems from hscaffold.modules.setup.verifications.exceptions.\n- CompletionScreen from hscaffold.modules.setup.completions.completion_screen.\n- SetupGeneration from hscaffold.modules.setup.generations.generation: key_files(config), next_commands(config), run().\n- PackSet from hscaffold.modules.setup.pack_sets.pack_set.\n- Toolset from hscaffold.modules.lifecycle.toolsets.toolset.\n- ProgressTracker from hscaffold.terminal.progress.progress.\n- TerminalConsole from hscaffold.terminal.consoles.console: header(command, title), line(kind, text).\n- LineKind from hscaffold.terminal.themes.enums.\n- PackageVersion from hscaffold.terminal.package_version.\n- HarnessConfigFile from hscaffold.config.harness_config_file: load(path) -> HarnessConfig.\n- SEHarnessFileError from hscaffold.config.exceptions.\n- SEInvalidHarnessConfigException from hscaffold.models.config.harness_config.exceptions.\n- ScopeRoots from hscaffold.models.lifecycle.roots.roots: project, home.\n- ProjectManagementTool from hscaffold.models.config.project_management.enums.\n- ExitCode from hscaffold.exceptions.enums: SUCCESS 0, FAILURE 1, USAGE 2, CANCELLED 130.",
    "done_when": "`uv run pytest --collect-only -q tests/setup/interruptions tests/setup/generations` loads; the only errors allowed are imports of `hscaffold.modules.setup.interruptions` and of the modules of T2.07 and T2.09 if not merged yet, which the hand-off reports.",
    "interface": "Module hscaffold.modules.setup.interruptions.interruption (new entity folder src/hscaffold/modules/setup/interruptions/, empty __init__.py): class SetupInterruption. It finds an interrupted setup in the folder and resumes it through T2.09's SetupResume, before the wizard asks anything and before a replay.\n- ClassVars:\n  - COMMAND: str = \"init\";\n  - CONFIG_FILE: str = \"harness.yaml\";\n  - CONFIG_ACTION: str = \"Restore harness.yaml, or remove .hscaffold/setup.json to start the setup over.\";\n  - STOPPED_LINE: str = \"Stopped: finished steps are kept and `hscaffold init` resumes.\"\n- __init__(self, roots: ScopeRoots, engine_version: Optional[str] = None, config_given: bool = False, packs: Optional[PackSet] = None, toolset: Optional[Toolset] = None, console: Optional[TerminalConsole] = None, clock: Optional[Callable[[], float]] = None, logger: Optional[Logger] = None) -> None. Attributes:\n  - roots;\n  - engine_version (PackageVersion().read() when None);\n  - config_given;\n  - packs (PackSet() when None);\n  - toolset (Toolset() when None);\n  - console (TerminalConsole() when None);\n  - clock (time.monotonic when None);\n  - state_file (SetupStateFile());\n  - config_file (HarnessConfigFile());\n  - logger.\n  Nothing is built with a logger.\n- pending(self) -> bool: state_file.exists(roots.project).\n- resume(self) -> Optional[ExitCode]:\n  1. When pending() is False, it returns None at once. It prints nothing, asks nothing and writes nothing: a new setup goes on to the wizard or the replay, and their folder check refuses a finished one.\n  2. config = config_file.load(roots.project / CONFIG_FILE). An SEHarnessFileError (hscaffold.config.exceptions) or an SEInvalidHarnessConfigException is logged at ERROR. It is raised again from the error as SESetupResumeConfigChanged(f\"Cannot resume: {path} is missing or no longer valid.\", CONFIG_ACTION), before anything is printed or written.\n  3. It prepares the run:\n     - steps = SetupPlan(packs, toolset).steps(config);\n     - console.header(COMMAND, f\"Generating {config.project.name}\");\n     - tracker = ProgressTracker(console, len(steps), clock);\n     - performer = StepPerformer(config, roots, engine_version, tracker, packs, toolset);\n     - started = clock();\n     - generation = SetupGeneration(roots, engine_version=engine_version, packs=packs, toolset=toolset, console=console, clock=clock).\n  4. outcome = SetupResume(roots.project, performer, config_given, console).resume(), then match outcome:\n     - ResumeOutcome.DECLINED: it returns ExitCode.SUCCESS, with no file changed (UC-F1-09 flow 4a).\n     - ResumeOutcome.NO_SETUP: it returns None.\n     - ResumeOutcome.RESUMED: it returns generation.finish(config, performer, started, problems). problems is performer.verification.problems(performer.diagnostic), or [] when performer.diagnostic is None. The result is the done screen of S-F1-05, with ExitCode.SUCCESS when healthy.\n  5. An SESetupSequenceStepFailed whose __cause__ is an SESetupVerificationProblems is caught. It returns generation.finish(config, performer, started, problems), which gives ExitCode.FAILURE, and the files and the setup state stay. Any other SESetupSequenceStepFailed is logged at ERROR and raised again (exit code 1, with its cause shown).\n  6. A KeyboardInterrupt while the steps run is caught. It calls console.line(LineKind.INFORMATION, STOPPED_LINE) and returns ExitCode.CANCELLED (130). The running step stays running in .hscaffold/setup.json for the next run.\n  SESetupResumeStateDamaged and SESetupResumeConfigChanged of SetupResume pass unchanged, raised before any file is written.\nSetupGeneration (T2.07, hscaffold.modules.setup.generations.generation) gains one public sync method. run() and SetupInterruption both use it, so that the done screen is written once:\n- finish(self, config: HarnessConfig, performer: StepPerformer, started: float, problems: Sequence[Tuple[str, str]]) -> ExitCode returns CompletionScreen(console).show(...) with:\n  - project=config.project.name;\n  - project_root=roots.project;\n  - written=performer.written;\n  - seconds=clock() - started;\n  - skipped=performer.skipped, plus (config.project_management.tool.value, StepPerformer.ADAPTER_UNAVAILABLE) when the tool is not ProjectManagementTool.NONE;\n  - files=key_files(config);\n  - commands=next_commands(config);\n  - problems=list(problems).\n- run() now calls finish for its healthy end and for its verification-problems end. Its behaviour is unchanged.\nNames used:\n- SetupResume from hscaffold.modules.setup.resumes.resume (T2.09): SetupResume(project_root, runner, config_given=False, console=None); resume() -> ResumeOutcome.\n- ResumeOutcome from hscaffold.modules.setup.resumes.enums: DECLINED, NO_SETUP, RESUMED.\n- SESetupResumeConfigChanged and SESetupResumeStateDamaged from hscaffold.modules.setup.resumes.exceptions: (cause: str, action: str).\n- SetupStateFile from hscaffold.modules.setup.states.state_file: exists(project_root) -> bool.\n- SESetupSequenceStepFailed from hscaffold.modules.setup.sequences.exceptions.\n- SetupPlan from hscaffold.modules.setup.plans.plan: SetupPlan(packs, toolset).steps(config) -> List[SetupStep].\n- StepPerformer from hscaffold.modules.setup.performers.performer: StepPerformer(config, roots, engine_version, tracker, packs, toolset); attributes written, skipped, diagnostic and verification; ADAPTER_UNAVAILABLE.\n- SESetupVerificationProblems from hscaffold.modules.setup.verifications.exceptions.\n- CompletionScreen from hscaffold.modules.setup.completions.completion_screen.\n- SetupGeneration from hscaffold.modules.setup.generations.generation: key_files(config), next_commands(config), run().\n- PackSet from hscaffold.modules.setup.pack_sets.pack_set.\n- Toolset from hscaffold.modules.lifecycle.toolsets.toolset.\n- ProgressTracker from hscaffold.terminal.progress.progress.\n- TerminalConsole from hscaffold.terminal.consoles.console: header(command, title), line(kind, text).\n- LineKind from hscaffold.terminal.themes.enums.\n- PackageVersion from hscaffold.terminal.package_version.\n- HarnessConfigFile from hscaffold.config.harness_config_file: load(path) -> HarnessConfig.\n- SEHarnessFileError from hscaffold.config.exceptions.\n- SEInvalidHarnessConfigException from hscaffold.models.config.harness_config.exceptions.\n- ScopeRoots from hscaffold.models.lifecycle.roots.roots: project, home.\n- ProjectManagementTool from hscaffold.models.config.project_management.enums.\n- ExitCode from hscaffold.exceptions.enums: SUCCESS 0, FAILURE 1, USAGE 2, CANCELLED 130.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests: InitFlow runs the wizard, the summary and its confirmation, then the generation",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/init_flows/init_flow/conftest.py",
      "tests/setup/init_flows/init_flow/test_init_flow_setup.py",
      "tests/setup/init_flows/init_flow/test_init_flow_refusals.py",
      "tests/setup/init_flows/init_flow/test_init_flow_edits.py"
    ],
    "brief": "Write the in-process tests of InitFlow before the code, pinned on the interface below. The source file needs several test classes, so its tests go in the folder tests/setup/init_flows/init_flow/ (AGENT.md, Tests), with the shared fixtures in conftest.py.\n\nApplies:\n- [FL-F1-01](docs/specs/02-functional/f01-project-setup/flows/fl-f1-01-set-up-an-empty-project.md): the flowchart and its errors.\n- [UC-F1-01](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md).\n- [UC-F1-06](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md): flows 4a and 4b, Ctrl+C, and acceptance criterion 2.\n- [UC-F1-07](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md).\n- [BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md).\n- [D10](docs/specs/06-decisions/product/d10-init-creates-the-harness-and-the-skeleton.md).\n- [D12](docs/specs/06-decisions/product/d12-wizard-and-configuration-file.md).\n- Screens [S-F1-01](docs/specs/02-functional/f01-project-setup/screens/s-f1-01-welcome-and-machine-check.md), [S-F1-02](docs/specs/02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md), [S-F1-03](docs/specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md), [S-F1-04](docs/specs/02-functional/f01-project-setup/screens/s-f1-04-generation-progress.md) and [S-F1-05](docs/specs/02-functional/f01-project-setup/screens/s-f1-05-done-and-next-steps.md).\n\nHow to test:\n- Build InitFlow(folder=tmp_path / \"project\" or an empty tmp folder, version=\"0.1.0\", home=tmp_path / \"home\", console=TerminalConsole over tests.lifecycle.tty.TtyProbe(answers), built_modules=()) with the real Registry.\n- Script the answers as newline-separated lines in the order of T2.05's prompts (project name, description, languages, Git host and branches, project-management tool, AI tools and scope, modules), then the summary answer.\n- Prefer answers that need no uv or pnpm: no language (confirm \"Set up the harness without a skeleton?\"), Git host plain, project-management none, claude-code at project scope.\n- Skip when git is missing. No unittest.mock.\n\nCases:\n- test_init_flow_setup.py: \"y\" saves harness.yaml and generates. The output shows, in this order, the welcome, \"Step 1 of 5\", the summary (\"Write these files?\"), \"Generating\", then \"Setup finished\". The result is ExitCode.SUCCESS and .hscaffold/setup.json is gone. HarnessConfigFile().load(harness.yaml) holds the answers.\n- test_init_flow_refusals.py:\n  - \"n\" returns ExitCode.SUCCESS with \"Nothing was written.\" and the folder byte for byte as it was.\n  - A folder that did not exist does not exist after a no.\n  - A KeyboardInterrupt at the summary question (a stdin stand-in whose readline raises KeyboardInterrupt) returns ExitCode.CANCELLED with CANCELLED_LINE and nothing written.\n  - A wizard result other than SUCCESS is returned unchanged, and the wizard's SE exceptions pass (a folder holding a project gives SESetupFolderHoldsProjectError).\n- test_init_flow_edits.py:\n  - \"e\" then a step name asks that step again and shows the summary again before \"y\".\n  - step() returns the right WizardStep subclass for each SummaryStep, by parametrize.\n\nInterface (the tests and the code meet on it): Module hscaffold.modules.setup.init_flows.init_flow (new entity folder src/hscaffold/modules/setup/init_flows/, empty __init__.py): class InitFlow, the interactive `hscaffold init` of FL-F1-01 from end to end. It runs T2.05's wizard, then T2.06's summary and its confirmation with harness.yaml saved, then T2.07's generation with its progress and its done screen.\n- ClassVars: COMMAND: str = \"init\"; CANCELLED_LINE: str = \"Setup cancelled. Nothing was written.\"\n- __init__(self, folder: Optional[Path] = None, version: str = \"\", home: Optional[Path] = None, registry: Optional[Registry] = None, console: Optional[TerminalConsole] = None, environment: Optional[Mapping[str, str]] = None, built_modules: Optional[Sequence[str]] = None, clock: Optional[Callable[[], float]] = None, logger: Optional[Logger] = None) -> None. Attributes:\n  - folder ((folder if given else Path.cwd()).resolve());\n  - version;\n  - roots (ScopeRoots(project=self.folder, home=home if home else Path.home()));\n  - registry (Registry() when None);\n  - console (TerminalConsole() when None);\n  - environment (os.environ when None);\n  - built_modules (as given);\n  - clock (time.monotonic when None);\n  - wizard (SetupWizard(self.folder, version, registry, console, environment, built_modules));\n  - configuration (WizardConfiguration());\n  - preview (SetupPreview(PackSet(registry), Toolset(registry)));\n  - confirmation (SummaryConfirmation(console));\n  - logger.\n  Nothing is built with a logger.\n- step(self, choice: SummaryStep) -> WizardStep, with match/case:\n  - PROJECT -> ProjectStep(console, folder);\n  - LANGUAGES -> LanguageStep(console, registry, environment=environment);\n  - GIT -> GitHostStep(console, registry);\n  - PROJECT_MANAGEMENT -> ManagementToolStep(console, registry);\n  - AI_TOOLS -> AiToolStep(console, registry);\n  - MODULES -> ModuleStep(console, built_modules).\n- confirm(self, answers: WizardAnswers) -> SummaryChoice. It repeats until the answer is YES or NO:\n  - config = configuration.build(answers);\n  - summary = preview.summary(config, folder);\n  - choice, edited = confirmation.confirm(summary, config, preview.toolchains(config));\n  - on SummaryChoice.EDIT, answers = self.step(edited).answer(answers), and the summary is shown again (UC-F1-06 flow 4a).\n  It returns YES once harness.yaml is written, or NO, after which nothing is written.\n- init(self) -> ExitCode:\n  1. code = wizard.init(). When code is not ExitCode.SUCCESS, it is returned unchanged (CANCELLED 130 on Ctrl+C). The exceptions of the wizard (SESetupNoTerminalError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError...) pass unchanged.\n  2. When folder does not exist, it creates it and its missing parents just before the confirmation, and records them. Then choice = confirm(wizard.answers). A KeyboardInterrupt before the answer is caught: it calls console.line(LineKind.INFORMATION, CANCELLED_LINE) and returns ExitCode.CANCELLED.\n  3. Unless the choice is YES (so on NO, Ctrl+C or an exception), it removes the folders it created, deepest first, each only when empty, so that the disk is as it was (BR-F1-01).\n  4. On NO it returns ExitCode.SUCCESS: the confirmation printed \"Nothing was written.\" and the folder is as it was.\n  5. On YES it returns SetupGeneration(roots, engine_version=version if version else None, packs=preview.packs, toolset=preview.toolset, console=console, clock=clock).run(). This shows the progress of S-F1-04, then the done screen of S-F1-05, and gives ExitCode.SUCCESS or ExitCode.FAILURE. A KeyboardInterrupt during the generation is caught: it calls console.line(LineKind.INFORMATION, SetupInterruption.STOPPED_LINE) and returns ExitCode.CANCELLED, with the running step left running for the resume.\n  This one call shows, in this order, the welcome, the wizard steps, the summary, the progress and the done screen. Nothing is written before the summary is confirmed.\nNames used:\n- SetupWizard from hscaffold.modules.setup.wizards.wizard (T2.05): SetupWizard(folder, version, registry, console, environment, built_modules); init() -> ExitCode; answers: WizardAnswers.\n- WizardStep from hscaffold.modules.setup.steps.step: answer(answers) -> WizardAnswers.\n- The six steps: ProjectStep from hscaffold.modules.setup.projects.project_step; LanguageStep from hscaffold.modules.setup.languages.language_step; GitHostStep from hscaffold.modules.setup.git_hosts.git_host_step; ManagementToolStep from hscaffold.modules.setup.management_tools.management_tool_step; AiToolStep from hscaffold.modules.setup.ai_tools.ai_tool_step; ModuleStep from hscaffold.modules.setup.modules.module_step.\n- WizardConfiguration from hscaffold.modules.setup.configurations.configuration: build(answers) -> HarnessConfig, raising SESetupConfigurationIncompleteError.\n- SetupPreview from hscaffold.modules.setup.previews.preview: SetupPreview(packs, toolset); attributes packs and toolset; toolchains(config) -> Dict[str, List[str]]; summary(config, folder) -> SetupSummary.\n- SummaryConfirmation from hscaffold.modules.setup.confirmations.confirmation (T2.06): SummaryConfirmation(console); confirm(summary, config, toolchains) -> Tuple[SummaryChoice, Optional[SummaryStep]].\n- SummaryChoice (EDIT, NO, YES) and SummaryStep (AI_TOOLS, GIT, LANGUAGES, MODULES, PROJECT, PROJECT_MANAGEMENT) from hscaffold.models.setup.summaries.enums.\n- SetupGeneration from hscaffold.modules.setup.generations.generation: run() -> ExitCode.\n- SetupInterruption from hscaffold.modules.setup.interruptions.interruption: STOPPED_LINE.\n- PackSet from hscaffold.modules.setup.pack_sets.pack_set.\n- Toolset from hscaffold.modules.lifecycle.toolsets.toolset.\n- Registry from hscaffold.registry.registry.\n- TerminalConsole from hscaffold.terminal.consoles.console.\n- LineKind from hscaffold.terminal.themes.enums.\n- ScopeRoots from hscaffold.models.lifecycle.roots.roots.\n- WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers.\n- ExitCode from hscaffold.exceptions.enums: SUCCESS 0, FAILURE 1, USAGE 2, CANCELLED 130.",
    "done_when": "`uv run pytest --collect-only -q tests/setup/init_flows` loads; the only errors allowed are imports of `hscaffold.modules.setup.init_flows`, `hscaffold.modules.setup.configurations`, `hscaffold.modules.setup.previews`, `hscaffold.modules.setup.interruptions` and of prerequisite modules not merged yet, which the hand-off reports.",
    "interface": "Module hscaffold.modules.setup.init_flows.init_flow (new entity folder src/hscaffold/modules/setup/init_flows/, empty __init__.py): class InitFlow, the interactive `hscaffold init` of FL-F1-01 from end to end. It runs T2.05's wizard, then T2.06's summary and its confirmation with harness.yaml saved, then T2.07's generation with its progress and its done screen.\n- ClassVars: COMMAND: str = \"init\"; CANCELLED_LINE: str = \"Setup cancelled. Nothing was written.\"\n- __init__(self, folder: Optional[Path] = None, version: str = \"\", home: Optional[Path] = None, registry: Optional[Registry] = None, console: Optional[TerminalConsole] = None, environment: Optional[Mapping[str, str]] = None, built_modules: Optional[Sequence[str]] = None, clock: Optional[Callable[[], float]] = None, logger: Optional[Logger] = None) -> None. Attributes:\n  - folder ((folder if given else Path.cwd()).resolve());\n  - version;\n  - roots (ScopeRoots(project=self.folder, home=home if home else Path.home()));\n  - registry (Registry() when None);\n  - console (TerminalConsole() when None);\n  - environment (os.environ when None);\n  - built_modules (as given);\n  - clock (time.monotonic when None);\n  - wizard (SetupWizard(self.folder, version, registry, console, environment, built_modules));\n  - configuration (WizardConfiguration());\n  - preview (SetupPreview(PackSet(registry), Toolset(registry)));\n  - confirmation (SummaryConfirmation(console));\n  - logger.\n  Nothing is built with a logger.\n- step(self, choice: SummaryStep) -> WizardStep, with match/case:\n  - PROJECT -> ProjectStep(console, folder);\n  - LANGUAGES -> LanguageStep(console, registry, environment=environment);\n  - GIT -> GitHostStep(console, registry);\n  - PROJECT_MANAGEMENT -> ManagementToolStep(console, registry);\n  - AI_TOOLS -> AiToolStep(console, registry);\n  - MODULES -> ModuleStep(console, built_modules).\n- confirm(self, answers: WizardAnswers) -> SummaryChoice. It repeats until the answer is YES or NO:\n  - config = configuration.build(answers);\n  - summary = preview.summary(config, folder);\n  - choice, edited = confirmation.confirm(summary, config, preview.toolchains(config));\n  - on SummaryChoice.EDIT, answers = self.step(edited).answer(answers), and the summary is shown again (UC-F1-06 flow 4a).\n  It returns YES once harness.yaml is written, or NO, after which nothing is written.\n- init(self) -> ExitCode:\n  1. code = wizard.init(). When code is not ExitCode.SUCCESS, it is returned unchanged (CANCELLED 130 on Ctrl+C). The exceptions of the wizard (SESetupNoTerminalError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError...) pass unchanged.\n  2. When folder does not exist, it creates it and its missing parents just before the confirmation, and records them. Then choice = confirm(wizard.answers). A KeyboardInterrupt before the answer is caught: it calls console.line(LineKind.INFORMATION, CANCELLED_LINE) and returns ExitCode.CANCELLED.\n  3. Unless the choice is YES (so on NO, Ctrl+C or an exception), it removes the folders it created, deepest first, each only when empty, so that the disk is as it was (BR-F1-01).\n  4. On NO it returns ExitCode.SUCCESS: the confirmation printed \"Nothing was written.\" and the folder is as it was.\n  5. On YES it returns SetupGeneration(roots, engine_version=version if version else None, packs=preview.packs, toolset=preview.toolset, console=console, clock=clock).run(). This shows the progress of S-F1-04, then the done screen of S-F1-05, and gives ExitCode.SUCCESS or ExitCode.FAILURE. A KeyboardInterrupt during the generation is caught: it calls console.line(LineKind.INFORMATION, SetupInterruption.STOPPED_LINE) and returns ExitCode.CANCELLED, with the running step left running for the resume.\n  This one call shows, in this order, the welcome, the wizard steps, the summary, the progress and the done screen. Nothing is written before the summary is confirmed.\nNames used:\n- SetupWizard from hscaffold.modules.setup.wizards.wizard (T2.05): SetupWizard(folder, version, registry, console, environment, built_modules); init() -> ExitCode; answers: WizardAnswers.\n- WizardStep from hscaffold.modules.setup.steps.step: answer(answers) -> WizardAnswers.\n- The six steps: ProjectStep from hscaffold.modules.setup.projects.project_step; LanguageStep from hscaffold.modules.setup.languages.language_step; GitHostStep from hscaffold.modules.setup.git_hosts.git_host_step; ManagementToolStep from hscaffold.modules.setup.management_tools.management_tool_step; AiToolStep from hscaffold.modules.setup.ai_tools.ai_tool_step; ModuleStep from hscaffold.modules.setup.modules.module_step.\n- WizardConfiguration from hscaffold.modules.setup.configurations.configuration: build(answers) -> HarnessConfig, raising SESetupConfigurationIncompleteError.\n- SetupPreview from hscaffold.modules.setup.previews.preview: SetupPreview(packs, toolset); attributes packs and toolset; toolchains(config) -> Dict[str, List[str]]; summary(config, folder) -> SetupSummary.\n- SummaryConfirmation from hscaffold.modules.setup.confirmations.confirmation (T2.06): SummaryConfirmation(console); confirm(summary, config, toolchains) -> Tuple[SummaryChoice, Optional[SummaryStep]].\n- SummaryChoice (EDIT, NO, YES) and SummaryStep (AI_TOOLS, GIT, LANGUAGES, MODULES, PROJECT, PROJECT_MANAGEMENT) from hscaffold.models.setup.summaries.enums.\n- SetupGeneration from hscaffold.modules.setup.generations.generation: run() -> ExitCode.\n- SetupInterruption from hscaffold.modules.setup.interruptions.interruption: STOPPED_LINE.\n- PackSet from hscaffold.modules.setup.pack_sets.pack_set.\n- Toolset from hscaffold.modules.lifecycle.toolsets.toolset.\n- Registry from hscaffold.registry.registry.\n- TerminalConsole from hscaffold.terminal.consoles.console.\n- LineKind from hscaffold.terminal.themes.enums.\n- ScopeRoots from hscaffold.models.lifecycle.roots.roots.\n- WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers.\n- ExitCode from hscaffold.exceptions.enums: SUCCESS 0, FAILURE 1, USAGE 2, CANCELLED 130.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests: SetupLaunch resumes first, then runs InitFlow or the replay",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/launches/test_launch.py"
    ],
    "brief": "Extend T2.08's TestSetupLaunch class in tests/setup/launches/test_launch.py so that it pins the launch order below. Keep its existing tests: with no terminal and no --config the result is still SESetupNoTerminalError, and --config still replays.\n\nApplies:\n- [UC-F1-09](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md): the trigger, with or without --config, and acceptance criterion 5.\n- [UC-F1-01](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md).\n- [D12](docs/specs/06-decisions/product/d12-wizard-and-configuration-file.md).\n- [BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md).\n- [Repository layout](docs/specs/03-technical/repository-layout.md#rules-of-the-layout): modules/setup/ holds the resume and the wiring, and the command holds no logic.\n\nNew cases, in tmp_path:\n- A folder holding harness.yaml and an interrupted .hscaffold/setup.json, launched with config_path=folder / \"harness.yaml\" and no terminal, resumes with no question. Expect ExitCode.SUCCESS and setup.json removed. Build the state as SetupSequence.begin does, with a small config: no language, Git host plain, project-management none, claude-code at project scope.\n- The same folder with no --config and no terminal also resumes with no question (UC-F1-09 step 4). It does not raise SESetupNoTerminalError.\n- A damaged setup.json raises SESetupResumeStateDamaged before anything is written.\n- An empty folder with no terminal and no --config still raises SESetupNoTerminalError (InitFlow's wizard), with nothing written.\n\nSkip when git is missing. No unittest.mock.\n\nInterface (the tests and the code meet on it): Module hscaffold.modules.setup.launches.launch (T2.08's file, changed here): class SetupLaunch, which the init command calls. Since T2.08, InitCommand calls SetupLaunch(folder, config, version).launch(); InitCommand is not changed.\n- __init__ is unchanged: (self, folder: Optional[Path] = None, config_path: Optional[Path] = None, version: str = '', logger: Optional[Logger] = None) -> None. Attributes: folder (Path.cwd() when None), config_path, version and logger.\n- launch(self) -> ExitCode:\n  1. code = SetupInterruption(ScopeRoots(project=self.folder.resolve(), home=Path.home()), engine_version=self.version if self.version else None, config_given=self.config_path is not None).resume(). When code is not None it is returned. So an interrupted setup is resumed before the wizard asks anything and before the replay reads its file (UC-F1-09). With --config, or with no terminal, no question is asked.\n  2. Otherwise, when config_path is None, it returns InitFlow(self.folder, self.version).init(): the welcome, the wizard steps, the summary and its confirmation with harness.yaml saved, the generation with its progress, and the done screen.\n  3. Otherwise it returns SetupReplay(self.folder, self.config_path, engine_version=self.version if self.version else None).replay(), as T2.08 left it.\n  It logs at DEBUG which path it took. The exceptions of the resume, the flow and the replay pass unchanged.\nThe command line it gives (tests/e2e/inits/ drive it under a pseudo-terminal):\n- `hscaffold init [FOLDER]` in an empty folder shows, in this order:\n  - the welcome and the machine check (S-F1-01);\n  - \"Step 1 of 5\" to \"Step 5 of 5\" (S-F1-02);\n  - the summary with \"Write these files?\" (S-F1-03);\n  - the progress with the header \"Generating <project>\" (S-F1-04);\n  - then \"Setup finished: <project>\" (S-F1-05).\n  It exits with code 0, harness.yaml is saved, and .hscaffold/setup.json is gone at the end.\n- Answering n (or Enter) to \"Write these files?\" prints \"Nothing was written.\" and exits 0. The folder is exactly as it was: same entries, same bytes.\n- Ctrl+C before the answer prints \"Setup cancelled. Nothing was written.\" and exits 130, with the folder as it was.\n- A run killed during the generation leaves .hscaffold/setup.json. When `hscaffold init` runs again:\n  - it prints \"Resuming a setup that stopped at step <n>.\" and \"already done, skipped\" for the steps done, before any \"Step 1 of 5\" line;\n  - it asks \"Resume the setup?\" in a terminal (with --config, no question);\n  - it runs the steps left, removes .hscaffold/setup.json, shows \"Setup finished\" and exits 0.\n  The files then equal those of an uninterrupted run: every file outside .git/, byte for byte.\n- `hscaffold init` run again on a finished setup is refused (SESetupFolderAlreadySetUpError, exit 1) and changes no file (REQ-T01-03).\n- The harness.yaml an init saved, copied into another empty folder and replayed there with `hscaffold init --config harness.yaml`, gives the same files: every file outside .git/, byte for byte.\nNames used:\n- SetupInterruption from hscaffold.modules.setup.interruptions.interruption: SetupInterruption(roots, engine_version=None, config_given=False, ...); resume() -> Optional[ExitCode]; STOPPED_LINE.\n- InitFlow from hscaffold.modules.setup.init_flows.init_flow: InitFlow(folder, version); init() -> ExitCode.\n- SetupReplay from hscaffold.modules.setup.replays.replay (T2.08): replay() -> ExitCode.\n- ScopeRoots from hscaffold.models.lifecycle.roots.roots.\n- ExitCode from hscaffold.exceptions.enums.",
    "done_when": "`uv run pytest --collect-only -q tests/setup/launches/test_launch.py` loads; the only errors allowed are imports of `hscaffold.modules.setup.interruptions`, `hscaffold.modules.setup.init_flows` and of prerequisite modules not merged yet, which the hand-off reports.",
    "interface": "Module hscaffold.modules.setup.launches.launch (T2.08's file, changed here): class SetupLaunch, which the init command calls. Since T2.08, InitCommand calls SetupLaunch(folder, config, version).launch(); InitCommand is not changed.\n- __init__ is unchanged: (self, folder: Optional[Path] = None, config_path: Optional[Path] = None, version: str = '', logger: Optional[Logger] = None) -> None. Attributes: folder (Path.cwd() when None), config_path, version and logger.\n- launch(self) -> ExitCode:\n  1. code = SetupInterruption(ScopeRoots(project=self.folder.resolve(), home=Path.home()), engine_version=self.version if self.version else None, config_given=self.config_path is not None).resume(). When code is not None it is returned. So an interrupted setup is resumed before the wizard asks anything and before the replay reads its file (UC-F1-09). With --config, or with no terminal, no question is asked.\n  2. Otherwise, when config_path is None, it returns InitFlow(self.folder, self.version).init(): the welcome, the wizard steps, the summary and its confirmation with harness.yaml saved, the generation with its progress, and the done screen.\n  3. Otherwise it returns SetupReplay(self.folder, self.config_path, engine_version=self.version if self.version else None).replay(), as T2.08 left it.\n  It logs at DEBUG which path it took. The exceptions of the resume, the flow and the replay pass unchanged.\nThe command line it gives (tests/e2e/inits/ drive it under a pseudo-terminal):\n- `hscaffold init [FOLDER]` in an empty folder shows, in this order:\n  - the welcome and the machine check (S-F1-01);\n  - \"Step 1 of 5\" to \"Step 5 of 5\" (S-F1-02);\n  - the summary with \"Write these files?\" (S-F1-03);\n  - the progress with the header \"Generating <project>\" (S-F1-04);\n  - then \"Setup finished: <project>\" (S-F1-05).\n  It exits with code 0, harness.yaml is saved, and .hscaffold/setup.json is gone at the end.\n- Answering n (or Enter) to \"Write these files?\" prints \"Nothing was written.\" and exits 0. The folder is exactly as it was: same entries, same bytes.\n- Ctrl+C before the answer prints \"Setup cancelled. Nothing was written.\" and exits 130, with the folder as it was.\n- A run killed during the generation leaves .hscaffold/setup.json. When `hscaffold init` runs again:\n  - it prints \"Resuming a setup that stopped at step <n>.\" and \"already done, skipped\" for the steps done, before any \"Step 1 of 5\" line;\n  - it asks \"Resume the setup?\" in a terminal (with --config, no question);\n  - it runs the steps left, removes .hscaffold/setup.json, shows \"Setup finished\" and exits 0.\n  The files then equal those of an uninterrupted run: every file outside .git/, byte for byte.\n- `hscaffold init` run again on a finished setup is refused (SESetupFolderAlreadySetUpError, exit 1) and changes no file (REQ-T01-03).\n- The harness.yaml an init saved, copied into another empty folder and replayed there with `hscaffold init --config harness.yaml`, gives the same files: every file outside .git/, byte for byte.\nNames used:\n- SetupInterruption from hscaffold.modules.setup.interruptions.interruption: SetupInterruption(roots, engine_version=None, config_given=False, ...); resume() -> Optional[ExitCode]; STOPPED_LINE.\n- InitFlow from hscaffold.modules.setup.init_flows.init_flow: InitFlow(folder, version); init() -> ExitCode.\n- SetupReplay from hscaffold.modules.setup.replays.replay (T2.08): replay() -> ExitCode.\n- ScopeRoots from hscaffold.models.lifecycle.roots.roots.\n- ExitCode from hscaffold.exceptions.enums.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "End-to-end tests: a scripted hscaffold init under a pseudo-terminal",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/inits/terminal_session.py",
      "tests/e2e/inits/conftest.py",
      "tests/e2e/inits/test_init_setup.py",
      "tests/e2e/inits/test_init_refusals.py",
      "tests/e2e/inits/test_init_resume.py",
      "tests/e2e/inits/test_init_replay.py"
    ],
    "brief": "Write the end-to-end tests of the acceptance criteria of TICKET.md. They run the installed console script `hscaffold` (Path(sys.executable).parent / \"hscaffold\") as a child process under a real pseudo-terminal, built with the standard library only (os.openpty or pty, subprocess, select, signal). The wizard needs a terminal, so a pipe would get SESetupNoTerminalError.\n\nApplies:\n- [FL-F1-01](docs/specs/02-functional/f01-project-setup/flows/fl-f1-01-set-up-an-empty-project.md).\n- [UC-F1-01](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md) to [UC-F1-07](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md).\n- [UC-F1-09](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md).\n- [BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md).\n- [BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md).\n- [D10](docs/specs/06-decisions/product/d10-init-creates-the-harness-and-the-skeleton.md).\n- [D12](docs/specs/06-decisions/product/d12-wizard-and-configuration-file.md).\n- [REQ-T01-03](docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md).\n- [REQ-T09-01](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md).\n- [Reliability and repeatability](docs/specs/05-non-functional/reliability-and-repeatability.md#measure): NFR-REL-01, NFR-REL-03 and NFR-REL-04.\n- Screens S-F1-01 to S-F1-05 (docs/specs/02-functional/f01-project-setup/screens/).\n\nFiles:\n- terminal_session.py holds one class, TerminalSession. It starts the command in a cwd with an environment of NO_COLOR=1, COLUMNS=120, no CI and HOME in tmp_path. It offers:\n  - expect(text, timeout_s), which waits for text in the output and fails with the output so far;\n  - send(line);\n  - interrupt(), which writes \\x03;\n  - kill(), SIGKILL to the process group;\n  - wait(timeout_s) -> int;\n  - output (str).\n- conftest.py holds the fixtures and a helper that answers the wizard. It waits for each prompt of T2.05 by its text, never blind input: project name, description, languages (python), toolchain (default), Git host (plain or github) and branches, project-management (none), AI tools (claude-code at project scope), modules. It also compares two folders: every file outside .git/, path and bytes.\n- test_init_setup.py, criteria 1 and 5:\n  - the screens come in order: welcome, Step 1 of 5 ... Step 5 of 5, \"Write these files?\", \"Generating\", \"Setup finished\";\n  - exit 0;\n  - harness.yaml loads with HarnessConfigFile;\n  - .hscaffold/setup.json is gone;\n  - the generated project passed its packs' commands (healthy done screen).\n- test_init_refusals.py, criterion 2: answering n gives \"Nothing was written.\", exit 0 and the folder unchanged. Ctrl+C at the summary gives exit 130 with the folder unchanged.\n- test_init_resume.py, criterion 3:\n  - start init and confirm;\n  - poll .hscaffold/setup.json until a step after the first is recorded running (the verify step runs the pack commands and is slow), then kill();\n  - run init again: \"Resuming a setup that stopped at step\" comes before any \"Step 1 of 5\"; answer the resume question; exit 0; setup.json gone;\n  - the files equal those of an uninterrupted run in another folder;\n  - a third run on the finished folder exits 1 and changes no file.\n- test_init_replay.py, criterion 4: copy the saved harness.yaml into another empty folder and run `hscaffold init --config harness.yaml` there; the files are the same.\n\nSkip on non-Linux and when git or uv is missing, reusing the skip conditions of T2.07's tests/e2e/generations/helpers.py where they fit. One Test<Subject> class per test file, no unittest.mock, no third-party package (no pexpect: pyproject.toml is not this ticket's).\n\nInterface (the tests and the code meet on it): Module hscaffold.modules.setup.launches.launch (T2.08's file, changed here): class SetupLaunch, which the init command calls. Since T2.08, InitCommand calls SetupLaunch(folder, config, version).launch(); InitCommand is not changed.\n- __init__ is unchanged: (self, folder: Optional[Path] = None, config_path: Optional[Path] = None, version: str = '', logger: Optional[Logger] = None) -> None. Attributes: folder (Path.cwd() when None), config_path, version and logger.\n- launch(self) -> ExitCode:\n  1. code = SetupInterruption(ScopeRoots(project=self.folder.resolve(), home=Path.home()), engine_version=self.version if self.version else None, config_given=self.config_path is not None).resume(). When code is not None it is returned. So an interrupted setup is resumed before the wizard asks anything and before the replay reads its file (UC-F1-09). With --config, or with no terminal, no question is asked.\n  2. Otherwise, when config_path is None, it returns InitFlow(self.folder, self.version).init(): the welcome, the wizard steps, the summary and its confirmation with harness.yaml saved, the generation with its progress, and the done screen.\n  3. Otherwise it returns SetupReplay(self.folder, self.config_path, engine_version=self.version if self.version else None).replay(), as T2.08 left it.\n  It logs at DEBUG which path it took. The exceptions of the resume, the flow and the replay pass unchanged.\nThe command line it gives (tests/e2e/inits/ drive it under a pseudo-terminal):\n- `hscaffold init [FOLDER]` in an empty folder shows, in this order:\n  - the welcome and the machine check (S-F1-01);\n  - \"Step 1 of 5\" to \"Step 5 of 5\" (S-F1-02);\n  - the summary with \"Write these files?\" (S-F1-03);\n  - the progress with the header \"Generating <project>\" (S-F1-04);\n  - then \"Setup finished: <project>\" (S-F1-05).\n  It exits with code 0, harness.yaml is saved, and .hscaffold/setup.json is gone at the end.\n- Answering n (or Enter) to \"Write these files?\" prints \"Nothing was written.\" and exits 0. The folder is exactly as it was: same entries, same bytes.\n- Ctrl+C before the answer prints \"Setup cancelled. Nothing was written.\" and exits 130, with the folder as it was.\n- A run killed during the generation leaves .hscaffold/setup.json. When `hscaffold init` runs again:\n  - it prints \"Resuming a setup that stopped at step <n>.\" and \"already done, skipped\" for the steps done, before any \"Step 1 of 5\" line;\n  - it asks \"Resume the setup?\" in a terminal (with --config, no question);\n  - it runs the steps left, removes .hscaffold/setup.json, shows \"Setup finished\" and exits 0.\n  The files then equal those of an uninterrupted run: every file outside .git/, byte for byte.\n- `hscaffold init` run again on a finished setup is refused (SESetupFolderAlreadySetUpError, exit 1) and changes no file (REQ-T01-03).\n- The harness.yaml an init saved, copied into another empty folder and replayed there with `hscaffold init --config harness.yaml`, gives the same files: every file outside .git/, byte for byte.\nNames used:\n- SetupInterruption from hscaffold.modules.setup.interruptions.interruption: SetupInterruption(roots, engine_version=None, config_given=False, ...); resume() -> Optional[ExitCode]; STOPPED_LINE.\n- InitFlow from hscaffold.modules.setup.init_flows.init_flow: InitFlow(folder, version); init() -> ExitCode.\n- SetupReplay from hscaffold.modules.setup.replays.replay (T2.08): replay() -> ExitCode.\n- ScopeRoots from hscaffold.models.lifecycle.roots.roots.\n- ExitCode from hscaffold.exceptions.enums.",
    "done_when": "`uv run pytest --collect-only -q tests/e2e/inits` loads with no error (the tests run the console script, so they import no module that is not written yet).",
    "interface": "Module hscaffold.modules.setup.launches.launch (T2.08's file, changed here): class SetupLaunch, which the init command calls. Since T2.08, InitCommand calls SetupLaunch(folder, config, version).launch(); InitCommand is not changed.\n- __init__ is unchanged: (self, folder: Optional[Path] = None, config_path: Optional[Path] = None, version: str = '', logger: Optional[Logger] = None) -> None. Attributes: folder (Path.cwd() when None), config_path, version and logger.\n- launch(self) -> ExitCode:\n  1. code = SetupInterruption(ScopeRoots(project=self.folder.resolve(), home=Path.home()), engine_version=self.version if self.version else None, config_given=self.config_path is not None).resume(). When code is not None it is returned. So an interrupted setup is resumed before the wizard asks anything and before the replay reads its file (UC-F1-09). With --config, or with no terminal, no question is asked.\n  2. Otherwise, when config_path is None, it returns InitFlow(self.folder, self.version).init(): the welcome, the wizard steps, the summary and its confirmation with harness.yaml saved, the generation with its progress, and the done screen.\n  3. Otherwise it returns SetupReplay(self.folder, self.config_path, engine_version=self.version if self.version else None).replay(), as T2.08 left it.\n  It logs at DEBUG which path it took. The exceptions of the resume, the flow and the replay pass unchanged.\nThe command line it gives (tests/e2e/inits/ drive it under a pseudo-terminal):\n- `hscaffold init [FOLDER]` in an empty folder shows, in this order:\n  - the welcome and the machine check (S-F1-01);\n  - \"Step 1 of 5\" to \"Step 5 of 5\" (S-F1-02);\n  - the summary with \"Write these files?\" (S-F1-03);\n  - the progress with the header \"Generating <project>\" (S-F1-04);\n  - then \"Setup finished: <project>\" (S-F1-05).\n  It exits with code 0, harness.yaml is saved, and .hscaffold/setup.json is gone at the end.\n- Answering n (or Enter) to \"Write these files?\" prints \"Nothing was written.\" and exits 0. The folder is exactly as it was: same entries, same bytes.\n- Ctrl+C before the answer prints \"Setup cancelled. Nothing was written.\" and exits 130, with the folder as it was.\n- A run killed during the generation leaves .hscaffold/setup.json. When `hscaffold init` runs again:\n  - it prints \"Resuming a setup that stopped at step <n>.\" and \"already done, skipped\" for the steps done, before any \"Step 1 of 5\" line;\n  - it asks \"Resume the setup?\" in a terminal (with --config, no question);\n  - it runs the steps left, removes .hscaffold/setup.json, shows \"Setup finished\" and exits 0.\n  The files then equal those of an uninterrupted run: every file outside .git/, byte for byte.\n- `hscaffold init` run again on a finished setup is refused (SESetupFolderAlreadySetUpError, exit 1) and changes no file (REQ-T01-03).\n- The harness.yaml an init saved, copied into another empty folder and replayed there with `hscaffold init --config harness.yaml`, gives the same files: every file outside .git/, byte for byte.\nNames used:\n- SetupInterruption from hscaffold.modules.setup.interruptions.interruption: SetupInterruption(roots, engine_version=None, config_given=False, ...); resume() -> Optional[ExitCode]; STOPPED_LINE.\n- InitFlow from hscaffold.modules.setup.init_flows.init_flow: InitFlow(folder, version); init() -> ExitCode.\n- SetupReplay from hscaffold.modules.setup.replays.replay (T2.08): replay() -> ExitCode.\n- ScopeRoots from hscaffold.models.lifecycle.roots.roots.\n- ExitCode from hscaffold.exceptions.enums.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Build WizardConfiguration and its errors",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/modules/setup/configurations/__init__.py",
      "src/hscaffold/modules/setup/configurations/configuration.py",
      "src/hscaffold/modules/setup/configurations/exceptions/__init__.py",
      "src/hscaffold/modules/setup/configurations/exceptions/setup_configuration_errors.py"
    ],
    "brief": "Build WizardConfiguration and its grouped errors exactly as the interface below pins them, so that tests/setup/configurations/ (K01) passes. It turns T2.05's WizardAnswers into the HarnessConfig that T2.06's summary and confirmation take.\n\nApplies:\n- [UC-F1-06](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md).\n- [BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md).\n- [D12](docs/specs/06-decisions/product/d12-wizard-and-configuration-file.md).\n- [Repository layout](docs/specs/03-technical/repository-layout.md#rules-of-the-layout): modules/setup/ holds the wizard, the summary, the generation, the replay and the resume.\n\nRules (AGENT.md):\n- Entity folder with an empty __init__.py, and one class per file.\n- The exceptions grouped in exceptions/setup_configuration_errors.py, base first, re-exported in a sorted __all__.\n- Banners, Google docstrings with Args, Returns and Raises.\n- Logging: the logger stored by the class itself, lazy arguments, ERROR just before the raise, no value of an answer logged.\n- The exception-and-log-messages skill for the message.\n- Never pass a logger when building a class.\n- Run `uv run ruff format` on your files only.\n\nInterface (the tests and the code meet on it): Module hscaffold.modules.setup.configurations.configuration (new entity folder src/hscaffold/modules/setup/configurations/, empty __init__.py): class WizardConfiguration, which turns the answers the wizard holds in memory into the HarnessConfig that the summary shows and harness.yaml saves.\n- __init__(self, logger: Optional[Logger] = None) -> None. Attribute: logger.\n- build(self, answers: WizardAnswers) -> HarnessConfig:\n  1. When answers.project, answers.git or answers.project_management is None, it logs at ERROR and raises SESetupConfigurationIncompleteError. Its cause names each missing key, in WizardAnswers.INTERVIEW_KEYS spelling and order (\"project\", \"git\", \"project-management\"). Its action is \"Answer every step of the wizard, then confirm the summary.\"\n  2. Otherwise it returns a HarnessConfig with:\n     - project = answers.project;\n     - languages = one entry per LanguageChoice of answers.languages, in order, taken from choice.entry() (the id alone when toolchain is None, else the id and the toolchain), so that [(language.id, language.toolchain) for language in config.languages] lists the same pairs;\n     - git = answers.git;\n     - project_management = answers.project_management;\n     - ai_tools = list(answers.ai_tools), in order;\n     - modules = answers.modules, or ModulesConfig() when None.\n  3. An SEInvalidModelException raised by HarnessConfig's validation passes unchanged.\n  It reads and writes no file, asks nothing, and logs at DEBUG the number of languages and AI tools.\nPackage hscaffold.modules.setup.configurations.exceptions: grouped file exceptions/setup_configuration_errors.py, re-exported by its __init__ in a sorted __all__. First SESetupConfigurationError(SEError), with the constructor (cause: str, action: str) inherited from SEException and the inherited EXIT_CODE ExitCode.FAILURE. Then SESetupConfigurationIncompleteError(SESetupConfigurationError).\nNames used:\n- WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers (T2.05): project, languages: List[LanguageChoice], git, project_management, ai_tools, modules, from_interview, INTERVIEW_KEYS.\n- LanguageChoice from hscaffold.models.setup.language_choices.language_choice: id, toolchain, entry() -> Union[str, Dict[str, str]].\n- HarnessConfig from hscaffold.models.config.harness_config.harness_config, as T2.06 left it: languages is a list of the language model with id and toolchain: Optional[str].\n- ModulesConfig from hscaffold.models.config.modules.modules_config.\n- SEError and SEInvalidModelException from hscaffold.exceptions.\n- ExitCode from hscaffold.exceptions.enums.",
    "done_when": "`uv run pytest tests/setup/configurations -n 2` and `uv run pytest tests/conventions -n 2` pass, and `uv run ruff check src/hscaffold/modules/setup/configurations` and `uv run mypy src/hscaffold/modules/setup/configurations` report nothing.",
    "interface": "Module hscaffold.modules.setup.configurations.configuration (new entity folder src/hscaffold/modules/setup/configurations/, empty __init__.py): class WizardConfiguration, which turns the answers the wizard holds in memory into the HarnessConfig that the summary shows and harness.yaml saves.\n- __init__(self, logger: Optional[Logger] = None) -> None. Attribute: logger.\n- build(self, answers: WizardAnswers) -> HarnessConfig:\n  1. When answers.project, answers.git or answers.project_management is None, it logs at ERROR and raises SESetupConfigurationIncompleteError. Its cause names each missing key, in WizardAnswers.INTERVIEW_KEYS spelling and order (\"project\", \"git\", \"project-management\"). Its action is \"Answer every step of the wizard, then confirm the summary.\"\n  2. Otherwise it returns a HarnessConfig with:\n     - project = answers.project;\n     - languages = one entry per LanguageChoice of answers.languages, in order, taken from choice.entry() (the id alone when toolchain is None, else the id and the toolchain), so that [(language.id, language.toolchain) for language in config.languages] lists the same pairs;\n     - git = answers.git;\n     - project_management = answers.project_management;\n     - ai_tools = list(answers.ai_tools), in order;\n     - modules = answers.modules, or ModulesConfig() when None.\n  3. An SEInvalidModelException raised by HarnessConfig's validation passes unchanged.\n  It reads and writes no file, asks nothing, and logs at DEBUG the number of languages and AI tools.\nPackage hscaffold.modules.setup.configurations.exceptions: grouped file exceptions/setup_configuration_errors.py, re-exported by its __init__ in a sorted __all__. First SESetupConfigurationError(SEError), with the constructor (cause: str, action: str) inherited from SEException and the inherited EXIT_CODE ExitCode.FAILURE. Then SESetupConfigurationIncompleteError(SESetupConfigurationError).\nNames used:\n- WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers (T2.05): project, languages: List[LanguageChoice], git, project_management, ai_tools, modules, from_interview, INTERVIEW_KEYS.\n- LanguageChoice from hscaffold.models.setup.language_choices.language_choice: id, toolchain, entry() -> Union[str, Dict[str, str]].\n- HarnessConfig from hscaffold.models.config.harness_config.harness_config, as T2.06 left it: languages is a list of the language model with id and toolchain: Optional[str].\n- ModulesConfig from hscaffold.models.config.modules.modules_config.\n- SEError and SEInvalidModelException from hscaffold.exceptions.\n- ExitCode from hscaffold.exceptions.enums.",
    "wave": 2
  },
  {
    "id": "K08",
    "title": "Build SetupPreview, the summary of an interactive init",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/modules/setup/previews/__init__.py",
      "src/hscaffold/modules/setup/previews/preview.py"
    ],
    "brief": "Build SetupPreview exactly as the interface below pins it, so that tests/setup/previews/ (K02) passes. It gathers the groups of files the chosen packs and AI tool adapters will write, and builds the SetupSummary with T2.06's SummaryBuilder. T2.06's SummaryConfirmation then displays it and asks.\n\nApplies:\n- [UC-F1-06](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md): main flow step 1.\n- [S-F1-03](docs/specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md).\n- [BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md).\n- [UC-F1-07](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md).\n- [REQ-T09-01](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md).\n\nRules (AGENT.md):\n- Entity folder with an empty __init__.py.\n- The engine holds no pack or adapter name: everything comes from the registry through PackSet and Toolset.\n- Banners and Google docstrings.\n- Lazy logging, with a WARNING for a tool with no adapter.\n- Never pass a logger when building a class.\n- Run `uv run ruff format` on your files only.\n\nInterface (the tests and the code meet on it): Module hscaffold.modules.setup.previews.preview (new entity folder src/hscaffold/modules/setup/previews/, empty __init__.py): class SetupPreview, the S-F1-03 summary of what an interactive init will write. It is built from the packs and the AI tool adapters before anything is written.\n- __init__(self, packs: Optional[PackSet] = None, toolset: Optional[Toolset] = None, builder: Optional[SummaryBuilder] = None, logger: Optional[Logger] = None) -> None. Attributes: packs (PackSet() when None), toolset (Toolset() when None), builder (SummaryBuilder() when None) and logger. Nothing is built with a logger.\n- toolchains(self, config: HarnessConfig) -> Dict[str, List[str]]: builder.toolchains(packs.packs(config)). It maps each chosen pack id to its declared toolchains, the default first.\n- groups(self, config: HarnessConfig) -> List[SummaryFileGroup]:\n  - first, for each pack of packs.packs(config) in order, builder.pack_group(pack, config, packs.folders(config, pack));\n  - then, for each tool of config.ai_tools in order, builder.ai_tool_group(adapter, tool, config), where adapter is the adapter of toolset.adapters(config, tool.scope, None) whose ID equals tool.id.value;\n  - a tool with no such adapter gives no group, and a WARNING log names the tool id.\n- summary(self, config: HarnessConfig, folder: Path) -> SetupSummary: builder.build(config, folder, groups(config)). The harness group (harness.yaml) comes last, and the builder computes the clashes.\nIt reads only the packs and the adapters: it writes nothing in folder and asks nothing. It logs at DEBUG the number of groups and files.\nNames used:\n- PackSet from hscaffold.modules.setup.pack_sets.pack_set (T2.07): PackSet(registry=None); packs(config) -> List[LanguagePack]; folders(config, pack) -> List[str].\n- Toolset from hscaffold.modules.lifecycle.toolsets.toolset: Toolset(registry=None); adapters(config: HarnessConfig, scope: AiToolScope, chosen: Optional[AiToolScope]) -> List[AiToolAdapter].\n- AiToolAdapter from hscaffold.adapters.ai.ai_tool: ID: ClassVar[str].\n- SummaryBuilder from hscaffold.modules.setup.summaries.summary_builder (T2.06): toolchains(packs) -> Dict[str, List[str]]; pack_group(pack, config, folders) -> SummaryFileGroup; ai_tool_group(adapter, tool, config) -> SummaryFileGroup; build(config, folder, groups, skipped=(), warnings=()) -> SetupSummary.\n- SummaryFileGroup from hscaffold.models.setup.summaries.file_groups.summary_file_group: kind, source, step, paths.\n- SetupSummary from hscaffold.models.setup.summaries.summary: folder, answers, groups, clashes, file_count, folders, is_clashing.\n- SummaryGroupKind and SummaryStep from hscaffold.models.setup.summaries.enums.\n- HarnessConfig from hscaffold.models.config.harness_config.harness_config: ai_tools: List[AiToolConfig], each with id: AiToolId and scope: AiToolScope.",
    "done_when": "`uv run pytest tests/setup/previews -n 2` and `uv run pytest tests/conventions -n 2` pass, and `uv run ruff check src/hscaffold/modules/setup/previews` and `uv run mypy src/hscaffold/modules/setup/previews` report nothing.",
    "interface": "Module hscaffold.modules.setup.previews.preview (new entity folder src/hscaffold/modules/setup/previews/, empty __init__.py): class SetupPreview, the S-F1-03 summary of what an interactive init will write. It is built from the packs and the AI tool adapters before anything is written.\n- __init__(self, packs: Optional[PackSet] = None, toolset: Optional[Toolset] = None, builder: Optional[SummaryBuilder] = None, logger: Optional[Logger] = None) -> None. Attributes: packs (PackSet() when None), toolset (Toolset() when None), builder (SummaryBuilder() when None) and logger. Nothing is built with a logger.\n- toolchains(self, config: HarnessConfig) -> Dict[str, List[str]]: builder.toolchains(packs.packs(config)). It maps each chosen pack id to its declared toolchains, the default first.\n- groups(self, config: HarnessConfig) -> List[SummaryFileGroup]:\n  - first, for each pack of packs.packs(config) in order, builder.pack_group(pack, config, packs.folders(config, pack));\n  - then, for each tool of config.ai_tools in order, builder.ai_tool_group(adapter, tool, config), where adapter is the adapter of toolset.adapters(config, tool.scope, None) whose ID equals tool.id.value;\n  - a tool with no such adapter gives no group, and a WARNING log names the tool id.\n- summary(self, config: HarnessConfig, folder: Path) -> SetupSummary: builder.build(config, folder, groups(config)). The harness group (harness.yaml) comes last, and the builder computes the clashes.\nIt reads only the packs and the adapters: it writes nothing in folder and asks nothing. It logs at DEBUG the number of groups and files.\nNames used:\n- PackSet from hscaffold.modules.setup.pack_sets.pack_set (T2.07): PackSet(registry=None); packs(config) -> List[LanguagePack]; folders(config, pack) -> List[str].\n- Toolset from hscaffold.modules.lifecycle.toolsets.toolset: Toolset(registry=None); adapters(config: HarnessConfig, scope: AiToolScope, chosen: Optional[AiToolScope]) -> List[AiToolAdapter].\n- AiToolAdapter from hscaffold.adapters.ai.ai_tool: ID: ClassVar[str].\n- SummaryBuilder from hscaffold.modules.setup.summaries.summary_builder (T2.06): toolchains(packs) -> Dict[str, List[str]]; pack_group(pack, config, folders) -> SummaryFileGroup; ai_tool_group(adapter, tool, config) -> SummaryFileGroup; build(config, folder, groups, skipped=(), warnings=()) -> SetupSummary.\n- SummaryFileGroup from hscaffold.models.setup.summaries.file_groups.summary_file_group: kind, source, step, paths.\n- SetupSummary from hscaffold.models.setup.summaries.summary: folder, answers, groups, clashes, file_count, folders, is_clashing.\n- SummaryGroupKind and SummaryStep from hscaffold.models.setup.summaries.enums.\n- HarnessConfig from hscaffold.models.config.harness_config.harness_config: ai_tools: List[AiToolConfig], each with id: AiToolId and scope: AiToolScope.",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "Build SetupInterruption, and SetupGeneration.finish for the done screen",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/modules/setup/interruptions/__init__.py",
      "src/hscaffold/modules/setup/interruptions/interruption.py",
      "src/hscaffold/modules/setup/generations/generation.py"
    ],
    "brief": "Build SetupInterruption exactly as the interface below pins it, so that tests/setup/interruptions/ (K03) passes. Also move the done-screen code of T2.07's SetupGeneration.run into the new public method finish(), and have run() call it. The done screen of a fresh run and of a resume is then written once (AGENT.md: similar logic is written once). tests/setup/generations and tests/e2e/generations must keep passing.\n\nSetupInterruption is the bridge T2.09 left open: SetupResume needs a SetupStepRunner. SetupInterruption builds T2.07's StepPerformer from the saved harness.yaml, runs SetupResume, then ends like UC-F1-07 with the done screen.\n\nApplies:\n- [UC-F1-09](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md): the main flow, flows 4a and 2a, the error flows and its flowchart.\n- [BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md).\n- [S-F1-04](docs/specs/02-functional/f01-project-setup/screens/s-f1-04-generation-progress.md): the Resume state and Ctrl+C (exit code 130, Proposed).\n- [S-F1-05](docs/specs/02-functional/f01-project-setup/screens/s-f1-05-done-and-next-steps.md).\n- [UC-F1-07](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md).\n- [REQ-T01-03](docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md).\n- [Reliability and repeatability](docs/specs/05-non-functional/reliability-and-repeatability.md#measure).\n\nRules (AGENT.md):\n- The entry method is resume, never run: the runnable-lifecycle convention.\n- match/case on ResumeOutcome.\n- Catch KeyboardInterrupt and SESetupSequenceStepFailed only.\n- `raise ... from error`.\n- ERROR just before each raise; paths and type names only in the logs.\n- Banners, with the sync methods before the async ones, and Google docstrings.\n- Never pass a logger when building a class.\n- If a module of T2.07 or T2.09 is missing on the branch, report it in blocked_by rather than working around it (TKT-19).\n- Run `uv run ruff format` on your files only.\n\nInterface (the tests and the code meet on it): Module hscaffold.modules.setup.interruptions.interruption (new entity folder src/hscaffold/modules/setup/interruptions/, empty __init__.py): class SetupInterruption. It finds an interrupted setup in the folder and resumes it through T2.09's SetupResume, before the wizard asks anything and before a replay.\n- ClassVars:\n  - COMMAND: str = \"init\";\n  - CONFIG_FILE: str = \"harness.yaml\";\n  - CONFIG_ACTION: str = \"Restore harness.yaml, or remove .hscaffold/setup.json to start the setup over.\";\n  - STOPPED_LINE: str = \"Stopped: finished steps are kept and `hscaffold init` resumes.\"\n- __init__(self, roots: ScopeRoots, engine_version: Optional[str] = None, config_given: bool = False, packs: Optional[PackSet] = None, toolset: Optional[Toolset] = None, console: Optional[TerminalConsole] = None, clock: Optional[Callable[[], float]] = None, logger: Optional[Logger] = None) -> None. Attributes:\n  - roots;\n  - engine_version (PackageVersion().read() when None);\n  - config_given;\n  - packs (PackSet() when None);\n  - toolset (Toolset() when None);\n  - console (TerminalConsole() when None);\n  - clock (time.monotonic when None);\n  - state_file (SetupStateFile());\n  - config_file (HarnessConfigFile());\n  - logger.\n  Nothing is built with a logger.\n- pending(self) -> bool: state_file.exists(roots.project).\n- resume(self) -> Optional[ExitCode]:\n  1. When pending() is False, it returns None at once. It prints nothing, asks nothing and writes nothing: a new setup goes on to the wizard or the replay, and their folder check refuses a finished one.\n  2. config = config_file.load(roots.project / CONFIG_FILE). An SEHarnessFileError (hscaffold.config.exceptions) or an SEInvalidHarnessConfigException is logged at ERROR. It is raised again from the error as SESetupResumeConfigChanged(f\"Cannot resume: {path} is missing or no longer valid.\", CONFIG_ACTION), before anything is printed or written.\n  3. It prepares the run:\n     - steps = SetupPlan(packs, toolset).steps(config);\n     - console.header(COMMAND, f\"Generating {config.project.name}\");\n     - tracker = ProgressTracker(console, len(steps), clock);\n     - performer = StepPerformer(config, roots, engine_version, tracker, packs, toolset);\n     - started = clock();\n     - generation = SetupGeneration(roots, engine_version=engine_version, packs=packs, toolset=toolset, console=console, clock=clock).\n  4. outcome = SetupResume(roots.project, performer, config_given, console).resume(), then match outcome:\n     - ResumeOutcome.DECLINED: it returns ExitCode.SUCCESS, with no file changed (UC-F1-09 flow 4a).\n     - ResumeOutcome.NO_SETUP: it returns None.\n     - ResumeOutcome.RESUMED: it returns generation.finish(config, performer, started, problems). problems is performer.verification.problems(performer.diagnostic), or [] when performer.diagnostic is None. The result is the done screen of S-F1-05, with ExitCode.SUCCESS when healthy.\n  5. An SESetupSequenceStepFailed whose __cause__ is an SESetupVerificationProblems is caught. It returns generation.finish(config, performer, started, problems), which gives ExitCode.FAILURE, and the files and the setup state stay. Any other SESetupSequenceStepFailed is logged at ERROR and raised again (exit code 1, with its cause shown).\n  6. A KeyboardInterrupt while the steps run is caught. It calls console.line(LineKind.INFORMATION, STOPPED_LINE) and returns ExitCode.CANCELLED (130). The running step stays running in .hscaffold/setup.json for the next run.\n  SESetupResumeStateDamaged and SESetupResumeConfigChanged of SetupResume pass unchanged, raised before any file is written.\nSetupGeneration (T2.07, hscaffold.modules.setup.generations.generation) gains one public sync method. run() and SetupInterruption both use it, so that the done screen is written once:\n- finish(self, config: HarnessConfig, performer: StepPerformer, started: float, problems: Sequence[Tuple[str, str]]) -> ExitCode returns CompletionScreen(console).show(...) with:\n  - project=config.project.name;\n  - project_root=roots.project;\n  - written=performer.written;\n  - seconds=clock() - started;\n  - skipped=performer.skipped, plus (config.project_management.tool.value, StepPerformer.ADAPTER_UNAVAILABLE) when the tool is not ProjectManagementTool.NONE;\n  - files=key_files(config);\n  - commands=next_commands(config);\n  - problems=list(problems).\n- run() now calls finish for its healthy end and for its verification-problems end. Its behaviour is unchanged.\nNames used:\n- SetupResume from hscaffold.modules.setup.resumes.resume (T2.09): SetupResume(project_root, runner, config_given=False, console=None); resume() -> ResumeOutcome.\n- ResumeOutcome from hscaffold.modules.setup.resumes.enums: DECLINED, NO_SETUP, RESUMED.\n- SESetupResumeConfigChanged and SESetupResumeStateDamaged from hscaffold.modules.setup.resumes.exceptions: (cause: str, action: str).\n- SetupStateFile from hscaffold.modules.setup.states.state_file: exists(project_root) -> bool.\n- SESetupSequenceStepFailed from hscaffold.modules.setup.sequences.exceptions.\n- SetupPlan from hscaffold.modules.setup.plans.plan: SetupPlan(packs, toolset).steps(config) -> List[SetupStep].\n- StepPerformer from hscaffold.modules.setup.performers.performer: StepPerformer(config, roots, engine_version, tracker, packs, toolset); attributes written, skipped, diagnostic and verification; ADAPTER_UNAVAILABLE.\n- SESetupVerificationProblems from hscaffold.modules.setup.verifications.exceptions.\n- CompletionScreen from hscaffold.modules.setup.completions.completion_screen.\n- SetupGeneration from hscaffold.modules.setup.generations.generation: key_files(config), next_commands(config), run().\n- PackSet from hscaffold.modules.setup.pack_sets.pack_set.\n- Toolset from hscaffold.modules.lifecycle.toolsets.toolset.\n- ProgressTracker from hscaffold.terminal.progress.progress.\n- TerminalConsole from hscaffold.terminal.consoles.console: header(command, title), line(kind, text).\n- LineKind from hscaffold.terminal.themes.enums.\n- PackageVersion from hscaffold.terminal.package_version.\n- HarnessConfigFile from hscaffold.config.harness_config_file: load(path) -> HarnessConfig.\n- SEHarnessFileError from hscaffold.config.exceptions.\n- SEInvalidHarnessConfigException from hscaffold.models.config.harness_config.exceptions.\n- ScopeRoots from hscaffold.models.lifecycle.roots.roots: project, home.\n- ProjectManagementTool from hscaffold.models.config.project_management.enums.\n- ExitCode from hscaffold.exceptions.enums: SUCCESS 0, FAILURE 1, USAGE 2, CANCELLED 130.",
    "done_when": "`uv run pytest tests/setup/interruptions tests/setup/generations tests/setup/resumes -n 2`, `uv run pytest tests/e2e/generations -n 2` (with only the tests whose tool is missing skipped) and `uv run pytest tests/conventions -n 2` pass, and `uv run ruff check src/hscaffold/modules/setup` and `uv run mypy src/hscaffold/modules/setup` report nothing.",
    "interface": "Module hscaffold.modules.setup.interruptions.interruption (new entity folder src/hscaffold/modules/setup/interruptions/, empty __init__.py): class SetupInterruption. It finds an interrupted setup in the folder and resumes it through T2.09's SetupResume, before the wizard asks anything and before a replay.\n- ClassVars:\n  - COMMAND: str = \"init\";\n  - CONFIG_FILE: str = \"harness.yaml\";\n  - CONFIG_ACTION: str = \"Restore harness.yaml, or remove .hscaffold/setup.json to start the setup over.\";\n  - STOPPED_LINE: str = \"Stopped: finished steps are kept and `hscaffold init` resumes.\"\n- __init__(self, roots: ScopeRoots, engine_version: Optional[str] = None, config_given: bool = False, packs: Optional[PackSet] = None, toolset: Optional[Toolset] = None, console: Optional[TerminalConsole] = None, clock: Optional[Callable[[], float]] = None, logger: Optional[Logger] = None) -> None. Attributes:\n  - roots;\n  - engine_version (PackageVersion().read() when None);\n  - config_given;\n  - packs (PackSet() when None);\n  - toolset (Toolset() when None);\n  - console (TerminalConsole() when None);\n  - clock (time.monotonic when None);\n  - state_file (SetupStateFile());\n  - config_file (HarnessConfigFile());\n  - logger.\n  Nothing is built with a logger.\n- pending(self) -> bool: state_file.exists(roots.project).\n- resume(self) -> Optional[ExitCode]:\n  1. When pending() is False, it returns None at once. It prints nothing, asks nothing and writes nothing: a new setup goes on to the wizard or the replay, and their folder check refuses a finished one.\n  2. config = config_file.load(roots.project / CONFIG_FILE). An SEHarnessFileError (hscaffold.config.exceptions) or an SEInvalidHarnessConfigException is logged at ERROR. It is raised again from the error as SESetupResumeConfigChanged(f\"Cannot resume: {path} is missing or no longer valid.\", CONFIG_ACTION), before anything is printed or written.\n  3. It prepares the run:\n     - steps = SetupPlan(packs, toolset).steps(config);\n     - console.header(COMMAND, f\"Generating {config.project.name}\");\n     - tracker = ProgressTracker(console, len(steps), clock);\n     - performer = StepPerformer(config, roots, engine_version, tracker, packs, toolset);\n     - started = clock();\n     - generation = SetupGeneration(roots, engine_version=engine_version, packs=packs, toolset=toolset, console=console, clock=clock).\n  4. outcome = SetupResume(roots.project, performer, config_given, console).resume(), then match outcome:\n     - ResumeOutcome.DECLINED: it returns ExitCode.SUCCESS, with no file changed (UC-F1-09 flow 4a).\n     - ResumeOutcome.NO_SETUP: it returns None.\n     - ResumeOutcome.RESUMED: it returns generation.finish(config, performer, started, problems). problems is performer.verification.problems(performer.diagnostic), or [] when performer.diagnostic is None. The result is the done screen of S-F1-05, with ExitCode.SUCCESS when healthy.\n  5. An SESetupSequenceStepFailed whose __cause__ is an SESetupVerificationProblems is caught. It returns generation.finish(config, performer, started, problems), which gives ExitCode.FAILURE, and the files and the setup state stay. Any other SESetupSequenceStepFailed is logged at ERROR and raised again (exit code 1, with its cause shown).\n  6. A KeyboardInterrupt while the steps run is caught. It calls console.line(LineKind.INFORMATION, STOPPED_LINE) and returns ExitCode.CANCELLED (130). The running step stays running in .hscaffold/setup.json for the next run.\n  SESetupResumeStateDamaged and SESetupResumeConfigChanged of SetupResume pass unchanged, raised before any file is written.\nSetupGeneration (T2.07, hscaffold.modules.setup.generations.generation) gains one public sync method. run() and SetupInterruption both use it, so that the done screen is written once:\n- finish(self, config: HarnessConfig, performer: StepPerformer, started: float, problems: Sequence[Tuple[str, str]]) -> ExitCode returns CompletionScreen(console).show(...) with:\n  - project=config.project.name;\n  - project_root=roots.project;\n  - written=performer.written;\n  - seconds=clock() - started;\n  - skipped=performer.skipped, plus (config.project_management.tool.value, StepPerformer.ADAPTER_UNAVAILABLE) when the tool is not ProjectManagementTool.NONE;\n  - files=key_files(config);\n  - commands=next_commands(config);\n  - problems=list(problems).\n- run() now calls finish for its healthy end and for its verification-problems end. Its behaviour is unchanged.\nNames used:\n- SetupResume from hscaffold.modules.setup.resumes.resume (T2.09): SetupResume(project_root, runner, config_given=False, console=None); resume() -> ResumeOutcome.\n- ResumeOutcome from hscaffold.modules.setup.resumes.enums: DECLINED, NO_SETUP, RESUMED.\n- SESetupResumeConfigChanged and SESetupResumeStateDamaged from hscaffold.modules.setup.resumes.exceptions: (cause: str, action: str).\n- SetupStateFile from hscaffold.modules.setup.states.state_file: exists(project_root) -> bool.\n- SESetupSequenceStepFailed from hscaffold.modules.setup.sequences.exceptions.\n- SetupPlan from hscaffold.modules.setup.plans.plan: SetupPlan(packs, toolset).steps(config) -> List[SetupStep].\n- StepPerformer from hscaffold.modules.setup.performers.performer: StepPerformer(config, roots, engine_version, tracker, packs, toolset); attributes written, skipped, diagnostic and verification; ADAPTER_UNAVAILABLE.\n- SESetupVerificationProblems from hscaffold.modules.setup.verifications.exceptions.\n- CompletionScreen from hscaffold.modules.setup.completions.completion_screen.\n- SetupGeneration from hscaffold.modules.setup.generations.generation: key_files(config), next_commands(config), run().\n- PackSet from hscaffold.modules.setup.pack_sets.pack_set.\n- Toolset from hscaffold.modules.lifecycle.toolsets.toolset.\n- ProgressTracker from hscaffold.terminal.progress.progress.\n- TerminalConsole from hscaffold.terminal.consoles.console: header(command, title), line(kind, text).\n- LineKind from hscaffold.terminal.themes.enums.\n- PackageVersion from hscaffold.terminal.package_version.\n- HarnessConfigFile from hscaffold.config.harness_config_file: load(path) -> HarnessConfig.\n- SEHarnessFileError from hscaffold.config.exceptions.\n- SEInvalidHarnessConfigException from hscaffold.models.config.harness_config.exceptions.\n- ScopeRoots from hscaffold.models.lifecycle.roots.roots: project, home.\n- ProjectManagementTool from hscaffold.models.config.project_management.enums.\n- ExitCode from hscaffold.exceptions.enums: SUCCESS 0, FAILURE 1, USAGE 2, CANCELLED 130.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "Build InitFlow: wizard, summary and confirmation, then generation",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K07",
      "K08",
      "K09"
    ],
    "files": [
      "src/hscaffold/modules/setup/init_flows/__init__.py",
      "src/hscaffold/modules/setup/init_flows/init_flow.py"
    ],
    "brief": "Build InitFlow exactly as the interface below pins it, so that tests/setup/init_flows/ (K04) passes. It runs, in order, the pieces T2.05, T2.06 and T2.07 built, and builds none of them again:\n- the wizard;\n- the summary, with the edit loop back to one step;\n- the confirmation that saves harness.yaml;\n- the generation with its progress and its done screen.\n\nApplies:\n- [FL-F1-01](docs/specs/02-functional/f01-project-setup/flows/fl-f1-01-set-up-an-empty-project.md).\n- [UC-F1-01](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md) to [UC-F1-05](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-05-choose-the-modules.md).\n- [UC-F1-06](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md): flows 4a and 4b (exit 0), and Ctrl+C before the answer.\n- [UC-F1-07](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md).\n- [BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md).\n- [D10](docs/specs/06-decisions/product/d10-init-creates-the-harness-and-the-skeleton.md).\n- [D12](docs/specs/06-decisions/product/d12-wizard-and-configuration-file.md).\n- [REQ-T09-01](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md).\n- Screens S-F1-01 to S-F1-05 (docs/specs/02-functional/f01-project-setup/screens/).\n- [Repository layout](docs/specs/03-technical/repository-layout.md#rules-of-the-layout).\n\nRules (AGENT.md):\n- The entry method is init, never run, as SetupWizard's is.\n- match/case on SummaryStep and SummaryChoice.\n- Catch KeyboardInterrupt only.\n- Banners and Google docstrings.\n- Lazy logging: INFO for what was done, DEBUG for each choice; never log an answer's value.\n- Never pass a logger when building a class.\n- Change no file of T2.05, T2.06 or T2.07: if one of their modules lacks what the interface uses, report it in blocked_by (TKT-19).\n- Run `uv run ruff format` on your files only.\n\nInterface (the tests and the code meet on it): Module hscaffold.modules.setup.init_flows.init_flow (new entity folder src/hscaffold/modules/setup/init_flows/, empty __init__.py): class InitFlow, the interactive `hscaffold init` of FL-F1-01 from end to end. It runs T2.05's wizard, then T2.06's summary and its confirmation with harness.yaml saved, then T2.07's generation with its progress and its done screen.\n- ClassVars: COMMAND: str = \"init\"; CANCELLED_LINE: str = \"Setup cancelled. Nothing was written.\"\n- __init__(self, folder: Optional[Path] = None, version: str = \"\", home: Optional[Path] = None, registry: Optional[Registry] = None, console: Optional[TerminalConsole] = None, environment: Optional[Mapping[str, str]] = None, built_modules: Optional[Sequence[str]] = None, clock: Optional[Callable[[], float]] = None, logger: Optional[Logger] = None) -> None. Attributes:\n  - folder ((folder if given else Path.cwd()).resolve());\n  - version;\n  - roots (ScopeRoots(project=self.folder, home=home if home else Path.home()));\n  - registry (Registry() when None);\n  - console (TerminalConsole() when None);\n  - environment (os.environ when None);\n  - built_modules (as given);\n  - clock (time.monotonic when None);\n  - wizard (SetupWizard(self.folder, version, registry, console, environment, built_modules));\n  - configuration (WizardConfiguration());\n  - preview (SetupPreview(PackSet(registry), Toolset(registry)));\n  - confirmation (SummaryConfirmation(console));\n  - logger.\n  Nothing is built with a logger.\n- step(self, choice: SummaryStep) -> WizardStep, with match/case:\n  - PROJECT -> ProjectStep(console, folder);\n  - LANGUAGES -> LanguageStep(console, registry, environment=environment);\n  - GIT -> GitHostStep(console, registry);\n  - PROJECT_MANAGEMENT -> ManagementToolStep(console, registry);\n  - AI_TOOLS -> AiToolStep(console, registry);\n  - MODULES -> ModuleStep(console, built_modules).\n- confirm(self, answers: WizardAnswers) -> SummaryChoice. It repeats until the answer is YES or NO:\n  - config = configuration.build(answers);\n  - summary = preview.summary(config, folder);\n  - choice, edited = confirmation.confirm(summary, config, preview.toolchains(config));\n  - on SummaryChoice.EDIT, answers = self.step(edited).answer(answers), and the summary is shown again (UC-F1-06 flow 4a).\n  It returns YES once harness.yaml is written, or NO, after which nothing is written.\n- init(self) -> ExitCode:\n  1. code = wizard.init(). When code is not ExitCode.SUCCESS, it is returned unchanged (CANCELLED 130 on Ctrl+C). The exceptions of the wizard (SESetupNoTerminalError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError...) pass unchanged.\n  2. When folder does not exist, it creates it and its missing parents just before the confirmation, and records them. Then choice = confirm(wizard.answers). A KeyboardInterrupt before the answer is caught: it calls console.line(LineKind.INFORMATION, CANCELLED_LINE) and returns ExitCode.CANCELLED.\n  3. Unless the choice is YES (so on NO, Ctrl+C or an exception), it removes the folders it created, deepest first, each only when empty, so that the disk is as it was (BR-F1-01).\n  4. On NO it returns ExitCode.SUCCESS: the confirmation printed \"Nothing was written.\" and the folder is as it was.\n  5. On YES it returns SetupGeneration(roots, engine_version=version if version else None, packs=preview.packs, toolset=preview.toolset, console=console, clock=clock).run(). This shows the progress of S-F1-04, then the done screen of S-F1-05, and gives ExitCode.SUCCESS or ExitCode.FAILURE. A KeyboardInterrupt during the generation is caught: it calls console.line(LineKind.INFORMATION, SetupInterruption.STOPPED_LINE) and returns ExitCode.CANCELLED, with the running step left running for the resume.\n  This one call shows, in this order, the welcome, the wizard steps, the summary, the progress and the done screen. Nothing is written before the summary is confirmed.\nNames used:\n- SetupWizard from hscaffold.modules.setup.wizards.wizard (T2.05): SetupWizard(folder, version, registry, console, environment, built_modules); init() -> ExitCode; answers: WizardAnswers.\n- WizardStep from hscaffold.modules.setup.steps.step: answer(answers) -> WizardAnswers.\n- The six steps: ProjectStep from hscaffold.modules.setup.projects.project_step; LanguageStep from hscaffold.modules.setup.languages.language_step; GitHostStep from hscaffold.modules.setup.git_hosts.git_host_step; ManagementToolStep from hscaffold.modules.setup.management_tools.management_tool_step; AiToolStep from hscaffold.modules.setup.ai_tools.ai_tool_step; ModuleStep from hscaffold.modules.setup.modules.module_step.\n- WizardConfiguration from hscaffold.modules.setup.configurations.configuration: build(answers) -> HarnessConfig, raising SESetupConfigurationIncompleteError.\n- SetupPreview from hscaffold.modules.setup.previews.preview: SetupPreview(packs, toolset); attributes packs and toolset; toolchains(config) -> Dict[str, List[str]]; summary(config, folder) -> SetupSummary.\n- SummaryConfirmation from hscaffold.modules.setup.confirmations.confirmation (T2.06): SummaryConfirmation(console); confirm(summary, config, toolchains) -> Tuple[SummaryChoice, Optional[SummaryStep]].\n- SummaryChoice (EDIT, NO, YES) and SummaryStep (AI_TOOLS, GIT, LANGUAGES, MODULES, PROJECT, PROJECT_MANAGEMENT) from hscaffold.models.setup.summaries.enums.\n- SetupGeneration from hscaffold.modules.setup.generations.generation: run() -> ExitCode.\n- SetupInterruption from hscaffold.modules.setup.interruptions.interruption: STOPPED_LINE.\n- PackSet from hscaffold.modules.setup.pack_sets.pack_set.\n- Toolset from hscaffold.modules.lifecycle.toolsets.toolset.\n- Registry from hscaffold.registry.registry.\n- TerminalConsole from hscaffold.terminal.consoles.console.\n- LineKind from hscaffold.terminal.themes.enums.\n- ScopeRoots from hscaffold.models.lifecycle.roots.roots.\n- WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers.\n- ExitCode from hscaffold.exceptions.enums: SUCCESS 0, FAILURE 1, USAGE 2, CANCELLED 130.",
    "done_when": "`uv run pytest tests/setup/init_flows -n 2`, `uv run pytest tests/setup -n 2` and `uv run pytest tests/conventions -n 2` pass, and `uv run ruff check src/hscaffold/modules/setup/init_flows` and `uv run mypy src/hscaffold/modules/setup` report nothing.",
    "interface": "Module hscaffold.modules.setup.init_flows.init_flow (new entity folder src/hscaffold/modules/setup/init_flows/, empty __init__.py): class InitFlow, the interactive `hscaffold init` of FL-F1-01 from end to end. It runs T2.05's wizard, then T2.06's summary and its confirmation with harness.yaml saved, then T2.07's generation with its progress and its done screen.\n- ClassVars: COMMAND: str = \"init\"; CANCELLED_LINE: str = \"Setup cancelled. Nothing was written.\"\n- __init__(self, folder: Optional[Path] = None, version: str = \"\", home: Optional[Path] = None, registry: Optional[Registry] = None, console: Optional[TerminalConsole] = None, environment: Optional[Mapping[str, str]] = None, built_modules: Optional[Sequence[str]] = None, clock: Optional[Callable[[], float]] = None, logger: Optional[Logger] = None) -> None. Attributes:\n  - folder ((folder if given else Path.cwd()).resolve());\n  - version;\n  - roots (ScopeRoots(project=self.folder, home=home if home else Path.home()));\n  - registry (Registry() when None);\n  - console (TerminalConsole() when None);\n  - environment (os.environ when None);\n  - built_modules (as given);\n  - clock (time.monotonic when None);\n  - wizard (SetupWizard(self.folder, version, registry, console, environment, built_modules));\n  - configuration (WizardConfiguration());\n  - preview (SetupPreview(PackSet(registry), Toolset(registry)));\n  - confirmation (SummaryConfirmation(console));\n  - logger.\n  Nothing is built with a logger.\n- step(self, choice: SummaryStep) -> WizardStep, with match/case:\n  - PROJECT -> ProjectStep(console, folder);\n  - LANGUAGES -> LanguageStep(console, registry, environment=environment);\n  - GIT -> GitHostStep(console, registry);\n  - PROJECT_MANAGEMENT -> ManagementToolStep(console, registry);\n  - AI_TOOLS -> AiToolStep(console, registry);\n  - MODULES -> ModuleStep(console, built_modules).\n- confirm(self, answers: WizardAnswers) -> SummaryChoice. It repeats until the answer is YES or NO:\n  - config = configuration.build(answers);\n  - summary = preview.summary(config, folder);\n  - choice, edited = confirmation.confirm(summary, config, preview.toolchains(config));\n  - on SummaryChoice.EDIT, answers = self.step(edited).answer(answers), and the summary is shown again (UC-F1-06 flow 4a).\n  It returns YES once harness.yaml is written, or NO, after which nothing is written.\n- init(self) -> ExitCode:\n  1. code = wizard.init(). When code is not ExitCode.SUCCESS, it is returned unchanged (CANCELLED 130 on Ctrl+C). The exceptions of the wizard (SESetupNoTerminalError, SESetupFolderAlreadySetUpError, SESetupFolderHoldsProjectError...) pass unchanged.\n  2. When folder does not exist, it creates it and its missing parents just before the confirmation, and records them. Then choice = confirm(wizard.answers). A KeyboardInterrupt before the answer is caught: it calls console.line(LineKind.INFORMATION, CANCELLED_LINE) and returns ExitCode.CANCELLED.\n  3. Unless the choice is YES (so on NO, Ctrl+C or an exception), it removes the folders it created, deepest first, each only when empty, so that the disk is as it was (BR-F1-01).\n  4. On NO it returns ExitCode.SUCCESS: the confirmation printed \"Nothing was written.\" and the folder is as it was.\n  5. On YES it returns SetupGeneration(roots, engine_version=version if version else None, packs=preview.packs, toolset=preview.toolset, console=console, clock=clock).run(). This shows the progress of S-F1-04, then the done screen of S-F1-05, and gives ExitCode.SUCCESS or ExitCode.FAILURE. A KeyboardInterrupt during the generation is caught: it calls console.line(LineKind.INFORMATION, SetupInterruption.STOPPED_LINE) and returns ExitCode.CANCELLED, with the running step left running for the resume.\n  This one call shows, in this order, the welcome, the wizard steps, the summary, the progress and the done screen. Nothing is written before the summary is confirmed.\nNames used:\n- SetupWizard from hscaffold.modules.setup.wizards.wizard (T2.05): SetupWizard(folder, version, registry, console, environment, built_modules); init() -> ExitCode; answers: WizardAnswers.\n- WizardStep from hscaffold.modules.setup.steps.step: answer(answers) -> WizardAnswers.\n- The six steps: ProjectStep from hscaffold.modules.setup.projects.project_step; LanguageStep from hscaffold.modules.setup.languages.language_step; GitHostStep from hscaffold.modules.setup.git_hosts.git_host_step; ManagementToolStep from hscaffold.modules.setup.management_tools.management_tool_step; AiToolStep from hscaffold.modules.setup.ai_tools.ai_tool_step; ModuleStep from hscaffold.modules.setup.modules.module_step.\n- WizardConfiguration from hscaffold.modules.setup.configurations.configuration: build(answers) -> HarnessConfig, raising SESetupConfigurationIncompleteError.\n- SetupPreview from hscaffold.modules.setup.previews.preview: SetupPreview(packs, toolset); attributes packs and toolset; toolchains(config) -> Dict[str, List[str]]; summary(config, folder) -> SetupSummary.\n- SummaryConfirmation from hscaffold.modules.setup.confirmations.confirmation (T2.06): SummaryConfirmation(console); confirm(summary, config, toolchains) -> Tuple[SummaryChoice, Optional[SummaryStep]].\n- SummaryChoice (EDIT, NO, YES) and SummaryStep (AI_TOOLS, GIT, LANGUAGES, MODULES, PROJECT, PROJECT_MANAGEMENT) from hscaffold.models.setup.summaries.enums.\n- SetupGeneration from hscaffold.modules.setup.generations.generation: run() -> ExitCode.\n- SetupInterruption from hscaffold.modules.setup.interruptions.interruption: STOPPED_LINE.\n- PackSet from hscaffold.modules.setup.pack_sets.pack_set.\n- Toolset from hscaffold.modules.lifecycle.toolsets.toolset.\n- Registry from hscaffold.registry.registry.\n- TerminalConsole from hscaffold.terminal.consoles.console.\n- LineKind from hscaffold.terminal.themes.enums.\n- ScopeRoots from hscaffold.models.lifecycle.roots.roots.\n- WizardAnswers from hscaffold.models.setup.wizard_answers.wizard_answers.\n- ExitCode from hscaffold.exceptions.enums: SUCCESS 0, FAILURE 1, USAGE 2, CANCELLED 130.",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "Wire SetupLaunch: the resume first, then InitFlow or the replay",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K06",
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/modules/setup/launches/launch.py"
    ],
    "brief": "Change T2.08's SetupLaunch.launch exactly as the interface below pins it. Since T2.08, the init command calls launch.\n- An interrupted setup is resumed first, through SetupInterruption.\n- The wizard path then runs InitFlow, the whole interactive setup, instead of the bare SetupWizard.\n- The --config path stays T2.08's replay.\nThe command class in src/hscaffold/commands/init/init.py is not changed: it holds no logic and calls this module (AGENT.md, the Harness-Scaffold section).\n\nThis task makes the end-to-end tests of tests/e2e/inits/ (K06) and the extended tests/setup/launches/test_launch.py (K05) pass, and keeps T2.08's tests passing: tests/setup/commands and tests/e2e/replays.\n\nApplies:\n- [FL-F1-01](docs/specs/02-functional/f01-project-setup/flows/fl-f1-01-set-up-an-empty-project.md).\n- [UC-F1-09](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md): the trigger, with or without --config.\n- [BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md).\n- [BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md).\n- [D10](docs/specs/06-decisions/product/d10-init-creates-the-harness-and-the-skeleton.md).\n- [D12](docs/specs/06-decisions/product/d12-wizard-and-configuration-file.md).\n- [REQ-T01-03](docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md).\n- [Repository layout](docs/specs/03-technical/repository-layout.md#rules-of-the-layout).\n\nRules (AGENT.md):\n- Lazy DEBUG logging of the path taken.\n- Update the class and method docstrings: the resume, InitFlow, and exit code 130.\n- Never pass a logger when building a class.\n- If src/hscaffold/modules/setup/launches/launch.py does not exist on the branch (T2.08 not merged), stop and report it in blocked_by (TKT-19): do not create it, and do not change commands/.\n- Run `uv run ruff format` on your file only.\n\nInterface (the tests and the code meet on it): Module hscaffold.modules.setup.launches.launch (T2.08's file, changed here): class SetupLaunch, which the init command calls. Since T2.08, InitCommand calls SetupLaunch(folder, config, version).launch(); InitCommand is not changed.\n- __init__ is unchanged: (self, folder: Optional[Path] = None, config_path: Optional[Path] = None, version: str = '', logger: Optional[Logger] = None) -> None. Attributes: folder (Path.cwd() when None), config_path, version and logger.\n- launch(self) -> ExitCode:\n  1. code = SetupInterruption(ScopeRoots(project=self.folder.resolve(), home=Path.home()), engine_version=self.version if self.version else None, config_given=self.config_path is not None).resume(). When code is not None it is returned. So an interrupted setup is resumed before the wizard asks anything and before the replay reads its file (UC-F1-09). With --config, or with no terminal, no question is asked.\n  2. Otherwise, when config_path is None, it returns InitFlow(self.folder, self.version).init(): the welcome, the wizard steps, the summary and its confirmation with harness.yaml saved, the generation with its progress, and the done screen.\n  3. Otherwise it returns SetupReplay(self.folder, self.config_path, engine_version=self.version if self.version else None).replay(), as T2.08 left it.\n  It logs at DEBUG which path it took. The exceptions of the resume, the flow and the replay pass unchanged.\nThe command line it gives (tests/e2e/inits/ drive it under a pseudo-terminal):\n- `hscaffold init [FOLDER]` in an empty folder shows, in this order:\n  - the welcome and the machine check (S-F1-01);\n  - \"Step 1 of 5\" to \"Step 5 of 5\" (S-F1-02);\n  - the summary with \"Write these files?\" (S-F1-03);\n  - the progress with the header \"Generating <project>\" (S-F1-04);\n  - then \"Setup finished: <project>\" (S-F1-05).\n  It exits with code 0, harness.yaml is saved, and .hscaffold/setup.json is gone at the end.\n- Answering n (or Enter) to \"Write these files?\" prints \"Nothing was written.\" and exits 0. The folder is exactly as it was: same entries, same bytes.\n- Ctrl+C before the answer prints \"Setup cancelled. Nothing was written.\" and exits 130, with the folder as it was.\n- A run killed during the generation leaves .hscaffold/setup.json. When `hscaffold init` runs again:\n  - it prints \"Resuming a setup that stopped at step <n>.\" and \"already done, skipped\" for the steps done, before any \"Step 1 of 5\" line;\n  - it asks \"Resume the setup?\" in a terminal (with --config, no question);\n  - it runs the steps left, removes .hscaffold/setup.json, shows \"Setup finished\" and exits 0.\n  The files then equal those of an uninterrupted run: every file outside .git/, byte for byte.\n- `hscaffold init` run again on a finished setup is refused (SESetupFolderAlreadySetUpError, exit 1) and changes no file (REQ-T01-03).\n- The harness.yaml an init saved, copied into another empty folder and replayed there with `hscaffold init --config harness.yaml`, gives the same files: every file outside .git/, byte for byte.\nNames used:\n- SetupInterruption from hscaffold.modules.setup.interruptions.interruption: SetupInterruption(roots, engine_version=None, config_given=False, ...); resume() -> Optional[ExitCode]; STOPPED_LINE.\n- InitFlow from hscaffold.modules.setup.init_flows.init_flow: InitFlow(folder, version); init() -> ExitCode.\n- SetupReplay from hscaffold.modules.setup.replays.replay (T2.08): replay() -> ExitCode.\n- ScopeRoots from hscaffold.models.lifecycle.roots.roots.\n- ExitCode from hscaffold.exceptions.enums.",
    "done_when": "`uv run pytest tests/setup/launches tests/setup/commands tests/commands -n 2`, `uv run pytest tests/e2e/inits tests/e2e/replays -n 2` (with only the tests whose tool is missing skipped) and `uv run pytest tests/conventions -n 2` pass, and `uv run ruff check src/hscaffold/modules/setup` and `uv run mypy src` report nothing.",
    "interface": "Module hscaffold.modules.setup.launches.launch (T2.08's file, changed here): class SetupLaunch, which the init command calls. Since T2.08, InitCommand calls SetupLaunch(folder, config, version).launch(); InitCommand is not changed.\n- __init__ is unchanged: (self, folder: Optional[Path] = None, config_path: Optional[Path] = None, version: str = '', logger: Optional[Logger] = None) -> None. Attributes: folder (Path.cwd() when None), config_path, version and logger.\n- launch(self) -> ExitCode:\n  1. code = SetupInterruption(ScopeRoots(project=self.folder.resolve(), home=Path.home()), engine_version=self.version if self.version else None, config_given=self.config_path is not None).resume(). When code is not None it is returned. So an interrupted setup is resumed before the wizard asks anything and before the replay reads its file (UC-F1-09). With --config, or with no terminal, no question is asked.\n  2. Otherwise, when config_path is None, it returns InitFlow(self.folder, self.version).init(): the welcome, the wizard steps, the summary and its confirmation with harness.yaml saved, the generation with its progress, and the done screen.\n  3. Otherwise it returns SetupReplay(self.folder, self.config_path, engine_version=self.version if self.version else None).replay(), as T2.08 left it.\n  It logs at DEBUG which path it took. The exceptions of the resume, the flow and the replay pass unchanged.\nThe command line it gives (tests/e2e/inits/ drive it under a pseudo-terminal):\n- `hscaffold init [FOLDER]` in an empty folder shows, in this order:\n  - the welcome and the machine check (S-F1-01);\n  - \"Step 1 of 5\" to \"Step 5 of 5\" (S-F1-02);\n  - the summary with \"Write these files?\" (S-F1-03);\n  - the progress with the header \"Generating <project>\" (S-F1-04);\n  - then \"Setup finished: <project>\" (S-F1-05).\n  It exits with code 0, harness.yaml is saved, and .hscaffold/setup.json is gone at the end.\n- Answering n (or Enter) to \"Write these files?\" prints \"Nothing was written.\" and exits 0. The folder is exactly as it was: same entries, same bytes.\n- Ctrl+C before the answer prints \"Setup cancelled. Nothing was written.\" and exits 130, with the folder as it was.\n- A run killed during the generation leaves .hscaffold/setup.json. When `hscaffold init` runs again:\n  - it prints \"Resuming a setup that stopped at step <n>.\" and \"already done, skipped\" for the steps done, before any \"Step 1 of 5\" line;\n  - it asks \"Resume the setup?\" in a terminal (with --config, no question);\n  - it runs the steps left, removes .hscaffold/setup.json, shows \"Setup finished\" and exits 0.\n  The files then equal those of an uninterrupted run: every file outside .git/, byte for byte.\n- `hscaffold init` run again on a finished setup is refused (SESetupFolderAlreadySetUpError, exit 1) and changes no file (REQ-T01-03).\n- The harness.yaml an init saved, copied into another empty folder and replayed there with `hscaffold init --config harness.yaml`, gives the same files: every file outside .git/, byte for byte.\nNames used:\n- SetupInterruption from hscaffold.modules.setup.interruptions.interruption: SetupInterruption(roots, engine_version=None, config_given=False, ...); resume() -> Optional[ExitCode]; STOPPED_LINE.\n- InitFlow from hscaffold.modules.setup.init_flows.init_flow: InitFlow(folder, version); init() -> ExitCode.\n- SetupReplay from hscaffold.modules.setup.replays.replay (T2.08): replay() -> ExitCode.\n- ScopeRoots from hscaffold.models.lifecycle.roots.roots.\n- ExitCode from hscaffold.exceptions.enums.",
    "wave": 4
  },
  {
    "id": "K12",
    "title": "READMEs and graphs of src/hscaffold/modules/setup and tests/e2e",
    "agent": "doc-writer",
    "depends_on": [
      "K11"
    ],
    "files": [
      "src/hscaffold/modules/setup/README.md",
      "src/hscaffold/modules/setup/.graphify/",
      "tests/e2e/README.md",
      "tests/e2e/.graphify/",
      "src/hscaffold/commands/README.md",
      "src/hscaffold/commands/.graphify/"
    ],
    "brief": "Update the README of src/hscaffold/modules/setup and the README of tests/e2e, with the shape of the root README given by the `readme` skill (.claude/skills/readme/): header, sections in order, prose on how it works, a Mermaid diagram, and a fresh graph drawn by `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Follow TKT-29 (docs/harness/rules/tkt-29.md).\n\nsrc/hscaffold/modules/setup/README.md: add how `hscaffold init` now runs from start to finish. Cover:\n- SetupLaunch, which resumes first, then runs InitFlow or the replay;\n- SetupInterruption, over T2.09's SetupResume, ending with SetupGeneration.finish;\n- InitFlow: the wizard, WizardConfiguration, SetupPreview and SummaryConfirmation with the edit loop, then SetupGeneration;\n- the exit codes 0, 1, 2 and 130.\nDraw the flowchart of [FL-F1-01](docs/specs/02-functional/f01-project-setup/flows/fl-f1-01-set-up-an-empty-project.md) with the resume branch of [UC-F1-09](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md). Link [BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), [BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md), [D10](docs/specs/06-decisions/product/d10-init-creates-the-harness-and-the-skeleton.md) and [D12](docs/specs/06-decisions/product/d12-wizard-and-configuration-file.md).\n\ntests/e2e/README.md: add the suite tests/e2e/inits/. Say:\n- that it runs the real console script under a pseudo-terminal (TerminalSession);\n- which acceptance criterion each file covers;\n- how to run it with `uv run pytest tests/e2e/inits -n 2`;\n- what it skips when git or uv is missing.\n\nThe container folders' READMEs (src/hscaffold/modules/README.md, src/hscaffold/README.md) belong to no task: `ticket_tree.py integrate` redraws them. Write British English, with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/modules/setup` and `python3 .claude/scripts/docs/readmes.py check --folder tests/e2e` print nothing.",
    "interface": "",
    "wave": 5
  }
]
```

</details>

## 📁 Files

- `docs/tickets/T2.13/PLAN.md`: this plan.
- `docs/tickets/T2.13/tests-evidences/.gitkeep`: placeholder so the evidence folder exists.
