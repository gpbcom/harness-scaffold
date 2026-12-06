# 🧭 Planner facts: T1.11

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `1a0b62d` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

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

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/adapters/ai, src/hscaffold/managed, tests/adapters/ai). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

| Folder | Python files | Open tickets adding files |
| --- | --- | --- |
| `src/hscaffold/managed/exceptions` | 4 of 5 | none |
| `tests/adapters/ai` | 4 of 5 | none |
| `tests/adapters/ai/antigravity/antigravity_adapter` | 5 of 5 | none |
| `tests/adapters/ai/claude_code/claude_code_adapter` | 5 of 5 | none |
| `tests/adapters/ai/codex/codex_adapter` | 5 of 5 | none |
| `tests/adapters/ai/cursor/cursor_adapter` | 5 of 5 | none |
| `tests/adapters/ai/gemini/gemini_adapter` | 5 of 5 | none |

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T1.01

Commits on `origin/develop`: `edfb5f5ff` T1.01: Template rendering.

- `hscaffold.managed.exceptions`: re-exports `SEGenerationError`, `SEGenerationFileUnwritable`, `SEManifestFileError`, `SEManifestFileMissing`, `SEManifestFileUnparsable`, `SEManifestFileUnreadable`, `SEManifestFileUnwritable`, `SETemplateError`, `SETemplateNotFound`, `SETemplateVariableInvalid`, `SETemplateVariableMissing`, `SETextFileError`, `SETextFileUnreadable`, `SETextFileUnwritable`
- `hscaffold.managed.exceptions.template_errors`: class `SETemplateError(SEError)`; class `SETemplateNotFound(SETemplateError)`; class `SETemplateVariableInvalid(SETemplateError)`; class `SETemplateVariableMissing(SETemplateError)`
- `hscaffold.managed.exceptions.text_file_errors`: class `SETextFileError(SEError)`; class `SETextFileUnreadable(SETextFileError)`; class `SETextFileUnwritable(SETextFileError)`
- `hscaffold.managed.templates.template_renderer`: class `TemplateRenderer`
  - `VARIABLE_PATTERN: ClassVar[Pattern[str]]`
  - `TRUE_TEXT: ClassVar[str]`
  - `FALSE_TEXT: ClassVar[str]`
  - `def __init__(self, templates: Sequence[Template], text_file: Optional[TextFile]=None, logger: Optional[Logger]=None) -> None`
  - `def render(self, template_id: str, config: HarnessConfig) -> RenderedFile`
  - `def write(self, template_id: str, config: HarnessConfig, path: Path) -> RenderedFile`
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

### T1.02

Commits on `origin/develop`: `5de9d2e83` T1.02: Manifest of managed files.

- `hscaffold.managed.digests.digest`: class `ContentDigest`
  - `ALGORITHM: ClassVar[str]`
  - `PREFIX: ClassVar[str]`
  - `BYTE_ORDER_MARK: ClassVar[bytes]`
  - `CHUNK_SIZE_BYTES: ClassVar[int]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def normalise(self, content: bytes) -> bytes`
  - `def of(self, content: bytes) -> str`
  - `def of_file(self, path: Path) -> str`
- `hscaffold.managed.exceptions`: re-exports `SEGenerationError`, `SEGenerationFileUnwritable`, `SEManifestFileError`, `SEManifestFileMissing`, `SEManifestFileUnparsable`, `SEManifestFileUnreadable`, `SEManifestFileUnwritable`, `SETemplateError`, `SETemplateNotFound`, `SETemplateVariableInvalid`, `SETemplateVariableMissing`, `SETextFileError`, `SETextFileUnreadable`, `SETextFileUnwritable`
- `hscaffold.managed.exceptions.generation_errors`: class `SEGenerationError(SEError)`; class `SEGenerationFileUnwritable(SEGenerationError)`
- `hscaffold.managed.exceptions.manifest_file_errors`: class `SEManifestFileError(SEError)`; class `SEManifestFileMissing(SEManifestFileError)`; class `SEManifestFileUnparsable(SEManifestFileError)`; class `SEManifestFileUnreadable(SEManifestFileError)`; class `SEManifestFileUnwritable(SEManifestFileError)`
- `hscaffold.managed.generations.generation`: class `Generation`
  - `ROOT: ClassVar[str]`
  - `def __init__(self, scope_root: Path, scope: AiToolScope, engine_version: str, logger: Optional[Logger]=None) -> None`
  - `def generate(self, files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`
