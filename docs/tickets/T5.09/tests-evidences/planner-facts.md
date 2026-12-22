# 🧭 Planner facts: T5.09

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `bdee17bb6` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T5.26** (open): `src/hscaffold/extension/adapter/ai/open/__init__.py`, `src/hscaffold/extension/adapter/ai/open/agent/README.md`, `src/hscaffold/extension/adapter/ai/open/agent/__init__.py`, `src/hscaffold/extension/adapter/ai/open/agent/agent.py`, `tests/extension/adapter/ai/open/agent/stand_in_tool.py`, `tests/extension/adapter/ai/open/agent/test_command.py`, `tests/extension/adapter/ai/open/agent/test_contract.py`, `tests/extension/adapter/ai/open/agent/test_provider.py`
- **T6.08** (open): `docs/technical/adapters/github.md`, `src/hscaffold/command/README.md`, `src/hscaffold/command/hscaffold.py`, `src/hscaffold/command/whoami.py`, `src/hscaffold/core/config/README.md`, `src/hscaffold/core/config/file.py`, `src/hscaffold/core/config/people/__init__.py`, `src/hscaffold/core/config/people/account/__init__.py`, `src/hscaffold/core/config/people/account/account.py`, `src/hscaffold/core/config/people/exception/__init__.py`, `src/hscaffold/core/config/people/exception/people_errors.py`, `src/hscaffold/core/config/people/line/__init__.py`, `src/hscaffold/core/config/people/line/line.py`, `src/hscaffold/core/config/people/settings/__init__.py`, `src/hscaffold/core/config/people/settings/exception/__init__.py`, `src/hscaffold/core/config/people/settings/exception/personal_settings_errors.py`, `src/hscaffold/core/config/people/settings/settings.py`, `src/hscaffold/extension/adapter/git/bitbucket/README.md`, `src/hscaffold/extension/adapter/git/bitbucket/bitbucket.py`, `src/hscaffold/extension/adapter/git/github/README.md`, `src/hscaffold/extension/adapter/git/github/github.py`, `src/hscaffold/extension/adapter/git/gitlab/README.md`, `src/hscaffold/extension/adapter/git/gitlab/gitlab.py`, `src/hscaffold/extension/adapter/git/host.py`, `src/hscaffold/extension/adapter/git/plain/README.md`, `src/hscaffold/extension/adapter/git/plain/account/__init__.py`, `src/hscaffold/extension/adapter/git/plain/account/account.py`, `src/hscaffold/extension/adapter/git/plain/plain.py`, `src/hscaffold/model/core/config/README.md`, `src/hscaffold/model/core/config/harness/config/config.py`, `src/hscaffold/model/core/config/personal/__init__.py`, `src/hscaffold/model/core/config/personal/exception/__init__.py`, `src/hscaffold/model/core/config/personal/exception/personal_settings_exceptions.py`, `src/hscaffold/model/core/config/personal/settings.py`, `src/hscaffold/model/core/config/personal/team/__init__.py`, `src/hscaffold/model/core/config/personal/team/exception/__init__.py`, `src/hscaffold/model/core/config/personal/team/exception/personal_team_exceptions.py`, `src/hscaffold/model/core/config/personal/team/team.py`, `src/hscaffold/model/core/config/team/__init__.py`, `src/hscaffold/model/core/config/team/approver/__init__.py`, `src/hscaffold/model/core/config/team/approver/approver.py`, `src/hscaffold/model/core/config/team/approver/exception/__init__.py`, `src/hscaffold/model/core/config/team/approver/exception/team_approvers_exceptions.py`, `src/hscaffold/model/core/config/team/config.py`, `src/hscaffold/model/core/config/team/exception/__init__.py`, `src/hscaffold/model/core/config/team/exception/team_config_exceptions.py`, `src/hscaffold/model/core/config/team/person/__init__.py`, `src/hscaffold/model/core/config/team/person/exception/__init__.py`, `src/hscaffold/model/core/config/team/person/exception/team_person_exceptions.py`, `src/hscaffold/model/core/config/team/person/person.py`, `src/hscaffold/model/core/config/team/role/__init__.py`, `src/hscaffold/model/core/config/team/role/exception/__init__.py`, `src/hscaffold/model/core/config/team/role/exception/team_role_exceptions.py`, `src/hscaffold/model/core/config/team/role/role.py`, `src/hscaffold/model/module/lifecycle/README.md`, `src/hscaffold/model/module/lifecycle/doctor/check/enums.py`, `src/hscaffold/module/lifecycle/README.md`, `src/hscaffold/module/lifecycle/doctor/doctor.py`, `src/hscaffold/module/lifecycle/doctor/team/__init__.py`, `src/hscaffold/module/lifecycle/doctor/team/team.py`, `src/hscaffold/module/lifecycle/exception/__init__.py`, `src/hscaffold/module/lifecycle/exception/lifecycle_errors.py`, `src/hscaffold/module/lifecycle/identity/__init__.py`, `src/hscaffold/module/lifecycle/identity/identity.py`, `src/hscaffold/module/lifecycle/whoami/__init__.py`, `src/hscaffold/module/lifecycle/whoami/whoami.py`, `tests/command/test_whoami.py`, `tests/core/config/people/account/test_account.py`, `tests/core/config/people/exception/test_people_errors.py`, `tests/core/config/people/line/test_line.py`, `tests/core/config/people/settings/exception/test_personal_settings_errors.py`, `tests/core/config/people/settings/test_settings.py`, `tests/core/config/people/test_load.py`, `tests/extension/adapter/git/account/cassette/bitbucket-actor.yaml`, `tests/extension/adapter/git/account/cassette/gitlab-actor.yaml`, `tests/extension/adapter/git/account/ci_host.py`, `tests/extension/adapter/git/account/conftest.py`, `tests/extension/adapter/git/account/test_actor.py`, `tests/extension/adapter/git/account/test_host.py`, `tests/extension/adapter/git/account/test_plain.py`, `tests/model/core/config/harness/config/test_config.py`, `tests/model/core/config/personal/team/test_team.py`, `tests/model/core/config/personal/test_settings.py`, `tests/model/core/config/team/approver/test_approver.py`, `tests/model/core/config/team/person/test_person.py`, `tests/model/core/config/team/role/test_role.py`, `tests/model/core/config/team/test_config.py`, `tests/model/module/lifecycle/doctor/check/test_enums.py`, `tests/module/lifecycle/doctor/team/conftest.py`, `tests/module/lifecycle/doctor/team/helpers.py`, `tests/module/lifecycle/doctor/team/people_host.py`, `tests/module/lifecycle/doctor/team/test_people.py`, `tests/module/lifecycle/doctor/team/test_section.py`, `tests/module/lifecycle/doctor/team/test_user.py`, `tests/module/lifecycle/doctor/team/user/test_record.py`, `tests/module/lifecycle/doctor/team/user/test_user.py`, `tests/module/lifecycle/exception/test_lifecycle_errors.py`, `tests/module/lifecycle/identity/team_host.py`, `tests/module/lifecycle/identity/test_identity.py`, `tests/module/lifecycle/whoami/conftest.py`, `tests/module/lifecycle/whoami/helpers.py`, `tests/module/lifecycle/whoami/test_question.py`, `tests/module/lifecycle/whoami/test_statement.py`

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `docs/technical/adapters/github.md` | T6.08 |
| `pyproject.toml` | free |
| `src/hscaffold/README.md` | free |
| `src/hscaffold/core/README.md` | free |
| `src/hscaffold/engine/README.md` | free |
| `src/hscaffold/extension/README.md` | free |
| `src/hscaffold/extension/adapter/README.md` | free |
| `src/hscaffold/extension/adapter/ai/README.md` | free |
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

