# 🧭 Planner facts: T2.11

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `17d4d9a` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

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

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/adapters/ai, src/hscaffold/commands, src/hscaffold/modules/setup, tests/contracts, tests/setup). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

| Folder | Python files | Open tickets adding files |
| --- | --- | --- |
| `src/hscaffold/commands` | 5 of 5 | none |

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T1.06

Commits on `origin/develop`: `72180a202` T1.06: entry-point groups in snake case, as the packaging standard requires; `6695581c0` T1.06: Claude Code adapter.

- `hscaffold.managed.generations.generation`: class `Generation`
  - `ROOT: ClassVar[str]`
  - `def __init__(self, scope_root: Path, scope: AiToolScope, engine_version: str, logger: Optional[Logger]=None) -> None`
  - `def generate(self, files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`
- `hscaffold.models.registry.enums`: class `RegistryKind(StrEnum)`
  - `@property def group(self) -> str`

### T1.07

Commits on `origin/develop`: `3dfee3456` T1.07: the version tests run their stand-in tool on Windows too; `e553e75b6` T1.07: Codex adapter.

- No Python or TypeScript source module: nothing to pin.

### T1.08

Commits on `origin/develop`: `1a0b62d7b` T1.08: Gemini CLI adapter.

- No Python or TypeScript source module: nothing to pin.

### T1.09

Commits on `origin/develop`: `8d9d0bbbc` T1.09: Cursor adapter.

- No Python or TypeScript source module: nothing to pin.

### T1.10

Commits on `origin/develop`: `c02f637e5` T1.10: `upgrade`, `uninstall` and `doctor`.

- `hscaffold.models.lifecycle.changes.change`: class `FileChange(BaseModel)`
  - `path: str`
  - `kind: ChangeKind`
  - `reason: Optional[str]`
- `hscaffold.models.lifecycle.changes.enums`: class `ChangeKind(StrEnum)`
- `hscaffold.models.lifecycle.changes.exceptions`: re-exports `SEFileChangeInvalidKind`, `SEFileChangeInvalidPath`, `SEFileChangeInvalidReason`, `SEInvalidFileChangeException`
- `hscaffold.models.lifecycle.changes.exceptions.file_change_exceptions`: class `SEInvalidFileChangeException(SEInvalidModelException)`; class `SEFileChangeInvalidKind(SEInvalidFileChangeException)`; class `SEFileChangeInvalidPath(SEInvalidFileChangeException)`; class `SEFileChangeInvalidReason(SEInvalidFileChangeException)`
- `hscaffold.models.lifecycle.doctors.checks.doctor_check`: class `DoctorCheck(BaseModel)`
  - `section: CheckSection`
  - `status: CheckStatus`
  - `subject: str`
  - `detail: str`
  - `fix: Optional[str]`
- `hscaffold.models.lifecycle.doctors.checks.enums`: class `CheckSection(StrEnum)`; class `CheckStatus(StrEnum)`
- `hscaffold.models.lifecycle.doctors.checks.exceptions`: re-exports `SEDoctorCheckInvalidDetail`, `SEDoctorCheckInvalidFix`, `SEDoctorCheckInvalidSection`, `SEDoctorCheckInvalidStatus`, `SEDoctorCheckInvalidSubject`, `SEInvalidDoctorCheckException`
- `hscaffold.models.lifecycle.doctors.checks.exceptions.doctor_check_exceptions`: class `SEInvalidDoctorCheckException(SEInvalidModelException)`; class `SEDoctorCheckInvalidDetail(SEInvalidDoctorCheckException)`; class `SEDoctorCheckInvalidFix(SEInvalidDoctorCheckException)`; class `SEDoctorCheckInvalidSection(SEInvalidDoctorCheckException)`; class `SEDoctorCheckInvalidStatus(SEInvalidDoctorCheckException)`; class `SEDoctorCheckInvalidSubject(SEInvalidDoctorCheckException)`
- `hscaffold.models.lifecycle.doctors.diagnostics.doctor_diagnostic`: class `Diagnostic(BaseModel)`
  - `engine_version: str`
  - `manifests: Dict[str, str]`
  - `checks: List[DoctorCheck]`
  - `usage_error: Optional[str]`
  - `usage_fix: Optional[str]`
  - `@property def problems(self) -> int`
  - `@property def warnings(self) -> int`
  - `@property def exit_code(self) -> ExitCode`
