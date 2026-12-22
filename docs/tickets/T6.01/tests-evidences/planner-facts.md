# 🧭 Planner facts: T6.01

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

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/command/board/create.py, src/hscaffold/module/board/board, tests/module/board/board). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

- None: every such folder holds fewer than 4 Python files.

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T4.08

Commits on `origin/develop`: `d91a68a12` T4.08: Project-management adapter interface.

- No Python or TypeScript source module: nothing to pin.

### T4.09

Commits on `origin/develop`: `023096ef0` T4.09: GitHub Projects adapter.

- No Python or TypeScript source module: nothing to pin.

### T4.10

Commits on `origin/develop`: `c9441fd80` T4.10: Jira adapter.

- No Python or TypeScript source module: nothing to pin.

### T4.11

Commits on `origin/develop`: `b9934432f` T4.11: GitLab issues and boards adapter.

- `hscaffold.extension.adapter.pm.gitlab.board.board`: class `GitLabIssueBoard`
  - `BOARD_NAME: ClassVar[str]`
  - `LABEL_COLOUR: ClassVar[str]`
  - `BAD_BOARD_CAUSE: ClassVar[str]`
  - `BAD_LABEL_CAUSE: ClassVar[str]`
  - `BAD_ACTION: ClassVar[str]`
  - `def __init__(self, client: GitLabIssueClient, logger: Optional[Logger]=None) -> None`
  - `def columns(self, operation: str) -> List[str]`
  - `def url(self, operation: str) -> str`
  - `def ensure_labels(self, operation: str, labels: List[str]) -> Dict[str, int]`
  - `def ensure(self, operation: str, mapping: Optional[ColumnMapping]=None) -> ProjectBoard`
- `hscaffold.extension.adapter.pm.gitlab.client.client`: class `GitLabIssueClient(ProjectToolClient)`
  - `ADAPTER_ID: ClassVar[str]`
  - `SERVICE: ClassVar[str]`
  - `CREDENTIAL: ClassVar[CredentialName]`
  - `DEFAULT_SITE: ClassVar[str]`
  - `API_PATH: ClassVar[str]`
  - `TOKEN_HEADER: ClassVar[str]`
  - `PAGE_SIZE_ITEMS: ClassVar[int]`
  - `RETRY_WAIT_S: ClassVar[float]`
  - `UNREACHABLE_ACTION: ClassVar[str]`
  - `NOT_JSON_ACTION: ClassVar[str]`
  - `NO_PROJECT_CAUSE: ClassVar[str]`
  - `NO_PROJECT_ACTION: ClassVar[str]`
  - `BAD_ID_CAUSE: ClassVar[str]`
  - `BAD_ID_ACTION: ClassVar[str]`
  - `REFUSED_CAUSE: ClassVar[str]`
  - `REFUSED_ACTION: ClassVar[str]`
  - `FORBIDDEN_CAUSE: ClassVar[str]`
  - `NOT_LIST_CAUSE: ClassVar[str]`
  - `NOT_OBJECT_CAUSE: ClassVar[str]`
  - `def __init__(self, site: Optional[str]=None, project: Optional[str]=None, store: Optional[CredentialStore]=None, retry_wait_s: Optional[float]=None, timeout_s: Optional[float]=None, logger: Optional[Logger]=None) -> None`
  - `def project_path(self, operation: str, path: str='') -> str`
  - `def issue_path(self, operation: str, tool_id: str, path: str='') -> str`
  - `def request(self, operation: str, method: str, path: str, query: Optional[Dict[str, str]]=None, body: Optional[Dict[str, JsonValue]]=None) -> JsonValue`
  - `def get_all(self, operation: str, path: str, query: Optional[Dict[str, str]]=None) -> List[Dict[str, JsonValue]]`
  - `def details(self, operation: str) -> Dict[str, JsonValue]`
