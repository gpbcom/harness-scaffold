# 🧭 Planner facts: T5.17

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `1164f3eaa` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T5.26** (open): `src/hscaffold/extension/adapter/ai/open/__init__.py`, `src/hscaffold/extension/adapter/ai/open/agent/README.md`, `src/hscaffold/extension/adapter/ai/open/agent/__init__.py`, `src/hscaffold/extension/adapter/ai/open/agent/agent.py`, `tests/extension/adapter/ai/open/agent/stand_in_tool.py`, `tests/extension/adapter/ai/open/agent/test_command.py`, `tests/extension/adapter/ai/open/agent/test_contract.py`, `tests/extension/adapter/ai/open/agent/test_provider.py`
- **T6.03** (open): `src/hscaffold/command/board/board.py`, `src/hscaffold/command/board/show/__init__.py`, `src/hscaffold/command/board/show/show.py`, `src/hscaffold/core/terminal/README.md`, `src/hscaffold/core/terminal/output/view/board/__init__.py`, `src/hscaffold/core/terminal/output/view/board/board.py`, `src/hscaffold/model/module/board/README.md`, `src/hscaffold/model/module/board/view/__init__.py`, `src/hscaffold/model/module/board/view/enums.py`, `src/hscaffold/model/module/board/view/link/__init__.py`, `src/hscaffold/model/module/board/view/link/exception/__init__.py`, `src/hscaffold/model/module/board/view/link/exception/board_link_exceptions.py`, `src/hscaffold/model/module/board/view/link/link.py`, `src/hscaffold/model/module/board/view/phase/__init__.py`, `src/hscaffold/model/module/board/view/phase/exception/__init__.py`, `src/hscaffold/model/module/board/view/phase/exception/board_phase_block_exceptions.py`, `src/hscaffold/model/module/board/view/phase/phase.py`, `src/hscaffold/model/module/board/view/screen/__init__.py`, `src/hscaffold/model/module/board/view/screen/exception/__init__.py`, `src/hscaffold/model/module/board/view/screen/exception/board_screen_exceptions.py`, `src/hscaffold/model/module/board/view/screen/screen.py`, `src/hscaffold/model/module/board/view/ticket/__init__.py`, `src/hscaffold/model/module/board/view/ticket/exception/__init__.py`, `src/hscaffold/model/module/board/view/ticket/exception/board_ticket_line_exceptions.py`, `src/hscaffold/model/module/board/view/ticket/ticket.py`, `src/hscaffold/module/board/README.md`, `src/hscaffold/module/board/view/__init__.py`, `src/hscaffold/module/board/view/advice/__init__.py`, `src/hscaffold/module/board/view/advice/advice.py`, `src/hscaffold/module/board/view/link/__init__.py`, `src/hscaffold/module/board/view/link/link.py`, `src/hscaffold/module/board/view/screen/__init__.py`, `src/hscaffold/module/board/view/screen/screen.py`, `src/hscaffold/module/board/view/state/__init__.py`, `src/hscaffold/module/board/view/state/state.py`, `src/hscaffold/module/board/view/sync/__init__.py`, `src/hscaffold/module/board/view/sync/sync.py`, `src/hscaffold/module/board/view/view.py`, `tests/command/board/show/test_show.py`, `tests/core/terminal/output/view/board/board/helpers.py`, `tests/core/terminal/output/view/board/board/test_narrow.py`, `tests/core/terminal/output/view/board/board/test_plain.py`, `tests/core/terminal/output/view/board/board/test_rich.py`, `tests/core/terminal/output/view/board/board/test_state.py`, `tests/model/module/board/view/link/test_link.py`, `tests/model/module/board/view/phase/test_phase.py`, `tests/model/module/board/view/screen/test_screen.py`, `tests/model/module/board/view/test_enums.py`, `tests/model/module/board/view/ticket/test_ticket.py`, `tests/module/board/view/advice/stand_in_rule.py`, `tests/module/board/view/advice/test_advice.py`, `tests/module/board/view/link/stand_in_host.py`, `tests/module/board/view/link/test_link.py`, `tests/module/board/view/screen/test_screen.py`, `tests/module/board/view/state/test_state.py`, `tests/module/board/view/sync/stand_in_tool.py`, `tests/module/board/view/sync/test_sync.py`, `tests/module/board/view/view/conftest.py`, `tests/module/board/view/view/helpers.py`, `tests/module/board/view/view/stand_in_host.py`, `tests/module/board/view/view/stand_in_tool.py`, `tests/module/board/view/view/test_degraded.py`, `tests/module/board/view/view/test_show.py`

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `packaging/README.md` | free |
| `pyproject.toml` | free |
| `src/hscaffold/README.md` | free |
| `src/hscaffold/command/README.md` | free |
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