- `hscaffold.models.lifecycle.doctors.diagnostics.exceptions`: re-exports `SEDiagnosticInvalidChecks`, `SEDiagnosticInvalidEngineVersion`, `SEDiagnosticInvalidManifests`, `SEDiagnosticInvalidUsageError`, `SEDiagnosticInvalidUsageFix`, `SEInvalidDiagnosticException`
- `hscaffold.models.lifecycle.doctors.diagnostics.exceptions.diagnostic_exceptions`: class `SEInvalidDiagnosticException(SEInvalidModelException)`; class `SEDiagnosticInvalidChecks(SEInvalidDiagnosticException)`; class `SEDiagnosticInvalidEngineVersion(SEInvalidDiagnosticException)`; class `SEDiagnosticInvalidManifests(SEInvalidDiagnosticException)`; class `SEDiagnosticInvalidUsageError(SEInvalidDiagnosticException)`; class `SEDiagnosticInvalidUsageFix(SEInvalidDiagnosticException)`
- `hscaffold.models.lifecycle.previews.exceptions`: re-exports `SEChangePreviewDuplicatePath`, `SEChangePreviewInvalidChanges`, `SEChangePreviewInvalidEngineFrom`, `SEChangePreviewInvalidEngineTo`, `SEChangePreviewInvalidManifest`, `SEChangePreviewInvalidOverridesKept`, `SEChangePreviewInvalidScope`, `SEInvalidChangePreviewException`
- `hscaffold.models.lifecycle.previews.exceptions.change_preview_exceptions`: class `SEInvalidChangePreviewException(SEInvalidModelException)`; class `SEChangePreviewDuplicatePath(SEInvalidChangePreviewException)`; class `SEChangePreviewInvalidChanges(SEInvalidChangePreviewException)`; class `SEChangePreviewInvalidEngineFrom(SEInvalidChangePreviewException)`; class `SEChangePreviewInvalidEngineTo(SEInvalidChangePreviewException)`; class `SEChangePreviewInvalidManifest(SEInvalidChangePreviewException)`; class `SEChangePreviewInvalidOverridesKept(SEInvalidChangePreviewException)`; class `SEChangePreviewInvalidScope(SEInvalidChangePreviewException)`
- `hscaffold.models.lifecycle.previews.preview`: class `ChangePreview(BaseModel)`
  - `scope: AiToolScope`
  - `manifest: str`
  - `engine_from: Optional[str]`
  - `engine_to: Optional[str]`
  - `changes: List[FileChange]`
  - `overrides_kept: int`
  - `@property def pending(self) -> List[FileChange]`
  - `@property def drifted(self) -> List[FileChange]`
  - `@property def orphans(self) -> List[FileChange]`
  - `@property def unchanged_count(self) -> int`
  - `@property def is_up_to_date(self) -> bool`
- `hscaffold.models.lifecycle.roots.exceptions`: re-exports `SEInvalidScopeRootsException`, `SEScopeRootsInvalidHome`, `SEScopeRootsInvalidProject`
- `hscaffold.models.lifecycle.roots.exceptions.scope_roots_exceptions`: class `SEInvalidScopeRootsException(SEInvalidModelException)`; class `SEScopeRootsInvalidHome(SEInvalidScopeRootsException)`; class `SEScopeRootsInvalidProject(SEInvalidScopeRootsException)`
- `hscaffold.models.lifecycle.roots.roots`: class `ScopeRoots(BaseModel)`
  - `project: Path`
  - `home: Path`
  - `def of(self, scope: AiToolScope) -> Path`
- `hscaffold.modules.lifecycle.backups.backup_folder`: class `BackupFolder`
  - `FOLDER: ClassVar[str]`
  - `def __init__(self, scope_root: Path, logger: Optional[Logger]=None) -> None`
  - `def save(self, paths: Sequence[str], stamp: str) -> Path`
- `hscaffold.modules.lifecycle.doctors.doctor`: class `Doctor(LifecycleFlow)`
  - `COMMAND: ClassVar[str]`
  - `SECTIONS: ClassVar[Dict[AiToolScope, CheckSection]]`
  - `def __init__(self, roots: ScopeRoots, engine_version: str, scope: Optional[AiToolScope]=None, drift_only: bool=False, toolset: Optional[Toolset]=None, console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) -> None`
  - `def diagnose(self) -> Diagnostic`
  - `def doctor(self) -> ExitCode`
