# 🧭 Planner facts: T9.25

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `39c96be54` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T9.30** (open): `docs/manual/f07-rules-and-enforcement.md`, `docs/technical/interfaces/ai-tool.md`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/templates/adapter/ai/claude/settings.json`, `src/hscaffold/core/credential/README.md`, `src/hscaffold/core/credential/store.py`, `src/hscaffold/core/terminal/README.md`, `src/hscaffold/core/terminal/progress/report.py`, `src/hscaffold/engine/orchestrator/README.md`, `src/hscaffold/engine/orchestrator/notify/__init__.py`, `src/hscaffold/engine/orchestrator/notify/exception/__init__.py`, `src/hscaffold/engine/orchestrator/notify/exception/notify_errors.py`, `src/hscaffold/engine/orchestrator/notify/ledger/__init__.py`, `src/hscaffold/engine/orchestrator/notify/ledger/ledger.py`, `src/hscaffold/engine/orchestrator/notify/notification/__init__.py`, `src/hscaffold/engine/orchestrator/notify/notification/notification.py`, `src/hscaffold/engine/orchestrator/notify/notify.py`, `src/hscaffold/engine/orchestrator/notify/sink/__init__.py`, `src/hscaffold/engine/orchestrator/notify/sink/command/__init__.py`, `src/hscaffold/engine/orchestrator/notify/sink/command/command.py`, `src/hscaffold/engine/orchestrator/notify/sink/command/run/__init__.py`, `src/hscaffold/engine/orchestrator/notify/sink/command/run/factory/__init__.py`, `src/hscaffold/engine/orchestrator/notify/sink/command/run/factory/factory.py`, `src/hscaffold/engine/orchestrator/notify/sink/command/run/run.py`, `src/hscaffold/engine/orchestrator/notify/sink/sink.py`, `src/hscaffold/engine/orchestrator/notify/sink/webhook/__init__.py`, `src/hscaffold/engine/orchestrator/notify/sink/webhook/webhook.py`, `src/hscaffold/engine/orchestrator/reach/__init__.py`, `src/hscaffold/engine/orchestrator/reach/reach.py`, `src/hscaffold/engine/orchestrator/run/progress/progress.py`, `src/hscaffold/extension/adapter/ai/README.md`, `src/hscaffold/extension/adapter/ai/claude/README.md`, `src/hscaffold/extension/adapter/ai/claude/claude.py`, `src/hscaffold/extension/adapter/ai/claude/hook/mapping.py`, `src/hscaffold/extension/adapter/ai/codex/README.md`, `src/hscaffold/extension/adapter/ai/codex/codex.py`, `src/hscaffold/extension/adapter/ai/gemini/README.md`, `src/hscaffold/extension/adapter/ai/gemini/gemini.py`, `src/hscaffold/extension/adapter/ai/hook.py`, `src/hscaffold/extension/adapter/ai/tool.py`, `src/hscaffold/model/core/config/README.md`, `src/hscaffold/model/core/config/orchestrator/config.py`, `src/hscaffold/model/core/config/orchestrator/notify/__init__.py`, `src/hscaffold/model/core/config/orchestrator/notify/config.py`, `src/hscaffold/model/core/config/orchestrator/notify/enums.py`, `src/hscaffold/model/core/config/orchestrator/notify/exception/__init__.py`, `src/hscaffold/model/core/config/orchestrator/notify/exception/orchestrator_notify_config_exceptions.py`, `src/hscaffold/model/core/config/orchestrator/notify/sink/__init__.py`, `src/hscaffold/model/core/config/orchestrator/notify/sink/config.py`, `src/hscaffold/model/core/config/orchestrator/notify/sink/exception/__init__.py`, `src/hscaffold/model/core/config/orchestrator/notify/sink/exception/notify_sink_config_exceptions.py`, `src/hscaffold/model/engine/orchestrator/README.md`, `src/hscaffold/model/engine/orchestrator/notify/__init__.py`, `src/hscaffold/model/engine/orchestrator/notify/ledger/__init__.py`, `src/hscaffold/model/engine/orchestrator/notify/ledger/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/notify/ledger/exception/notify_ledger_exceptions.py`, `src/hscaffold/model/engine/orchestrator/notify/ledger/ledger.py`, `src/hscaffold/model/engine/orchestrator/notify/notification/__init__.py`, `src/hscaffold/model/engine/orchestrator/notify/notification/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/notify/notification/exception/notification_exceptions.py`, `src/hscaffold/model/engine/orchestrator/notify/notification/notification.py`, `src/hscaffold/model/engine/orchestrator/reach/__init__.py`, `src/hscaffold/model/engine/orchestrator/reach/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/reach/exception/ticket_reach_exceptions.py`, `src/hscaffold/model/engine/orchestrator/reach/reach.py`, `src/hscaffold/model/engine/orchestrator/run/progress/README.md`, `src/hscaffold/model/engine/orchestrator/run/progress/report/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/progress/report/exception/progress_report_exceptions.py`, `src/hscaffold/model/engine/orchestrator/run/progress/report/report.py`, `src/hscaffold/model/extension/adapter/ai/desktop/__init__.py`, `src/hscaffold/model/extension/adapter/ai/desktop/desktop.py`, `src/hscaffold/model/extension/adapter/ai/desktop/exception/__init__.py`, `src/hscaffold/model/extension/adapter/ai/desktop/exception/desktop_profile_exceptions.py`, `src/hscaffold/model/extension/adapter/ai/enums.py`, `src/hscaffold/model/module/rule/README.md`, `src/hscaffold/model/module/rule/hook/enums.py`, `src/hscaffold/model/module/rule/hook/event/event.py`, `src/hscaffold/module/rule/README.md`, `src/hscaffold/module/rule/hook/flow.py`, `src/hscaffold/module/rule/hook/notify/__init__.py`, `src/hscaffold/module/rule/hook/notify/notify.py`, `src/hscaffold/module/ticket/README.md`, `src/hscaffold/module/ticket/notify/__init__.py`, `src/hscaffold/module/ticket/notify/notify.py`, `src/hscaffold/module/ticket/plan/planning.py`, `src/hscaffold/module/ticket/run/run.py`, `tests/contract/ai/catalog/test_lack.py`, `tests/contract/ai/common/test_lack.py`, `tests/contract/ai/desktop/gap_tool.py`, `tests/contract/ai/desktop/helpers.py`, `tests/contract/ai/desktop/test_desktop.py`, `tests/contract/ai/fake/tool.py`, `tests/contract/ai/opencode/test_lacks.py`, `tests/contract/ai/pack/test_lack.py`, `tests/contract/ai/skill/test_lack.py`, `tests/contract/hook/contract.py`, `tests/contract/hook/recording/claude-code.json`, `tests/core/credential/store/test_entry.py`, `tests/core/terminal/progress/report/test_reach.py`, `tests/engine/orchestrator/notify/failing_sink.py`, `tests/engine/orchestrator/notify/ledger/test_ledger.py`, `tests/engine/orchestrator/notify/notification/test_notification.py`, `tests/engine/orchestrator/notify/recording_sink.py`, `tests/engine/orchestrator/notify/sink/command/run/factory/test_factory.py`, `tests/engine/orchestrator/notify/sink/command/run/test_run.py`, `tests/engine/orchestrator/notify/sink/command/test_command.py`, `tests/engine/orchestrator/notify/sink/stand_in_program.py`, `tests/engine/orchestrator/notify/sink/stand_in_server.py`, `tests/engine/orchestrator/notify/sink/test_sink.py`, `tests/engine/orchestrator/notify/sink/webhook/test_webhook.py`, `tests/engine/orchestrator/notify/test_notify.py`, `tests/engine/orchestrator/reach/test_reach.py`, `tests/engine/orchestrator/run/progress/source/journal/test_journal.py`, `tests/engine/orchestrator/run/progress/test_reach.py`, `tests/extension/adapter/ai/antigravity/test_lacks.py`, `tests/extension/adapter/ai/claude/claude/desktop/test_desktop.py`, `tests/extension/adapter/ai/claude/claude/test_tool.py`, `tests/extension/adapter/ai/claude/hook/test_notify.py`, `tests/extension/adapter/ai/codex/desktop/test_desktop.py`, `tests/extension/adapter/ai/codex/test_lacks.py`, `tests/extension/adapter/ai/cursor/test_headless.py`, `tests/extension/adapter/ai/cursor/test_lacks.py`, `tests/extension/adapter/ai/gemini/test_lacks.py`, `tests/extension/adapter/ai/gemini/test_scopes.py`, `tests/extension/adapter/ai/hook/test_mapping.py`, `tests/extension/adapter/ai/hook/test_notify.py`, `tests/extension/adapter/ai/tool/desktop/test_desktop.py`, `tests/extension/adapter/ai/tool/test_lack.py`, `tests/model/core/config/orchestrator/config/test_notify.py`, `tests/model/core/config/orchestrator/notify/sink/test_config.py`, `tests/model/core/config/orchestrator/notify/test_config.py`, `tests/model/core/config/orchestrator/notify/test_enums.py`, `tests/model/engine/orchestrator/notify/ledger/test_ledger.py`, `tests/model/engine/orchestrator/notify/notification/test_notification.py`, `tests/model/engine/orchestrator/reach/test_reach.py`, `tests/model/engine/orchestrator/run/progress/report/test_report.py`, `tests/model/extension/adapter/ai/desktop/test_desktop.py`, `tests/model/extension/adapter/ai/test_enums.py`, `tests/model/module/rule/hook/event/test_event.py`, `tests/model/module/rule/hook/test_enums.py`, `tests/module/lifecycle/doctor/desktop/test_desktop.py`, `tests/module/lifecycle/doctor/layer/test_layer.py`, `tests/module/rule/hook/notify/stand_in_program.py`, `tests/module/rule/hook/notify/test_notify.py`, `tests/module/rule/hook/test_flow.py`, `tests/module/ticket/notify/stand_in_program.py`, `tests/module/ticket/notify/test_notify.py`, `tests/module/ticket/plan/planning/notify/test_notify.py`, `tests/module/ticket/plan/planning/test_notify.py`, `tests/module/ticket/run/run/notify/test_notify.py`
- **T9.41** (committed on feature/tickets, not merged): `src/hscaffold/extension/registry/README.md`, `src/hscaffold/extension/registry/registry.py`, `src/hscaffold/extension/registry/source/exception/__init__.py`, `src/hscaffold/extension/registry/source/exception/pack_source_errors.py`, `src/hscaffold/extension/registry/source/index/__init__.py`, `src/hscaffold/extension/registry/source/index/index.py`, `src/hscaffold/extension/registry/source/source.py`, `src/hscaffold/model/README.md`, `src/hscaffold/model/core/config/README.md`, `src/hscaffold/model/core/config/harness/config/config.py`, `src/hscaffold/model/core/config/harness/pack/__init__.py`, `src/hscaffold/model/core/config/harness/pack/config.py`, `src/hscaffold/model/core/config/harness/pack/exception/__init__.py`, `src/hscaffold/model/core/config/harness/pack/exception/packs_config_exceptions.py`, `src/hscaffold/model/core/config/harness/pack/index/__init__.py`, `src/hscaffold/model/core/config/harness/pack/index/exception/__init__.py`, `src/hscaffold/model/core/config/harness/pack/index/exception/pack_index_config_exceptions.py`, `src/hscaffold/model/core/config/harness/pack/index/index.py`, `src/hscaffold/model/extension/registry/source/index/__init__.py`, `src/hscaffold/model/extension/registry/source/index/entry/__init__.py`, `src/hscaffold/model/extension/registry/source/index/entry/entry.py`, `src/hscaffold/model/extension/registry/source/index/entry/exception/__init__.py`, `src/hscaffold/model/extension/registry/source/index/entry/exception/pack_index_entry_exceptions.py`, `src/hscaffold/model/extension/registry/source/index/exception/__init__.py`, `src/hscaffold/model/extension/registry/source/index/exception/pack_index_exceptions.py`, `src/hscaffold/model/extension/registry/source/index/index.py`, `src/hscaffold/model/extension/registry/source/index/match/__init__.py`, `src/hscaffold/model/extension/registry/source/index/match/exception/__init__.py`, `src/hscaffold/model/extension/registry/source/index/match/exception/pack_index_match_exceptions.py`, `src/hscaffold/model/extension/registry/source/index/match/match.py`, `src/hscaffold/model/extension/registry/source/licence/__init__.py`, `src/hscaffold/model/extension/registry/source/licence/exception/__init__.py`, `src/hscaffold/model/extension/registry/source/licence/exception/pack_licence_exceptions.py`, `src/hscaffold/model/extension/registry/source/licence/licence.py`, `src/hscaffold/model/extension/registry/source/link/__init__.py`, `src/hscaffold/model/extension/registry/source/link/exception/__init__.py`, `src/hscaffold/model/extension/registry/source/link/exception/pack_link_exceptions.py`, `src/hscaffold/model/extension/registry/source/link/link.py`, `src/hscaffold/model/extension/registry/source/manifest/exception/__init__.py`, `src/hscaffold/model/extension/registry/source/manifest/exception/pack_manifest_exceptions.py`, `src/hscaffold/model/extension/registry/source/manifest/manifest.py`, `src/hscaffold/model/extension/registry/source/pin/exception/__init__.py`, `src/hscaffold/model/extension/registry/source/pin/exception/pack_pin_exceptions.py`, `src/hscaffold/model/extension/registry/source/pin/pin.py`, `src/hscaffold/model/extension/registry/source/preview/exception/__init__.py`, `src/hscaffold/model/extension/registry/source/preview/exception/pack_preview_exceptions.py`, `src/hscaffold/model/extension/registry/source/preview/preview.py`, `src/hscaffold/module/lifecycle/README.md`, `src/hscaffold/module/lifecycle/doctor/doctor.py`, `src/hscaffold/module/lifecycle/doctor/withdrawal/__init__.py`, `src/hscaffold/module/lifecycle/doctor/withdrawal/withdrawal.py`, `src/hscaffold/module/lifecycle/workflow/preview/preview.py`, `src/hscaffold/module/rule/README.md`, `src/hscaffold/module/rule/pack/install/install.py`, `tests/extension/registry/source/exception/test_pack_source_errors.py`, `tests/extension/registry/source/index/test_index.py`, `tests/extension/registry/source/test_source.py`, `tests/extension/registry/test_registry.py`, `tests/model/core/config/harness/config/test_config.py`, `tests/model/core/config/harness/pack/index/test_index.py`, `tests/model/core/config/harness/pack/test_config.py`, `tests/model/extension/registry/source/index/entry/test_entry.py`, `tests/model/extension/registry/source/index/match/test_match.py`, `tests/model/extension/registry/source/index/test_index.py`, `tests/model/extension/registry/source/licence/test_licence.py`, `tests/model/extension/registry/source/link/test_link.py`, `tests/model/extension/registry/source/manifest/test_manifest.py`, `tests/model/extension/registry/source/pin/test_pin.py`, `tests/model/extension/registry/source/preview/test_preview.py`, `tests/module/lifecycle/doctor/withdrawal/conftest.py`, `tests/module/lifecycle/doctor/withdrawal/test_section.py`, `tests/module/lifecycle/doctor/withdrawal/test_withdrawal.py`, `tests/module/lifecycle/workflow/preview/test_preview.py`, `tests/module/rule/pack/install/test_index.py`, `tests/module/rule/pack/install/test_licence.py`

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `docs/technical/interfaces/ai-tool.md` | T9.30 |
| `packaging/README.md` | free |
| `pyproject.toml` | free |
| `src/hscaffold/README.md` | free |
| `src/hscaffold/command/README.md` | free |
| `src/hscaffold/core/README.md` | free |
| `src/hscaffold/engine/README.md` | free |
| `src/hscaffold/extension/README.md` | free |
| `src/hscaffold/extension/adapter/README.md` | free |
| `src/hscaffold/extension/adapter/ai/README.md` | T9.30 |
| `src/hscaffold/extension/adapter/capture/README.md` | free |
| `src/hscaffold/extension/adapter/git/README.md` | free |
| `src/hscaffold/extension/adapter/pm/README.md` | free |
| `src/hscaffold/extension/pack/README.md` | free |
| `src/hscaffold/model/README.md` | T9.41 |
| `src/hscaffold/model/engine/orchestrator/README.md` | T9.30 |
| `src/hscaffold/model/module/setup/README.md` | free |
| `src/hscaffold/model/module/spec/README.md` | free |
| `src/hscaffold/module/README.md` | free |
| `src/hscaffold/module/spec/README.md` | free |
| `uv.lock` | free |

The other 17 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/extension/adapter/git, src/hscaffold/extension/adapter/http/git.py, src/hscaffold/module/adoption/flow, src/hscaffold/module/adoption/pipeline, src/hscaffold/module/adoption/scan, src/hscaffold/module/board, src/hscaffold/module/lifecycle/approval/repository, src/hscaffold/module/lifecycle/doctor, src/hscaffold/module/lifecycle/identity, src/hscaffold/module/lifecycle/whoami, src/hscaffold/module/setup/generation/pipeline, src/hscaffold/module/ticket/approval, src/hscaffold/module/ticket/assignee, src/hscaffold/module/ticket/finish, src/hscaffold/module/ticket/group/run, src/hscaffold/module/ticket/start/rule/team, tests/contract/git, tests/extension/adapter/git). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

| Folder | Python files | Open tickets adding files |
| --- | --- | --- |
| `tests/contract/git/host` | 4 of 5 | none |
| `tests/contract/git/host/github` | 4 of 5 | none |
| `tests/contract/git/host/gitlab` | 4 of 5 | none |
| `tests/contract/git/host/plain` | 5 of 5 | none |
| `tests/extension/adapter/git` | 4 of 5 | none |
| `tests/extension/adapter/git/account` | 4 of 5 | none |
| `tests/extension/adapter/git/github/client` | 5 of 5 | none |
| `tests/extension/adapter/git/github/github/pull` | 5 of 5 | none |
| `tests/extension/adapter/git/github/github/repository` | 5 of 5 | none |
| `tests/extension/adapter/git/gitlab/gitlab` | 5 of 5 | none |
| `tests/extension/adapter/git/gitlab/reader` | 4 of 5 | none |
| `tests/extension/adapter/git/pipeline` | 4 of 5 | none |
| `tests/extension/adapter/git/rebase` | 5 of 5 | none |
| `tests/extension/adapter/git/rebase/run` | 4 of 5 | none |

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T9.24

Commits on `origin/develop`: `d1abfc1c1` T9.24: The HTTP exchange runnable, asynchronous on httpx.

- `hscaffold.core.http.exception`: re-exports `SEHttpError`, `SEHttpUnreachable`
- `hscaffold.core.http.exception.http_errors`: class `SEHttpError(SEError)`; class `SEHttpUnreachable(SEHttpError)`
- `hscaffold.core.http.exchange.exchange`: class `HttpExchange(AsyncRunnable)`
  - `def __init__(self, request: HttpRequest, logger: Optional[Logger]=None) -> None`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`
