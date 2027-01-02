# 🧭 Planner facts: T2.12

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `1dc6bfb` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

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

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/commands, src/hscaffold/config, src/hscaffold/modules/setup, tests/e2e, tests/setup). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

| Folder | Python files | Open tickets adding files |
| --- | --- | --- |
| `src/hscaffold/commands` | 5 of 5 | none |
| `tests/setup/catalogs/catalog_file` | 5 of 5 | none |

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T2.01

Commits on `origin/develop`: `1aa501cba` T2.01: Language pack interface.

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
- `hscaffold.models.language_packs.ci_steps.ci_step`: class `CiStep(BaseModel)`
  - `name: str`
  - `arguments: List[str]`
  - `tool_versions: Dict[str, str]`
  - `working_folder: str`
- `hscaffold.models.language_packs.ci_steps.exceptions`: re-exports `SECiStepInvalidArguments`, `SECiStepInvalidName`, `SECiStepInvalidToolVersions`, `SECiStepInvalidWorkingFolder`, `SEInvalidCiStepException`
- `hscaffold.models.language_packs.ci_steps.exceptions.ci_step_exceptions`: class `SEInvalidCiStepException(SEInvalidModelException)`; class `SECiStepInvalidArguments(SEInvalidCiStepException)`; class `SECiStepInvalidName(SEInvalidCiStepException)`; class `SECiStepInvalidToolVersions(SEInvalidCiStepException)`; class `SECiStepInvalidWorkingFolder(SEInvalidCiStepException)`
- `hscaffold.models.language_packs.code_items.code_item`: class `CodeItem(BaseModel)`
  - `LINE_MIN: ClassVar[int]`
  - `kind: CodeItemKind`
  - `name: str`
  - `file: str`
  - `line: int`
- `hscaffold.models.language_packs.code_items.exceptions`: re-exports `SECodeItemInvalidFile`, `SECodeItemInvalidKind`, `SECodeItemInvalidLine`, `SECodeItemInvalidName`, `SEInvalidCodeItemException`
- `hscaffold.models.language_packs.code_items.exceptions.code_item_exceptions`: class `SEInvalidCodeItemException(SEInvalidModelException)`; class `SECodeItemInvalidFile(SEInvalidCodeItemException)`; class `SECodeItemInvalidKind(SEInvalidCodeItemException)`; class `SECodeItemInvalidLine(SEInvalidCodeItemException)`; class `SECodeItemInvalidName(SEInvalidCodeItemException)`
- `hscaffold.models.language_packs.descriptions.description`: class `PackDescription(BaseModel)`
  - `ID_PATTERN: ClassVar[str]`
  - `DEFAULT_TOOLCHAINS: ClassVar[List[str]]`
  - `id: str`
  - `name: str`
  - `extensions: List[str]`
  - `interface_version: str`
  - `toolchains: List[str]`