- `hscaffold.managed.manifests.manifest_file`: class `ManifestFile`
  - `FOLDER_NAME: ClassVar[str]`
  - `FILE_NAME: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def location(self, scope_root: Path) -> Path`
  - `def read(self, scope_root: Path) -> Optional[Manifest]`
  - `def parse(self, path: Path) -> Manifest`
  - `def to_model(self, data: JsonValue) -> Manifest`
  - `def to_json(self, manifest: Manifest) -> str`
  - `def save(self, manifest: Manifest, path: Path) -> bool`
- `hscaffold.models.managed.enums`: class `ManagedFileKind(StrEnum)`
- `hscaffold.models.managed.managed_files.exceptions`: re-exports `SEInvalidManagedFileException`, `SEManagedFileInvalidKind`, `SEManagedFileInvalidOverride`, `SEManagedFileInvalidPath`, `SEManagedFileInvalidTemplate`, `SEManagedFileInvalidTool`
- `hscaffold.models.managed.managed_files.exceptions.managed_file_exceptions`: class `SEInvalidManagedFileException(SEInvalidModelException)`; class `SEManagedFileInvalidKind(SEInvalidManagedFileException)`; class `SEManagedFileInvalidOverride(SEInvalidManagedFileException)`; class `SEManagedFileInvalidPath(SEInvalidManagedFileException)`; class `SEManagedFileInvalidTemplate(SEInvalidManagedFileException)`; class `SEManagedFileInvalidTool(SEInvalidManagedFileException)`
- `hscaffold.models.managed.managed_files.managed_file`: class `ManagedFile(BaseModel)`
  - `PATH_SEPARATOR: ClassVar[str]`
  - `DRIVE_PATTERN: ClassVar[str]`
  - `path: str`
  - `tool: str`
  - `kind: ManagedFileKind`
  - `template: str`
  - `override: Optional[str]`
- `hscaffold.models.managed.manifests.exceptions`: re-exports `SEInvalidManifestException`, `SEManifestDuplicatePath`, `SEManifestInvalidEngineVersion`, `SEManifestInvalidFiles`, `SEManifestInvalidManifestVersion`, `SEManifestInvalidRoot`, `SEManifestInvalidScope`
- `hscaffold.models.managed.manifests.exceptions.manifest_exceptions`: class `SEInvalidManifestException(SEInvalidModelException)`; class `SEManifestDuplicatePath(SEInvalidManifestException)`; class `SEManifestInvalidEngineVersion(SEInvalidManifestException)`; class `SEManifestInvalidFiles(SEInvalidManifestException)`; class `SEManifestInvalidManifestVersion(SEInvalidManifestException)`; class `SEManifestInvalidRoot(SEInvalidManifestException)`; class `SEManifestInvalidScope(SEInvalidManifestException)`
- `hscaffold.models.managed.manifests.manifest`: class `Manifest(BaseModel)`
  - `SUPPORTED_VERSIONS: ClassVar[Tuple[int, ...]]`
  - `CURRENT_VERSION: ClassVar[int]`
  - `manifest_version: int`
  - `engine_version: str`
  - `scope: AiToolScope`
  - `root: str`
  - `files: List[ManifestEntry]`
  - `def entry(self, path: str) -> Optional[ManifestEntry]`
  - `def is_managed(self, path: str) -> bool`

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

### T1.04

Commits on `origin/develop`: `9caac2dff` T1.04: Drift check of hand-edited files.

- `hscaffold.managed.digests.digest`: class `ContentDigest`
  - `ALGORITHM: ClassVar[str]`
  - `PREFIX: ClassVar[str]`
  - `BYTE_ORDER_MARK: ClassVar[bytes]`
  - `CHUNK_SIZE_BYTES: ClassVar[int]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def normalise(self, content: bytes) -> bytes`
  - `def of(self, content: bytes) -> str`
  - `def of_file(self, path: Path) -> str`
- `hscaffold.managed.drift.drift_check`: class `DriftCheck`
  - `def __init__(self, root: Path, expected: Mapping[str, str], hasher: Optional[ContentDigest]=None, logger: Optional[Logger]=None) -> None`
  - `def check(self) -> DriftReport`
- `hscaffold.managed.drift.drift_report_printer`: class `DriftReportPrinter`
  - `NO_DRIFT: ClassVar[str]`
  - `REASONS: ClassVar[Dict[DriftState, str]]`
  - `FIXES: ClassVar[Dict[DriftState, str]]`
  - `def __init__(self, console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) -> None`
  - `def show(self, report: DriftReport) -> None`