- `hscaffold.modules.lifecycle.exceptions`: re-exports `SELifecycleAdapterInvalid`, `SELifecycleBackupFailed`, `SELifecycleConfigRefused`, `SELifecycleError`, `SELifecycleManifestUnreadable`, `SELifecyclePathOutsideScope`, `SELifecycleScopeMissing`
- `hscaffold.modules.lifecycle.exceptions.lifecycle_errors`: class `SELifecycleError(SEError)`; class `SELifecycleAdapterInvalid(SELifecycleError)`; class `SELifecycleBackupFailed(SELifecycleError)`; class `SELifecycleConfigRefused(SELifecycleError)`; class `SELifecycleManifestUnreadable(SELifecycleError)`; class `SELifecyclePathOutsideScope(SELifecycleError)`; class `SELifecycleScopeMissing(SELifecycleError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.modules.lifecycle.previews.preview_screen`: class `PreviewScreen(TerminalView[ChangePreview])`
  - `WORDS: ClassVar[Dict[ChangeKind, str]]`
  - `LINES: ClassVar[Dict[ChangeKind, LineKind]]`
  - `UP_TO_DATE: ClassVar[str]`
  - `def __init__(self, command: str, console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) -> None`
  - `def display(self, preview: ChangePreview) -> None`
- `hscaffold.modules.lifecycle.toolsets.toolset`: class `Toolset`
  - `TEMPLATES_FOLDER: ClassVar[str]`
  - `def __init__(self, registry: Optional[Registry]=None, logger: Optional[Logger]=None) -> None`
  - `def scopes(self, config: HarnessConfig, chosen: Optional[AiToolScope]) -> List[AiToolScope]`
  - `def adapters(self, config: HarnessConfig, scope: AiToolScope, chosen: Optional[AiToolScope]) -> List[AiToolAdapter]`
  - `def templates_folder(self, adapter: AiToolAdapter) -> Path`
- `hscaffold.modules.lifecycle.uninstalls.uninstall`: class `Uninstall(LifecycleFlow)`
  - `COMMAND: ClassVar[str]`
  - `REMOVE_QUESTION: ClassVar[str]`
  - `REMOVE_EDITED_QUESTION: ClassVar[str]`
  - `MANAGED: ClassVar[str]`
  - `EDITED_BY_HAND: ClassVar[str]`
  - `def __init__(self, roots: ScopeRoots, scope: Optional[AiToolScope]=None, dry_run: bool=False, assume_yes: bool=False, purge_overrides: bool=False, console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) -> None`
  - `def uninstall(self) -> ExitCode`
- `hscaffold.modules.lifecycle.upgrades.upgrade`: class `Upgrade(LifecycleFlow)`
  - `COMMAND: ClassVar[str]`
  - `WRITE_QUESTION: ClassVar[str]`
  - `REPLACE_QUESTION: ClassVar[str]`
  - `NO_TOOL: ClassVar[str]`
  - `UNATTENDED: ClassVar[str]`
  - `DECLINED: ClassVar[str]`
  - `def __init__(self, roots: ScopeRoots, engine_version: str, scope: Optional[AiToolScope]=None, dry_run: bool=False, assume_yes: bool=False, toolset: Optional[Toolset]=None, console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) -> None`
  - `def upgrade(self) -> ExitCode`
- `hscaffold.modules.lifecycle.upgrades.upgrade_diff`: class `UpgradeDiff`
  - `NEW_FILE: ClassVar[str]`
  - `MISSING: ClassVar[str]`
  - `TEMPLATE_CHANGED: ClassVar[str]`
  - `OVERRIDE_APPLIED: ClassVar[str]`
  - `NO_LONGER_GENERATED: ClassVar[str]`
  - `EDITED_BY_HAND: ClassVar[str]`
  - `NOT_MANAGED: ClassVar[str]`
  - `NO_MANAGED_FILE: ClassVar[str]`
  - `def __init__(self, scope_root: Path, digest: Optional[ContentDigest]=None, logger: Optional[Logger]=None) -> None`
  - `def compare(self, scope: AiToolScope, files: Sequence[Tuple[ManagedFile, bytes]], overrides: OverrideReport, manifest: Optional[Manifest], engine_to: str) -> ChangePreview`
