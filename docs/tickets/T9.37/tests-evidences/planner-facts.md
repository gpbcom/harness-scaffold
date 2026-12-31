# 🧭 Planner facts: T9.37

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `c8a3cf166` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T9.42** (open): `docs/technical/configuration.md`, `docs/technical/interfaces/ai-tool.md`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/templates/adapter/ai/claude/ci/settings.json`, `src/hscaffold/conf/templates/adapter/ai/claude/settings.json`, `src/hscaffold/extension/adapter/ai/claude/README.md`, `src/hscaffold/extension/adapter/ai/claude/hook/mapping.py`, `src/hscaffold/extension/adapter/ai/claude/rule/layout.py`, `src/hscaffold/extension/adapter/ai/codex/README.md`, `src/hscaffold/extension/adapter/ai/codex/rule/layout.py`, `src/hscaffold/extension/adapter/ai/cursor/README.md`, `src/hscaffold/extension/adapter/ai/cursor/hook/mapping.py`, `src/hscaffold/extension/adapter/ai/gemini/README.md`, `src/hscaffold/extension/adapter/ai/hook.py`, `src/hscaffold/extension/adapter/ai/layout.py`, `src/hscaffold/model/module/rule/README.md`, `src/hscaffold/model/module/rule/budget/cap/__init__.py`, `src/hscaffold/model/module/rule/budget/cap/cap.py`, `src/hscaffold/model/module/rule/budget/cap/exception/__init__.py`, `src/hscaffold/model/module/rule/budget/cap/exception/session_cap_exceptions.py`, `src/hscaffold/model/module/rule/budget/measure/exception/__init__.py`, `src/hscaffold/model/module/rule/budget/measure/exception/budget_measure_exceptions.py`, `src/hscaffold/model/module/rule/budget/measure/measure.py`, `src/hscaffold/model/module/rule/enums.py`, `src/hscaffold/module/lifecycle/README.md`, `src/hscaffold/module/lifecycle/doctor/doctor.py`, `src/hscaffold/module/lifecycle/doctor/length/__init__.py`, `src/hscaffold/module/lifecycle/doctor/length/length.py`, `src/hscaffold/module/lifecycle/upgrade/render/render.py`, `src/hscaffold/module/rule/README.md`, `src/hscaffold/module/rule/budget/budget.py`, `src/hscaffold/module/rule/render/command/__init__.py`, `src/hscaffold/module/rule/render/command/command.py`, `src/hscaffold/module/setup/README.md`, `src/hscaffold/module/setup/generation/step/file/file.py`, `tests/contract/README.md`, `tests/contract/hook/contract.py`, `tests/contract/hook/failure/stand_in.py`, `tests/contract/hook/failure/test_failure.py`, `tests/contract/hook/test_wiring.py`, `tests/extension/adapter/ai/claude/claude/settings/test_settings.py`, `tests/extension/adapter/ai/claude/claude/settings/test_surfaces.py`, `tests/extension/adapter/ai/claude/claude/test_files.py`, `tests/extension/adapter/ai/hook/test_failure.py`, `tests/extension/adapter/ai/layout/test_cap.py`, `tests/model/module/rule/budget/cap/test_cap.py`, `tests/model/module/rule/budget/measure/test_limit.py`, `tests/model/module/rule/test_enums.py`, `tests/module/lifecycle/doctor/guard/test_guard.py`, `tests/module/lifecycle/doctor/length/test_length.py`, `tests/module/lifecycle/upgrade/practice/test_preview.py`, `tests/module/lifecycle/upgrade/render/test_scope_render.py`, `tests/module/lifecycle/upgrade/upgrade/test_confirmation.py`, `tests/module/lifecycle/upgrade/upgrade/test_write.py`, `tests/module/rule/budget/cap/test_cap.py`, `tests/module/rule/render/command/test_command.py`, `tests/module/setup/generation/practice/test_instruction.py`
- **T9.49** (open): `src/hscaffold/core/config/README.md`, `src/hscaffold/core/config/people/settings/settings.py`, `src/hscaffold/engine/orchestrator/README.md`, `src/hscaffold/engine/orchestrator/run/agent/request.py`, `src/hscaffold/model/core/config/README.md`, `src/hscaffold/model/core/config/personal/exception/__init__.py`, `src/hscaffold/model/core/config/personal/exception/personal_settings_exceptions.py`, `src/hscaffold/model/core/config/personal/method/__init__.py`, `src/hscaffold/model/core/config/personal/method/exception/__init__.py`, `src/hscaffold/model/core/config/personal/method/exception/personal_method_exceptions.py`, `src/hscaffold/model/core/config/personal/method/method.py`, `src/hscaffold/model/core/config/personal/settings.py`, `src/hscaffold/model/core/config/personal/variant/__init__.py`, `src/hscaffold/model/core/config/personal/variant/brief/__init__.py`, `src/hscaffold/model/core/config/personal/variant/brief/brief.py`, `src/hscaffold/model/core/config/personal/variant/brief/exception/__init__.py`, `src/hscaffold/model/core/config/personal/variant/brief/exception/variant_brief_exceptions.py`, `src/hscaffold/model/core/config/personal/variant/enums.py`, `src/hscaffold/model/core/config/personal/variant/exception/__init__.py`, `src/hscaffold/model/core/config/personal/variant/exception/personal_variant_exceptions.py`, `src/hscaffold/model/core/config/personal/variant/part/__init__.py`, `src/hscaffold/model/core/config/personal/variant/part/exception/__init__.py`, `src/hscaffold/model/core/config/personal/variant/part/exception/variant_part_exceptions.py`, `src/hscaffold/model/core/config/personal/variant/part/part.py`, `src/hscaffold/model/core/config/personal/variant/variant.py`, `src/hscaffold/module/ticket/README.md`, `src/hscaffold/module/ticket/pack/selection/selection.py`, `src/hscaffold/module/ticket/plan/approval/gate.py`, `src/hscaffold/module/ticket/plan/document/document.py`, `src/hscaffold/module/ticket/plan/planning.py`, `src/hscaffold/module/ticket/plan/variant/__init__.py`, `src/hscaffold/module/ticket/plan/variant/eligibility/__init__.py`, `src/hscaffold/module/ticket/plan/variant/eligibility/eligibility.py`, `src/hscaffold/module/ticket/plan/variant/exception/__init__.py`, `src/hscaffold/module/ticket/plan/variant/exception/personal_variant_errors.py`, `src/hscaffold/module/ticket/plan/variant/guard/__init__.py`, `src/hscaffold/module/ticket/plan/variant/guard/guard.py`, `src/hscaffold/module/ticket/plan/variant/section/__init__.py`, `src/hscaffold/module/ticket/plan/variant/section/section.py`, `src/hscaffold/module/ticket/plan/variant/variant.py`, `tests/core/config/people/settings/test_record.py`, `tests/engine/orchestrator/run/agent/request/test_brief.py`, `tests/model/core/config/personal/method/test_method.py`, `tests/model/core/config/personal/test_settings.py`, `tests/model/core/config/personal/variant/brief/test_brief.py`, `tests/model/core/config/personal/variant/part/test_part.py`, `tests/model/core/config/personal/variant/test_enums.py`, `tests/model/core/config/personal/variant/test_variant.py`, `tests/module/ticket/pack/selection/selection/personal/test_personal.py`, `tests/module/ticket/plan/approval/test_variant.py`, `tests/module/ticket/plan/document/test_file.py`, `tests/module/ticket/plan/document/test_view.py`, `tests/module/ticket/plan/document/variant/test_variant.py`, `tests/module/ticket/plan/planning/test_plan.py`, `tests/module/ticket/plan/planning/variant/test_variant.py`, `tests/module/ticket/plan/variant/eligibility/test_eligibility.py`, `tests/module/ticket/plan/variant/guard/test_guard.py`, `tests/module/ticket/plan/variant/helpers.py`, `tests/module/ticket/plan/variant/scenario/helpers.py`, `tests/module/ticket/plan/variant/scenario/test_people.py`, `tests/module/ticket/plan/variant/section/test_section.py`, `tests/module/ticket/plan/variant/test_variant.py`

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `docs/technical/configuration.md` | T9.42 |
| `docs/technical/interfaces/ai-tool.md` | T9.42 |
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

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/command/board/schedule.py, src/hscaffold/conf/templates/adapter/ai/command/board-babysit.md, src/hscaffold/conf/templates/adapter/ai/command/board-schedule.md, src/hscaffold/conf/templates/adapter/ai/command/board-watch.md, src/hscaffold/module/board/schedule, src/hscaffold/module/rule/hook, tests/module/board/schedule). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

- None: every such folder holds fewer than 4 Python files.

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T9.30

Commits on `origin/develop`: `ea393dadb` T9.30: The desktop capabilities of the adapters and the notification sink.

- `hscaffold.core.credential.store`: class `CredentialStore`
  - `SERVICE: ClassVar[str]`
  - `SET_COMMAND: ClassVar[str]`
  - `STORED: ClassVar[str]`
  - `SHOWN: ClassVar[str]`
  - `REMOVED: ClassVar[str]`
  - `NOTHING_TO_REMOVE: ClassVar[str]`
  - `def __init__(self, environment: Optional[Mapping[str, str]]=None, backend: Optional[KeyringBackend]=None, masks: Optional[Sequence[SecretMask]]=None, console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) -> None`
  - `def read_token(self, name: CredentialName) -> CredentialToken`
  - `def read_entry(self, key: str) -> str`
  - `def save_token(self, name: CredentialName, token: str) -> None`
  - `def delete_token(self, name: CredentialName) -> bool`
  - `def set_token(self, name: CredentialName, token: str) -> None`
  - `def show_token(self, name: CredentialName) -> None`
  - `def remove_token(self, name: CredentialName) -> None`
- `hscaffold.core.terminal.progress.report`: class `ProgressReportPrinter`
  - `NOT_KNOWN: ClassVar[str]`
  - `TERMINAL_WIDTH_COLS_MIN: ClassVar[int]`
  - `DOING_WIDTH_CHARS: ClassVar[int]`
  - `REPORT_WIDTH_COLS: ClassVar[int]`
  - `GIB_BYTES: ClassVar[int]`
  - `STATE_KINDS: ClassVar[Dict[AgentLineState, LineKind]]`
  - `STOPPED_WORD: ClassVar[str]`
  - `REACH_LINE: ClassVar[str]`
  - `def __init__(self, console: TerminalConsole, logger: Optional[Logger]=None) -> None`
  - `def lines(self, report: ProgressReport) -> List[str]`
  - `def print_report(self, report: ProgressReport) -> None`
- `hscaffold.engine.orchestrator.notify.exception`: re-exports `SENotifyError`, `SENotifyLedgerUnreadableError`, `SENotifySinkFailedError`
- `hscaffold.engine.orchestrator.notify.exception.notify_errors`: class `SENotifyError(SEError)`; class `SENotifyLedgerUnreadableError(SENotifyError)`; class `SENotifySinkFailedError(SENotifyError)`
- `hscaffold.engine.orchestrator.notify.ledger.ledger`: class `NotifyLedgerFile`
  - `GIT_NAME: ClassVar[str]`
  - `GIT_DIR_PREFIX: ClassVar[str]`
  - `PARTS: ClassVar[Tuple[str, ...]]`
  - `TEMPORARY_SUFFIX: ClassVar[str]`
  - `def __init__(self, root: Path, logger: Optional[Logger]=None) -> None`
  - `def path(self) -> Path`
  - `def read(self) -> NotifyLedger`
  - `def write(self, ledger: NotifyLedger) -> None`
- `hscaffold.engine.orchestrator.notify.notification.notification`: class `NotificationBuilder`
  - `SUMMARIES: ClassVar[Dict[NotifyEvent, str]]`
  - `SKILLS: ClassVar[Dict[NotifyEvent, str]]`
  - `NO_TICKET: ClassVar[str]`
  - `NO_TOOL: ClassVar[str]`
  - `ID_LENGTH: ClassVar[int]`
  - `def __init__(self, clock: Optional[Callable[[], datetime]]=None, logger: Optional[Logger]=None) -> None`
  - `def build(self, event: NotifyEvent, project: str, ticket: Optional[str]=None, pull_request: Optional[int]=None, address: Optional[str]=None, profile: Optional[DesktopProfile]=None, moment: str='', tool: str='') -> Notification`
- `hscaffold.engine.orchestrator.notify.notify`: class `Notifier`
  - `def __init__(self, root: Path, config: Optional[OrchestratorNotifyConfig]=None, ledger: Optional[NotifyLedgerFile]=None, sinks: Optional[List[NotifySink]]=None, logger: Optional[Logger]=None) -> None`
  - `async def send(self, notification: Notification) -> List[str]`
- `hscaffold.engine.orchestrator.notify.sink.command.command`: class `CommandSink(NotifySink)`
  - `def __init__(self, config: NotifySinkConfig, timeout_s: float=OrchestratorNotifyConfig.TIMEOUT_S, logger: Optional[Logger]=None) -> None`
  - `async def deliver(self, notification: Notification) -> None`
- `hscaffold.engine.orchestrator.notify.sink.command.run.factory.factory`: class `CommandSinkRunFactory(RunnableFactory[CommandSinkRun])`
  - `def __init__(self, arguments: List[str], timeout_s: float, logger: Optional[Logger]=None) -> None`
  - `def create(self) -> CommandSinkRun`
- `hscaffold.engine.orchestrator.notify.sink.command.run.run`: class `CommandSinkRun(AsyncRunnable)`
  - `def __init__(self, arguments: List[str], timeout_s: float, logger: Optional[Logger]=None) -> None`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`