- `hscaffold.models.language_packs.descriptions.exceptions`: re-exports `SEInvalidPackDescriptionException`, `SEPackDescriptionInvalidExtensions`, `SEPackDescriptionInvalidId`, `SEPackDescriptionInvalidInterfaceVersion`, `SEPackDescriptionInvalidName`, `SEPackDescriptionInvalidToolchains`
- `hscaffold.models.language_packs.descriptions.exceptions.pack_description_exceptions`: class `SEInvalidPackDescriptionException(SEInvalidModelException)`; class `SEPackDescriptionInvalidExtensions(SEInvalidPackDescriptionException)`; class `SEPackDescriptionInvalidId(SEInvalidPackDescriptionException)`; class `SEPackDescriptionInvalidInterfaceVersion(SEInvalidPackDescriptionException)`; class `SEPackDescriptionInvalidName(SEInvalidPackDescriptionException)`; class `SEPackDescriptionInvalidToolchains(SEInvalidPackDescriptionException)`
- `hscaffold.models.language_packs.enums`: class `CodeItemKind(StrEnum)`; class `CostClass(StrEnum)`
- `hscaffold.models.language_packs.exceptions`: re-exports `SELanguagePackError`, `SELanguagePackSettingsUnreadableError`, `SELanguagePackTargetOutsideError`, `SELanguagePackToolchainUnknownError`
- `hscaffold.models.language_packs.exceptions.language_pack_errors`: class `SELanguagePackError(SEError)`; class `SELanguagePackSettingsUnreadableError(SELanguagePackError)`; class `SELanguagePackTargetOutsideError(SELanguagePackError)`; class `SELanguagePackToolchainUnknownError(SELanguagePackError)`
  - `def __init__(self, pack_id: str, cause: str, action: str) -> None`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.models.language_packs.recognitions.exceptions`: re-exports `SEInvalidPackRecognitionException`, `SEPackRecognitionInvalidFolders`, `SEPackRecognitionInvalidPackageManager`
- `hscaffold.models.language_packs.recognitions.exceptions.pack_recognition_exceptions`: class `SEInvalidPackRecognitionException(SEInvalidModelException)`; class `SEPackRecognitionInvalidFolders(SEInvalidPackRecognitionException)`; class `SEPackRecognitionInvalidPackageManager(SEInvalidPackRecognitionException)`
- `hscaffold.models.language_packs.recognitions.recognition`: class `PackRecognition(BaseModel)`
  - `folders: List[str]`
  - `package_manager: Optional[str]`
- `hscaffold.models.language_packs.relative_paths.relative_path`: class `RelativePath`
  - `def is_relative(self, value: str, allow_root: bool=True) -> bool`
- `hscaffold.models.language_packs.rules.exceptions`: re-exports `SEInvalidPackRuleException`, `SEPackRuleInvalidEnforcers`, `SEPackRuleInvalidName`, `SEPackRuleInvalidStatement`
- `hscaffold.models.language_packs.rules.exceptions.pack_rule_exceptions`: class `SEInvalidPackRuleException(SEInvalidModelException)`; class `SEPackRuleInvalidEnforcers(SEInvalidPackRuleException)`; class `SEPackRuleInvalidName(SEInvalidPackRuleException)`; class `SEPackRuleInvalidStatement(SEInvalidPackRuleException)`
- `hscaffold.models.language_packs.rules.rule`: class `PackRule(BaseModel)`
  - `NAME_PATTERN: ClassVar[str]`
  - `name: str`
  - `statement: str`
  - `enforcers: List[str]`
- `hscaffold.models.language_packs.settings.exceptions`: re-exports `SEInvalidPackSettingException`, `SEPackSettingInvalidCommand`, `SEPackSettingInvalidFile`, `SEPackSettingInvalidLine`, `SEPackSettingInvalidStatement`
- `hscaffold.models.language_packs.settings.exceptions.pack_setting_exceptions`: class `SEInvalidPackSettingException(SEInvalidModelException)`; class `SEPackSettingInvalidCommand(SEInvalidPackSettingException)`; class `SEPackSettingInvalidFile(SEInvalidPackSettingException)`; class `SEPackSettingInvalidLine(SEInvalidPackSettingException)`; class `SEPackSettingInvalidStatement(SEInvalidPackSettingException)`
- `hscaffold.models.language_packs.settings.setting`: class `PackSetting(BaseModel)`
  - `LINE_MIN: ClassVar[int]`
  - `statement: str`
  - `file: str`
  - `line: int`
  - `command: str`
- `hscaffold.models.language_packs.skeleton_files.exceptions`: re-exports `SEInvalidSkeletonFileException`, `SESkeletonFileInvalidKind`, `SESkeletonFileInvalidTargetPath`, `SESkeletonFileInvalidTemplate`
- `hscaffold.models.language_packs.skeleton_files.exceptions.skeleton_file_exceptions`: class `SEInvalidSkeletonFileException(SEInvalidModelException)`; class `SESkeletonFileInvalidKind(SEInvalidSkeletonFileException)`; class `SESkeletonFileInvalidTargetPath(SEInvalidSkeletonFileException)`; class `SESkeletonFileInvalidTemplate(SEInvalidSkeletonFileException)`
- `hscaffold.models.language_packs.skeleton_files.skeleton_file`: class `SkeletonFile(BaseModel)`
  - `target_path: str`
  - `template: str`
  - `kind: ManagedFileKind`
- `hscaffold.models.language_packs.toolchain_commands.exceptions`: re-exports `SEInvalidToolchainCommandException`, `SEToolchainCommandInvalidArguments`, `SEToolchainCommandInvalidCostClass`, `SEToolchainCommandInvalidName`, `SEToolchainCommandInvalidWorkingFolder`
- `hscaffold.models.language_packs.toolchain_commands.exceptions.toolchain_command_exceptions`: class `SEInvalidToolchainCommandException(SEInvalidModelException)`; class `SEToolchainCommandInvalidArguments(SEInvalidToolchainCommandException)`; class `SEToolchainCommandInvalidCostClass(SEInvalidToolchainCommandException)`; class `SEToolchainCommandInvalidName(SEInvalidToolchainCommandException)`; class `SEToolchainCommandInvalidWorkingFolder(SEInvalidToolchainCommandException)`
- `hscaffold.models.language_packs.toolchain_commands.toolchain_command`: class `ToolchainCommand(BaseModel)`
  - `name: str`
  - `arguments: List[str]`
  - `working_folder: str`
  - `cost_class: CostClass`
- `hscaffold.packs.language_pack`: class `LanguagePack(ABC)`
  - `INTERFACE_VERSION: ClassVar[str]`
  - `OPERATIONS: ClassVar[Tuple[str, ...]]`
  - `COMMAND_NAMES: ClassVar[Tuple[str, ...]]`
  - `CONTRACT: ClassVar[RegistryContract]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def describe(self) -> PackDescription`
  - `def recognise(self, folder: Path) -> Optional[PackRecognition]`
  - `def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]`
  - `def commands(self, toolchain: str) -> List[ToolchainCommand]`
  - `def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]`
  - `def hook_commands(self, path: str) -> List[ToolchainCommand]`
  - `def ci_steps(self, config: HarnessConfig) -> List[CiStep]`
  - `def config_files(self) -> List[str]`
  - `def read_settings(self, file: Path) -> List[PackSetting]`
  - `def rules(self) -> List[PackRule]`
  - `def agent_instructions(self, kind: str) -> List[str]`
  - `def scan(self, path: str, source: str) -> List[CodeItem]`

### T2.02

Commits on `origin/develop`: `62ed46545` T2.02: Python pack: uv, ruff, mypy, pytest.

- `hscaffold.packs.python.python`: class `PythonPack(LanguagePack)`
  - `ID: ClassVar[str]`
  - `NAME: ClassVar[str]`
  - `EXTENSIONS: ClassVar[Tuple[str, ...]]`
  - `DEFAULT_TOOLCHAIN: ClassVar[str]`
  - `TOOLCHAINS: ClassVar[Dict[str, Dict[str, Tuple[str, ...]]]]`
  - `HEAVY_COMMANDS: ClassVar[Tuple[str, ...]]`
  - `TEMPLATES_FOLDER: ClassVar[str]`
  - `PYPROJECT_TEMPLATES: ClassVar[Dict[str, str]]`
  - `PACKAGE_TEMPLATE: ClassVar[str]`
  - `TEST_TEMPLATE: ClassVar[str]`
  - `TEST_FILE: ClassVar[str]`
  - `PACKAGE_FALLBACK: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def describe(self) -> PackDescription`
  - `def recognise(self, folder: Path) -> Optional[PackRecognition]`
  - `def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]`
  - `def toolchain_skeleton(self, config: HarnessConfig, folders: Sequence[str], toolchain: str) -> List[SkeletonFile]`
  - `def commands(self, toolchain: str) -> List[ToolchainCommand]`
  - `def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]`
  - `def hook_commands(self, path: str) -> List[ToolchainCommand]`
  - `def ci_steps(self, config: HarnessConfig) -> List[CiStep]`
  - `def config_files(self) -> List[str]`
  - `def read_settings(self, file: Path) -> List[PackSetting]`
  - `def rules(self) -> List[PackRule]`
  - `def agent_instructions(self, kind: str) -> List[str]`
  - `def scan(self, path: str, source: str) -> List[CodeItem]`
  - `def package_name(self, config: HarnessConfig) -> str`
  - `def template_path(self, template: str) -> Path`

### T2.03

Commits on `origin/develop`: `d53fd4947` T2.03: TypeScript pack: pnpm, Vite, ESLint, Prettier, Vitest, Playwright.

- `hscaffold.packs.typescript.code_items.code_item_scanner`: class `TypeScriptCodeItemScanner`
  - `EXTENSIONS: ClassVar[Tuple[str, ...]]`
  - `OPENERS: ClassVar[Dict[str, str]]`
  - `REGEX_BEFORE: ClassVar[str]`
  - `NAME: ClassVar[str]`
  - `CLASS_PATTERN: ClassVar[Pattern[str]]`
  - `FUNCTION_PATTERN: ClassVar[Pattern[str]]`
  - `VARIABLE_PATTERN: ClassVar[Pattern[str]]`
  - `SCRIPT_PATTERN: ClassVar[Pattern[str]]`
  - `ROUTE_PATTERN: ClassVar[Pattern[str]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def items_of(self, path: str, source: str) -> List[CodeItem]`
- `hscaffold.packs.typescript.settings.setting_eslint`: class `EslintSettingReader(SettingReader)`
  - `COMMAND: ClassVar[str]`
  - `QUOTES: ClassVar[str]`
  - `OPENERS: ClassVar[Dict[str, str]]`
  - `WORD: ClassVar[Pattern[str]]`
  - `STRING_SEVERITIES: ClassVar[Dict[str, str]]`
  - `NUMBER_SEVERITIES: ClassVar[Dict[str, str]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def accepts(self, name: str) -> bool`
  - `def settings_of(self, file: Path) -> List[PackSetting]`
- `hscaffold.packs.typescript.settings.setting_prettier`: class `PrettierSettingReader(SettingReader)`
  - `COMMAND: ClassVar[str]`
  - `NAMES: ClassVar[Tuple[str, ...]]`
  - `SKIPPED: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def accepts(self, name: str) -> bool`
  - `def settings_of(self, file: Path) -> List[PackSetting]`
- `hscaffold.packs.typescript.settings.setting_reader`: class `SettingReader(ABC)`
  - `PACK_ID: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def accepts(self, name: str) -> bool`
  - `def settings_of(self, file: Path) -> List[PackSetting]`
- `hscaffold.packs.typescript.settings.setting_tsconfig`: class `TsconfigSettingReader(SettingReader)`
  - `COMMAND: ClassVar[str]`
  - `SECTION: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def accepts(self, name: str) -> bool`
  - `def settings_of(self, file: Path) -> List[PackSetting]`
- `hscaffold.packs.typescript.skeletons.skeleton`: class `TypeScriptSkeleton`
  - `PACK_ID: ClassVar[str]`
  - `TEMPLATES_FOLDER: ClassVar[str]`
  - `COMMON_FILES: ClassVar[Tuple[Tuple[str, str], ...]]`
  - `PNPM_FILES: ClassVar[Tuple[Tuple[str, str], ...]]`
  - `PNPM_TOOLCHAINS: ClassVar[Tuple[str, ...]]`
  - `RUNNER_FILES: ClassVar[Dict[str, Tuple[Tuple[str, str], ...]]]`
  - `TEST_RUNNERS: ClassVar[Dict[str, str]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def template_root(self) -> Path`
  - `def files_of(self, folders: Sequence[str], toolchain: str) -> List[SkeletonFile]`
- `hscaffold.packs.typescript.toolchains.toolchain`: class `TypeScriptToolchain`
  - `PACK_ID: ClassVar[str]`
  - `NAMES: ClassVar[Tuple[str, ...]]`
  - `EXTENSIONS: ClassVar[Tuple[str, ...]]`
  - `CONFIG_PATTERNS: ClassVar[Tuple[str, ...]]`
  - `NODE_VERSION: ClassVar[str]`
  - `PNPM_VERSION: ClassVar[str]`
  - `PNPM_COMMANDS: ClassVar[Tuple[Tuple[str, Tuple[str, ...], CostClass], ...]]`
  - `NPM_COMMANDS: ClassVar[Tuple[Tuple[str, Tuple[str, ...], CostClass], ...]]`
  - `TABLES: ClassVar[Dict[str, Tuple[Tuple[str, Tuple[str, ...], CostClass], ...]]]`
  - `CHECK_NAMES: ClassVar[Tuple[str, ...]]`
  - `STEPS: ClassVar[Tuple[Tuple[str, Tuple[str, ...]], ...]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def names(self) -> List[str]`
  - `def commands_of(self, toolchain: str) -> List[ToolchainCommand]`
  - `def checks_of(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]`
  - `def hooks_of(self, path: str) -> List[ToolchainCommand]`
  - `def steps_of(self, config: HarnessConfig) -> List[CiStep]`
- `hscaffold.packs.typescript.typescript_pack`: class `TypeScriptPack(LanguagePack)`
  - `ID: ClassVar[str]`
  - `NAME: ClassVar[str]`
  - `MARKER: ClassVar[str]`
  - `DEFAULT_TOOLCHAIN: ClassVar[str]`
  - `SKIPPED_FOLDER: ClassVar[str]`
  - `LOCK_FILES: ClassVar[Tuple[Tuple[str, str], ...]]`
  - `CONFIG_PATTERNS: ClassVar[Tuple[str, ...]]`
  - `RULES: ClassVar[Tuple[PackRule, ...]]`
  - `INSTRUCTIONS: ClassVar[Dict[str, Tuple[str, ...]]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def describe(self) -> PackDescription`
  - `def recognise(self, folder: Path) -> Optional[PackRecognition]`
  - `def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]`
  - `def toolchain_skeleton(self, config: HarnessConfig, folders: Sequence[str], toolchain: str) -> List[SkeletonFile]`
  - `def templates_folder(self) -> Path`
  - `def commands(self, toolchain: str) -> List[ToolchainCommand]`
  - `def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]`
  - `def hook_commands(self, path: str) -> List[ToolchainCommand]`
  - `def ci_steps(self, config: HarnessConfig) -> List[CiStep]`
  - `def config_files(self) -> List[str]`
  - `def read_settings(self, file: Path) -> List[PackSetting]`
  - `def rules(self) -> List[PackRule]`
  - `def agent_instructions(self, kind: str) -> List[str]`
  - `def scan(self, path: str, source: str) -> List[CodeItem]`

### T2.04

Commits on `origin/develop`: `96d10abfd` T2.04: Several packs in one repository.

- `hscaffold.managed.exceptions`: re-exports `SEGenerationError`, `SEGenerationFileUnwritable`, `SEGenerationPackClash`, `SEGenerationPackFolderClash`, `SEGenerationPackOutsideFolders`, `SEManifestFileError`, `SEManifestFileMissing`, `SEManifestFileUnparsable`, `SEManifestFileUnreadable`, `SEManifestFileUnwritable`, `SESettingsFileError`, `SESettingsFileUnparsable`, `SESettingsFileUnreadable`, `SESettingsFileUnwritable`, `SETemplateError`, `SETemplateNotFound`, `SETemplateVariableInvalid`, `SETemplateVariableMissing`, `SETextFileError`, `SETextFileUnreadable`, `SETextFileUnwritable`
- `hscaffold.managed.exceptions.generation_errors`: class `SEGenerationError(SEError)`; class `SEGenerationFileUnwritable(SEGenerationError)`; class `SEGenerationPackClash(SEGenerationError)`; class `SEGenerationPackFolderClash(SEGenerationError)`; class `SEGenerationPackOutsideFolders(SEGenerationError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.managed.pack_claims.pack_claim`: class `PackClaim`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def check(self, owners: Sequence[PackOwnership], files: Sequence[Tuple[ManagedFile, bytes]]) -> List[Tuple[ManagedFile, bytes]]`
  - `def generate(self, generation: Generation, owners: Sequence[PackOwnership], files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`
- `hscaffold.models.managed.pack_ownerships.exceptions`: re-exports `SEInvalidPackOwnershipException`, `SEPackOwnershipInvalidFolders`, `SEPackOwnershipInvalidPack`
- `hscaffold.models.managed.pack_ownerships.exceptions.pack_ownership_exceptions`: class `SEInvalidPackOwnershipException(SEInvalidModelException)`; class `SEPackOwnershipInvalidFolders(SEInvalidPackOwnershipException)`; class `SEPackOwnershipInvalidPack(SEInvalidPackOwnershipException)`
- `hscaffold.models.managed.pack_ownerships.pack_ownership`: class `PackOwnership(BaseModel)`
  - `ROOT: ClassVar[str]`
  - `PATH_SEPARATOR: ClassVar[str]`
  - `DRIVE_PATTERN: ClassVar[str]`
  - `pack: str`
  - `folders: List[str]`
  - `def owns(self, path: str) -> bool`
  - `def overlaps(self, other: PackOwnership) -> Optional[str]`
- `hscaffold.packs.typescript.skeletons.skeleton`: class `TypeScriptSkeleton`
  - `PACK_ID: ClassVar[str]`
  - `TEMPLATES_FOLDER: ClassVar[str]`
  - `COMMON_FILES: ClassVar[Tuple[Tuple[str, str], ...]]`
  - `PNPM_FILES: ClassVar[Tuple[Tuple[str, str], ...]]`
  - `PNPM_TOOLCHAINS: ClassVar[Tuple[str, ...]]`
  - `RUNNER_FILES: ClassVar[Dict[str, Tuple[Tuple[str, str], ...]]]`
  - `TEST_RUNNERS: ClassVar[Dict[str, str]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def template_root(self) -> Path`
  - `def files_of(self, folders: Sequence[str], toolchain: str) -> List[SkeletonFile]`

### T2.10

Commits on `origin/develop`: `4d1848dab` T2.10: Question catalogue of the requirements interview, functional and technical, and its coverage of the project the engine was extracted from.

- `hscaffold.models.interview.catalogs.catalog`: class `Catalog(InterviewModel)`
  - `version: str`
  - `topics: List[Topic]`
  - `@property def functional(self) -> List[Topic]`
  - `@property def technical(self) -> List[Topic]`
  - `@property def ids(self) -> FrozenSet[str]`
  - `def topic(self, topic_id: str) -> Optional[Topic]`
- `hscaffold.models.interview.catalogs.exceptions`: re-exports `SECatalogDuplicateId`, `SECatalogDuplicateTitle`, `SECatalogInvalidTopics`, `SECatalogInvalidVersion`, `SECatalogLateAnswer`, `SEInvalidCatalogException`
- `hscaffold.models.interview.catalogs.exceptions.catalog_exceptions`: class `SEInvalidCatalogException(SEInvalidModelException)`; class `SECatalogDuplicateId(SEInvalidCatalogException)`; class `SECatalogDuplicateTitle(SEInvalidCatalogException)`; class `SECatalogInvalidTopics(SEInvalidCatalogException)`; class `SECatalogInvalidVersion(SEInvalidCatalogException)`; class `SECatalogLateAnswer(SEInvalidCatalogException)`
- `hscaffold.models.interview.coverages.coverage`: class `Coverage(InterviewModel)`
  - `checked_against: str`
  - `rows: List[CoverageRow]`
- `hscaffold.models.interview.coverages.exceptions`: re-exports `SECoverageDuplicateRow`, `SECoverageInvalidCheckedAgainst`, `SECoverageInvalidRows`, `SEInvalidCoverageException`
- `hscaffold.models.interview.coverages.exceptions.coverage_exceptions`: class `SEInvalidCoverageException(SEInvalidModelException)`; class `SECoverageDuplicateRow(SEInvalidCoverageException)`; class `SECoverageInvalidCheckedAgainst(SEInvalidCoverageException)`; class `SECoverageInvalidRows(SEInvalidCoverageException)`
- `hscaffold.models.interview.coverages.rows.coverage_row`: class `CoverageRow(InterviewModel)`
  - `GROUP_MIN: ClassVar[int]`
  - `GROUP_MAX: ClassVar[int]`
  - `topic: str`
  - `group: int`
  - `source: str`
  - `covered_by: List[str]`
  - `gap: Optional[str]`
  - `@property def is_gap(self) -> bool`
- `hscaffold.models.interview.coverages.rows.exceptions`: re-exports `SECoverageRowInvalidCoveredBy`, `SECoverageRowInvalidGap`, `SECoverageRowInvalidGroup`, `SECoverageRowInvalidSource`, `SECoverageRowInvalidTopic`, `SEInvalidCoverageRowException`
- `hscaffold.models.interview.coverages.rows.exceptions.coverage_row_exceptions`: class `SEInvalidCoverageRowException(SEInvalidModelException)`; class `SECoverageRowInvalidCoveredBy(SEInvalidCoverageRowException)`; class `SECoverageRowInvalidGap(SEInvalidCoverageRowException)`; class `SECoverageRowInvalidGroup(SEInvalidCoverageRowException)`; class `SECoverageRowInvalidSource(SEInvalidCoverageRowException)`; class `SECoverageRowInvalidTopic(SEInvalidCoverageRowException)`
- `hscaffold.models.interview.fragments.exceptions`: re-exports `SEFragmentDuplicateTopic`, `SEFragmentInvalidTopics`, `SEInvalidFragmentException`
- `hscaffold.models.interview.fragments.exceptions.fragment_exceptions`: class `SEInvalidFragmentException(SEInvalidModelException)`; class `SEFragmentDuplicateTopic(SEInvalidFragmentException)`; class `SEFragmentInvalidTopics(SEInvalidFragmentException)`
- `hscaffold.models.interview.fragments.fragment`: class `Fragment(InterviewModel)`
  - `topics: List[FragmentTopic]`
- `hscaffold.models.interview.fragments.topics.exceptions`: re-exports `SEFragmentTopicEmpty`, `SEFragmentTopicInvalidOptions`, `SEFragmentTopicInvalidQuestions`, `SEFragmentTopicInvalidTopic`, `SEInvalidFragmentTopicException`
- `hscaffold.models.interview.fragments.topics.exceptions.fragment_topic_exceptions`: class `SEInvalidFragmentTopicException(SEInvalidModelException)`; class `SEFragmentTopicEmpty(SEInvalidFragmentTopicException)`; class `SEFragmentTopicInvalidOptions(SEInvalidFragmentTopicException)`; class `SEFragmentTopicInvalidQuestions(SEInvalidFragmentTopicException)`; class `SEFragmentTopicInvalidTopic(SEInvalidFragmentTopicException)`
- `hscaffold.models.interview.fragments.topics.fragment_topic`: class `FragmentTopic(InterviewModel)`
  - `topic: str`
  - `options: Dict[str, List[TopicOption]]`
  - `questions: List[TopicQuestion]`
- `hscaffold.models.interview.interview_model`: class `InterviewModel(BaseModel)`
- `hscaffold.models.interview.project_facts.exceptions`: re-exports `SEInvalidProjectFactsException`, `SEProjectFactsInvalidExisting`, `SEProjectFactsInvalidGui`, `SEProjectFactsInvalidLanguages`, `SEProjectFactsInvalidModules`, `SEProjectFactsInvalidOpeningAnswers`
- `hscaffold.models.interview.project_facts.exceptions.project_facts_exceptions`: class `SEInvalidProjectFactsException(SEInvalidModelException)`; class `SEProjectFactsInvalidExisting(SEInvalidProjectFactsException)`; class `SEProjectFactsInvalidGui(SEInvalidProjectFactsException)`; class `SEProjectFactsInvalidLanguages(SEInvalidProjectFactsException)`; class `SEProjectFactsInvalidModules(SEInvalidProjectFactsException)`; class `SEProjectFactsInvalidOpeningAnswers(SEInvalidProjectFactsException)`
- `hscaffold.models.interview.project_facts.project_facts`: class `ProjectFacts(InterviewModel)`
  - `gui: bool`
  - `existing: bool`
  - `modules: List[str]`
  - `languages: List[str]`
  - `opening_answers: List[str]`
- `hscaffold.models.interview.topics.conditions.topic_condition`: class `TopicCondition`
  - `ALWAYS: ClassVar[str]`
  - `GUI: ClassVar[str]`
  - `EXISTING: ClassVar[str]`
  - `MODULE_PREFIX: ClassVar[str]`
  - `LANGUAGE_PREFIX: ClassVar[str]`
  - `ANSWER_PREFIX: ClassVar[str]`
  - `AND: ClassVar[str]`
  - `OR: ClassVar[str]`
  - `AND_SPLIT: ClassVar[str]`
  - `OR_SPLIT: ClassVar[str]`
  - `MODULES: ClassVar[FrozenSet[str]]`
  - `TOPIC_ID: ClassVar[re.Pattern[str]]`
  - `QUESTION_ID: ClassVar[re.Pattern[str]]`
  - `PACK_ID: ClassVar[re.Pattern[str]]`
  - `def alternatives(expression: str) -> List[List[str]]`
  - `def is_valid(expression: str) -> bool`
  - `def answers(expression: str) -> List[str]`
- `hscaffold.models.interview.topics.enums`: class `PageKind(StrEnum)`; class `TopicGroup(StrEnum)`; class `TopicPart(StrEnum)`
- `hscaffold.models.interview.topics.exceptions`: re-exports `SEInvalidTopicException`, `SETopicInvalidBecomes`, `SETopicInvalidCondition`, `SETopicInvalidGroup`, `SETopicInvalidId`, `SETopicInvalidPart`, `SETopicInvalidQuestions`, `SETopicInvalidSets`, `SETopicInvalidTitle`
- `hscaffold.models.interview.topics.exceptions.topic_exceptions`: class `SEInvalidTopicException(SEInvalidModelException)`; class `SETopicInvalidBecomes(SEInvalidTopicException)`; class `SETopicInvalidCondition(SEInvalidTopicException)`; class `SETopicInvalidGroup(SEInvalidTopicException)`; class `SETopicInvalidId(SEInvalidTopicException)`; class `SETopicInvalidPart(SEInvalidTopicException)`; class `SETopicInvalidQuestions(SEInvalidTopicException)`; class `SETopicInvalidSets(SEInvalidTopicException)`; class `SETopicInvalidTitle(SEInvalidTopicException)`
- `hscaffold.models.interview.topics.options.exceptions`: re-exports `SEInvalidTopicOptionException`, `SETopicOptionInvalidAddedBy`, `SETopicOptionInvalidLabel`, `SETopicOptionInvalidRecommended`
- `hscaffold.models.interview.topics.options.exceptions.topic_option_exceptions`: class `SEInvalidTopicOptionException(SEInvalidModelException)`; class `SETopicOptionInvalidAddedBy(SEInvalidTopicOptionException)`; class `SETopicOptionInvalidLabel(SEInvalidTopicOptionException)`; class `SETopicOptionInvalidRecommended(SEInvalidTopicOptionException)`
- `hscaffold.models.interview.topics.options.topic_option`: class `TopicOption(InterviewModel)`
  - `LABEL_MAX: ClassVar[int]`
  - `label: str`
  - `recommended: bool`
  - `added_by: Optional[str]`
- `hscaffold.models.interview.topics.questions.exceptions`: re-exports `SEInvalidTopicQuestionException`, `SETopicQuestionInvalidAddedBy`, `SETopicQuestionInvalidCondition`, `SETopicQuestionInvalidId`, `SETopicQuestionInvalidOptions`, `SETopicQuestionInvalidOwnAnswer`, `SETopicQuestionInvalidText`
- `hscaffold.models.interview.topics.questions.exceptions.topic_question_exceptions`: class `SEInvalidTopicQuestionException(SEInvalidModelException)`; class `SETopicQuestionInvalidAddedBy(SEInvalidTopicQuestionException)`; class `SETopicQuestionInvalidCondition(SEInvalidTopicQuestionException)`; class `SETopicQuestionInvalidId(SEInvalidTopicQuestionException)`; class `SETopicQuestionInvalidOptions(SEInvalidTopicQuestionException)`; class `SETopicQuestionInvalidOwnAnswer(SEInvalidTopicQuestionException)`; class `SETopicQuestionInvalidText(SEInvalidTopicQuestionException)`
- `hscaffold.models.interview.topics.questions.topic_question`: class `TopicQuestion(InterviewModel)`
  - `id: str`
  - `text: str`
  - `options: List[TopicOption]`
  - `own_answer: bool`
  - `condition: Optional[str]`
  - `added_by: Optional[str]`
  - `@property def topic_id(self) -> str`
  - `@property def recommended(self) -> Optional[TopicOption]`
- `hscaffold.models.interview.topics.topic`: class `Topic(InterviewModel)`
  - `TITLE_MAX: ClassVar[int]`
  - `HARNESS_KEYS: ClassVar[FrozenSet[str]]`
  - `id: str`
  - `part: TopicPart`
  - `group: Optional[TopicGroup]`
  - `title: str`
  - `condition: str`
  - `questions: List[TopicQuestion]`
  - `sets: List[str]`
  - `becomes: List[PageKind]`
  - `def question(self, question_id: str) -> Optional[TopicQuestion]`
- `hscaffold.modules.setup.catalogs.catalog_file`: class `CatalogFile(InterviewFile[Catalog])`
  - `FUNCTIONAL_FILE: ClassVar[str]`
  - `TECHNICAL_FILE: ClassVar[str]`
  - `def __init__(self, folder: Optional[Path]=None, packs_folder: Optional[Path]=None, fragments: Optional[FragmentFile]=None, logger: Optional[Logger]=None) -> None`
  - `def load(self, packs: Sequence[str]=()) -> Catalog`
- `hscaffold.modules.setup.coverages.coverage_file`: class `CoverageFile(InterviewFile[Coverage])`
  - `COVERAGE_FILE: ClassVar[str]`
  - `def __init__(self, folder: Optional[Path]=None, logger: Optional[Logger]=None) -> None`
  - `def load(self) -> Coverage`
  - `def uncovered(self, coverage: Coverage, reference: Catalog) -> List[str]`
- `hscaffold.modules.setup.exceptions`: re-exports `SEInterviewError`, `SEInterviewFileInvalid`, `SEInterviewFileMissing`, `SEInterviewFileUnparsable`, `SEInterviewFileUnreadable`, `SEInterviewFragmentRefused`, `SEInterviewVersionMismatch`, `SESetupError`, `SESetupFolderAlreadySetUpError`, `SESetupFolderHoldsProjectError`, `SESetupFolderUnwritableError`, `SESetupGitMissingError`, `SESetupInterviewAnswerInvalidError`, `SESetupNoAiToolError`, `SESetupNoPackError`, `SESetupNoTerminalError`, `SESetupToolchainUnknownError`
- `hscaffold.modules.setup.exceptions.interview_errors`: class `SEInterviewError(SEError)`; class `SEInterviewFileInvalid(SEInterviewError)`; class `SEInterviewFileMissing(SEInterviewError)`; class `SEInterviewFileUnparsable(SEInterviewError)`; class `SEInterviewFileUnreadable(SEInterviewError)`; class `SEInterviewFragmentRefused(SEInterviewError)`; class `SEInterviewVersionMismatch(SEInterviewError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.modules.setup.fragments.fragment_file`: class `FragmentFile(InterviewFile[Fragment])`
  - `FILE_NAME: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def add(self, catalog: Catalog, pack: str, folder: Path) -> Catalog`
- `hscaffold.modules.setup.interview_file`: class `InterviewFile(Generic[InterviewModelT])`
  - `def __init__(self, model: Type[InterviewModelT], logger: Optional[Logger]=None) -> None`
  - `def read(self, path: Path) -> InterviewModelT`
- `hscaffold.modules.setup.topics.topic_selection`: class `TopicSelection`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def holds(self, condition: str, facts: ProjectFacts) -> bool`
  - `def select(self, catalogue: Catalog, facts: ProjectFacts) -> List[Topic]`

### T2.11

Commits on `origin/develop`: `259e2c565` T2.11: Interview skill rendered for each AI coding tool, writing `INTERVIEW.md`.

- `hscaffold.adapters.ai.cursor.cursor`: class `CursorAdapter(AiToolAdapter[CursorOutputReader])`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `EXECUTABLE: ClassVar[str]`
  - `CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]]`
  - `INSTRUCTIONS_FILE: ClassVar[str]`
  - `EDITOR_FOLDER: ClassVar[str]`
  - `COMMAND_LINE_FOLDER: ClassVar[str]`
  - `PROJECT_KINDS: ClassVar[Tuple[FileKind, ...]]`
  - `TEMPLATES: ClassVar[Tuple[Tuple[FileKind, str, str, bool], ...]]`
  - `PATHS: ClassVar[Dict[Tuple[FileKind, str], str]]`
  - `TOOL_FOLDERS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]]`
  - `INSTRUCTION_PATHS: ClassVar[Tuple[str, ...]]`
  - `INSTRUCTION_GLOBS: ClassVar[Tuple[Tuple[str, str], ...]]`
  - `DEFAULT_MODEL: ClassVar[str]`
  - `TIER_MODELS: ClassVar[Dict[AgentTier, str]]`
  - `FORBIDDEN_ACTIONS: ClassVar[Tuple[str, ...]]`
  - `LACKS: ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]]`
  - `def __init__(self, executable: Optional[str]=None, logger: Optional[Logger]=None) -> None`
- `hscaffold.adapters.ai.gemini.gemini`: class `GeminiAdapter(AiToolAdapter[GeminiOutputReader])`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `EXECUTABLE: ClassVar[str]`
  - `CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]]`
  - `GLOBAL_ROOT: ClassVar[Optional[str]]`
  - `TOOL_FOLDER: ClassVar[str]`
  - `INSTRUCTIONS_FILE: ClassVar[str]`
  - `SETTINGS_FILE: ClassVar[str]`
  - `PROJECT_KINDS: ClassVar[Tuple[FileKind, ...]]`
  - `GLOBAL_KINDS: ClassVar[Tuple[FileKind, ...]]`
  - `SCOPE_PRECEDENCE: ClassVar[Tuple[AiToolScope, ...]]`
  - `TEMPLATES: ClassVar[Tuple[Tuple[FileKind, str, str, bool], ...]]`
  - `TOOL_FOLDERS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]]`
  - `KEY_MANAGED_PATHS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]]`
  - `INSTRUCTION_PATHS: ClassVar[Tuple[str, ...]]`
  - `INSTRUCTION_GLOBS: ClassVar[Tuple[Tuple[str, str], ...]]`
  - `TIER_MODELS: ClassVar[Dict[AgentTier, str]]`
  - `TOOL_NAMES: ClassVar[Dict[AgentTool, Tuple[str, ...]]]`
  - `PROMPT_OPTION: ClassVar[str]`
  - `MODEL_OPTION: ClassVar[str]`
  - `OUTPUT_FORMAT_OPTION: ClassVar[str]`
  - `OUTPUT_FORMAT: ClassVar[str]`
  - `ALLOWED_TOOLS_OPTION: ClassVar[str]`
  - `VERSION_TIMEOUT_S: ClassVar[int]`
  - `FORBIDDEN_ACTIONS: ClassVar[Tuple[str, ...]]`
  - `LACKS: ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]]`
  - `def __init__(self, executable: Optional[str]=None, logger: Optional[Logger]=None) -> None`
- `hscaffold.commands.hscaffold`: class `HscaffoldCommand`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `VERSION_HELP: ClassVar[str]`
  - `def __init__(self, version: Optional[PackageVersion]=None, probe: Optional[ModeProbe]=None, logger: Optional[Logger]=None) -> None`
  - `def application(self) -> typer.Typer`
  - `def main() -> None`
- `hscaffold.commands.interviews.interview`: class `InterviewCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `TOOL_HELP: ClassVar[str]`
  - `def __init__(self, version: Optional[PackageVersion]=None, toolset: Optional[Toolset]=None, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def interview(self, ctx: typer.Context, tool: Annotated[Optional[AiToolId], typer.Option('--tool', help=InterviewCommand.TOOL_HELP)]=None) -> None`
