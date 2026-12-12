# 🧭 Planner facts: T3.01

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

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/commands, src/hscaffold/models, src/hscaffold/modules/rules, tests/modules/rules). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

| Folder | Python files | Open tickets adding files |
| --- | --- | --- |
| `src/hscaffold/commands` | 5 of 5 | none |

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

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

### T0.07

Commits on `origin/develop`: `1135c8b90` T0.07: Registry of language packs and adapters.

- `hscaffold.models.registry.contracts.contract`: class `RegistryContract(BaseModel)`
  - `DEFAULT_INTERFACE_VERSIONS: ClassVar[List[str]]`
  - `kind: RegistryKind`
  - `interface_versions: List[str]`
  - `operations: List[str]`
- `hscaffold.models.registry.contracts.exceptions`: re-exports `SEInvalidRegistryContractException`, `SERegistryContractInvalidInterfaceVersions`, `SERegistryContractInvalidKind`, `SERegistryContractInvalidOperations`
- `hscaffold.models.registry.contracts.exceptions.registry_contract_exceptions`: class `SEInvalidRegistryContractException(SEInvalidModelException)`; class `SERegistryContractInvalidInterfaceVersions(SEInvalidRegistryContractException)`; class `SERegistryContractInvalidKind(SEInvalidRegistryContractException)`; class `SERegistryContractInvalidOperations(SEInvalidRegistryContractException)`
- `hscaffold.models.registry.entries.entry`: class `RegistryEntry(BaseModel)`
  - `TARGET_SEPARATOR: ClassVar[str]`
  - `kind: RegistryKind`
  - `name: str`
  - `target: str`
  - `package: str`
  - `package_version: str`
  - `interface_version: Optional[str]`
- `hscaffold.models.registry.entries.exceptions`: re-exports `SEInvalidRegistryEntryException`, `SERegistryEntryInvalidInterfaceVersion`, `SERegistryEntryInvalidKind`, `SERegistryEntryInvalidName`, `SERegistryEntryInvalidPackage`, `SERegistryEntryInvalidPackageVersion`, `SERegistryEntryInvalidTarget`
- `hscaffold.models.registry.entries.exceptions.registry_entry_exceptions`: class `SEInvalidRegistryEntryException(SEInvalidModelException)`; class `SERegistryEntryInvalidInterfaceVersion(SEInvalidRegistryEntryException)`; class `SERegistryEntryInvalidKind(SEInvalidRegistryEntryException)`; class `SERegistryEntryInvalidName(SEInvalidRegistryEntryException)`; class `SERegistryEntryInvalidPackage(SEInvalidRegistryEntryException)`; class `SERegistryEntryInvalidPackageVersion(SEInvalidRegistryEntryException)`; class `SERegistryEntryInvalidTarget(SEInvalidRegistryEntryException)`
- `hscaffold.models.registry.enums`: class `RegistryKind(StrEnum)`
  - `@property def group(self) -> str`
- `hscaffold.registry.exceptions`: re-exports `SERegistryContractError`, `SERegistryDuplicateNameError`, `SERegistryError`, `SERegistryImportError`, `SERegistryUnknownNameError`
- `hscaffold.registry.exceptions.registry_errors`: class `SERegistryError(SEError)`; class `SERegistryContractError(SERegistryError)`; class `SERegistryDuplicateNameError(SERegistryError)`; class `SERegistryImportError(SERegistryError)`; class `SERegistryUnknownNameError(SERegistryError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.registry.registry`: class `Registry`
  - `def __init__(self, contracts: Optional[List[RegistryContract]]=None, scanner: Optional[EntryPointScanner]=None, verifier: Optional[ContractVerifier]=None, logger: Optional[Logger]=None) -> None`
  - `def kinds(self) -> List[RegistryKind]`
  - `def names(self, kind: RegistryKind) -> List[str]`
  - `def get(self, kind: RegistryKind, name: str) -> type`
  - `def describe(self, kind: RegistryKind, name: str) -> RegistryEntry`
  - `def check(self, kind: RegistryKind, name: str) -> str`
  - `def reload(self) -> None`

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
