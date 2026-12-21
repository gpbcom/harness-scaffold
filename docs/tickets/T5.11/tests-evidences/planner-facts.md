# 🧭 Planner facts: T5.11

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `ea2aae21` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T3.37** (open): `src/hscaffold/command/.graphify/`, `src/hscaffold/command/README.md`, `src/hscaffold/command/spec/change.py`, `src/hscaffold/command/spec/spec.py`, `src/hscaffold/model/core/config/.graphify/`, `src/hscaffold/model/core/config/README.md`, `src/hscaffold/model/core/config/harness/config/config.py`, `src/hscaffold/model/core/config/spec/__init__.py`, `src/hscaffold/model/core/config/spec/config.py`, `src/hscaffold/model/core/config/spec/enums.py`, `src/hscaffold/model/core/config/spec/exception/__init__.py`, `src/hscaffold/model/core/config/spec/exception/specs_config_exceptions.py`, `src/hscaffold/model/module/spec/.graphify/`, `src/hscaffold/model/module/spec/README.md`, `src/hscaffold/model/module/spec/change/__init__.py`, `src/hscaffold/model/module/spec/change/contradiction/__init__.py`, `src/hscaffold/model/module/spec/change/contradiction/contradiction.py`, `src/hscaffold/model/module/spec/change/contradiction/exception/__init__.py`, `src/hscaffold/model/module/spec/change/contradiction/exception/spec_change_contradiction_exceptions.py`, `src/hscaffold/model/module/spec/change/enums.py`, `src/hscaffold/model/module/spec/change/item/__init__.py`, `src/hscaffold/model/module/spec/change/item/exception/__init__.py`, `src/hscaffold/model/module/spec/change/item/exception/spec_change_item_exceptions.py`, `src/hscaffold/model/module/spec/change/item/item.py`, `src/hscaffold/model/module/spec/change/proposal/__init__.py`, `src/hscaffold/model/module/spec/change/proposal/exception/__init__.py`, `src/hscaffold/model/module/spec/change/proposal/exception/spec_change_proposal_exceptions.py`, `src/hscaffold/model/module/spec/change/proposal/proposal.py`, `src/hscaffold/module/spec/.graphify/`, `src/hscaffold/module/spec/README.md`, `src/hscaffold/module/spec/change/__init__.py`, `src/hscaffold/module/spec/change/archive/__init__.py`, `src/hscaffold/module/spec/change/archive/archive.py`, `src/hscaffold/module/spec/change/check/__init__.py`, `src/hscaffold/module/spec/change/check/check.py`, `src/hscaffold/module/spec/change/contradiction/__init__.py`, `src/hscaffold/module/spec/change/contradiction/search.py`, `src/hscaffold/module/spec/change/creation/__init__.py`, `src/hscaffold/module/spec/change/creation/creation.py`, `src/hscaffold/module/spec/change/exception/__init__.py`, `src/hscaffold/module/spec/change/exception/spec_change_errors.py`, `src/hscaffold/module/spec/change/flow.py`, `src/hscaffold/module/spec/change/merge/__init__.py`, `src/hscaffold/module/spec/change/merge/merge.py`, `src/hscaffold/module/spec/change/merge/preview/__init__.py`, `src/hscaffold/module/spec/change/merge/preview/preview.py`, `src/hscaffold/module/spec/change/page/__init__.py`, `src/hscaffold/module/spec/change/page/page.py`, `src/hscaffold/module/spec/change/plan/__init__.py`, `src/hscaffold/module/spec/change/plan/plan.py`, `src/hscaffold/module/spec/change/proposal/__init__.py`, `src/hscaffold/module/spec/change/proposal/file.py`, `src/hscaffold/module/spec/change/readme/__init__.py`, `src/hscaffold/module/spec/change/readme/readme.py`, `src/hscaffold/module/spec/change/tree/__init__.py`, `src/hscaffold/module/spec/change/tree/tree.py`, `src/hscaffold/module/spec/check/structure/reference/link.py`, `src/hscaffold/module/spec/tree/document/document.py`, `tests/command/spec/change/test_change.py`, `tests/command/spec/test_change.py`, `tests/model/core/config/harness/config/test_config.py`, `tests/model/core/config/spec/test_config.py`, `tests/model/core/config/spec/test_enums.py`, `tests/model/module/spec/change/contradiction/test_contradiction.py`, `tests/model/module/spec/change/item/test_item.py`, `tests/model/module/spec/change/proposal/test_proposal.py`, `tests/model/module/spec/change/test_enums.py`, `tests/module/spec/change/archive/test_archive.py`, `tests/module/spec/change/check/test_check.py`, `tests/module/spec/change/contradiction/test_search.py`, `tests/module/spec/change/creation/test_creation.py`, `tests/module/spec/change/exception/test_exit.py`, `tests/module/spec/change/helpers.py`, `tests/module/spec/change/merge/test_merge.py`, `tests/module/spec/change/merge/test_refusal.py`, `tests/module/spec/change/page/test_page.py`, `tests/module/spec/change/plan/test_plan.py`, `tests/module/spec/change/proposal/test_file.py`, `tests/module/spec/change/readme/test_readme.py`, `tests/module/spec/change/tree/test_link.py`, `tests/module/spec/change/tree/test_tree.py`
- **T5.26** (open): `src/hscaffold/extension/adapter/ai/open/__init__.py`, `src/hscaffold/extension/adapter/ai/open/agent/.graphify/`, `src/hscaffold/extension/adapter/ai/open/agent/.graphify/graph.svg`, `src/hscaffold/extension/adapter/ai/open/agent/README.md`, `src/hscaffold/extension/adapter/ai/open/agent/__init__.py`, `src/hscaffold/extension/adapter/ai/open/agent/agent.py`, `tests/extension/adapter/ai/open/agent/stand_in_tool.py`, `tests/extension/adapter/ai/open/agent/test_command.py`, `tests/extension/adapter/ai/open/agent/test_contract.py`, `tests/extension/adapter/ai/open/agent/test_provider.py`
- **T7.01** (open): `src/hscaffold/command/.graphify/`, `src/hscaffold/command/README.md`, `src/hscaffold/command/adoption/__init__.py`, `src/hscaffold/command/adoption/adopt.py`, `src/hscaffold/command/hscaffold.py`, `src/hscaffold/extension/adapter/git/bitbucket/.graphify/`, `src/hscaffold/extension/adapter/git/bitbucket/README.md`, `src/hscaffold/extension/adapter/git/bitbucket/bitbucket.py`, `src/hscaffold/extension/adapter/git/github/.graphify/`, `src/hscaffold/extension/adapter/git/github/README.md`, `src/hscaffold/extension/adapter/git/github/github.py`, `src/hscaffold/extension/adapter/git/gitlab/.graphify/`, `src/hscaffold/extension/adapter/git/gitlab/README.md`, `src/hscaffold/extension/adapter/git/gitlab/gitlab.py`, `src/hscaffold/extension/adapter/git/host.py`, `src/hscaffold/extension/pack/python/.graphify/`, `src/hscaffold/extension/pack/python/README.md`, `src/hscaffold/extension/pack/python/python.py`, `src/hscaffold/extension/pack/python/recognition/__init__.py`, `src/hscaffold/extension/pack/python/recognition/recogniser.py`, `src/hscaffold/model/module/adoption/.graphify/`, `src/hscaffold/model/module/adoption/README.md`, `src/hscaffold/model/module/adoption/__init__.py`, `src/hscaffold/model/module/adoption/rule/__init__.py`, `src/hscaffold/model/module/adoption/rule/enums.py`, `src/hscaffold/model/module/adoption/rule/exception/__init__.py`, `src/hscaffold/model/module/adoption/rule/exception/extracted_rule_exceptions.py`, `src/hscaffold/model/module/adoption/rule/rule.py`, `src/hscaffold/model/module/adoption/rule/secret/__init__.py`, `src/hscaffold/model/module/adoption/rule/secret/secret.py`, `src/hscaffold/model/module/adoption/rule/source/__init__.py`, `src/hscaffold/model/module/adoption/rule/source/enums.py`, `src/hscaffold/model/module/adoption/rule/source/exception/__init__.py`, `src/hscaffold/model/module/adoption/rule/source/exception/rule_source_exceptions.py`, `src/hscaffold/model/module/adoption/rule/source/source.py`, `src/hscaffold/model/module/adoption/scan/__init__.py`, `src/hscaffold/model/module/adoption/scan/enums.py`, `src/hscaffold/model/module/adoption/scan/file/__init__.py`, `src/hscaffold/model/module/adoption/scan/file/exception/__init__.py`, `src/hscaffold/model/module/adoption/scan/file/exception/file_finding_exceptions.py`, `src/hscaffold/model/module/adoption/scan/file/file.py`, `src/hscaffold/model/module/adoption/scan/gap/__init__.py`, `src/hscaffold/model/module/adoption/scan/gap/exception/__init__.py`, `src/hscaffold/model/module/adoption/scan/gap/exception/scan_gap_exceptions.py`, `src/hscaffold/model/module/adoption/scan/gap/gap.py`, `src/hscaffold/model/module/adoption/scan/host/__init__.py`, `src/hscaffold/model/module/adoption/scan/host/exception/__init__.py`, `src/hscaffold/model/module/adoption/scan/host/exception/host_finding_exceptions.py`, `src/hscaffold/model/module/adoption/scan/host/host.py`, `src/hscaffold/model/module/adoption/scan/language/__init__.py`, `src/hscaffold/model/module/adoption/scan/language/exception/__init__.py`, `src/hscaffold/model/module/adoption/scan/language/exception/language_finding_exceptions.py`, `src/hscaffold/model/module/adoption/scan/language/language.py`, `src/hscaffold/model/module/adoption/scan/result/__init__.py`, `src/hscaffold/model/module/adoption/scan/result/exception/__init__.py`, `src/hscaffold/model/module/adoption/scan/result/exception/scan_result_exceptions.py`, `src/hscaffold/model/module/adoption/scan/result/result.py`, `src/hscaffold/model/module/adoption/scan/tool/__init__.py`, `src/hscaffold/model/module/adoption/scan/tool/exception/__init__.py`, `src/hscaffold/model/module/adoption/scan/tool/exception/tool_finding_exceptions.py`, `src/hscaffold/model/module/adoption/scan/tool/tool.py`, `src/hscaffold/model/module/adoption/state/__init__.py`, `src/hscaffold/model/module/adoption/state/exception/__init__.py`, `src/hscaffold/model/module/adoption/state/exception/adopt_state_exceptions.py`, `src/hscaffold/model/module/adoption/state/state.py`, `src/hscaffold/model/module/adoption/step/__init__.py`, `src/hscaffold/model/module/adoption/step/enums.py`, `src/hscaffold/module/adoption/.graphify/`, `src/hscaffold/module/adoption/README.md`, `src/hscaffold/module/adoption/exception/__init__.py`, `src/hscaffold/module/adoption/exception/adoption_errors.py`, `src/hscaffold/module/adoption/flow/__init__.py`, `src/hscaffold/module/adoption/flow/flow.py`, `src/hscaffold/module/adoption/scan/__init__.py`, `src/hscaffold/module/adoption/scan/host/__init__.py`, `src/hscaffold/module/adoption/scan/host/host.py`, `src/hscaffold/module/adoption/scan/host/remote/__init__.py`, `src/hscaffold/module/adoption/scan/host/remote/remote.py`, `src/hscaffold/module/adoption/scan/language/__init__.py`, `src/hscaffold/module/adoption/scan/language/language.py`, `src/hscaffold/module/adoption/scan/place/__init__.py`, `src/hscaffold/module/adoption/scan/place/place.py`, `src/hscaffold/module/adoption/scan/plugin/__init__.py`, `src/hscaffold/module/adoption/scan/plugin/plugin.py`, `src/hscaffold/module/adoption/scan/scan.py`, `src/hscaffold/module/adoption/scan/step/__init__.py`, `src/hscaffold/module/adoption/scan/step/step.py`, `src/hscaffold/module/adoption/scan/tool/__init__.py`, `src/hscaffold/module/adoption/scan/tool/tool.py`, `src/hscaffold/module/adoption/scan/tree/__init__.py`, `src/hscaffold/module/adoption/scan/tree/tree.py`, `src/hscaffold/module/adoption/scan/view/__init__.py`, `src/hscaffold/module/adoption/scan/view/view.py`, `src/hscaffold/module/adoption/step/__init__.py`, `src/hscaffold/module/adoption/step/factory/__init__.py`, `src/hscaffold/module/adoption/step/factory/factory.py`, `src/hscaffold/module/adoption/step/registry/__init__.py`, `src/hscaffold/module/adoption/step/registry/registry.py`, `src/hscaffold/module/adoption/step/step.py`, `tests/command/adoption/sample_project.py`, `tests/command/adoption/test_adopt.py`, `tests/command/adoption/test_failure.py`, `tests/command/test_hscaffold.py`, `tests/extension/adapter/git/test_recognition.py`, `tests/extension/pack/python/recognition/test_recogniser.py`, `tests/extension/pack/python/test_other_operations.py`, `tests/model/module/adoption/rule/secret/test_secret.py`, `tests/model/module/adoption/rule/source/test_enums.py`, `tests/model/module/adoption/rule/source/test_source.py`, `tests/model/module/adoption/rule/test_enums.py`, `tests/model/module/adoption/rule/test_rule.py`, `tests/model/module/adoption/scan/file/test_file.py`, `tests/model/module/adoption/scan/gap/test_gap.py`, `tests/model/module/adoption/scan/host/test_host.py`, `tests/model/module/adoption/scan/language/test_language.py`, `tests/model/module/adoption/scan/result/test_result.py`, `tests/model/module/adoption/scan/test_enums.py`, `tests/model/module/adoption/scan/tool/test_tool.py`, `tests/model/module/adoption/state/test_state.py`, `tests/model/module/adoption/step/test_enums.py`, `tests/module/adoption/exception/test_adoption_errors.py`, `tests/module/adoption/flow/following_step.py`, `tests/module/adoption/flow/stopping_step.py`, `tests/module/adoption/flow/test_flow.py`, `tests/module/adoption/scan/host/remote/test_remote.py`, `tests/module/adoption/scan/host/test_host.py`, `tests/module/adoption/scan/language/test_language.py`, `tests/module/adoption/scan/place/test_place.py`, `tests/module/adoption/scan/plugin/test_plugin.py`, `tests/module/adoption/scan/step/test_step.py`, `tests/module/adoption/scan/test_neutrality.py`, `tests/module/adoption/scan/test_scan.py`, `tests/module/adoption/scan/tool/test_tool.py`, `tests/module/adoption/scan/tree/test_tree.py`, `tests/module/adoption/scan/view/test_view.py`, `tests/module/adoption/step/factory/test_factory.py`, `tests/module/adoption/step/recording_step.py`, `tests/module/adoption/step/registry/late_step.py`, `tests/module/adoption/step/registry/test_registry.py`, `tests/module/adoption/step/test_step.py`

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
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
| `src/hscaffold/module/README.md` | free |
| `uv.lock` | free |