The other 15 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/module/ticket/push/approval, src/hscaffold/module/ticket/review, tests/module/ticket/push/approval, tests/module/ticket/review). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

- None: every such folder holds fewer than 4 Python files.

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T3.01

Commits on `origin/develop`: `b2584ae0d` T3.01: Rule index, rule pages and enforcement registry.

- No Python or TypeScript source module: nothing to pin.

### T5.07

Commits on `origin/develop`: `f0b350782` T5.07: the stand-in worker removes a file before it rewrites it, as Windows refuses to rewrite a hidden one; `6b3b50798` T5.07: Run and integrate a ticket.

- `hscaffold.command.ticket.ticket`: class `TicketCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `OPEN_HELP: ClassVar[str]`
  - `PLAN_HELP: ClassVar[str]`
  - `APPROVE_HELP: ClassVar[str]`
  - `RUN_HELP: ClassVar[str]`
  - `ID_HELP: ClassVar[str]`
  - `REFS_HELP: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def register(self, app: typer.Typer) -> None`
  - `def open_ticket(self, ctx: typer.Context, ticket_id: Annotated[str, typer.Argument(metavar='ID', help=TicketCommand.ID_HELP)]) -> None`
  - `def plan_ticket(self, ctx: typer.Context, refs: Annotated[List[str], typer.Argument(metavar='REFS', help=TicketCommand.REFS_HELP)]) -> None`
  - `def approve_tickets(self, ctx: typer.Context, refs: Annotated[List[str], typer.Argument(metavar='REFS', help=TicketCommand.REFS_HELP)]) -> None`
  - `def run_ticket(self, ctx: typer.Context, refs: Annotated[List[str], typer.Argument(metavar='REFS', help=TicketCommand.REFS_HELP)]) -> None`
- `hscaffold.module.ticket.plan.approval.gate`: class `PlanApprovalGate(TicketFlow)`
  - `APPROVED_EVENT: ClassVar[str]`
  - `DIGEST_MARK: ClassVar[str]`
  - `VOID_EVENT: ClassVar[str]`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) -> None`
  - `def check(self, ticket_id: str) -> None`
