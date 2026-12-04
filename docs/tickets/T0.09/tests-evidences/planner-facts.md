# 🧭 Planner facts: T0.09

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `1135c8b` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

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

The other 1 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/terminal, tests/terminal). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

| Folder | Python files | Open tickets adding files |
| --- | --- | --- |
| `src/hscaffold/terminal` | 4 of 5 | none |
| `tests/terminal` | 4 of 5 | none |

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T0.05

Commits on `origin/develop`: `c8fbd9f02` T0.05: help tests read plain text on GitHub Actions too; `aca7b4d6c` T0.05: Package, entry point and `hscaffold --version`.

- `hscaffold.commands.hscaffold_command`: class `HscaffoldCommand`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `VERSION_HELP: ClassVar[str]`
  - `def __init__(self, version: Optional[PackageVersion]=None, logger: Optional[Logger]=None) -> None`
  - `def application(self) -> typer.Typer`
  - `def main() -> None`
- `hscaffold.commands.package_version`: class `PackageVersion`
  - `DISTRIBUTION: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def read(self) -> str`
- `hscaffold.terminal.version_flag`: class `VersionFlag`
  - `def __init__(self, name: str, version: str, logger: Optional[Logger]=None) -> None`
  - `def show(self, given: bool, stop: Callable[[], NoReturn]) -> None`

### T0.06

Commits on `origin/develop`: `9106b3ade` T0.06: `harness.yaml` model and its validation.

- `hscaffold.config.exceptions`: re-exports `SEHarnessFileError`, `SEHarnessFileMissing`, `SEHarnessFileUnparsable`, `SEHarnessFileUnreadable`, `SEHarnessFileUnwritable`
- `hscaffold.config.exceptions.harness_file_errors`: class `SEHarnessFileError(SEError)`; class `SEHarnessFileMissing(SEHarnessFileError)`; class `SEHarnessFileUnparsable(SEHarnessFileError)`; class `SEHarnessFileUnreadable(SEHarnessFileError)`; class `SEHarnessFileUnwritable(SEHarnessFileError)`
- `hscaffold.config.harness_config_loader`: class `HarnessConfigLoader`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def load(self, path: Path) -> HarnessConfig`
  - `def validate(self, data: JsonValue) -> HarnessConfig`
- `hscaffold.config.harness_config_writer`: class `HarnessConfigWriter`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def dump(self, config: HarnessSection) -> str`
  - `def write(self, config: HarnessSection, path: Path) -> None`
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
  - `languages: List[str]`
  - `git: GitConfig`
  - `project_management: ProjectManagementConfig`
  - `ai_tools: List[AiToolConfig]`
  - `modules: ModulesConfig`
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
- `hscaffold.registry.contract_verifier`: class `ContractVerifier`
  - `VERSION_ATTRIBUTE: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def verify(self, entry: RegistryEntry, implementation: type, contract: RegistryContract) -> str`
- `hscaffold.registry.entry_point_scanner`: class `EntryPointScanner`
  - `def __init__(self, paths: Optional[List[str]]=None, logger: Optional[Logger]=None) -> None`
  - `def scan(self, kind: RegistryKind) -> List[RegistryEntry]`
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

### T0.08

Commits on `origin/develop`: `53023cecd` T0.08: Logging and error messages.

- `hscaffold.commands.hscaffold_command`: class `HscaffoldCommand`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `VERSION_HELP: ClassVar[str]`
  - `def __init__(self, version: Optional[PackageVersion]=None, logger: Optional[Logger]=None) -> None`
  - `def application(self) -> typer.Typer`
  - `def main() -> None`
- `hscaffold.commands.package_version`: class `PackageVersion`
  - `DISTRIBUTION: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def read(self) -> str`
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