- `hscaffold.models.managed.drift.findings.drift_finding`: class `DriftFinding(BaseModel)`
  - `path: str`
  - `state: DriftState`
  - `detail: Optional[str]`
- `hscaffold.models.managed.drift.findings.enums`: class `DriftState(StrEnum)`
- `hscaffold.models.managed.drift.findings.exceptions`: re-exports `SEDriftFindingInvalidDetail`, `SEDriftFindingInvalidPath`, `SEDriftFindingInvalidState`, `SEInvalidDriftFindingException`
- `hscaffold.models.managed.drift.findings.exceptions.drift_finding_exceptions`: class `SEInvalidDriftFindingException(SEInvalidModelException)`; class `SEDriftFindingInvalidDetail(SEInvalidDriftFindingException)`; class `SEDriftFindingInvalidPath(SEInvalidDriftFindingException)`; class `SEDriftFindingInvalidState(SEInvalidDriftFindingException)`
- `hscaffold.models.managed.drift.reports.drift_report`: class `DriftReport(BaseModel)`
  - `findings: List[DriftFinding]`
  - `@property def is_clean(self) -> bool`
  - `@property def exit_code(self) -> ExitCode`
- `hscaffold.models.managed.drift.reports.exceptions`: re-exports `SEDriftReportInvalidFindings`, `SEInvalidDriftReportException`
- `hscaffold.models.managed.drift.reports.exceptions.drift_report_exceptions`: class `SEInvalidDriftReportException(SEInvalidModelException)`; class `SEDriftReportInvalidFindings(SEInvalidDriftReportException)`

### T1.05

Commits on `origin/develop`: `ece4ac41d` T1.05: AI coding tool adapter interface and its two scopes.

- `hscaffold.adapters.ai.ai_tool_adapter`: class `AiToolAdapter(ABC)`
  - `INTERFACE_VERSION: ClassVar[str]`
  - `TIERS_KEY: ClassVar[str]`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `EXECUTABLE: ClassVar[str]`
  - `CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]]`
  - `TIER_MODELS: ClassVar[Dict[AgentTier, str]]`
  - `FORBIDDEN_ACTIONS: ClassVar[Tuple[str, ...]]`
  - `VERSION_OPTION: ClassVar[str]`
  - `VERSION_TIMEOUT_S: ClassVar[int]`
  - `def __init__(self, executable: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def describe(self) -> AdapterDescription`
  - `def scopes(self) -> List[ScopeSpec]`
  - `def scope(self, name: AiToolScope) -> ScopeSpec`
  - `def target_path(self, kind: FileKind, name: str, scope: AiToolScope) -> str`
  - `def files(self, config: HarnessConfig, scope: AiToolScope) -> List[FileSpec]`
  - `def instruction_files(self, root: Path) -> List[Path]`
  - `def lacks(self) -> List[Lack]`
  - `def capability_gaps(self) -> List[AdapterCapability]`
  - `def check_available(self) -> ToolAvailability`
  - `def model_for_tier(self, tier: AgentTier) -> str`
  - `def headless_command(self, request: AgentRequest) -> HeadlessCommand`
  - `def read_output(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput`
  - `def forbidden_actions(self) -> List[str]`
- `hscaffold.models.agent_runs.enums`: class `AgentTier(StrEnum)`; class `AgentTool(StrEnum)`
- `hscaffold.models.agent_runs.outputs.exceptions`: re-exports `SEAgentOutputInvalidResult`, `SEAgentOutputInvalidText`, `SEAgentOutputInvalidTokens`, `SEInvalidAgentOutputException`
- `hscaffold.models.agent_runs.outputs.exceptions.agent_output_exceptions`: class `SEInvalidAgentOutputException(SEInvalidModelException)`; class `SEAgentOutputInvalidResult(SEInvalidAgentOutputException)`; class `SEAgentOutputInvalidText(SEInvalidAgentOutputException)`; class `SEAgentOutputInvalidTokens(SEInvalidAgentOutputException)`
- `hscaffold.models.agent_runs.outputs.output`: class `AgentOutput(BaseModel)`
  - `text: str`
  - `result: Optional[Dict[str, JsonValue]]`
  - `tokens: Optional[Dict[str, int]]`