- `hscaffold.models.interviews.answers.answer`: class `InterviewAnswer(BaseModel)`
  - `id: str`
  - `question: str`
  - `answer: Optional[str]`
  - `option: Optional[str]`
  - `state: AnswerState`
  - `given_by: Optional[str]`
  - `proposed_by: Optional[str]`
  - `source: Optional[str]`
  - `on: date`
  - `harness_key: Optional[str]`
  - `reason: Optional[str]`
  - `@property def topic_id(self) -> str`
- `hscaffold.models.interviews.answers.enums`: class `AnswerState(StrEnum)`
- `hscaffold.models.interviews.answers.exceptions`: re-exports `SEInterviewAnswerInvalidAnswer`, `SEInterviewAnswerInvalidGivenBy`, `SEInterviewAnswerInvalidHarnessKey`, `SEInterviewAnswerInvalidId`, `SEInterviewAnswerInvalidOn`, `SEInterviewAnswerInvalidOption`, `SEInterviewAnswerInvalidProposedBy`, `SEInterviewAnswerInvalidQuestion`, `SEInterviewAnswerInvalidReason`, `SEInterviewAnswerInvalidSource`, `SEInterviewAnswerInvalidState`, `SEInterviewAnswerNoAuthor`, `SEInterviewAnswerNoReason`, `SEInterviewAnswerNoSource`, `SEInterviewAnswerNoText`, `SEInvalidInterviewAnswerException`
- `hscaffold.models.interviews.answers.exceptions.interview_answer_exceptions`: class `SEInvalidInterviewAnswerException(SEInvalidModelException)`; class `SEInterviewAnswerInvalidAnswer(SEInvalidInterviewAnswerException)`; class `SEInterviewAnswerInvalidGivenBy(SEInvalidInterviewAnswerException)`; class `SEInterviewAnswerInvalidHarnessKey(SEInvalidInterviewAnswerException)`; class `SEInterviewAnswerInvalidId(SEInvalidInterviewAnswerException)`; class `SEInterviewAnswerInvalidOn(SEInvalidInterviewAnswerException)`; class `SEInterviewAnswerInvalidOption(SEInvalidInterviewAnswerException)`; class `SEInterviewAnswerInvalidProposedBy(SEInvalidInterviewAnswerException)`; class `SEInterviewAnswerInvalidQuestion(SEInvalidInterviewAnswerException)`; class `SEInterviewAnswerInvalidReason(SEInvalidInterviewAnswerException)`; class `SEInterviewAnswerInvalidSource(SEInvalidInterviewAnswerException)`; class `SEInterviewAnswerInvalidState(SEInvalidInterviewAnswerException)`; class `SEInterviewAnswerNoAuthor(SEInvalidInterviewAnswerException)`; class `SEInterviewAnswerNoReason(SEInvalidInterviewAnswerException)`; class `SEInterviewAnswerNoSource(SEInvalidInterviewAnswerException)`; class `SEInterviewAnswerNoText(SEInvalidInterviewAnswerException)`
- `hscaffold.models.interviews.findings.exceptions`: re-exports `SEInvalidScanFindingException`, `SEScanFindingInvalidHarnessKey`, `SEScanFindingInvalidSource`, `SEScanFindingInvalidValue`
- `hscaffold.models.interviews.findings.exceptions.scan_finding_exceptions`: class `SEInvalidScanFindingException(SEInvalidModelException)`; class `SEScanFindingInvalidHarnessKey(SEInvalidScanFindingException)`; class `SEScanFindingInvalidSource(SEInvalidScanFindingException)`; class `SEScanFindingInvalidValue(SEInvalidScanFindingException)`
- `hscaffold.models.interviews.findings.finding`: class `ScanFinding(BaseModel)`
  - `SOURCE_PATTERN: ClassVar[str]`
  - `harness_key: str`
  - `value: str`
  - `source: str`