- `hscaffold.module.ticket.plan.document.document`: class `TicketPlanFile`
  - `FILE_NAME: ClassVar[str]`
  - `PLAN_PREFIX: ClassVar[str]`
  - `AWAITING_ENTRY: ClassVar[str]`
  - `AWAITING_WORD: ClassVar[str]`
  - `APPROVED_ENTRY: ClassVar[str]`
  - `APPROVED_WORD: ClassVar[str]`
  - `TITLE_ENTRY: ClassVar[str]`
  - `WAVES_ENTRY: ClassVar[str]`
  - `GRAPH_ENTRY: ClassVar[str]`
  - `TASKS_ENTRY: ClassVar[str]`
  - `PUSH_PREFIX: ClassVar[str]`
  - `VIEW_START: ClassVar[str]`
  - `VIEW_END: ClassVar[str]`
  - `FINGERPRINT: ClassVar[str]`
  - `JSON_BLOCK: ClassVar[re.Pattern[str]]`
  - `FENCE_LINE: ClassVar[re.Pattern[str]]`
  - `BACKTICKS: ClassVar[re.Pattern[str]]`
  - `TILDES: ClassVar[re.Pattern[str]]`
  - `ZERO_WIDTH_SPACE: ClassVar[str]`
  - `COMMAND: ClassVar[str]`
  - `NARROW_COLS_MAX: ClassVar[int]`
  - `EMPTY: ClassVar[str]`
  - `STALE: ClassVar[str]`
  - `def __init__(self, folder: Path, arrangement: Optional[PlanArrangement]=None, text_file: Optional[TextFile]=None, console: Optional[TerminalConsole]=None, icons: Optional[DocumentIcons]=None, logger: Optional[Logger]=None) -> None`
  - `def awaiting_line(self) -> str`
  - `def approved_line(self) -> str`
  - `def exists(self) -> bool`
  - `def write(self, title: str, tasks: List[PlanTask]) -> None`
  - `def tasks(self) -> List[PlanTask]`
  - `def waves(self) -> List[List[PlanTask]]`
  - `def approved(self) -> bool`
  - `def push(self) -> str`
  - `def current(self) -> bool`
  - `def digest(self) -> str`
  - `def void(self) -> None`
  - `def approve(self) -> None`
  - `def render(self, waves: List[List[PlanTask]]) -> str`
  - `def show(self, title: str, location: str, held_by: List[str], assumptions: List[str]) -> None`
- `hscaffold.module.ticket.run.exception`: re-exports `SETicketRunConflictUnresolved`, `SETicketRunError`, `SETicketRunPathMissing`, `SETicketRunTaskFailed`
- `hscaffold.module.ticket.run.exception.ticket_run_errors`: class `SETicketRunError(SETicketError)`; class `SETicketRunConflictUnresolved(SETicketRunError)`; class `SETicketRunPathMissing(SETicketRunError)`; class `SETicketRunTaskFailed(SETicketRunError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.module.ticket.run.factory.factory`: class `TicketRunFactory(RunnableFactory[TicketRun])`
  - `def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole]=None, adapter: Optional[AiToolAdapter]=None, load: Optional[TicketTestLoad]=None, limit: Optional[LimitGate]=None, logger: Optional[Logger]=None) -> None`
  - `def create(self) -> TicketRun`
- `hscaffold.module.ticket.run.gate.gate`: class `TicketRunGate(TicketFlow)`
  - `LINK: ClassVar[Pattern[str]]`
  - `SCHEME: ClassVar[Pattern[str]]`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole]=None, adapter: Optional[AiToolAdapter]=None, logger: Optional[Logger]=None) -> None`
  - `def missing_paths(self, ticket_id: str, tasks: List[PlanTask]) -> List[str]`
  - `async def check(self, ticket_id: str) -> AiToolAdapter`
- `hscaffold.module.ticket.run.integration.integration`: class `TicketIntegration`
  - `TIMEOUT_S: ClassVar[int]`
  - `APPENDED_EVENT: ClassVar[str]`
  - `CONFLICT_EVENT: ClassVar[str]`
  - `def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], recorder: JournalRecorder, progress: TicketProgressFile, adapter: AiToolAdapter, logger: Optional[Logger]=None) -> None`
  - `async def integrate(self, task_ids: List[str]) -> Dict[str, List[str]]`
- `hscaffold.module.ticket.run.load.load`: class `TicketTestLoad`
  - `COMMANDS: ClassVar[Dict[str, Tuple[str, ...]]]`
  - `ARGUMENTS: ClassVar[Dict[str, Tuple[str, ...]]]`
  - `NO_TESTS_CODES: ClassVar[Dict[str, int]]`
  - `TAIL_LINES: ClassVar[int]`
  - `PYTHON_ERROR: ClassVar[Pattern[str]]`
  - `PYTHON_MODULE: ClassVar[Pattern[str]]`
  - `PYTHON_NAME: ClassVar[Pattern[str]]`
  - `TYPESCRIPT_ERROR: ClassVar[Pattern[str]]`
  - `TYPESCRIPT_MODULE: ClassVar[Pattern[str]]`
  - `TYPESCRIPT_MEMBER: ClassVar[Pattern[str]]`
  - `def __init__(self, config: HarnessConfig, packs: Optional[PackSet]=None, logger: Optional[Logger]=None) -> None`
  - `def problem(self, pack_id: str, output: str, files: List[str], interface: str) -> str`
  - `async def check(self, folder: Path, task: PlanTask) -> str`
- `hscaffold.module.ticket.run.prompt.prompt`: class `WorkerPrompt`
  - `TEMPLATE_OWNER: ClassVar[Tuple[str, ...]]`
  - `WORKER_FILE: ClassVar[str]`
  - `INTEGRATOR_FILE: ClassVar[str]`
  - `NONE: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def worker(self, ticket_id: str, task: PlanTask, instruction: str='') -> str`
  - `def integrator(self, ticket_id: str, task: PlanTask, patch: str, owners: Dict[str, str]) -> str`
- `hscaffold.module.ticket.run.run`: class `TicketRun(AsyncRunnable)`
  - `RESUMED_EVENT: ClassVar[str]`
  - `WAVE_EVENT: ClassVar[str]`
  - `DONE_LINE: ClassVar[str]`
  - `START_LINE: ClassVar[str]`
  - `def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole]=None, adapter: Optional[AiToolAdapter]=None, load: Optional[TicketTestLoad]=None, limit: Optional[LimitGate]=None, logger: Optional[Logger]=None) -> None`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`
