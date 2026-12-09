# 🧭 Planner facts: T2.08

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `62ed465` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T2.02** (committed on feature/tickets, not merged): `.github/workflows/.graphify/GRAPH_REPORT.md`, `.github/workflows/.graphify/graph.svg`, `.github/workflows/README.md`, `.github/workflows/ci.yml`, `pyproject.toml`, `src/hscaffold/packs/python/.graphify/GRAPH_REPORT.md`, `src/hscaffold/packs/python/.graphify/graph.svg`, `src/hscaffold/packs/python/README.md`, `src/hscaffold/packs/python/python.py`, `src/hscaffold/packs/python/templates/package-init.py.tpl`, `src/hscaffold/packs/python/templates/pyproject-default.toml.tpl`, `src/hscaffold/packs/python/templates/pyproject-poetry.toml.tpl`, `src/hscaffold/packs/python/templates/test-project.py.tpl`, `tests/packs/python/python/test_commands.py`, `tests/packs/python/python/test_description.py`, `tests/packs/python/python/test_generated_project.py`, `tests/packs/python/python/test_other_operations.py`, `tests/packs/python/python/test_skeleton.py`, `uv.lock`

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `pyproject.toml` | T2.02 |
| `src/hscaffold/README.md` | free |
| `src/hscaffold/adapters/README.md` | free |
| `src/hscaffold/adapters/ai/README.md` | free |
| `src/hscaffold/adapters/git/README.md` | free |
| `src/hscaffold/adapters/pm/README.md` | free |
| `src/hscaffold/models/README.md` | free |
| `src/hscaffold/modules/README.md` | free |
| `src/hscaffold/packs/README.md` | free |
| `uv.lock` | T2.02 |

The other 2 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/commands, src/hscaffold/modules/setup, tests/e2e). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

| Folder | Python files | Open tickets adding files |
| --- | --- | --- |
| `src/hscaffold/commands` | 5 of 5 | none |

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T2.01

Commits on `origin/develop`: `1aa501cba` T2.01: Language pack interface.

- `hscaffold.models.config.harness_config.harness_config`: class `HarnessConfig(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `project: ProjectConfig`
  - `languages: List[str]`
  - `git: GitConfig`
  - `project_management: ProjectManagementConfig`
  - `ai_tools: List[AiToolConfig]`
  - `modules: ModulesConfig`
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

Commits on `feature/tickets`: `62ed46545` T2.02: Python pack: uv, ruff, mypy, pytest.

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

- Not committed on `origin/develop` or `feature/tickets` yet: its interface is not known.

### T2.04

- Not committed on `origin/develop` or `feature/tickets` yet: its interface is not known.

### T2.10

- Not committed on `origin/develop` or `feature/tickets` yet: its interface is not known.

### T2.11

- Not committed on `origin/develop` or `feature/tickets` yet: its interface is not known.