- `hscaffold.models.interviews.markers.exceptions`: re-exports `SEInvalidScanMarkerException`, `SEScanMarkerInvalidFile`, `SEScanMarkerInvalidHarnessKey`, `SEScanMarkerInvalidValue`
- `hscaffold.models.interviews.markers.exceptions.scan_marker_exceptions`: class `SEInvalidScanMarkerException(SEInvalidModelException)`; class `SEScanMarkerInvalidFile(SEInvalidScanMarkerException)`; class `SEScanMarkerInvalidHarnessKey(SEInvalidScanMarkerException)`; class `SEScanMarkerInvalidValue(SEInvalidScanMarkerException)`
- `hscaffold.models.interviews.markers.marker`: class `ScanMarker(BaseModel)`
  - `file: str`
  - `harness_key: str`
  - `value: str`
- `hscaffold.models.interviews.questions.exceptions`: re-exports `SEInterviewQuestionDuplicateOption`, `SEInterviewQuestionInvalidHarnessKey`, `SEInterviewQuestionInvalidId`, `SEInterviewQuestionInvalidOptions`, `SEInterviewQuestionInvalidPart`, `SEInterviewQuestionInvalidPosition`, `SEInterviewQuestionInvalidText`, `SEInterviewQuestionInvalidTopicId`, `SEInterviewQuestionInvalidTopicTitle`, `SEInterviewQuestionInvalidTotal`, `SEInterviewQuestionOptionCount`, `SEInterviewQuestionOptionOrder`, `SEInvalidInterviewQuestionException`
- `hscaffold.models.interviews.questions.exceptions.interview_question_exceptions`: class `SEInvalidInterviewQuestionException(SEInvalidModelException)`; class `SEInterviewQuestionDuplicateOption(SEInvalidInterviewQuestionException)`; class `SEInterviewQuestionInvalidHarnessKey(SEInvalidInterviewQuestionException)`; class `SEInterviewQuestionInvalidId(SEInvalidInterviewQuestionException)`; class `SEInterviewQuestionInvalidOptions(SEInvalidInterviewQuestionException)`; class `SEInterviewQuestionInvalidPart(SEInvalidInterviewQuestionException)`; class `SEInterviewQuestionInvalidPosition(SEInvalidInterviewQuestionException)`; class `SEInterviewQuestionInvalidText(SEInvalidInterviewQuestionException)`; class `SEInterviewQuestionInvalidTopicId(SEInvalidInterviewQuestionException)`; class `SEInterviewQuestionInvalidTopicTitle(SEInvalidInterviewQuestionException)`; class `SEInterviewQuestionInvalidTotal(SEInvalidInterviewQuestionException)`; class `SEInterviewQuestionOptionCount(SEInvalidInterviewQuestionException)`; class `SEInterviewQuestionOptionOrder(SEInvalidInterviewQuestionException)`
- `hscaffold.models.interviews.questions.options.exceptions`: re-exports `SEInvalidQuestionOptionException`, `SEQuestionOptionInvalidDescription`, `SEQuestionOptionInvalidId`, `SEQuestionOptionInvalidLabel`, `SEQuestionOptionInvalidProposedFrom`, `SEQuestionOptionInvalidRecommended`
- `hscaffold.models.interviews.questions.options.exceptions.question_option_exceptions`: class `SEInvalidQuestionOptionException(SEInvalidModelException)`; class `SEQuestionOptionInvalidDescription(SEInvalidQuestionOptionException)`; class `SEQuestionOptionInvalidId(SEInvalidQuestionOptionException)`; class `SEQuestionOptionInvalidLabel(SEInvalidQuestionOptionException)`; class `SEQuestionOptionInvalidProposedFrom(SEInvalidQuestionOptionException)`; class `SEQuestionOptionInvalidRecommended(SEInvalidQuestionOptionException)`
- `hscaffold.models.interviews.questions.options.question_option`: class `QuestionOption(BaseModel)`
  - `FREE_ID: ClassVar[str]`
  - `id: str`
  - `label: str`
  - `description: Optional[str]`
  - `recommended: bool`
  - `proposed_from: Optional[str]`
  - `@property def is_proposed(self) -> bool`
