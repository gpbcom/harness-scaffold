# 🧭 Planner facts: T4.01

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `86d8cf6` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

- None: no other ticket is open or waiting to be merged.

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `pyproject.toml` | free |
| `src/hscaffold/README.md` | free |
| `src/hscaffold/adapters/README.md` | free |
| `src/hscaffold/adapters/ai/README.md` | free |
| `src/hscaffold/adapters/git/README.md` | free |
| `src/hscaffold/adapters/pm/README.md` | free |
| `src/hscaffold/models/README.md` | free |
| `src/hscaffold/modules/README.md` | free |
| `src/hscaffold/packs/README.md` | free |
| `uv.lock` | free |

The other 2 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/commands, src/hscaffold/credentials, src/hscaffold/models, tests/credentials). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

| Folder | Python files | Open tickets adding files |
| --- | --- | --- |
| `src/hscaffold/commands` | 5 of 5 | none |

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T0.05

Commits on `origin/develop`: `c8fbd9f02` T0.05: help tests read plain text on GitHub Actions too; `aca7b4d6c` T0.05: Package, entry point and `hscaffold --version`.

- `hscaffold.terminal.version_flag`: class `VersionFlag`
  - `def __init__(self, name: str, version: str, logger: Optional[Logger]=None) -> None`
  - `def show(self, given: bool, stop: Callable[[], NoReturn]) -> None`

### T0.06

Commits on `origin/develop`: `9106b3ade` T0.06: `harness.yaml` model and its validation.

