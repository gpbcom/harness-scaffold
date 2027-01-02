# 🧭 Planner facts: T9.80

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `cbcde300a` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T9.72** (open): `docs/technical/parity.md`, `src/hscaffold/model/module/ticket/README.md`, `src/hscaffold/model/module/ticket/verdict/record/exception/__init__.py`, `src/hscaffold/model/module/ticket/verdict/record/exception/verdict_record_exceptions.py`, `src/hscaffold/model/module/ticket/verdict/record/record.py`, `src/hscaffold/model/module/ticket/verdict/reuse/__init__.py`, `src/hscaffold/model/module/ticket/verdict/reuse/exception/__init__.py`, `src/hscaffold/model/module/ticket/verdict/reuse/exception/verdict_reuse_exceptions.py`, `src/hscaffold/model/module/ticket/verdict/reuse/reuse.py`, `src/hscaffold/module/ticket/README.md`, `src/hscaffold/module/ticket/done/check/check.py`, `src/hscaffold/module/ticket/done/check/convention/__init__.py`, `src/hscaffold/module/ticket/done/check/convention/convention.py`, `src/hscaffold/module/ticket/finish/finish.py`, `src/hscaffold/module/ticket/push/pipeline/__init__.py`, `src/hscaffold/module/ticket/push/pipeline/pipeline.py`, `src/hscaffold/module/ticket/verdict/fingerprint/suite/__init__.py`, `src/hscaffold/module/ticket/verdict/fingerprint/suite/suite.py`, `src/hscaffold/module/ticket/verdict/record/record.py`, `tests/model/module/ticket/verdict/record/test_record.py`, `tests/model/module/ticket/verdict/reuse/test_reuse.py`, `tests/module/ticket/done/check/convention/test_convention.py`, `tests/module/ticket/done/check/push/helpers.py`, `tests/module/ticket/done/check/push/test_pipeline.py`, `tests/module/ticket/done/check/push/test_rerun.py`, `tests/module/ticket/done/check/push/test_reuse.py`, `tests/module/ticket/done/check/reuse/test_reuse.py`, `tests/module/ticket/finish/finish/check/test_reuse.py`, `tests/module/ticket/push/pipeline/test_pipeline.py`, `tests/module/ticket/verdict/fingerprint/suite/test_suite.py`, `tests/module/ticket/verdict/record/test_record.py`
- **T9.75** (open): `docs/technical/interfaces/language-pack.md`, `docs/technical/parity.md`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/templates/ticket/planner.md`, `src/hscaffold/engine/orchestrator/README.md`, `src/hscaffold/engine/orchestrator/fix/area/__init__.py`, `src/hscaffold/engine/orchestrator/fix/area/area.py`, `src/hscaffold/engine/orchestrator/fix/judge/judge.py`, `src/hscaffold/extension/pack/importer.py`, `src/hscaffold/extension/pack/python/README.md`, `src/hscaffold/extension/pack/python/importer/__init__.py`, `src/hscaffold/extension/pack/python/importer/importer.py`, `src/hscaffold/model/engine/orchestrator/fix/judgement/enums.py`, `src/hscaffold/model/engine/orchestrator/fix/judgement/judgement.py`, `src/hscaffold/model/engine/orchestrator/run/graph/task/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/graph/task/exception/plan_task_exceptions.py`, `src/hscaffold/model/engine/orchestrator/run/graph/task/task.py`, `src/hscaffold/model/extension/pack/importer/__init__.py`, `src/hscaffold/model/extension/pack/importer/exception/__init__.py`, `src/hscaffold/model/extension/pack/importer/exception/name_importers_exceptions.py`, `src/hscaffold/model/extension/pack/importer/importer.py`, `src/hscaffold/module/ticket/README.md`, `src/hscaffold/module/ticket/plan/fact/fact.py`, `src/hscaffold/module/ticket/plan/importer/__init__.py`, `src/hscaffold/module/ticket/plan/importer/exception/__init__.py`, `src/hscaffold/module/ticket/plan/importer/exception/plan_importer_errors.py`, `src/hscaffold/module/ticket/plan/importer/importer.py`, `src/hscaffold/module/ticket/plan/planning.py`, `src/hscaffold/module/ticket/plan/wait/__init__.py`, `src/hscaffold/module/ticket/plan/wait/wait.py`, `src/hscaffold/module/ticket/run/claim/claim.py`, `tests/engine/orchestrator/fix/area/test_area.py`, `tests/engine/orchestrator/fix/judge/test_area.py`, `tests/extension/pack/python/importer/test_importer.py`, `tests/model/engine/orchestrator/fix/judgement/test_enums.py`, `tests/model/engine/orchestrator/fix/judgement/test_judgement.py`, `tests/model/engine/orchestrator/run/graph/task/test_task.py`, `tests/model/extension/pack/importer/test_importer.py`, `tests/module/ticket/plan/fact/test_importer.py`, `tests/module/ticket/plan/importer/test_importer.py`, `tests/module/ticket/plan/planning/importer/test_importer.py`, `tests/module/ticket/plan/planning/wait/test_wait.py`, `tests/module/ticket/plan/wait/test_wait.py`, `tests/module/ticket/run/claim/test_area.py`

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `docs/technical/interfaces/language-pack.md` | T9.75 |
| `docs/technical/parity.md` | T9.72, T9.75 |
| `packaging/README.md` | free |
| `pyproject.toml` | free |
| `src/hscaffold/README.md` | free |
| `src/hscaffold/command/README.md` | free |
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

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/command/adoption, src/hscaffold/model/module/adoption/ticket, src/hscaffold/module/adoption/ticket, tests/command/adoption, tests/model/module/adoption/ticket, tests/module/adoption/ticket). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

| Folder | Python files | Open tickets adding files |
| --- | --- | --- |
| `tests/command/adoption` | 4 of 5 | none |

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T9.55

Commits on `origin/develop`: `626ed57a4` T9.55: Re-runs and plan checks.

- `hscaffold.engine.orchestrator.run.graph.exception`: re-exports `SEGraphAgentUnknown`, `SEGraphCycle`, `SEGraphDependencyUnknown`, `SEGraphEmpty`, `SEGraphError`, `SEGraphFileShared`, `SEGraphInterfaceMissing`, `SEGraphTaskDuplicated`, `SEGraphTestsMissing`
- `hscaffold.engine.orchestrator.run.graph.exception.graph_errors`: class `SEGraphError(SEError)`; class `SEGraphAgentUnknown(SEGraphError)`; class `SEGraphCycle(SEGraphError)`; class `SEGraphDependencyUnknown(SEGraphError)`; class `SEGraphEmpty(SEGraphError)`; class `SEGraphFileShared(SEGraphError)`; class `SEGraphInterfaceMissing(SEGraphError)`; class `SEGraphTaskDuplicated(SEGraphError)`; class `SEGraphTestsMissing(SEGraphError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `def __init__(self, cause: str, action: str, task_ids: Optional[List[str]]=None, field: Optional[str]=None) -> None`
- `hscaffold.engine.orchestrator.run.journal.journal`: class `JournalRecorder`
  - `FILE_NAME: ClassVar[str]`
  - `FOLDER_NAME: ClassVar[str]`
  - `TEMPORARY_PREFIX: ClassVar[str]`
  - `TEMPORARY_SUFFIX: ClassVar[str]`
  - `def __init__(self, git_dir: Path, ticket: str, clock: Optional[Callable[[], datetime]]=None, logger: Optional[Logger]=None) -> None`
  - `def location(self) -> Path`
  - `def exists(self) -> bool`
  - `def journal(self) -> Optional[RunJournal]`
  - `def parse(self, path: Path) -> RunJournal`
  - `def to_json(self, journal: RunJournal) -> str`
  - `def leftovers(self) -> List[Path]`
  - `def save(self, journal: RunJournal) -> Path`
  - `def begin(self, own_files: Sequence[str], tasks: Sequence[Dict[str, JsonValue]]) -> RunJournal`
  - `def adopt_plan(self, own_files: Sequence[str], tasks: Sequence[Dict[str, JsonValue]]) -> RunJournal`
  - `def events(self) -> List[JournalEvent]`
  - `def record_event(self, kind: JournalEventKind, by: str='engine', reason: Optional[str]=None, pid: Optional[int]=None) -> RunJournal`
  - `def task_started(self, task_id: str, tool: Optional[str]=None) -> RunJournal`
  - `def task_ended(self, task_id: str, state: JournalTaskState, handoff: Optional[str]=None, shaping: Optional[StepShaping]=None) -> RunJournal`
  - `def task_waiting(self, task_id: str, wait: Optional[CreditWait]) -> RunJournal`
  - `def task_integrated(self, task_id: str) -> RunJournal`
- `hscaffold.engine.orchestrator.run.journal.resume.resume`: class `JournalResumePlanner`
  - `ACTION: ClassVar[str]`
  - `IDS_ACTION: ClassVar[str]`
  - `PREFIX: ClassVar[str]`
  - `MATERIAL_FIELDS: ClassVar[Tuple[str, ...]]`
  - `CODE_KEY: ClassVar[str]`
  - `FENCE_PATTERN: ClassVar[str]`
  - `SPAN_PATTERN: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def canonical(self, value: JsonValue) -> str`
  - `def digest(self, value: JsonValue) -> str`
  - `def task_digests(self, tasks: Sequence[Dict[str, JsonValue]]) -> List[TaskDigest]`
  - `def plan_digest(self, tasks: Sequence[Dict[str, JsonValue]]) -> str`
  - `def changed_tasks(self, journal: RunJournal, tasks: Sequence[Dict[str, JsonValue]]) -> List[str]`
  - `def check_plan(self, journal: RunJournal, tasks: Sequence[Dict[str, JsonValue]]) -> None`
  - `def quoted_code(self, brief: str) -> List[str]`
  - `def definition(self, task: Dict[str, JsonValue]) -> str`
  - `def changed_definitions(self, journal: RunJournal, tasks: Sequence[Dict[str, JsonValue]]) -> List[str]`
  - `def undefined_ids(self, journal: RunJournal) -> List[str]`
  - `def remaining_waves(self, journal: RunJournal, waves: Sequence[Sequence[str]]) -> List[List[str]]`
  - `def first_wave_with_work(self, journal: RunJournal, waves: Sequence[Sequence[str]]) -> Optional[int]`
  - `def pending_handoffs(self, journal: RunJournal) -> List[JournalTask]`
- `hscaffold.model.engine.orchestrator.run.journal.task.exception`: re-exports `SEInvalidJournalTaskException`, `SEJournalTaskEndedBeforeStarted`, `SEJournalTaskInvalidCreditWait`, `SEJournalTaskInvalidDefinition`, `SEJournalTaskInvalidDigest`, `SEJournalTaskInvalidEnded`, `SEJournalTaskInvalidHandoff`, `SEJournalTaskInvalidId`, `SEJournalTaskInvalidShaping`, `SEJournalTaskInvalidStarted`, `SEJournalTaskInvalidState`, `SEJournalTaskInvalidTool`, `SEJournalTaskMissingHandoff`, `SEJournalTaskMissingStarted`
- `hscaffold.model.engine.orchestrator.run.journal.task.exception.journal_task_exceptions`: class `SEInvalidJournalTaskException(SEInvalidModelException)`; class `SEJournalTaskEndedBeforeStarted(SEInvalidJournalTaskException)`; class `SEJournalTaskInvalidCreditWait(SEInvalidJournalTaskException)`; class `SEJournalTaskInvalidDefinition(SEInvalidJournalTaskException)`; class `SEJournalTaskInvalidDigest(SEInvalidJournalTaskException)`; class `SEJournalTaskInvalidEnded(SEInvalidJournalTaskException)`; class `SEJournalTaskInvalidHandoff(SEInvalidJournalTaskException)`; class `SEJournalTaskInvalidId(SEInvalidJournalTaskException)`; class `SEJournalTaskInvalidShaping(SEInvalidJournalTaskException)`; class `SEJournalTaskInvalidStarted(SEInvalidJournalTaskException)`; class `SEJournalTaskInvalidState(SEInvalidJournalTaskException)`; class `SEJournalTaskInvalidTool(SEInvalidJournalTaskException)`; class `SEJournalTaskMissingHandoff(SEInvalidJournalTaskException)`; class `SEJournalTaskMissingStarted(SEInvalidJournalTaskException)`
- `hscaffold.model.engine.orchestrator.run.journal.task.task`: class `JournalTask(BaseModel)`
  - `DIGEST_PREFIX: ClassVar[str]`
  - `DIGEST_HEX_LENGTH: ClassVar[int]`
  - `TOOL_PATTERN: ClassVar[str]`
  - `id: str`
  - `digest: str`
  - `state: JournalTaskState`
  - `started: Optional[datetime]`
  - `ended: Optional[datetime]`
  - `handoff: Optional[str]`
  - `tool: Optional[str]`
  - `definition: Optional[str]`
  - `shaping: Optional[StepShaping]`
  - `credit_wait: Optional[CreditWait]`
- `hscaffold.module.ticket.opening.check.check`: class `TicketCheck`
  - `SECTIONS: ClassVar[Tuple[str, ...]]`
  - `FRONT_ENDS: ClassVar[Tuple[str, ...]]`
  - `SCREENS: ClassVar[str]`
  - `ROADMAP_FOLDER: ClassVar[str]`
  - `LINK: ClassVar[Pattern[str]]`
  - `ITEM: ClassVar[Pattern[str]]`
  - `NUMBER: ClassVar[Pattern[str]]`
  - `TEMPLATES_FOLDER: ClassVar[str]`
  - `NON_FUNCTIONAL_FOLDER: ClassVar[str]`
  - `def __init__(self, specs: Path, text_file: Optional[TextFile]=None, front_ends: Optional[Sequence[str]]=None, logger: Optional[Logger]=None) -> None`
  - `def cited(self, text: str) -> List[str]`
  - `def page(self, item: str) -> Optional[Path]`
  - `def missing(self, items: List[str]) -> List[str]`
  - `def problems(self, text: str, folder: Path, specs: bool=True) -> List[str]`
- `hscaffold.module.ticket.plan.arrangement.arrangement`: class `PlanArrangement`
  - `AGENT_ROLES: ClassVar[Dict[str, AgentRole]]`
  - `MODULE_SUFFIXES: ClassVar[Tuple[str, ...]]`
  - `TEST_FOLDERS: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def module_files(self, task: PlanTask) -> List[str]`
  - `def unpinned(self, tasks: List[PlanTask]) -> List[str]`
  - `def waves(self, tasks: List[PlanTask]) -> List[List[PlanTask]]`
  - `def arrange(self, tasks: List[PlanTask]) -> Tuple[List[PlanTask], List[str]]`
- `hscaffold.module.ticket.run.document.document`: class `TicketDocumentGuard`
  - `DOCUMENTS: ClassVar[Tuple[str, ...]]`
  - `TICKETS_FOLDER: ClassVar[str]`
  - `def __init__(self, ticket_id: str, folder: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def documents(self) -> List[str]`
  - `def claimed(self, task: PlanTask, paths: Sequence[str]) -> List[str]`
  - `def check(self, task: PlanTask, paths: Sequence[str]) -> None`
- `hscaffold.module.ticket.run.exception`: re-exports `SETicketRunConflictUnresolved`, `SETicketRunDocumentClaimed`, `SETicketRunDoneFailed`, `SETicketRunError`, `SETicketRunPathMissing`, `SETicketRunPlanChangeNeeded`, `SETicketRunRebuildNeeded`, `SETicketRunTaskFailed`
- `hscaffold.module.ticket.run.exception.ticket_run_errors`: class `SETicketRunError(SETicketError)`; class `SETicketRunConflictUnresolved(SETicketRunError)`; class `SETicketRunDocumentClaimed(SETicketRunError)`; class `SETicketRunDoneFailed(SETicketRunError)`; class `SETicketRunPathMissing(SETicketRunError)`; class `SETicketRunPlanChangeNeeded(SETicketRunError)`; class `SETicketRunRebuildNeeded(SETicketRunError)`; class `SETicketRunTaskFailed(SETicketRunError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.module.ticket.run.gate.gate`: class `TicketRunGate(TicketFlow)`
  - `CODE_SPAN: ClassVar[Pattern[str]]`
  - `FILE_NAME: ClassVar[Pattern[str]]`
  - `NO_PATH: ClassVar[Pattern[str]]`
  - `LINK: ClassVar[Pattern[str]]`
  - `SCHEME: ClassVar[Pattern[str]]`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole]=None, adapter: Optional[AiToolAdapter]=None, logger: Optional[Logger]=None) -> None`
  - `def cited_paths(self, brief: str) -> List[str]`
  - `def missing_paths(self, ticket_id: str, tasks: List[PlanTask]) -> List[str]`
  - `async def ignored(self, paths: List[str]) -> List[str]`
  - `async def check(self, ticket_id: str) -> AiToolAdapter`
- `hscaffold.module.ticket.run.integration.integration`: class `TicketIntegration`
  - `APPENDED_EVENT: ClassVar[str]`
  - `CONFLICT_EVENT: ClassVar[str]`
  - `FORWARD_EVENT: ClassVar[str]`
  - `GIVEN_EVENT: ClassVar[str]`
  - `GRAPH_EVENT: ClassVar[str]`
  - `TESTS_AGENT: ClassVar[str]`
  - `CONFIG_FILE: ClassVar[str]`
  - `def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], recorder: JournalRecorder, progress: TicketProgressFile, adapter: AiToolAdapter, config: Optional[HarnessConfig]=None, journal: Optional[CallJournal]=None, throttle: Optional[MachineThrottle]=None, credit: Optional[CreditCheck]=None, logger: Optional[Logger]=None) -> None`
  - `def give(self, task_id: str, path: str) -> None`
  - `def take_forwarded(self) -> List[ForwardedChange]`
  - `async def integrate(self, task_ids: List[str]) -> List[HandoffRefusal]`
- `hscaffold.module.ticket.run.run`: class `TicketRun(AsyncRunnable)`
  - `RESUMED_EVENT: ClassVar[str]`
  - `WAVE_EVENT: ClassVar[str]`
  - `RERUN_CHANGED_EVENT: ClassVar[str]`
  - `RERUN_UNDEFINED_EVENT: ClassVar[str]`
  - `DONE_LINE: ClassVar[str]`
  - `START_LINE: ClassVar[str]`
  - `def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole]=None, adapter: Optional[AiToolAdapter]=None, load: Optional[TicketTestLoad]=None, limit: Optional[LimitGate]=None, routing: Optional[AgentRouting]=None, logger: Optional[Logger]=None) -> None`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`