- `hscaffold.models.interviews.questions.question`: class `InterviewQuestion(BaseModel)`
  - `OPTIONS_MIN: ClassVar[int]`
  - `OPTIONS_MAX: ClassVar[int]`
  - `id: str`
  - `topic_id: str`
  - `topic_title: str`
  - `part: InterviewPart`
  - `position: int`
  - `total: int`
  - `text: str`
  - `options: List[QuestionOption]`
  - `harness_key: Optional[str]`
  - `@property def recommended(self) -> Optional[QuestionOption]`
  - `@property def proposal(self) -> Optional[QuestionOption]`
- `hscaffold.models.interviews.records.enums`: class `RecordStatus(StrEnum)`
- `hscaffold.models.interviews.records.exceptions`: re-exports `SEInterviewRecordDuplicateTopic`, `SEInterviewRecordInvalidAiTool`, `SEInterviewRecordInvalidCatalogueVersion`, `SEInterviewRecordInvalidProjectName`, `SEInterviewRecordInvalidStarted`, `SEInterviewRecordInvalidStatus`, `SEInterviewRecordInvalidTopics`, `SEInvalidInterviewRecordException`
- `hscaffold.models.interviews.records.exceptions.interview_record_exceptions`: class `SEInvalidInterviewRecordException(SEInvalidModelException)`; class `SEInterviewRecordDuplicateTopic(SEInvalidInterviewRecordException)`; class `SEInterviewRecordInvalidAiTool(SEInvalidInterviewRecordException)`; class `SEInterviewRecordInvalidCatalogueVersion(SEInvalidInterviewRecordException)`; class `SEInterviewRecordInvalidProjectName(SEInvalidInterviewRecordException)`; class `SEInterviewRecordInvalidStarted(SEInvalidInterviewRecordException)`; class `SEInterviewRecordInvalidStatus(SEInvalidInterviewRecordException)`; class `SEInterviewRecordInvalidTopics(SEInvalidInterviewRecordException)`
- `hscaffold.models.interviews.records.record`: class `InterviewRecord(BaseModel)`
  - `project_name: str`
  - `status: RecordStatus`
  - `catalogue_version: str`
  - `started: date`
  - `ai_tool: str`
  - `topics: List[InterviewTopic]`
  - `@property def decisions(self) -> List[InterviewTopic]`
  - `@property def proposals(self) -> List[InterviewAnswer]`
  - `@property def open_topics(self) -> List[InterviewTopic]`
  - `@property def not_applicable_topics(self) -> List[InterviewTopic]`
  - `def topic(self, topic_id: str) -> Optional[InterviewTopic]`
