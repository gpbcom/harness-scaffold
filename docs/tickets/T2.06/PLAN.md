# 🎫 T2.06 Summary and `harness.yaml` written: plan

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [🖥️ S-F1-03 Summary](../../specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md#mock-up)
- [📝 UC-F1-06 Confirm the summary and save `harness.yaml`](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md#main-flow)
- [📏 BR-F1-01](../../specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md)
- [📝 UC-F1-06](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md#alternative-flows)
- [📏 BR-F1-02](../../specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md)
- [📏 BR-F1-06](../../specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)
- [📝 UC-F1-06](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md#error-flows)
- [🗃️ E-F1-01 Harness configuration](../../specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md)
- [📜 D39](../../specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md#choice)
- [📝 UC-F1-06 Confirm the summary and save `harness.yaml`](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md)
- [📌 REQ-T01-02 `harness.yaml` validated with clear errors](../../specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md)
- [📌 REQ-T08-03 No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)
- [📌 REQ-T09-01 Rich prompts, summaries and progress bars](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md)
- [📜 D12 Wizard and configuration file, equal paths](../../specs/06-decisions/product/d12-wizard-and-configuration-file.md)
- [📜 D19 Credentials in the OS keyring, overridden by environment variables](../../specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md)
- [📜 D39 The toolchain of each language pack is chosen in the wizard](../../specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md)
- [🔌 I-T01-02 `harness.yaml` schema](../../specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md)
- [Performance](../../specs/05-non-functional/performance.md#measure)
- [Accessibility](../../specs/05-non-functional/accessibility.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T2.06 is planned as 16 tasks in two layers of work. Wave 1 has six test-writers, one per behaviour: the `languages` entry `{id, toolchain}` of the configuration model, the summary models, the atomic write of `harness.yaml`, the summary builder, the summary screen and the confirmation step. Six implementers follow, each depending on its tests:

- `LanguageConfig` in `models/config/languages/`, and the changed `HarnessConfig` (bare id or `{id, toolchain}`, `check_toolchains`, `without_default_toolchains`);
- the summary models in `models/setup/summaries/` (`SetupSummary`, `SummaryFileGroup`, `SummaryClash` and their enums);
- `HarnessConfigFile.write`, which writes to a temporary name and renames;
- `SummaryBuilder`, which lists the answers, the files grouped by pack and AI tool, harness.yaml and the clashes;
- `SummaryScreen`, the S-F1-03 view;
- `SummaryConfirmation`, the y/N/e step that writes harness.yaml only on yes and prints "Nothing was written." on no.

Four doc-writers then update the READMEs and `.graphify/` of `models/config`, `models/setup` (new), `modules/setup` and `config`. The container READMEs (`src/hscaffold`, `models`, `modules`) are left to `ticket_tree.py integrate`. No file held by T2.02 (`pyproject.toml`, `uv.lock`, the Python pack) is touched. No front end is changed, so there is no Playwright task.

## 🧐 Assumptions

- Items marked Proposed in UC-F1-06 and S-F1-03 (--dry-run, saving answers to a file after a no, temp-name-and-rename write, 'from the interview' mark, setup state file, the l action, two-second summary) are taken as written; the reviewer checks them.
- The setup state of E-F1-02 and --dry-run are not named by the roadmap row, so no criterion requires them; the state belongs to T2.07 and T2.09.
- BR-F1-04 is re-checked by UC-F1-06 before writing but is kept to T2.05's checks; the row names only BR-F1-01, BR-F1-02, BR-F1-06.
- Windows, macOS and Linux passing is judged by CI, not by this ticket.
- The old TICKET.md was set aside for the D39 replan, so it was rewritten; PROGRESS.md and tests-evidences/ already existed and were kept. check_ticket.py could not be run (no shell tool available), so TICKET.md is not machine-checked and the workflow must run it.
- The links in specs and the budget pages' #measure anchors were copied from T2.05's TICKET.md and the existing PROGRESS.md spec list. I did not verify the anchors.
- The tests of the models and of HarnessConfigFile mirror their sources (AGENT.md "Tests"). They go in tests/models/config/, tests/models/setup/ and tests/config/, beside tests/setup/, which the roadmap row names.
- D37 puts every Pydantic model under src/hscaffold/models/, so the summary models go in a new feature folder, src/hscaffold/models/setup/summaries/. The roadmap row does not name this folder.
- The temporary name and rename of UC-F1-06 (Proposed, taken as written) is built into HarnessConfigFile.write in src/hscaffold/config/. AGENT.md names HarnessConfigFile as the one class that reads and writes harness.yaml, so no second writer goes into modules/setup/. The folder is outside the row's areas, and no open ticket holds it.
- The roadmap row names neither src/hscaffold/commands/ nor the setup state, so this ticket does not wire the step into `hscaffold init`, nor add `--dry-run`, the `l` action, the offer to save the answers after a no, the setup state of E-F1-02, or the "from the interview" mark. Those belong to T2.05, T2.07, T2.08, T2.09 and T2.12. The step returns (choice, step), and the caller maps NO to exit code 0 and an SEError to its EXIT_CODE (non-zero).
- When the summary has a clash, the only answer S-F1-03 allows is `e`, so the step returns EDIT with the step of the clash's first source, without asking and without writing.
- The steps that "edit" returns to are named after the top-level harness.yaml sections they answer (SummaryStep: project, languages, git, project-management, ai-tools, modules). The wizard of T2.05 maps them to its own steps.
- The summary shows pack and AI tool ids, not display names. The tools found and missing (warnings) and the choices whose adapter is not built (skipped) are given by the caller, since the machine check belongs to T2.05.
- No module or Git host adapter lists files yet, so the file groups come from the packs' skeletons, the AI tool adapters' files and harness.yaml. SummaryGroupKind.MODULE is defined for later use.
- A toolchain equal to the pack's first declared toolchain (its default, D39) is written as a bare id when the summary is confirmed. A `{id, toolchain: default}` read from an existing file is kept as written, so a load and dump writes it back unchanged.
- check_toolchains checks only the ids present in the toolchain mapping it is given. An id no installed pack declares is the registry check's job (check_registry of I-T01-02), not this ticket's.
- BR-F1-04 is not checked again at the confirmation, as TICKET.md's assumptions say: it stays with the checks of T2.05.
- The container READMEs src/hscaffold/README.md, src/hscaffold/models/README.md and src/hscaffold/modules/README.md belong to no task: `ticket_tree.py integrate` redraws them (TKT-29).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06) | 6 of 6 |
| 2 | [K07](#k07), [K08](#k08), [K09](#k09) | 3 of 3 |
| 3 | [K10](#k10), [K13](#k13), [K14](#k14), [K16](#k16) | 4 of 4 |
| 4 | [K11](#k11) | 1 of 1 |
| 5 | [K12](#k12) | 1 of 1 |
| 6 | [K15](#k15) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: the languages entry as a bare pack id or {id, toolchain} | 🧪 test-writer | none | [K07](#k07) |
| 1 | [K02](#k02) Tests: the summary models (SetupSummary, SummaryFileGroup, SummaryClash, enums) | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K03](#k03) Tests: harness.yaml written to a temporary name and renamed | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K04](#k04) Tests: the summary built from the answers, the packs and the AI tool adapters | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K05](#k05) Tests: the S-F1-03 summary screen | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K06](#k06) Tests: confirm the summary, refuse, edit, or save harness.yaml | 🧪 test-writer | none | [K12](#k12) |
| 2 | [K07](#k07) Implement LanguageConfig and the languages entry of HarnessConfig | 🐍 implementer | [K01](#k01) | [K10](#k10), [K13](#k13), [K12](#k12) |
| 2 | [K08](#k08) Implement the summary models in models/setup/summaries | 🐍 implementer | [K02](#k02) | [K10](#k10), [K14](#k14), [K11](#k11), [K12](#k12) |
| 2 | [K09](#k09) Write harness.yaml to a temporary name and rename it | 🐍 implementer | [K03](#k03) | [K16](#k16), [K12](#k12) |
| 3 | [K10](#k10) Implement SummaryBuilder | 🐍 implementer | [K04](#k04), [K07](#k07), [K08](#k08) | [K11](#k11), [K15](#k15) |
| 3 | [K13](#k13) README of models/config: the languages entry and its toolchain | 📝 doc-writer | [K07](#k07) | none |
| 3 | [K14](#k14) README of the new models/setup package | 📝 doc-writer | [K08](#k08) | none |
| 3 | [K16](#k16) README of config: the atomic write of harness.yaml | 📝 doc-writer | [K09](#k09) | none |
| 4 | [K11](#k11) Implement SummaryScreen, the S-F1-03 view | 🐍 implementer | [K05](#k05), [K08](#k08), [K10](#k10) | [K12](#k12), [K15](#k15) |
| 5 | [K12](#k12) Implement SummaryConfirmation: y writes harness.yaml, n writes nothing, e returns to a step | 🐍 implementer | [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K11](#k11) | [K15](#k15) |
| 6 | [K15](#k15) README of modules/setup: the summary and the confirmation | 📝 doc-writer | [K10](#k10), [K11](#k11), [K12](#k12) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: the languages entry as a bare pack id or {id, toolchain}"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: the summary models (SetupSummary, SummaryFileGroup, SummaryClash, enums)"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: harness.yaml written to a temporary name and renamed"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: the summary built from the answers, the packs and the AI tool adapters"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests: the S-F1-03 summary screen"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests: confirm the summary, refuse, edit, or save harness.yaml"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K07["K07 · 🐍 implementer<br/>Implement LanguageConfig and the languages entry of HarnessConfig"]:::implementer
    K08["K08 · 🐍 implementer<br/>Implement the summary models in models/setup/summaries"]:::implementer
    K09["K09 · 🐍 implementer<br/>Write harness.yaml to a temporary name and rename it"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K10["K10 · 🐍 implementer<br/>Implement SummaryBuilder"]:::implementer
    K13["K13 · 📝 doc-writer<br/>README of models/config: the languages entry and its toolchain"]:::doc_writer
    K14["K14 · 📝 doc-writer<br/>README of the new models/setup package"]:::doc_writer
    K16["K16 · 📝 doc-writer<br/>README of config: the atomic write of harness.yaml"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K11["K11 · 🐍 implementer<br/>Implement SummaryScreen, the S-F1-03 view"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K12["K12 · 🐍 implementer<br/>Implement SummaryConfirmation: y writes harness.yaml, n writes nothing, e returns to a step"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K15["K15 · 📝 doc-writer<br/>README of modules/setup: the summary and the confirmation"]:::doc_writer
  end
  K01 --> K07
  K02 --> K08
  K03 --> K09
  K04 --> K10
  K07 --> K10
  K08 --> K10
  K07 --> K13
  K08 --> K14
  K09 --> K16
  K05 --> K11
  K08 --> K11
  K10 --> K11
  K06 --> K12
  K07 --> K12
  K08 --> K12
  K09 --> K12
  K11 --> K12
  K10 --> K15
  K11 --> K15
  K12 --> K15
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: the languages entry as a bare pack id or {id, toolchain}

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/models/config/languages/test_language_config.py`
- `tests/models/config/harness_config/test_harness_config.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/models/config/languages/test_language_config.py tests/models/config/harness_config/test_harness_config.py` loads both files. The only error allowed is an import of `hscaffold.models.config.languages` (not written yet), which the hand-off reports.

**Brief:**

Write the tests of the `languages` entry of harness.yaml before the code. Specifications: E-F1-01 (docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md), D39 (docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md), I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), BR-F1-02 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md), REQ-T01-02 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md).

1. Create `tests/models/config/languages/test_language_config.py` with one `TestLanguageConfig` class. It holds the six model tests of AGENT.md (`test_defaults`: toolchain defaults to None; `test_full_valid_construction`; `test_none_becomes_the_default`: toolchain None stays None; `test_rejects_bad_values`, parametrised over the id and toolchain with the specific exceptions; `test_rejects_unknown_keys`: `SEHarnessConfigUnknownKey`, and a key such as `token` raises `SEHarnessConfigCredential`; `test_round_trip`). Add tests that:
   - `serialize_entry` gives the bare id when toolchain is None and the mapping otherwise;
   - `check_toolchain` accepts a declared toolchain or None, and refuses an undeclared one with `SELanguageConfigUnknownToolchain` whose action names every declared toolchain (ticket criterion 8);
   - `without_default_toolchain` drops a toolchain equal to the first declared one and keeps any other.
2. Update `tests/models/config/harness_config/test_harness_config.py` (class `TestHarnessConfig`, keep its existing tests passing under the new type):
   - `config.languages == [...]` becomes `config.language_ids == [...]`;
   - `languages: [python, {id: typescript, toolchain: npm}]` loads, and `model_dump(mode="json")` gives back `["python", {"id": "typescript", "toolchain": "npm"}]` (criterion 7);
   - `{id: python, toolchain: default}` survives a round trip as a mapping;
   - a duplicate id, bare or as a mapping, is refused with `SEHarnessConfigInvalidLanguages` naming the id;
   - `check_toolchains({"python": ["default", "poetry"]})` refuses `{id: python, toolchain: maven}`, naming `default, poetry`, and ignores ids absent from the mapping;
   - `without_default_toolchains` writes Python on its default as a bare id.
No mocks; build data as dicts or YAML text. Follow AGENT.md "Tests".

Interface (the tests and the code meet on it): Module `hscaffold.models.config.languages.language_config` (file src/hscaffold/models/config/languages/language_config.py):

class LanguageConfig(HarnessSection)   # HarnessSection from hscaffold.models.config.harness_section: refuses an unknown key (SEHarnessConfigUnknownKey), a credential key (SEHarnessConfigCredential), a missing required key (SEHarnessConfigMissingKey), a non-mapping (SEHarnessConfigInvalidSection); frozen; kebab-case aliases
    SECTION: ClassVar[str] = "languages"
    id: str = Field(description=...)                                  # required; stripped; not a str or empty -> SELanguageConfigInvalidId
    toolchain: Optional[str] = Field(default=None, description=...)   # None stays None; else a stripped non-empty str, otherwise SELanguageConfigInvalidToolchain
    @field_validator("id", mode="before") def validate_id(cls, value: JsonValue) -> JsonValue
    @field_validator("toolchain", mode="before") def validate_toolchain(cls, value: JsonValue) -> JsonValue
    @model_serializer(mode="wrap") def serialize_entry(self, handler: SerializerFunctionWrapHandler) -> Union[str, Dict[str, JsonValue]]
        # toolchain None -> the bare id str; otherwise {"id": id, "toolchain": toolchain}
    def check_toolchain(self, toolchains: Sequence[str]) -> None
        # nothing when toolchain is None or in toolchains; otherwise raises SELanguageConfigUnknownToolchain, cause "Invalid languages.toolchain: {toolchain!r} for the pack {id!r}.", action "Use one of the toolchains of {id}: {', '.join(toolchains)}."
    def without_default_toolchain(self, toolchains: Sequence[str]) -> LanguageConfig
        # a copy with toolchain None when toolchains is non-empty and toolchain == toolchains[0]; otherwise self unchanged

Module `hscaffold.models.config.languages.exceptions` (re-exports with a sorted __all__, defined in language_config_exceptions.py):
    class SEInvalidLanguageConfigException(SEInvalidHarnessConfigException)   # base from hscaffold.models.config.harness_config.exceptions
    class SELanguageConfigInvalidId(SEInvalidLanguageConfigException)
    class SELanguageConfigInvalidToolchain(SEInvalidLanguageConfigException)
    class SELanguageConfigUnknownToolchain(SEInvalidLanguageConfigException)
    each built as (cause: str, action: str), exposing .cause and .action

Module `hscaffold.models.config.harness_config.harness_config`, class HarnessConfig(HarnessSection), changed:
    languages: List[LanguageConfig]   # was List[str]; field order unchanged: project, languages, git, project_management, ai_tools, modules
    @field_validator("languages", mode="before") validate_languages(cls, value: JsonValue) -> JsonValue
        # not a list -> SEHarnessConfigInvalidLanguages("Invalid languages: {value!r}.", "Give a list of the ids of the installed language packs.") (texts unchanged)
        # each item: a non-empty str -> {"id": &lt;stripped>}; a dict or a LanguageConfig -> kept for LanguageConfig; anything else (empty str, number, None, list) -> SEHarnessConfigInvalidLanguages
    @model_validator(mode="after") validate_language_ids(self) -> HarnessConfig
        # an id listed twice, bare or as a mapping -> SEHarnessConfigInvalidLanguages naming the id, action "Give each language pack id once."
    @property language_ids -> List[str]      # the ids, in order
    def check_toolchains(self, toolchains: Mapping[str, Sequence[str]]) -> None
        # check_toolchain(toolchains[id]) on each language whose id is a key; ids absent from the mapping are not checked; raises SELanguageConfigUnknownToolchain
    def without_default_toolchains(self, toolchains: Mapping[str, Sequence[str]]) -> HarnessConfig
        # a copy whose languages went through without_default_toolchain(toolchains[id]) where the id is a key; the others unchanged
YAML `languages: [python, {id: typescript, toolchain: npm}]` dumps back (model_dump(mode="json")) as ["python", {"id": "typescript", "toolchain": "npm"}]; `{id: python, toolchain: default}` stays a mapping.

### <a id="k02"></a>K02: Tests: the summary models (SetupSummary, SummaryFileGroup, SummaryClash, enums)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/models/setup/summaries/test_summary.py`
- `tests/models/setup/summaries/test_enums.py`
- `tests/models/setup/summaries/file_groups/test_summary_file_group.py`
- `tests/models/setup/summaries/clashes/test_summary_clash.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/models/setup` loads the four files. The only error allowed is an import of `hscaffold.models.setup` (not written yet), which the hand-off reports.

**Brief:**

Write the tests of the Pydantic models that hold the summary of what the setup will write, before the code. Specifications: UC-F1-06 (docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md, main flow steps 1 and 2, error flow 1), S-F1-03 (docs/specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md, Prompts and fields, States), BR-F1-01 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md). The models follow D37 (models under `src/hscaffold/models/`, never logging) and AGENT.md "Pydantic models".

- `test_summary.py`: `TestSetupSummary` with the six model tests (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values` parametrised with each field's exception, `test_rejects_unknown_keys`, `test_round_trip`). Also test `file_count`, `folders` (distinct parent folders, sorted, `.` for a root file) and `is_clashing`.
- `test_enums.py`: one `TestEnums` class, covering the members and kebab-case values of `SummaryChoice`, `SummaryGroupKind` and `SummaryStep`.
- `file_groups/test_summary_file_group.py`: `TestSummaryFileGroup` with the six tests. Refused paths: an absolute path, `..`, a backslash, an empty path, a duplicate.
- `clashes/test_summary_clash.py`: `TestSummaryClash` with the six tests. Fewer than two distinct sources is refused, and so are no steps or duplicate steps.
Use `pytest.raises(<specific exception>)` and no mocks.

Interface (the tests and the code meet on it): Module `hscaffold.models.setup.summaries.enums` (enums sorted by name, each @unique StrEnum):
    class SummaryChoice(StrEnum): EDIT = "edit"; NO = "no"; YES = "yes"
    class SummaryGroupKind(StrEnum): AI_TOOL = "ai-tool"; HARNESS = "harness"; MODULE = "module"; SKELETON = "skeleton"
    class SummaryStep(StrEnum): AI_TOOLS = "ai-tools"; GIT = "git"; LANGUAGES = "languages"; MODULES = "modules"; PROJECT = "project"; PROJECT_MANAGEMENT = "project-management"

Module `hscaffold.models.setup.summaries.file_groups.summary_file_group`:
    class SummaryFileGroup(BaseModel)   # model_config = ConfigDict(extra="forbid", frozen=True); an unknown key raises pydantic ValidationError
        kind: SummaryGroupKind                 # a SummaryGroupKind or its value, else SESummaryFileGroupInvalidKind
        source: str                            # pack id, AI tool id or "harness"; stripped, non-empty, else SESummaryFileGroupInvalidSource
        step: SummaryStep                      # the wizard step that chose the source, else SESummaryFileGroupInvalidStep
        paths: List[str] = Field(default_factory=list)   # None -> []; each a stripped, non-empty, relative POSIX path: no leading "/", no "\\", no ".." part, no duplicate; else SESummaryFileGroupInvalidPaths
        validators: validate_kind, validate_source, validate_step, validate_paths (field_validator, mode="before", (cls, value: JsonValue) -> JsonValue)
Module `hscaffold.models.setup.summaries.file_groups.exceptions` (from summary_file_group_exceptions.py):
    SEInvalidSummaryFileGroupException(SEInvalidModelException); SESummaryFileGroupInvalidKind, SESummaryFileGroupInvalidPaths, SESummaryFileGroupInvalidSource, SESummaryFileGroupInvalidStep (each subclass of the base), built as (cause: str, action: str)

Module `hscaffold.models.setup.summaries.clashes.summary_clash`:
    class SummaryClash(BaseModel)   # extra="forbid", frozen=True
        path: str                  # the file claimed twice; stripped, non-empty, relative POSIX, else SESummaryClashInvalidPath
        sources: List[str]         # at least two distinct, non-empty sources, in the order they claimed it, else SESummaryClashInvalidSources
        steps: List[SummaryStep]   # at least one, distinct, in the order of the sources, else SESummaryClashInvalidSteps
Module `hscaffold.models.setup.summaries.clashes.exceptions` (from summary_clash_exceptions.py):
    SEInvalidSummaryClashException(SEInvalidModelException); SESummaryClashInvalidPath, SESummaryClashInvalidSources, SESummaryClashInvalidSteps

Module `hscaffold.models.setup.summaries.summary`:
    class SetupSummary(BaseModel)   # extra="forbid", frozen=True
        folder: str                                        # the project folder; stripped, non-empty, else SESetupSummaryInvalidFolder
        answers: Dict[str, str] = Field(default_factory=dict)       # harness.yaml top-level key -> answer line, in file order; None -> {}; an empty key or value -> SESetupSummaryInvalidAnswers
        groups: List[SummaryFileGroup] = Field(default_factory=list)  # None -> []; not a list -> SESetupSummaryInvalidGroups
        clashes: List[SummaryClash] = Field(default_factory=list)     # None -> []; not a list -> SESetupSummaryInvalidClashes
        skipped: List[str] = Field(default_factory=list)   # None -> []; an empty item -> SESetupSummaryInvalidSkipped
        warnings: List[str] = Field(default_factory=list)  # None -> []; an empty item -> SESetupSummaryInvalidWarnings
        @property file_count -> int            # sum of len(group.paths)
        @property folders -> List[str]         # sorted distinct PurePosixPath(path).parent of every path, "." for a root file
        @property is_clashing -> bool          # bool(clashes)
Module `hscaffold.models.setup.summaries.exceptions` (from setup_summary_exceptions.py):
    SEInvalidSetupSummaryException(SEInvalidModelException); SESetupSummaryInvalidAnswers, SESetupSummaryInvalidClashes, SESetupSummaryInvalidFolder, SESetupSummaryInvalidGroups, SESetupSummaryInvalidSkipped, SESetupSummaryInvalidWarnings
SEInvalidModelException is from hscaffold.exceptions.

### <a id="k03"></a>K03: Tests: harness.yaml written to a temporary name and renamed

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/config/test_harness_config_file.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/config/test_harness_config_file.py` loads with no error.

**Brief:**

Add to `tests/config/test_harness_config_file.py` (keep its one `TestHarnessConfigFile` class and its existing tests) the tests of an atomic write of harness.yaml. Specifications: UC-F1-06 error flow 5 (docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md#error-flows), BR-F1-01 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), BR-F1-06 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md), I-T01-02 dump (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md).

Tests, with `tmp_path`:
- A write leaves exactly `harness.yaml` in the folder (no temporary file), with the bytes of `dump(config)` and LF line ends.
- A write over an existing harness.yaml replaces it whole.
- When the target path is an existing folder, `SEHarnessFileUnwritable` is raised, its cause names the path, the folder is left as it was, and no temporary file is left beside it.
- When the parent folder does not exist, `SEHarnessFileUnwritable` is raised.
- A model holding a credential key raises `SEHarnessConfigCredential`, and nothing at all is written: no file and no temporary file.
- `SEHarnessFileUnwritable.EXIT_CODE` is not `ExitCode.SUCCESS`.
- A file with `languages: [python, {id: typescript, toolchain: npm}]` loads, and `dump(load(path))` equals the file's text (criterion 3).
Adjust any existing assertion on the old cause text `Cannot write {path}.` to the pinned text. No mocks: make the failures with real paths.

Interface (the tests and the code meet on it): Module `hscaffold.config.harness_config_file`, class HarnessConfigFile (existing; signatures unchanged):
    def __init__(self, logger: Optional[Logger] = None) -> None
    def load(self, path: Path) -> HarnessConfig
    def validate(self, data: JsonValue) -> HarnessConfig
    def dump(self, config: HarnessSection) -> str      # raises SEHarnessConfigCredential before rendering a credential key
    def write(self, config: HarnessSection, path: Path) -> None   # changed behaviour:
        1. text = self.dump(config); a credential raises SEHarnessConfigCredential and nothing is created
        2. the text is written (UTF-8, newline="\n") to a temporary file in path.parent whose name starts with f".{path.name}." and ends with ".tmp", then moved onto path with os.replace
        3. on OSError at any point, the temporary file is removed if it exists and SEHarnessFileUnwritable is raised, cause f"Cannot write {path}: {reason}." (reason = error.strerror, or type(error).__name__ when it has none), action "Check that the folder exists and that you may write to it."; an existing path is left as it was
        4. on success the folder holds path and no temporary file
    new private helper allowed: def _replace(self, text: str, path: Path) -> None
Exceptions: SEHarnessFileUnwritable(SEHarnessFileError(SEError)) from hscaffold.config.exceptions, EXIT_CODE inherited from SEError (ExitCode.FAILURE); SEHarnessConfigCredential from hscaffold.models.config.harness_config.exceptions; ExitCode from hscaffold.exceptions.enums.

### <a id="k04"></a>K04: Tests: the summary built from the answers, the packs and the AI tool adapters

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/setup/summaries/test_summary_builder.py`
- `tests/setup/summaries/stand_in_pack.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/setup/summaries/test_summary_builder.py` loads. The only error allowed is an import of `hscaffold.modules.setup.summaries.summary_builder` or `hscaffold.models.setup` (not written yet), which the hand-off reports.

**Brief:**

Write the tests of `SummaryBuilder` before the code. Specifications: UC-F1-06 main flow step 1, alternative and error flow 1 (docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md), S-F1-03 (docs/specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md), BR-F1-01 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), D39 (docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md), REQ-T09-01 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md), performance budget (docs/specs/05-non-functional/performance.md).

- `tests/setup/summaries/stand_in_pack.py` holds one class, `StandInPack(LanguagePack)`, a real subclass of `hscaffold.packs.language_pack.LanguagePack`. Its constructor takes a pack id, its toolchains and its skeleton target paths. It implements every abstract method simply: `describe()` returns a `PackDescription`, and `skeleton()` returns `SkeletonFile`s. Read `src/hscaffold/packs/language_pack.py` and the T2.01 models for the abstract methods. No `unittest.mock`.
- `tests/setup/summaries/test_summary_builder.py` holds one `TestSummaryBuilder` class. For the AI tools, use the real first-party adapters of `src/hscaffold/adapters/ai/` (for example the Claude Code adapter), instantiated directly. Tests:
  - `toolchains` maps each pack id to its toolchains, the default first;
  - `pack_group` lists the skeleton target paths under kind `skeleton`, step `languages`;
  - `ai_tool_group` lists `adapter.files(config, scope)` paths under kind `ai-tool`, step `ai-tools`;
  - `build` puts the answers in file order, the languages line shows `typescript (npm)` for a non-default toolchain, and the harness group (`harness.yaml`) comes last;
  - every file to write is listed and `file_count` matches (criterion 1);
  - two groups claiming the same path give one `SummaryClash` naming the path and both sources, with the step of each (criterion 9);
  - `build` creates nothing in `folder` (list `tmp_path` before and after);
  - two stand-in packs and four AI adapters build in under 2 seconds.

Interface (the tests and the code meet on it): Module `hscaffold.modules.setup.summaries.summary_builder` (file src/hscaffold/modules/setup/summaries/summary_builder.py):

ReaderT = TypeVar("ReaderT", bound=AgentOutputReader)   # AgentOutputReader from hscaffold.adapters.ai.agent_output

class SummaryBuilder:
    HARNESS_FILE: ClassVar[str] = "harness.yaml"
    HARNESS_SOURCE: ClassVar[str] = "harness"
    def __init__(self, logger: Optional[Logger] = None) -> None
    def toolchains(self, packs: Sequence[LanguagePack]) -> Dict[str, List[str]]
        # {pack.describe().id: list(pack.describe().toolchains)}
    def pack_group(self, pack: LanguagePack, config: HarnessConfig, folders: Sequence[str]) -> SummaryFileGroup
        # kind SummaryGroupKind.SKELETON, source pack.describe().id, step SummaryStep.LANGUAGES, paths [f.target_path for f in pack.skeleton(config, folders)]
    def ai_tool_group(self, adapter: AiToolAdapter[ReaderT], tool: AiToolConfig, config: HarnessConfig) -> SummaryFileGroup
        # kind SummaryGroupKind.AI_TOOL, source tool.id.value, step SummaryStep.AI_TOOLS, paths [spec.path for spec in adapter.files(config, tool.scope)]
    def build(self, config: HarnessConfig, folder: Path, groups: Sequence[SummaryFileGroup], skipped: Sequence[str] = (), warnings: Sequence[str] = ()) -> SetupSummary
        # folder=str(folder); answers, in this order:
        #   "project" -> config.project.name
        #   "languages" -> ", ".join(id, or f"{id} ({toolchain})" when toolchain is not None), or "none"
        #   "git" -> f"{host}, main: {main_branch}, development: {development_branch}"
        #   "project-management" -> the tool value
        #   "ai-tools" -> ", ".join(f"{id} ({scope})"), or "none"
        #   "modules" -> "on: &lt;names on, comma-separated>; off: &lt;names off, or none>"
        # groups: the given groups in order, then SummaryFileGroup(kind=HARNESS, source="harness", step=SummaryStep.PROJECT, paths=["harness.yaml"])
        # clashes: one SummaryClash per path claimed by two or more groups, in first-claim order: sources in group order, steps distinct in group order
        # skipped, warnings copied; reads and writes nothing on disk
Types used: LanguagePack (hscaffold.packs.language_pack: describe() -> PackDescription with id, toolchains; skeleton(config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile] with target_path); AiToolAdapter (hscaffold.adapters.ai.ai_tool: files(config: HarnessConfig, scope: AiToolScope) -> List[FileSpec] with path); AiToolConfig (hscaffold.models.config.ai_tools.ai_tool_config: id: AiToolId, scope: AiToolScope); HarnessConfig (hscaffold.models.config.harness_config.harness_config, languages: List[LanguageConfig] with id and toolchain: Optional[str]); SummaryFileGroup(kind, source, step, paths) from hscaffold.models.setup.summaries.file_groups.summary_file_group; SummaryClash(path, sources, steps) from hscaffold.models.setup.summaries.clashes.summary_clash; SetupSummary(folder, answers, groups, clashes, skipped, warnings; file_count, folders, is_clashing) from hscaffold.models.setup.summaries.summary; SummaryGroupKind, SummaryStep from hscaffold.models.setup.summaries.enums.

### <a id="k05"></a>K05: Tests: the S-F1-03 summary screen

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/setup/summaries/screens/test_summary_screen.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/setup/summaries/screens/test_summary_screen.py` loads. The only error allowed is an import of `hscaffold.modules.setup.summaries.screens.summary_screen` or `hscaffold.models.setup` (not written yet), which the hand-off reports.

**Brief:**

Write the tests of `SummaryScreen`, the terminal view of S-F1-03, before the code. Specifications: S-F1-03 (docs/specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md: mock-up, prompts and fields, States, Narrow terminals and plain output, Accessibility), UC-F1-06 main flow steps 1 and 2 (docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md), REQ-T09-01 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md), accessibility budget (docs/specs/05-non-functional/accessibility.md).

One `TestSummaryScreen` class. Build a real `TerminalConsole` from `hscaffold.terminal.consoles.console` on a `ModeProbe(environment=..., stdout=io.StringIO(), plain=True)` (see tests/terminal/ for how other tests capture output), and a `SetupSummary` built directly. Assert on the captured text:
- every answer line, with its label;
- `Will write <n> files in <m> folders`;
- one line per group with its source, its count and its first paths, plus `...` when there are more than three;
- each skipped item and each warning (the warning carries the theme's warn word in plain output);
- a clash line naming the path and both sources, followed by the next-step action;
- in plain mode (NO_COLOR) the output holds no `\x1b`;
- displaying writes no file (tmp_path unchanged).
No mocks.

Interface (the tests and the code meet on it): Module `hscaffold.modules.setup.summaries.screens.summary_screen` (file src/hscaffold/modules/setup/summaries/screens/summary_screen.py):

class SummaryScreen(TerminalView[SetupSummary]):   # TerminalView from hscaffold.terminal.views.view (console: TerminalConsole, logger)
    COMMAND: ClassVar[str] = "init"
    TITLE: ClassVar[str] = "Summary"
    LABELS: ClassVar[Dict[str, str]] = {"project": "Project", "languages": "Languages", "git": "Git host", "project-management": "Management", "ai-tools": "AI tools", "modules": "Modules"}
    PATHS_SHOWN: ClassVar[int] = 3
    CLASH_ACTION: ClassVar[str] = "Choose one source for it or change the answers of the step that chose them."
    def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
    def display(self, summary: SetupSummary) -> None, in this order:
        1. console.header(COMMAND, TITLE), then console.text(f"Folder {summary.folder}")
        2. console.table([(LABELS.get(key, key), value) for key, value in summary.answers.items()], ("Answer", "Value"))
        3. console.text(f"Will write {summary.file_count} files in {len(summary.folders)} folders")
        4. per group, console.text(f"{group.source}  {count label}  {first PATHS_SHOWN paths joined by ', '}" + " ..." when the group has more than PATHS_SHOWN paths); count label "1 file" or "&lt;n> files"
        5. per skipped item, console.line(LineKind.SKIPPED, item)
        6. per warning, console.line(LineKind.WARNING, warning)
        7. per clash, console.line(LineKind.FAILED, f"{' and '.join(clash.sources)} both write {clash.path}"), then once console.line(LineKind.NEXT_STEP, CLASH_ACTION) when there is a clash
    Prints only through the console, asks nothing, writes no file.
Types: TerminalConsole (hscaffold.terminal.consoles.console: header(command, title), text(text, role=None), line(kind: LineKind, text), table(rows, headers)); LineKind (hscaffold.terminal.themes.enums: DONE, FAILED, INFORMATION, NEXT_STEP, REFUSED, RUNNING, SKIPPED, WAITING, WARNING); ModeProbe (hscaffold.terminal.modes.mode: ModeProbe(environment=None, stdout=None, stdin=None, plain=False, non_interactive=False)); SetupSummary from hscaffold.models.setup.summaries.summary (folder: str, answers: Dict[str, str], groups: List[SummaryFileGroup(kind, source, step, paths)], clashes: List[SummaryClash(path, sources, steps)], skipped: List[str], warnings: List[str]; file_count, folders, is_clashing).

### <a id="k06"></a>K06: Tests: confirm the summary, refuse, edit, or save harness.yaml

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/setup/confirmations/test_confirmation.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/setup/confirmations/test_confirmation.py` loads. The only error allowed is an import of `hscaffold.modules.setup.confirmations.confirmation`, `hscaffold.models.setup` or `hscaffold.models.config.languages` (not written yet), which the hand-off reports.

**Brief:**

Write the tests of `SummaryConfirmation`, the UC-F1-06 step, before the code. Specifications: UC-F1-06 (docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md), S-F1-03 Actions (docs/specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md), BR-F1-01 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), BR-F1-02 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md), BR-F1-06 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md), REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md), D12 (docs/specs/06-decisions/product/d12-wizard-and-configuration-file.md), D19 (docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md), D39 (docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md).

One `TestSummaryConfirmation` class, with `tmp_path` as the project folder. Use a real `TerminalConsole` on a `ModeProbe` with a scripted `io.StringIO` stdin and a captured stdout that counts as interactive (see tests/terminal/ for how prompts are scripted). Build the `HarnessConfig` and the `SetupSummary` directly. Use a parametrised case where the toolchains matter.
- Criterion 1: after display and before the answer the folder is unchanged (cover this through the no path).
- Criterion 2: `n` or an empty line returns `(SummaryChoice.NO, None)`, prints `Nothing was written.`, and leaves tmp_path empty.
- Criterion 3: `y` returns `(SummaryChoice.YES, None)` and writes `harness.yaml`; `HarnessConfigFile().load` loads it and `dump(load(path))` equals its text.
- Criterion 4: no key at any depth of the written YAML is one that `HarnessSection.is_credential` flags.
- Criterion 5: `e`, then a step name, returns `(SummaryChoice.EDIT, <that step>)` and writes nothing.
- Criterion 6: when the summary's folder is a path whose `harness.yaml` is an existing folder, `SEHarnessFileUnwritable` is raised naming the path, and no partly written or temporary file is left.
- Criterion 7: Python on `default` and TypeScript on `npm`, with toolchains `{"python": ["default", "poetry"], "typescript": ["default", "npm", "jest"]}`, write `languages` as `python` and `{id: typescript, toolchain: npm}`.
- Criterion 8: an undeclared toolchain raises `SELanguageConfigUnknownToolchain` naming the pack's toolchains, before anything is shown or written.
- Criterion 9: a summary with a clash returns `(SummaryChoice.EDIT, <first step of the clash>)` without reading any answer, and writes nothing.
- A non-interactive console raises `SETerminalNonInteractiveError` and writes nothing.
No mocks.

Interface (the tests and the code meet on it): Module `hscaffold.modules.setup.confirmations.confirmation` (file src/hscaffold/modules/setup/confirmations/confirmation.py):

class SummaryConfirmation:
    HARNESS_FILE: ClassVar[str] = "harness.yaml"
    QUESTION: ClassVar[str] = "Write these files? y yes, n no, e edit an answer, default n"
    STEP_QUESTION: ClassVar[str] = "Which step do you want to change?"
    ANSWER_FROM: ClassVar[str] = "--config harness.yaml"
    NOTHING_WRITTEN: ClassVar[str] = "Nothing was written."
    KEYS: ClassVar[Dict[str, SummaryChoice]] = {"y": SummaryChoice.YES, "n": SummaryChoice.NO, "e": SummaryChoice.EDIT}
    def __init__(self, console: Optional[TerminalConsole] = None, screen: Optional[SummaryScreen] = None, config_file: Optional[HarnessConfigFile] = None, logger: Optional[Logger] = None) -> None
        # console defaults to TerminalConsole(); screen to SummaryScreen(self.console); config_file to HarnessConfigFile()
    def ask(self) -> SummaryChoice
        # ChoicePrompt(console, QUESTION, ANSWER_FROM, ["y", "n", "e"], default="n").ask() mapped through KEYS; an empty line is NO
    def ask_step(self) -> SummaryStep
        # ChoicePrompt(console, STEP_QUESTION, ANSWER_FROM, [step.value for step in SummaryStep]).ask() -> SummaryStep(value)
    def confirm(self, summary: SetupSummary, config: HarnessConfig, toolchains: Mapping[str, Sequence[str]]) -> Tuple[SummaryChoice, Optional[SummaryStep]]
        1. config.check_toolchains(toolchains); SELanguageConfigUnknownToolchain is logged at ERROR and re-raised before anything is shown or written
        2. self.screen.display(summary)
        3. summary.is_clashing -> returns (SummaryChoice.EDIT, summary.clashes[0].steps[0]) without asking; nothing written
        4. self.ask():
           NO   -> console.line(LineKind.INFORMATION, NOTHING_WRITTEN); returns (SummaryChoice.NO, None)
           EDIT -> returns (SummaryChoice.EDIT, self.ask_step()); nothing written
           YES  -> path = Path(summary.folder) / HARNESS_FILE; self.config_file.write(config.without_default_toolchains(toolchains), path); console.line(LineKind.DONE, f"Wrote {path}."); returns (SummaryChoice.YES, None)
        Raises: SELanguageConfigUnknownToolchain; SEHarnessFileUnwritable and SEHarnessConfigCredential from write (logged at ERROR, re-raised, EXIT_CODE ExitCode.FAILURE for the first); SETerminalNonInteractiveError when nobody can answer
Types: ChoicePrompt (hscaffold.terminal.prompts.choices.prompt_choice: ChoicePrompt(console, question, answer_from, choices, default=None, help_text=None)); TerminalConsole, ModeProbe, LineKind as in hscaffold.terminal; SETerminalNonInteractiveError from hscaffold.terminal.exceptions; SummaryScreen from hscaffold.modules.setup.summaries.screens.summary_screen (display(summary: SetupSummary) -> None); HarnessConfigFile from hscaffold.config.harness_config_file (load(path) -> HarnessConfig, dump(config) -> str, write(config, path) -> None, atomic); SEHarnessFileUnwritable from hscaffold.config.exceptions; HarnessConfig with check_toolchains(toolchains: Mapping[str, Sequence[str]]) -> None and without_default_toolchains(toolchains) -> HarnessConfig; SELanguageConfigUnknownToolchain from hscaffold.models.config.languages.exceptions; HarnessSection.is_credential(key: str) -> bool from hscaffold.models.config.harness_section; SetupSummary from hscaffold.models.setup.summaries.summary; SummaryClash(path, sources, steps) from hscaffold.models.setup.summaries.clashes.summary_clash; SummaryChoice (EDIT "edit", NO "no", YES "yes") and SummaryStep (AI_TOOLS "ai-tools", GIT "git", LANGUAGES "languages", MODULES "modules", PROJECT "project", PROJECT_MANAGEMENT "project-management") from hscaffold.models.setup.summaries.enums.

### <a id="k07"></a>K07: Implement LanguageConfig and the languages entry of HarnessConfig

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K10](#k10), [K13](#k13), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/models/config/languages/__init__.py`
- `src/hscaffold/models/config/languages/language_config.py`
- `src/hscaffold/models/config/languages/exceptions/__init__.py`
- `src/hscaffold/models/config/languages/exceptions/language_config_exceptions.py`
- `src/hscaffold/models/config/harness_config/harness_config.py`

**Done when:** `uv run pytest tests/models/config tests/config -n 2` and `uv run pytest tests/conventions -n 2` pass; `uv run ruff check src/hscaffold/models/config` and `uv run mypy src/hscaffold` report nothing.

**Brief:**

Make the configuration model accept a `languages` entry that is either a bare pack id or `{id, toolchain}`. Write a bare id back when there is no toolchain. Refuse a toolchain its pack does not declare, naming the pack's toolchains. Specifications: E-F1-01 (docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md), D39 (docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md#choice), I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), BR-F1-02 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md), REQ-T01-02 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md), Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).

Create the entity folder `src/hscaffold/models/config/languages/` on the pattern of `ai_tools/`: `language_config.py`, and `exceptions/` with `language_config_exceptions.py` (base first) and an `__init__.py` that re-exports with a sorted `__all__`. Change `HarnessConfig.languages` as the interface says, keeping the existing texts of its non-list refusal.

Rules (D37, AGENT.md "Pydantic models"):
- models import only `hscaffold.models` and `hscaffold.exceptions`, never log, and have no `@classmethod`;
- every field has a `Field(description=...)` and a `validate_<field>` (mode="before") that raises its own exception;
- Google docstrings with every attribute listed, and British English;
- messages are written as AGENT.md "Messages" says.
Nothing in `src/` reads `HarnessConfig.languages` as strings today. Do not touch files held by T2.02 (`src/hscaffold/packs/python/`, `pyproject.toml`, `uv.lock`). Run the convention tests.

Interface (the tests and the code meet on it): Module `hscaffold.models.config.languages.language_config` (file src/hscaffold/models/config/languages/language_config.py):

class LanguageConfig(HarnessSection)   # HarnessSection from hscaffold.models.config.harness_section: refuses an unknown key (SEHarnessConfigUnknownKey), a credential key (SEHarnessConfigCredential), a missing required key (SEHarnessConfigMissingKey), a non-mapping (SEHarnessConfigInvalidSection); frozen; kebab-case aliases
    SECTION: ClassVar[str] = "languages"
    id: str = Field(description=...)                                  # required; stripped; not a str or empty -> SELanguageConfigInvalidId
    toolchain: Optional[str] = Field(default=None, description=...)   # None stays None; else a stripped non-empty str, otherwise SELanguageConfigInvalidToolchain
    @field_validator("id", mode="before") def validate_id(cls, value: JsonValue) -> JsonValue
    @field_validator("toolchain", mode="before") def validate_toolchain(cls, value: JsonValue) -> JsonValue
    @model_serializer(mode="wrap") def serialize_entry(self, handler: SerializerFunctionWrapHandler) -> Union[str, Dict[str, JsonValue]]
        # toolchain None -> the bare id str; otherwise {"id": id, "toolchain": toolchain}
    def check_toolchain(self, toolchains: Sequence[str]) -> None
        # nothing when toolchain is None or in toolchains; otherwise raises SELanguageConfigUnknownToolchain, cause "Invalid languages.toolchain: {toolchain!r} for the pack {id!r}.", action "Use one of the toolchains of {id}: {', '.join(toolchains)}."
    def without_default_toolchain(self, toolchains: Sequence[str]) -> LanguageConfig
        # a copy with toolchain None when toolchains is non-empty and toolchain == toolchains[0]; otherwise self unchanged

Module `hscaffold.models.config.languages.exceptions` (re-exports with a sorted __all__, defined in language_config_exceptions.py):
    class SEInvalidLanguageConfigException(SEInvalidHarnessConfigException)   # base from hscaffold.models.config.harness_config.exceptions
    class SELanguageConfigInvalidId(SEInvalidLanguageConfigException)
    class SELanguageConfigInvalidToolchain(SEInvalidLanguageConfigException)
    class SELanguageConfigUnknownToolchain(SEInvalidLanguageConfigException)
    each built as (cause: str, action: str), exposing .cause and .action

Module `hscaffold.models.config.harness_config.harness_config`, class HarnessConfig(HarnessSection), changed:
    languages: List[LanguageConfig]   # was List[str]; field order unchanged: project, languages, git, project_management, ai_tools, modules
    @field_validator("languages", mode="before") validate_languages(cls, value: JsonValue) -> JsonValue
        # not a list -> SEHarnessConfigInvalidLanguages("Invalid languages: {value!r}.", "Give a list of the ids of the installed language packs.") (texts unchanged)
        # each item: a non-empty str -> {"id": &lt;stripped>}; a dict or a LanguageConfig -> kept for LanguageConfig; anything else (empty str, number, None, list) -> SEHarnessConfigInvalidLanguages
    @model_validator(mode="after") validate_language_ids(self) -> HarnessConfig
        # an id listed twice, bare or as a mapping -> SEHarnessConfigInvalidLanguages naming the id, action "Give each language pack id once."
    @property language_ids -> List[str]      # the ids, in order
    def check_toolchains(self, toolchains: Mapping[str, Sequence[str]]) -> None
        # check_toolchain(toolchains[id]) on each language whose id is a key; ids absent from the mapping are not checked; raises SELanguageConfigUnknownToolchain
    def without_default_toolchains(self, toolchains: Mapping[str, Sequence[str]]) -> HarnessConfig
        # a copy whose languages went through without_default_toolchain(toolchains[id]) where the id is a key; the others unchanged
YAML `languages: [python, {id: typescript, toolchain: npm}]` dumps back (model_dump(mode="json")) as ["python", {"id": "typescript", "toolchain": "npm"}]; `{id: python, toolchain: default}` stays a mapping.

### <a id="k08"></a>K08: Implement the summary models in models/setup/summaries

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K10](#k10), [K14](#k14), [K11](#k11), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/models/setup/__init__.py`
- `src/hscaffold/models/setup/summaries/__init__.py`
- `src/hscaffold/models/setup/summaries/enums.py`
- `src/hscaffold/models/setup/summaries/summary.py`
- `src/hscaffold/models/setup/summaries/exceptions/__init__.py`
- `src/hscaffold/models/setup/summaries/exceptions/setup_summary_exceptions.py`
- `src/hscaffold/models/setup/summaries/file_groups/__init__.py`
- `src/hscaffold/models/setup/summaries/file_groups/summary_file_group.py`
- `src/hscaffold/models/setup/summaries/file_groups/exceptions/__init__.py`
- `src/hscaffold/models/setup/summaries/file_groups/exceptions/summary_file_group_exceptions.py`
- `src/hscaffold/models/setup/summaries/clashes/__init__.py`
- `src/hscaffold/models/setup/summaries/clashes/summary_clash.py`
- `src/hscaffold/models/setup/summaries/clashes/exceptions/__init__.py`
- `src/hscaffold/models/setup/summaries/clashes/exceptions/summary_clash_exceptions.py`

**Done when:** `uv run pytest tests/models/setup -n 2` and `uv run pytest tests/conventions -n 2` pass; `uv run ruff check src/hscaffold/models/setup` and `uv run mypy src/hscaffold` report nothing.

**Brief:**

Create the Pydantic models that hold the summary of what `hscaffold init` will write: the answers, the files grouped by source, the clashes, the skipped choices and the warnings. Specifications: UC-F1-06 (docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md), S-F1-03 (docs/specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md), BR-F1-01 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).

The new feature folder is `src/hscaffold/models/setup/`, with one entity folder, `summaries/`. Its parts are in the sub-folders `file_groups/` and `clashes/`, and every file name starts with `summary` or `setup_summary` (the entity-folder rule of tests/conventions).

Follow D37 and AGENT.md "Pydantic models", "Exceptions" and "Data and enums":
- `ConfigDict(extra="forbid", frozen=True)`;
- every field has a `Field(description=...)` and a `validate_<field>` (mode="before") raising its own exception;
- `None` becomes the default;
- strings are stripped and an empty one is refused;
- enums are @unique StrEnums with kebab-case values, sorted by name in `enums.py`, members listed under `Attributes:`;
- exceptions are grouped per model, base first, re-exported by each `exceptions/__init__.py` with a sorted `__all__`;
- the models import only `hscaffold.models` and `hscaffold.exceptions`, never log, and have no @classmethod;
- Google docstrings, British English.

Interface (the tests and the code meet on it): Module `hscaffold.models.setup.summaries.enums` (enums sorted by name, each @unique StrEnum):
    class SummaryChoice(StrEnum): EDIT = "edit"; NO = "no"; YES = "yes"
    class SummaryGroupKind(StrEnum): AI_TOOL = "ai-tool"; HARNESS = "harness"; MODULE = "module"; SKELETON = "skeleton"
    class SummaryStep(StrEnum): AI_TOOLS = "ai-tools"; GIT = "git"; LANGUAGES = "languages"; MODULES = "modules"; PROJECT = "project"; PROJECT_MANAGEMENT = "project-management"

Module `hscaffold.models.setup.summaries.file_groups.summary_file_group`:
    class SummaryFileGroup(BaseModel)   # model_config = ConfigDict(extra="forbid", frozen=True); an unknown key raises pydantic ValidationError
        kind: SummaryGroupKind                 # a SummaryGroupKind or its value, else SESummaryFileGroupInvalidKind
        source: str                            # pack id, AI tool id or "harness"; stripped, non-empty, else SESummaryFileGroupInvalidSource
        step: SummaryStep                      # the wizard step that chose the source, else SESummaryFileGroupInvalidStep
        paths: List[str] = Field(default_factory=list)   # None -> []; each a stripped, non-empty, relative POSIX path: no leading "/", no "\\", no ".." part, no duplicate; else SESummaryFileGroupInvalidPaths
        validators: validate_kind, validate_source, validate_step, validate_paths (field_validator, mode="before", (cls, value: JsonValue) -> JsonValue)
Module `hscaffold.models.setup.summaries.file_groups.exceptions` (from summary_file_group_exceptions.py):
    SEInvalidSummaryFileGroupException(SEInvalidModelException); SESummaryFileGroupInvalidKind, SESummaryFileGroupInvalidPaths, SESummaryFileGroupInvalidSource, SESummaryFileGroupInvalidStep (each subclass of the base), built as (cause: str, action: str)

Module `hscaffold.models.setup.summaries.clashes.summary_clash`:
    class SummaryClash(BaseModel)   # extra="forbid", frozen=True
        path: str                  # the file claimed twice; stripped, non-empty, relative POSIX, else SESummaryClashInvalidPath
        sources: List[str]         # at least two distinct, non-empty sources, in the order they claimed it, else SESummaryClashInvalidSources
        steps: List[SummaryStep]   # at least one, distinct, in the order of the sources, else SESummaryClashInvalidSteps
Module `hscaffold.models.setup.summaries.clashes.exceptions` (from summary_clash_exceptions.py):
    SEInvalidSummaryClashException(SEInvalidModelException); SESummaryClashInvalidPath, SESummaryClashInvalidSources, SESummaryClashInvalidSteps

Module `hscaffold.models.setup.summaries.summary`:
    class SetupSummary(BaseModel)   # extra="forbid", frozen=True
        folder: str                                        # the project folder; stripped, non-empty, else SESetupSummaryInvalidFolder
        answers: Dict[str, str] = Field(default_factory=dict)       # harness.yaml top-level key -> answer line, in file order; None -> {}; an empty key or value -> SESetupSummaryInvalidAnswers
        groups: List[SummaryFileGroup] = Field(default_factory=list)  # None -> []; not a list -> SESetupSummaryInvalidGroups
        clashes: List[SummaryClash] = Field(default_factory=list)     # None -> []; not a list -> SESetupSummaryInvalidClashes
        skipped: List[str] = Field(default_factory=list)   # None -> []; an empty item -> SESetupSummaryInvalidSkipped
        warnings: List[str] = Field(default_factory=list)  # None -> []; an empty item -> SESetupSummaryInvalidWarnings
        @property file_count -> int            # sum of len(group.paths)
        @property folders -> List[str]         # sorted distinct PurePosixPath(path).parent of every path, "." for a root file
        @property is_clashing -> bool          # bool(clashes)
Module `hscaffold.models.setup.summaries.exceptions` (from setup_summary_exceptions.py):
    SEInvalidSetupSummaryException(SEInvalidModelException); SESetupSummaryInvalidAnswers, SESetupSummaryInvalidClashes, SESetupSummaryInvalidFolder, SESetupSummaryInvalidGroups, SESetupSummaryInvalidSkipped, SESetupSummaryInvalidWarnings
SEInvalidModelException is from hscaffold.exceptions.

### <a id="k09"></a>K09: Write harness.yaml to a temporary name and rename it

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K16](#k16), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/config/harness_config_file.py`

**Done when:** `uv run pytest tests/config -n 2` and `uv run pytest tests/conventions -n 2` pass; `uv run ruff check src/hscaffold/config` and `uv run mypy src/hscaffold` report nothing.

**Brief:**

Change `HarnessConfigFile.write` so that a partly written `harness.yaml` is never left. Write the text to a temporary file in the same folder, then move it onto the target with `os.replace`. On any OSError, remove the temporary file and raise `SEHarnessFileUnwritable` naming the file and the cause. Specifications: UC-F1-06 error flow 5 (docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md#error-flows, the Proposed temporary name and rename, taken as written), BR-F1-01 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), BR-F1-06 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md), I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md: `dump` is the only writer).

AGENT.md names `HarnessConfigFile` as the one class that reads and writes harness.yaml, so the change goes here and nowhere else. Keep every other method unchanged. Logging:
- `DEBUG` for the temporary name;
- `INFO` once the file is written;
- `ERROR` with `type(error).__name__` just before raising;
- never the YAML text or a value.
Open files with `encoding="utf-8"` and `newline="\n"`. Put the new private helper under "Internal Helpers Methods", and keep the class's Google docstrings complete.

Interface (the tests and the code meet on it): Module `hscaffold.config.harness_config_file`, class HarnessConfigFile (existing; signatures unchanged):
    def __init__(self, logger: Optional[Logger] = None) -> None
    def load(self, path: Path) -> HarnessConfig
    def validate(self, data: JsonValue) -> HarnessConfig
    def dump(self, config: HarnessSection) -> str      # raises SEHarnessConfigCredential before rendering a credential key
    def write(self, config: HarnessSection, path: Path) -> None   # changed behaviour:
        1. text = self.dump(config); a credential raises SEHarnessConfigCredential and nothing is created
        2. the text is written (UTF-8, newline="\n") to a temporary file in path.parent whose name starts with f".{path.name}." and ends with ".tmp", then moved onto path with os.replace
        3. on OSError at any point, the temporary file is removed if it exists and SEHarnessFileUnwritable is raised, cause f"Cannot write {path}: {reason}." (reason = error.strerror, or type(error).__name__ when it has none), action "Check that the folder exists and that you may write to it."; an existing path is left as it was
        4. on success the folder holds path and no temporary file
    new private helper allowed: def _replace(self, text: str, path: Path) -> None
Exceptions: SEHarnessFileUnwritable(SEHarnessFileError(SEError)) from hscaffold.config.exceptions, EXIT_CODE inherited from SEError (ExitCode.FAILURE); SEHarnessConfigCredential from hscaffold.models.config.harness_config.exceptions; ExitCode from hscaffold.exceptions.enums.

### <a id="k10"></a>K10: Implement SummaryBuilder

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K07](#k07), [K08](#k08) | [K11](#k11), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/summaries/__init__.py`
- `src/hscaffold/modules/setup/summaries/summary_builder.py`

**Done when:** `uv run pytest tests/setup/summaries/test_summary_builder.py -n 2` and `uv run pytest tests/conventions -n 2` pass; `uv run ruff check src/hscaffold/modules/setup` and `uv run mypy src/hscaffold` report nothing.

**Brief:**

Build the summary of what the setup will write from the answers (`HarnessConfig`), the language packs and the AI tool adapters, without writing or reading anything on disk. Specifications: UC-F1-06 main flow steps 1 and 2 and error flow 1 (docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md), S-F1-03 (docs/specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md), BR-F1-01 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), D39 (docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md), REQ-T09-01 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md), Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).

The class lives in the entity folder `src/hscaffold/modules/setup/summaries/` (the feature folder is `modules/setup/`). Write it to AGENT.md:
- it takes its logger last and stores it itself, logging DEBUG for steps, INFO for what was built and WARNING for each clash found;
- data goes in `ClassVar` constants, and there is no module-level code but the `ReaderT` type variable;
- banners, then Google docstrings, typing from `typing`, British English.
It must not import a pack or an adapter package, only the interfaces `hscaffold.packs.language_pack` and `hscaffold.adapters.ai.ai_tool`. It builds no runnable and is not one (no `run`). Keep the build in memory and fast (under two seconds for four AI tools and two packs, docs/specs/05-non-functional/performance.md).

Interface (the tests and the code meet on it): Module `hscaffold.modules.setup.summaries.summary_builder` (file src/hscaffold/modules/setup/summaries/summary_builder.py):

ReaderT = TypeVar("ReaderT", bound=AgentOutputReader)   # AgentOutputReader from hscaffold.adapters.ai.agent_output

class SummaryBuilder:
    HARNESS_FILE: ClassVar[str] = "harness.yaml"
    HARNESS_SOURCE: ClassVar[str] = "harness"
    def __init__(self, logger: Optional[Logger] = None) -> None
    def toolchains(self, packs: Sequence[LanguagePack]) -> Dict[str, List[str]]
        # {pack.describe().id: list(pack.describe().toolchains)}
    def pack_group(self, pack: LanguagePack, config: HarnessConfig, folders: Sequence[str]) -> SummaryFileGroup
        # kind SummaryGroupKind.SKELETON, source pack.describe().id, step SummaryStep.LANGUAGES, paths [f.target_path for f in pack.skeleton(config, folders)]
    def ai_tool_group(self, adapter: AiToolAdapter[ReaderT], tool: AiToolConfig, config: HarnessConfig) -> SummaryFileGroup
        # kind SummaryGroupKind.AI_TOOL, source tool.id.value, step SummaryStep.AI_TOOLS, paths [spec.path for spec in adapter.files(config, tool.scope)]
    def build(self, config: HarnessConfig, folder: Path, groups: Sequence[SummaryFileGroup], skipped: Sequence[str] = (), warnings: Sequence[str] = ()) -> SetupSummary
        # folder=str(folder); answers, in this order:
        #   "project" -> config.project.name
        #   "languages" -> ", ".join(id, or f"{id} ({toolchain})" when toolchain is not None), or "none"
        #   "git" -> f"{host}, main: {main_branch}, development: {development_branch}"
        #   "project-management" -> the tool value
        #   "ai-tools" -> ", ".join(f"{id} ({scope})"), or "none"
        #   "modules" -> "on: &lt;names on, comma-separated>; off: &lt;names off, or none>"
        # groups: the given groups in order, then SummaryFileGroup(kind=HARNESS, source="harness", step=SummaryStep.PROJECT, paths=["harness.yaml"])
        # clashes: one SummaryClash per path claimed by two or more groups, in first-claim order: sources in group order, steps distinct in group order
        # skipped, warnings copied; reads and writes nothing on disk
Types used: LanguagePack (hscaffold.packs.language_pack: describe() -> PackDescription with id, toolchains; skeleton(config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile] with target_path); AiToolAdapter (hscaffold.adapters.ai.ai_tool: files(config: HarnessConfig, scope: AiToolScope) -> List[FileSpec] with path); AiToolConfig (hscaffold.models.config.ai_tools.ai_tool_config: id: AiToolId, scope: AiToolScope); HarnessConfig (hscaffold.models.config.harness_config.harness_config, languages: List[LanguageConfig] with id and toolchain: Optional[str]); SummaryFileGroup(kind, source, step, paths) from hscaffold.models.setup.summaries.file_groups.summary_file_group; SummaryClash(path, sources, steps) from hscaffold.models.setup.summaries.clashes.summary_clash; SetupSummary(folder, answers, groups, clashes, skipped, warnings; file_count, folders, is_clashing) from hscaffold.models.setup.summaries.summary; SummaryGroupKind, SummaryStep from hscaffold.models.setup.summaries.enums.

### <a id="k13"></a>K13: README of models/config: the languages entry and its toolchain

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K07](#k07) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/models/config/README.md`
- `src/hscaffold/models/config/.graphify/graph.svg`
- `src/hscaffold/models/config/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/models/config` prints nothing.

**Brief:**

Update `src/hscaffold/models/config/README.md` for the new `languages/` folder (`LanguageConfig`) and the changed `HarnessConfig.languages`. Cover:
- an entry is a bare pack id or `{id, toolchain}`, written back as it was read;
- a toolchain its pack does not declare is refused with the pack's toolchains named (`check_toolchains`);
- `without_default_toolchains` turns a pack's first toolchain into a bare id.
Update the folder table, the fields table, the Mermaid class diagram, the mechanism steps and the structure tree. Cite E-F1-01 (docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md), D39 (docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md) and I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), as links relative to the README. Update the status note so it names T2.06. Follow the `readme` skill (.claude/skills/readme/) and TKT-29. Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/models/config`. Leave the container READMEs (`src/hscaffold/models/README.md`, `src/hscaffold/README.md`) alone: integration redraws them. Write in British English with no em dash.

### <a id="k14"></a>K14: README of the new models/setup package

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K08](#k08) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/models/setup/README.md`
- `src/hscaffold/models/setup/.graphify/graph.svg`
- `src/hscaffold/models/setup/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/models/setup` prints nothing.

**Brief:**

Write `src/hscaffold/models/setup/README.md` for the new models of the setup summary: `SetupSummary`, `SummaryFileGroup`, `SummaryClash` and the enums `SummaryChoice`, `SummaryGroupKind` and `SummaryStep`. Say what each holds and which rule refuses what. Explain why a clash names the path, the sources and the steps (the person returns to the step that chose them). Note that the models never log and never write. Include a Mermaid class diagram, the structure tree and the related links. Cite UC-F1-06 (docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md), S-F1-03 (docs/specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md) and BR-F1-01 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), as links relative to the README. Follow the `readme` skill (.claude/skills/readme/), with the shape of `src/hscaffold/models/config/README.md`, and TKT-29. Draw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/models/setup`. Leave the container `src/hscaffold/models/README.md` alone. Write in British English with no em dash.

### <a id="k16"></a>K16: README of config: the atomic write of harness.yaml

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K09](#k09) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/config/README.md`
- `src/hscaffold/config/.graphify/graph.svg`
- `src/hscaffold/config/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/config` prints nothing.

**Brief:**

Update `src/hscaffold/config/README.md` for the new behaviour of `HarnessConfigFile.write`:
- a credential is refused before anything is created;
- the text goes to a temporary file beside the target, which `os.replace` then moves onto it;
- on failure the temporary file is removed and `SEHarnessFileUnwritable` names the file and the cause, so no partly written harness.yaml is ever left.
Also mention that `languages` entries may be `{id, toolchain}` and are written back as read. Update the prose, the Mermaid diagram if it shows the write, and the error table. Cite UC-F1-06 error flows (docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md#error-flows), BR-F1-06 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md) and I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), as links relative to the README. Follow the `readme` skill (.claude/skills/readme/) and TKT-29. Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/config`. Leave the container `src/hscaffold/README.md` alone. Write in British English with no em dash.

### <a id="k11"></a>K11: Implement SummaryScreen, the S-F1-03 view

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K05](#k05), [K08](#k08), [K10](#k10) | [K12](#k12), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/summaries/screens/__init__.py`
- `src/hscaffold/modules/setup/summaries/screens/summary_screen.py`

**Done when:** `uv run pytest tests/setup/summaries/screens -n 2` and `uv run pytest tests/conventions -n 2` pass; `uv run ruff check src/hscaffold/modules/setup` and `uv run mypy src/hscaffold` report nothing.

**Brief:**

Print the summary of S-F1-03 through the terminal kit: the answers, the count of files and folders, one line per group, the skipped choices, the warnings and the clashes. Specifications: S-F1-03 (docs/specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md), UC-F1-06 main flow steps 1 and 2 (docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md), REQ-T09-01 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md), accessibility budget (docs/specs/05-non-functional/accessibility.md: the `[warn]` and `[fail]` words, no escape code under NO_COLOR or in a pipe).

Put the view in the sub-folder `src/hscaffold/modules/setup/summaries/screens/` of the summary entity. It depends on K10, which creates `summaries/__init__.py`. Model it on `src/hscaffold/modules/lifecycle/previews/preview_screen.py`:
- subclass `TerminalView[SetupSummary]`;
- print only through the console, so that the theme's icons, words and plain mode apply;
- the logger goes last and is stored by the class itself, with DEBUG for steps and INFO once shown;
- labels go in ClassVars, banners and Google docstrings as usual, British English.

Interface (the tests and the code meet on it): Module `hscaffold.modules.setup.summaries.screens.summary_screen` (file src/hscaffold/modules/setup/summaries/screens/summary_screen.py):

class SummaryScreen(TerminalView[SetupSummary]):   # TerminalView from hscaffold.terminal.views.view (console: TerminalConsole, logger)
    COMMAND: ClassVar[str] = "init"
    TITLE: ClassVar[str] = "Summary"
    LABELS: ClassVar[Dict[str, str]] = {"project": "Project", "languages": "Languages", "git": "Git host", "project-management": "Management", "ai-tools": "AI tools", "modules": "Modules"}
    PATHS_SHOWN: ClassVar[int] = 3
    CLASH_ACTION: ClassVar[str] = "Choose one source for it or change the answers of the step that chose them."
    def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
    def display(self, summary: SetupSummary) -> None, in this order:
        1. console.header(COMMAND, TITLE), then console.text(f"Folder {summary.folder}")
        2. console.table([(LABELS.get(key, key), value) for key, value in summary.answers.items()], ("Answer", "Value"))
        3. console.text(f"Will write {summary.file_count} files in {len(summary.folders)} folders")
        4. per group, console.text(f"{group.source}  {count label}  {first PATHS_SHOWN paths joined by ', '}" + " ..." when the group has more than PATHS_SHOWN paths); count label "1 file" or "&lt;n> files"
        5. per skipped item, console.line(LineKind.SKIPPED, item)
        6. per warning, console.line(LineKind.WARNING, warning)
        7. per clash, console.line(LineKind.FAILED, f"{' and '.join(clash.sources)} both write {clash.path}"), then once console.line(LineKind.NEXT_STEP, CLASH_ACTION) when there is a clash
    Prints only through the console, asks nothing, writes no file.
Types: TerminalConsole (hscaffold.terminal.consoles.console: header(command, title), text(text, role=None), line(kind: LineKind, text), table(rows, headers)); LineKind (hscaffold.terminal.themes.enums: DONE, FAILED, INFORMATION, NEXT_STEP, REFUSED, RUNNING, SKIPPED, WAITING, WARNING); ModeProbe (hscaffold.terminal.modes.mode: ModeProbe(environment=None, stdout=None, stdin=None, plain=False, non_interactive=False)); SetupSummary from hscaffold.models.setup.summaries.summary (folder: str, answers: Dict[str, str], groups: List[SummaryFileGroup(kind, source, step, paths)], clashes: List[SummaryClash(path, sources, steps)], skipped: List[str], warnings: List[str]; file_count, folders, is_clashing).

### <a id="k12"></a>K12: Implement SummaryConfirmation: y writes harness.yaml, n writes nothing, e returns to a step

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K11](#k11) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/confirmations/__init__.py`
- `src/hscaffold/modules/setup/confirmations/confirmation.py`

**Done when:** `uv run pytest tests/setup -n 2` and `uv run pytest tests/conventions -n 2` pass; `uv run ruff check src/hscaffold/modules/setup` and `uv run mypy src/hscaffold` report nothing.

**Brief:**

Implement the UC-F1-06 step. It checks the chosen toolchains, shows the summary, and asks "Write these files?" with a default of no. On no it prints "Nothing was written.". On edit it asks which step to change. On yes it saves `harness.yaml` atomically, with every answer, no credential, and each non-default toolchain as `{id, toolchain}`. On a clash it returns to the step that chose the file without writing. Specifications: UC-F1-06 (docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md), S-F1-03 Actions and States (docs/specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md), BR-F1-01 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), BR-F1-02 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md), BR-F1-06 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md), REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md), REQ-T09-01 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md), D12 (docs/specs/06-decisions/product/d12-wizard-and-configuration-file.md), D19 (docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md), D39 (docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md).

The class lives in the entity folder `src/hscaffold/modules/setup/confirmations/`. It is not a runnable (no `run`, `start` or `stop`). The collaborators it builds by default are created without a logger. It never logs an answer, a value or the YAML text: only paths, choices and exception type names. It logs ERROR just before each re-raise. The wiring into `hscaffold init` (commands/), `--dry-run` and the setup state are not part of this ticket: the caller maps the returned choice to its exit code. Follow AGENT.md: banners, Google docstrings, typing from `typing`, British English, and the "Messages" rule.

Interface (the tests and the code meet on it): Module `hscaffold.modules.setup.confirmations.confirmation` (file src/hscaffold/modules/setup/confirmations/confirmation.py):

class SummaryConfirmation:
    HARNESS_FILE: ClassVar[str] = "harness.yaml"
    QUESTION: ClassVar[str] = "Write these files? y yes, n no, e edit an answer, default n"
    STEP_QUESTION: ClassVar[str] = "Which step do you want to change?"
    ANSWER_FROM: ClassVar[str] = "--config harness.yaml"
    NOTHING_WRITTEN: ClassVar[str] = "Nothing was written."
    KEYS: ClassVar[Dict[str, SummaryChoice]] = {"y": SummaryChoice.YES, "n": SummaryChoice.NO, "e": SummaryChoice.EDIT}
    def __init__(self, console: Optional[TerminalConsole] = None, screen: Optional[SummaryScreen] = None, config_file: Optional[HarnessConfigFile] = None, logger: Optional[Logger] = None) -> None
        # console defaults to TerminalConsole(); screen to SummaryScreen(self.console); config_file to HarnessConfigFile()
    def ask(self) -> SummaryChoice
        # ChoicePrompt(console, QUESTION, ANSWER_FROM, ["y", "n", "e"], default="n").ask() mapped through KEYS; an empty line is NO
    def ask_step(self) -> SummaryStep
        # ChoicePrompt(console, STEP_QUESTION, ANSWER_FROM, [step.value for step in SummaryStep]).ask() -> SummaryStep(value)
    def confirm(self, summary: SetupSummary, config: HarnessConfig, toolchains: Mapping[str, Sequence[str]]) -> Tuple[SummaryChoice, Optional[SummaryStep]]
        1. config.check_toolchains(toolchains); SELanguageConfigUnknownToolchain is logged at ERROR and re-raised before anything is shown or written
        2. self.screen.display(summary)
        3. summary.is_clashing -> returns (SummaryChoice.EDIT, summary.clashes[0].steps[0]) without asking; nothing written
        4. self.ask():
           NO   -> console.line(LineKind.INFORMATION, NOTHING_WRITTEN); returns (SummaryChoice.NO, None)
           EDIT -> returns (SummaryChoice.EDIT, self.ask_step()); nothing written
           YES  -> path = Path(summary.folder) / HARNESS_FILE; self.config_file.write(config.without_default_toolchains(toolchains), path); console.line(LineKind.DONE, f"Wrote {path}."); returns (SummaryChoice.YES, None)
        Raises: SELanguageConfigUnknownToolchain; SEHarnessFileUnwritable and SEHarnessConfigCredential from write (logged at ERROR, re-raised, EXIT_CODE ExitCode.FAILURE for the first); SETerminalNonInteractiveError when nobody can answer
Types: ChoicePrompt (hscaffold.terminal.prompts.choices.prompt_choice: ChoicePrompt(console, question, answer_from, choices, default=None, help_text=None)); TerminalConsole, ModeProbe, LineKind as in hscaffold.terminal; SETerminalNonInteractiveError from hscaffold.terminal.exceptions; SummaryScreen from hscaffold.modules.setup.summaries.screens.summary_screen (display(summary: SetupSummary) -> None); HarnessConfigFile from hscaffold.config.harness_config_file (load(path) -> HarnessConfig, dump(config) -> str, write(config, path) -> None, atomic); SEHarnessFileUnwritable from hscaffold.config.exceptions; HarnessConfig with check_toolchains(toolchains: Mapping[str, Sequence[str]]) -> None and without_default_toolchains(toolchains) -> HarnessConfig; SELanguageConfigUnknownToolchain from hscaffold.models.config.languages.exceptions; HarnessSection.is_credential(key: str) -> bool from hscaffold.models.config.harness_section; SetupSummary from hscaffold.models.setup.summaries.summary; SummaryClash(path, sources, steps) from hscaffold.models.setup.summaries.clashes.summary_clash; SummaryChoice (EDIT "edit", NO "no", YES "yes") and SummaryStep (AI_TOOLS "ai-tools", GIT "git", LANGUAGES "languages", MODULES "modules", PROJECT "project", PROJECT_MANAGEMENT "project-management") from hscaffold.models.setup.summaries.enums.

### <a id="k15"></a>K15: README of modules/setup: the summary and the confirmation

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K10](#k10), [K11](#k11), [K12](#k12) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/README.md`
- `src/hscaffold/modules/setup/.graphify/graph.svg`
- `src/hscaffold/modules/setup/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/modules/setup` prints nothing.

**Brief:**

Rewrite `src/hscaffold/modules/setup/README.md`, now a two-line stub, as a full README in the shape of the root one. Describe what T2.06 adds:
- `SummaryBuilder` lists the answers and the files of each pack and AI tool, plus harness.yaml, and finds the clashes;
- `SummaryScreen` prints S-F1-03;
- `SummaryConfirmation` asks y/N/e with a default of no, writes `harness.yaml` only on yes (atomically, through `HarnessConfigFile`, each non-default toolchain as `{id, toolchain}`), prints "Nothing was written." on no, and returns the step to change on edit or on a clash.
Say what is left to T2.05, T2.07, T2.08 and T2.09: the wizard steps, the generation, the replay, `--dry-run` and the setup state. Include a Mermaid flowchart of the confirmation and the structure tree. Cite UC-F1-06 (docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md), S-F1-03 (docs/specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md), BR-F1-01 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), BR-F1-02 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md), BR-F1-06 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md) and D39 (docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md), as links relative to the README. Follow the `readme` skill (.claude/skills/readme/) and TKT-29. Draw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/modules/setup`. Leave the container `src/hscaffold/modules/README.md` alone. Write in British English with no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: the languages entry as a bare pack id or {id, toolchain}",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/models/config/languages/test_language_config.py",
      "tests/models/config/harness_config/test_harness_config.py"
    ],
    "brief": "Write the tests of the `languages` entry of harness.yaml before the code. Specifications: E-F1-01 (docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md), D39 (docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md), I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), BR-F1-02 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md), REQ-T01-02 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md).\n\n1. Create `tests/models/config/languages/test_language_config.py` with one `TestLanguageConfig` class. It holds the six model tests of AGENT.md (`test_defaults`: toolchain defaults to None; `test_full_valid_construction`; `test_none_becomes_the_default`: toolchain None stays None; `test_rejects_bad_values`, parametrised over the id and toolchain with the specific exceptions; `test_rejects_unknown_keys`: `SEHarnessConfigUnknownKey`, and a key such as `token` raises `SEHarnessConfigCredential`; `test_round_trip`). Add tests that:\n   - `serialize_entry` gives the bare id when toolchain is None and the mapping otherwise;\n   - `check_toolchain` accepts a declared toolchain or None, and refuses an undeclared one with `SELanguageConfigUnknownToolchain` whose action names every declared toolchain (ticket criterion 8);\n   - `without_default_toolchain` drops a toolchain equal to the first declared one and keeps any other.\n2. Update `tests/models/config/harness_config/test_harness_config.py` (class `TestHarnessConfig`, keep its existing tests passing under the new type):\n   - `config.languages == [...]` becomes `config.language_ids == [...]`;\n   - `languages: [python, {id: typescript, toolchain: npm}]` loads, and `model_dump(mode=\"json\")` gives back `[\"python\", {\"id\": \"typescript\", \"toolchain\": \"npm\"}]` (criterion 7);\n   - `{id: python, toolchain: default}` survives a round trip as a mapping;\n   - a duplicate id, bare or as a mapping, is refused with `SEHarnessConfigInvalidLanguages` naming the id;\n   - `check_toolchains({\"python\": [\"default\", \"poetry\"]})` refuses `{id: python, toolchain: maven}`, naming `default, poetry`, and ignores ids absent from the mapping;\n   - `without_default_toolchains` writes Python on its default as a bare id.\nNo mocks; build data as dicts or YAML text. Follow AGENT.md \"Tests\".\n\nInterface (the tests and the code meet on it): Module `hscaffold.models.config.languages.language_config` (file src/hscaffold/models/config/languages/language_config.py):\n\nclass LanguageConfig(HarnessSection)   # HarnessSection from hscaffold.models.config.harness_section: refuses an unknown key (SEHarnessConfigUnknownKey), a credential key (SEHarnessConfigCredential), a missing required key (SEHarnessConfigMissingKey), a non-mapping (SEHarnessConfigInvalidSection); frozen; kebab-case aliases\n    SECTION: ClassVar[str] = \"languages\"\n    id: str = Field(description=...)                                  # required; stripped; not a str or empty -> SELanguageConfigInvalidId\n    toolchain: Optional[str] = Field(default=None, description=...)   # None stays None; else a stripped non-empty str, otherwise SELanguageConfigInvalidToolchain\n    @field_validator(\"id\", mode=\"before\") def validate_id(cls, value: JsonValue) -> JsonValue\n    @field_validator(\"toolchain\", mode=\"before\") def validate_toolchain(cls, value: JsonValue) -> JsonValue\n    @model_serializer(mode=\"wrap\") def serialize_entry(self, handler: SerializerFunctionWrapHandler) -> Union[str, Dict[str, JsonValue]]\n        # toolchain None -> the bare id str; otherwise {\"id\": id, \"toolchain\": toolchain}\n    def check_toolchain(self, toolchains: Sequence[str]) -> None\n        # nothing when toolchain is None or in toolchains; otherwise raises SELanguageConfigUnknownToolchain, cause \"Invalid languages.toolchain: {toolchain!r} for the pack {id!r}.\", action \"Use one of the toolchains of {id}: {', '.join(toolchains)}.\"\n    def without_default_toolchain(self, toolchains: Sequence[str]) -> LanguageConfig\n        # a copy with toolchain None when toolchains is non-empty and toolchain == toolchains[0]; otherwise self unchanged\n\nModule `hscaffold.models.config.languages.exceptions` (re-exports with a sorted __all__, defined in language_config_exceptions.py):\n    class SEInvalidLanguageConfigException(SEInvalidHarnessConfigException)   # base from hscaffold.models.config.harness_config.exceptions\n    class SELanguageConfigInvalidId(SEInvalidLanguageConfigException)\n    class SELanguageConfigInvalidToolchain(SEInvalidLanguageConfigException)\n    class SELanguageConfigUnknownToolchain(SEInvalidLanguageConfigException)\n    each built as (cause: str, action: str), exposing .cause and .action\n\nModule `hscaffold.models.config.harness_config.harness_config`, class HarnessConfig(HarnessSection), changed:\n    languages: List[LanguageConfig]   # was List[str]; field order unchanged: project, languages, git, project_management, ai_tools, modules\n    @field_validator(\"languages\", mode=\"before\") validate_languages(cls, value: JsonValue) -> JsonValue\n        # not a list -> SEHarnessConfigInvalidLanguages(\"Invalid languages: {value!r}.\", \"Give a list of the ids of the installed language packs.\") (texts unchanged)\n        # each item: a non-empty str -> {\"id\": <stripped>}; a dict or a LanguageConfig -> kept for LanguageConfig; anything else (empty str, number, None, list) -> SEHarnessConfigInvalidLanguages\n    @model_validator(mode=\"after\") validate_language_ids(self) -> HarnessConfig\n        # an id listed twice, bare or as a mapping -> SEHarnessConfigInvalidLanguages naming the id, action \"Give each language pack id once.\"\n    @property language_ids -> List[str]      # the ids, in order\n    def check_toolchains(self, toolchains: Mapping[str, Sequence[str]]) -> None\n        # check_toolchain(toolchains[id]) on each language whose id is a key; ids absent from the mapping are not checked; raises SELanguageConfigUnknownToolchain\n    def without_default_toolchains(self, toolchains: Mapping[str, Sequence[str]]) -> HarnessConfig\n        # a copy whose languages went through without_default_toolchain(toolchains[id]) where the id is a key; the others unchanged\nYAML `languages: [python, {id: typescript, toolchain: npm}]` dumps back (model_dump(mode=\"json\")) as [\"python\", {\"id\": \"typescript\", \"toolchain\": \"npm\"}]; `{id: python, toolchain: default}` stays a mapping.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/models/config/languages/test_language_config.py tests/models/config/harness_config/test_harness_config.py` loads both files. The only error allowed is an import of `hscaffold.models.config.languages` (not written yet), which the hand-off reports.",
    "interface": "Module `hscaffold.models.config.languages.language_config` (file src/hscaffold/models/config/languages/language_config.py):\n\nclass LanguageConfig(HarnessSection)   # HarnessSection from hscaffold.models.config.harness_section: refuses an unknown key (SEHarnessConfigUnknownKey), a credential key (SEHarnessConfigCredential), a missing required key (SEHarnessConfigMissingKey), a non-mapping (SEHarnessConfigInvalidSection); frozen; kebab-case aliases\n    SECTION: ClassVar[str] = \"languages\"\n    id: str = Field(description=...)                                  # required; stripped; not a str or empty -> SELanguageConfigInvalidId\n    toolchain: Optional[str] = Field(default=None, description=...)   # None stays None; else a stripped non-empty str, otherwise SELanguageConfigInvalidToolchain\n    @field_validator(\"id\", mode=\"before\") def validate_id(cls, value: JsonValue) -> JsonValue\n    @field_validator(\"toolchain\", mode=\"before\") def validate_toolchain(cls, value: JsonValue) -> JsonValue\n    @model_serializer(mode=\"wrap\") def serialize_entry(self, handler: SerializerFunctionWrapHandler) -> Union[str, Dict[str, JsonValue]]\n        # toolchain None -> the bare id str; otherwise {\"id\": id, \"toolchain\": toolchain}\n    def check_toolchain(self, toolchains: Sequence[str]) -> None\n        # nothing when toolchain is None or in toolchains; otherwise raises SELanguageConfigUnknownToolchain, cause \"Invalid languages.toolchain: {toolchain!r} for the pack {id!r}.\", action \"Use one of the toolchains of {id}: {', '.join(toolchains)}.\"\n    def without_default_toolchain(self, toolchains: Sequence[str]) -> LanguageConfig\n        # a copy with toolchain None when toolchains is non-empty and toolchain == toolchains[0]; otherwise self unchanged\n\nModule `hscaffold.models.config.languages.exceptions` (re-exports with a sorted __all__, defined in language_config_exceptions.py):\n    class SEInvalidLanguageConfigException(SEInvalidHarnessConfigException)   # base from hscaffold.models.config.harness_config.exceptions\n    class SELanguageConfigInvalidId(SEInvalidLanguageConfigException)\n    class SELanguageConfigInvalidToolchain(SEInvalidLanguageConfigException)\n    class SELanguageConfigUnknownToolchain(SEInvalidLanguageConfigException)\n    each built as (cause: str, action: str), exposing .cause and .action\n\nModule `hscaffold.models.config.harness_config.harness_config`, class HarnessConfig(HarnessSection), changed:\n    languages: List[LanguageConfig]   # was List[str]; field order unchanged: project, languages, git, project_management, ai_tools, modules\n    @field_validator(\"languages\", mode=\"before\") validate_languages(cls, value: JsonValue) -> JsonValue\n        # not a list -> SEHarnessConfigInvalidLanguages(\"Invalid languages: {value!r}.\", \"Give a list of the ids of the installed language packs.\") (texts unchanged)\n        # each item: a non-empty str -> {\"id\": <stripped>}; a dict or a LanguageConfig -> kept for LanguageConfig; anything else (empty str, number, None, list) -> SEHarnessConfigInvalidLanguages\n    @model_validator(mode=\"after\") validate_language_ids(self) -> HarnessConfig\n        # an id listed twice, bare or as a mapping -> SEHarnessConfigInvalidLanguages naming the id, action \"Give each language pack id once.\"\n    @property language_ids -> List[str]      # the ids, in order\n    def check_toolchains(self, toolchains: Mapping[str, Sequence[str]]) -> None\n        # check_toolchain(toolchains[id]) on each language whose id is a key; ids absent from the mapping are not checked; raises SELanguageConfigUnknownToolchain\n    def without_default_toolchains(self, toolchains: Mapping[str, Sequence[str]]) -> HarnessConfig\n        # a copy whose languages went through without_default_toolchain(toolchains[id]) where the id is a key; the others unchanged\nYAML `languages: [python, {id: typescript, toolchain: npm}]` dumps back (model_dump(mode=\"json\")) as [\"python\", {\"id\": \"typescript\", \"toolchain\": \"npm\"}]; `{id: python, toolchain: default}` stays a mapping.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: the summary models (SetupSummary, SummaryFileGroup, SummaryClash, enums)",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/models/setup/summaries/test_summary.py",
      "tests/models/setup/summaries/test_enums.py",
      "tests/models/setup/summaries/file_groups/test_summary_file_group.py",
      "tests/models/setup/summaries/clashes/test_summary_clash.py"
    ],
    "brief": "Write the tests of the Pydantic models that hold the summary of what the setup will write, before the code. Specifications: UC-F1-06 (docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md, main flow steps 1 and 2, error flow 1), S-F1-03 (docs/specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md, Prompts and fields, States), BR-F1-01 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md). The models follow D37 (models under `src/hscaffold/models/`, never logging) and AGENT.md \"Pydantic models\".\n\n- `test_summary.py`: `TestSetupSummary` with the six model tests (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values` parametrised with each field's exception, `test_rejects_unknown_keys`, `test_round_trip`). Also test `file_count`, `folders` (distinct parent folders, sorted, `.` for a root file) and `is_clashing`.\n- `test_enums.py`: one `TestEnums` class, covering the members and kebab-case values of `SummaryChoice`, `SummaryGroupKind` and `SummaryStep`.\n- `file_groups/test_summary_file_group.py`: `TestSummaryFileGroup` with the six tests. Refused paths: an absolute path, `..`, a backslash, an empty path, a duplicate.\n- `clashes/test_summary_clash.py`: `TestSummaryClash` with the six tests. Fewer than two distinct sources is refused, and so are no steps or duplicate steps.\nUse `pytest.raises(<specific exception>)` and no mocks.\n\nInterface (the tests and the code meet on it): Module `hscaffold.models.setup.summaries.enums` (enums sorted by name, each @unique StrEnum):\n    class SummaryChoice(StrEnum): EDIT = \"edit\"; NO = \"no\"; YES = \"yes\"\n    class SummaryGroupKind(StrEnum): AI_TOOL = \"ai-tool\"; HARNESS = \"harness\"; MODULE = \"module\"; SKELETON = \"skeleton\"\n    class SummaryStep(StrEnum): AI_TOOLS = \"ai-tools\"; GIT = \"git\"; LANGUAGES = \"languages\"; MODULES = \"modules\"; PROJECT = \"project\"; PROJECT_MANAGEMENT = \"project-management\"\n\nModule `hscaffold.models.setup.summaries.file_groups.summary_file_group`:\n    class SummaryFileGroup(BaseModel)   # model_config = ConfigDict(extra=\"forbid\", frozen=True); an unknown key raises pydantic ValidationError\n        kind: SummaryGroupKind                 # a SummaryGroupKind or its value, else SESummaryFileGroupInvalidKind\n        source: str                            # pack id, AI tool id or \"harness\"; stripped, non-empty, else SESummaryFileGroupInvalidSource\n        step: SummaryStep                      # the wizard step that chose the source, else SESummaryFileGroupInvalidStep\n        paths: List[str] = Field(default_factory=list)   # None -> []; each a stripped, non-empty, relative POSIX path: no leading \"/\", no \"\\\\\", no \"..\" part, no duplicate; else SESummaryFileGroupInvalidPaths\n        validators: validate_kind, validate_source, validate_step, validate_paths (field_validator, mode=\"before\", (cls, value: JsonValue) -> JsonValue)\nModule `hscaffold.models.setup.summaries.file_groups.exceptions` (from summary_file_group_exceptions.py):\n    SEInvalidSummaryFileGroupException(SEInvalidModelException); SESummaryFileGroupInvalidKind, SESummaryFileGroupInvalidPaths, SESummaryFileGroupInvalidSource, SESummaryFileGroupInvalidStep (each subclass of the base), built as (cause: str, action: str)\n\nModule `hscaffold.models.setup.summaries.clashes.summary_clash`:\n    class SummaryClash(BaseModel)   # extra=\"forbid\", frozen=True\n        path: str                  # the file claimed twice; stripped, non-empty, relative POSIX, else SESummaryClashInvalidPath\n        sources: List[str]         # at least two distinct, non-empty sources, in the order they claimed it, else SESummaryClashInvalidSources\n        steps: List[SummaryStep]   # at least one, distinct, in the order of the sources, else SESummaryClashInvalidSteps\nModule `hscaffold.models.setup.summaries.clashes.exceptions` (from summary_clash_exceptions.py):\n    SEInvalidSummaryClashException(SEInvalidModelException); SESummaryClashInvalidPath, SESummaryClashInvalidSources, SESummaryClashInvalidSteps\n\nModule `hscaffold.models.setup.summaries.summary`:\n    class SetupSummary(BaseModel)   # extra=\"forbid\", frozen=True\n        folder: str                                        # the project folder; stripped, non-empty, else SESetupSummaryInvalidFolder\n        answers: Dict[str, str] = Field(default_factory=dict)       # harness.yaml top-level key -> answer line, in file order; None -> {}; an empty key or value -> SESetupSummaryInvalidAnswers\n        groups: List[SummaryFileGroup] = Field(default_factory=list)  # None -> []; not a list -> SESetupSummaryInvalidGroups\n        clashes: List[SummaryClash] = Field(default_factory=list)     # None -> []; not a list -> SESetupSummaryInvalidClashes\n        skipped: List[str] = Field(default_factory=list)   # None -> []; an empty item -> SESetupSummaryInvalidSkipped\n        warnings: List[str] = Field(default_factory=list)  # None -> []; an empty item -> SESetupSummaryInvalidWarnings\n        @property file_count -> int            # sum of len(group.paths)\n        @property folders -> List[str]         # sorted distinct PurePosixPath(path).parent of every path, \".\" for a root file\n        @property is_clashing -> bool          # bool(clashes)\nModule `hscaffold.models.setup.summaries.exceptions` (from setup_summary_exceptions.py):\n    SEInvalidSetupSummaryException(SEInvalidModelException); SESetupSummaryInvalidAnswers, SESetupSummaryInvalidClashes, SESetupSummaryInvalidFolder, SESetupSummaryInvalidGroups, SESetupSummaryInvalidSkipped, SESetupSummaryInvalidWarnings\nSEInvalidModelException is from hscaffold.exceptions.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/models/setup` loads the four files. The only error allowed is an import of `hscaffold.models.setup` (not written yet), which the hand-off reports.",
    "interface": "Module `hscaffold.models.setup.summaries.enums` (enums sorted by name, each @unique StrEnum):\n    class SummaryChoice(StrEnum): EDIT = \"edit\"; NO = \"no\"; YES = \"yes\"\n    class SummaryGroupKind(StrEnum): AI_TOOL = \"ai-tool\"; HARNESS = \"harness\"; MODULE = \"module\"; SKELETON = \"skeleton\"\n    class SummaryStep(StrEnum): AI_TOOLS = \"ai-tools\"; GIT = \"git\"; LANGUAGES = \"languages\"; MODULES = \"modules\"; PROJECT = \"project\"; PROJECT_MANAGEMENT = \"project-management\"\n\nModule `hscaffold.models.setup.summaries.file_groups.summary_file_group`:\n    class SummaryFileGroup(BaseModel)   # model_config = ConfigDict(extra=\"forbid\", frozen=True); an unknown key raises pydantic ValidationError\n        kind: SummaryGroupKind                 # a SummaryGroupKind or its value, else SESummaryFileGroupInvalidKind\n        source: str                            # pack id, AI tool id or \"harness\"; stripped, non-empty, else SESummaryFileGroupInvalidSource\n        step: SummaryStep                      # the wizard step that chose the source, else SESummaryFileGroupInvalidStep\n        paths: List[str] = Field(default_factory=list)   # None -> []; each a stripped, non-empty, relative POSIX path: no leading \"/\", no \"\\\\\", no \"..\" part, no duplicate; else SESummaryFileGroupInvalidPaths\n        validators: validate_kind, validate_source, validate_step, validate_paths (field_validator, mode=\"before\", (cls, value: JsonValue) -> JsonValue)\nModule `hscaffold.models.setup.summaries.file_groups.exceptions` (from summary_file_group_exceptions.py):\n    SEInvalidSummaryFileGroupException(SEInvalidModelException); SESummaryFileGroupInvalidKind, SESummaryFileGroupInvalidPaths, SESummaryFileGroupInvalidSource, SESummaryFileGroupInvalidStep (each subclass of the base), built as (cause: str, action: str)\n\nModule `hscaffold.models.setup.summaries.clashes.summary_clash`:\n    class SummaryClash(BaseModel)   # extra=\"forbid\", frozen=True\n        path: str                  # the file claimed twice; stripped, non-empty, relative POSIX, else SESummaryClashInvalidPath\n        sources: List[str]         # at least two distinct, non-empty sources, in the order they claimed it, else SESummaryClashInvalidSources\n        steps: List[SummaryStep]   # at least one, distinct, in the order of the sources, else SESummaryClashInvalidSteps\nModule `hscaffold.models.setup.summaries.clashes.exceptions` (from summary_clash_exceptions.py):\n    SEInvalidSummaryClashException(SEInvalidModelException); SESummaryClashInvalidPath, SESummaryClashInvalidSources, SESummaryClashInvalidSteps\n\nModule `hscaffold.models.setup.summaries.summary`:\n    class SetupSummary(BaseModel)   # extra=\"forbid\", frozen=True\n        folder: str                                        # the project folder; stripped, non-empty, else SESetupSummaryInvalidFolder\n        answers: Dict[str, str] = Field(default_factory=dict)       # harness.yaml top-level key -> answer line, in file order; None -> {}; an empty key or value -> SESetupSummaryInvalidAnswers\n        groups: List[SummaryFileGroup] = Field(default_factory=list)  # None -> []; not a list -> SESetupSummaryInvalidGroups\n        clashes: List[SummaryClash] = Field(default_factory=list)     # None -> []; not a list -> SESetupSummaryInvalidClashes\n        skipped: List[str] = Field(default_factory=list)   # None -> []; an empty item -> SESetupSummaryInvalidSkipped\n        warnings: List[str] = Field(default_factory=list)  # None -> []; an empty item -> SESetupSummaryInvalidWarnings\n        @property file_count -> int            # sum of len(group.paths)\n        @property folders -> List[str]         # sorted distinct PurePosixPath(path).parent of every path, \".\" for a root file\n        @property is_clashing -> bool          # bool(clashes)\nModule `hscaffold.models.setup.summaries.exceptions` (from setup_summary_exceptions.py):\n    SEInvalidSetupSummaryException(SEInvalidModelException); SESetupSummaryInvalidAnswers, SESetupSummaryInvalidClashes, SESetupSummaryInvalidFolder, SESetupSummaryInvalidGroups, SESetupSummaryInvalidSkipped, SESetupSummaryInvalidWarnings\nSEInvalidModelException is from hscaffold.exceptions.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: harness.yaml written to a temporary name and renamed",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/config/test_harness_config_file.py"
    ],
    "brief": "Add to `tests/config/test_harness_config_file.py` (keep its one `TestHarnessConfigFile` class and its existing tests) the tests of an atomic write of harness.yaml. Specifications: UC-F1-06 error flow 5 (docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md#error-flows), BR-F1-01 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), BR-F1-06 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md), I-T01-02 dump (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md).\n\nTests, with `tmp_path`:\n- A write leaves exactly `harness.yaml` in the folder (no temporary file), with the bytes of `dump(config)` and LF line ends.\n- A write over an existing harness.yaml replaces it whole.\n- When the target path is an existing folder, `SEHarnessFileUnwritable` is raised, its cause names the path, the folder is left as it was, and no temporary file is left beside it.\n- When the parent folder does not exist, `SEHarnessFileUnwritable` is raised.\n- A model holding a credential key raises `SEHarnessConfigCredential`, and nothing at all is written: no file and no temporary file.\n- `SEHarnessFileUnwritable.EXIT_CODE` is not `ExitCode.SUCCESS`.\n- A file with `languages: [python, {id: typescript, toolchain: npm}]` loads, and `dump(load(path))` equals the file's text (criterion 3).\nAdjust any existing assertion on the old cause text `Cannot write {path}.` to the pinned text. No mocks: make the failures with real paths.\n\nInterface (the tests and the code meet on it): Module `hscaffold.config.harness_config_file`, class HarnessConfigFile (existing; signatures unchanged):\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def load(self, path: Path) -> HarnessConfig\n    def validate(self, data: JsonValue) -> HarnessConfig\n    def dump(self, config: HarnessSection) -> str      # raises SEHarnessConfigCredential before rendering a credential key\n    def write(self, config: HarnessSection, path: Path) -> None   # changed behaviour:\n        1. text = self.dump(config); a credential raises SEHarnessConfigCredential and nothing is created\n        2. the text is written (UTF-8, newline=\"\\n\") to a temporary file in path.parent whose name starts with f\".{path.name}.\" and ends with \".tmp\", then moved onto path with os.replace\n        3. on OSError at any point, the temporary file is removed if it exists and SEHarnessFileUnwritable is raised, cause f\"Cannot write {path}: {reason}.\" (reason = error.strerror, or type(error).__name__ when it has none), action \"Check that the folder exists and that you may write to it.\"; an existing path is left as it was\n        4. on success the folder holds path and no temporary file\n    new private helper allowed: def _replace(self, text: str, path: Path) -> None\nExceptions: SEHarnessFileUnwritable(SEHarnessFileError(SEError)) from hscaffold.config.exceptions, EXIT_CODE inherited from SEError (ExitCode.FAILURE); SEHarnessConfigCredential from hscaffold.models.config.harness_config.exceptions; ExitCode from hscaffold.exceptions.enums.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/config/test_harness_config_file.py` loads with no error.",
    "interface": "Module `hscaffold.config.harness_config_file`, class HarnessConfigFile (existing; signatures unchanged):\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def load(self, path: Path) -> HarnessConfig\n    def validate(self, data: JsonValue) -> HarnessConfig\n    def dump(self, config: HarnessSection) -> str      # raises SEHarnessConfigCredential before rendering a credential key\n    def write(self, config: HarnessSection, path: Path) -> None   # changed behaviour:\n        1. text = self.dump(config); a credential raises SEHarnessConfigCredential and nothing is created\n        2. the text is written (UTF-8, newline=\"\\n\") to a temporary file in path.parent whose name starts with f\".{path.name}.\" and ends with \".tmp\", then moved onto path with os.replace\n        3. on OSError at any point, the temporary file is removed if it exists and SEHarnessFileUnwritable is raised, cause f\"Cannot write {path}: {reason}.\" (reason = error.strerror, or type(error).__name__ when it has none), action \"Check that the folder exists and that you may write to it.\"; an existing path is left as it was\n        4. on success the folder holds path and no temporary file\n    new private helper allowed: def _replace(self, text: str, path: Path) -> None\nExceptions: SEHarnessFileUnwritable(SEHarnessFileError(SEError)) from hscaffold.config.exceptions, EXIT_CODE inherited from SEError (ExitCode.FAILURE); SEHarnessConfigCredential from hscaffold.models.config.harness_config.exceptions; ExitCode from hscaffold.exceptions.enums.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests: the summary built from the answers, the packs and the AI tool adapters",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/summaries/test_summary_builder.py",
      "tests/setup/summaries/stand_in_pack.py"
    ],
    "brief": "Write the tests of `SummaryBuilder` before the code. Specifications: UC-F1-06 main flow step 1, alternative and error flow 1 (docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md), S-F1-03 (docs/specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md), BR-F1-01 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), D39 (docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md), REQ-T09-01 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md), performance budget (docs/specs/05-non-functional/performance.md).\n\n- `tests/setup/summaries/stand_in_pack.py` holds one class, `StandInPack(LanguagePack)`, a real subclass of `hscaffold.packs.language_pack.LanguagePack`. Its constructor takes a pack id, its toolchains and its skeleton target paths. It implements every abstract method simply: `describe()` returns a `PackDescription`, and `skeleton()` returns `SkeletonFile`s. Read `src/hscaffold/packs/language_pack.py` and the T2.01 models for the abstract methods. No `unittest.mock`.\n- `tests/setup/summaries/test_summary_builder.py` holds one `TestSummaryBuilder` class. For the AI tools, use the real first-party adapters of `src/hscaffold/adapters/ai/` (for example the Claude Code adapter), instantiated directly. Tests:\n  - `toolchains` maps each pack id to its toolchains, the default first;\n  - `pack_group` lists the skeleton target paths under kind `skeleton`, step `languages`;\n  - `ai_tool_group` lists `adapter.files(config, scope)` paths under kind `ai-tool`, step `ai-tools`;\n  - `build` puts the answers in file order, the languages line shows `typescript (npm)` for a non-default toolchain, and the harness group (`harness.yaml`) comes last;\n  - every file to write is listed and `file_count` matches (criterion 1);\n  - two groups claiming the same path give one `SummaryClash` naming the path and both sources, with the step of each (criterion 9);\n  - `build` creates nothing in `folder` (list `tmp_path` before and after);\n  - two stand-in packs and four AI adapters build in under 2 seconds.\n\nInterface (the tests and the code meet on it): Module `hscaffold.modules.setup.summaries.summary_builder` (file src/hscaffold/modules/setup/summaries/summary_builder.py):\n\nReaderT = TypeVar(\"ReaderT\", bound=AgentOutputReader)   # AgentOutputReader from hscaffold.adapters.ai.agent_output\n\nclass SummaryBuilder:\n    HARNESS_FILE: ClassVar[str] = \"harness.yaml\"\n    HARNESS_SOURCE: ClassVar[str] = \"harness\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def toolchains(self, packs: Sequence[LanguagePack]) -> Dict[str, List[str]]\n        # {pack.describe().id: list(pack.describe().toolchains)}\n    def pack_group(self, pack: LanguagePack, config: HarnessConfig, folders: Sequence[str]) -> SummaryFileGroup\n        # kind SummaryGroupKind.SKELETON, source pack.describe().id, step SummaryStep.LANGUAGES, paths [f.target_path for f in pack.skeleton(config, folders)]\n    def ai_tool_group(self, adapter: AiToolAdapter[ReaderT], tool: AiToolConfig, config: HarnessConfig) -> SummaryFileGroup\n        # kind SummaryGroupKind.AI_TOOL, source tool.id.value, step SummaryStep.AI_TOOLS, paths [spec.path for spec in adapter.files(config, tool.scope)]\n    def build(self, config: HarnessConfig, folder: Path, groups: Sequence[SummaryFileGroup], skipped: Sequence[str] = (), warnings: Sequence[str] = ()) -> SetupSummary\n        # folder=str(folder); answers, in this order:\n        #   \"project\" -> config.project.name\n        #   \"languages\" -> \", \".join(id, or f\"{id} ({toolchain})\" when toolchain is not None), or \"none\"\n        #   \"git\" -> f\"{host}, main: {main_branch}, development: {development_branch}\"\n        #   \"project-management\" -> the tool value\n        #   \"ai-tools\" -> \", \".join(f\"{id} ({scope})\"), or \"none\"\n        #   \"modules\" -> \"on: <names on, comma-separated>; off: <names off, or none>\"\n        # groups: the given groups in order, then SummaryFileGroup(kind=HARNESS, source=\"harness\", step=SummaryStep.PROJECT, paths=[\"harness.yaml\"])\n        # clashes: one SummaryClash per path claimed by two or more groups, in first-claim order: sources in group order, steps distinct in group order\n        # skipped, warnings copied; reads and writes nothing on disk\nTypes used: LanguagePack (hscaffold.packs.language_pack: describe() -> PackDescription with id, toolchains; skeleton(config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile] with target_path); AiToolAdapter (hscaffold.adapters.ai.ai_tool: files(config: HarnessConfig, scope: AiToolScope) -> List[FileSpec] with path); AiToolConfig (hscaffold.models.config.ai_tools.ai_tool_config: id: AiToolId, scope: AiToolScope); HarnessConfig (hscaffold.models.config.harness_config.harness_config, languages: List[LanguageConfig] with id and toolchain: Optional[str]); SummaryFileGroup(kind, source, step, paths) from hscaffold.models.setup.summaries.file_groups.summary_file_group; SummaryClash(path, sources, steps) from hscaffold.models.setup.summaries.clashes.summary_clash; SetupSummary(folder, answers, groups, clashes, skipped, warnings; file_count, folders, is_clashing) from hscaffold.models.setup.summaries.summary; SummaryGroupKind, SummaryStep from hscaffold.models.setup.summaries.enums.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/setup/summaries/test_summary_builder.py` loads. The only error allowed is an import of `hscaffold.modules.setup.summaries.summary_builder` or `hscaffold.models.setup` (not written yet), which the hand-off reports.",
    "interface": "Module `hscaffold.modules.setup.summaries.summary_builder` (file src/hscaffold/modules/setup/summaries/summary_builder.py):\n\nReaderT = TypeVar(\"ReaderT\", bound=AgentOutputReader)   # AgentOutputReader from hscaffold.adapters.ai.agent_output\n\nclass SummaryBuilder:\n    HARNESS_FILE: ClassVar[str] = \"harness.yaml\"\n    HARNESS_SOURCE: ClassVar[str] = \"harness\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def toolchains(self, packs: Sequence[LanguagePack]) -> Dict[str, List[str]]\n        # {pack.describe().id: list(pack.describe().toolchains)}\n    def pack_group(self, pack: LanguagePack, config: HarnessConfig, folders: Sequence[str]) -> SummaryFileGroup\n        # kind SummaryGroupKind.SKELETON, source pack.describe().id, step SummaryStep.LANGUAGES, paths [f.target_path for f in pack.skeleton(config, folders)]\n    def ai_tool_group(self, adapter: AiToolAdapter[ReaderT], tool: AiToolConfig, config: HarnessConfig) -> SummaryFileGroup\n        # kind SummaryGroupKind.AI_TOOL, source tool.id.value, step SummaryStep.AI_TOOLS, paths [spec.path for spec in adapter.files(config, tool.scope)]\n    def build(self, config: HarnessConfig, folder: Path, groups: Sequence[SummaryFileGroup], skipped: Sequence[str] = (), warnings: Sequence[str] = ()) -> SetupSummary\n        # folder=str(folder); answers, in this order:\n        #   \"project\" -> config.project.name\n        #   \"languages\" -> \", \".join(id, or f\"{id} ({toolchain})\" when toolchain is not None), or \"none\"\n        #   \"git\" -> f\"{host}, main: {main_branch}, development: {development_branch}\"\n        #   \"project-management\" -> the tool value\n        #   \"ai-tools\" -> \", \".join(f\"{id} ({scope})\"), or \"none\"\n        #   \"modules\" -> \"on: <names on, comma-separated>; off: <names off, or none>\"\n        # groups: the given groups in order, then SummaryFileGroup(kind=HARNESS, source=\"harness\", step=SummaryStep.PROJECT, paths=[\"harness.yaml\"])\n        # clashes: one SummaryClash per path claimed by two or more groups, in first-claim order: sources in group order, steps distinct in group order\n        # skipped, warnings copied; reads and writes nothing on disk\nTypes used: LanguagePack (hscaffold.packs.language_pack: describe() -> PackDescription with id, toolchains; skeleton(config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile] with target_path); AiToolAdapter (hscaffold.adapters.ai.ai_tool: files(config: HarnessConfig, scope: AiToolScope) -> List[FileSpec] with path); AiToolConfig (hscaffold.models.config.ai_tools.ai_tool_config: id: AiToolId, scope: AiToolScope); HarnessConfig (hscaffold.models.config.harness_config.harness_config, languages: List[LanguageConfig] with id and toolchain: Optional[str]); SummaryFileGroup(kind, source, step, paths) from hscaffold.models.setup.summaries.file_groups.summary_file_group; SummaryClash(path, sources, steps) from hscaffold.models.setup.summaries.clashes.summary_clash; SetupSummary(folder, answers, groups, clashes, skipped, warnings; file_count, folders, is_clashing) from hscaffold.models.setup.summaries.summary; SummaryGroupKind, SummaryStep from hscaffold.models.setup.summaries.enums.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests: the S-F1-03 summary screen",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/summaries/screens/test_summary_screen.py"
    ],
    "brief": "Write the tests of `SummaryScreen`, the terminal view of S-F1-03, before the code. Specifications: S-F1-03 (docs/specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md: mock-up, prompts and fields, States, Narrow terminals and plain output, Accessibility), UC-F1-06 main flow steps 1 and 2 (docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md), REQ-T09-01 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md), accessibility budget (docs/specs/05-non-functional/accessibility.md).\n\nOne `TestSummaryScreen` class. Build a real `TerminalConsole` from `hscaffold.terminal.consoles.console` on a `ModeProbe(environment=..., stdout=io.StringIO(), plain=True)` (see tests/terminal/ for how other tests capture output), and a `SetupSummary` built directly. Assert on the captured text:\n- every answer line, with its label;\n- `Will write <n> files in <m> folders`;\n- one line per group with its source, its count and its first paths, plus `...` when there are more than three;\n- each skipped item and each warning (the warning carries the theme's warn word in plain output);\n- a clash line naming the path and both sources, followed by the next-step action;\n- in plain mode (NO_COLOR) the output holds no `\\x1b`;\n- displaying writes no file (tmp_path unchanged).\nNo mocks.\n\nInterface (the tests and the code meet on it): Module `hscaffold.modules.setup.summaries.screens.summary_screen` (file src/hscaffold/modules/setup/summaries/screens/summary_screen.py):\n\nclass SummaryScreen(TerminalView[SetupSummary]):   # TerminalView from hscaffold.terminal.views.view (console: TerminalConsole, logger)\n    COMMAND: ClassVar[str] = \"init\"\n    TITLE: ClassVar[str] = \"Summary\"\n    LABELS: ClassVar[Dict[str, str]] = {\"project\": \"Project\", \"languages\": \"Languages\", \"git\": \"Git host\", \"project-management\": \"Management\", \"ai-tools\": \"AI tools\", \"modules\": \"Modules\"}\n    PATHS_SHOWN: ClassVar[int] = 3\n    CLASH_ACTION: ClassVar[str] = \"Choose one source for it or change the answers of the step that chose them.\"\n    def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    def display(self, summary: SetupSummary) -> None, in this order:\n        1. console.header(COMMAND, TITLE), then console.text(f\"Folder {summary.folder}\")\n        2. console.table([(LABELS.get(key, key), value) for key, value in summary.answers.items()], (\"Answer\", \"Value\"))\n        3. console.text(f\"Will write {summary.file_count} files in {len(summary.folders)} folders\")\n        4. per group, console.text(f\"{group.source}  {count label}  {first PATHS_SHOWN paths joined by ', '}\" + \" ...\" when the group has more than PATHS_SHOWN paths); count label \"1 file\" or \"<n> files\"\n        5. per skipped item, console.line(LineKind.SKIPPED, item)\n        6. per warning, console.line(LineKind.WARNING, warning)\n        7. per clash, console.line(LineKind.FAILED, f\"{' and '.join(clash.sources)} both write {clash.path}\"), then once console.line(LineKind.NEXT_STEP, CLASH_ACTION) when there is a clash\n    Prints only through the console, asks nothing, writes no file.\nTypes: TerminalConsole (hscaffold.terminal.consoles.console: header(command, title), text(text, role=None), line(kind: LineKind, text), table(rows, headers)); LineKind (hscaffold.terminal.themes.enums: DONE, FAILED, INFORMATION, NEXT_STEP, REFUSED, RUNNING, SKIPPED, WAITING, WARNING); ModeProbe (hscaffold.terminal.modes.mode: ModeProbe(environment=None, stdout=None, stdin=None, plain=False, non_interactive=False)); SetupSummary from hscaffold.models.setup.summaries.summary (folder: str, answers: Dict[str, str], groups: List[SummaryFileGroup(kind, source, step, paths)], clashes: List[SummaryClash(path, sources, steps)], skipped: List[str], warnings: List[str]; file_count, folders, is_clashing).",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/setup/summaries/screens/test_summary_screen.py` loads. The only error allowed is an import of `hscaffold.modules.setup.summaries.screens.summary_screen` or `hscaffold.models.setup` (not written yet), which the hand-off reports.",
    "interface": "Module `hscaffold.modules.setup.summaries.screens.summary_screen` (file src/hscaffold/modules/setup/summaries/screens/summary_screen.py):\n\nclass SummaryScreen(TerminalView[SetupSummary]):   # TerminalView from hscaffold.terminal.views.view (console: TerminalConsole, logger)\n    COMMAND: ClassVar[str] = \"init\"\n    TITLE: ClassVar[str] = \"Summary\"\n    LABELS: ClassVar[Dict[str, str]] = {\"project\": \"Project\", \"languages\": \"Languages\", \"git\": \"Git host\", \"project-management\": \"Management\", \"ai-tools\": \"AI tools\", \"modules\": \"Modules\"}\n    PATHS_SHOWN: ClassVar[int] = 3\n    CLASH_ACTION: ClassVar[str] = \"Choose one source for it or change the answers of the step that chose them.\"\n    def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    def display(self, summary: SetupSummary) -> None, in this order:\n        1. console.header(COMMAND, TITLE), then console.text(f\"Folder {summary.folder}\")\n        2. console.table([(LABELS.get(key, key), value) for key, value in summary.answers.items()], (\"Answer\", \"Value\"))\n        3. console.text(f\"Will write {summary.file_count} files in {len(summary.folders)} folders\")\n        4. per group, console.text(f\"{group.source}  {count label}  {first PATHS_SHOWN paths joined by ', '}\" + \" ...\" when the group has more than PATHS_SHOWN paths); count label \"1 file\" or \"<n> files\"\n        5. per skipped item, console.line(LineKind.SKIPPED, item)\n        6. per warning, console.line(LineKind.WARNING, warning)\n        7. per clash, console.line(LineKind.FAILED, f\"{' and '.join(clash.sources)} both write {clash.path}\"), then once console.line(LineKind.NEXT_STEP, CLASH_ACTION) when there is a clash\n    Prints only through the console, asks nothing, writes no file.\nTypes: TerminalConsole (hscaffold.terminal.consoles.console: header(command, title), text(text, role=None), line(kind: LineKind, text), table(rows, headers)); LineKind (hscaffold.terminal.themes.enums: DONE, FAILED, INFORMATION, NEXT_STEP, REFUSED, RUNNING, SKIPPED, WAITING, WARNING); ModeProbe (hscaffold.terminal.modes.mode: ModeProbe(environment=None, stdout=None, stdin=None, plain=False, non_interactive=False)); SetupSummary from hscaffold.models.setup.summaries.summary (folder: str, answers: Dict[str, str], groups: List[SummaryFileGroup(kind, source, step, paths)], clashes: List[SummaryClash(path, sources, steps)], skipped: List[str], warnings: List[str]; file_count, folders, is_clashing).",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests: confirm the summary, refuse, edit, or save harness.yaml",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/confirmations/test_confirmation.py"
    ],
    "brief": "Write the tests of `SummaryConfirmation`, the UC-F1-06 step, before the code. Specifications: UC-F1-06 (docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md), S-F1-03 Actions (docs/specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md), BR-F1-01 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), BR-F1-02 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md), BR-F1-06 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md), REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md), D12 (docs/specs/06-decisions/product/d12-wizard-and-configuration-file.md), D19 (docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md), D39 (docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md).\n\nOne `TestSummaryConfirmation` class, with `tmp_path` as the project folder. Use a real `TerminalConsole` on a `ModeProbe` with a scripted `io.StringIO` stdin and a captured stdout that counts as interactive (see tests/terminal/ for how prompts are scripted). Build the `HarnessConfig` and the `SetupSummary` directly. Use a parametrised case where the toolchains matter.\n- Criterion 1: after display and before the answer the folder is unchanged (cover this through the no path).\n- Criterion 2: `n` or an empty line returns `(SummaryChoice.NO, None)`, prints `Nothing was written.`, and leaves tmp_path empty.\n- Criterion 3: `y` returns `(SummaryChoice.YES, None)` and writes `harness.yaml`; `HarnessConfigFile().load` loads it and `dump(load(path))` equals its text.\n- Criterion 4: no key at any depth of the written YAML is one that `HarnessSection.is_credential` flags.\n- Criterion 5: `e`, then a step name, returns `(SummaryChoice.EDIT, <that step>)` and writes nothing.\n- Criterion 6: when the summary's folder is a path whose `harness.yaml` is an existing folder, `SEHarnessFileUnwritable` is raised naming the path, and no partly written or temporary file is left.\n- Criterion 7: Python on `default` and TypeScript on `npm`, with toolchains `{\"python\": [\"default\", \"poetry\"], \"typescript\": [\"default\", \"npm\", \"jest\"]}`, write `languages` as `python` and `{id: typescript, toolchain: npm}`.\n- Criterion 8: an undeclared toolchain raises `SELanguageConfigUnknownToolchain` naming the pack's toolchains, before anything is shown or written.\n- Criterion 9: a summary with a clash returns `(SummaryChoice.EDIT, <first step of the clash>)` without reading any answer, and writes nothing.\n- A non-interactive console raises `SETerminalNonInteractiveError` and writes nothing.\nNo mocks.\n\nInterface (the tests and the code meet on it): Module `hscaffold.modules.setup.confirmations.confirmation` (file src/hscaffold/modules/setup/confirmations/confirmation.py):\n\nclass SummaryConfirmation:\n    HARNESS_FILE: ClassVar[str] = \"harness.yaml\"\n    QUESTION: ClassVar[str] = \"Write these files? y yes, n no, e edit an answer, default n\"\n    STEP_QUESTION: ClassVar[str] = \"Which step do you want to change?\"\n    ANSWER_FROM: ClassVar[str] = \"--config harness.yaml\"\n    NOTHING_WRITTEN: ClassVar[str] = \"Nothing was written.\"\n    KEYS: ClassVar[Dict[str, SummaryChoice]] = {\"y\": SummaryChoice.YES, \"n\": SummaryChoice.NO, \"e\": SummaryChoice.EDIT}\n    def __init__(self, console: Optional[TerminalConsole] = None, screen: Optional[SummaryScreen] = None, config_file: Optional[HarnessConfigFile] = None, logger: Optional[Logger] = None) -> None\n        # console defaults to TerminalConsole(); screen to SummaryScreen(self.console); config_file to HarnessConfigFile()\n    def ask(self) -> SummaryChoice\n        # ChoicePrompt(console, QUESTION, ANSWER_FROM, [\"y\", \"n\", \"e\"], default=\"n\").ask() mapped through KEYS; an empty line is NO\n    def ask_step(self) -> SummaryStep\n        # ChoicePrompt(console, STEP_QUESTION, ANSWER_FROM, [step.value for step in SummaryStep]).ask() -> SummaryStep(value)\n    def confirm(self, summary: SetupSummary, config: HarnessConfig, toolchains: Mapping[str, Sequence[str]]) -> Tuple[SummaryChoice, Optional[SummaryStep]]\n        1. config.check_toolchains(toolchains); SELanguageConfigUnknownToolchain is logged at ERROR and re-raised before anything is shown or written\n        2. self.screen.display(summary)\n        3. summary.is_clashing -> returns (SummaryChoice.EDIT, summary.clashes[0].steps[0]) without asking; nothing written\n        4. self.ask():\n           NO   -> console.line(LineKind.INFORMATION, NOTHING_WRITTEN); returns (SummaryChoice.NO, None)\n           EDIT -> returns (SummaryChoice.EDIT, self.ask_step()); nothing written\n           YES  -> path = Path(summary.folder) / HARNESS_FILE; self.config_file.write(config.without_default_toolchains(toolchains), path); console.line(LineKind.DONE, f\"Wrote {path}.\"); returns (SummaryChoice.YES, None)\n        Raises: SELanguageConfigUnknownToolchain; SEHarnessFileUnwritable and SEHarnessConfigCredential from write (logged at ERROR, re-raised, EXIT_CODE ExitCode.FAILURE for the first); SETerminalNonInteractiveError when nobody can answer\nTypes: ChoicePrompt (hscaffold.terminal.prompts.choices.prompt_choice: ChoicePrompt(console, question, answer_from, choices, default=None, help_text=None)); TerminalConsole, ModeProbe, LineKind as in hscaffold.terminal; SETerminalNonInteractiveError from hscaffold.terminal.exceptions; SummaryScreen from hscaffold.modules.setup.summaries.screens.summary_screen (display(summary: SetupSummary) -> None); HarnessConfigFile from hscaffold.config.harness_config_file (load(path) -> HarnessConfig, dump(config) -> str, write(config, path) -> None, atomic); SEHarnessFileUnwritable from hscaffold.config.exceptions; HarnessConfig with check_toolchains(toolchains: Mapping[str, Sequence[str]]) -> None and without_default_toolchains(toolchains) -> HarnessConfig; SELanguageConfigUnknownToolchain from hscaffold.models.config.languages.exceptions; HarnessSection.is_credential(key: str) -> bool from hscaffold.models.config.harness_section; SetupSummary from hscaffold.models.setup.summaries.summary; SummaryClash(path, sources, steps) from hscaffold.models.setup.summaries.clashes.summary_clash; SummaryChoice (EDIT \"edit\", NO \"no\", YES \"yes\") and SummaryStep (AI_TOOLS \"ai-tools\", GIT \"git\", LANGUAGES \"languages\", MODULES \"modules\", PROJECT \"project\", PROJECT_MANAGEMENT \"project-management\") from hscaffold.models.setup.summaries.enums.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/setup/confirmations/test_confirmation.py` loads. The only error allowed is an import of `hscaffold.modules.setup.confirmations.confirmation`, `hscaffold.models.setup` or `hscaffold.models.config.languages` (not written yet), which the hand-off reports.",
    "interface": "Module `hscaffold.modules.setup.confirmations.confirmation` (file src/hscaffold/modules/setup/confirmations/confirmation.py):\n\nclass SummaryConfirmation:\n    HARNESS_FILE: ClassVar[str] = \"harness.yaml\"\n    QUESTION: ClassVar[str] = \"Write these files? y yes, n no, e edit an answer, default n\"\n    STEP_QUESTION: ClassVar[str] = \"Which step do you want to change?\"\n    ANSWER_FROM: ClassVar[str] = \"--config harness.yaml\"\n    NOTHING_WRITTEN: ClassVar[str] = \"Nothing was written.\"\n    KEYS: ClassVar[Dict[str, SummaryChoice]] = {\"y\": SummaryChoice.YES, \"n\": SummaryChoice.NO, \"e\": SummaryChoice.EDIT}\n    def __init__(self, console: Optional[TerminalConsole] = None, screen: Optional[SummaryScreen] = None, config_file: Optional[HarnessConfigFile] = None, logger: Optional[Logger] = None) -> None\n        # console defaults to TerminalConsole(); screen to SummaryScreen(self.console); config_file to HarnessConfigFile()\n    def ask(self) -> SummaryChoice\n        # ChoicePrompt(console, QUESTION, ANSWER_FROM, [\"y\", \"n\", \"e\"], default=\"n\").ask() mapped through KEYS; an empty line is NO\n    def ask_step(self) -> SummaryStep\n        # ChoicePrompt(console, STEP_QUESTION, ANSWER_FROM, [step.value for step in SummaryStep]).ask() -> SummaryStep(value)\n    def confirm(self, summary: SetupSummary, config: HarnessConfig, toolchains: Mapping[str, Sequence[str]]) -> Tuple[SummaryChoice, Optional[SummaryStep]]\n        1. config.check_toolchains(toolchains); SELanguageConfigUnknownToolchain is logged at ERROR and re-raised before anything is shown or written\n        2. self.screen.display(summary)\n        3. summary.is_clashing -> returns (SummaryChoice.EDIT, summary.clashes[0].steps[0]) without asking; nothing written\n        4. self.ask():\n           NO   -> console.line(LineKind.INFORMATION, NOTHING_WRITTEN); returns (SummaryChoice.NO, None)\n           EDIT -> returns (SummaryChoice.EDIT, self.ask_step()); nothing written\n           YES  -> path = Path(summary.folder) / HARNESS_FILE; self.config_file.write(config.without_default_toolchains(toolchains), path); console.line(LineKind.DONE, f\"Wrote {path}.\"); returns (SummaryChoice.YES, None)\n        Raises: SELanguageConfigUnknownToolchain; SEHarnessFileUnwritable and SEHarnessConfigCredential from write (logged at ERROR, re-raised, EXIT_CODE ExitCode.FAILURE for the first); SETerminalNonInteractiveError when nobody can answer\nTypes: ChoicePrompt (hscaffold.terminal.prompts.choices.prompt_choice: ChoicePrompt(console, question, answer_from, choices, default=None, help_text=None)); TerminalConsole, ModeProbe, LineKind as in hscaffold.terminal; SETerminalNonInteractiveError from hscaffold.terminal.exceptions; SummaryScreen from hscaffold.modules.setup.summaries.screens.summary_screen (display(summary: SetupSummary) -> None); HarnessConfigFile from hscaffold.config.harness_config_file (load(path) -> HarnessConfig, dump(config) -> str, write(config, path) -> None, atomic); SEHarnessFileUnwritable from hscaffold.config.exceptions; HarnessConfig with check_toolchains(toolchains: Mapping[str, Sequence[str]]) -> None and without_default_toolchains(toolchains) -> HarnessConfig; SELanguageConfigUnknownToolchain from hscaffold.models.config.languages.exceptions; HarnessSection.is_credential(key: str) -> bool from hscaffold.models.config.harness_section; SetupSummary from hscaffold.models.setup.summaries.summary; SummaryClash(path, sources, steps) from hscaffold.models.setup.summaries.clashes.summary_clash; SummaryChoice (EDIT \"edit\", NO \"no\", YES \"yes\") and SummaryStep (AI_TOOLS \"ai-tools\", GIT \"git\", LANGUAGES \"languages\", MODULES \"modules\", PROJECT \"project\", PROJECT_MANAGEMENT \"project-management\") from hscaffold.models.setup.summaries.enums.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Implement LanguageConfig and the languages entry of HarnessConfig",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/models/config/languages/__init__.py",
      "src/hscaffold/models/config/languages/language_config.py",
      "src/hscaffold/models/config/languages/exceptions/__init__.py",
      "src/hscaffold/models/config/languages/exceptions/language_config_exceptions.py",
      "src/hscaffold/models/config/harness_config/harness_config.py"
    ],
    "brief": "Make the configuration model accept a `languages` entry that is either a bare pack id or `{id, toolchain}`. Write a bare id back when there is no toolchain. Refuse a toolchain its pack does not declare, naming the pack's toolchains. Specifications: E-F1-01 (docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md), D39 (docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md#choice), I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), BR-F1-02 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md), REQ-T01-02 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md), Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).\n\nCreate the entity folder `src/hscaffold/models/config/languages/` on the pattern of `ai_tools/`: `language_config.py`, and `exceptions/` with `language_config_exceptions.py` (base first) and an `__init__.py` that re-exports with a sorted `__all__`. Change `HarnessConfig.languages` as the interface says, keeping the existing texts of its non-list refusal.\n\nRules (D37, AGENT.md \"Pydantic models\"):\n- models import only `hscaffold.models` and `hscaffold.exceptions`, never log, and have no `@classmethod`;\n- every field has a `Field(description=...)` and a `validate_<field>` (mode=\"before\") that raises its own exception;\n- Google docstrings with every attribute listed, and British English;\n- messages are written as AGENT.md \"Messages\" says.\nNothing in `src/` reads `HarnessConfig.languages` as strings today. Do not touch files held by T2.02 (`src/hscaffold/packs/python/`, `pyproject.toml`, `uv.lock`). Run the convention tests.\n\nInterface (the tests and the code meet on it): Module `hscaffold.models.config.languages.language_config` (file src/hscaffold/models/config/languages/language_config.py):\n\nclass LanguageConfig(HarnessSection)   # HarnessSection from hscaffold.models.config.harness_section: refuses an unknown key (SEHarnessConfigUnknownKey), a credential key (SEHarnessConfigCredential), a missing required key (SEHarnessConfigMissingKey), a non-mapping (SEHarnessConfigInvalidSection); frozen; kebab-case aliases\n    SECTION: ClassVar[str] = \"languages\"\n    id: str = Field(description=...)                                  # required; stripped; not a str or empty -> SELanguageConfigInvalidId\n    toolchain: Optional[str] = Field(default=None, description=...)   # None stays None; else a stripped non-empty str, otherwise SELanguageConfigInvalidToolchain\n    @field_validator(\"id\", mode=\"before\") def validate_id(cls, value: JsonValue) -> JsonValue\n    @field_validator(\"toolchain\", mode=\"before\") def validate_toolchain(cls, value: JsonValue) -> JsonValue\n    @model_serializer(mode=\"wrap\") def serialize_entry(self, handler: SerializerFunctionWrapHandler) -> Union[str, Dict[str, JsonValue]]\n        # toolchain None -> the bare id str; otherwise {\"id\": id, \"toolchain\": toolchain}\n    def check_toolchain(self, toolchains: Sequence[str]) -> None\n        # nothing when toolchain is None or in toolchains; otherwise raises SELanguageConfigUnknownToolchain, cause \"Invalid languages.toolchain: {toolchain!r} for the pack {id!r}.\", action \"Use one of the toolchains of {id}: {', '.join(toolchains)}.\"\n    def without_default_toolchain(self, toolchains: Sequence[str]) -> LanguageConfig\n        # a copy with toolchain None when toolchains is non-empty and toolchain == toolchains[0]; otherwise self unchanged\n\nModule `hscaffold.models.config.languages.exceptions` (re-exports with a sorted __all__, defined in language_config_exceptions.py):\n    class SEInvalidLanguageConfigException(SEInvalidHarnessConfigException)   # base from hscaffold.models.config.harness_config.exceptions\n    class SELanguageConfigInvalidId(SEInvalidLanguageConfigException)\n    class SELanguageConfigInvalidToolchain(SEInvalidLanguageConfigException)\n    class SELanguageConfigUnknownToolchain(SEInvalidLanguageConfigException)\n    each built as (cause: str, action: str), exposing .cause and .action\n\nModule `hscaffold.models.config.harness_config.harness_config`, class HarnessConfig(HarnessSection), changed:\n    languages: List[LanguageConfig]   # was List[str]; field order unchanged: project, languages, git, project_management, ai_tools, modules\n    @field_validator(\"languages\", mode=\"before\") validate_languages(cls, value: JsonValue) -> JsonValue\n        # not a list -> SEHarnessConfigInvalidLanguages(\"Invalid languages: {value!r}.\", \"Give a list of the ids of the installed language packs.\") (texts unchanged)\n        # each item: a non-empty str -> {\"id\": <stripped>}; a dict or a LanguageConfig -> kept for LanguageConfig; anything else (empty str, number, None, list) -> SEHarnessConfigInvalidLanguages\n    @model_validator(mode=\"after\") validate_language_ids(self) -> HarnessConfig\n        # an id listed twice, bare or as a mapping -> SEHarnessConfigInvalidLanguages naming the id, action \"Give each language pack id once.\"\n    @property language_ids -> List[str]      # the ids, in order\n    def check_toolchains(self, toolchains: Mapping[str, Sequence[str]]) -> None\n        # check_toolchain(toolchains[id]) on each language whose id is a key; ids absent from the mapping are not checked; raises SELanguageConfigUnknownToolchain\n    def without_default_toolchains(self, toolchains: Mapping[str, Sequence[str]]) -> HarnessConfig\n        # a copy whose languages went through without_default_toolchain(toolchains[id]) where the id is a key; the others unchanged\nYAML `languages: [python, {id: typescript, toolchain: npm}]` dumps back (model_dump(mode=\"json\")) as [\"python\", {\"id\": \"typescript\", \"toolchain\": \"npm\"}]; `{id: python, toolchain: default}` stays a mapping.",
    "done_when": "`uv run pytest tests/models/config tests/config -n 2` and `uv run pytest tests/conventions -n 2` pass; `uv run ruff check src/hscaffold/models/config` and `uv run mypy src/hscaffold` report nothing.",
    "interface": "Module `hscaffold.models.config.languages.language_config` (file src/hscaffold/models/config/languages/language_config.py):\n\nclass LanguageConfig(HarnessSection)   # HarnessSection from hscaffold.models.config.harness_section: refuses an unknown key (SEHarnessConfigUnknownKey), a credential key (SEHarnessConfigCredential), a missing required key (SEHarnessConfigMissingKey), a non-mapping (SEHarnessConfigInvalidSection); frozen; kebab-case aliases\n    SECTION: ClassVar[str] = \"languages\"\n    id: str = Field(description=...)                                  # required; stripped; not a str or empty -> SELanguageConfigInvalidId\n    toolchain: Optional[str] = Field(default=None, description=...)   # None stays None; else a stripped non-empty str, otherwise SELanguageConfigInvalidToolchain\n    @field_validator(\"id\", mode=\"before\") def validate_id(cls, value: JsonValue) -> JsonValue\n    @field_validator(\"toolchain\", mode=\"before\") def validate_toolchain(cls, value: JsonValue) -> JsonValue\n    @model_serializer(mode=\"wrap\") def serialize_entry(self, handler: SerializerFunctionWrapHandler) -> Union[str, Dict[str, JsonValue]]\n        # toolchain None -> the bare id str; otherwise {\"id\": id, \"toolchain\": toolchain}\n    def check_toolchain(self, toolchains: Sequence[str]) -> None\n        # nothing when toolchain is None or in toolchains; otherwise raises SELanguageConfigUnknownToolchain, cause \"Invalid languages.toolchain: {toolchain!r} for the pack {id!r}.\", action \"Use one of the toolchains of {id}: {', '.join(toolchains)}.\"\n    def without_default_toolchain(self, toolchains: Sequence[str]) -> LanguageConfig\n        # a copy with toolchain None when toolchains is non-empty and toolchain == toolchains[0]; otherwise self unchanged\n\nModule `hscaffold.models.config.languages.exceptions` (re-exports with a sorted __all__, defined in language_config_exceptions.py):\n    class SEInvalidLanguageConfigException(SEInvalidHarnessConfigException)   # base from hscaffold.models.config.harness_config.exceptions\n    class SELanguageConfigInvalidId(SEInvalidLanguageConfigException)\n    class SELanguageConfigInvalidToolchain(SEInvalidLanguageConfigException)\n    class SELanguageConfigUnknownToolchain(SEInvalidLanguageConfigException)\n    each built as (cause: str, action: str), exposing .cause and .action\n\nModule `hscaffold.models.config.harness_config.harness_config`, class HarnessConfig(HarnessSection), changed:\n    languages: List[LanguageConfig]   # was List[str]; field order unchanged: project, languages, git, project_management, ai_tools, modules\n    @field_validator(\"languages\", mode=\"before\") validate_languages(cls, value: JsonValue) -> JsonValue\n        # not a list -> SEHarnessConfigInvalidLanguages(\"Invalid languages: {value!r}.\", \"Give a list of the ids of the installed language packs.\") (texts unchanged)\n        # each item: a non-empty str -> {\"id\": <stripped>}; a dict or a LanguageConfig -> kept for LanguageConfig; anything else (empty str, number, None, list) -> SEHarnessConfigInvalidLanguages\n    @model_validator(mode=\"after\") validate_language_ids(self) -> HarnessConfig\n        # an id listed twice, bare or as a mapping -> SEHarnessConfigInvalidLanguages naming the id, action \"Give each language pack id once.\"\n    @property language_ids -> List[str]      # the ids, in order\n    def check_toolchains(self, toolchains: Mapping[str, Sequence[str]]) -> None\n        # check_toolchain(toolchains[id]) on each language whose id is a key; ids absent from the mapping are not checked; raises SELanguageConfigUnknownToolchain\n    def without_default_toolchains(self, toolchains: Mapping[str, Sequence[str]]) -> HarnessConfig\n        # a copy whose languages went through without_default_toolchain(toolchains[id]) where the id is a key; the others unchanged\nYAML `languages: [python, {id: typescript, toolchain: npm}]` dumps back (model_dump(mode=\"json\")) as [\"python\", {\"id\": \"typescript\", \"toolchain\": \"npm\"}]; `{id: python, toolchain: default}` stays a mapping.",
    "wave": 2
  },
  {
    "id": "K08",
    "title": "Implement the summary models in models/setup/summaries",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/models/setup/__init__.py",
      "src/hscaffold/models/setup/summaries/__init__.py",
      "src/hscaffold/models/setup/summaries/enums.py",
      "src/hscaffold/models/setup/summaries/summary.py",
      "src/hscaffold/models/setup/summaries/exceptions/__init__.py",
      "src/hscaffold/models/setup/summaries/exceptions/setup_summary_exceptions.py",
      "src/hscaffold/models/setup/summaries/file_groups/__init__.py",
      "src/hscaffold/models/setup/summaries/file_groups/summary_file_group.py",
      "src/hscaffold/models/setup/summaries/file_groups/exceptions/__init__.py",
      "src/hscaffold/models/setup/summaries/file_groups/exceptions/summary_file_group_exceptions.py",
      "src/hscaffold/models/setup/summaries/clashes/__init__.py",
      "src/hscaffold/models/setup/summaries/clashes/summary_clash.py",
      "src/hscaffold/models/setup/summaries/clashes/exceptions/__init__.py",
      "src/hscaffold/models/setup/summaries/clashes/exceptions/summary_clash_exceptions.py"
    ],
    "brief": "Create the Pydantic models that hold the summary of what `hscaffold init` will write: the answers, the files grouped by source, the clashes, the skipped choices and the warnings. Specifications: UC-F1-06 (docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md), S-F1-03 (docs/specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md), BR-F1-01 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).\n\nThe new feature folder is `src/hscaffold/models/setup/`, with one entity folder, `summaries/`. Its parts are in the sub-folders `file_groups/` and `clashes/`, and every file name starts with `summary` or `setup_summary` (the entity-folder rule of tests/conventions).\n\nFollow D37 and AGENT.md \"Pydantic models\", \"Exceptions\" and \"Data and enums\":\n- `ConfigDict(extra=\"forbid\", frozen=True)`;\n- every field has a `Field(description=...)` and a `validate_<field>` (mode=\"before\") raising its own exception;\n- `None` becomes the default;\n- strings are stripped and an empty one is refused;\n- enums are @unique StrEnums with kebab-case values, sorted by name in `enums.py`, members listed under `Attributes:`;\n- exceptions are grouped per model, base first, re-exported by each `exceptions/__init__.py` with a sorted `__all__`;\n- the models import only `hscaffold.models` and `hscaffold.exceptions`, never log, and have no @classmethod;\n- Google docstrings, British English.\n\nInterface (the tests and the code meet on it): Module `hscaffold.models.setup.summaries.enums` (enums sorted by name, each @unique StrEnum):\n    class SummaryChoice(StrEnum): EDIT = \"edit\"; NO = \"no\"; YES = \"yes\"\n    class SummaryGroupKind(StrEnum): AI_TOOL = \"ai-tool\"; HARNESS = \"harness\"; MODULE = \"module\"; SKELETON = \"skeleton\"\n    class SummaryStep(StrEnum): AI_TOOLS = \"ai-tools\"; GIT = \"git\"; LANGUAGES = \"languages\"; MODULES = \"modules\"; PROJECT = \"project\"; PROJECT_MANAGEMENT = \"project-management\"\n\nModule `hscaffold.models.setup.summaries.file_groups.summary_file_group`:\n    class SummaryFileGroup(BaseModel)   # model_config = ConfigDict(extra=\"forbid\", frozen=True); an unknown key raises pydantic ValidationError\n        kind: SummaryGroupKind                 # a SummaryGroupKind or its value, else SESummaryFileGroupInvalidKind\n        source: str                            # pack id, AI tool id or \"harness\"; stripped, non-empty, else SESummaryFileGroupInvalidSource\n        step: SummaryStep                      # the wizard step that chose the source, else SESummaryFileGroupInvalidStep\n        paths: List[str] = Field(default_factory=list)   # None -> []; each a stripped, non-empty, relative POSIX path: no leading \"/\", no \"\\\\\", no \"..\" part, no duplicate; else SESummaryFileGroupInvalidPaths\n        validators: validate_kind, validate_source, validate_step, validate_paths (field_validator, mode=\"before\", (cls, value: JsonValue) -> JsonValue)\nModule `hscaffold.models.setup.summaries.file_groups.exceptions` (from summary_file_group_exceptions.py):\n    SEInvalidSummaryFileGroupException(SEInvalidModelException); SESummaryFileGroupInvalidKind, SESummaryFileGroupInvalidPaths, SESummaryFileGroupInvalidSource, SESummaryFileGroupInvalidStep (each subclass of the base), built as (cause: str, action: str)\n\nModule `hscaffold.models.setup.summaries.clashes.summary_clash`:\n    class SummaryClash(BaseModel)   # extra=\"forbid\", frozen=True\n        path: str                  # the file claimed twice; stripped, non-empty, relative POSIX, else SESummaryClashInvalidPath\n        sources: List[str]         # at least two distinct, non-empty sources, in the order they claimed it, else SESummaryClashInvalidSources\n        steps: List[SummaryStep]   # at least one, distinct, in the order of the sources, else SESummaryClashInvalidSteps\nModule `hscaffold.models.setup.summaries.clashes.exceptions` (from summary_clash_exceptions.py):\n    SEInvalidSummaryClashException(SEInvalidModelException); SESummaryClashInvalidPath, SESummaryClashInvalidSources, SESummaryClashInvalidSteps\n\nModule `hscaffold.models.setup.summaries.summary`:\n    class SetupSummary(BaseModel)   # extra=\"forbid\", frozen=True\n        folder: str                                        # the project folder; stripped, non-empty, else SESetupSummaryInvalidFolder\n        answers: Dict[str, str] = Field(default_factory=dict)       # harness.yaml top-level key -> answer line, in file order; None -> {}; an empty key or value -> SESetupSummaryInvalidAnswers\n        groups: List[SummaryFileGroup] = Field(default_factory=list)  # None -> []; not a list -> SESetupSummaryInvalidGroups\n        clashes: List[SummaryClash] = Field(default_factory=list)     # None -> []; not a list -> SESetupSummaryInvalidClashes\n        skipped: List[str] = Field(default_factory=list)   # None -> []; an empty item -> SESetupSummaryInvalidSkipped\n        warnings: List[str] = Field(default_factory=list)  # None -> []; an empty item -> SESetupSummaryInvalidWarnings\n        @property file_count -> int            # sum of len(group.paths)\n        @property folders -> List[str]         # sorted distinct PurePosixPath(path).parent of every path, \".\" for a root file\n        @property is_clashing -> bool          # bool(clashes)\nModule `hscaffold.models.setup.summaries.exceptions` (from setup_summary_exceptions.py):\n    SEInvalidSetupSummaryException(SEInvalidModelException); SESetupSummaryInvalidAnswers, SESetupSummaryInvalidClashes, SESetupSummaryInvalidFolder, SESetupSummaryInvalidGroups, SESetupSummaryInvalidSkipped, SESetupSummaryInvalidWarnings\nSEInvalidModelException is from hscaffold.exceptions.",
    "done_when": "`uv run pytest tests/models/setup -n 2` and `uv run pytest tests/conventions -n 2` pass; `uv run ruff check src/hscaffold/models/setup` and `uv run mypy src/hscaffold` report nothing.",
    "interface": "Module `hscaffold.models.setup.summaries.enums` (enums sorted by name, each @unique StrEnum):\n    class SummaryChoice(StrEnum): EDIT = \"edit\"; NO = \"no\"; YES = \"yes\"\n    class SummaryGroupKind(StrEnum): AI_TOOL = \"ai-tool\"; HARNESS = \"harness\"; MODULE = \"module\"; SKELETON = \"skeleton\"\n    class SummaryStep(StrEnum): AI_TOOLS = \"ai-tools\"; GIT = \"git\"; LANGUAGES = \"languages\"; MODULES = \"modules\"; PROJECT = \"project\"; PROJECT_MANAGEMENT = \"project-management\"\n\nModule `hscaffold.models.setup.summaries.file_groups.summary_file_group`:\n    class SummaryFileGroup(BaseModel)   # model_config = ConfigDict(extra=\"forbid\", frozen=True); an unknown key raises pydantic ValidationError\n        kind: SummaryGroupKind                 # a SummaryGroupKind or its value, else SESummaryFileGroupInvalidKind\n        source: str                            # pack id, AI tool id or \"harness\"; stripped, non-empty, else SESummaryFileGroupInvalidSource\n        step: SummaryStep                      # the wizard step that chose the source, else SESummaryFileGroupInvalidStep\n        paths: List[str] = Field(default_factory=list)   # None -> []; each a stripped, non-empty, relative POSIX path: no leading \"/\", no \"\\\\\", no \"..\" part, no duplicate; else SESummaryFileGroupInvalidPaths\n        validators: validate_kind, validate_source, validate_step, validate_paths (field_validator, mode=\"before\", (cls, value: JsonValue) -> JsonValue)\nModule `hscaffold.models.setup.summaries.file_groups.exceptions` (from summary_file_group_exceptions.py):\n    SEInvalidSummaryFileGroupException(SEInvalidModelException); SESummaryFileGroupInvalidKind, SESummaryFileGroupInvalidPaths, SESummaryFileGroupInvalidSource, SESummaryFileGroupInvalidStep (each subclass of the base), built as (cause: str, action: str)\n\nModule `hscaffold.models.setup.summaries.clashes.summary_clash`:\n    class SummaryClash(BaseModel)   # extra=\"forbid\", frozen=True\n        path: str                  # the file claimed twice; stripped, non-empty, relative POSIX, else SESummaryClashInvalidPath\n        sources: List[str]         # at least two distinct, non-empty sources, in the order they claimed it, else SESummaryClashInvalidSources\n        steps: List[SummaryStep]   # at least one, distinct, in the order of the sources, else SESummaryClashInvalidSteps\nModule `hscaffold.models.setup.summaries.clashes.exceptions` (from summary_clash_exceptions.py):\n    SEInvalidSummaryClashException(SEInvalidModelException); SESummaryClashInvalidPath, SESummaryClashInvalidSources, SESummaryClashInvalidSteps\n\nModule `hscaffold.models.setup.summaries.summary`:\n    class SetupSummary(BaseModel)   # extra=\"forbid\", frozen=True\n        folder: str                                        # the project folder; stripped, non-empty, else SESetupSummaryInvalidFolder\n        answers: Dict[str, str] = Field(default_factory=dict)       # harness.yaml top-level key -> answer line, in file order; None -> {}; an empty key or value -> SESetupSummaryInvalidAnswers\n        groups: List[SummaryFileGroup] = Field(default_factory=list)  # None -> []; not a list -> SESetupSummaryInvalidGroups\n        clashes: List[SummaryClash] = Field(default_factory=list)     # None -> []; not a list -> SESetupSummaryInvalidClashes\n        skipped: List[str] = Field(default_factory=list)   # None -> []; an empty item -> SESetupSummaryInvalidSkipped\n        warnings: List[str] = Field(default_factory=list)  # None -> []; an empty item -> SESetupSummaryInvalidWarnings\n        @property file_count -> int            # sum of len(group.paths)\n        @property folders -> List[str]         # sorted distinct PurePosixPath(path).parent of every path, \".\" for a root file\n        @property is_clashing -> bool          # bool(clashes)\nModule `hscaffold.models.setup.summaries.exceptions` (from setup_summary_exceptions.py):\n    SEInvalidSetupSummaryException(SEInvalidModelException); SESetupSummaryInvalidAnswers, SESetupSummaryInvalidClashes, SESetupSummaryInvalidFolder, SESetupSummaryInvalidGroups, SESetupSummaryInvalidSkipped, SESetupSummaryInvalidWarnings\nSEInvalidModelException is from hscaffold.exceptions.",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "Write harness.yaml to a temporary name and rename it",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/config/harness_config_file.py"
    ],
    "brief": "Change `HarnessConfigFile.write` so that a partly written `harness.yaml` is never left. Write the text to a temporary file in the same folder, then move it onto the target with `os.replace`. On any OSError, remove the temporary file and raise `SEHarnessFileUnwritable` naming the file and the cause. Specifications: UC-F1-06 error flow 5 (docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md#error-flows, the Proposed temporary name and rename, taken as written), BR-F1-01 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), BR-F1-06 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md), I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md: `dump` is the only writer).\n\nAGENT.md names `HarnessConfigFile` as the one class that reads and writes harness.yaml, so the change goes here and nowhere else. Keep every other method unchanged. Logging:\n- `DEBUG` for the temporary name;\n- `INFO` once the file is written;\n- `ERROR` with `type(error).__name__` just before raising;\n- never the YAML text or a value.\nOpen files with `encoding=\"utf-8\"` and `newline=\"\\n\"`. Put the new private helper under \"Internal Helpers Methods\", and keep the class's Google docstrings complete.\n\nInterface (the tests and the code meet on it): Module `hscaffold.config.harness_config_file`, class HarnessConfigFile (existing; signatures unchanged):\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def load(self, path: Path) -> HarnessConfig\n    def validate(self, data: JsonValue) -> HarnessConfig\n    def dump(self, config: HarnessSection) -> str      # raises SEHarnessConfigCredential before rendering a credential key\n    def write(self, config: HarnessSection, path: Path) -> None   # changed behaviour:\n        1. text = self.dump(config); a credential raises SEHarnessConfigCredential and nothing is created\n        2. the text is written (UTF-8, newline=\"\\n\") to a temporary file in path.parent whose name starts with f\".{path.name}.\" and ends with \".tmp\", then moved onto path with os.replace\n        3. on OSError at any point, the temporary file is removed if it exists and SEHarnessFileUnwritable is raised, cause f\"Cannot write {path}: {reason}.\" (reason = error.strerror, or type(error).__name__ when it has none), action \"Check that the folder exists and that you may write to it.\"; an existing path is left as it was\n        4. on success the folder holds path and no temporary file\n    new private helper allowed: def _replace(self, text: str, path: Path) -> None\nExceptions: SEHarnessFileUnwritable(SEHarnessFileError(SEError)) from hscaffold.config.exceptions, EXIT_CODE inherited from SEError (ExitCode.FAILURE); SEHarnessConfigCredential from hscaffold.models.config.harness_config.exceptions; ExitCode from hscaffold.exceptions.enums.",
    "done_when": "`uv run pytest tests/config -n 2` and `uv run pytest tests/conventions -n 2` pass; `uv run ruff check src/hscaffold/config` and `uv run mypy src/hscaffold` report nothing.",
    "interface": "Module `hscaffold.config.harness_config_file`, class HarnessConfigFile (existing; signatures unchanged):\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def load(self, path: Path) -> HarnessConfig\n    def validate(self, data: JsonValue) -> HarnessConfig\n    def dump(self, config: HarnessSection) -> str      # raises SEHarnessConfigCredential before rendering a credential key\n    def write(self, config: HarnessSection, path: Path) -> None   # changed behaviour:\n        1. text = self.dump(config); a credential raises SEHarnessConfigCredential and nothing is created\n        2. the text is written (UTF-8, newline=\"\\n\") to a temporary file in path.parent whose name starts with f\".{path.name}.\" and ends with \".tmp\", then moved onto path with os.replace\n        3. on OSError at any point, the temporary file is removed if it exists and SEHarnessFileUnwritable is raised, cause f\"Cannot write {path}: {reason}.\" (reason = error.strerror, or type(error).__name__ when it has none), action \"Check that the folder exists and that you may write to it.\"; an existing path is left as it was\n        4. on success the folder holds path and no temporary file\n    new private helper allowed: def _replace(self, text: str, path: Path) -> None\nExceptions: SEHarnessFileUnwritable(SEHarnessFileError(SEError)) from hscaffold.config.exceptions, EXIT_CODE inherited from SEError (ExitCode.FAILURE); SEHarnessConfigCredential from hscaffold.models.config.harness_config.exceptions; ExitCode from hscaffold.exceptions.enums.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "Implement SummaryBuilder",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K07",
      "K08"
    ],
    "files": [
      "src/hscaffold/modules/setup/summaries/__init__.py",
      "src/hscaffold/modules/setup/summaries/summary_builder.py"
    ],
    "brief": "Build the summary of what the setup will write from the answers (`HarnessConfig`), the language packs and the AI tool adapters, without writing or reading anything on disk. Specifications: UC-F1-06 main flow steps 1 and 2 and error flow 1 (docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md), S-F1-03 (docs/specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md), BR-F1-01 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), D39 (docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md), REQ-T09-01 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md), Repository layout (docs/specs/03-technical/repository-layout.md#rules-of-the-layout).\n\nThe class lives in the entity folder `src/hscaffold/modules/setup/summaries/` (the feature folder is `modules/setup/`). Write it to AGENT.md:\n- it takes its logger last and stores it itself, logging DEBUG for steps, INFO for what was built and WARNING for each clash found;\n- data goes in `ClassVar` constants, and there is no module-level code but the `ReaderT` type variable;\n- banners, then Google docstrings, typing from `typing`, British English.\nIt must not import a pack or an adapter package, only the interfaces `hscaffold.packs.language_pack` and `hscaffold.adapters.ai.ai_tool`. It builds no runnable and is not one (no `run`). Keep the build in memory and fast (under two seconds for four AI tools and two packs, docs/specs/05-non-functional/performance.md).\n\nInterface (the tests and the code meet on it): Module `hscaffold.modules.setup.summaries.summary_builder` (file src/hscaffold/modules/setup/summaries/summary_builder.py):\n\nReaderT = TypeVar(\"ReaderT\", bound=AgentOutputReader)   # AgentOutputReader from hscaffold.adapters.ai.agent_output\n\nclass SummaryBuilder:\n    HARNESS_FILE: ClassVar[str] = \"harness.yaml\"\n    HARNESS_SOURCE: ClassVar[str] = \"harness\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def toolchains(self, packs: Sequence[LanguagePack]) -> Dict[str, List[str]]\n        # {pack.describe().id: list(pack.describe().toolchains)}\n    def pack_group(self, pack: LanguagePack, config: HarnessConfig, folders: Sequence[str]) -> SummaryFileGroup\n        # kind SummaryGroupKind.SKELETON, source pack.describe().id, step SummaryStep.LANGUAGES, paths [f.target_path for f in pack.skeleton(config, folders)]\n    def ai_tool_group(self, adapter: AiToolAdapter[ReaderT], tool: AiToolConfig, config: HarnessConfig) -> SummaryFileGroup\n        # kind SummaryGroupKind.AI_TOOL, source tool.id.value, step SummaryStep.AI_TOOLS, paths [spec.path for spec in adapter.files(config, tool.scope)]\n    def build(self, config: HarnessConfig, folder: Path, groups: Sequence[SummaryFileGroup], skipped: Sequence[str] = (), warnings: Sequence[str] = ()) -> SetupSummary\n        # folder=str(folder); answers, in this order:\n        #   \"project\" -> config.project.name\n        #   \"languages\" -> \", \".join(id, or f\"{id} ({toolchain})\" when toolchain is not None), or \"none\"\n        #   \"git\" -> f\"{host}, main: {main_branch}, development: {development_branch}\"\n        #   \"project-management\" -> the tool value\n        #   \"ai-tools\" -> \", \".join(f\"{id} ({scope})\"), or \"none\"\n        #   \"modules\" -> \"on: <names on, comma-separated>; off: <names off, or none>\"\n        # groups: the given groups in order, then SummaryFileGroup(kind=HARNESS, source=\"harness\", step=SummaryStep.PROJECT, paths=[\"harness.yaml\"])\n        # clashes: one SummaryClash per path claimed by two or more groups, in first-claim order: sources in group order, steps distinct in group order\n        # skipped, warnings copied; reads and writes nothing on disk\nTypes used: LanguagePack (hscaffold.packs.language_pack: describe() -> PackDescription with id, toolchains; skeleton(config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile] with target_path); AiToolAdapter (hscaffold.adapters.ai.ai_tool: files(config: HarnessConfig, scope: AiToolScope) -> List[FileSpec] with path); AiToolConfig (hscaffold.models.config.ai_tools.ai_tool_config: id: AiToolId, scope: AiToolScope); HarnessConfig (hscaffold.models.config.harness_config.harness_config, languages: List[LanguageConfig] with id and toolchain: Optional[str]); SummaryFileGroup(kind, source, step, paths) from hscaffold.models.setup.summaries.file_groups.summary_file_group; SummaryClash(path, sources, steps) from hscaffold.models.setup.summaries.clashes.summary_clash; SetupSummary(folder, answers, groups, clashes, skipped, warnings; file_count, folders, is_clashing) from hscaffold.models.setup.summaries.summary; SummaryGroupKind, SummaryStep from hscaffold.models.setup.summaries.enums.",
    "done_when": "`uv run pytest tests/setup/summaries/test_summary_builder.py -n 2` and `uv run pytest tests/conventions -n 2` pass; `uv run ruff check src/hscaffold/modules/setup` and `uv run mypy src/hscaffold` report nothing.",
    "interface": "Module `hscaffold.modules.setup.summaries.summary_builder` (file src/hscaffold/modules/setup/summaries/summary_builder.py):\n\nReaderT = TypeVar(\"ReaderT\", bound=AgentOutputReader)   # AgentOutputReader from hscaffold.adapters.ai.agent_output\n\nclass SummaryBuilder:\n    HARNESS_FILE: ClassVar[str] = \"harness.yaml\"\n    HARNESS_SOURCE: ClassVar[str] = \"harness\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def toolchains(self, packs: Sequence[LanguagePack]) -> Dict[str, List[str]]\n        # {pack.describe().id: list(pack.describe().toolchains)}\n    def pack_group(self, pack: LanguagePack, config: HarnessConfig, folders: Sequence[str]) -> SummaryFileGroup\n        # kind SummaryGroupKind.SKELETON, source pack.describe().id, step SummaryStep.LANGUAGES, paths [f.target_path for f in pack.skeleton(config, folders)]\n    def ai_tool_group(self, adapter: AiToolAdapter[ReaderT], tool: AiToolConfig, config: HarnessConfig) -> SummaryFileGroup\n        # kind SummaryGroupKind.AI_TOOL, source tool.id.value, step SummaryStep.AI_TOOLS, paths [spec.path for spec in adapter.files(config, tool.scope)]\n    def build(self, config: HarnessConfig, folder: Path, groups: Sequence[SummaryFileGroup], skipped: Sequence[str] = (), warnings: Sequence[str] = ()) -> SetupSummary\n        # folder=str(folder); answers, in this order:\n        #   \"project\" -> config.project.name\n        #   \"languages\" -> \", \".join(id, or f\"{id} ({toolchain})\" when toolchain is not None), or \"none\"\n        #   \"git\" -> f\"{host}, main: {main_branch}, development: {development_branch}\"\n        #   \"project-management\" -> the tool value\n        #   \"ai-tools\" -> \", \".join(f\"{id} ({scope})\"), or \"none\"\n        #   \"modules\" -> \"on: <names on, comma-separated>; off: <names off, or none>\"\n        # groups: the given groups in order, then SummaryFileGroup(kind=HARNESS, source=\"harness\", step=SummaryStep.PROJECT, paths=[\"harness.yaml\"])\n        # clashes: one SummaryClash per path claimed by two or more groups, in first-claim order: sources in group order, steps distinct in group order\n        # skipped, warnings copied; reads and writes nothing on disk\nTypes used: LanguagePack (hscaffold.packs.language_pack: describe() -> PackDescription with id, toolchains; skeleton(config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile] with target_path); AiToolAdapter (hscaffold.adapters.ai.ai_tool: files(config: HarnessConfig, scope: AiToolScope) -> List[FileSpec] with path); AiToolConfig (hscaffold.models.config.ai_tools.ai_tool_config: id: AiToolId, scope: AiToolScope); HarnessConfig (hscaffold.models.config.harness_config.harness_config, languages: List[LanguageConfig] with id and toolchain: Optional[str]); SummaryFileGroup(kind, source, step, paths) from hscaffold.models.setup.summaries.file_groups.summary_file_group; SummaryClash(path, sources, steps) from hscaffold.models.setup.summaries.clashes.summary_clash; SetupSummary(folder, answers, groups, clashes, skipped, warnings; file_count, folders, is_clashing) from hscaffold.models.setup.summaries.summary; SummaryGroupKind, SummaryStep from hscaffold.models.setup.summaries.enums.",
    "wave": 3
  },
  {
    "id": "K13",
    "title": "README of models/config: the languages entry and its toolchain",
    "agent": "doc-writer",
    "depends_on": [
      "K07"
    ],
    "files": [
      "src/hscaffold/models/config/README.md",
      "src/hscaffold/models/config/.graphify/graph.svg",
      "src/hscaffold/models/config/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Update `src/hscaffold/models/config/README.md` for the new `languages/` folder (`LanguageConfig`) and the changed `HarnessConfig.languages`. Cover:\n- an entry is a bare pack id or `{id, toolchain}`, written back as it was read;\n- a toolchain its pack does not declare is refused with the pack's toolchains named (`check_toolchains`);\n- `without_default_toolchains` turns a pack's first toolchain into a bare id.\nUpdate the folder table, the fields table, the Mermaid class diagram, the mechanism steps and the structure tree. Cite E-F1-01 (docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md), D39 (docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md) and I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), as links relative to the README. Update the status note so it names T2.06. Follow the `readme` skill (.claude/skills/readme/) and TKT-29. Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/models/config`. Leave the container READMEs (`src/hscaffold/models/README.md`, `src/hscaffold/README.md`) alone: integration redraws them. Write in British English with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/models/config` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K14",
    "title": "README of the new models/setup package",
    "agent": "doc-writer",
    "depends_on": [
      "K08"
    ],
    "files": [
      "src/hscaffold/models/setup/README.md",
      "src/hscaffold/models/setup/.graphify/graph.svg",
      "src/hscaffold/models/setup/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Write `src/hscaffold/models/setup/README.md` for the new models of the setup summary: `SetupSummary`, `SummaryFileGroup`, `SummaryClash` and the enums `SummaryChoice`, `SummaryGroupKind` and `SummaryStep`. Say what each holds and which rule refuses what. Explain why a clash names the path, the sources and the steps (the person returns to the step that chose them). Note that the models never log and never write. Include a Mermaid class diagram, the structure tree and the related links. Cite UC-F1-06 (docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md), S-F1-03 (docs/specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md) and BR-F1-01 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), as links relative to the README. Follow the `readme` skill (.claude/skills/readme/), with the shape of `src/hscaffold/models/config/README.md`, and TKT-29. Draw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/models/setup`. Leave the container `src/hscaffold/models/README.md` alone. Write in British English with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/models/setup` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K16",
    "title": "README of config: the atomic write of harness.yaml",
    "agent": "doc-writer",
    "depends_on": [
      "K09"
    ],
    "files": [
      "src/hscaffold/config/README.md",
      "src/hscaffold/config/.graphify/graph.svg",
      "src/hscaffold/config/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Update `src/hscaffold/config/README.md` for the new behaviour of `HarnessConfigFile.write`:\n- a credential is refused before anything is created;\n- the text goes to a temporary file beside the target, which `os.replace` then moves onto it;\n- on failure the temporary file is removed and `SEHarnessFileUnwritable` names the file and the cause, so no partly written harness.yaml is ever left.\nAlso mention that `languages` entries may be `{id, toolchain}` and are written back as read. Update the prose, the Mermaid diagram if it shows the write, and the error table. Cite UC-F1-06 error flows (docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md#error-flows), BR-F1-06 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md) and I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md), as links relative to the README. Follow the `readme` skill (.claude/skills/readme/) and TKT-29. Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/config`. Leave the container `src/hscaffold/README.md` alone. Write in British English with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/config` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "Implement SummaryScreen, the S-F1-03 view",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K08",
      "K10"
    ],
    "files": [
      "src/hscaffold/modules/setup/summaries/screens/__init__.py",
      "src/hscaffold/modules/setup/summaries/screens/summary_screen.py"
    ],
    "brief": "Print the summary of S-F1-03 through the terminal kit: the answers, the count of files and folders, one line per group, the skipped choices, the warnings and the clashes. Specifications: S-F1-03 (docs/specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md), UC-F1-06 main flow steps 1 and 2 (docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md), REQ-T09-01 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md), accessibility budget (docs/specs/05-non-functional/accessibility.md: the `[warn]` and `[fail]` words, no escape code under NO_COLOR or in a pipe).\n\nPut the view in the sub-folder `src/hscaffold/modules/setup/summaries/screens/` of the summary entity. It depends on K10, which creates `summaries/__init__.py`. Model it on `src/hscaffold/modules/lifecycle/previews/preview_screen.py`:\n- subclass `TerminalView[SetupSummary]`;\n- print only through the console, so that the theme's icons, words and plain mode apply;\n- the logger goes last and is stored by the class itself, with DEBUG for steps and INFO once shown;\n- labels go in ClassVars, banners and Google docstrings as usual, British English.\n\nInterface (the tests and the code meet on it): Module `hscaffold.modules.setup.summaries.screens.summary_screen` (file src/hscaffold/modules/setup/summaries/screens/summary_screen.py):\n\nclass SummaryScreen(TerminalView[SetupSummary]):   # TerminalView from hscaffold.terminal.views.view (console: TerminalConsole, logger)\n    COMMAND: ClassVar[str] = \"init\"\n    TITLE: ClassVar[str] = \"Summary\"\n    LABELS: ClassVar[Dict[str, str]] = {\"project\": \"Project\", \"languages\": \"Languages\", \"git\": \"Git host\", \"project-management\": \"Management\", \"ai-tools\": \"AI tools\", \"modules\": \"Modules\"}\n    PATHS_SHOWN: ClassVar[int] = 3\n    CLASH_ACTION: ClassVar[str] = \"Choose one source for it or change the answers of the step that chose them.\"\n    def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    def display(self, summary: SetupSummary) -> None, in this order:\n        1. console.header(COMMAND, TITLE), then console.text(f\"Folder {summary.folder}\")\n        2. console.table([(LABELS.get(key, key), value) for key, value in summary.answers.items()], (\"Answer\", \"Value\"))\n        3. console.text(f\"Will write {summary.file_count} files in {len(summary.folders)} folders\")\n        4. per group, console.text(f\"{group.source}  {count label}  {first PATHS_SHOWN paths joined by ', '}\" + \" ...\" when the group has more than PATHS_SHOWN paths); count label \"1 file\" or \"<n> files\"\n        5. per skipped item, console.line(LineKind.SKIPPED, item)\n        6. per warning, console.line(LineKind.WARNING, warning)\n        7. per clash, console.line(LineKind.FAILED, f\"{' and '.join(clash.sources)} both write {clash.path}\"), then once console.line(LineKind.NEXT_STEP, CLASH_ACTION) when there is a clash\n    Prints only through the console, asks nothing, writes no file.\nTypes: TerminalConsole (hscaffold.terminal.consoles.console: header(command, title), text(text, role=None), line(kind: LineKind, text), table(rows, headers)); LineKind (hscaffold.terminal.themes.enums: DONE, FAILED, INFORMATION, NEXT_STEP, REFUSED, RUNNING, SKIPPED, WAITING, WARNING); ModeProbe (hscaffold.terminal.modes.mode: ModeProbe(environment=None, stdout=None, stdin=None, plain=False, non_interactive=False)); SetupSummary from hscaffold.models.setup.summaries.summary (folder: str, answers: Dict[str, str], groups: List[SummaryFileGroup(kind, source, step, paths)], clashes: List[SummaryClash(path, sources, steps)], skipped: List[str], warnings: List[str]; file_count, folders, is_clashing).",
    "done_when": "`uv run pytest tests/setup/summaries/screens -n 2` and `uv run pytest tests/conventions -n 2` pass; `uv run ruff check src/hscaffold/modules/setup` and `uv run mypy src/hscaffold` report nothing.",
    "interface": "Module `hscaffold.modules.setup.summaries.screens.summary_screen` (file src/hscaffold/modules/setup/summaries/screens/summary_screen.py):\n\nclass SummaryScreen(TerminalView[SetupSummary]):   # TerminalView from hscaffold.terminal.views.view (console: TerminalConsole, logger)\n    COMMAND: ClassVar[str] = \"init\"\n    TITLE: ClassVar[str] = \"Summary\"\n    LABELS: ClassVar[Dict[str, str]] = {\"project\": \"Project\", \"languages\": \"Languages\", \"git\": \"Git host\", \"project-management\": \"Management\", \"ai-tools\": \"AI tools\", \"modules\": \"Modules\"}\n    PATHS_SHOWN: ClassVar[int] = 3\n    CLASH_ACTION: ClassVar[str] = \"Choose one source for it or change the answers of the step that chose them.\"\n    def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    def display(self, summary: SetupSummary) -> None, in this order:\n        1. console.header(COMMAND, TITLE), then console.text(f\"Folder {summary.folder}\")\n        2. console.table([(LABELS.get(key, key), value) for key, value in summary.answers.items()], (\"Answer\", \"Value\"))\n        3. console.text(f\"Will write {summary.file_count} files in {len(summary.folders)} folders\")\n        4. per group, console.text(f\"{group.source}  {count label}  {first PATHS_SHOWN paths joined by ', '}\" + \" ...\" when the group has more than PATHS_SHOWN paths); count label \"1 file\" or \"<n> files\"\n        5. per skipped item, console.line(LineKind.SKIPPED, item)\n        6. per warning, console.line(LineKind.WARNING, warning)\n        7. per clash, console.line(LineKind.FAILED, f\"{' and '.join(clash.sources)} both write {clash.path}\"), then once console.line(LineKind.NEXT_STEP, CLASH_ACTION) when there is a clash\n    Prints only through the console, asks nothing, writes no file.\nTypes: TerminalConsole (hscaffold.terminal.consoles.console: header(command, title), text(text, role=None), line(kind: LineKind, text), table(rows, headers)); LineKind (hscaffold.terminal.themes.enums: DONE, FAILED, INFORMATION, NEXT_STEP, REFUSED, RUNNING, SKIPPED, WAITING, WARNING); ModeProbe (hscaffold.terminal.modes.mode: ModeProbe(environment=None, stdout=None, stdin=None, plain=False, non_interactive=False)); SetupSummary from hscaffold.models.setup.summaries.summary (folder: str, answers: Dict[str, str], groups: List[SummaryFileGroup(kind, source, step, paths)], clashes: List[SummaryClash(path, sources, steps)], skipped: List[str], warnings: List[str]; file_count, folders, is_clashing).",
    "wave": 4
  },
  {
    "id": "K12",
    "title": "Implement SummaryConfirmation: y writes harness.yaml, n writes nothing, e returns to a step",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K07",
      "K08",
      "K09",
      "K11"
    ],
    "files": [
      "src/hscaffold/modules/setup/confirmations/__init__.py",
      "src/hscaffold/modules/setup/confirmations/confirmation.py"
    ],
    "brief": "Implement the UC-F1-06 step. It checks the chosen toolchains, shows the summary, and asks \"Write these files?\" with a default of no. On no it prints \"Nothing was written.\". On edit it asks which step to change. On yes it saves `harness.yaml` atomically, with every answer, no credential, and each non-default toolchain as `{id, toolchain}`. On a clash it returns to the step that chose the file without writing. Specifications: UC-F1-06 (docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md), S-F1-03 Actions and States (docs/specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md), BR-F1-01 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), BR-F1-02 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md), BR-F1-06 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md), REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md), REQ-T09-01 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md), D12 (docs/specs/06-decisions/product/d12-wizard-and-configuration-file.md), D19 (docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md), D39 (docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md).\n\nThe class lives in the entity folder `src/hscaffold/modules/setup/confirmations/`. It is not a runnable (no `run`, `start` or `stop`). The collaborators it builds by default are created without a logger. It never logs an answer, a value or the YAML text: only paths, choices and exception type names. It logs ERROR just before each re-raise. The wiring into `hscaffold init` (commands/), `--dry-run` and the setup state are not part of this ticket: the caller maps the returned choice to its exit code. Follow AGENT.md: banners, Google docstrings, typing from `typing`, British English, and the \"Messages\" rule.\n\nInterface (the tests and the code meet on it): Module `hscaffold.modules.setup.confirmations.confirmation` (file src/hscaffold/modules/setup/confirmations/confirmation.py):\n\nclass SummaryConfirmation:\n    HARNESS_FILE: ClassVar[str] = \"harness.yaml\"\n    QUESTION: ClassVar[str] = \"Write these files? y yes, n no, e edit an answer, default n\"\n    STEP_QUESTION: ClassVar[str] = \"Which step do you want to change?\"\n    ANSWER_FROM: ClassVar[str] = \"--config harness.yaml\"\n    NOTHING_WRITTEN: ClassVar[str] = \"Nothing was written.\"\n    KEYS: ClassVar[Dict[str, SummaryChoice]] = {\"y\": SummaryChoice.YES, \"n\": SummaryChoice.NO, \"e\": SummaryChoice.EDIT}\n    def __init__(self, console: Optional[TerminalConsole] = None, screen: Optional[SummaryScreen] = None, config_file: Optional[HarnessConfigFile] = None, logger: Optional[Logger] = None) -> None\n        # console defaults to TerminalConsole(); screen to SummaryScreen(self.console); config_file to HarnessConfigFile()\n    def ask(self) -> SummaryChoice\n        # ChoicePrompt(console, QUESTION, ANSWER_FROM, [\"y\", \"n\", \"e\"], default=\"n\").ask() mapped through KEYS; an empty line is NO\n    def ask_step(self) -> SummaryStep\n        # ChoicePrompt(console, STEP_QUESTION, ANSWER_FROM, [step.value for step in SummaryStep]).ask() -> SummaryStep(value)\n    def confirm(self, summary: SetupSummary, config: HarnessConfig, toolchains: Mapping[str, Sequence[str]]) -> Tuple[SummaryChoice, Optional[SummaryStep]]\n        1. config.check_toolchains(toolchains); SELanguageConfigUnknownToolchain is logged at ERROR and re-raised before anything is shown or written\n        2. self.screen.display(summary)\n        3. summary.is_clashing -> returns (SummaryChoice.EDIT, summary.clashes[0].steps[0]) without asking; nothing written\n        4. self.ask():\n           NO   -> console.line(LineKind.INFORMATION, NOTHING_WRITTEN); returns (SummaryChoice.NO, None)\n           EDIT -> returns (SummaryChoice.EDIT, self.ask_step()); nothing written\n           YES  -> path = Path(summary.folder) / HARNESS_FILE; self.config_file.write(config.without_default_toolchains(toolchains), path); console.line(LineKind.DONE, f\"Wrote {path}.\"); returns (SummaryChoice.YES, None)\n        Raises: SELanguageConfigUnknownToolchain; SEHarnessFileUnwritable and SEHarnessConfigCredential from write (logged at ERROR, re-raised, EXIT_CODE ExitCode.FAILURE for the first); SETerminalNonInteractiveError when nobody can answer\nTypes: ChoicePrompt (hscaffold.terminal.prompts.choices.prompt_choice: ChoicePrompt(console, question, answer_from, choices, default=None, help_text=None)); TerminalConsole, ModeProbe, LineKind as in hscaffold.terminal; SETerminalNonInteractiveError from hscaffold.terminal.exceptions; SummaryScreen from hscaffold.modules.setup.summaries.screens.summary_screen (display(summary: SetupSummary) -> None); HarnessConfigFile from hscaffold.config.harness_config_file (load(path) -> HarnessConfig, dump(config) -> str, write(config, path) -> None, atomic); SEHarnessFileUnwritable from hscaffold.config.exceptions; HarnessConfig with check_toolchains(toolchains: Mapping[str, Sequence[str]]) -> None and without_default_toolchains(toolchains) -> HarnessConfig; SELanguageConfigUnknownToolchain from hscaffold.models.config.languages.exceptions; HarnessSection.is_credential(key: str) -> bool from hscaffold.models.config.harness_section; SetupSummary from hscaffold.models.setup.summaries.summary; SummaryClash(path, sources, steps) from hscaffold.models.setup.summaries.clashes.summary_clash; SummaryChoice (EDIT \"edit\", NO \"no\", YES \"yes\") and SummaryStep (AI_TOOLS \"ai-tools\", GIT \"git\", LANGUAGES \"languages\", MODULES \"modules\", PROJECT \"project\", PROJECT_MANAGEMENT \"project-management\") from hscaffold.models.setup.summaries.enums.",
    "done_when": "`uv run pytest tests/setup -n 2` and `uv run pytest tests/conventions -n 2` pass; `uv run ruff check src/hscaffold/modules/setup` and `uv run mypy src/hscaffold` report nothing.",
    "interface": "Module `hscaffold.modules.setup.confirmations.confirmation` (file src/hscaffold/modules/setup/confirmations/confirmation.py):\n\nclass SummaryConfirmation:\n    HARNESS_FILE: ClassVar[str] = \"harness.yaml\"\n    QUESTION: ClassVar[str] = \"Write these files? y yes, n no, e edit an answer, default n\"\n    STEP_QUESTION: ClassVar[str] = \"Which step do you want to change?\"\n    ANSWER_FROM: ClassVar[str] = \"--config harness.yaml\"\n    NOTHING_WRITTEN: ClassVar[str] = \"Nothing was written.\"\n    KEYS: ClassVar[Dict[str, SummaryChoice]] = {\"y\": SummaryChoice.YES, \"n\": SummaryChoice.NO, \"e\": SummaryChoice.EDIT}\n    def __init__(self, console: Optional[TerminalConsole] = None, screen: Optional[SummaryScreen] = None, config_file: Optional[HarnessConfigFile] = None, logger: Optional[Logger] = None) -> None\n        # console defaults to TerminalConsole(); screen to SummaryScreen(self.console); config_file to HarnessConfigFile()\n    def ask(self) -> SummaryChoice\n        # ChoicePrompt(console, QUESTION, ANSWER_FROM, [\"y\", \"n\", \"e\"], default=\"n\").ask() mapped through KEYS; an empty line is NO\n    def ask_step(self) -> SummaryStep\n        # ChoicePrompt(console, STEP_QUESTION, ANSWER_FROM, [step.value for step in SummaryStep]).ask() -> SummaryStep(value)\n    def confirm(self, summary: SetupSummary, config: HarnessConfig, toolchains: Mapping[str, Sequence[str]]) -> Tuple[SummaryChoice, Optional[SummaryStep]]\n        1. config.check_toolchains(toolchains); SELanguageConfigUnknownToolchain is logged at ERROR and re-raised before anything is shown or written\n        2. self.screen.display(summary)\n        3. summary.is_clashing -> returns (SummaryChoice.EDIT, summary.clashes[0].steps[0]) without asking; nothing written\n        4. self.ask():\n           NO   -> console.line(LineKind.INFORMATION, NOTHING_WRITTEN); returns (SummaryChoice.NO, None)\n           EDIT -> returns (SummaryChoice.EDIT, self.ask_step()); nothing written\n           YES  -> path = Path(summary.folder) / HARNESS_FILE; self.config_file.write(config.without_default_toolchains(toolchains), path); console.line(LineKind.DONE, f\"Wrote {path}.\"); returns (SummaryChoice.YES, None)\n        Raises: SELanguageConfigUnknownToolchain; SEHarnessFileUnwritable and SEHarnessConfigCredential from write (logged at ERROR, re-raised, EXIT_CODE ExitCode.FAILURE for the first); SETerminalNonInteractiveError when nobody can answer\nTypes: ChoicePrompt (hscaffold.terminal.prompts.choices.prompt_choice: ChoicePrompt(console, question, answer_from, choices, default=None, help_text=None)); TerminalConsole, ModeProbe, LineKind as in hscaffold.terminal; SETerminalNonInteractiveError from hscaffold.terminal.exceptions; SummaryScreen from hscaffold.modules.setup.summaries.screens.summary_screen (display(summary: SetupSummary) -> None); HarnessConfigFile from hscaffold.config.harness_config_file (load(path) -> HarnessConfig, dump(config) -> str, write(config, path) -> None, atomic); SEHarnessFileUnwritable from hscaffold.config.exceptions; HarnessConfig with check_toolchains(toolchains: Mapping[str, Sequence[str]]) -> None and without_default_toolchains(toolchains) -> HarnessConfig; SELanguageConfigUnknownToolchain from hscaffold.models.config.languages.exceptions; HarnessSection.is_credential(key: str) -> bool from hscaffold.models.config.harness_section; SetupSummary from hscaffold.models.setup.summaries.summary; SummaryClash(path, sources, steps) from hscaffold.models.setup.summaries.clashes.summary_clash; SummaryChoice (EDIT \"edit\", NO \"no\", YES \"yes\") and SummaryStep (AI_TOOLS \"ai-tools\", GIT \"git\", LANGUAGES \"languages\", MODULES \"modules\", PROJECT \"project\", PROJECT_MANAGEMENT \"project-management\") from hscaffold.models.setup.summaries.enums.",
    "wave": 5
  },
  {
    "id": "K15",
    "title": "README of modules/setup: the summary and the confirmation",
    "agent": "doc-writer",
    "depends_on": [
      "K10",
      "K11",
      "K12"
    ],
    "files": [
      "src/hscaffold/modules/setup/README.md",
      "src/hscaffold/modules/setup/.graphify/graph.svg",
      "src/hscaffold/modules/setup/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Rewrite `src/hscaffold/modules/setup/README.md`, now a two-line stub, as a full README in the shape of the root one. Describe what T2.06 adds:\n- `SummaryBuilder` lists the answers and the files of each pack and AI tool, plus harness.yaml, and finds the clashes;\n- `SummaryScreen` prints S-F1-03;\n- `SummaryConfirmation` asks y/N/e with a default of no, writes `harness.yaml` only on yes (atomically, through `HarnessConfigFile`, each non-default toolchain as `{id, toolchain}`), prints \"Nothing was written.\" on no, and returns the step to change on edit or on a clash.\nSay what is left to T2.05, T2.07, T2.08 and T2.09: the wizard steps, the generation, the replay, `--dry-run` and the setup state. Include a Mermaid flowchart of the confirmation and the structure tree. Cite UC-F1-06 (docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md), S-F1-03 (docs/specs/02-functional/f01-project-setup/screens/s-f1-03-summary.md), BR-F1-01 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), BR-F1-02 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md), BR-F1-06 (docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md) and D39 (docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md), as links relative to the README. Follow the `readme` skill (.claude/skills/readme/) and TKT-29. Draw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/modules/setup`. Leave the container `src/hscaffold/modules/README.md` alone. Write in British English with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/modules/setup` prints nothing.",
    "interface": "",
    "wave": 6
  }
]
```

</details>