- `hscaffold.extension.adapter.pm.gitlab.gitlab`: class `GitLabIssueAdapter(ProjectToolAdapter)`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `CAPABILITIES: ClassVar[FrozenSet[PmCapability]]`
  - `TOKEN_SCOPES: ClassVar[Dict[str, Tuple[str, ...]]]`
  - `FINGERPRINT_MARKER: ClassVar[str]`
  - `SELF_LINK: ClassVar[str]`
  - `ISSUE_QUERY: ClassVar[Dict[str, str]]`
  - `def __init__(self, project: Optional[ProjectManagementConfig]=None, mapping: Optional[ColumnMapping]=None, client: Optional[GitLabIssueClient]=None, logger: Optional[Logger]=None) -> None`
  - `def check_access(self) -> Union[AccessCheck, Degradation]`
  - `def ensure_project(self) -> Union[ProjectBoard, Degradation]`
  - `def columns(self) -> Union[List[str], Degradation]`
  - `def check_columns(self, mapping: ColumnMapping) -> List[TicketState]`
  - `def create_item(self, kind: BoardItemKind, roadmap_id: str, title: str, body: str, labels: List[str], milestone: Optional[str]) -> Union[BoardItem, Degradation]`
  - `def update_item(self, tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation]`
  - `def read_item(self, tool_id: str) -> Union[BoardItem, Degradation]`
  - `def list_items(self) -> List[BoardItem]`
  - `def link(self, kind: LinkKind, from_id: str, to_id: str) -> Union[ItemLink, Degradation]`
  - `def move_item(self, tool_id: str, state: TicketState) -> Union[BoardItem, Degradation]`
  - `def close_item(self, tool_id: str) -> Union[BoardItem, Degradation]`
  - `def ensure_milestone(self, name: str) -> Optional[Degradation]`
  - `def close_milestone(self, name: str) -> Optional[Degradation]`
  - `def ensure_labels(self, labels: List[str]) -> Optional[Degradation]`
  - `def assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]`
  - `def unassign(self, tool_id: str) -> Optional[Degradation]`
  - `def find_account(self, handle: str) -> Optional[ToolAccount]`
  - `def remove_label(self, tool_id: str, label: str) -> Optional[Degradation]`
  - `def file_issue(self, title: str, body: str, labels: List[str], fingerprint: str, kind: FiledIssueKind) -> Union[FiledIssue, Degradation]`
  - `def board_url(self) -> Optional[str]`
- `hscaffold.extension.adapter.pm.gitlab.link.link`: class `GitLabIssueLinks`
  - `OPERATION: ClassVar[str]`
  - `EPIC_LINK: ClassVar[str]`
  - `BLOCKED_LINK: ClassVar[str]`
  - `RELATED_LINK: ClassVar[str]`
  - `EPIC_MARKER: ClassVar[str]`
  - `def __init__(self, client: GitLabIssueClient, reader: GitLabIssueReader, logger: Optional[Logger]=None) -> None`
  - `def of_issue(self, operation: str, tool_id: str) -> List[Dict[str, JsonValue]]`
  - `def parent(self, from_id: str, to_id: str) -> ItemLink`
  - `def blocked_by(self, from_id: str, to_id: str) -> ItemLink`
- `hscaffold.extension.adapter.pm.gitlab.reader.reader`: class `GitLabIssueReader`
  - `ROADMAP_ID_PATTERN: ClassVar[str]`
  - `OPEN_COLUMN: ClassVar[str]`
  - `CLOSED_COLUMN: ClassVar[str]`
  - `SCOPE_SEPARATOR: ClassVar[str]`
  - `FINGERPRINT_PATTERN: ClassVar[str]`
  - `def __init__(self, mapping: Optional[ColumnMapping]=None, logger: Optional[Logger]=None) -> None`
  - `def roadmap_id(self, title: str) -> Optional[str]`
  - `def kind_of(self, roadmap_id: str) -> BoardItemKind`
  - `def fingerprint_of(self, issue: Dict[str, JsonValue]) -> Optional[str]`
  - `def account_of(self, user: JsonValue) -> Optional[ToolAccount]`
  - `def column_of(self, issue: Dict[str, JsonValue]) -> Optional[TicketState]`
  - `def stale_columns(self, issue: Dict[str, JsonValue], column: str) -> List[str]`
  - `def read(self, issue: Dict[str, JsonValue], links: List[Dict[str, JsonValue]]) -> Optional[BoardItem]`