### T9.60

Commits on `origin/develop`: `94acefbec` T9.60: Finish and the fix-up commit.

- `hscaffold.command.ticket.ticket`: class `TicketCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `OPEN_HELP: ClassVar[str]`
  - `PLAN_HELP: ClassVar[str]`
  - `APPROVE_HELP: ClassVar[str]`
  - `RUN_HELP: ClassVar[str]`
  - `FIXUP_HELP: ClassVar[str]`
  - `DIFF_HELP: ClassVar[str]`
  - `ID_HELP: ClassVar[str]`
  - `REFS_HELP: ClassVar[str]`
  - `TICKET_REFS_HELP: ClassVar[str]`
  - `WORKFLOW_HELP: ClassVar[str]`
  - `SUBJECT_HELP: ClassVar[str]`
  - `PATHS_HELP: ClassVar[str]`
  - `DRY_RUN_HELP: ClassVar[str]`
  - `FORCE_HELP: ClassVar[str]`
  - `NO_PILOTS_HELP: ClassVar[str]`
  - `REVIEW_HELP: ClassVar[str]`
  - `STATUS_HELP: ClassVar[str]`
  - `SETUP_HELP: ClassVar[str]`
  - `START_HELP: ClassVar[str]`
  - `END_HELP: ClassVar[str]`
  - `WATCH_HELP: ClassVar[str]`
  - `STOPPED_HELP: ClassVar[str]`
  - `RUN_OPTION_HELP: ClassVar[str]`
  - `REASON_HELP: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def register(self, app: typer.Typer) -> None`
  - `def open_ticket(self, ctx: typer.Context, ticket_id: Annotated[str, typer.Argument(metavar='ID', help=TicketCommand.ID_HELP)]) -> None`
  - `def plan_ticket(self, ctx: typer.Context, refs: Annotated[List[str], typer.Argument(metavar='REFS', help=TicketCommand.REFS_HELP)], workflow: Annotated[Optional[str], typer.Option('--workflow', help=TicketCommand.WORKFLOW_HELP)]=None) -> None`
  - `def approve_tickets(self, ctx: typer.Context, refs: Annotated[List[str], typer.Argument(metavar='REFS', help=TicketCommand.REFS_HELP)]) -> None`
  - `def run_ticket(self, ctx: typer.Context, refs: Annotated[List[str], typer.Argument(metavar='REFS', help=TicketCommand.REFS_HELP)], force: Annotated[bool, typer.Option('--force', help=TicketCommand.FORCE_HELP)]=False, no_pilots: Annotated[bool, typer.Option('--no-pilots', help=TicketCommand.NO_PILOTS_HELP)]=False) -> None`
  - `def fixup_ticket(self, ctx: typer.Context, ticket_id: Annotated[str, typer.Argument(metavar='ID', help=TicketCommand.ID_HELP)], paths: Annotated[List[str], typer.Argument(metavar='PATHS', help=TicketCommand.PATHS_HELP)], subject: Annotated[str, typer.Option('--subject', help=TicketCommand.SUBJECT_HELP)], dry_run: Annotated[bool, typer.Option('--dry-run', help=TicketCommand.DRY_RUN_HELP)]=False) -> None`
  - `def diff_ticket(self, ctx: typer.Context, ticket_id: Annotated[str, typer.Argument(metavar='ID', help=TicketCommand.ID_HELP)]) -> None`
  - `def review_ticket(self, ctx: typer.Context, ticket_id: Annotated[str, typer.Argument(metavar='ID', help=TicketCommand.ID_HELP)], start: Annotated[bool, typer.Option('--start', help=TicketCommand.START_HELP)]=False, end: Annotated[bool, typer.Option('--end', help=TicketCommand.END_HELP)]=False) -> None`
  - `def status_tickets(self, ctx: typer.Context, refs: Annotated[Optional[List[str]], typer.Argument(metavar='REFS', help=TicketCommand.TICKET_REFS_HELP)]=None, watch: Annotated[bool, typer.Option('--watch', help=TicketCommand.WATCH_HELP)]=False, stopped: Annotated[bool, typer.Option('--stopped', help=TicketCommand.STOPPED_HELP)]=False, run: Annotated[Optional[str], typer.Option('--run', help=TicketCommand.RUN_OPTION_HELP)]=None, reason: Annotated[Optional[str], typer.Option('--reason', help=TicketCommand.REASON_HELP)]=None) -> None`
  - `def setup_clone(self, ctx: typer.Context) -> None`
- `hscaffold.module.ticket.finish.exception`: re-exports `SETicketFinishBranchRefused`, `SETicketFinishCheckFailed`, `SETicketFinishConflict`, `SETicketFinishError`, `SETicketFinishNoChange`, `SETicketFinishPullRequestFailed`, `SETicketFinishPushFailed`, `SETicketFinishRegenerationFailed`
- `hscaffold.module.ticket.finish.exception.ticket_finish_errors`: class `SETicketFinishError(SETicketError)`; class `SETicketFinishBranchRefused(SETicketFinishError)`; class `SETicketFinishCheckFailed(SETicketFinishError)`; class `SETicketFinishConflict(SETicketFinishError)`; class `SETicketFinishNoChange(SETicketFinishError)`; class `SETicketFinishPullRequestFailed(SETicketFinishError)`; class `SETicketFinishPushFailed(SETicketFinishError)`; class `SETicketFinishRegenerationFailed(SETicketFinishError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.module.ticket.finish.finish`: class `TicketFinish(AsyncRunnable)`
  - `BRANCH: ClassVar[str]`
  - `MESSAGE: ClassVar[str]`
  - `TICKET_FILE: ClassVar[str]`
  - `COMMIT_EVENT: ClassVar[str]`
  - `PULL_REQUEST_EVENT: ClassVar[str]`
  - `NO_PULL_REQUEST_EVENT: ClassVar[str]`
  - `FOREIGN_LINE: ClassVar[str]`
  - `COMMIT_LINE: ClassVar[str]`
  - `PULL_REQUEST_LINE: ClassVar[str]`
  - `NO_PULL_REQUEST_LINE: ClassVar[str]`
  - `FINISH_LOCK: ClassVar[str]`
  - `LOCK_TIMEOUT_S: ClassVar[float]`
  - `def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole]=None, host: Optional[GitHostAdapter]=None, mergeable: Optional[MergeableFileSet]=None, git: Optional[GitProcess]=None, packs: Optional[PackSet]=None, logger: Optional[Logger]=None) -> None`
  - `def title(self) -> str`
  - `def message(self) -> str`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`