- `hscaffold.models.agent_runs.requests.exceptions`: re-exports `SEAgentRequestInvalidPrompt`, `SEAgentRequestInvalidTaskId`, `SEAgentRequestInvalidTier`, `SEAgentRequestInvalidTimeout`, `SEAgentRequestInvalidTools`, `SEAgentRequestInvalidWorktree`, `SEInvalidAgentRequestException`
- `hscaffold.models.agent_runs.requests.exceptions.agent_request_exceptions`: class `SEInvalidAgentRequestException(SEInvalidModelException)`; class `SEAgentRequestInvalidPrompt(SEInvalidAgentRequestException)`; class `SEAgentRequestInvalidTaskId(SEInvalidAgentRequestException)`; class `SEAgentRequestInvalidTier(SEInvalidAgentRequestException)`; class `SEAgentRequestInvalidTimeout(SEInvalidAgentRequestException)`; class `SEAgentRequestInvalidTools(SEInvalidAgentRequestException)`; class `SEAgentRequestInvalidWorktree(SEInvalidAgentRequestException)`
- `hscaffold.models.agent_runs.requests.request`: class `AgentRequest(BaseModel)`
  - `TIMEOUT_S_MIN: ClassVar[int]`
  - `task_id: str`
  - `tier: AgentTier`
  - `prompt: str`
  - `tools: List[AgentTool]`
  - `worktree: str`
  - `timeout_s: int`
- `hscaffold.models.ai_adapters.availabilities.availability`: class `ToolAvailability(BaseModel)`
  - `installed: bool`
  - `version: Optional[str]`
  - `headless: bool`
- `hscaffold.models.ai_adapters.availabilities.exceptions`: re-exports `SEInvalidToolAvailabilityException`, `SEToolAvailabilityInconsistent`, `SEToolAvailabilityInvalidHeadless`, `SEToolAvailabilityInvalidInstalled`, `SEToolAvailabilityInvalidVersion`
- `hscaffold.models.ai_adapters.availabilities.exceptions.tool_availability_exceptions`: class `SEInvalidToolAvailabilityException(SEInvalidModelException)`; class `SEToolAvailabilityInconsistent(SEInvalidToolAvailabilityException)`; class `SEToolAvailabilityInvalidHeadless(SEInvalidToolAvailabilityException)`; class `SEToolAvailabilityInvalidInstalled(SEInvalidToolAvailabilityException)`; class `SEToolAvailabilityInvalidVersion(SEInvalidToolAvailabilityException)`
- `hscaffold.models.ai_adapters.descriptions.description`: class `AdapterDescription(BaseModel)`
  - `ID_PATTERN: ClassVar[str]`
  - `id: str`
  - `name: str`
  - `scopes: List[AiToolScope]`
  - `capabilities: List[AdapterCapability]`