The other 16 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/engine/orchestrator/pack/check, tests/contract/ai/pack). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

- None: every such folder holds fewer than 4 Python files.

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T5.16

Commits on `origin/develop`: `0875f684c` T5.16: One model catalogue per provider, and generic reasoning levels.

- No Python or TypeScript source module: nothing to pin.

### T5.18

Commits on `origin/develop`: `9f055abe2` T5.18: The `quick` and `thorough` packs, chosen per ticket.

- `hscaffold.command.ticket.ticket`: class `TicketCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `OPEN_HELP: ClassVar[str]`
  - `PLAN_HELP: ClassVar[str]`
  - `APPROVE_HELP: ClassVar[str]`
  - `RUN_HELP: ClassVar[str]`
  - `ID_HELP: ClassVar[str]`
  - `REFS_HELP: ClassVar[str]`
  - `WORKFLOW_HELP: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def register(self, app: typer.Typer) -> None`
  - `def open_ticket(self, ctx: typer.Context, ticket_id: Annotated[str, typer.Argument(metavar='ID', help=TicketCommand.ID_HELP)]) -> None`
  - `def plan_ticket(self, ctx: typer.Context, refs: Annotated[List[str], typer.Argument(metavar='REFS', help=TicketCommand.REFS_HELP)], workflow: Annotated[Optional[str], typer.Option('--workflow', help=TicketCommand.WORKFLOW_HELP)]=None) -> None`
  - `def approve_tickets(self, ctx: typer.Context, refs: Annotated[List[str], typer.Argument(metavar='REFS', help=TicketCommand.REFS_HELP)]) -> None`
  - `def run_ticket(self, ctx: typer.Context, refs: Annotated[List[str], typer.Argument(metavar='REFS', help=TicketCommand.REFS_HELP)]) -> None`
- `hscaffold.module.ticket.group.planning.planning`: class `TicketGroupPlanning(TicketFlow)`
  - `BEING_WRITTEN_LINE: ClassVar[str]`
  - `KEPT_LINE: ClassVar[str]`
  - `LEFT_OUT_LINE: ClassVar[str]`
  - `FAILED_LINE: ClassVar[str]`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole]=None, adapter: Optional[AiToolAdapter]=None, group: Optional[TicketGroup]=None, assignee: Optional[TicketAssignee]=None, logger: Optional[Logger]=None) -> None`
  - `async def plan(self, refs: Sequence[str], workflow: Optional[str]=None) -> ExitCode`
- `hscaffold.module.ticket.opening.roadmap.roadmap`: class `Roadmap`
  - `PHASES_FOLDER: ClassVar[str]`
  - `GRAPH_FILE: ClassVar[str]`
  - `NEAREST_MAX: ClassVar[int]`
  - `CELL_SPLIT: ClassVar[Pattern[str]]`
  - `TICKET_CELL: ClassVar[Pattern[str]]`
  - `EPIC_ID: ClassVar[Pattern[str]]`
  - `EPIC_TICKETS: ClassVar[Pattern[str]]`
  - `SPRINT_HEADING: ClassVar[Pattern[str]]`
  - `LINK: ClassVar[Pattern[str]]`
  - `ICON: ClassVar[Pattern[str]]`
  - `ID_PARTS: ClassVar[Pattern[str]]`
  - `EPIC_CELLS: ClassVar[int]`
  - `TICKET_CELLS: ClassVar[int]`
  - `def __init__(self, root: Path, text_file: Optional[TextFile]=None, logger: Optional[Logger]=None) -> None`
  - `def ids(self) -> List[str]`
  - `def find(self, ticket_id: str) -> RoadmapTicketRow`
  - `def size(self, ticket_id: str) -> Optional[str]`
  - `def rows(self) -> List[RoadmapTicketRow]`
