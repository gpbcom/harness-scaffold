# 🧭 Planner facts: T3.05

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

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (docs, src/hscaffold/commands, src/hscaffold/modules/specs, tests/modules/specs). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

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

### T1.01

Commits on `origin/develop`: `edfb5f5ff` T1.01: Template rendering.

- `hscaffold.managed.exceptions`: re-exports `SEGenerationError`, `SEGenerationFileUnwritable`, `SEGenerationPackClash`, `SEGenerationPackFolderClash`, `SEGenerationPackOutsideFolders`, `SEManifestFileError`, `SEManifestFileMissing`, `SEManifestFileUnparsable`, `SEManifestFileUnreadable`, `SEManifestFileUnwritable`, `SESettingsFileError`, `SESettingsFileUnparsable`, `SESettingsFileUnreadable`, `SESettingsFileUnwritable`, `SETemplateError`, `SETemplateNotFound`, `SETemplateVariableInvalid`, `SETemplateVariableMissing`, `SETextFileError`, `SETextFileUnreadable`, `SETextFileUnwritable`
- `hscaffold.managed.exceptions.template_errors`: class `SETemplateError(SEError)`; class `SETemplateNotFound(SETemplateError)`; class `SETemplateVariableInvalid(SETemplateError)`; class `SETemplateVariableMissing(SETemplateError)`
- `hscaffold.managed.exceptions.text_file_errors`: class `SETextFileError(SEError)`; class `SETextFileUnreadable(SETextFileError)`; class `SETextFileUnwritable(SETextFileError)`
- `hscaffold.managed.texts.text_file`: class `TextFile`
  - `BYTE_ORDER_MARK: ClassVar[str]`
  - `ENCODING: ClassVar[str]`
  - `LINE_END: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def normalise(self, text: str) -> str`
  - `def read(self, path: Path) -> str`
  - `def write(self, path: Path, text: str) -> None`
- `hscaffold.models.managed.rendered_files.exceptions`: re-exports `SEInvalidRenderedFileException`, `SERenderedFileInvalidTemplateId`, `SERenderedFileInvalidTemplateVersion`, `SERenderedFileInvalidText`
- `hscaffold.models.managed.rendered_files.exceptions.rendered_file_exceptions`: class `SEInvalidRenderedFileException(SEInvalidModelException)`; class `SERenderedFileInvalidTemplateId(SEInvalidRenderedFileException)`; class `SERenderedFileInvalidTemplateVersion(SEInvalidRenderedFileException)`; class `SERenderedFileInvalidText(SEInvalidRenderedFileException)`
- `hscaffold.models.managed.rendered_files.rendered_file`: class `RenderedFile(BaseModel)`
  - `text: str`
  - `template_id: str`
  - `template_version: str`
- `hscaffold.models.managed.templates.exceptions`: re-exports `SEInvalidTemplateException`, `SETemplateInvalidId`, `SETemplateInvalidPath`, `SETemplateInvalidVersion`
- `hscaffold.models.managed.templates.exceptions.template_exceptions`: class `SEInvalidTemplateException(SEInvalidModelException)`; class `SETemplateInvalidId(SEInvalidTemplateException)`; class `SETemplateInvalidPath(SEInvalidTemplateException)`; class `SETemplateInvalidVersion(SEInvalidTemplateException)`
- `hscaffold.models.managed.templates.template`: class `Template(BaseModel)`
  - `id: str`
  - `version: str`
  - `path: Path`

### T1.03

Commits on `origin/develop`: `8ba4e410b` T1.03: Overrides folder merged at generation.

- `hscaffold.managed.overrides.exceptions`: re-exports `SEOverrideError`, `SEOverrideInvalid`
- `hscaffold.managed.overrides.exceptions.override_errors`: class `SEOverrideError(SEError)`; class `SEOverrideInvalid(SEOverrideError)`
- `hscaffold.managed.overrides.merges.override_merge`: class `OverrideMerge`
  - `HEADER_TEXT: ClassVar[str]`
  - `JSON_SUFFIXES: ClassVar[FrozenSet[str]]`
  - `YAML_SUFFIXES: ClassVar[FrozenSet[str]]`
  - `MARKUP_SUFFIXES: ClassVar[FrozenSet[str]]`
  - `SLASH_SUFFIXES: ClassVar[FrozenSet[str]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def target_format(self, path: str) -> OverrideFormat`
  - `def header(self, path: str) -> str`
  - `def parse(self, path: str, text: str) -> Override`
  - `def merge_override(self, generated: str, override: Override) -> str`
- `hscaffold.managed.overrides.override_folder`: class `OverrideFolder`
  - `DEFAULT_FOLDER: ClassVar[str]`
  - `def __init__(self, root: Path, folder: Optional[str]=None, merge: Optional[OverrideMerge]=None, logger: Optional[Logger]=None) -> None`
  - `def targets(self) -> List[str]`
  - `def read(self, target: str) -> Optional[Override]`
  - `def orphans(self, generated: Iterable[str]) -> List[str]`
  - `def merge_all(self, rendered: Mapping[str, str]) -> OverrideReport`
- `hscaffold.models.managed.overrides.enums`: class `OverrideFormat(StrEnum)`; class `OverrideMode(StrEnum)`
- `hscaffold.models.managed.overrides.exceptions`: re-exports `SEInvalidOverrideException`, `SEInvalidOverrideReportException`, `SEOverrideInvalidContent`, `SEOverrideInvalidMode`, `SEOverrideInvalidPath`, `SEOverrideReportInvalidApplied`, `SEOverrideReportInvalidMerged`, `SEOverrideReportInvalidOrphans`, `SEOverrideReportInvalidSkipped`
- `hscaffold.models.managed.overrides.exceptions.override_exceptions`: class `SEInvalidOverrideException(SEInvalidModelException)`; class `SEOverrideInvalidContent(SEInvalidOverrideException)`; class `SEOverrideInvalidMode(SEInvalidOverrideException)`; class `SEOverrideInvalidPath(SEInvalidOverrideException)`
- `hscaffold.models.managed.overrides.exceptions.override_report_exceptions`: class `SEInvalidOverrideReportException(SEInvalidModelException)`; class `SEOverrideReportInvalidApplied(SEInvalidOverrideReportException)`; class `SEOverrideReportInvalidMerged(SEInvalidOverrideReportException)`; class `SEOverrideReportInvalidOrphans(SEInvalidOverrideReportException)`; class `SEOverrideReportInvalidSkipped(SEInvalidOverrideReportException)`
- `hscaffold.models.managed.overrides.override`: class `Override(BaseModel)`
  - `path: str`
  - `mode: OverrideMode`
  - `content: str`
- `hscaffold.models.managed.overrides.override_report`: class `OverrideReport(BaseModel)`
  - `merged: Dict[str, str]`
  - `applied: List[str]`
  - `skipped: Dict[str, str]`
  - `orphans: List[str]`