- `hscaffold.modules.lifecycle.upgrades.upgrade_scope_render`: class `ScopeRender`
  - `def __init__(self, scope_root: Path, scope: AiToolScope, toolset: Optional[Toolset]=None, logger: Optional[Logger]=None) -> None`
  - `def render(self, config: HarnessConfig, chosen: Optional[AiToolScope]=None) -> Tuple[List[Tuple[ManagedFile, bytes]], OverrideReport]`

### T1.11

Commits on `origin/develop`: `cdb0c3ea9` T1.11: Settings of each AI coding tool, managed key by key, and its whole folder accounted for.

- `hscaffold.managed.exceptions`: re-exports `SEGenerationError`, `SEGenerationFileUnwritable`, `SEManifestFileError`, `SEManifestFileMissing`, `SEManifestFileUnparsable`, `SEManifestFileUnreadable`, `SEManifestFileUnwritable`, `SESettingsFileError`, `SESettingsFileUnparsable`, `SESettingsFileUnreadable`, `SESettingsFileUnwritable`, `SETemplateError`, `SETemplateNotFound`, `SETemplateVariableInvalid`, `SETemplateVariableMissing`, `SETextFileError`, `SETextFileUnreadable`, `SETextFileUnwritable`
- `hscaffold.managed.exceptions.settings_file_errors`: class `SESettingsFileError(SEError)`; class `SESettingsFileUnparsable(SESettingsFileError)`; class `SESettingsFileUnreadable(SESettingsFileError)`; class `SESettingsFileUnwritable(SESettingsFileError)`
- `hscaffold.managed.git_ignores.git_ignore_file`: class `GitIgnoreFile`
  - `FILE_NAME: ClassVar[str]`
  - `def __init__(self, text_file: Optional[TextFile]=None, logger: Optional[Logger]=None) -> None`
  - `def lists(self, root: Path, entry: str) -> bool`
  - `def ensure(self, root: Path, entries: Sequence[str]) -> bool`
- `hscaffold.managed.settings.merges.settings_merge`: class `SettingsMerge`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def merge(self, current: Dict[str, JsonValue], harness: Dict[str, JsonValue]) -> Dict[str, JsonValue]`
  - `def remove(self, current: Dict[str, JsonValue], harness: Dict[str, JsonValue]) -> Dict[str, JsonValue]`
  - `def differences(self, current: Dict[str, JsonValue], harness: Dict[str, JsonValue]) -> List[str]`
- `hscaffold.managed.settings.settings_file`: class `SettingsFile`
  - `INDENT: ClassVar[int]`
  - `def __init__(self, merge: Optional[SettingsMerge]=None, text_file: Optional[TextFile]=None, digest: Optional[ContentDigest]=None, logger: Optional[Logger]=None) -> None`
  - `def read(self, path: Path) -> Dict[str, JsonValue]`
  - `def to_text(self, data: Dict[str, JsonValue]) -> str`
  - `def digest(self, harness: Dict[str, JsonValue]) -> str`
  - `def upgrade(self, path: Path, harness: Dict[str, JsonValue]) -> bool`
  - `def uninstall(self, path: Path, harness: Dict[str, JsonValue]) -> bool`
  - `def key_report(self, root: Path, path: str, harness: Dict[str, JsonValue]) -> DriftReport`
- `hscaffold.managed.tool_folders.tool_folder`: class `ToolFolder`
  - `UNMANAGED_DETAIL: ClassVar[str]`
  - `def __init__(self, root: Path, folders: Sequence[str], managed: Iterable[str], exceptions: Sequence[str], logger: Optional[Logger]=None) -> None`
  - `def unmanaged(self) -> List[str]`
  - `def report(self) -> DriftReport`
- `hscaffold.models.managed.drift.findings.drift_finding`: class `DriftFinding(BaseModel)`
  - `path: str`
  - `state: DriftState`
  - `detail: Optional[str]`
- `hscaffold.models.managed.drift.reports.drift_report`: class `DriftReport(BaseModel)`
  - `findings: List[DriftFinding]`
  - `@property def is_clean(self) -> bool`
  - `@property def exit_code(self) -> ExitCode`

### T1.12

Commits on `origin/develop`: `7046d83c4` T1.12: Antigravity CLI adapter.

- `hscaffold.models.config.ai_tools.enums`: class `AiToolId(StrEnum)`; class `AiToolScope(StrEnum)`
