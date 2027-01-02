# 🧭 Planner facts: T9.83

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `b7dbe57e2` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T9.73** (open): `docs/technical/parity.md`, `src/hscaffold/engine/orchestrator/README.md`, `src/hscaffold/engine/orchestrator/limit/throttle/throttle.py`, `src/hscaffold/engine/orchestrator/run/agent/call/call.py`, `src/hscaffold/engine/orchestrator/run/agent/factory/factory.py`, `src/hscaffold/engine/orchestrator/run/agent/retry/factory/factory.py`, `src/hscaffold/engine/orchestrator/run/agent/retry/retry.py`, `src/hscaffold/engine/orchestrator/run/journal/journal.py`, `src/hscaffold/model/engine/orchestrator/limit/throttle/README.md`, `src/hscaffold/model/engine/orchestrator/limit/throttle/slot/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/limit/throttle/slot/exception/throttle_slot_exceptions.py`, `src/hscaffold/model/engine/orchestrator/limit/throttle/slot/slot.py`, `src/hscaffold/model/engine/orchestrator/run/journal/README.md`, `src/hscaffold/model/engine/orchestrator/run/journal/event/enums.py`, `src/hscaffold/model/engine/orchestrator/run/journal/event/event.py`, `src/hscaffold/model/engine/orchestrator/run/journal/event/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/journal/event/exception/journal_event_exceptions.py`, `src/hscaffold/model/module/rule/README.md`, `src/hscaffold/model/module/rule/efficiency/ticket/exception/__init__.py`, `src/hscaffold/model/module/rule/efficiency/ticket/exception/ticket_facts_exceptions.py`, `src/hscaffold/model/module/rule/efficiency/ticket/ticket.py`, `src/hscaffold/model/module/ticket/README.md`, `src/hscaffold/model/module/ticket/done/verdict/exception/__init__.py`, `src/hscaffold/model/module/ticket/done/verdict/exception/done_verdict_exceptions.py`, `src/hscaffold/model/module/ticket/done/verdict/verdict.py`, `src/hscaffold/module/rule/README.md`, `src/hscaffold/module/rule/efficiency/collect/collect.py`, `src/hscaffold/module/rule/efficiency/fact/fact.py`, `src/hscaffold/module/rule/hook/check/check.py`, `src/hscaffold/module/ticket/README.md`, `src/hscaffold/module/ticket/done/check/gate/gate.py`, `src/hscaffold/module/ticket/done/check/slot/slot.py`, `src/hscaffold/module/ticket/group/run/run.py`, `src/hscaffold/module/ticket/progress/progress.py`, `src/hscaffold/module/ticket/run/worker/worker.py`, `src/hscaffold/module/ticket/start/rule/queue/__init__.py`, `src/hscaffold/module/ticket/start/rule/queue/queue.py`, `src/hscaffold/module/ticket/start/rule/rule.py`, `tests/engine/orchestrator/limit/throttle/throttle/test_wait.py`, `tests/engine/orchestrator/run/agent/factory/test_factory.py`, `tests/engine/orchestrator/run/agent/retry/factory/test_factory.py`, `tests/engine/orchestrator/run/journal/journal/test_wait.py`, `tests/model/engine/orchestrator/limit/throttle/slot/test_slot.py`, `tests/model/engine/orchestrator/run/journal/event/exception/test_journal_event_exceptions.py`, `tests/model/engine/orchestrator/run/journal/event/test_enums.py`, `tests/model/engine/orchestrator/run/journal/event/test_event.py`, `tests/model/module/rule/efficiency/ticket/test_ticket.py`, `tests/model/module/ticket/done/verdict/test_verdict.py`, `tests/module/rule/efficiency/collect/test_collect.py`, `tests/module/rule/efficiency/collect/test_queue.py`, `tests/module/rule/efficiency/epic/collect/test_collect.py`, `tests/module/rule/efficiency/fact/test_queue.py`, `tests/module/rule/hook/check/test_wait.py`, `tests/module/rule/hook/check/wait/test_wait.py`, `tests/module/ticket/done/check/gate/test_time.py`, `tests/module/ticket/done/check/slot/test_wait.py`, `tests/module/ticket/group/run/test_queue.py`, `tests/module/ticket/progress/progress/test_stamped.py`, `tests/module/ticket/run/worker/test_worker.py`, `tests/module/ticket/start/rule/queue/test_queue.py`, `tests/module/ticket/start/rule/rule/queue/test_record.py`
- **T9.76** (open): `docs/technical/configuration.md`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/shard/check.yml`, `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/shard/group.yml`, `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/shard/job.yml`, `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/shard/runner/pytest-collect.txt`, `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/shard/runner/pytest-run.txt`, `src/hscaffold/conf/templates/adapter/git/github/pipeline/automerge.yml`, `src/hscaffold/conf/templates/adapter/git/github/pipeline/shard/check.yml`, `src/hscaffold/conf/templates/adapter/git/github/pipeline/shard/gate.txt`, `src/hscaffold/conf/templates/adapter/git/github/pipeline/shard/job.yml`, `src/hscaffold/conf/templates/adapter/git/github/pipeline/shard/runner/pytest-collect.txt`, `src/hscaffold/conf/templates/adapter/git/github/pipeline/shard/runner/pytest-run.txt`, `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/shard/check.yml`, `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/shard/job.yml`, `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/shard/runner/pytest-collect.txt`, `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/shard/runner/pytest-run.txt`, `src/hscaffold/model/core/config/README.md`, `src/hscaffold/model/core/config/git/config.py`, `src/hscaffold/model/core/config/git/exception/__init__.py`, `src/hscaffold/model/core/config/git/exception/git_config_exceptions.py`, `src/hscaffold/module/setup/README.md`, `src/hscaffold/module/setup/generation/pipeline/automerge/automerge.py`, `src/hscaffold/module/setup/generation/pipeline/render.py`, `src/hscaffold/module/setup/generation/pipeline/shard/__init__.py`, `src/hscaffold/module/setup/generation/pipeline/shard/shard.py`, `tests/extension/adapter/git/pipeline/shard/check/test_check.py`, `tests/extension/adapter/git/pipeline/shard/check/test_program.py`, `tests/extension/adapter/git/pipeline/shard/fixture/bitbucket-both.txt`, `tests/extension/adapter/git/pipeline/shard/fixture/bitbucket-python.txt`, `tests/extension/adapter/git/pipeline/shard/fixture/bitbucket-typescript.txt`, `tests/extension/adapter/git/pipeline/shard/fixture/github-both.txt`, `tests/extension/adapter/git/pipeline/shard/fixture/github-python.txt`, `tests/extension/adapter/git/pipeline/shard/fixture/github-typescript.txt`, `tests/extension/adapter/git/pipeline/shard/fixture/gitlab-both.txt`, `tests/extension/adapter/git/pipeline/shard/fixture/gitlab-python.txt`, `tests/extension/adapter/git/pipeline/shard/fixture/gitlab-typescript.txt`, `tests/extension/adapter/git/pipeline/shard/test_gate.py`, `tests/extension/adapter/git/pipeline/shard/test_jobs.py`, `tests/extension/adapter/git/pipeline/shard/test_lack.py`, `tests/extension/adapter/git/pipeline/shard/test_syntax.py`, `tests/extension/adapter/git/pipeline/shard/test_unchanged.py`, `tests/model/core/config/git/test_config.py`, `tests/module/setup/generation/pipeline/automerge/test_automerge.py`, `tests/module/setup/generation/pipeline/shard/test_shard.py`
- **T9.80** (open): `docs/manual/f02-project-adoption.md`, `src/hscaffold/command/README.md`, `src/hscaffold/command/adoption/adopt.py`, `src/hscaffold/model/module/adoption/README.md`, `src/hscaffold/model/module/adoption/ticket/__init__.py`, `src/hscaffold/model/module/adoption/ticket/carried/__init__.py`, `src/hscaffold/model/module/adoption/ticket/carried/carried.py`, `src/hscaffold/model/module/adoption/ticket/carried/exception/__init__.py`, `src/hscaffold/model/module/adoption/ticket/carried/exception/carried_ticket_exceptions.py`, `src/hscaffold/model/module/adoption/ticket/enums.py`, `src/hscaffold/model/module/adoption/ticket/live/__init__.py`, `src/hscaffold/model/module/adoption/ticket/live/exception/__init__.py`, `src/hscaffold/model/module/adoption/ticket/live/exception/live_run_exceptions.py`, `src/hscaffold/model/module/adoption/ticket/live/live.py`, `src/hscaffold/model/module/adoption/ticket/preview/__init__.py`, `src/hscaffold/model/module/adoption/ticket/preview/exception/__init__.py`, `src/hscaffold/model/module/adoption/ticket/preview/exception/carry_preview_exceptions.py`, `src/hscaffold/model/module/adoption/ticket/preview/preview.py`, `src/hscaffold/model/module/adoption/ticket/report/__init__.py`, `src/hscaffold/model/module/adoption/ticket/report/exception/__init__.py`, `src/hscaffold/model/module/adoption/ticket/report/exception/carry_report_exceptions.py`, `src/hscaffold/model/module/adoption/ticket/report/report.py`, `src/hscaffold/model/module/adoption/ticket/task/__init__.py`, `src/hscaffold/model/module/adoption/ticket/task/exception/__init__.py`, `src/hscaffold/model/module/adoption/ticket/task/exception/carried_task_exceptions.py`, `src/hscaffold/model/module/adoption/ticket/task/task.py`, `src/hscaffold/module/adoption/README.md`, `src/hscaffold/module/adoption/flow/flow.py`, `src/hscaffold/module/adoption/ticket/__init__.py`, `src/hscaffold/module/adoption/ticket/carry/__init__.py`, `src/hscaffold/module/adoption/ticket/carry/carry.py`, `src/hscaffold/module/adoption/ticket/carry/factory/__init__.py`, `src/hscaffold/module/adoption/ticket/carry/factory/factory.py`, `src/hscaffold/module/adoption/ticket/exception/__init__.py`, `src/hscaffold/module/adoption/ticket/exception/carry_errors.py`, `src/hscaffold/module/adoption/ticket/journal/__init__.py`, `src/hscaffold/module/adoption/ticket/journal/journal.py`, `src/hscaffold/module/adoption/ticket/live/__init__.py`, `src/hscaffold/module/adoption/ticket/live/live.py`, `src/hscaffold/module/adoption/ticket/lookup/__init__.py`, `src/hscaffold/module/adoption/ticket/lookup/lookup.py`, `src/hscaffold/module/adoption/ticket/plan/__init__.py`, `src/hscaffold/module/adoption/ticket/plan/plan.py`, `src/hscaffold/module/adoption/ticket/source/__init__.py`, `src/hscaffold/module/adoption/ticket/source/source.py`, `src/hscaffold/module/adoption/ticket/view/__init__.py`, `src/hscaffold/module/adoption/ticket/view/view.py`, `tests/command/adoption/sample_project.py`, `tests/command/adoption/test_adopt.py`, `tests/command/adoption/test_failure.py`, `tests/command/adoption/test_option.py`, `tests/command/adoption/test_ticket.py`, `tests/model/module/adoption/ticket/carried/test_carried.py`, `tests/model/module/adoption/ticket/live/test_live.py`, `tests/model/module/adoption/ticket/preview/test_preview.py`, `tests/model/module/adoption/ticket/report/test_report.py`, `tests/model/module/adoption/ticket/task/test_task.py`, `tests/model/module/adoption/ticket/test_enums.py`, `tests/module/adoption/flow/ticket/test_ticket.py`, `tests/module/adoption/ticket/carry/carry/helpers.py`, `tests/module/adoption/ticket/carry/carry/test_carry.py`, `tests/module/adoption/ticket/carry/carry/test_failure.py`, `tests/module/adoption/ticket/carry/carry/test_preview.py`, `tests/module/adoption/ticket/carry/carry/test_refusal.py`, `tests/module/adoption/ticket/carry/factory/test_factory.py`, `tests/module/adoption/ticket/carry/stand_in_board.py`, `tests/module/adoption/ticket/exception/test_carry_errors.py`, `tests/module/adoption/ticket/journal/test_journal.py`, `tests/module/adoption/ticket/live/test_live.py`, `tests/module/adoption/ticket/lookup/stand_in_board.py`, `tests/module/adoption/ticket/lookup/stand_in_host.py`, `tests/module/adoption/ticket/lookup/test_lookup.py`, `tests/module/adoption/ticket/plan/test_plan.py`, `tests/module/adoption/ticket/source/test_source.py`, `tests/module/adoption/ticket/view/test_view.py`

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `docs/technical/configuration.md` | T9.76 |
| `docs/technical/parity.md` | T9.73 |
| `packaging/README.md` | free |
| `pyproject.toml` | free |
| `src/hscaffold/README.md` | free |
| `src/hscaffold/command/README.md` | T9.80 |
| `src/hscaffold/core/README.md` | free |
| `src/hscaffold/engine/README.md` | free |
| `src/hscaffold/extension/README.md` | free |
| `src/hscaffold/extension/adapter/README.md` | free |
| `src/hscaffold/extension/adapter/ai/README.md` | free |
| `src/hscaffold/extension/adapter/capture/README.md` | free |
| `src/hscaffold/extension/adapter/git/README.md` | free |
| `src/hscaffold/extension/adapter/pm/README.md` | free |
| `src/hscaffold/extension/pack/README.md` | free |
| `src/hscaffold/model/README.md` | free |
| `src/hscaffold/model/engine/orchestrator/README.md` | free |
| `src/hscaffold/model/module/setup/README.md` | free |
| `src/hscaffold/model/module/spec/README.md` | free |
| `src/hscaffold/module/README.md` | free |
| `src/hscaffold/module/spec/README.md` | free |
| `uv.lock` | free |

The other 16 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/core/instruction, src/hscaffold/extension/adapter/ai/claude/instruction, src/hscaffold/extension/adapter/ai/codex/instruction, src/hscaffold/extension/adapter/ai/cursor/instruction, src/hscaffold/extension/adapter/ai/gemini/instruction, src/hscaffold/model/module/adoption/instruction, src/hscaffold/model/module/lifecycle/approval/change, src/hscaffold/module/adoption/instruction, src/hscaffold/module/adoption/scan/tool, tests/core/instruction, tests/extension/adapter/ai/instruction, tests/model/module/adoption/instruction, tests/model/module/lifecycle/approval/change, tests/module/adoption/instruction, tests/module/adoption/scan/tool). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

| Folder | Python files | Open tickets adding files |
| --- | --- | --- |
| `tests/core/instruction/reader` | 5 of 5 | none |

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T9.38

Commits on `origin/develop`: `ee0affae9` T9.38: Team-owned files and name clashes at adoption.

- `hscaffold.command.hscaffold`: class `HscaffoldCommand`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `VERSION_HELP: ClassVar[str]`
  - `def __init__(self, version: Optional[PackageVersion]=None, probe: Optional[ModeProbe]=None, telemetry: Optional[Telemetry]=None, logger: Optional[Logger]=None) -> None`
  - `def application(self) -> typer.Typer`
  - `def main() -> None`
- `hscaffold.command.lifecycle.own`: class `OwnCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `ADD_HELP: ClassVar[str]`
  - `REMOVE_HELP: ClassVar[str]`
  - `PATH_HELP: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def register(self, app: typer.Typer) -> None`
  - `def add(self, ctx: typer.Context, path: Annotated[str, typer.Argument(help=OwnCommand.PATH_HELP)]) -> None`
  - `def remove(self, ctx: typer.Context, path: Annotated[str, typer.Argument(help=OwnCommand.PATH_HELP)]) -> None`