- `hscaffold.module.ticket.finish.fixup.checkout.checkout`: class `FixupCheckout`
  - `BRANCH: ClassVar[str]`
  - `REMOTE: ClassVar[str]`
  - `def __init__(self, root: Path, ticket_id: str, development_branch: str, host: GitHostAdapter, git: Optional[GitProcess]=None, logger: Optional[Logger]=None) -> None`
  - `def branch(self) -> str`
  - `async def locate(self) -> Path`
  - `async def verify(self, checkout: Path) -> Optional[PullRequest]`
  - `async def unmoved(self, checkout: Path) -> None`
- `hscaffold.module.ticket.finish.fixup.commit.commit`: class `FixupCommit`
  - `MESSAGE: ClassVar[str]`
  - `MERGE_MESSAGE: ClassVar[str]`
  - `FOLDER_SUFFIX: ClassVar[str]`
  - `REMOTE: ClassVar[str]`
  - `ENVIRONMENT: ClassVar[Dict[str, str]]`
  - `def __init__(self, root: Path, checkout: Path, ticket_id: str, branch: str, development_branch: str, mergeable: MergeableFileSet, git: Optional[GitProcess]=None, logger: Optional[Logger]=None) -> None`
  - `def message(self, subject: str) -> str`
  - `def folder(self) -> Path`
  - `async def changed(self, paths: Sequence[str]) -> List[str]`
  - `async def kept(self, subject: str) -> Optional[str]`
  - `async def pushed(self, subject: str) -> Optional[str]`
  - `async def conflicts(self) -> bool`
  - `async def merge_development(self) -> str`
  - `async def commit(self, paths: Sequence[str], subject: str) -> str`
  - `async def remove(self) -> None`