- `hscaffold.module.ticket.run.wave.wave`: class `TicketWave`
  - `ATTEMPTS_MAX: ClassVar[int]`
  - `POLL_INTERVAL_S: ClassVar[float]`
  - `RETRY_EVENT: ClassVar[str]`
  - `FIX_EVENT: ClassVar[str]`
  - `REFUSED_INSTRUCTION: ClassVar[str]`
  - `FIXED_INSTRUCTION: ClassVar[str]`
  - `ACTION: ClassVar[str]`
  - `def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], adapter: AiToolAdapter, recorder: JournalRecorder, integration: TicketIntegration, progress: TicketProgressFile, load: TicketTestLoad, limit: LimitGate, logger: Optional[Logger]=None) -> None`
  - `async def complete(self, wave: List[PlanTask]) -> None`
- `hscaffold.module.ticket.run.worker.factory.factory`: class `TaskWorkerFactory(RunnableFactory[TaskWorker])`
  - `def __init__(self, root: Path, ticket_id: str, task: PlanTask, adapter: AiToolAdapter, load: TicketTestLoad, instruction: str='', logger: Optional[Logger]=None) -> None`
  - `def create(self) -> TaskWorker`
- `hscaffold.module.ticket.run.worker.worker`: class `TaskWorker(AsyncRunnable)`
  - `TIMEOUT_S: ClassVar[int]`
  - `TESTS_AGENT: ClassVar[str]`
  - `BLOCKED_KEY: ClassVar[str]`
  - `ASSUMPTIONS_KEY: ClassVar[str]`
  - `PROBLEM_KEY: ClassVar[str]`
  - `def __init__(self, root: Path, ticket_id: str, task: PlanTask, adapter: AiToolAdapter, load: TicketTestLoad, instruction: str='', logger: Optional[Logger]=None) -> None`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`

### T5.08

Commits on `origin/develop`: `b0df6ca12` T5.08: Done check from the language packs.

- `hscaffold.model.module.ticket.done.enums`: class `DoneStatus(StrEnum)`
- `hscaffold.model.module.ticket.done.failure.exception`: re-exports `SEDoneFailureInvalidFile`, `SEDoneFailureInvalidLine`, `SEDoneFailureInvalidMessage`, `SEDoneFailureLineWithoutFile`, `SEInvalidDoneFailureException`
- `hscaffold.model.module.ticket.done.failure.exception.done_failure_exceptions`: class `SEInvalidDoneFailureException(SEInvalidModelException)`; class `SEDoneFailureInvalidFile(SEInvalidDoneFailureException)`; class `SEDoneFailureInvalidLine(SEInvalidDoneFailureException)`; class `SEDoneFailureInvalidMessage(SEInvalidDoneFailureException)`; class `SEDoneFailureLineWithoutFile(SEInvalidDoneFailureException)`
- `hscaffold.model.module.ticket.done.failure.failure`: class `DoneFailure(BaseModel)`
  - `LINE_MIN: ClassVar[int]`
  - `file: Optional[str]`
  - `line: Optional[int]`
  - `message: str`
- `hscaffold.model.module.ticket.done.report.exception`: re-exports `SEDoneReportInvalidBase`, `SEDoneReportInvalidChanged`, `SEDoneReportInvalidTicket`, `SEDoneReportInvalidVerdicts`, `SEInvalidDoneReportException`
- `hscaffold.model.module.ticket.done.report.exception.done_report_exceptions`: class `SEInvalidDoneReportException(SEInvalidModelException)`; class `SEDoneReportInvalidBase(SEInvalidDoneReportException)`; class `SEDoneReportInvalidChanged(SEInvalidDoneReportException)`; class `SEDoneReportInvalidTicket(SEInvalidDoneReportException)`; class `SEDoneReportInvalidVerdicts(SEInvalidDoneReportException)`
- `hscaffold.model.module.ticket.done.report.report`: class `DoneReport(BaseModel)`
  - `ticket: str`
  - `base: Optional[str]`
  - `changed: List[str]`
  - `verdicts: List[DoneVerdict]`
  - `@property def passed(self) -> bool`
  - `@property def failed(self) -> List[DoneVerdict]`
- `hscaffold.model.module.ticket.done.step.exception`: re-exports `SEDoneStepInvalidCommand`, `SEDoneStepInvalidFolder`, `SEDoneStepInvalidPack`, `SEInvalidDoneStepException`
- `hscaffold.model.module.ticket.done.step.exception.done_step_exceptions`: class `SEInvalidDoneStepException(SEInvalidModelException)`; class `SEDoneStepInvalidCommand(SEInvalidDoneStepException)`; class `SEDoneStepInvalidFolder(SEInvalidDoneStepException)`; class `SEDoneStepInvalidPack(SEInvalidDoneStepException)`
- `hscaffold.model.module.ticket.done.step.step`: class `DoneStep(BaseModel)`
  - `pack: str`
  - `command: ToolchainCommand`
  - `folder: str`
  - `@property def name(self) -> str`
  - `@property def heavy(self) -> bool`
  - `def location(self, tree: Path) -> Path`
- `hscaffold.model.module.ticket.done.verdict.exception`: re-exports `SEDoneVerdictInvalidEvidence`, `SEDoneVerdictInvalidExitCode`, `SEDoneVerdictInvalidFailures`, `SEDoneVerdictInvalidName`, `SEDoneVerdictInvalidReason`, `SEDoneVerdictInvalidStatus`, `SEDoneVerdictReasonMissing`, `SEDoneVerdictStatusMismatch`, `SEInvalidDoneVerdictException`
- `hscaffold.model.module.ticket.done.verdict.exception.done_verdict_exceptions`: class `SEInvalidDoneVerdictException(SEInvalidModelException)`; class `SEDoneVerdictInvalidEvidence(SEInvalidDoneVerdictException)`; class `SEDoneVerdictInvalidExitCode(SEInvalidDoneVerdictException)`; class `SEDoneVerdictInvalidFailures(SEInvalidDoneVerdictException)`; class `SEDoneVerdictInvalidName(SEInvalidDoneVerdictException)`; class `SEDoneVerdictInvalidReason(SEInvalidDoneVerdictException)`; class `SEDoneVerdictInvalidStatus(SEInvalidDoneVerdictException)`; class `SEDoneVerdictReasonMissing(SEInvalidDoneVerdictException)`; class `SEDoneVerdictStatusMismatch(SEInvalidDoneVerdictException)`
- `hscaffold.model.module.ticket.done.verdict.verdict`: class `DoneVerdict(BaseModel)`
  - `name: str`
  - `status: DoneStatus`
  - `exit_code: Optional[int]`
  - `evidence: Optional[str]`
  - `reason: str`
  - `failures: List[DoneFailure]`
- `hscaffold.module.ticket.done.check.check`: class `DoneCheck(TicketFlow)`
  - `EVIDENCE_FOLDER: ClassVar[str]`
  - `MERGE_CHECK: ClassVar[str]`
  - `EVENT: ClassVar[str]`
  - `SLOT_FOLDER: ClassVar[str]`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole]=None, packs: Optional[PackSet]=None, logger: Optional[Logger]=None) -> None`
  - `def own_files(self, ticket_id: str) -> List[str]`
  - `def show(self, report: DoneReport) -> None`
  - `async def check(self, ticket_id: str, own_files: Optional[Sequence[str]]=None) -> DoneReport`