- `hscaffold.core.http.exchange.factory.factory`: class `HttpExchangeFactory(RunnableFactory[HttpExchange])`
  - `def __init__(self, method: str, address: str, headers: Optional[Dict[str, str]]=None, body: Optional[bytes]=None, timeout_s: float=30.0, trust_env: bool=False, logger: Optional[Logger]=None) -> None`
  - `def create(self) -> HttpExchange`
- `hscaffold.core.http.exchange.filter.filter`: class `HttpExchangeFilter(Filter)`
  - `LOGGER_NAMES: ClassVar[Tuple[str, ...]]`
  - `sending: ClassVar[ContextVar[bool]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def filter(self, record: LogRecord) -> bool`
- `hscaffold.extension.adapter.http.client`: class `HttpClient(Generic[ErrorT])`
  - `ADAPTER_ID: ClassVar[str]`
  - `SERVICE: ClassVar[str]`
  - `CREDENTIAL: ClassVar[CredentialName]`
  - `POLICY_FAMILY: ClassVar[str]`
  - `TIMEOUT_S: ClassVar[float]`
  - `RETRIES_MAX: ClassVar[int]`
  - `RETRY_WAIT_S: ClassVar[float]`
  - `RETRY_WAIT_S_MAX: ClassVar[float]`
  - `CREDENTIAL_CAUSE: ClassVar[str]`
  - `CREDENTIAL_ACTION: ClassVar[str]`
  - `UNREACHABLE_CAUSE: ClassVar[str]`
  - `UNREACHABLE_ACTION: ClassVar[str]`
  - `RATE_CAUSE: ClassVar[str]`
  - `RATE_ACTION: ClassVar[str]`
  - `NOT_JSON_CAUSE: ClassVar[str]`
  - `NOT_JSON_ACTION: ClassVar[str]`
  - `RATE_LIMITED: Type[ErrorT]`
  - `REFUSED: Type[ErrorT]`
  - `UNAUTHORIZED: Type[ErrorT]`
  - `UNREACHABLE: Type[ErrorT]`
  - `def __init__(self, address: str, store: Optional[CredentialStore]=None, timeout_s: Optional[float]=None, retries_max: Optional[int]=None, retry_wait_s: Optional[float]=None, policies: Optional[RetryPolicyFile]=None, logger: Optional[Logger]=None) -> None`