### T5.11

Commits on `origin/develop`: `2da7a5350` T5.11: Groups of tickets and the start rule.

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
- `hscaffold.extension.pack.pack`: class `LanguagePack(ABC)`
  - `INTERFACE_VERSION: ClassVar[str]`
  - `OPERATIONS: ClassVar[Tuple[str, ...]]`
  - `TAKES_COMMANDS: ClassVar[bool]`
  - `COMMAND_NAMES: ClassVar[Tuple[str, ...]]`
  - `CONTRACT: ClassVar[RegistryContract]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def scanned_kinds(self) -> List[CodeItemKind]`
  - `def tree_languages(self) -> List[TreeLanguage]`
  - `def mergeable_files(self) -> List[MergeableFile]`
  - `def configured(self, config: HarnessConfig) -> LanguagePack`
  - `def lacks(self) -> List[PackLack]`
  - `def propose_commands(self, folder: Path) -> List[CommandProposal]`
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
- `hscaffold.model.extension.pack.merge.enums`: class `MergeKind(StrEnum)`
- `hscaffold.model.extension.pack.merge.file.exception`: re-exports `SEInvalidMergeableFileException`, `SEMergeableFileInvalidCommand`, `SEMergeableFileInvalidKind`, `SEMergeableFileInvalidPattern`, `SEMergeableFileListWithCommand`
- `hscaffold.model.extension.pack.merge.file.exception.mergeable_file_exceptions`: class `SEInvalidMergeableFileException(SEInvalidModelException)`; class `SEMergeableFileInvalidCommand(SEInvalidMergeableFileException)`; class `SEMergeableFileInvalidKind(SEInvalidMergeableFileException)`; class `SEMergeableFileInvalidPattern(SEInvalidMergeableFileException)`; class `SEMergeableFileListWithCommand(SEInvalidMergeableFileException)`
- `hscaffold.model.extension.pack.merge.file.file`: class `MergeableFile(BaseModel)`
  - `pattern: str`
  - `kind: MergeKind`
  - `command: Optional[str]`
- `hscaffold.model.module.ticket.start.enums`: class `StartPlace(StrEnum)`; class `StartState(StrEnum)`
- `hscaffold.model.module.ticket.start.verdict.exception`: re-exports `SEInvalidStartVerdictException`, `SEStartVerdictInvalidPlace`, `SEStartVerdictInvalidReasons`, `SEStartVerdictInvalidState`, `SEStartVerdictInvalidTicket`, `SEStartVerdictPlaceMismatch`, `SEStartVerdictReasonMissing`
- `hscaffold.model.module.ticket.start.verdict.exception.start_verdict_exceptions`: class `SEInvalidStartVerdictException(SEInvalidModelException)`; class `SEStartVerdictInvalidPlace(SEInvalidStartVerdictException)`; class `SEStartVerdictInvalidReasons(SEInvalidStartVerdictException)`; class `SEStartVerdictInvalidState(SEInvalidStartVerdictException)`; class `SEStartVerdictInvalidTicket(SEInvalidStartVerdictException)`; class `SEStartVerdictPlaceMismatch(SEInvalidStartVerdictException)`; class `SEStartVerdictReasonMissing(SEInvalidStartVerdictException)`
- `hscaffold.model.module.ticket.start.verdict.verdict`: class `StartVerdict(BaseModel)`
  - `ID_PATTERN: ClassVar[str]`
  - `ticket: str`
  - `state: StartState`
  - `place: StartPlace`
  - `reasons: List[str]`