- `hscaffold.models.ai_adapters.descriptions.exceptions`: re-exports `SEAdapterDescriptionInvalidCapabilities`, `SEAdapterDescriptionInvalidId`, `SEAdapterDescriptionInvalidName`, `SEAdapterDescriptionInvalidScopes`, `SEInvalidAdapterDescriptionException`
- `hscaffold.models.ai_adapters.descriptions.exceptions.adapter_description_exceptions`: class `SEInvalidAdapterDescriptionException(SEInvalidModelException)`; class `SEAdapterDescriptionInvalidCapabilities(SEInvalidAdapterDescriptionException)`; class `SEAdapterDescriptionInvalidId(SEInvalidAdapterDescriptionException)`; class `SEAdapterDescriptionInvalidName(SEInvalidAdapterDescriptionException)`; class `SEAdapterDescriptionInvalidScopes(SEInvalidAdapterDescriptionException)`
- `hscaffold.models.ai_adapters.enums`: class `AdapterCapability(StrEnum)`; class `FileKind(StrEnum)`
- `hscaffold.models.ai_adapters.exceptions`: re-exports `SEAdapterError`, `SEAdapterHeadlessUnavailable`, `SEAdapterKindUnsupported`, `SEAdapterOutputUnreadable`, `SEAdapterScopeUnsupported`, `SEAdapterTierUnknown`
- `hscaffold.models.ai_adapters.exceptions.adapter_errors`: class `SEAdapterError(SEError)`; class `SEAdapterHeadlessUnavailable(SEAdapterError)`; class `SEAdapterKindUnsupported(SEAdapterError)`; class `SEAdapterOutputUnreadable(SEAdapterError)`; class `SEAdapterScopeUnsupported(SEAdapterError)`; class `SEAdapterTierUnknown(SEAdapterError)`
  - `def __init__(self, adapter_id: str, cause: str, action: str) -> None`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.models.ai_adapters.file_specs.exceptions`: re-exports `SEFileSpecInvalidKind`, `SEFileSpecInvalidPath`, `SEFileSpecInvalidRepositoryOnly`, `SEFileSpecInvalidTemplate`, `SEFileSpecInvalidTemplateVersion`, `SEInvalidFileSpecException`
- `hscaffold.models.ai_adapters.file_specs.exceptions.file_spec_exceptions`: class `SEInvalidFileSpecException(SEInvalidModelException)`; class `SEFileSpecInvalidKind(SEInvalidFileSpecException)`; class `SEFileSpecInvalidPath(SEInvalidFileSpecException)`; class `SEFileSpecInvalidRepositoryOnly(SEInvalidFileSpecException)`; class `SEFileSpecInvalidTemplate(SEInvalidFileSpecException)`; class `SEFileSpecInvalidTemplateVersion(SEInvalidFileSpecException)`
- `hscaffold.models.ai_adapters.file_specs.file_spec`: class `FileSpec(BaseModel)`
  - `kind: FileKind`
  - `path: str`
  - `template: str`
  - `template_version: str`
  - `repository_only: bool`
- `hscaffold.models.ai_adapters.headless_commands.exceptions`: re-exports `SEHeadlessCommandInvalidArguments`, `SEHeadlessCommandInvalidEnvironment`, `SEHeadlessCommandInvalidStdinText`, `SEHeadlessCommandInvalidWorkingFolder`, `SEInvalidHeadlessCommandException`
- `hscaffold.models.ai_adapters.headless_commands.exceptions.headless_command_exceptions`: class `SEInvalidHeadlessCommandException(SEInvalidModelException)`; class `SEHeadlessCommandInvalidArguments(SEInvalidHeadlessCommandException)`; class `SEHeadlessCommandInvalidEnvironment(SEInvalidHeadlessCommandException)`; class `SEHeadlessCommandInvalidStdinText(SEInvalidHeadlessCommandException)`; class `SEHeadlessCommandInvalidWorkingFolder(SEInvalidHeadlessCommandException)`
- `hscaffold.models.ai_adapters.headless_commands.headless_command`: class `HeadlessCommand(BaseModel)`
  - `arguments: List[str]`
  - `environment: Dict[str, str]`
  - `working_folder: str`
  - `stdin_text: str`
- `hscaffold.models.ai_adapters.lacks.exceptions`: re-exports `SEInvalidLackException`, `SELackInvalidCapability`, `SELackInvalidMessage`, `SELackInvalidReplacement`
- `hscaffold.models.ai_adapters.lacks.exceptions.lack_exceptions`: class `SEInvalidLackException(SEInvalidModelException)`; class `SELackInvalidCapability(SEInvalidLackException)`; class `SELackInvalidMessage(SEInvalidLackException)`; class `SELackInvalidReplacement(SEInvalidLackException)`
- `hscaffold.models.ai_adapters.lacks.lack`: class `Lack(BaseModel)`
  - `capability: AdapterCapability`
  - `replacement: str`
  - `message: str`
- `hscaffold.models.ai_adapters.scope_specs.exceptions`: re-exports `SEInvalidScopeSpecException`, `SEScopeSpecInvalidKinds`, `SEScopeSpecInvalidName`, `SEScopeSpecInvalidRoot`, `SEScopeSpecRepositoryOnlyKind`
- `hscaffold.models.ai_adapters.scope_specs.exceptions.scope_spec_exceptions`: class `SEInvalidScopeSpecException(SEInvalidModelException)`; class `SEScopeSpecInvalidKinds(SEInvalidScopeSpecException)`; class `SEScopeSpecInvalidName(SEInvalidScopeSpecException)`; class `SEScopeSpecInvalidRoot(SEInvalidScopeSpecException)`; class `SEScopeSpecRepositoryOnlyKind(SEInvalidScopeSpecException)`
- `hscaffold.models.ai_adapters.scope_specs.scope_spec`: class `ScopeSpec(BaseModel)`
  - `REPOSITORY_ONLY_KINDS: ClassVar[FrozenSet[FileKind]]`
  - `name: AiToolScope`
  - `root: str`
  - `kinds: List[FileKind]`

### T1.07

Commits on `origin/develop`: `3dfee3456` T1.07: the version tests run their stand-in tool on Windows too; `e553e75b6` T1.07: Codex adapter.

- `hscaffold.adapters.ai.ai_tool_adapter`: class `AiToolAdapter(ABC)`
  - `INTERFACE_VERSION: ClassVar[str]`
  - `TIERS_KEY: ClassVar[str]`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `EXECUTABLE: ClassVar[str]`
  - `CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]]`
  - `TIER_MODELS: ClassVar[Dict[AgentTier, str]]`
  - `FORBIDDEN_ACTIONS: ClassVar[Tuple[str, ...]]`
  - `VERSION_OPTION: ClassVar[str]`
  - `VERSION_TIMEOUT_S: ClassVar[int]`
  - `def __init__(self, executable: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def describe(self) -> AdapterDescription`
  - `def scopes(self) -> List[ScopeSpec]`
  - `def scope(self, name: AiToolScope) -> ScopeSpec`
  - `def target_path(self, kind: FileKind, name: str, scope: AiToolScope) -> str`
  - `def files(self, config: HarnessConfig, scope: AiToolScope) -> List[FileSpec]`
  - `def instruction_files(self, root: Path) -> List[Path]`
  - `def lacks(self) -> List[Lack]`
  - `def capability_gaps(self) -> List[AdapterCapability]`
  - `def check_available(self) -> ToolAvailability`
  - `def model_for_tier(self, tier: AgentTier) -> str`
  - `def headless_command(self, request: AgentRequest) -> HeadlessCommand`
  - `def read_output(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput`
  - `def forbidden_actions(self) -> List[str]`
- `hscaffold.adapters.ai.claude_code.claude_code_adapter`: class `ClaudeCodeAdapter(AiToolAdapter)`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `EXECUTABLE: ClassVar[str]`
  - `CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]]`
  - `TEMPLATE_PREFIX: ClassVar[str]`
  - `TEMPLATE_VERSION: ClassVar[str]`
  - `PROJECT_ROOT: ClassVar[str]`
  - `GLOBAL_ROOT: ClassVar[str]`
  - `GLOBAL_FOLDER: ClassVar[str]`
  - `INSTRUCTIONS_FILE: ClassVar[str]`
  - `SETTINGS_PATH: ClassVar[str]`
  - `RULE_INDEX_NAME: ClassVar[str]`
  - `PROJECT_KINDS: ClassVar[Tuple[FileKind, ...]]`
  - `GLOBAL_KINDS: ClassVar[Tuple[FileKind, ...]]`
  - `AGENT_NAMES: ClassVar[Tuple[str, ...]]`
  - `SKILL_NAMES: ClassVar[Tuple[str, ...]]`
  - `HOOK_EVENTS: ClassVar[Dict[str, str]]`
  - `HOOK_COMMAND_PREFIX: ClassVar[str]`
  - `TIER_MODELS: ClassVar[Dict[AgentTier, str]]`
  - `TOOL_NAMES: ClassVar[Dict[AgentTool, Tuple[str, ...]]]`
  - `OUTPUT_FORMAT: ClassVar[str]`
  - `FORBIDDEN_ACTIONS: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, executable: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def scopes(self) -> List[ScopeSpec]`
  - `def templates(self) -> List[Template]`
  - `def instruction_files(self, root: Path) -> List[Path]`
  - `def lacks(self) -> List[Lack]`
  - `def read_output(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput`
  - `def scope_folder(self, scope: AiToolScope, project_root: Path, home_root: Path) -> Path`
  - `def file_in_force(self, kind: FileKind, name: str, project_root: Path, home_root: Path) -> Optional[Path]`
- `hscaffold.adapters.ai.codex.codex_adapter`: class `CodexAdapter(AiToolAdapter)`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `EXECUTABLE: ClassVar[str]`
  - `CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]]`
  - `TEMPLATE_PREFIX: ClassVar[str]`
  - `TEMPLATE_VERSION: ClassVar[str]`
  - `TEMPLATES_FOLDER: ClassVar[str]`
  - `PROJECT_ROOT: ClassVar[str]`
  - `PROJECT_KINDS: ClassVar[Tuple[FileKind, ...]]`
  - `INSTRUCTIONS_FILE: ClassVar[str]`
  - `CONFIG_FILE: ClassVar[str]`
  - `HOOKS_FILE: ClassVar[str]`
  - `AGENTS_FOLDER: ClassVar[str]`
  - `SKILLS_FOLDER: ClassVar[str]`
  - `RULES_FOLDER: ClassVar[str]`
  - `RULES_NAME: ClassVar[str]`
  - `INSTRUCTION_NAMES: ClassVar[Tuple[str, ...]]`
  - `AGENT_TIERS: ClassVar[Dict[str, AgentTier]]`
  - `SKILL_NAMES: ClassVar[Tuple[str, ...]]`
  - `TIER_MODELS: ClassVar[Dict[AgentTier, str]]`
  - `FORBIDDEN_ACTIONS: ClassVar[Tuple[str, ...]]`
  - `EXEC_COMMAND: ClassVar[str]`
  - `MODEL_OPTION: ClassVar[str]`
  - `SANDBOX_OPTION: ClassVar[str]`
  - `JSON_OPTION: ClassVar[str]`
  - `STDIN_PROMPT: ClassVar[str]`
  - `READ_ONLY_SANDBOX: ClassVar[str]`
  - `WRITE_SANDBOX: ClassVar[str]`
  - `WRITING_TOOLS: ClassVar[FrozenSet[AgentTool]]`
  - `VERSION_TIMEOUT_S: ClassVar[int]`
  - `def __init__(self, executable: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def scopes(self) -> List[ScopeSpec]`
  - `def templates(self) -> List[Template]`
  - `def instruction_files(self, root: Path) -> List[Path]`
  - `def lacks(self) -> List[Lack]`
  - `def read_output(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput`
- `hscaffold.adapters.ai.codex.outputs.output_reader`: class `CodexOutputReader`
  - `ADAPTER_ID: ClassVar[str]`
  - `TYPE_KEY: ClassVar[str]`
  - `ITEM_KEY: ClassVar[str]`
  - `TEXT_KEY: ClassVar[str]`
  - `USAGE_KEY: ClassVar[str]`
  - `INPUT_TOKENS_KEY: ClassVar[str]`
  - `OUTPUT_TOKENS_KEY: ClassVar[str]`
  - `ITEM_COMPLETED: ClassVar[str]`
  - `AGENT_MESSAGE: ClassVar[str]`
  - `TURN_COMPLETED: ClassVar[str]`
  - `FAILURE_TYPES: ClassVar[FrozenSet[str]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def read(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput`

### T1.08

Commits on `origin/develop`: `1a0b62d7b` T1.08: Gemini CLI adapter.

- `hscaffold.adapters.ai.gemini.gemini_adapter`: class `GeminiAdapter(AiToolAdapter)`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `EXECUTABLE: ClassVar[str]`
  - `CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]]`
  - `PROJECT_ROOT: ClassVar[str]`
  - `GLOBAL_ROOT: ClassVar[str]`
  - `TOOL_FOLDER: ClassVar[str]`
  - `INSTRUCTIONS_FILE: ClassVar[str]`
  - `TEMPLATES_FOLDER: ClassVar[str]`
  - `PROJECT_KINDS: ClassVar[Tuple[FileKind, ...]]`
  - `GLOBAL_KINDS: ClassVar[Tuple[FileKind, ...]]`
  - `SCOPE_PRECEDENCE: ClassVar[Tuple[AiToolScope, ...]]`
  - `TEMPLATE_VERSION: ClassVar[str]`
  - `TEMPLATES: ClassVar[Tuple[Tuple[FileKind, str, str, bool], ...]]`
  - `TIER_MODELS: ClassVar[Dict[AgentTier, str]]`
  - `TOOL_NAMES: ClassVar[Dict[AgentTool, Tuple[str, ...]]]`
  - `PROMPT_OPTION: ClassVar[str]`
  - `MODEL_OPTION: ClassVar[str]`
  - `OUTPUT_FORMAT_OPTION: ClassVar[str]`
  - `OUTPUT_FORMAT: ClassVar[str]`
  - `ALLOWED_TOOLS_OPTION: ClassVar[str]`
  - `VERSION_TIMEOUT_S: ClassVar[int]`
  - `FORBIDDEN_ACTIONS: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, executable: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def scopes(self) -> List[ScopeSpec]`
  - `def instruction_files(self, root: Path) -> List[Path]`
  - `def lacks(self) -> List[Lack]`
  - `def read_output(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput`
- `hscaffold.adapters.ai.gemini.outputs.output_reader`: class `GeminiOutputReader`
  - `ADAPTER_ID: ClassVar[str]`
  - `RESPONSE_KEY: ClassVar[str]`
  - `ERROR_KEY: ClassVar[str]`
  - `STATS_KEY: ClassVar[str]`
  - `MODELS_KEY: ClassVar[str]`
  - `TOKENS_KEY: ClassVar[str]`
  - `TOTAL_KEY: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def read(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput`

### T1.09

Commits on `origin/develop`: `8d9d0bbbc` T1.09: Cursor adapter.

- `hscaffold.adapters.ai.cursor.cursor_adapter`: class `CursorAdapter(AiToolAdapter)`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `EXECUTABLE: ClassVar[str]`
  - `CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]]`
  - `PROJECT_ROOT: ClassVar[str]`
  - `INSTRUCTIONS_FILE: ClassVar[str]`
  - `EDITOR_FOLDER: ClassVar[str]`
  - `COMMAND_LINE_FOLDER: ClassVar[str]`
  - `TEMPLATES_FOLDER: ClassVar[str]`
  - `PROJECT_KINDS: ClassVar[Tuple[FileKind, ...]]`
  - `TEMPLATE_VERSION: ClassVar[str]`
  - `TEMPLATES: ClassVar[Tuple[Tuple[FileKind, str, str, str, bool], ...]]`
  - `DEFAULT_MODEL: ClassVar[str]`
  - `TIER_MODELS: ClassVar[Dict[AgentTier, str]]`
  - `FORBIDDEN_ACTIONS: ClassVar[Tuple[str, ...]]`
  - `LACKS: ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]]`
  - `def __init__(self, executable: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def scopes(self) -> List[ScopeSpec]`
  - `def instruction_files(self, root: Path) -> List[Path]`
  - `def lacks(self) -> List[Lack]`
  - `def read_output(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput`
- `hscaffold.adapters.ai.cursor.outputs.output_reader`: class `CursorOutputReader`
  - `ADAPTER_ID: ClassVar[str]`
  - `ACTION: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def read(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput`

### T1.12

Commits on `origin/develop`: `7046d83c4` T1.12: Antigravity CLI adapter.

- `hscaffold.adapters.ai.antigravity.antigravity_adapter`: class `AntigravityAdapter(AiToolAdapter)`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `EXECUTABLE: ClassVar[str]`
  - `CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]]`
  - `PROJECT_ROOT: ClassVar[str]`
  - `GLOBAL_ROOT: ClassVar[str]`
  - `RULES_INDEX_NAME: ClassVar[str]`
  - `USER_SETTINGS_PATH: ClassVar[str]`
  - `TEMPLATES_FOLDER: ClassVar[str]`
  - `PROJECT_KINDS: ClassVar[Tuple[FileKind, ...]]`
  - `GLOBAL_KINDS: ClassVar[Tuple[FileKind, ...]]`
  - `TEMPLATE_VERSION: ClassVar[str]`
  - `VERSION_TIMEOUT_S: ClassVar[int]`
  - `PROJECT_PREFIX: ClassVar[str]`
  - `INSTRUCTIONS_FILE: ClassVar[str]`
  - `PROMPT_OPTION: ClassVar[str]`
  - `MODEL_OPTION: ClassVar[str]`
  - `FORMAT_OPTIONS: ClassVar[Tuple[str, str]]`
  - `TEMPLATES: ClassVar[Tuple[Tuple[FileKind, str, str, bool], ...]]`
  - `TIER_MODELS: ClassVar[Dict[AgentTier, str]]`
  - `TOOL_NAMES: ClassVar[Dict[AgentTool, Tuple[str, ...]]]`
  - `FORBIDDEN_ACTIONS: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, executable: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def scopes(self) -> List[ScopeSpec]`
  - `def instruction_files(self, root: Path) -> List[Path]`
  - `def lacks(self) -> List[Lack]`
  - `def ci_lacks(self) -> List[Lack]`
  - `def read_output(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput`
- `hscaffold.adapters.ai.antigravity.outputs.output_reader`: class `AntigravityOutputReader`
  - `ADAPTER_ID: ClassVar[str]`
  - `RESPONSE_KEY: ClassVar[str]`
  - `ERROR_KEY: ClassVar[str]`
  - `STATS_KEY: ClassVar[str]`
  - `MODELS_KEY: ClassVar[str]`
  - `TOKENS_KEY: ClassVar[str]`
  - `TOTAL_KEY: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def read(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput`
- `hscaffold.adapters.ai.antigravity.rules.rule_check`: class `AntigravityRuleCheck`
  - `RULES_FOLDER: ClassVar[str]`
  - `RULE_SUFFIX: ClassVar[str]`
  - `FRONT_MATTER_FENCE: ClassVar[str]`
  - `BYTE_ORDER_MARK: ClassVar[str]`
  - `ACCEPTED_KEYS: ClassVar[FrozenSet[str]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def unread_rules(self, root: Path) -> List[str]`
- `hscaffold.models.config.ai_tools.enums`: class `AiToolId(StrEnum)`; class `AiToolScope(StrEnum)`