- `hscaffold.extension.adapter.http.guard`: class `AdapterCallGuard(AsyncCallGuard)`
  - `def __init__(self, failure: Callable[[SEHttpError], SEException], policy: Union[str, RetryPolicy, None]=None, policies: Optional[RetryPolicyFile]=None, logger: Optional[Logger]=None) -> None`
- `hscaffold.model.core.http.enums`: class `HttpMethod(StrEnum)`
- `hscaffold.model.core.http.request.exception`: re-exports `SEHttpRequestInvalidAddress`, `SEHttpRequestInvalidBody`, `SEHttpRequestInvalidHeaders`, `SEHttpRequestInvalidMethod`, `SEHttpRequestInvalidTimeoutS`, `SEHttpRequestInvalidTrustEnv`, `SEInvalidHttpRequestException`
- `hscaffold.model.core.http.request.exception.http_request_exceptions`: class `SEInvalidHttpRequestException(SEInvalidModelException)`; class `SEHttpRequestInvalidAddress(SEInvalidHttpRequestException)`; class `SEHttpRequestInvalidBody(SEInvalidHttpRequestException)`; class `SEHttpRequestInvalidHeaders(SEInvalidHttpRequestException)`; class `SEHttpRequestInvalidMethod(SEInvalidHttpRequestException)`; class `SEHttpRequestInvalidTimeoutS(SEInvalidHttpRequestException)`; class `SEHttpRequestInvalidTrustEnv(SEInvalidHttpRequestException)`
- `hscaffold.model.core.http.request.request`: class `HttpRequest(BaseModel)`
  - `TIMEOUT_S_MIN: ClassVar[float]`
  - `TIMEOUT_S_MAX: ClassVar[float]`
  - `method: HttpMethod`
  - `address: str`
  - `headers: Dict[str, str]`
  - `body: Optional[bytes]`
  - `timeout_s: float`
  - `trust_env: bool`