- `hscaffold.module.ticket.finish.fixup.exception`: re-exports `SETicketFixupCheckFailed`, `SETicketFixupConflict`, `SETicketFixupError`, `SETicketFixupNotFinished`, `SETicketFixupPathHeld`, `SETicketFixupPathUnchanged`, `SETicketFixupRefused`, `SETicketFixupRemoteMoved`, `SETicketFixupSubjectEmpty`
- `hscaffold.module.ticket.finish.fixup.exception.ticket_fixup_errors`: class `SETicketFixupError(SETicketFinishError)`; class `SETicketFixupCheckFailed(SETicketFixupError)`; class `SETicketFixupConflict(SETicketFixupError)`; class `SETicketFixupNotFinished(SETicketFixupError)`; class `SETicketFixupPathHeld(SETicketFixupError)`; class `SETicketFixupPathUnchanged(SETicketFixupError)`; class `SETicketFixupRefused(SETicketFixupError)`; class `SETicketFixupRemoteMoved(SETicketFixupError)`; class `SETicketFixupSubjectEmpty(SETicketFixupError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.module.ticket.finish.fixup.factory.factory`: class `TicketFixupFactory(RunnableFactory[TicketFixup])`
  - `def __init__(self, root: Path, ticket_id: str, subject: str, paths: Sequence[str], dry_run: bool=False, console: Optional[TerminalConsole]=None, host: Optional[GitHostAdapter]=None, logger: Optional[Logger]=None) -> None`
  - `def create(self) -> TicketFixup`