- `hscaffold.module.ticket.pack.exception`: re-exports `SETicketPackError`, `SETicketPackRefused`
- `hscaffold.module.ticket.pack.exception.ticket_pack_errors`: class `SETicketPackError(SETicketError)`; class `SETicketPackRefused(SETicketPackError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.module.ticket.pack.proposal.proposal`: class `WorkflowPackProposal`
  - `SECTION: ClassVar[str]`
  - `def __init__(self, root: Path, roadmap: Optional[Roadmap]=None, logger: Optional[Logger]=None) -> None`
  - `def propose(self, ticket_id: str) -> Optional[str]`
- `hscaffold.module.ticket.pack.selection.selection`: class `TicketPackSelection`
  - `ANSWER_FROM: ClassVar[str]`
  - `QUESTION: ClassVar[str]`
  - `PROPOSAL_WARNING: ClassVar[str]`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole]=None, packs: Optional[WorkflowPackFile]=None, proposal: Optional[WorkflowPackProposal]=None, logger: Optional[Logger]=None) -> None`
  - `def select(self, ticket_id: str, config: Optional[OrchestratorConfig], named: Optional[str]=None, ask: bool=True) -> WorkflowPack`
  - `def recorded(self, plan: TicketPlanFile) -> WorkflowPack`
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
  - `PUSH_AWAITING_WORD: ClassVar[str]`
  - `WORKFLOW_PREFIX: ClassVar[str]`
  - `WORKFLOW_LINE: ClassVar[re.Pattern[str]]`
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
  - `def push_awaiting_line(self) -> str`
  - `def push_approved_line(self) -> str`
  - `def exists(self) -> bool`
  - `def write(self, title: str, tasks: List[PlanTask], pack: Optional[WorkflowPack]=None) -> None`
  - `def tasks(self) -> List[PlanTask]`
  - `def waves(self) -> List[List[PlanTask]]`
  - `def approved(self) -> bool`
  - `def push(self) -> str`
  - `def workflow(self) -> Optional[Tuple[str, str]]`
  - `def current(self) -> bool`
  - `def digest(self) -> str`
  - `def void(self) -> None`
  - `def approve(self) -> None`
  - `def write_push(self, line: str) -> None`
  - `def render(self, waves: List[List[PlanTask]]) -> str`
  - `def show(self, title: str, location: str, held_by: List[str], assumptions: List[str]) -> None`
- `hscaffold.module.ticket.plan.planning`: class `TicketPlanning(TicketFlow)`
  - `PROMPT_FILE: ClassVar[str]`
  - `ANSWERS_MAX: ClassVar[int]`
  - `WRITTEN_EVENT: ClassVar[str]`
  - `TICKET_FILE: ClassVar[str]`
  - `PLAN_FILE: ClassVar[str]`
  - `NO_PROBLEM: ClassVar[str]`
  - `KEPT_PACK_LINE: ClassVar[str]`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole]=None, adapter: Optional[AiToolAdapter]=None, assignee: Optional[TicketAssignee]=None, logger: Optional[Logger]=None) -> None`
  - `async def plan(self, ticket_id: str, workflow: Optional[str]=None, ask: bool=True) -> ExitCode`
- `hscaffold.module.ticket.plan.question.review.review`: class `PlanQuestionReview`
  - `TICKET_FILE: ClassVar[str]`
  - `ANSWER_FROM: ClassVar[str]`
  - `QUESTION: ClassVar[str]`
  - `CONFIRM: ClassVar[str]`
  - `UNCHANGED: ClassVar[str]`
  - `APPLIED_EVENT: ClassVar[str]`
  - `KEPT_EVENT: ClassVar[str]`
  - `def __init__(self, root: Path, folder: Path, console: Optional[TerminalConsole]=None, detection: Optional[PlanQuestionDetection]=None, logger: Optional[Logger]=None) -> None`
  - `def questions(self) -> List[PlanQuestion]`
  - `def review(self, title: str) -> bool`