- `hscaffold.model.extension.adapter.git.exception.git_host_errors`: class `SEGitHostError(SEError)`; class `SEGitHostNotFoundError(SEGitHostError)`; class `SEGitHostRateLimitedError(SEGitHostError)`; class `SEGitHostRefusedError(SEGitHostError)`; class `SEGitHostReservedError(SEGitHostError)`; class `SEGitHostUnauthorizedError(SEGitHostError)`; class `SEGitHostUnreachableError(SEGitHostError)`
  - `def __init__(self, adapter_id: str, operation: str, cause: str, action: str) -> None`
- `hscaffold.model.extension.adapter.pm.exception.project_tool_errors`: class `SEProjectToolError(SEError)`; class `SEProjectToolClaimedError(SEProjectToolError)`; class `SEProjectToolColumnError(SEProjectToolError)`; class `SEProjectToolRateLimitedError(SEProjectToolError)`; class `SEProjectToolRefusedError(SEProjectToolError)`; class `SEProjectToolTransitionError(SEProjectToolError)`; class `SEProjectToolUnauthorizedError(SEProjectToolError)`; class `SEProjectToolUnreachableError(SEProjectToolError)`
  - `def __init__(self, adapter_id: str, operation: str, cause: str, action: str) -> None`
- `hscaffold.module.adoption.pipeline.step.step`: class `PipelineStep(AdoptStep)`
  - `STAGE: ClassVar[AdoptStage]`
  - `NO_CI: ClassVar[str]`
  - `BRANCHES: ClassVar[Tuple[str, ...]]`
  - `READER_MODULE: ClassVar[str]`
  - `SOURCES_HEADERS: ClassVar[Tuple[str, str]]`
  - `NOT_READ: ClassVar[str]`
  - `def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger]=None) -> None`
  - `async def perform(self) -> None`