- `hscaffold.module.ticket.done.check.evidence.evidence`: class `EvidenceFile`
  - `SUFFIX: ClassVar[str]`
  - `SECRET_SUFFIXES: ClassVar[Tuple[str, ...]]`
  - `SECRET_LENGTH_MIN: ClassVar[int]`
  - `ANSI_PATTERN: ClassVar[str]`
  - `NAME_PATTERN: ClassVar[str]`
  - `NONE: ClassVar[str]`
  - `def __init__(self, folder: Path, mask: Optional[SecretMask]=None, logger: Optional[Logger]=None) -> None`
  - `def path(self, name: str) -> Path`
  - `def clean(self, text: str) -> str`
  - `def write(self, name: str, command: Sequence[str], exit_code: Optional[int], output: str) -> Path`
- `hscaffold.module.ticket.done.check.gate.factory.factory`: class `DoneGateFactory(RunnableFactory[DoneGate])`
  - `def __init__(self, steps: Sequence[DoneStep], tree: Path, evidence: EvidenceFile, slot: HeavySlot, timeout_s: int=1800, logger: Optional[Logger]=None) -> None`
  - `def create(self) -> DoneGate`
- `hscaffold.module.ticket.done.check.gate.gate`: class `DoneGate(AsyncRunnable)`
  - `TIMEOUT_S: ClassVar[int]`
  - `INSTALL: ClassVar[str]`
  - `def __init__(self, steps: Sequence[DoneStep], tree: Path, evidence: EvidenceFile, slot: HeavySlot, timeout_s: int=1800, logger: Optional[Logger]=None) -> None`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`
- `hscaffold.module.ticket.done.check.output.output`: class `ToolOutput`
  - `FAILURES_MAX: ClassVar[int]`
  - `NOTHING_PRINTED: ClassVar[str]`
  - `SKIPPED_FOLDERS: ClassVar[FrozenSet[str]]`
  - `ANSI: ClassVar[Pattern[str]]`
  - `RUFF_ARROW: ClassVar[Pattern[str]]`
  - `PARENTHESIS: ClassVar[Pattern[str]]`
  - `COLON: ClassVar[Pattern[str]]`
  - `ITEM: ClassVar[Pattern[str]]`
  - `FAILED: ClassVar[Pattern[str]]`
  - `FAIL: ClassVar[Pattern[str]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def failures(self, output: str, folder: Path, tree: Path) -> List[DoneFailure]`
- `hscaffold.module.ticket.done.check.selection.selection`: class `DoneSelection`
  - `CHECK_NAMES: ClassVar[Tuple[str, ...]]`
  - `INSTALL: ClassVar[str]`
  - `def __init__(self, packs: Optional[PackSet]=None, logger: Optional[Logger]=None) -> None`
  - `def select(self, config: HarnessConfig, changed: Sequence[str], tree: Path) -> Dict[str, List[DoneStep]]`
- `hscaffold.module.ticket.done.check.slot.slot`: class `HeavySlot`
  - `SLOTS_DEFAULT: ClassVar[int]`
  - `FILE_NAME: ClassVar[str]`
  - `def __init__(self, folder: Path, slots: int=2, poll_interval_s: float=2.0, logger: Optional[Logger]=None) -> None`
  - `@property def held(self) -> bool`
  - `def try_take(self) -> bool`
  - `def release(self) -> None`
  - `async def take(self) -> None`
- `hscaffold.module.ticket.done.check.tree.tree`: class `DoneTree`
  - `TASK: ClassVar[str]`
  - `REMOTE: ClassVar[str]`
  - `NULL_ID: ClassVar[str]`
  - `ACTION: ClassVar[str]`
  - `def __init__(self, checkout: Path, ticket: str, branch: str, logger: Optional[Logger]=None) -> None`
  - `@property def path(self) -> Path`
  - `async def build(self, own_files: Sequence[str]) -> None`
  - `async def remove(self) -> None`

### T5.30

Commits on `origin/develop`: `555b7c75a` T5.30: the icon test checks the document templates, and the mock-up brief for an AI tool keeps no icon; `e7d09dca0` T5.30: The icons of every generated document, from one list.

- `hscaffold.model.module.document.catalog.catalog`: class `DocumentIconCatalog(BaseModel)`
  - `icons: List[DocumentIcon]`
- `hscaffold.model.module.document.catalog.exception`: re-exports `SEDocumentIconCatalogDuplicateIcon`, `SEDocumentIconCatalogDuplicateName`, `SEDocumentIconCatalogInvalidIcons`, `SEInvalidDocumentIconCatalogException`
- `hscaffold.model.module.document.catalog.exception.document_icon_catalog_exceptions`: class `SEInvalidDocumentIconCatalogException(SEInvalidModelException)`; class `SEDocumentIconCatalogDuplicateIcon(SEInvalidDocumentIconCatalogException)`; class `SEDocumentIconCatalogDuplicateName(SEInvalidDocumentIconCatalogException)`; class `SEDocumentIconCatalogInvalidIcons(SEInvalidDocumentIconCatalogException)`
- `hscaffold.model.module.document.icon.enums`: class `DocumentIconGroup(StrEnum)`
- `hscaffold.model.module.document.icon.exception`: re-exports `SEDocumentIconInvalidGroup`, `SEDocumentIconInvalidIcon`, `SEDocumentIconInvalidName`, `SEDocumentIconInvalidWords`, `SEInvalidDocumentIconException`
- `hscaffold.model.module.document.icon.exception.document_icon_exceptions`: class `SEInvalidDocumentIconException(SEInvalidModelException)`; class `SEDocumentIconInvalidGroup(SEInvalidDocumentIconException)`; class `SEDocumentIconInvalidIcon(SEInvalidDocumentIconException)`; class `SEDocumentIconInvalidName(SEInvalidDocumentIconException)`; class `SEDocumentIconInvalidWords(SEInvalidDocumentIconException)`
- `hscaffold.model.module.document.icon.icon`: class `DocumentIcon(BaseModel)`
  - `NAME_PATTERN: ClassVar[str]`
  - `name: str`
  - `group: DocumentIconGroup`
  - `icon: str`
  - `words: List[str]`
- `hscaffold.module.document.exception`: re-exports `SEDocumentError`, `SEDocumentIconListInvalid`, `SEDocumentIconListUnreadable`, `SEDocumentIconUnknown`, `SEDocumentIconWordUnknown`
- `hscaffold.module.document.exception.document_errors`: class `SEDocumentError(SEError)`; class `SEDocumentIconListInvalid(SEDocumentError)`; class `SEDocumentIconListUnreadable(SEDocumentError)`; class `SEDocumentIconUnknown(SEDocumentError)`; class `SEDocumentIconWordUnknown(SEDocumentError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.module.document.heading.heading`: class `DocumentHeading`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def words(self, line: str) -> str`
  - `def same(self, left: str, right: str) -> bool`
- `hscaffold.module.document.icon.icon`: class `DocumentIcons`
  - `SECTION: ClassVar[str]`
  - `LIST_KEY: ClassVar[str]`
  - `ICON_PATTERN: ClassVar[Pattern[str]]`
  - `BADGE_PATTERN: ClassVar[Pattern[str]]`
  - `LEGEND_PLACEHOLDER: ClassVar[str]`
  - `def __init__(self, catalog: Optional[DocumentIconCatalog]=None, app_config: Optional[AppConfigFile]=None, logger: Optional[Logger]=None) -> None`
  - `def catalog(self) -> DocumentIconCatalog`
  - `def entry(self, name: str) -> DocumentIcon`
  - `def icon(self, name: str) -> str`
  - `def word(self, name: str) -> str`
  - `def badge(self, name: str, word: Optional[str]=None) -> str`
  - `def heading(self, level: int, name: str, text: str) -> str`
  - `def every_icon(self) -> List[str]`
  - `def fill(self, text: str) -> str`
- `hscaffold.module.document.legend.legend`: class `DocumentIconLegend`
  - `GROUP_TITLES: ClassVar[Dict[DocumentIconGroup, str]]`
  - `GROUP_ORDER: ClassVar[List[DocumentIconGroup]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def render(self, catalog: DocumentIconCatalog) -> str`
- `hscaffold.module.rule.index.page.page`: class `RulePageFile`
  - `PARTS: ClassVar[Tuple[str, ...]]`
  - `PART_ENTRIES: ClassVar[Tuple[str, ...]]`
  - `SUFFIX: ClassVar[str]`
  - `DEFINITION_SUFFIX: ClassVar[str]`
  - `def __init__(self, text: Optional[TextFile]=None, icons: Optional[DocumentIcons]=None, logger: Optional[Logger]=None) -> None`
  - `def page_path(self, folder: Path, rule_id: str) -> Path`
  - `def definition_path(self, pages_dir: Path, rule_id: str) -> Path`
  - `def render_page(self, page: RulePage) -> str`
  - `def render_definition(self, definition: RuleDefinition) -> str`
  - `def missing_parts(self, text: str) -> List[str]`
  - `def ids(self, folder: Path) -> List[str]`
  - `def add(self, path: Path, page: RulePage) -> bool`
  - `def read_definition(self, path: Path) -> Optional[RuleDefinition]`
- `hscaffold.module.spec.change.page.page`: class `SpecChangePage`
  - `WITHDRAWN: ClassVar[str]`
  - `LINE_END: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def body(self, document: SpecDocument) -> str`
  - `def digest(self, document: SpecDocument) -> str`
  - `def replaced(self, document: SpecDocument, item: SpecChangeItem) -> str`
  - `def withdrawn(self, document: SpecDocument) -> str`
  - `def relabelled(self, text: str, file_name: str, label: str) -> str`
- `hscaffold.module.spec.change.readme.readme`: class `SpecChangeReadme`
  - `WITHDRAWN: ClassVar[str]`
  - `LABEL: ClassVar[str]`
  - `ID_CELL: ClassVar[int]`
  - `TITLE_CELL: ClassVar[int]`
  - `STATUS_CELL: ClassVar[int]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def withdrawn(self, text: str, spec_id: str) -> str`
  - `def retitled(self, text: str, spec_id: str, title: str) -> str`
- `hscaffold.module.spec.check.structure.page.flowchart`: class `SpecFlowchartCheck(StructuralCheck)`
  - `NAME: ClassVar[SpecCheckName]`
  - `KINDS: ClassVar[Tuple[str, ...]]`
  - `FLOWCHART_OPENINGS: ClassVar[Tuple[str, ...]]`
  - `SEQUENCE_OPENING: ClassVar[str]`
  - `FLOWCHART_MESSAGE: ClassVar[str]`
  - `SEQUENCE_MESSAGE: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def check(self, tree: SpecTree) -> List[SpecFinding]`
- `hscaffold.module.spec.check.structure.page.navigation`: class `SpecNavigationCheck(StructuralCheck)`
  - `NAME: ClassVar[SpecCheckName]`
  - `SCHEME: ClassVar[str]`
  - `SELECTOR: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def check(self, tree: SpecTree) -> List[SpecFinding]`
- `hscaffold.module.spec.check.structure.page.section`: class `SpecSectionCheck(StructuralCheck)`
  - `NAME: ClassVar[SpecCheckName]`
  - `COMMENT: ClassVar[str]`
  - `HEADING: ClassVar[str]`
  - `FENCE: ClassVar[str]`
  - `PREFIX: ClassVar[str]`
  - `def __init__(self, templates: Dict[str, List[str]], alternatives: Optional[Dict[str, List[List[str]]]]=None, logger: Optional[Logger]=None) -> None`
  - `def check(self, tree: SpecTree) -> List[SpecFinding]`
- `hscaffold.module.spec.clarification.report.report`: class `ClarificationReport`
  - `ICON_ENTRY: ClassVar[str]`
  - `WIDTH_COLS_MIN: ClassVar[int]`
  - `INDENT: ClassVar[str]`
  - `WARNING_INDENT: ClassVar[str]`
  - `PLAIN_LABEL: ClassVar[str]`
  - `def __init__(self, console: TerminalConsole, icons: Optional[DocumentIcons]=None, logger: Optional[Logger]=None) -> None`
  - `def write_list(self, questions: Sequence[ClarificationQuestion], failure_count: int) -> None`
  - `def write_question(self, question: ClarificationQuestion, number: int, count: int) -> None`
  - `def write_warnings(self, questions: Sequence[ClarificationQuestion]) -> None`
  - `def write_edit(self, edit: ClarificationEdit, lines: Sequence[str]) -> None`
  - `def write_notice(self, text: str) -> None`
  - `def write_summary(self, questions: Sequence[ClarificationQuestion], code: ExitCode) -> None`
- `hscaffold.module.spec.coverage.drawing.drawing`: class `SpecPageDrawing(SpecFlow)`
  - `STATUS: ClassVar[str]`
  - `PROPOSED: ClassVar[str]`
  - `RULE: ClassVar[str]`
  - `MERMAID: ClassVar[str]`
  - `def __init__(self, roots: ScopeRoots, folder: Optional[str]=None, console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) -> None`
  - `def new(self, kind: str, owner: Optional[str], title: str, facts: Optional[str]=None) -> ExitCode`
- `hscaffold.module.spec.folder.folder`: class `SpecFolder(SpecFlow)`
  - `COMMAND: ClassVar[str]`
  - `OVERRIDE_REASON: ClassVar[str]`
  - `WRITE_QUESTION: ClassVar[str]`
  - `REPLACE_QUESTION: ClassVar[str]`
  - `DECLINED: ClassVar[str]`
  - `NEXT_STEP: ClassVar[str]`
  - `SPEC_SUFFIXES: ClassVar[Tuple[str, ...]]`
  - `TOOL: ClassVar[str]`
  - `def __init__(self, roots: ScopeRoots, engine_version: str, folder: Optional[str]=None, assume_yes: bool=False, template: Optional[SpecPageTemplate]=None, console: Optional[TerminalConsole]=None, icons: Optional[DocumentIcons]=None, logger: Optional[Logger]=None) -> None`
  - `def first_foreign(self, managed: Iterable[str]) -> Optional[str]`
  - `def check(self, managed: Iterable[str]) -> None`
  - `def render(self, config: HarnessConfig) -> Tuple[List[Tuple[ManagedFile, bytes]], OverrideReport]`
  - `def init(self) -> ExitCode`
- `hscaffold.module.spec.page.navigation.navigation`: class `SpecPageNavigation`
  - `SEPARATOR: ClassVar[str]`
  - `FOOTER_SEPARATOR: ClassVar[str]`
  - `UP: ClassVar[str]`
  - `UP_LINK: ClassVar[str]`
  - `PREVIOUS_ENTRY: ClassVar[str]`
  - `UP_ENTRY: ClassVar[str]`
  - `NEXT_ENTRY: ClassVar[str]`
  - `RULE: ClassVar[str]`
  - `HEADING: ClassVar[str]`
  - `CONTENTS: ClassVar[str]`
  - `TABLE_HEADER: ClassVar[str]`
  - `TABLE_RULE: ClassVar[str]`
  - `ROW_STATUS_ENTRY: ClassVar[str]`
  - `ROW_CELLS: ClassVar[int]`
  - `def __init__(self, icons: Optional[DocumentIcons]=None, logger: Optional[Logger]=None) -> None`
  - `def breadcrumb(self, specs_root: Path, folder: Path, last: str) -> str`
- … 122 more line(s) left out: read the files above.