- `hscaffold.engine.orchestrator.notify.sink.sink`: class `NotifySink(ABC)`
  - `def __init__(self, config: NotifySinkConfig, logger: Optional[Logger]=None) -> None`
  - `def accepts(self, event: NotifyEvent) -> bool`
  - `async def deliver(self, notification: Notification) -> None`
- `hscaffold.engine.orchestrator.notify.sink.webhook.webhook`: class `WebhookSink(NotifySink)`
  - `ALLOWED_SCHEMES: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, config: NotifySinkConfig, store: Optional[CredentialStore]=None, timeout_s: float=OrchestratorNotifyConfig.TIMEOUT_S, logger: Optional[Logger]=None) -> None`
  - `async def deliver(self, notification: Notification) -> None`
- `hscaffold.engine.orchestrator.reach.reach`: class `TicketReachBuilder`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def build(self, ticket: str, skill: str, profile: Optional[DesktopProfile]=None, pull_request: Optional[int]=None, address: Optional[str]=None) -> Optional[TicketReach]`
- `hscaffold.engine.orchestrator.run.progress.progress`: class `ProgressReporter`
  - `REACH_SKILL: ClassVar[str]`
  - `def __init__(self, source: ProgressSource, meter: MachineMeter, printer: ProgressReportPrinter, config: Optional[OrchestratorConfig]=None, clock: Optional[Callable[[], float]]=None, judge: Optional[AgentStateJudge]=None, profile: Optional[DesktopProfile]=None, logger: Optional[Logger]=None) -> None`
  - `def arm(self) -> None`
  - `def build_report(self) -> ProgressReport`
  - `def report_now(self) -> ProgressReport`
  - `def tick(self) -> bool`
- `hscaffold.extension.adapter.ai.claude.claude`: class `ClaudeCodeAdapter(AiToolAdapter[ClaudeCodeOutputReader])`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `EXECUTABLE: ClassVar[str]`
  - `CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]]`
  - `CATALOG_PROVIDER: ClassVar[Optional[str]]`
  - `REASONING_ARGUMENTS: ClassVar[Tuple[str, ...]]`
  - `TURN_ARGUMENTS: ClassVar[Tuple[str, ...]]`
  - `INVOCATION_SETTING: ClassVar[Optional[Tuple[str, str]]]`
  - `SKILL_DESCRIPTION_MAX: ClassVar[Optional[int]]`
  - `QUESTION_SKILL_TEMPLATE: ClassVar[str]`
  - `QUESTION_TOOL_NOTE: ClassVar[str]`
  - `TEMPLATE_PREFIX: ClassVar[str]`
  - `GLOBAL_ROOT: ClassVar[Optional[str]]`
  - `GLOBAL_FOLDER: ClassVar[str]`
  - `INSTRUCTIONS_FILE: ClassVar[str]`
  - `SETTINGS_PATH: ClassVar[str]`
  - `CI_SETTINGS_PATH: ClassVar[str]`
  - `MCP_PATH: ClassVar[str]`
  - `MCP_NAME: ClassVar[str]`
  - `LOCAL_SETTINGS_PATH: ClassVar[str]`
  - `WORKTREES_FOLDER: ClassVar[str]`
  - `READ_ONLY_ALLOW: ClassVar[Tuple[str, ...]]`
  - `WIDE_ALLOW_PATTERNS: ClassVar[Tuple[str, ...]]`
  - `CI_DENY: ClassVar[Tuple[str, ...]]`
  - `GUARD_ROLE_HOOK: ClassVar[str]`
  - `RULE_INDEX_NAME: ClassVar[str]`
  - `PROJECT_KINDS: ClassVar[Tuple[FileKind, ...]]`
  - `GLOBAL_KINDS: ClassVar[Tuple[FileKind, ...]]`
  - `HOOK_EVENTS: ClassVar[Dict[str, str]]`
  - `HOOK_COMMAND_PREFIX: ClassVar[str]`
  - `TOOL_NAMES: ClassVar[Dict[AgentTool, Tuple[str, ...]]]`
  - `OUTPUT_FORMAT: ClassVar[str]`
  - `FORBIDDEN_ACTIONS: ClassVar[Tuple[str, ...]]`
  - `TOOL_FOLDERS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]]`
  - `FOLDER_EXCEPTIONS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]]`
  - `KEY_MANAGED_PATHS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]]`
  - `INSTRUCTION_PATHS: ClassVar[Tuple[str, ...]]`
  - `LACKS: ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]]`
  - `DESKTOP_LACKS: ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]]`
  - `def __init__(self, executable: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def rule_layout(self) -> Optional[RuleLayout]`
  - `def instruction_reader(self) -> Optional[InstructionReader]`
  - `def hook_mapping(self) -> Optional[HookMapping]`
  - `def desktop_profile(self) -> DesktopProfile`
  - `def templates(self) -> List[Template]`
  - `def settings_problems(self, settings: Dict[str, JsonValue]) -> List[str]`
  - `def finish_file(self, spec: FileSpec, text: str) -> str`
  - `def scope_folder(self, scope: AiToolScope, project_root: Path, home_root: Path) -> Path`
  - `def file_in_force(self, kind: FileKind, name: str, project_root: Path, home_root: Path) -> Optional[Path]`
- `hscaffold.extension.adapter.ai.claude.hook.mapping`: class `ClaudeCodeHookMapping(HookMapping)`
  - `TOOL_ID: ClassVar[str]`
  - `WIRINGS: ClassVar[Dict[HookName, Tuple[str, Optional[str]]]]`
- `hscaffold.extension.adapter.ai.codex.codex`: class `CodexAdapter(AiToolAdapter[CodexOutputReader])`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `EXECUTABLE: ClassVar[str]`
  - `CATALOG_PROVIDER: ClassVar[Optional[str]]`
  - `REASONING_ARGUMENTS: ClassVar[Tuple[str, ...]]`
  - `TURN_ARGUMENTS: ClassVar[Tuple[str, ...]]`
  - `CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]]`
  - `TEMPLATE_PREFIX: ClassVar[str]`
  - `PROJECT_KINDS: ClassVar[Tuple[FileKind, ...]]`
  - `INSTRUCTIONS_FILE: ClassVar[str]`
  - `CONFIG_FILE: ClassVar[str]`
  - `HOOKS_FILE: ClassVar[str]`
  - `AGENTS_FOLDER: ClassVar[str]`
  - `SKILLS_FOLDER: ClassVar[str]`
  - `RULES_FOLDER: ClassVar[str]`
  - `RULES_NAME: ClassVar[str]`
  - `TOOL_FOLDERS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]]`
  - `KEY_MANAGED_PATHS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]]`
- … 312 more line(s) left out: read the files above.

### T9.32

Commits on `origin/develop`: `4bcf4273f` T9.32: The pull request watch, its status and the sorting of comments.

- `hscaffold.command.board.babysit.babysit`: class `BabysitCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def register(self, app: typer.Typer) -> None`
  - `def babysit(self, ctx: typer.Context) -> None`
- `hscaffold.command.board.board`: class `BoardCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def register(self, app: typer.Typer) -> None`
- `hscaffold.command.board.watch.watch`: class `WatchCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `JSON_HELP: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def register(self, app: typer.Typer) -> None`
  - `def watch(self, ctx: typer.Context, as_json: Annotated[bool, typer.Option('--json', help=WatchCommand.JSON_HELP)]=False) -> None`