The other 6 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/command/ticket.py, src/hscaffold/extension/pack/pack.py, src/hscaffold/extension/pack/python/python.py, src/hscaffold/extension/pack/typescript/typescript.py, src/hscaffold/module/ticket/group, src/hscaffold/module/ticket/start/rule, tests/contract/language/pack, tests/module/ticket/group, tests/module/ticket/start/rule). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

| Folder | Python files | Open tickets adding files |
| --- | --- | --- |
| `tests/contract/language/pack` | 4 of 5 | none |
| `tests/contract/language/pack/fake` | 4 of 5 | none |

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T4.02

Commits on `origin/develop`: `f02d76882` T4.02: Git host adapter interface.

- No Python or TypeScript source module: nothing to pin.

### T5.07

Commits on `origin/develop`: `f0b350782` T5.07: the stand-in worker removes a file before it rewrites it, as Windows refuses to rewrite a hidden one; `6b3b50798` T5.07: Run and integrate a ticket.

- `hscaffold.command.ticket.ticket`: class `TicketCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `OPEN_HELP: ClassVar[str]`
  - `PLAN_HELP: ClassVar[str]`
  - `RUN_HELP: ClassVar[str]`
  - `ID_HELP: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def register(self, app: typer.Typer) -> None`
  - `def open_ticket(self, ctx: typer.Context, ticket_id: Annotated[str, typer.Argument(metavar='ID', help=TicketCommand.ID_HELP)]) -> None`
  - `def plan_ticket(self, ctx: typer.Context, ticket_id: Annotated[str, typer.Argument(metavar='ID', help=TicketCommand.ID_HELP)]) -> None`
  - `def run_ticket(self, ctx: typer.Context, ticket_id: Annotated[str, typer.Argument(metavar='ID', help=TicketCommand.ID_HELP)]) -> None`
- `hscaffold.module.ticket.plan.approval.gate`: class `PlanApprovalGate(TicketFlow)`
  - `APPROVED_EVENT: ClassVar[str]`
  - `DIGEST_MARK: ClassVar[str]`
  - `VOID_EVENT: ClassVar[str]`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) -> None`
  - `def check(self, ticket_id: str) -> None`
- `hscaffold.module.ticket.plan.document.document`: class `TicketPlanFile`
  - `FILE_NAME: ClassVar[str]`
  - `AWAITING: ClassVar[str]`
  - `APPROVED: ClassVar[str]`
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
  - `def __init__(self, folder: Path, arrangement: Optional[PlanArrangement]=None, text_file: Optional[TextFile]=None, console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) -> None`
  - `def exists(self) -> bool`
  - `def write(self, title: str, tasks: List[PlanTask]) -> None`
  - `def tasks(self) -> List[PlanTask]`
  - `def waves(self) -> List[List[PlanTask]]`
  - `def approved(self) -> bool`
  - `def push(self) -> str`
  - `def current(self) -> bool`
  - `def digest(self) -> str`
  - `def void(self) -> None`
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