- `hscaffold.module.adoption.screen.application.application`: class `RunningApplication(AsyncRunnable)`
  - `OUTPUT_LINES: ClassVar[int]`
  - `POLL_INTERVAL_MS: ClassVar[int]`
  - `STOP_TIMEOUT_S: ClassVar[int]`
  - `DRAIN_TIMEOUT_S: ClassVar[int]`
  - `READ_BYTES: ClassVar[int]`
  - `def __init__(self, command: str, base_url: str, folder: Path, start_timeout_s: int, logger: Optional[Logger]=None) -> None`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`
- `hscaffold.module.adoption.screen.link.link`: class `ScreenLinks`
  - `HTML_TYPE: ClassVar[str]`
  - `ENCODING: ClassVar[str]`
  - `SAFE_CHARACTERS: ClassVar[str]`
  - `DEFAULT_PORTS: ClassVar[Dict[str, int]]`
  - `REDIRECT_CODES: ClassVar[Tuple[int, ...]]`
  - `REDIRECT_MAX: ClassVar[int]`
  - `def __init__(self, base_url: str, timeout_s: int, logger: Optional[Logger]=None) -> None`
  - `async def links_of(self, route: str) -> List[str]`
- `hscaffold.module.adoption.screen.step.step`: class `ScreenStep(AdoptStep)`
  - `STAGE: ClassVar[AdoptStage]`
  - `CONFIG_NAME: ClassVar[str]`
  - `CAPTURED_KINDS: ClassVar[Tuple[InterfaceKind, ...]]`
  - `NO_CREDENTIAL: ClassVar[str]`
  - `KILLED: ClassVar[str]`
  - `MASK: ClassVar[str]`
  - `FOLDER_PREFIX: ClassVar[str]`
  - `def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, capture: Optional[Callable[[Sequence[CaptureRequest]], Capture]]=None, environment: Optional[Mapping[str, str]]=None, logger: Optional[Logger]=None) -> None`
  - `async def perform(self) -> None`
- `hscaffold.module.board.sync.sync`: class `BoardSync(BoardFlow)`
  - `NO_TOOL_LINE: ClassVar[str]`
  - `EMPTY_LINE: ClassVar[str]`
  - `INCONSISTENT_LINE: ClassVar[str]`
  - `SYNCED_LINE: ClassVar[str]`
  - `DRY_CLOSE_LINE: ClassVar[str]`
  - `DRY_RUN_LINE: ClassVar[str]`
  - `CACHE_LINE: ClassVar[str]`
  - `def __init__(self, root: Path, dry_run: bool=False, console: Optional[TerminalConsole]=None, adapter: Optional[ProjectToolAdapter]=None, board_file: Optional[BoardFile]=None, cache_file: Optional[BoardCacheFile]=None, states: Optional[TicketStates]=None, pace: Optional[WritePace]=None, logger: Optional[Logger]=None) -> None`
  - `async def sync(self) -> ExitCode`
- `hscaffold.module.board.view.view`: class `BoardView(BoardFlow)`
  - `SYNC_LINE: ClassVar[str]`
  - `ERROR_LINE: ClassVar[str]`
  - `PHASE_LINE: ClassVar[str]`
  - `def __init__(self, root: Path, plain: bool=False, console: Optional[TerminalConsole]=None, adapter: Optional[ProjectToolAdapter]=None, host: Optional[GitHostAdapter]=None, cache_file: Optional[BoardCacheFile]=None, outline: Optional[BoardOutline]=None, rule: Optional[StartRule]=None, logger: Optional[Logger]=None) -> None`
  - `def entry(self, subcommand: Optional[str], leave: Callable[[int], None], sync: bool, phase: Optional[str], as_json: bool) -> None`
  - `async def screen(self, sync: bool=False, phase: Optional[str]=None) -> Tuple[ExitCode, Optional[BoardScreen]]`
  - `async def show(self, sync: bool=False, phase: Optional[str]=None, as_json: bool=False) -> ExitCode`
- `hscaffold.module.lifecycle.doctor.doctor`: class `Doctor(LifecycleFlow)`
  - `COMMAND: ClassVar[str]`
  - `SECTIONS: ClassVar[Dict[AiToolScope, CheckSection]]`
  - `SECTION_SCOPES: ClassVar[Dict[CheckSection, AiToolScope]]`
  - `SECTION_TITLES: ClassVar[Dict[CheckSection, str]]`
  - `STATUS_WORDS: ClassVar[Dict[CheckStatus, str]]`
  - `STATUS_LINES: ClassVar[Dict[CheckStatus, LineKind]]`
  - `HEALTHY: ClassVar[str]`
  - `REVIEW_FIX: ClassVar[str]`
  - `SERVER_FIXES: ClassVar[Dict[McpFindingKind, str]]`
  - `def __init__(self, roots: ScopeRoots, engine_version: str, scope: Optional[AiToolScope]=None, drift_only: bool=False, lookup: Optional[AdapterLookup]=None, console: Optional[TerminalConsole]=None, git_host: bool=True, packs: Optional[PackSet]=None, library: Optional[McpLibrary]=None, mcp_check: Optional[McpServerCheck]=None, capture: Optional[CaptureDriver]=None, logger: Optional[Logger]=None) -> None`
  - `def display(self, diagnostic: Diagnostic) -> None`
  - `async def diagnose(self) -> Diagnostic`
  - `async def doctor(self) -> ExitCode`
- `hscaffold.module.qa.replay.replay`: class `QaReplay`
  - `LEDGER_FOLDER: ClassVar[str]`
  - `SCENARIOS_FOLDER: ClassVar[str]`
  - `RUNS_FOLDER: ClassVar[str]`
  - `CONFIG_FILE: ClassVar[str]`
  - `BUILD: ClassVar[str]`
  - `def __init__(self, project: Path, fingerprint: Optional[str]=None, item: Optional[str]=None, target: Optional[str]=None, build: Optional[str]=None, adapter: Optional[ProjectToolAdapter]=None, runner: Optional[ScriptRunner]=None, environment: bool=False, flaky_history: Sequence[bool]=(), console: Optional[TerminalConsole]=None, today: Optional[datetime.date]=None, local: bool=False, logger: Optional[Logger]=None) -> None`
  - `async def replay(self) -> ExitCode`
- `hscaffold.module.qa.report.run.run`: class `QaReportRun(AsyncRunnable)`
  - `def __init__(self, folder: Path, ledger_folder: Path, findings: Sequence[Dict[str, JsonValue]], adapter: Optional[ProjectToolAdapter]=None, dry_run: bool=False, new_items_max: Optional[int]=None, known_ids: Optional[Sequence[str]]=None, logger: Optional[Logger]=None) -> None`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`
- `hscaffold.module.ticket.group.planning.planning`: class `TicketGroupPlanning(TicketFlow)`
  - `BEING_WRITTEN_LINE: ClassVar[str]`
  - `KEPT_LINE: ClassVar[str]`
  - `LEFT_OUT_LINE: ClassVar[str]`
  - `FAILED_LINE: ClassVar[str]`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole]=None, adapter: Optional[AiToolAdapter]=None, group: Optional[TicketGroup]=None, assignee: Optional[TicketAssignee]=None, logger: Optional[Logger]=None) -> None`
  - `async def plan(self, refs: Sequence[str], workflow: Optional[str]=None) -> ExitCode`
- `hscaffold.module.ticket.group.run.run`: class `TicketGroupRun(AsyncRunnable)`
  - `POLL_INTERVAL_S: ClassVar[float]`
  - `START_LINE: ClassVar[str]`
  - `HELD_LINE: ClassVar[str]`
  - `LEFT_OUT_LINE: ClassVar[str]`
- … 53 more line(s) left out: read the files above.