- `hscaffold.module.ticket.finish.fixup.fixup`: class `TicketFixup(AsyncRunnable)`
  - `EVENT: ClassVar[str]`
  - `PUSHED_LINE: ClassVar[str]`
  - `PULL_REQUEST_LINE: ClassVar[str]`
  - `NOTHING_LINE: ClassVar[str]`
  - `DRY_RUN_LINE: ClassVar[str]`
  - `def __init__(self, root: Path, ticket_id: str, subject: str, paths: Sequence[str], dry_run: bool=False, console: Optional[TerminalConsole]=None, host: Optional[GitHostAdapter]=None, mergeable: Optional[MergeableFileSet]=None, packs: Optional[PackSet]=None, git: Optional[GitProcess]=None, logger: Optional[Logger]=None) -> None`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`
- `hscaffold.module.ticket.push.diff.diff`: class `TicketDiff`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole]=None, git: Optional[GitProcess]=None, logger: Optional[Logger]=None) -> None`
  - `async def text(self, ticket_id: str) -> str`
  - `async def show(self, ticket_id: str) -> ExitCode`

## 📥 Importers of the public names of the ticket's areas

A task that renames, moves, removes or changes the signature of one of these names lists it in `changes`, and every file below it has an owner task: `check_plan.py` refuses the plan otherwise (TKT-3, TKT-4).

- `hscaffold.command.adoption.adopt.AdoptCommand` (`src/hscaffold/command/adoption/adopt.py`): `src/hscaffold/command/hscaffold.py`, `tests/command/adoption/test_adopt.py`, `tests/command/adoption/test_option.py`
- `tests.command.adoption.sample_project.SampleProject` (`tests/command/adoption/sample_project.py`): `tests/command/adoption/test_adopt.py`, `tests/command/adoption/test_failure.py`