- `hscaffold.module.ticket.group.approval.approval`: class `TicketGroupApproval(TicketFlow)`
  - `QUESTION: ClassVar[str]`
  - `YES: ClassVar[Tuple[str, ...]]`
  - `NO_PLAN_PROBLEM: ClassVar[str]`
  - `STALE_PROBLEM: ClassVar[str]`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole]=None, group: Optional[TicketGroup]=None, logger: Optional[Logger]=None) -> None`
  - `def problem(self, ticket_id: str) -> Optional[str]`
  - `async def approve(self, refs: Sequence[str]) -> ExitCode`
- `hscaffold.module.ticket.group.checkout.checkout`: class `TicketCheckout`
  - `FOLDER_SUFFIX: ClassVar[str]`
  - `BRANCH: ClassVar[str]`
  - `TICKETS_FOLDER: ClassVar[str]`
  - `CONFIG_FILE: ClassVar[str]`
  - `def __init__(self, root: Path, ticket_id: str, development_branch: str, git: Optional[GitProcess]=None, logger: Optional[Logger]=None) -> None`
  - `def path(self) -> Path`
  - `def branch(self) -> str`
  - `async def create(self) -> Path`
- `hscaffold.module.ticket.group.exception`: re-exports `SETicketGroupCheckoutFailed`, `SETicketGroupEmpty`, `SETicketGroupError`, `SETicketGroupMergeConflict`, `SETicketGroupReferenceUnknown`
- `hscaffold.module.ticket.group.exception.ticket_group_errors`: class `SETicketGroupError(SETicketError)`; class `SETicketGroupCheckoutFailed(SETicketGroupError)`; class `SETicketGroupEmpty(SETicketGroupError)`; class `SETicketGroupMergeConflict(SETicketGroupError)`; class `SETicketGroupReferenceUnknown(SETicketGroupError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.module.ticket.group.group`: class `TicketGroup(TicketFlow)`
  - `TICKET_REFERENCE: ClassVar[str]`
  - `EPIC_REFERENCE: ClassVar[str]`
  - `PHASE_REFERENCE: ClassVar[str]`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole]=None, roadmap: Optional[Roadmap]=None, done: Optional[DoneTickets]=None, logger: Optional[Logger]=None) -> None`
  - `def is_single(self, refs: Sequence[str]) -> bool`
  - `def members(self, refs: Sequence[str]) -> List[RoadmapTicketRow]`
  - `async def resolve(self, refs: Sequence[str]) -> List[RoadmapTicketRow]`
- `hscaffold.module.ticket.group.merge.merge`: class `MergeableMerge`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def merge(self, file: MergeableFile, base: str, development: str, ticket: str) -> str`
- `hscaffold.module.ticket.group.planning.planning`: class `TicketGroupPlanning(TicketFlow)`
  - `BEING_WRITTEN_LINE: ClassVar[str]`
  - `KEPT_LINE: ClassVar[str]`
  - `LEFT_OUT_LINE: ClassVar[str]`
  - `FAILED_LINE: ClassVar[str]`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole]=None, adapter: Optional[AiToolAdapter]=None, group: Optional[TicketGroup]=None, logger: Optional[Logger]=None) -> None`
  - `async def plan(self, refs: Sequence[str]) -> ExitCode`
- `hscaffold.module.ticket.group.run.factory.factory`: class `TicketGroupRunFactory(RunnableFactory[TicketGroupRun])`
  - `def __init__(self, root: Path, refs: Sequence[str], console: Optional[TerminalConsole]=None, adapter: Optional[AiToolAdapter]=None, limit: Optional[LimitGate]=None, logger: Optional[Logger]=None) -> None`
  - `def create(self) -> TicketGroupRun`
- `hscaffold.module.ticket.group.run.run`: class `TicketGroupRun(AsyncRunnable)`
  - `POLL_INTERVAL_S: ClassVar[float]`
  - `START_LINE: ClassVar[str]`
  - `HELD_LINE: ClassVar[str]`
  - `LEFT_OUT_LINE: ClassVar[str]`
  - `STOPPED_LINE: ClassVar[str]`
  - `def __init__(self, root: Path, refs: Sequence[str], console: Optional[TerminalConsole]=None, adapter: Optional[AiToolAdapter]=None, limit: Optional[LimitGate]=None, group: Optional[TicketGroup]=None, rule: Optional[StartRule]=None, logger: Optional[Logger]=None) -> None`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`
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
  - `def rows(self) -> List[RoadmapTicketRow]`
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
- … 47 more line(s) left out: read the files above.