- `hscaffold.model.core.config.board.config`: class `BoardConfig(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `close_done: bool`
  - `watch: Optional[BoardWatchConfig]`
  - `def serialize_section(self, handler: SerializerFunctionWrapHandler) -> Dict[str, JsonValue]`
  - `@property def effective_watch(self) -> BoardWatchConfig`
- `hscaffold.model.core.config.board.exception`: re-exports `SEBoardConfigInvalidCloseDone`, `SEBoardConfigInvalidWatch`, `SEInvalidBoardConfigException`
- `hscaffold.model.core.config.board.exception.board_config_exceptions`: class `SEInvalidBoardConfigException(SEInvalidModelException)`; class `SEBoardConfigInvalidCloseDone(SEInvalidBoardConfigException)`; class `SEBoardConfigInvalidWatch(SEInvalidBoardConfigException)`
- `hscaffold.model.core.config.board.watch.exception`: re-exports `SEBoardWatchConfigInvalidMaxComments`, `SEBoardWatchConfigInvalidMaxFiles`, `SEBoardWatchConfigInvalidMaxLines`, `SEBoardWatchConfigInvalidReviewBots`, `SEInvalidBoardWatchConfigException`
- `hscaffold.model.core.config.board.watch.exception.board_watch_config_exceptions`: class `SEInvalidBoardWatchConfigException(SEInvalidHarnessConfigException)`; class `SEBoardWatchConfigInvalidMaxComments(SEInvalidBoardWatchConfigException)`; class `SEBoardWatchConfigInvalidMaxFiles(SEInvalidBoardWatchConfigException)`; class `SEBoardWatchConfigInvalidMaxLines(SEInvalidBoardWatchConfigException)`; class `SEBoardWatchConfigInvalidReviewBots(SEInvalidBoardWatchConfigException)`
- `hscaffold.model.core.config.board.watch.watch`: class `BoardWatchConfig(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `MAX_COMMENTS_MIN: ClassVar[int]`
  - `MAX_COMMENTS_MAX: ClassVar[int]`
  - `MAX_FILES_MIN: ClassVar[int]`
  - `MAX_FILES_MAX: ClassVar[int]`
  - `MAX_LINES_MIN: ClassVar[int]`
  - `MAX_LINES_MAX: ClassVar[int]`
  - `review_bots: List[str]`
  - `max_comments: int`
  - `max_files: int`
  - `max_lines: int`
- `hscaffold.model.module.board.watch.catalog.catalog`: class `BoardWatchCatalog(BaseModel)`
  - `LIST_EXCEPTIONS: ClassVar[Dict[str, Type[SEInvalidBoardWatchCatalogException]]]`
  - `own_marker: str`
  - `protected_paths: List[str]`
  - `protected_names: List[str]`
  - `reserved_words: List[str]`
  - `reasons: Dict[WatchReason, str]`
  - `def reason(self, key: WatchReason) -> str`
- `hscaffold.model.module.board.watch.catalog.enums`: class `WatchReason(StrEnum)`
- `hscaffold.model.module.board.watch.catalog.exception`: re-exports `SEBoardWatchCatalogInvalidOwnMarker`, `SEBoardWatchCatalogInvalidProtectedNames`, `SEBoardWatchCatalogInvalidProtectedPaths`, `SEBoardWatchCatalogInvalidReasons`, `SEBoardWatchCatalogInvalidReservedWords`, `SEBoardWatchCatalogMissingReason`, `SEInvalidBoardWatchCatalogException`
- `hscaffold.model.module.board.watch.catalog.exception.board_watch_catalog_exceptions`: class `SEInvalidBoardWatchCatalogException(SEInvalidModelException)`; class `SEBoardWatchCatalogInvalidOwnMarker(SEInvalidBoardWatchCatalogException)`; class `SEBoardWatchCatalogInvalidProtectedNames(SEInvalidBoardWatchCatalogException)`; class `SEBoardWatchCatalogInvalidProtectedPaths(SEInvalidBoardWatchCatalogException)`; class `SEBoardWatchCatalogInvalidReasons(SEInvalidBoardWatchCatalogException)`; class `SEBoardWatchCatalogInvalidReservedWords(SEInvalidBoardWatchCatalogException)`; class `SEBoardWatchCatalogMissingReason(SEInvalidBoardWatchCatalogException)`
- `hscaffold.model.module.board.watch.classification.classification`: class `CommentClassification(BaseModel)`
  - `verdict: ClassifierVerdict`
  - `reason: ClassifierReason`
- `hscaffold.model.module.board.watch.classification.enums`: class `ClassifierReason(StrEnum)`; class `ClassifierVerdict(StrEnum)`
- `hscaffold.model.module.board.watch.classification.exception`: re-exports `SECommentClassificationInvalidReason`, `SECommentClassificationInvalidVerdict`, `SECommentClassificationReasonMismatch`, `SEInvalidCommentClassificationException`
- `hscaffold.model.module.board.watch.classification.exception.comment_classification_exceptions`: class `SEInvalidCommentClassificationException(SEInvalidModelException)`; class `SECommentClassificationInvalidReason(SEInvalidCommentClassificationException)`; class `SECommentClassificationInvalidVerdict(SEInvalidCommentClassificationException)`; class `SECommentClassificationReasonMismatch(SEInvalidCommentClassificationException)`
- `hscaffold.model.module.board.watch.comment.comment`: class `WatchedComment(BaseModel)`
  - `LINE_MIN: ClassVar[int]`
  - `BODY_SHA_PATTERN: ClassVar[str]`
  - `FIX_SHA_PATTERN: ClassVar[str]`
  - `id: str`
  - `author: str`
  - `allowed: bool`
  - `path: Optional[str]`
  - `line: Optional[int]`
  - `body_sha: str`
  - `verdict: Optional[CommentVerdict]`
  - `reason: str`
  - `outcome: CommentOutcome`
  - `fix_sha: Optional[str]`
- `hscaffold.model.module.board.watch.comment.exception`: re-exports `SEInvalidWatchedCommentException`, `SEWatchedCommentInvalidAllowed`, `SEWatchedCommentInvalidAuthor`, `SEWatchedCommentInvalidBodySha`, `SEWatchedCommentInvalidFixSha`, `SEWatchedCommentInvalidId`, `SEWatchedCommentInvalidLine`, `SEWatchedCommentInvalidOutcome`, `SEWatchedCommentInvalidPath`, `SEWatchedCommentInvalidReason`, `SEWatchedCommentInvalidVerdict`, `SEWatchedCommentLineWithoutPath`, `SEWatchedCommentVerdictMissing`
- `hscaffold.model.module.board.watch.comment.exception.watched_comment_exceptions`: class `SEInvalidWatchedCommentException(SEInvalidModelException)`; class `SEWatchedCommentInvalidAllowed(SEInvalidWatchedCommentException)`; class `SEWatchedCommentInvalidAuthor(SEInvalidWatchedCommentException)`; class `SEWatchedCommentInvalidBodySha(SEInvalidWatchedCommentException)`; class `SEWatchedCommentInvalidFixSha(SEInvalidWatchedCommentException)`; class `SEWatchedCommentInvalidId(SEInvalidWatchedCommentException)`; class `SEWatchedCommentInvalidLine(SEInvalidWatchedCommentException)`; class `SEWatchedCommentInvalidOutcome(SEInvalidWatchedCommentException)`; class `SEWatchedCommentInvalidPath(SEInvalidWatchedCommentException)`; class `SEWatchedCommentInvalidReason(SEInvalidWatchedCommentException)`; class `SEWatchedCommentInvalidVerdict(SEInvalidWatchedCommentException)`; class `SEWatchedCommentLineWithoutPath(SEInvalidWatchedCommentException)`; class `SEWatchedCommentVerdictMissing(SEInvalidWatchedCommentException)`
- `hscaffold.model.module.board.watch.enums`: class `CommentOutcome(StrEnum)`; class `CommentVerdict(StrEnum)`; class `MergeStatus(StrEnum)`; class `RoundGate(StrEnum)`
- `hscaffold.model.module.board.watch.exception`: re-exports `SEInvalidPullRequestWatchException`, `SEPullRequestWatchDuplicateComment`, `SEPullRequestWatchInvalidAutomerge`, `SEPullRequestWatchInvalidBase`, `SEPullRequestWatchInvalidChecks`, `SEPullRequestWatchInvalidComments`, `SEPullRequestWatchInvalidDraft`, `SEPullRequestWatchInvalidFailedChecks`, `SEPullRequestWatchInvalidHead`, `SEPullRequestWatchInvalidHeadSha`, `SEPullRequestWatchInvalidMerge`, `SEPullRequestWatchInvalidNumber`, `SEPullRequestWatchInvalidReadAt`, `SEPullRequestWatchInvalidReview`, `SEPullRequestWatchInvalidRound`, `SEPullRequestWatchInvalidTicket`, `SEPullRequestWatchInvalidTitle`, `SEPullRequestWatchInvalidUrl`, `SEPullRequestWatchRoundUnknownComment`
- `hscaffold.model.module.board.watch.exception.pull_request_watch_exceptions`: class `SEInvalidPullRequestWatchException(SEInvalidModelException)`; class `SEPullRequestWatchDuplicateComment(SEInvalidPullRequestWatchException)`; class `SEPullRequestWatchInvalidAutomerge(SEInvalidPullRequestWatchException)`; class `SEPullRequestWatchInvalidBase(SEInvalidPullRequestWatchException)`; class `SEPullRequestWatchInvalidChecks(SEInvalidPullRequestWatchException)`; class `SEPullRequestWatchInvalidComments(SEInvalidPullRequestWatchException)`; class `SEPullRequestWatchInvalidDraft(SEInvalidPullRequestWatchException)`; class `SEPullRequestWatchInvalidFailedChecks(SEInvalidPullRequestWatchException)`; class `SEPullRequestWatchInvalidHead(SEInvalidPullRequestWatchException)`; class `SEPullRequestWatchInvalidHeadSha(SEInvalidPullRequestWatchException)`; class `SEPullRequestWatchInvalidMerge(SEInvalidPullRequestWatchException)`; class `SEPullRequestWatchInvalidNumber(SEInvalidPullRequestWatchException)`; class `SEPullRequestWatchInvalidReadAt(SEInvalidPullRequestWatchException)`; class `SEPullRequestWatchInvalidReview(SEInvalidPullRequestWatchException)`; class `SEPullRequestWatchInvalidRound(SEInvalidPullRequestWatchException)`; class `SEPullRequestWatchInvalidTicket(SEInvalidPullRequestWatchException)`; class `SEPullRequestWatchInvalidTitle(SEInvalidPullRequestWatchException)`; class `SEPullRequestWatchInvalidUrl(SEInvalidPullRequestWatchException)`; class `SEPullRequestWatchRoundUnknownComment(SEInvalidPullRequestWatchException)`
- `hscaffold.model.module.board.watch.round.exception`: re-exports `SEFixRoundInvalidComments`, `SEFixRoundInvalidGate`, `SEFixRoundInvalidId`, `SEFixRoundInvalidQaRun`, `SEFixRoundInvalidReason`, `SEInvalidFixRoundException`
- `hscaffold.model.module.board.watch.round.exception.fix_round_exceptions`: class `SEInvalidFixRoundException(SEInvalidModelException)`; class `SEFixRoundInvalidComments(SEInvalidFixRoundException)`; class `SEFixRoundInvalidGate(SEInvalidFixRoundException)`; class `SEFixRoundInvalidId(SEInvalidFixRoundException)`; class `SEFixRoundInvalidQaRun(SEInvalidFixRoundException)`; class `SEFixRoundInvalidReason(SEInvalidFixRoundException)`
- `hscaffold.model.module.board.watch.round.round`: class `FixRound(BaseModel)`
  - `ID_PATTERN: ClassVar[str]`
  - `id: str`
  - `comments: List[str]`
  - `gate: RoundGate`
  - `reason: Optional[str]`
  - `qa_run: Optional[str]`
- `hscaffold.model.module.board.watch.table.exception`: re-exports `SEInvalidWatchTableException`, `SEWatchTableInvalidClosed`, `SEWatchTableInvalidHeld`, `SEWatchTableInvalidReachable`, `SEWatchTableInvalidSetAside`, `SEWatchTableInvalidWatches`
- `hscaffold.model.module.board.watch.table.exception.watch_table_exceptions`: class `SEInvalidWatchTableException(SEInvalidModelException)`; class `SEWatchTableInvalidClosed(SEInvalidWatchTableException)`; class `SEWatchTableInvalidHeld(SEInvalidWatchTableException)`; class `SEWatchTableInvalidReachable(SEInvalidWatchTableException)`; class `SEWatchTableInvalidSetAside(SEInvalidWatchTableException)`; class `SEWatchTableInvalidWatches(SEInvalidWatchTableException)`
- `hscaffold.model.module.board.watch.table.table`: class `WatchTable(BaseModel)`
  - `watches: List[PullRequestWatch]`
  - `closed: List[int]`
  - `set_aside: List[str]`
  - `held: List[str]`
  - `reachable: bool`
- `hscaffold.model.module.board.watch.watch`: class `PullRequestWatch(BaseModel)`
  - `NUMBER_MIN: ClassVar[int]`
  - `TICKET_PATTERN: ClassVar[str]`
  - `SHA_PATTERN: ClassVar[str]`
  - `number: int`
  - `url: str`
  - `title: Optional[str]`
  - `ticket: Optional[str]`
  - `head: str`
  - `base: str`
  - `head_sha: Optional[str]`
  - `draft: bool`
  - `automerge: bool`
  - `checks: CheckState`
  - `failed_checks: List[str]`
  - `review: ReviewState`
  - `merge: MergeStatus`
  - `comments: List[WatchedComment]`
  - `round: Optional[FixRound]`
  - `read_at: datetime`
  - `def comment(self, comment_id: str) -> Optional[WatchedComment]`
- `hscaffold.model.module.mcp.argument.argument`: class `McpToolArguments(BaseModel)`
  - `TICKET_PATTERN: ClassVar[str]`
  - `PHASE_PATTERN: ClassVar[str]`
  - `ticket: Optional[str]`
  - `phase: Optional[str]`
  - `scope: Optional[AiToolScope]`
  - `refresh: Optional[bool]`
- `hscaffold.model.module.mcp.argument.exception`: re-exports `SEInvalidMcpToolArgumentsException`, `SEMcpToolArgumentsInvalidPhase`, `SEMcpToolArgumentsInvalidRefresh`, `SEMcpToolArgumentsInvalidScope`, `SEMcpToolArgumentsInvalidTicket`
- `hscaffold.model.module.mcp.argument.exception.mcp_tool_arguments_exceptions`: class `SEInvalidMcpToolArgumentsException(SEInvalidModelException)`; class `SEMcpToolArgumentsInvalidPhase(SEInvalidMcpToolArgumentsException)`; class `SEMcpToolArgumentsInvalidRefresh(SEInvalidMcpToolArgumentsException)`; class `SEMcpToolArgumentsInvalidScope(SEInvalidMcpToolArgumentsException)`; class `SEMcpToolArgumentsInvalidTicket(SEInvalidMcpToolArgumentsException)`
- `hscaffold.model.module.mcp.catalog.entry.enums`: class `McpOperation(StrEnum)`
- `hscaffold.module.board.watch.bound.bound`: class `CommentBounds`
  - `def __init__(self, catalog: BoardWatchCatalog, logger: Optional[Logger]=None) -> None`
  - `def target(self, comment: ReviewComment, files: Sequence[str]) -> Optional[str]`
  - `def failed(self, comment: ReviewComment, files: Optional[Sequence[str]]) -> Optional[WatchReason]`
- `hscaffold.module.board.watch.catalog.catalog`: class `BoardWatchCatalogSection`
  - `SECTION: ClassVar[str]`
  - `def __init__(self, config: Optional[AppConfigFile]=None, logger: Optional[Logger]=None) -> None`
  - `def read(self) -> BoardWatchCatalog`
- `hscaffold.module.board.watch.classifier.classifier`: class `CommentClassifier`
  - `KIND: ClassVar[AgentKind]`
  - `TEMPLATE: ClassVar[str]`
  - `COMMAND: ClassVar[str]`
  - `TASK: ClassVar[str]`
  - `SOURCE: ClassVar[str]`
  - `def __init__(self, config: HarnessConfig, project: Path, renderer: Optional[BriefRenderer]=None, logger: Optional[Logger]=None) -> None`
  - `def source(self, number: int, comment: ReviewComment) -> str`
  - `def brief(self, watch: PullRequestWatch, comment: ReviewComment, files: Sequence[str]) -> str`
  - `async def classify(self, watch: PullRequestWatch, comment: ReviewComment, files: Sequence[str]) -> CommentClassification`
- `hscaffold.module.board.watch.diff.diff`: class `PullRequestFiles`
  - `GIT_TIMEOUT_S: ClassVar[int]`
  - `REMOTE: ClassVar[str]`
  - `def __init__(self, root: Path, logger: Optional[Logger]=None) -> None`
  - `async def changed(self, base: str, head_sha: Optional[str]) -> Optional[List[str]]`
- … 86 more line(s) left out: read the files above.

## 📥 Importers of the public names of the ticket's areas

A task that renames, moves, removes or changes the signature of one of these names lists it in `changes`, and every file below it has an owner task: `check_plan.py` refuses the plan otherwise (TKT-3, TKT-4).

- `hscaffold.module.rule.hook.check.check.CheckTouchedHook` (`src/hscaffold/module/rule/hook/check/check.py`): `src/hscaffold/module/rule/hook/flow.py`, `tests/e2e/parity/hook/test_hook.py`, `tests/module/rule/hook/check/other/test_other.py`, `tests/module/rule/hook/check/test_change.py`, `tests/module/rule/hook/check/test_round.py`, `tests/module/rule/hook/check/test_slot.py`, `tests/module/rule/hook/check/test_touched.py`, `tests/module/rule/hook/guard/test_guard.py`
- `hscaffold.module.rule.hook.check.failure.failure.FailureClassifier` (`src/hscaffold/module/rule/hook/check/failure/failure.py`): `src/hscaffold/module/rule/hook/check/check.py`, `tests/module/rule/hook/check/failure/test_failure.py`
- `hscaffold.module.rule.hook.check.failure.owner.owner.FailureOwnersReader` (`src/hscaffold/module/rule/hook/check/failure/owner/owner.py`): `src/hscaffold/module/rule/hook/check/check.py`, `tests/module/rule/hook/check/failure/owner/test_owner.py`
- `hscaffold.module.rule.hook.exception.hook_errors.SEHookError` (`src/hscaffold/module/rule/hook/exception/hook_errors.py`): `src/hscaffold/module/rule/hook/exception/__init__.py`, `tests/module/rule/hook/exception/test_hook_errors.py`
- `hscaffold.module.rule.hook.exception.hook_errors.SEHookEventUnreadableError` (`src/hscaffold/module/rule/hook/exception/hook_errors.py`): `src/hscaffold/module/rule/hook/exception/__init__.py`, `src/hscaffold/module/rule/hook/flow.py`, `tests/module/rule/hook/exception/test_hook_errors.py`, `tests/module/rule/hook/test_event.py`
- `hscaffold.module.rule.hook.exception.hook_errors.SEHookSetUnreadableError` (`src/hscaffold/module/rule/hook/exception/hook_errors.py`): `src/hscaffold/module/rule/hook/exception/__init__.py`, `src/hscaffold/module/rule/hook/set/set.py`, `tests/module/rule/hook/exception/test_hook_errors.py`, `tests/module/rule/hook/set/test_file.py`
- `hscaffold.module.rule.hook.exception.hook_errors.SEHookTimeoutError` (`src/hscaffold/module/rule/hook/exception/hook_errors.py`): `src/hscaffold/module/rule/hook/exception/__init__.py`, `src/hscaffold/module/rule/hook/flow.py`, `tests/module/rule/hook/exception/test_hook_errors.py`
- `hscaffold.module.rule.hook.exception.hook_errors.SEHookUnknownError` (`src/hscaffold/module/rule/hook/exception/hook_errors.py`): `src/hscaffold/module/rule/hook/exception/__init__.py`, `src/hscaffold/module/rule/hook/flow.py`, `tests/module/rule/hook/exception/test_hook_errors.py`, `tests/module/rule/hook/test_flow.py`
- `hscaffold.module.rule.hook.flow.HookFlow` (`src/hscaffold/module/rule/hook/flow.py`): `src/hscaffold/command/rule/hook.py`, `tests/contract/hook/contract.py`, `tests/e2e/parity/git/conftest.py`, `tests/e2e/parity/hook/test_hook.py`, `tests/e2e/parity/team/test_role.py`, `tests/module/rule/hook/test_event.py`, `tests/module/rule/hook/test_flow.py`
- `hscaffold.module.rule.hook.format.format.FormatEditedHook` (`src/hscaffold/module/rule/hook/format/format.py`): `src/hscaffold/module/rule/hook/flow.py`, `src/hscaffold/module/rule/hook/git/commit/commit.py`, `tests/e2e/parity/hook/test_hook.py`, `tests/extension/pack/python/hook/test_set.py`, `tests/extension/pack/typescript/hook/test_set.py`, `tests/module/rule/hook/format/helpers.py`, `tests/module/rule/hook/format/test_edited.py`, `tests/module/rule/hook/guard/test_guard.py`
- `hscaffold.module.rule.hook.git.commit.commit.GitCommitHook` (`src/hscaffold/module/rule/hook/git/commit/commit.py`): `src/hscaffold/module/rule/hook/git/flow/flow.py`, `tests/module/rule/hook/git/commit/test_commit.py`
- `hscaffold.module.rule.hook.git.flow.flow.GitHookFlow` (`src/hscaffold/module/rule/hook/git/flow/flow.py`): `src/hscaffold/command/rule/git/git.py`, `src/hscaffold/command/ticket/ticket.py`, `tests/e2e/parity/git/test_flow.py`, `tests/module/rule/hook/git/flow/test_flow.py`
- `hscaffold.module.rule.hook.git.git.GitHook` (`src/hscaffold/module/rule/hook/git/git.py`): `src/hscaffold/module/rule/hook/git/commit/commit.py`, `src/hscaffold/module/rule/hook/git/flow/flow.py`, `src/hscaffold/module/rule/hook/git/push/push.py`, `tests/module/rule/hook/git/test_git.py`
- `hscaffold.module.rule.hook.git.push.push.GitPushHook` (`src/hscaffold/module/rule/hook/git/push/push.py`): `src/hscaffold/module/rule/hook/git/flow/flow.py`, `tests/module/rule/hook/git/push/test_push.py`
- `hscaffold.module.rule.hook.git.setup.setup.GitHookSetup` (`src/hscaffold/module/rule/hook/git/setup/setup.py`): `src/hscaffold/module/rule/hook/git/flow/flow.py`, `tests/module/rule/hook/git/setup/test_setup.py`
- `hscaffold.module.rule.hook.guard.branch.branch.SyncBranchesHook` (`src/hscaffold/module/rule/hook/guard/branch/branch.py`): `src/hscaffold/module/rule/hook/flow.py`, `tests/e2e/parity/git/test_branch.py`, `tests/module/rule/hook/guard/branch/test_branch.py`
- `hscaffold.module.rule.hook.guard.branch.job.factory.factory.BranchSyncJobFactory` (`src/hscaffold/module/rule/hook/guard/branch/job/factory/factory.py`): `src/hscaffold/module/rule/hook/guard/branch/branch.py`, `tests/module/rule/hook/guard/branch/job/factory/test_factory.py`
- `hscaffold.module.rule.hook.guard.branch.job.job.BranchSyncJob` (`src/hscaffold/module/rule/hook/guard/branch/job/job.py`): `src/hscaffold/module/rule/hook/guard/branch/job/factory/factory.py`, `tests/module/rule/hook/guard/branch/job/factory/test_factory.py`, `tests/module/rule/hook/guard/branch/job/test_job.py`
- `hscaffold.module.rule.hook.guard.confirm.confirm.GuardConfirmHook` (`src/hscaffold/module/rule/hook/guard/confirm/confirm.py`): `src/hscaffold/module/rule/hook/flow.py`, `tests/module/rule/hook/guard/confirm/test_confirm.py`
- `hscaffold.module.rule.hook.guard.git.git.GuardGitHook` (`src/hscaffold/module/rule/hook/guard/git/git.py`): `src/hscaffold/module/rule/hook/flow.py`, `tests/module/rule/hook/guard/git/test_git.py`
- `hscaffold.module.rule.hook.guard.guard.GuardHook` (`src/hscaffold/module/rule/hook/guard/guard.py`): `src/hscaffold/module/rule/hook/guard/confirm/confirm.py`, `src/hscaffold/module/rule/hook/guard/git/git.py`, `src/hscaffold/module/rule/hook/guard/ownership/ownership.py`, `src/hscaffold/module/rule/hook/guard/role/role.py`, `tests/module/rule/hook/guard/stand_in_guard.py`, `tests/module/rule/hook/guard/test_guard.py`
- `hscaffold.module.rule.hook.guard.ownership.ownership.GuardOwnershipHook` (`src/hscaffold/module/rule/hook/guard/ownership/ownership.py`): `src/hscaffold/module/rule/hook/flow.py`, `tests/e2e/parity/hook/test_hook.py`, `tests/e2e/parity/team/test_worker.py`, `tests/module/rule/hook/guard/ownership/test_glob.py`, `tests/module/rule/hook/guard/ownership/test_ownership.py`, `tests/module/ticket/run/integration/test_reading.py`
- `hscaffold.module.rule.hook.guard.role.role.GuardRoleHook` (`src/hscaffold/module/rule/hook/guard/role/role.py`): `src/hscaffold/module/rule/hook/flow.py`, `tests/e2e/parity/team/conftest.py`, `tests/e2e/parity/team/test_role.py`, `tests/module/rule/hook/guard/role/test_role.py`
- `hscaffold.module.rule.hook.guard.shell.shell.ShellCommandReader` (`src/hscaffold/module/rule/hook/guard/shell/shell.py`): `src/hscaffold/module/rule/hook/guard/confirm/confirm.py`, `src/hscaffold/module/rule/hook/guard/git/git.py`, `src/hscaffold/module/rule/hook/guard/role/role.py`, `tests/module/rule/hook/guard/shell/test_shell.py`
- `hscaffold.module.rule.hook.hook.Hook` (`src/hscaffold/module/rule/hook/hook.py`): `src/hscaffold/module/rule/hook/check/check.py`, `src/hscaffold/module/rule/hook/flow.py`, `src/hscaffold/module/rule/hook/format/format.py`, `src/hscaffold/module/rule/hook/guard/branch/branch.py`, `src/hscaffold/module/rule/hook/guard/guard.py`, `src/hscaffold/module/rule/hook/notify/notify.py`, `tests/e2e/parity/hook/test_hook.py`, `tests/module/rule/hook/guard/test_guard.py`, `tests/module/rule/hook/notify/test_notify.py`, `tests/module/rule/hook/stand_in_hook.py`
- `hscaffold.module.rule.hook.notify.notify.NotifyHook` (`src/hscaffold/module/rule/hook/notify/notify.py`): `src/hscaffold/module/rule/hook/flow.py`, `tests/module/rule/hook/notify/test_notify.py`
- `hscaffold.module.rule.hook.set.set.HookSetFile` (`src/hscaffold/module/rule/hook/set/set.py`): `src/hscaffold/module/rule/hook/check/check.py`, `src/hscaffold/module/rule/hook/format/format.py`, `src/hscaffold/module/rule/hook/git/commit/commit.py`, `tests/e2e/parity/hook/test_hook.py`, `tests/extension/pack/generic/test_unchanged.py`, `tests/extension/pack/python/hook/test_set.py`, `tests/extension/pack/typescript/hook/test_set.py`, `tests/module/rule/hook/set/test_file.py`
- `hscaffold.module.rule.hook.tool.tool.HookToolLookup` (`src/hscaffold/module/rule/hook/tool/tool.py`): `src/hscaffold/module/rule/hook/flow.py`, `tests/module/rule/hook/tool/test_tool.py`