- `hscaffold.engine.managed.drift.folder.folder`: class `ToolFolder`
  - `UNMANAGED_DETAIL: ClassVar[str]`
  - `WAYS_OUT: ClassVar[str]`
  - `def __init__(self, root: Path, folders: Sequence[str], managed: Iterable[str], exceptions: Sequence[str], logger: Optional[Logger]=None) -> None`
  - `def fix(self, path: str) -> str`
  - `def unmanaged(self) -> List[str]`
  - `def report(self) -> DriftReport`
- `hscaffold.engine.managed.drift.owned.owned`: class `OwnedFileReview`
  - `RECORD_QUESTION: ClassVar[str]`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole]=None, scan: Optional[SafetyScan]=None, text_file: Optional[TextFile]=None, logger: Optional[Logger]=None) -> None`
  - `def changed(self, manifest: Manifest) -> List[Tuple[ManifestEntry, bytes]]`
  - `def findings(self, manifest: Manifest) -> List[SafetyScanFinding]`
  - `def record(self, manifest: Manifest, paths: Sequence[str]) -> Manifest`
  - `def review(self, manifest: Manifest) -> Manifest`
- `hscaffold.engine.managed.file.manifest.manifest`: class `ManifestFile`
  - `FOLDER_NAME: ClassVar[str]`
  - `FILE_NAME: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def location(self, scope_root: Path) -> Path`
  - `def read(self, scope_root: Path) -> Optional[Manifest]`
  - `def parse(self, path: Path) -> Manifest`
  - `def to_model(self, data: JsonValue) -> Manifest`
  - `def to_json(self, manifest: Manifest) -> str`
  - `def save(self, manifest: Manifest, path: Path) -> bool`
- `hscaffold.engine.managed.generation.generation`: class `Generation`
  - `ROOT: ClassVar[str]`
  - `def __init__(self, scope_root: Path, scope: AiToolScope, engine_version: str, scan: Optional[SafetyScan]=None, key_files: Optional[KeyManagedFile]=None, mcp_check: Optional[McpServerCheck]=None, logger: Optional[Logger]=None) -> None`
  - `def generate(self, files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`
- `hscaffold.engine.managed.override.override`: class `OverrideFolder`
  - `DEFAULT_FOLDER: ClassVar[str]`
  - `HEADER_TEXT: ClassVar[str]`
  - `THREE_WAY_TEXT: ClassVar[str]`
  - `JSON_SUFFIXES: ClassVar[FrozenSet[str]]`
  - `YAML_SUFFIXES: ClassVar[FrozenSet[str]]`
  - `TOML_SUFFIXES: ClassVar[FrozenSet[str]]`
  - `STYLES_SECTION: ClassVar[str]`
  - `TEAM_OWNED_CAUSE: ClassVar[str]`
  - `TEAM_OWNED_ACTION: ClassVar[str]`
  - `NEUTRAL_FOLDERS: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, root: Path, folder: Optional[str]=None, comment_styles: Optional[Mapping[str, CommentStyle]]=None, app_config: Optional[AppConfigFile]=None, team_owned: Optional[Iterable[str]]=None, logger: Optional[Logger]=None) -> None`
  - `def target_format(self, path: str) -> OverrideFormat`
  - `def header(self, path: str) -> str`
  - `def three_way_header(self, path: str) -> str`
  - `def parse(self, path: str, text: str) -> Override`
  - `def merge_override(self, generated: str, override: Override) -> str`
  - `def is_neutral(self, target: str) -> bool`
  - `def targets(self) -> List[str]`
  - `def neutral_targets(self) -> List[str]`
  - `def read(self, target: str) -> Optional[Override]`
  - `def refused(self) -> List[str]`
  - `def orphans(self, generated: Iterable[str]) -> List[str]`
  - `def merge_all(self, rendered: Mapping[str, str]) -> OverrideReport`
- `hscaffold.model.engine.managed.manifest.entry.entry`: class `ManifestEntry(ManagedFile)`
  - `HASH_PATTERN: ClassVar[str]`
  - `TEAM_TOOL: ClassVar[str]`
  - `TEAM_TEMPLATE: ClassVar[str]`
  - `hash: str`
  - `owner: ManifestOwner`
  - `keys: Optional[List[ManagedKey]]`
  - `@property def is_team_owned(self) -> bool`
- `hscaffold.model.engine.managed.manifest.entry.enums`: class `ManifestOwner(StrEnum)`
- `hscaffold.model.engine.managed.manifest.entry.exception`: re-exports `SEInvalidManifestEntryException`, `SEManifestEntryInvalidHash`, `SEManifestEntryInvalidKeys`, `SEManifestEntryInvalidOwner`, `SEManifestEntryInvalidTeamEntry`
- `hscaffold.model.engine.managed.manifest.entry.exception.manifest_entry_exceptions`: class `SEInvalidManifestEntryException(SEInvalidManagedFileException)`; class `SEManifestEntryInvalidHash(SEInvalidManifestEntryException)`; class `SEManifestEntryInvalidKeys(SEInvalidManifestEntryException)`; class `SEManifestEntryInvalidOwner(SEInvalidManifestEntryException)`; class `SEManifestEntryInvalidTeamEntry(SEInvalidManifestEntryException)`
- `hscaffold.model.engine.managed.manifest.manifest`: class `Manifest(BaseModel)`
  - `SUPPORTED_VERSIONS: ClassVar[Tuple[int, ...]]`
  - `CURRENT_VERSION: ClassVar[int]`
  - `manifest_version: int`
  - `engine_version: str`
  - `scope: AiToolScope`
  - `root: str`
  - `files: List[ManifestEntry]`
  - `@property def engine_files(self) -> List[ManifestEntry]`
  - `@property def team_files(self) -> List[ManifestEntry]`
  - `def entry(self, path: str) -> Optional[ManifestEntry]`
  - `def is_managed(self, path: str) -> bool`
  - `def is_team_owned(self, path: str) -> bool`
- `hscaffold.model.module.adoption.report.exception`: re-exports `SEAdoptionReportHoldsSecret`, `SEAdoptionReportInvalidBackups`, `SEAdoptionReportInvalidClashes`, `SEAdoptionReportInvalidCounts`, `SEAdoptionReportInvalidDoctor`, `SEAdoptionReportInvalidFailure`, `SEAdoptionReportInvalidFinishedAt`, `SEAdoptionReportInvalidInstalled`, `SEAdoptionReportInvalidNotRead`, `SEAdoptionReportInvalidOutcome`, `SEAdoptionReportInvalidProjectRoot`, `SEAdoptionReportInvalidRules`, `SEAdoptionReportInvalidRunId`, `SEAdoptionReportInvalidScan`, `SEAdoptionReportInvalidStartedAt`, `SEAdoptionReportInvalidTeamOwned`, `SEAdoptionReportInvalidToolVersion`, `SEAdoptionReportInvalidUnenforced`, `SEInvalidAdoptionReportException`
- `hscaffold.model.module.adoption.report.exception.adoption_report_exceptions`: class `SEInvalidAdoptionReportException(SEInvalidModelException)`; class `SEAdoptionReportHoldsSecret(SEInvalidAdoptionReportException)`; class `SEAdoptionReportInvalidBackups(SEInvalidAdoptionReportException)`; class `SEAdoptionReportInvalidClashes(SEInvalidAdoptionReportException)`; class `SEAdoptionReportInvalidCounts(SEInvalidAdoptionReportException)`; class `SEAdoptionReportInvalidDoctor(SEInvalidAdoptionReportException)`; class `SEAdoptionReportInvalidFailure(SEInvalidAdoptionReportException)`; class `SEAdoptionReportInvalidFinishedAt(SEInvalidAdoptionReportException)`; class `SEAdoptionReportInvalidInstalled(SEInvalidAdoptionReportException)`; class `SEAdoptionReportInvalidNotRead(SEInvalidAdoptionReportException)`; class `SEAdoptionReportInvalidOutcome(SEInvalidAdoptionReportException)`; class `SEAdoptionReportInvalidProjectRoot(SEInvalidAdoptionReportException)`; class `SEAdoptionReportInvalidRules(SEInvalidAdoptionReportException)`; class `SEAdoptionReportInvalidRunId(SEInvalidAdoptionReportException)`; class `SEAdoptionReportInvalidScan(SEInvalidAdoptionReportException)`; class `SEAdoptionReportInvalidStartedAt(SEInvalidAdoptionReportException)`; class `SEAdoptionReportInvalidTeamOwned(SEInvalidAdoptionReportException)`; class `SEAdoptionReportInvalidToolVersion(SEInvalidAdoptionReportException)`; class `SEAdoptionReportInvalidUnenforced(SEInvalidAdoptionReportException)`
- `hscaffold.model.module.adoption.report.report`: class `AdoptionReport(BaseModel)`
  - `RUN_ID_PATTERN: ClassVar[str]`
  - `run_id: str`
  - `started_at: datetime`
  - `finished_at: datetime`
  - `project_root: str`
  - `tool_version: str`
  - `outcome: ReportOutcome`
  - `scan: ReportScan`
  - `rules: List[ExtractedRule]`
  - `counts: ReportCount`
  - `unenforced: List[str]`
  - `not_read: List[ScanGap]`
  - `backups: List[ReportBackup]`
  - `installed: List[str]`
  - `doctor: Optional[ReportDoctor]`
  - `failure: Optional[str]`
  - `clashes: List[NameClash]`
  - `team_owned: List[str]`
  - `@property def is_empty(self) -> bool`
- `hscaffold.model.module.lifecycle.change.enums`: class `ChangeKind(StrEnum)`
- `hscaffold.model.module.lifecycle.own.clash.clash`: class `NameClash(BaseModel)`
  - `PATH_PATTERN: ClassVar[str]`
  - `path: str`
  - `renamed_to: str`
  - `choice: ClashChoice`
  - `hidden_command: Optional[str]`
- `hscaffold.model.module.lifecycle.own.clash.enums`: class `ClashChoice(StrEnum)`
- `hscaffold.model.module.lifecycle.own.clash.exception`: re-exports `SEInvalidNameClashException`, `SENameClashInvalidChoice`, `SENameClashInvalidHiddenCommand`, `SENameClashInvalidPath`, `SENameClashInvalidRenamedTo`, `SENameClashSamePath`
- `hscaffold.model.module.lifecycle.own.clash.exception.name_clash_exceptions`: class `SEInvalidNameClashException(SEInvalidModelException)`; class `SENameClashInvalidChoice(SEInvalidNameClashException)`; class `SENameClashInvalidHiddenCommand(SEInvalidNameClashException)`; class `SENameClashInvalidPath(SEInvalidNameClashException)`; class `SENameClashInvalidRenamedTo(SEInvalidNameClashException)`; class `SENameClashSamePath(SEInvalidNameClashException)`
- `hscaffold.model.module.lifecycle.preview.preview`: class `ChangePreview(BaseModel)`
  - `scope: AiToolScope`
  - `manifest: str`
  - `engine_from: Optional[str]`
  - `engine_to: Optional[str]`
  - `changes: List[FileChange]`
  - `overrides_kept: int`
  - `@property def pending(self) -> List[FileChange]`
  - `@property def drifted(self) -> List[FileChange]`
  - `@property def kept(self) -> List[FileChange]`
  - `@property def orphans(self) -> List[FileChange]`
  - `@property def unchanged_count(self) -> int`
  - `@property def is_up_to_date(self) -> bool`
- `hscaffold.module.adoption.install.install`: class `AdoptionInstall`
  - `COMMAND: ClassVar[str]`
  - `QUESTION: ClassVar[str]`
  - `AGENT_VARIABLE: ClassVar[str]`
  - `NEW_REASON: ClassVar[str]`
  - `REPLACED_REASON: ClassVar[str]`
  - `RULE_TOOL: ClassVar[str]`
  - `CLASH_REASON: ClassVar[str]`
  - `RETIRE_LINE: ClassVar[str]`
  - `def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, options: AdoptOptions, engine_version: str, home: Optional[Path]=None, doctor: Optional[Doctor]=None, clock: Optional[Callable[[], datetime]]=None, logger: Optional[Logger]=None) -> None`
  - `def run_id(self, moment: datetime) -> str`
- … 193 more line(s) left out: read the files above.

## 📥 Importers of the public names of the ticket's areas

A task that renames, moves, removes or changes the signature of one of these names lists it in `changes`, and every file below it has an owner task: `check_plan.py` refuses the plan otherwise (TKT-3, TKT-4).

- `hscaffold.core.instruction.reader.InstructionReader` (`src/hscaffold/core/instruction/reader.py`): `src/hscaffold/extension/adapter/ai/claude/claude.py`, `src/hscaffold/extension/adapter/ai/claude/instruction/reader.py`, `src/hscaffold/extension/adapter/ai/codex/codex.py`, `src/hscaffold/extension/adapter/ai/codex/instruction/reader.py`, `src/hscaffold/extension/adapter/ai/cursor/cursor.py`, `src/hscaffold/extension/adapter/ai/cursor/instruction/reader.py`, `src/hscaffold/extension/adapter/ai/gemini/gemini.py`, `src/hscaffold/extension/adapter/ai/gemini/instruction/reader.py`, `src/hscaffold/extension/adapter/ai/tool.py`, `src/hscaffold/module/adoption/instruction/document/document.py` and 2 more
- `hscaffold.extension.adapter.ai.claude.instruction.reader.ClaudeCodeInstructionReader` (`src/hscaffold/extension/adapter/ai/claude/instruction/reader.py`): `src/hscaffold/extension/adapter/ai/claude/claude.py`, `tests/extension/adapter/ai/claude/instruction/test_reader.py`
- `hscaffold.extension.adapter.ai.codex.instruction.reader.CodexInstructionReader` (`src/hscaffold/extension/adapter/ai/codex/instruction/reader.py`): `src/hscaffold/extension/adapter/ai/codex/codex.py`, `tests/extension/adapter/ai/codex/instruction/test_reader.py`
- `hscaffold.extension.adapter.ai.cursor.instruction.reader.CursorInstructionReader` (`src/hscaffold/extension/adapter/ai/cursor/instruction/reader.py`): `src/hscaffold/extension/adapter/ai/cursor/cursor.py`, `tests/extension/adapter/ai/cursor/instruction/test_reader.py`
- `hscaffold.extension.adapter.ai.gemini.instruction.reader.GeminiInstructionReader` (`src/hscaffold/extension/adapter/ai/gemini/instruction/reader.py`): `src/hscaffold/extension/adapter/ai/gemini/gemini.py`, `tests/extension/adapter/ai/gemini/instruction/test_reader.py`
- `hscaffold.model.module.adoption.instruction.extraction.exception.instruction_extraction_exceptions.SEInstructionExtractionInvalidContext` (`src/hscaffold/model/module/adoption/instruction/extraction/exception/instruction_extraction_exceptions.py`): `src/hscaffold/model/module/adoption/instruction/extraction/exception/__init__.py`, `src/hscaffold/model/module/adoption/instruction/extraction/extraction.py`, `tests/model/module/adoption/instruction/extraction/test_extraction.py`
- `hscaffold.model.module.adoption.instruction.extraction.exception.instruction_extraction_exceptions.SEInstructionExtractionInvalidFilesRead` (`src/hscaffold/model/module/adoption/instruction/extraction/exception/instruction_extraction_exceptions.py`): `src/hscaffold/model/module/adoption/instruction/extraction/exception/__init__.py`, `src/hscaffold/model/module/adoption/instruction/extraction/extraction.py`, `tests/model/module/adoption/instruction/extraction/test_extraction.py`
- `hscaffold.model.module.adoption.instruction.extraction.exception.instruction_extraction_exceptions.SEInstructionExtractionInvalidGaps` (`src/hscaffold/model/module/adoption/instruction/extraction/exception/instruction_extraction_exceptions.py`): `src/hscaffold/model/module/adoption/instruction/extraction/exception/__init__.py`, `src/hscaffold/model/module/adoption/instruction/extraction/extraction.py`, `tests/model/module/adoption/instruction/extraction/test_extraction.py`
- `hscaffold.model.module.adoption.instruction.extraction.exception.instruction_extraction_exceptions.SEInstructionExtractionInvalidRules` (`src/hscaffold/model/module/adoption/instruction/extraction/exception/instruction_extraction_exceptions.py`): `src/hscaffold/model/module/adoption/instruction/extraction/exception/__init__.py`, `src/hscaffold/model/module/adoption/instruction/extraction/extraction.py`, `tests/model/module/adoption/instruction/extraction/test_extraction.py`
- `hscaffold.model.module.adoption.instruction.extraction.exception.instruction_extraction_exceptions.SEInvalidInstructionExtractionException` (`src/hscaffold/model/module/adoption/instruction/extraction/exception/instruction_extraction_exceptions.py`): `src/hscaffold/model/module/adoption/instruction/extraction/exception/__init__.py`, `tests/model/module/adoption/instruction/extraction/test_extraction.py`
- `hscaffold.model.module.adoption.instruction.extraction.extraction.InstructionExtraction` (`src/hscaffold/model/module/adoption/instruction/extraction/extraction.py`): `src/hscaffold/module/adoption/instruction/extraction/extraction.py`, `src/hscaffold/module/adoption/instruction/step/step.py`, `src/hscaffold/module/adoption/instruction/view/view.py`, `tests/model/module/adoption/instruction/extraction/test_extraction.py`, `tests/module/adoption/instruction/extraction/test_extraction.py`, `tests/module/adoption/instruction/view/test_view.py`
- `hscaffold.model.module.adoption.instruction.gap.enums.InstructionGapReason` (`src/hscaffold/model/module/adoption/instruction/gap/enums.py`): `src/hscaffold/model/module/adoption/instruction/gap/gap.py`, `src/hscaffold/module/adoption/instruction/document/document.py`, `src/hscaffold/module/adoption/instruction/extraction/extraction.py`, `src/hscaffold/module/adoption/instruction/file/file.py`, `src/hscaffold/module/adoption/instruction/view/view.py`, `tests/model/module/adoption/instruction/extraction/test_extraction.py`, `tests/model/module/adoption/instruction/gap/test_enums.py`, `tests/model/module/adoption/instruction/gap/test_gap.py`, `tests/module/adoption/instruction/document/test_document.py`, `tests/module/adoption/instruction/extraction/test_extraction.py` and 3 more
- `hscaffold.model.module.adoption.instruction.gap.exception.instruction_gap_exceptions.SEInstructionGapInvalidLine` (`src/hscaffold/model/module/adoption/instruction/gap/exception/instruction_gap_exceptions.py`): `src/hscaffold/model/module/adoption/instruction/gap/exception/__init__.py`, `src/hscaffold/model/module/adoption/instruction/gap/gap.py`, `tests/model/module/adoption/instruction/gap/test_gap.py`
- `hscaffold.model.module.adoption.instruction.gap.exception.instruction_gap_exceptions.SEInstructionGapInvalidPath` (`src/hscaffold/model/module/adoption/instruction/gap/exception/instruction_gap_exceptions.py`): `src/hscaffold/model/module/adoption/instruction/gap/exception/__init__.py`, `src/hscaffold/model/module/adoption/instruction/gap/gap.py`, `tests/model/module/adoption/instruction/gap/test_gap.py`
- `hscaffold.model.module.adoption.instruction.gap.exception.instruction_gap_exceptions.SEInstructionGapInvalidReadBy` (`src/hscaffold/model/module/adoption/instruction/gap/exception/instruction_gap_exceptions.py`): `src/hscaffold/model/module/adoption/instruction/gap/exception/__init__.py`, `src/hscaffold/model/module/adoption/instruction/gap/gap.py`, `tests/model/module/adoption/instruction/gap/test_gap.py`
- `hscaffold.model.module.adoption.instruction.gap.exception.instruction_gap_exceptions.SEInstructionGapInvalidReason` (`src/hscaffold/model/module/adoption/instruction/gap/exception/instruction_gap_exceptions.py`): `src/hscaffold/model/module/adoption/instruction/gap/exception/__init__.py`, `src/hscaffold/model/module/adoption/instruction/gap/gap.py`, `tests/model/module/adoption/instruction/gap/test_gap.py`
- `hscaffold.model.module.adoption.instruction.gap.exception.instruction_gap_exceptions.SEInstructionGapInvalidSizeBytes` (`src/hscaffold/model/module/adoption/instruction/gap/exception/instruction_gap_exceptions.py`): `src/hscaffold/model/module/adoption/instruction/gap/exception/__init__.py`, `src/hscaffold/model/module/adoption/instruction/gap/gap.py`, `tests/model/module/adoption/instruction/gap/test_gap.py`
- `hscaffold.model.module.adoption.instruction.gap.exception.instruction_gap_exceptions.SEInstructionGapInvalidTarget` (`src/hscaffold/model/module/adoption/instruction/gap/exception/instruction_gap_exceptions.py`): `src/hscaffold/model/module/adoption/instruction/gap/exception/__init__.py`, `src/hscaffold/model/module/adoption/instruction/gap/gap.py`, `tests/model/module/adoption/instruction/gap/test_gap.py`
- `hscaffold.model.module.adoption.instruction.gap.exception.instruction_gap_exceptions.SEInvalidInstructionGapException` (`src/hscaffold/model/module/adoption/instruction/gap/exception/instruction_gap_exceptions.py`): `src/hscaffold/model/module/adoption/instruction/gap/exception/__init__.py`, `tests/model/module/adoption/instruction/gap/test_gap.py`
- `hscaffold.model.module.adoption.instruction.gap.gap.InstructionGap` (`src/hscaffold/model/module/adoption/instruction/gap/gap.py`): `src/hscaffold/model/module/adoption/instruction/extraction/extraction.py`, `src/hscaffold/module/adoption/instruction/document/document.py`, `src/hscaffold/module/adoption/instruction/extraction/extraction.py`, `src/hscaffold/module/adoption/instruction/file/file.py`, `src/hscaffold/module/adoption/instruction/view/view.py`, `tests/model/module/adoption/instruction/extraction/test_extraction.py`, `tests/model/module/adoption/instruction/gap/test_gap.py`, `tests/module/adoption/instruction/file/test_file.py`, `tests/module/adoption/instruction/view/test_view.py`
- `hscaffold.model.module.lifecycle.approval.change.change.RequiredChange` (`src/hscaffold/model/module/lifecycle/approval/change/change.py`): `src/hscaffold/model/module/lifecycle/approval/change/set/set.py`, `src/hscaffold/module/lifecycle/approval/change/change.py`, `tests/model/module/lifecycle/approval/change/set/test_set.py`, `tests/model/module/lifecycle/approval/change/test_change.py`, `tests/module/lifecycle/approval/change/helpers.py`
- `hscaffold.model.module.lifecycle.approval.change.enums.ChangeCaller` (`src/hscaffold/model/module/lifecycle/approval/change/enums.py`): `src/hscaffold/model/module/lifecycle/approval/change/change.py`, `tests/model/module/lifecycle/approval/change/set/test_set.py`, `tests/model/module/lifecycle/approval/change/test_change.py`, `tests/model/module/lifecycle/approval/change/test_enums.py`, `tests/module/lifecycle/approval/change/helpers.py`
- `hscaffold.model.module.lifecycle.approval.change.exception.required_change_exceptions.SEInvalidRequiredChangeException` (`src/hscaffold/model/module/lifecycle/approval/change/exception/required_change_exceptions.py`): `src/hscaffold/model/module/lifecycle/approval/change/exception/__init__.py`, `tests/model/module/lifecycle/approval/change/test_change.py`
- `hscaffold.model.module.lifecycle.approval.change.exception.required_change_exceptions.SERequiredChangeInvalidCaller` (`src/hscaffold/model/module/lifecycle/approval/change/exception/required_change_exceptions.py`): `src/hscaffold/model/module/lifecycle/approval/change/change.py`, `src/hscaffold/model/module/lifecycle/approval/change/exception/__init__.py`, `tests/model/module/lifecycle/approval/change/test_change.py`
- `hscaffold.model.module.lifecycle.approval.change.exception.required_change_exceptions.SERequiredChangeInvalidCallerKind` (`src/hscaffold/model/module/lifecycle/approval/change/exception/required_change_exceptions.py`): `src/hscaffold/model/module/lifecycle/approval/change/change.py`, `src/hscaffold/model/module/lifecycle/approval/change/exception/__init__.py`, `tests/model/module/lifecycle/approval/change/test_change.py`
- `hscaffold.model.module.lifecycle.approval.change.exception.required_change_exceptions.SERequiredChangeInvalidContent` (`src/hscaffold/model/module/lifecycle/approval/change/exception/required_change_exceptions.py`): `src/hscaffold/model/module/lifecycle/approval/change/change.py`, `src/hscaffold/model/module/lifecycle/approval/change/exception/__init__.py`, `tests/model/module/lifecycle/approval/change/test_change.py`
- `hscaffold.model.module.lifecycle.approval.change.exception.required_change_exceptions.SERequiredChangeInvalidFile` (`src/hscaffold/model/module/lifecycle/approval/change/exception/required_change_exceptions.py`): `src/hscaffold/model/module/lifecycle/approval/change/change.py`, `src/hscaffold/model/module/lifecycle/approval/change/exception/__init__.py`, `tests/model/module/lifecycle/approval/change/test_change.py`
- `hscaffold.model.module.lifecycle.approval.change.exception.required_change_exceptions.SERequiredChangeInvalidSummary` (`src/hscaffold/model/module/lifecycle/approval/change/exception/required_change_exceptions.py`): `src/hscaffold/model/module/lifecycle/approval/change/change.py`, `src/hscaffold/model/module/lifecycle/approval/change/exception/__init__.py`, `tests/model/module/lifecycle/approval/change/test_change.py`
- `hscaffold.model.module.lifecycle.approval.change.exception.required_change_exceptions.SERequiredChangeOutsideHarness` (`src/hscaffold/model/module/lifecycle/approval/change/exception/required_change_exceptions.py`): `src/hscaffold/model/module/lifecycle/approval/change/change.py`, `src/hscaffold/model/module/lifecycle/approval/change/exception/__init__.py`, `tests/model/module/lifecycle/approval/change/test_change.py`
- `hscaffold.model.module.lifecycle.approval.change.set.exception.required_change_set_exceptions.SEInvalidRequiredChangeSetException` (`src/hscaffold/model/module/lifecycle/approval/change/set/exception/required_change_set_exceptions.py`): `src/hscaffold/model/module/lifecycle/approval/change/set/exception/__init__.py`, `tests/model/module/lifecycle/approval/change/set/test_set.py`
- `hscaffold.model.module.lifecycle.approval.change.set.exception.required_change_set_exceptions.SERequiredChangeSetDuplicatePath` (`src/hscaffold/model/module/lifecycle/approval/change/set/exception/required_change_set_exceptions.py`): `src/hscaffold/model/module/lifecycle/approval/change/set/exception/__init__.py`, `src/hscaffold/model/module/lifecycle/approval/change/set/set.py`, `tests/model/module/lifecycle/approval/change/set/test_set.py`
- `hscaffold.model.module.lifecycle.approval.change.set.exception.required_change_set_exceptions.SERequiredChangeSetInvalidChanges` (`src/hscaffold/model/module/lifecycle/approval/change/set/exception/required_change_set_exceptions.py`): `src/hscaffold/model/module/lifecycle/approval/change/set/exception/__init__.py`, `src/hscaffold/model/module/lifecycle/approval/change/set/set.py`, `tests/model/module/lifecycle/approval/change/set/test_set.py`
- `hscaffold.model.module.lifecycle.approval.change.set.set.RequiredChangeSet` (`src/hscaffold/model/module/lifecycle/approval/change/set/set.py`): `src/hscaffold/module/lifecycle/approval/change/change.py`, `tests/model/module/lifecycle/approval/change/set/test_set.py`, `tests/module/lifecycle/approval/change/helpers.py`
- `hscaffold.module.adoption.instruction.document.document.InstructionDocument` (`src/hscaffold/module/adoption/instruction/document/document.py`): `src/hscaffold/module/adoption/instruction/extraction/extraction.py`, `tests/module/adoption/instruction/document/test_document.py`
- `hscaffold.module.adoption.instruction.extraction.extraction.InstructionExtractor` (`src/hscaffold/module/adoption/instruction/extraction/extraction.py`): `src/hscaffold/module/adoption/instruction/step/step.py`, `tests/module/adoption/instruction/extraction/test_extraction.py`
- `hscaffold.module.adoption.instruction.file.file.InstructionFile` (`src/hscaffold/module/adoption/instruction/file/file.py`): `src/hscaffold/module/adoption/instruction/document/document.py`, `tests/module/adoption/instruction/file/test_file.py`
- `hscaffold.module.adoption.instruction.rule.rule.InstructionRules` (`src/hscaffold/module/adoption/instruction/rule/rule.py`): `src/hscaffold/module/adoption/instruction/extraction/extraction.py`, `tests/module/adoption/instruction/rule/test_rule.py`
- `hscaffold.module.adoption.instruction.secret.secret.SecretRemoval` (`src/hscaffold/module/adoption/instruction/secret/secret.py`): `src/hscaffold/module/adoption/instruction/document/document.py`, `src/hscaffold/module/adoption/instruction/rule/rule.py`, `tests/module/adoption/instruction/secret/test_secret.py`
- `hscaffold.module.adoption.instruction.step.step.InstructionStep` (`src/hscaffold/module/adoption/instruction/step/step.py`): `tests/module/adoption/instruction/step/test_step.py`
- `hscaffold.module.adoption.instruction.view.view.InstructionView` (`src/hscaffold/module/adoption/instruction/view/view.py`): `src/hscaffold/module/adoption/instruction/step/step.py`, `tests/module/adoption/instruction/view/test_view.py`
- `hscaffold.module.adoption.scan.tool.tool.ToolFinder` (`src/hscaffold/module/adoption/scan/tool/tool.py`): `src/hscaffold/module/adoption/scan/scan.py`, `tests/module/adoption/scan/test_scan.py`, `tests/module/adoption/scan/tool/test_tool.py`
- `tests.core.instruction.reader.stand_in_reader.StandInReader` (`tests/core/instruction/reader/stand_in_reader.py`): `tests/core/instruction/reader/test_enforcers.py`, `tests/core/instruction/reader/test_files.py`, `tests/core/instruction/reader/test_includes.py`, `tests/core/instruction/reader/test_split.py`
- `tests.module.adoption.instruction.document.stand_in_reader.StandInReader` (`tests/module/adoption/instruction/document/stand_in_reader.py`): `tests/module/adoption/instruction/document/test_document.py`