- `hscaffold.config.exceptions`: re-exports `SEHarnessFileError`, `SEHarnessFileKeyInvalid`, `SEHarnessFileMissing`, `SEHarnessFileUnparsable`, `SEHarnessFileUnreadable`, `SEHarnessFileUnwritable`
- `hscaffold.config.exceptions.harness_file_errors`: class `SEHarnessFileError(SEError)`; class `SEHarnessFileKeyInvalid(SEHarnessFileError)`; class `SEHarnessFileMissing(SEHarnessFileError)`; class `SEHarnessFileUnparsable(SEHarnessFileError)`; class `SEHarnessFileUnreadable(SEHarnessFileError)`; class `SEHarnessFileUnwritable(SEHarnessFileError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.models.config.ai_tools.ai_tool_config`: class `AiToolConfig(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `id: AiToolId`
  - `scope: AiToolScope`
- `hscaffold.models.config.ai_tools.enums`: class `AiToolId(StrEnum)`; class `AiToolScope(StrEnum)`
- `hscaffold.models.config.ai_tools.exceptions`: re-exports `SEAiToolConfigInvalidId`, `SEAiToolConfigInvalidScope`, `SEInvalidAiToolConfigException`
- `hscaffold.models.config.ai_tools.exceptions.ai_tool_config_exceptions`: class `SEInvalidAiToolConfigException(SEInvalidHarnessConfigException)`; class `SEAiToolConfigInvalidId(SEInvalidAiToolConfigException)`; class `SEAiToolConfigInvalidScope(SEInvalidAiToolConfigException)`
- `hscaffold.models.config.git.enums`: class `GitHost(StrEnum)`
- `hscaffold.models.config.git.exceptions`: re-exports `SEGitConfigInvalidDevelopmentBranch`, `SEGitConfigInvalidHost`, `SEGitConfigInvalidMainBranch`, `SEGitConfigSameBranches`, `SEInvalidGitConfigException`
- `hscaffold.models.config.git.exceptions.git_config_exceptions`: class `SEInvalidGitConfigException(SEInvalidHarnessConfigException)`; class `SEGitConfigInvalidDevelopmentBranch(SEInvalidGitConfigException)`; class `SEGitConfigInvalidHost(SEInvalidGitConfigException)`; class `SEGitConfigInvalidMainBranch(SEInvalidGitConfigException)`; class `SEGitConfigSameBranches(SEInvalidGitConfigException)`
- `hscaffold.models.config.git.git_config`: class `GitConfig(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `FORBIDDEN_CHARACTERS: ClassVar[str]`
  - `FORBIDDEN_STARTS: ClassVar[Tuple[str, ...]]`
  - `FORBIDDEN_ENDS: ClassVar[Tuple[str, ...]]`
  - `host: GitHost`
  - `main_branch: str`
  - `development_branch: str`
- `hscaffold.models.config.harness_config.exceptions`: re-exports `SEHarnessConfigCredential`, `SEHarnessConfigInvalidAiTools`, `SEHarnessConfigInvalidLanguages`, `SEHarnessConfigInvalidSection`, `SEHarnessConfigMissingKey`, `SEHarnessConfigUnknownKey`, `SEInvalidHarnessConfigException`
- `hscaffold.models.config.harness_config.exceptions.harness_config_exceptions`: class `SEInvalidHarnessConfigException(SEInvalidModelException)`; class `SEHarnessConfigCredential(SEInvalidHarnessConfigException)`; class `SEHarnessConfigInvalidAiTools(SEInvalidHarnessConfigException)`; class `SEHarnessConfigInvalidLanguages(SEInvalidHarnessConfigException)`; class `SEHarnessConfigInvalidSection(SEInvalidHarnessConfigException)`; class `SEHarnessConfigMissingKey(SEInvalidHarnessConfigException)`; class `SEHarnessConfigUnknownKey(SEInvalidHarnessConfigException)`
- `hscaffold.models.config.harness_config.harness_config`: class `HarnessConfig(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `project: ProjectConfig`
  - `languages: List[LanguageConfig]`
  - `git: GitConfig`
  - `project_management: ProjectManagementConfig`
  - `ai_tools: List[AiToolConfig]`
  - `modules: ModulesConfig`
  - `@property def language_ids(self) -> List[str]`
  - `def check_toolchains(self, toolchains: Mapping[str, Sequence[str]]) -> None`
  - `def without_default_toolchains(self, toolchains: Mapping[str, Sequence[str]]) -> HarnessConfig`
- `hscaffold.models.config.harness_section`: class `HarnessSection(BaseModel)`
  - `SECTION: ClassVar[str]`
  - `CREDENTIAL_WORDS: ClassVar[Tuple[str, ...]]`
  - `KEYRING_SUFFIX: ClassVar[str]`
  - `def is_credential(key: str) -> bool`
- `hscaffold.models.config.modules.exceptions`: re-exports `SEInvalidModulesConfigException`, `SEModulesConfigInvalidFlag`
- `hscaffold.models.config.modules.exceptions.modules_config_exceptions`: class `SEInvalidModulesConfigException(SEInvalidHarnessConfigException)`; class `SEModulesConfigInvalidFlag(SEInvalidModulesConfigException)`
- `hscaffold.models.config.modules.modules_config`: class `ModulesConfig(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `tickets: bool`
  - `specs: bool`
  - `board: bool`
  - `rules: bool`
  - `qa: bool`
- `hscaffold.models.config.project.exceptions`: re-exports `SEInvalidProjectConfigException`, `SEProjectConfigInvalidDescription`, `SEProjectConfigInvalidName`
- `hscaffold.models.config.project.exceptions.project_config_exceptions`: class `SEInvalidProjectConfigException(SEInvalidHarnessConfigException)`; class `SEProjectConfigInvalidDescription(SEInvalidProjectConfigException)`; class `SEProjectConfigInvalidName(SEInvalidProjectConfigException)`
- `hscaffold.models.config.project.project_config`: class `ProjectConfig(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `NAME_MIN: ClassVar[int]`
  - `NAME_MAX: ClassVar[int]`
  - `DESCRIPTION_MAX: ClassVar[int]`
  - `name: str`
  - `description: Optional[str]`
- `hscaffold.models.config.project_management.enums`: class `ProjectManagementTool(StrEnum)`
- `hscaffold.models.config.project_management.exceptions`: re-exports `SEInvalidProjectManagementConfigException`, `SEProjectManagementConfigInvalidProject`, `SEProjectManagementConfigInvalidSite`, `SEProjectManagementConfigInvalidTool`
- `hscaffold.models.config.project_management.exceptions.project_management_config_exceptions`: class `SEInvalidProjectManagementConfigException(SEInvalidHarnessConfigException)`; class `SEProjectManagementConfigInvalidProject(SEInvalidProjectManagementConfigException)`; class `SEProjectManagementConfigInvalidSite(SEInvalidProjectManagementConfigException)`; class `SEProjectManagementConfigInvalidTool(SEInvalidProjectManagementConfigException)`
- `hscaffold.models.config.project_management.project_management_config`: class `ProjectManagementConfig(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `SITE_SCHEMES: ClassVar[Tuple[str, ...]]`
  - `tool: ProjectManagementTool`
  - `site: Optional[str]`
  - `project: Optional[str]`

### T0.08

Commits on `origin/develop`: `53023cecd` T0.08: Logging and error messages.

- `hscaffold.exceptions`: re-exports `SEError`, `SEException`, `SEInvalidModelException`
- `hscaffold.exceptions.base_exceptions`: class `SEException(Exception)`; class `SEError(SEException)`; class `SEInvalidModelException(SEException)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `def __init__(self, cause: str, action: str) -> None`
  - `@property def exit_code(self) -> ExitCode`
  - `@property def message(self) -> str`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.exceptions.enums`: class `ExitCode(IntEnum)`
- `hscaffold.terminal.error_report`: class `ErrorReport`
  - `def __init__(self, mask: Optional[SecretMask]=None, logger: Optional[Logger]=None) -> None`
  - `def write(self, error: SEException) -> ExitCode`
  - `def guard(self, application: Callable[..., None], name: str) -> ExitCode`
- `hscaffold.terminal.log_setup`: class `LogSetup`
  - `VARIABLE: ClassVar[str]`
  - `LOGGER_NAME: ClassVar[str]`
  - `HANDLER_NAME: ClassVar[str]`
  - `FORMAT: ClassVar[str]`
  - `DEFAULT_LEVEL: ClassVar[int]`
  - `LEVELS: ClassVar[Dict[str, int]]`
  - `def __init__(self, environment: Optional[Mapping[str, str]]=None, mask: Optional[SecretMask]=None, logger: Optional[Logger]=None) -> None`
  - `def is_known(self) -> bool`
  - `def level(self) -> int`
  - `def configure(self) -> logging.Handler`
- `hscaffold.terminal.secret_mask`: class `SecretMask(Filter)`
  - `MASK: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def register(self, secret: str) -> None`
  - `def mask(self, text: str) -> str`
  - `def filter(self, record: LogRecord) -> bool`
- `hscaffold.terminal.version_flag`: class `VersionFlag`
  - `def __init__(self, name: str, version: str, logger: Optional[Logger]=None) -> None`
  - `def show(self, given: bool, stop: Callable[[], NoReturn]) -> None`

### T0.09

Commits on `origin/develop`: `c09de1e30` T0.09: the byte test of the console pins its line ending; `655f7ac03` T0.09: plain help under GitHub Actions; `6b2062449` T0.09: Terminal kit: theme, prompts, progress bars, plain and non-interactive output.

- `hscaffold.terminal.consoles.console`: class `TerminalConsole`
  - `RULE_MAX: ClassVar[int]`
  - `TABLE_WIDTH_COLS_MIN: ClassVar[int]`
  - `INPUT_MARKER: ClassVar[str]`
  - `RICH_RULE: ClassVar[str]`
  - `PLAIN_RULE: ClassVar[str]`
  - `def __init__(self, probe: Optional[ModeProbe]=None, theme: Optional[Theme]=None, wrapper: Optional[LineWrapper]=None, logger: Optional[Logger]=None) -> None`
  - `def renderer(self) -> Console`
  - `def write(self, text: str) -> None`
  - `def header(self, command: str, title: str) -> None`
  - `def line(self, kind: LineKind, text: str) -> None`
  - `def text(self, text: str, role: Optional[ThemeRole]=None) -> None`
  - `def table(self, rows: Sequence[Tuple[str, str]], headers: Tuple[str, str]) -> None`
  - `def read(self, question: str) -> Optional[str]`
- `hscaffold.terminal.exceptions`: re-exports `SETerminalError`, `SETerminalNonInteractiveError`, `SETerminalProgressError`, `SETerminalUnknownIconError`
- `hscaffold.terminal.exceptions.terminal_errors`: class `SETerminalError(SEError)`; class `SETerminalNonInteractiveError(SETerminalError)`; class `SETerminalProgressError(SETerminalError)`; class `SETerminalUnknownIconError(SETerminalError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.terminal.progress.enums`: class `StepState(StrEnum)`
- `hscaffold.terminal.prompts.choices.prompt_choice`: class `ChoicePrompt(Prompt[str])`
  - `def __init__(self, console: TerminalConsole, question: str, answer_from: str, choices: Sequence[str], default: Optional[str]=None, help_text: Optional[str]=None, logger: Optional[Logger]=None) -> None`
- `hscaffold.terminal.prompts.choices.prompt_multiple_choice`: class `MultipleChoicePrompt(Prompt[List[str]])`
  - `def __init__(self, console: TerminalConsole, question: str, answer_from: str, choices: Sequence[str], defaults: Sequence[str]=(), help_text: Optional[str]=None, logger: Optional[Logger]=None) -> None`
- `hscaffold.terminal.prompts.enums`: class `ConfirmAnswer(StrEnum)`
- `hscaffold.terminal.prompts.prompt`: class `Prompt(ABC, Generic[AnswerT])`
  - `HELP_KEY: ClassVar[str]`
  - `HELP_HINT: ClassVar[str]`
  - `def __init__(self, console: TerminalConsole, question: str, answer_from: str, help_text: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def ask(self) -> AnswerT`
- `hscaffold.terminal.prompts.prompt_confirm`: class `ConfirmPrompt(Prompt[ConfirmAnswer])`
  - `def __init__(self, console: TerminalConsole, question: str, answer_from: str, default: bool=True, help_text: Optional[str]=None, logger: Optional[Logger]=None) -> None`
- `hscaffold.terminal.prompts.prompt_text`: class `TextPrompt(Prompt[str])`
  - `def __init__(self, console: TerminalConsole, question: str, answer_from: str, default: Optional[str]=None, help_text: Optional[str]=None, logger: Optional[Logger]=None) -> None`
- `hscaffold.terminal.summaries.summary_table`: class `SummaryTable`
  - `ANSWERS_TITLE: ClassVar[str]`
  - `FILES_TITLE: ClassVar[str]`
  - `KEY_HEADERS: ClassVar[Tuple[str, str]]`
  - `FILE_HEADERS: ClassVar[Tuple[str, str]]`
  - `def __init__(self, console: TerminalConsole, title: str, logger: Optional[Logger]=None) -> None`
  - `def answer(self, key: str, value: str) -> None`
  - `def file_group(self, name: str, count: int) -> None`
  - `def show(self) -> None`
- `hscaffold.terminal.themes.enums`: class `LineKind(StrEnum)`; class `ThemeRole(StrEnum)`

### T2.06

Commits on `origin/develop`: `db8ea8a33` T2.06: Summary and `harness.yaml` written.

- `hscaffold.config.harness_config_file`: class `HarnessConfigFile`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def load(self, path: Path) -> HarnessConfig`
  - `def read_data(self, path: Path) -> JsonValue`
  - `def validate(self, data: JsonValue) -> HarnessConfig`
  - `def dump(self, config: HarnessSection) -> str`
  - `def write(self, config: HarnessSection, path: Path) -> None`
  - `def write_keys(self, values: Mapping[str, JsonValue], path: Path) -> bool`
- `hscaffold.models.config.harness_config.harness_config`: class `HarnessConfig(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `project: ProjectConfig`
  - `languages: List[LanguageConfig]`
  - `git: GitConfig`
  - `project_management: ProjectManagementConfig`
  - `ai_tools: List[AiToolConfig]`
  - `modules: ModulesConfig`
  - `@property def language_ids(self) -> List[str]`
  - `def check_toolchains(self, toolchains: Mapping[str, Sequence[str]]) -> None`
  - `def without_default_toolchains(self, toolchains: Mapping[str, Sequence[str]]) -> HarnessConfig`
- `hscaffold.models.config.languages.exceptions`: re-exports `SEInvalidLanguageConfigException`, `SELanguageConfigInvalidId`, `SELanguageConfigInvalidToolchain`, `SELanguageConfigUnknownToolchain`
- `hscaffold.models.config.languages.exceptions.language_config_exceptions`: class `SEInvalidLanguageConfigException(SEInvalidHarnessConfigException)`; class `SELanguageConfigInvalidId(SEInvalidLanguageConfigException)`; class `SELanguageConfigInvalidToolchain(SEInvalidLanguageConfigException)`; class `SELanguageConfigUnknownToolchain(SEInvalidLanguageConfigException)`
- `hscaffold.models.config.languages.language_config`: class `LanguageConfig(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `id: str`
  - `toolchain: Optional[str]`
  - `def serialize_entry(self, handler: SerializerFunctionWrapHandler) -> Union[str, Dict[str, JsonValue]]`
  - `def check_toolchain(self, toolchains: Sequence[str]) -> None`
  - `def without_default_toolchain(self, toolchains: Sequence[str]) -> LanguageConfig`
- `hscaffold.models.setup.summaries.clashes.exceptions`: re-exports `SEInvalidSummaryClashException`, `SESummaryClashInvalidPath`, `SESummaryClashInvalidSources`, `SESummaryClashInvalidSteps`
- `hscaffold.models.setup.summaries.clashes.exceptions.summary_clash_exceptions`: class `SEInvalidSummaryClashException(SEInvalidModelException)`; class `SESummaryClashInvalidPath(SEInvalidSummaryClashException)`; class `SESummaryClashInvalidSources(SEInvalidSummaryClashException)`; class `SESummaryClashInvalidSteps(SEInvalidSummaryClashException)`
- `hscaffold.models.setup.summaries.clashes.summary_clash`: class `SummaryClash(BaseModel)`
  - `path: str`
  - `sources: List[str]`
  - `steps: List[SummaryStep]`
- `hscaffold.models.setup.summaries.enums`: class `SummaryChoice(StrEnum)`; class `SummaryGroupKind(StrEnum)`; class `SummaryStep(StrEnum)`
- `hscaffold.models.setup.summaries.exceptions`: re-exports `SEInvalidSetupSummaryException`, `SESetupSummaryInvalidAnswers`, `SESetupSummaryInvalidClashes`, `SESetupSummaryInvalidFolder`, `SESetupSummaryInvalidGroups`, `SESetupSummaryInvalidSkipped`, `SESetupSummaryInvalidWarnings`
- `hscaffold.models.setup.summaries.exceptions.setup_summary_exceptions`: class `SEInvalidSetupSummaryException(SEInvalidModelException)`; class `SESetupSummaryInvalidAnswers(SEInvalidSetupSummaryException)`; class `SESetupSummaryInvalidClashes(SEInvalidSetupSummaryException)`; class `SESetupSummaryInvalidFolder(SEInvalidSetupSummaryException)`; class `SESetupSummaryInvalidGroups(SEInvalidSetupSummaryException)`; class `SESetupSummaryInvalidSkipped(SEInvalidSetupSummaryException)`; class `SESetupSummaryInvalidWarnings(SEInvalidSetupSummaryException)`
- `hscaffold.models.setup.summaries.file_groups.exceptions`: re-exports `SEInvalidSummaryFileGroupException`, `SESummaryFileGroupInvalidKind`, `SESummaryFileGroupInvalidPaths`, `SESummaryFileGroupInvalidSource`, `SESummaryFileGroupInvalidStep`
- `hscaffold.models.setup.summaries.file_groups.exceptions.summary_file_group_exceptions`: class `SEInvalidSummaryFileGroupException(SEInvalidModelException)`; class `SESummaryFileGroupInvalidKind(SEInvalidSummaryFileGroupException)`; class `SESummaryFileGroupInvalidPaths(SEInvalidSummaryFileGroupException)`; class `SESummaryFileGroupInvalidSource(SEInvalidSummaryFileGroupException)`; class `SESummaryFileGroupInvalidStep(SEInvalidSummaryFileGroupException)`
- `hscaffold.models.setup.summaries.file_groups.summary_file_group`: class `SummaryFileGroup(BaseModel)`
  - `kind: SummaryGroupKind`
  - `source: str`
  - `step: SummaryStep`
  - `paths: List[str]`
- `hscaffold.models.setup.summaries.summary`: class `SetupSummary(BaseModel)`
  - `folder: str`
  - `answers: Dict[str, str]`
  - `groups: List[SummaryFileGroup]`
  - `clashes: List[SummaryClash]`
  - `skipped: List[str]`
  - `warnings: List[str]`
  - `@property def file_count(self) -> int`
  - `@property def folders(self) -> List[str]`
  - `@property def is_clashing(self) -> bool`
- `hscaffold.modules.setup.confirmations.confirmation`: class `SummaryConfirmation`
  - `HARNESS_FILE: ClassVar[str]`
  - `QUESTION: ClassVar[str]`
  - `STEP_QUESTION: ClassVar[str]`
  - `ANSWER_FROM: ClassVar[str]`
  - `NOTHING_WRITTEN: ClassVar[str]`
  - `KEYS: ClassVar[Dict[str, SummaryChoice]]`
  - `def __init__(self, console: Optional[TerminalConsole]=None, screen: Optional[SummaryScreen]=None, config_file: Optional[HarnessConfigFile]=None, logger: Optional[Logger]=None) -> None`
  - `def ask(self) -> SummaryChoice`
  - `def ask_step(self) -> SummaryStep`
  - `def confirm(self, summary: SetupSummary, config: HarnessConfig, toolchains: Mapping[str, Sequence[str]]) -> Tuple[SummaryChoice, Optional[SummaryStep]]`
- `hscaffold.modules.setup.summaries.screens.summary_screen`: class `SummaryScreen(TerminalView[SetupSummary])`
  - `COMMAND: ClassVar[str]`
  - `TITLE: ClassVar[str]`
  - `LABELS: ClassVar[Dict[str, str]]`
  - `PATHS_SHOWN: ClassVar[int]`
  - `CLASH_ACTION: ClassVar[str]`
  - `def __init__(self, console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) -> None`
  - `def display(self, summary: SetupSummary) -> None`
- `hscaffold.modules.setup.summaries.summary_builder`: class `SummaryBuilder`
  - `HARNESS_FILE: ClassVar[str]`
  - `HARNESS_SOURCE: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def toolchains(self, packs: Sequence[LanguagePack]) -> Dict[str, List[str]]`
  - `def pack_group(self, pack: LanguagePack, config: HarnessConfig, folders: Sequence[str]) -> SummaryFileGroup`
  - `def ai_tool_group(self, adapter: AiToolAdapter[ReaderT], tool: AiToolConfig, config: HarnessConfig) -> SummaryFileGroup`
  - `def build(self, config: HarnessConfig, folder: Path, groups: Sequence[SummaryFileGroup], skipped: Sequence[str]=(), warnings: Sequence[str]=()) -> SetupSummary`