- `hscaffold.models.interviews.topics.enums`: class `InterviewPart(StrEnum)`; class `TopicState(StrEnum)`
- `hscaffold.models.interviews.topics.exceptions`: re-exports `SEInterviewTopicDuplicateAnswer`, `SEInterviewTopicForeignAnswer`, `SEInterviewTopicInvalidAnswers`, `SEInterviewTopicInvalidId`, `SEInterviewTopicInvalidPart`, `SEInterviewTopicInvalidReason`, `SEInterviewTopicInvalidState`, `SEInterviewTopicInvalidTitle`, `SEInterviewTopicNoReason`, `SEInvalidInterviewTopicException`
- `hscaffold.models.interviews.topics.exceptions.interview_topic_exceptions`: class `SEInvalidInterviewTopicException(SEInvalidModelException)`; class `SEInterviewTopicDuplicateAnswer(SEInvalidInterviewTopicException)`; class `SEInterviewTopicForeignAnswer(SEInvalidInterviewTopicException)`; class `SEInterviewTopicInvalidAnswers(SEInvalidInterviewTopicException)`; class `SEInterviewTopicInvalidId(SEInvalidInterviewTopicException)`; class `SEInterviewTopicInvalidPart(SEInvalidInterviewTopicException)`; class `SEInterviewTopicInvalidReason(SEInvalidInterviewTopicException)`; class `SEInterviewTopicInvalidState(SEInvalidInterviewTopicException)`; class `SEInterviewTopicInvalidTitle(SEInvalidInterviewTopicException)`; class `SEInterviewTopicNoReason(SEInvalidInterviewTopicException)`
- `hscaffold.models.interviews.topics.topic`: class `InterviewTopic(BaseModel)`
  - `id: str`
  - `title: str`
  - `part: InterviewPart`
  - `state: TopicState`
  - `reason: Optional[str]`
  - `answers: List[InterviewAnswer]`
- `hscaffold.modules.lifecycle.upgrades.upgrade_scope_render`: class `ScopeRender`
  - `def __init__(self, scope_root: Path, scope: AiToolScope, toolset: Optional[Toolset]=None, logger: Optional[Logger]=None) -> None`
  - `def render(self, config: HarnessConfig, chosen: Optional[AiToolScope]=None) -> Tuple[List[Tuple[ManagedFile, bytes]], OverrideReport]`
- `hscaffold.modules.setup.interviews.answers.interview_answer_recorder`: class `AnswerRecorder`
  - `FREE_OPTION: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def begin(self, project_name: str, catalogue_version: str, ai_tool: str, started: date, topics: Sequence[InterviewTopic]) -> InterviewRecord`
  - `def choose(self, record: InterviewRecord, question: InterviewQuestion, option_id: str, person: str, on: date) -> InterviewRecord`
  - `def type_answer(self, record: InterviewRecord, question: InterviewQuestion, text: str, person: str, on: date) -> InterviewRecord`
- … 64 more line(s) left out: read the files above.
