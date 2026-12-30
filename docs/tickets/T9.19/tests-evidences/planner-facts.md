# 🧭 Planner facts: T9.19

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `a7e5603c0` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T9.39** (open): `docs/technical/interfaces/ai-tool.md`, `pyproject.toml`, `src/hscaffold/README.md`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/app.yaml`, `src/hscaffold/engine/README.md`, `src/hscaffold/engine/managed/README.md`, `src/hscaffold/engine/managed/drift/drift.py`, `src/hscaffold/engine/managed/exception/__init__.py`, `src/hscaffold/engine/managed/exception/settings_file_errors.py`, `src/hscaffold/engine/managed/file/key/__init__.py`, `src/hscaffold/engine/managed/file/key/key.py`, `src/hscaffold/engine/managed/file/settings/settings.py`, `src/hscaffold/engine/managed/file/toml/__init__.py`, `src/hscaffold/engine/managed/file/toml/toml.py`, `src/hscaffold/engine/managed/generation/generation.py`, `src/hscaffold/engine/managed/generation/scan/mcp/__init__.py`, `src/hscaffold/engine/managed/generation/scan/mcp/answer/__init__.py`, `src/hscaffold/engine/managed/generation/scan/mcp/answer/answer.py`, `src/hscaffold/engine/managed/generation/scan/mcp/exception/__init__.py`, `src/hscaffold/engine/managed/generation/scan/mcp/exception/mcp_server_errors.py`, `src/hscaffold/engine/managed/generation/scan/mcp/mcp.py`, `src/hscaffold/engine/managed/override/override.py`, `src/hscaffold/extension/README.md`, `src/hscaffold/extension/adapter/README.md`, `src/hscaffold/extension/adapter/ai/README.md`, `src/hscaffold/extension/adapter/ai/antigravity/README.md`, `src/hscaffold/extension/adapter/ai/antigravity/antigravity.py`, `src/hscaffold/extension/adapter/ai/codex/README.md`, `src/hscaffold/extension/adapter/ai/codex/codex.py`, `src/hscaffold/extension/adapter/ai/cursor/README.md`, `src/hscaffold/extension/adapter/ai/cursor/cursor.py`, `src/hscaffold/extension/adapter/ai/tool.py`, `src/hscaffold/model/README.md`, `src/hscaffold/model/engine/managed/README.md`, `src/hscaffold/model/engine/managed/manifest/entry/entry.py`, `src/hscaffold/model/engine/managed/manifest/entry/exception/__init__.py`, `src/hscaffold/model/engine/managed/manifest/entry/exception/manifest_entry_exceptions.py`, `src/hscaffold/model/engine/managed/manifest/key/__init__.py`, `src/hscaffold/model/engine/managed/manifest/key/exception/__init__.py`, `src/hscaffold/model/engine/managed/manifest/key/exception/managed_key_exceptions.py`, `src/hscaffold/model/engine/managed/manifest/key/key.py`, `src/hscaffold/model/engine/managed/override/enums.py`, `src/hscaffold/model/engine/managed/safety/mcp/__init__.py`, `src/hscaffold/model/engine/managed/safety/mcp/answer/__init__.py`, `src/hscaffold/model/engine/managed/safety/mcp/answer/answer.py`, `src/hscaffold/model/engine/managed/safety/mcp/answer/exception/__init__.py`, `src/hscaffold/model/engine/managed/safety/mcp/answer/exception/mcp_answer_record_exceptions.py`, `src/hscaffold/model/engine/managed/safety/mcp/enums.py`, `src/hscaffold/model/engine/managed/safety/mcp/finding/__init__.py`, `src/hscaffold/model/engine/managed/safety/mcp/finding/exception/__init__.py`, `src/hscaffold/model/engine/managed/safety/mcp/finding/exception/mcp_finding_exceptions.py`, `src/hscaffold/model/engine/managed/safety/mcp/finding/finding.py`, `src/hscaffold/model/engine/managed/safety/mcp/server/__init__.py`, `src/hscaffold/model/engine/managed/safety/mcp/server/exception/__init__.py`, `src/hscaffold/model/engine/managed/safety/mcp/server/exception/mcp_server_exceptions.py`, `src/hscaffold/model/engine/managed/safety/mcp/server/server.py`, `src/hscaffold/model/engine/managed/safety/mcp/tool/__init__.py`, `src/hscaffold/model/engine/managed/safety/mcp/tool/exception/__init__.py`, `src/hscaffold/model/engine/managed/safety/mcp/tool/exception/mcp_tool_list_exceptions.py`, `src/hscaffold/model/engine/managed/safety/mcp/tool/tool.py`, `src/hscaffold/model/engine/managed/settings/__init__.py`, `src/hscaffold/model/engine/managed/settings/enums.py`, `src/hscaffold/model/engine/managed/settings/part/__init__.py`, `src/hscaffold/model/engine/managed/settings/part/exception/__init__.py`, `src/hscaffold/model/engine/managed/settings/part/exception/settings_part_exceptions.py`, `src/hscaffold/model/engine/managed/settings/part/part.py`, `src/hscaffold/model/engine/managed/settings/spec/__init__.py`, `src/hscaffold/model/engine/managed/settings/spec/exception/__init__.py`, `src/hscaffold/model/engine/managed/settings/spec/exception/settings_spec_exceptions.py`, `src/hscaffold/model/engine/managed/settings/spec/spec.py`, `src/hscaffold/module/README.md`, `src/hscaffold/module/lifecycle/README.md`, `src/hscaffold/module/lifecycle/doctor/doctor.py`, `src/hscaffold/module/lifecycle/uninstall/uninstall.py`, `src/hscaffold/module/lifecycle/upgrade/preview/preview.py`, `src/hscaffold/module/lifecycle/upgrade/upgrade.py`, `tests/contract/language/pack/test_failures.py`, `tests/engine/managed/drift/test_key.py`, `tests/engine/managed/exception/test_settings_file_errors.py`, `tests/engine/managed/file/key/key/test_catalog.py`, `tests/engine/managed/file/key/key/test_dispatch.py`, `tests/engine/managed/file/key/key/test_lifecycle.py`, `tests/engine/managed/file/settings/settings/test_key.py`, `tests/engine/managed/file/toml/toml/conftest.py`, `tests/engine/managed/file/toml/toml/test_merge.py`, `tests/engine/managed/file/toml/toml/test_report.py`, `tests/engine/managed/file/toml/toml/test_upgrade.py`, `tests/engine/managed/generation/scan/mcp/answer/test_answer.py`, `tests/engine/managed/generation/scan/mcp/exception/test_mcp_server_errors.py`, `tests/engine/managed/generation/scan/mcp/mcp/conftest.py`, `tests/engine/managed/generation/scan/mcp/mcp/test_check.py`, `tests/engine/managed/generation/scan/mcp/mcp/test_review.py`, `tests/engine/managed/generation/scan/mcp/mcp/test_servers.py`, `tests/engine/managed/generation/scan/mcp/mcp/test_tool.py`, `tests/engine/managed/generation/test_key.py`, `tests/engine/managed/generation/test_mcp.py`, `tests/engine/managed/override/override/test_toml.py`, `tests/extension/adapter/ai/antigravity/surface/test_surfaces.py`, `tests/extension/adapter/ai/antigravity/test_scopes.py`, `tests/extension/adapter/ai/codex/surface/test_surfaces.py`, `tests/extension/adapter/ai/codex/test_scopes.py`, `tests/extension/adapter/ai/cursor/surface/test_surfaces.py`, `tests/extension/adapter/ai/cursor/test_scopes.py`, `tests/model/engine/managed/manifest/entry/test_entry.py`, `tests/model/engine/managed/manifest/key/test_key.py`, `tests/model/engine/managed/override/test_enums.py`, `tests/model/engine/managed/safety/mcp/answer/test_answer.py`, `tests/model/engine/managed/safety/mcp/finding/test_finding.py`, `tests/model/engine/managed/safety/mcp/server/test_server.py`, `tests/model/engine/managed/safety/mcp/test_enums.py`, `tests/model/engine/managed/safety/mcp/tool/test_tool.py`, `tests/model/engine/managed/settings/part/test_part.py`, `tests/model/engine/managed/settings/spec/test_spec.py`, `tests/model/engine/managed/settings/test_enums.py`, `tests/module/adoption/install/install/test_confirmation.py`, `tests/module/lifecycle/doctor/mcp/test_mcp.py`, `tests/module/lifecycle/uninstall/key/test_key.py`, `tests/module/lifecycle/upgrade/preview/test_key.py`, `tests/module/lifecycle/upgrade/upgrade/key/test_key.py`, `tests/module/setup/generation/test_generation.py`, `uv.lock`
- **T9.54** (open): `docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md`, `docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md`, `docs/technical/parity.md`, `src/hscaffold/command/README.md`, `src/hscaffold/command/ticket/ticket.py`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/app.yaml`, `src/hscaffold/core/terminal/README.md`, `src/hscaffold/core/terminal/progress/report.py`, `src/hscaffold/engine/orchestrator/README.md`, `src/hscaffold/engine/orchestrator/limit/gate.py`, `src/hscaffold/engine/orchestrator/limit/machine/meter.py`, `src/hscaffold/engine/orchestrator/run/journal/journal.py`, `src/hscaffold/engine/orchestrator/run/progress/entry/__init__.py`, `src/hscaffold/engine/orchestrator/run/progress/entry/entry.py`, `src/hscaffold/engine/orchestrator/run/progress/exception/__init__.py`, `src/hscaffold/engine/orchestrator/run/progress/exception/progress_errors.py`, `src/hscaffold/engine/orchestrator/run/progress/pull/__init__.py`, `src/hscaffold/engine/orchestrator/run/progress/pull/pull.py`, `src/hscaffold/engine/orchestrator/run/progress/pull/source/__init__.py`, `src/hscaffold/engine/orchestrator/run/progress/pull/source/source.py`, `src/hscaffold/engine/orchestrator/run/progress/session/__init__.py`, `src/hscaffold/engine/orchestrator/run/progress/session/session.py`, `src/hscaffold/engine/orchestrator/run/progress/source/journal/__init__.py`, `src/hscaffold/engine/orchestrator/run/progress/source/journal/journal.py`, `src/hscaffold/engine/orchestrator/run/progress/timeline/__init__.py`, `src/hscaffold/engine/orchestrator/run/progress/timeline/timeline.py`, `src/hscaffold/engine/orchestrator/run/progress/watch/__init__.py`, `src/hscaffold/engine/orchestrator/run/progress/watch/factory/__init__.py`, `src/hscaffold/engine/orchestrator/run/progress/watch/factory/factory.py`, `src/hscaffold/engine/orchestrator/run/progress/watch/watch.py`, `src/hscaffold/model/core/config/README.md`, `src/hscaffold/model/core/config/orchestrator/config.py`, `src/hscaffold/model/core/config/orchestrator/exception/__init__.py`, `src/hscaffold/model/core/config/orchestrator/exception/orchestrator_config_exceptions.py`, `src/hscaffold/model/engine/orchestrator/README.md`, `src/hscaffold/model/engine/orchestrator/run/journal/README.md`, `src/hscaffold/model/engine/orchestrator/run/journal/event/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/journal/event/enums.py`, `src/hscaffold/model/engine/orchestrator/run/journal/event/event.py`, `src/hscaffold/model/engine/orchestrator/run/journal/event/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/journal/event/exception/journal_event_exceptions.py`, `src/hscaffold/model/engine/orchestrator/run/journal/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/journal/exception/run_journal_exceptions.py`, `src/hscaffold/model/engine/orchestrator/run/journal/journal.py`, `src/hscaffold/model/engine/orchestrator/run/progress/README.md`, `src/hscaffold/model/engine/orchestrator/run/progress/machine/reading/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/progress/machine/reading/exception/machine_reading_exceptions.py`, `src/hscaffold/model/engine/orchestrator/run/progress/machine/reading/reading.py`, `src/hscaffold/model/engine/orchestrator/run/progress/pull/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/progress/pull/line/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/progress/pull/line/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/progress/pull/line/exception/pull_request_line_exceptions.py`, `src/hscaffold/model/engine/orchestrator/run/progress/pull/line/line.py`, `src/hscaffold/model/engine/orchestrator/run/progress/run/status/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/progress/run/status/enums.py`, `src/hscaffold/model/engine/orchestrator/run/progress/run/status/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/progress/run/status/exception/run_status_exceptions.py`, `src/hscaffold/model/engine/orchestrator/run/progress/run/status/status.py`, `src/hscaffold/module/ticket/README.md`, `src/hscaffold/module/ticket/progress/exception/__init__.py`, `src/hscaffold/module/ticket/progress/exception/ticket_progress_errors.py`, `src/hscaffold/module/ticket/progress/progress.py`, `src/hscaffold/module/ticket/progress/status/__init__.py`, `src/hscaffold/module/ticket/progress/status/status.py`, `src/hscaffold/module/ticket/run/run.py`, `src/hscaffold/module/ticket/timing/exception/__init__.py`, `src/hscaffold/module/ticket/timing/exception/ticket_timing_errors.py`, `src/hscaffold/module/ticket/timing/review/__init__.py`, `src/hscaffold/module/ticket/timing/review/review.py`, `tests/command/ticket/ticket/test_review.py`, `tests/command/ticket/ticket/test_status.py`, `tests/core/terminal/progress/test_report.py`, `tests/e2e/parity/progress/test_report.py`, `tests/engine/orchestrator/limit/machine/test_meter.py`, `tests/engine/orchestrator/limit/test_gate.py`, `tests/engine/orchestrator/run/journal/event/test_event.py`, `tests/engine/orchestrator/run/journal/test_event.py`, `tests/engine/orchestrator/run/progress/entry/test_entry.py`, `tests/engine/orchestrator/run/progress/exception/test_progress_errors.py`, `tests/engine/orchestrator/run/progress/pull/host_stand_in.py`, `tests/engine/orchestrator/run/progress/pull/test_pull.py`, `tests/engine/orchestrator/run/progress/session/test_session.py`, `tests/engine/orchestrator/run/progress/source/journal/helpers.py`, `tests/engine/orchestrator/run/progress/source/journal/test_journal.py`, `tests/engine/orchestrator/run/progress/timeline/probe_stand_in.py`, `tests/engine/orchestrator/run/progress/timeline/test_timeline.py`, `tests/engine/orchestrator/run/progress/watch/factory/test_factory.py`, `tests/engine/orchestrator/run/progress/watch/helpers.py`, `tests/engine/orchestrator/run/progress/watch/pull_stand_in.py`, `tests/engine/orchestrator/run/progress/watch/scripted_source.py`, `tests/engine/orchestrator/run/progress/watch/test_watch.py`, `tests/model/core/config/orchestrator/test_config.py`, `tests/model/engine/orchestrator/run/journal/event/exception/test_journal_event_exceptions.py`, `tests/model/engine/orchestrator/run/journal/event/test_enums.py`, `tests/model/engine/orchestrator/run/journal/event/test_event.py`, `tests/model/engine/orchestrator/run/journal/test_journal.py`, `tests/model/engine/orchestrator/run/progress/machine/reading/test_reading.py`, `tests/model/engine/orchestrator/run/progress/pull/line/test_line.py`, `tests/model/engine/orchestrator/run/progress/run/status/test_enums.py`, `tests/model/engine/orchestrator/run/progress/run/status/test_status.py`, `tests/module/ticket/progress/exception/test_ticket_progress_errors.py`, `tests/module/ticket/progress/status/helpers.py`, `tests/module/ticket/progress/status/test_status.py`, `tests/module/ticket/progress/status/test_volume.py`, `tests/module/ticket/progress/test_moment.py`, `tests/module/ticket/run/run/volume/test_volume.py`, `tests/module/ticket/run/test_journal_event.py`, `tests/module/ticket/timing/exception/test_ticket_timing_errors.py`, `tests/module/ticket/timing/review/test_review.py`

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `docs/technical/interfaces/ai-tool.md` | T9.39 |
| `docs/technical/parity.md` | T9.54 |
| `packaging/README.md` | free |
| `pyproject.toml` | T9.39 |
| `src/hscaffold/README.md` | T9.39 |
| `src/hscaffold/command/README.md` | T9.54 |
| `src/hscaffold/core/README.md` | free |
| `src/hscaffold/engine/README.md` | T9.39 |
| `src/hscaffold/extension/README.md` | T9.39 |
| `src/hscaffold/extension/adapter/README.md` | T9.39 |
| `src/hscaffold/extension/adapter/ai/README.md` | T9.39 |
| `src/hscaffold/extension/adapter/git/README.md` | free |
| `src/hscaffold/extension/adapter/pm/README.md` | free |
| `src/hscaffold/extension/pack/README.md` | free |
| `src/hscaffold/model/README.md` | T9.39 |
| `src/hscaffold/model/engine/orchestrator/README.md` | T9.54 |
| `src/hscaffold/model/module/setup/README.md` | free |
| `src/hscaffold/model/module/spec/README.md` | free |
| `src/hscaffold/module/README.md` | T9.39 |
| `src/hscaffold/module/spec/README.md` | free |
| `uv.lock` | T9.39 |

The other 15 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/engine/orchestrator/run/agent/call, src/hscaffold/engine/orchestrator/run/agent/exception, src/hscaffold/engine/orchestrator/run/journal/call, src/hscaffold/model/core/config/orchestrator, src/hscaffold/model/engine/orchestrator/run/journal/call, src/hscaffold/model/extension/adapter/ai/run/output, src/hscaffold/model/extension/adapter/ai/run/request, tests/engine/orchestrator/run/agent/call, tests/engine/orchestrator/run/journal/call). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

- None: every such folder holds fewer than 4 Python files.

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T9.16

Commits on `origin/develop`: `2a9fc26d3` T9.16: Error and retry decorators of `core`.

- `hscaffold.core.call.exception`: re-exports `SECallError`, `SECallPolicyInvalid`
- `hscaffold.core.call.exception.call_errors`: class `SECallError(SEError)`; class `SECallPolicyInvalid(SECallError)`
- `hscaffold.core.call.guard.blocking.guard`: class `SyncCallGuard(CallGuard)`
  - `def __init__(self, target: Type[SEException], policy: Union[str, RetryPolicy, None]=None, cause: Optional[str]=None, action: Optional[str]=None, mapped: Tuple[Type[SEException], ...]=(SEException,), policies: Optional[RetryPolicyFile]=None, logger: Optional[Logger]=None) -> None`
  - `def __call__(self, function: Callable[ParamsT, ResultT]) -> Callable[ParamsT, ResultT]`
- `hscaffold.core.call.guard.coroutine.guard`: class `AsyncCallGuard(CallGuard)`
  - `def __init__(self, target: Type[SEException], policy: Union[str, RetryPolicy, None]=None, cause: Optional[str]=None, action: Optional[str]=None, mapped: Tuple[Type[SEException], ...]=(SEException,), policies: Optional[RetryPolicyFile]=None, logger: Optional[Logger]=None) -> None`
  - `def __call__(self, function: Callable[ParamsT, Coroutine[None, None, ResultT]]) -> Callable[ParamsT, Coroutine[None, None, ResultT]]`
- `hscaffold.core.call.guard.guard`: class `CallGuard`
  - `def __init__(self, target: Type[SEException], policy: Union[str, RetryPolicy, None]=None, cause: Optional[str]=None, action: Optional[str]=None, mapped: Tuple[Type[SEException], ...]=(SEException,), policies: Optional[RetryPolicyFile]=None, logger: Optional[Logger]=None) -> None`
- `hscaffold.core.call.policy.file`: class `RetryPolicyFile`
  - `SECTION: ClassVar[str]`
  - `def __init__(self, path: Optional[Path]=None, logger: Optional[Logger]=None) -> None`
  - `def read(self) -> RetryPolicyCatalog`
  - `def policy(self, key: str) -> RetryPolicy`
- `hscaffold.model.core.call.catalog.catalog`: class `RetryPolicyCatalog(BaseModel)`
  - `SECTION: ClassVar[str]`
  - `KEY_PATTERN: ClassVar[str]`
  - `DEFAULT_NAME: ClassVar[str]`
  - `DEFAULT_KEYS: ClassVar[Tuple[str, ...]]`
  - `policies: Dict[str, RetryPolicy]`
  - `def policy(self, key: str) -> RetryPolicy`
- `hscaffold.model.core.call.catalog.exception`: re-exports `SEInvalidRetryPolicyCatalogException`, `SERetryPolicyCatalogInvalidEntry`, `SERetryPolicyCatalogInvalidKey`, `SERetryPolicyCatalogInvalidPolicies`, `SERetryPolicyCatalogMissingDefault`
- `hscaffold.model.core.call.catalog.exception.retry_policy_catalog_exceptions`: class `SEInvalidRetryPolicyCatalogException(SEInvalidModelException)`; class `SERetryPolicyCatalogInvalidEntry(SEInvalidRetryPolicyCatalogException)`; class `SERetryPolicyCatalogInvalidKey(SEInvalidRetryPolicyCatalogException)`; class `SERetryPolicyCatalogInvalidPolicies(SEInvalidRetryPolicyCatalogException)`; class `SERetryPolicyCatalogMissingDefault(SEInvalidRetryPolicyCatalogException)`
- `hscaffold.model.core.call.policy.exception`: re-exports `SEInvalidRetryPolicyException`, `SERetryPolicyInvalidAttempts`, `SERetryPolicyInvalidFactor`, `SERetryPolicyInvalidRetried`, `SERetryPolicyInvalidWaitS`, `SERetryPolicyInvalidWaitSMax`, `SERetryPolicyWaitAboveMax`
- `hscaffold.model.core.call.policy.exception.retry_policy_exceptions`: class `SEInvalidRetryPolicyException(SEInvalidModelException)`; class `SERetryPolicyInvalidAttempts(SEInvalidRetryPolicyException)`; class `SERetryPolicyInvalidFactor(SEInvalidRetryPolicyException)`; class `SERetryPolicyInvalidRetried(SEInvalidRetryPolicyException)`; class `SERetryPolicyInvalidWaitS(SEInvalidRetryPolicyException)`; class `SERetryPolicyInvalidWaitSMax(SEInvalidRetryPolicyException)`; class `SERetryPolicyWaitAboveMax(SEInvalidRetryPolicyException)`
- `hscaffold.model.core.call.policy.policy`: class `RetryPolicy(BaseModel)`
  - `ATTEMPTS_MIN: ClassVar[int]`
  - `ATTEMPTS_MAX: ClassVar[int]`
  - `WAIT_S_MIN: ClassVar[float]`
  - `WAIT_S_MAX: ClassVar[float]`
  - `FACTOR_MIN: ClassVar[float]`
  - `FACTOR_MAX: ClassVar[float]`
  - `MAX_WAIT_S_MIN: ClassVar[float]`
  - `MAX_WAIT_S_MAX: ClassVar[float]`
  - `ERROR_PATTERN: ClassVar[str]`
  - `attempts: int`
  - `wait_s: float`
  - `factor: float`
  - `max_wait_s: float`
  - `retried: List[str]`
  - `def retries(self, error: BaseException) -> bool`
  - `def wait_for(self, retries_made: int, asked_s: Optional[float]=None) -> float`

### T9.17

Commits on `origin/develop`: `c32a3c5da` T9.17: One agent kind per role.

- `hscaffold.engine.orchestrator.run.agent.exception`: re-exports `SEAgentKindCatalogUnreadable`, `SEAgentKindError`, `SEAgentOutputUnreadable`, `SEAgentRunError`, `SEAgentTimeout`, `SEAgentUnavailable`
- `hscaffold.engine.orchestrator.run.agent.exception.agent_kind_errors`: class `SEAgentKindError(SEError)`; class `SEAgentKindCatalogUnreadable(SEAgentKindError)`
- `hscaffold.engine.orchestrator.run.agent.request`: class `AgentRunRequestBuilder`
  - `SECTION: ClassVar[str]`
  - `READ_ONLY_TOOLS: ClassVar[Tuple[AgentTool, ...]]`
  - `EDITING_TOOLS: ClassVar[Tuple[AgentTool, ...]]`
  - `TURN_LIMIT_LINE: ClassVar[str]`
  - `def __init__(self, config: Optional[AppConfigFile]=None, logger: Optional[Logger]=None) -> None`
  - `def kind_catalog(self) -> AgentKindCatalog`
  - `def tier_for(self, kind: AgentKind) -> AgentTier`
  - `def tools_for(self, kind: AgentKind) -> List[AgentTool]`
  - `def timeout_for(self, kind: AgentKind) -> int`
  - `def read_only_kinds(self) -> List[AgentKind]`
  - `def instruction(self, prompt: str, max_turns: Optional[int]) -> str`
  - `def turn_limit(self, adapter: AiToolAdapter, tier: AgentTier) -> Optional[int]`
  - `def build(self, task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int, max_turns: Optional[int]=None) -> AgentRequest`
- `hscaffold.model.engine.orchestrator.run.agent.kind.catalog.catalog`: class `AgentKindCatalog(BaseModel)`
  - `kinds: Dict[AgentKind, AgentKindEntry]`
- `hscaffold.model.engine.orchestrator.run.agent.kind.catalog.exception`: re-exports `SEAgentKindCatalogInvalidKinds`, `SEAgentKindCatalogMissingKind`, `SEAgentKindCatalogUnknownKind`, `SEInvalidAgentKindCatalogException`
- `hscaffold.model.engine.orchestrator.run.agent.kind.catalog.exception.agent_kind_catalog_exceptions`: class `SEInvalidAgentKindCatalogException(SEInvalidModelException)`; class `SEAgentKindCatalogInvalidKinds(SEInvalidAgentKindCatalogException)`; class `SEAgentKindCatalogMissingKind(SEInvalidAgentKindCatalogException)`; class `SEAgentKindCatalogUnknownKind(SEInvalidAgentKindCatalogException)`
- `hscaffold.model.engine.orchestrator.run.agent.kind.entry.entry`: class `AgentKindEntry(BaseModel)`
  - `TIMEOUT_S_MIN: ClassVar[int]`
  - `tier: AgentTier`
  - `tools: AgentToolSet`
  - `timeout_s: int`
- `hscaffold.model.engine.orchestrator.run.agent.kind.entry.exception`: re-exports `SEAgentKindEntryInvalidTier`, `SEAgentKindEntryInvalidTimeout`, `SEAgentKindEntryInvalidTools`, `SEInvalidAgentKindEntryException`
- `hscaffold.model.engine.orchestrator.run.agent.kind.entry.exception.agent_kind_entry_exceptions`: class `SEInvalidAgentKindEntryException(SEInvalidModelException)`; class `SEAgentKindEntryInvalidTier(SEInvalidAgentKindEntryException)`; class `SEAgentKindEntryInvalidTimeout(SEInvalidAgentKindEntryException)`; class `SEAgentKindEntryInvalidTools(SEInvalidAgentKindEntryException)`
- `hscaffold.model.engine.orchestrator.run.agent.kind.enums`: class `AgentToolSet(StrEnum)`
- `hscaffold.model.extension.adapter.ai.run.enums`: class `AgentKind(StrEnum)`; class `AgentStatus(StrEnum)`; class `AgentTier(StrEnum)`; class `AgentTool(StrEnum)`

### T9.18

Commits on `origin/develop`: `54871def2` T9.18: A throwaway worktree for read-only calls.

- `hscaffold.engine.orchestrator.worktree.scratch.choice.choice`: class `ScratchChoice`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def for_no_tools(self, project: Path) -> ScratchSpace`
  - `async def for_read_only(self, project: Path, folder: Optional[Path]=None) -> ScratchSpace`
- `hscaffold.engine.orchestrator.worktree.scratch.digest.digest`: class `FolderDigest`
  - `def __init__(self, root: Path, logger: Optional[Logger]=None) -> None`
  - `def snapshot(self) -> List[FileDigest]`
  - `def changed(self, before: Sequence[FileDigest], after: Sequence[FileDigest]) -> List[str]`
- `hscaffold.engine.orchestrator.worktree.scratch.empty.empty`: class `EmptyFolder(ScratchSpace)`
  - `def __init__(self, project: Path, folder: Optional[Path]=None, logger: Optional[Logger]=None) -> None`
  - `async def prepare(self) -> ScratchArea`
  - `async def verify(self) -> None`
  - `async def dispose(self) -> None`
- `hscaffold.engine.orchestrator.worktree.scratch.exception`: re-exports `SEAgentWriteRefused`, `SEScratchError`, `SEScratchFolderOutsideError`, `SEScratchUnavailableError`
- `hscaffold.engine.orchestrator.worktree.scratch.exception.scratch_errors`: class `SEScratchError(SEError)`; class `SEAgentWriteRefused(SEScratchError)`; class `SEScratchFolderOutsideError(SEScratchError)`; class `SEScratchUnavailableError(SEScratchError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `def __init__(self, paths: Sequence[str], cause: str, action: str) -> None`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.engine.orchestrator.worktree.scratch.home.home`: class `ScratchHome`
  - `TICKET: ClassVar[str]`
  - `LOCK_SUFFIX: ClassVar[str]`
  - `PATCH_SUFFIX: ClassVar[str]`
  - `ACTION: ClassVar[str]`
  - `def __init__(self, root: Path, logger: Optional[Logger]=None) -> None`
  - `@property def path(self) -> Path`
  - `def new_task(self) -> str`
  - `def entry_path(self, task: str) -> Path`
  - `def lock_path(self, task: str) -> Path`
  - `def hold(self, task: str) -> FileLock`
  - `def free(self, task: str, lock: FileLock) -> None`
  - `async def sweep(self) -> int`
- `hscaffold.engine.orchestrator.worktree.scratch.scratch`: class `ScratchSpace(ABC)`
  - `def __init__(self, project: Path, folder: Optional[Path]=None, logger: Optional[Logger]=None) -> None`
  - `async def prepare(self) -> ScratchArea`
  - `async def verify(self) -> None`
  - `async def dispose(self) -> None`
- `hscaffold.engine.orchestrator.worktree.scratch.tree.tree`: class `ThrowawayWorktree(ScratchSpace)`
  - `ACTION: ClassVar[str]`
  - `def __init__(self, project: Path, folder: Optional[Path]=None, logger: Optional[Logger]=None) -> None`
  - `async def prepare(self) -> ScratchArea`
  - `async def verify(self) -> None`
  - `async def dispose(self) -> None`
- `hscaffold.engine.orchestrator.worktree.scratch.unisolated.unisolated`: class `UnisolatedFolder(ScratchSpace)`
  - `def __init__(self, project: Path, folder: Optional[Path]=None, logger: Optional[Logger]=None) -> None`
  - `async def prepare(self) -> ScratchArea`
  - `async def verify(self) -> None`
  - `async def dispose(self) -> None`
- `hscaffold.model.engine.orchestrator.worktree.scratch.enums`: class `ScratchKind(StrEnum)`
- `hscaffold.model.engine.orchestrator.worktree.scratch.exception`: re-exports `SEInvalidScratchAreaException`, `SEScratchAreaBaseTreeMismatch`, `SEScratchAreaInvalidBaseTree`, `SEScratchAreaInvalidKind`, `SEScratchAreaInvalidRoot`, `SEScratchAreaInvalidWorkdir`, `SEScratchAreaWorkdirOutsideRoot`
- `hscaffold.model.engine.orchestrator.worktree.scratch.exception.scratch_area_exceptions`: class `SEInvalidScratchAreaException(SEInvalidModelException)`; class `SEScratchAreaBaseTreeMismatch(SEInvalidScratchAreaException)`; class `SEScratchAreaInvalidBaseTree(SEInvalidScratchAreaException)`; class `SEScratchAreaInvalidKind(SEInvalidScratchAreaException)`; class `SEScratchAreaInvalidRoot(SEInvalidScratchAreaException)`; class `SEScratchAreaInvalidWorkdir(SEInvalidScratchAreaException)`; class `SEScratchAreaWorkdirOutsideRoot(SEInvalidScratchAreaException)`
- `hscaffold.model.engine.orchestrator.worktree.scratch.scratch`: class `ScratchArea(BaseModel)`
  - `OBJECT_ID_PATTERN: ClassVar[str]`
  - `kind: ScratchKind`
  - `root: Path`
  - `workdir: Path`
  - `base_tree: Optional[str]`
- `hscaffold.module.adoption.inference.inference.inference`: class `ConventionInference`
  - `RETRIES: ClassVar[int]`
  - `def __init__(self, root: Path, adapter: AiToolAdapter, config: InferenceConfig, logger: Optional[Logger]=None) -> None`
  - `async def infer(self, scan: Optional[ScanResult], rules: Sequence[ExtractedRule]) -> List[ExtractedRule]`

### T9.53

Commits on `origin/develop`: `13c66b47b` T9.53: The machine throttle and the heavy checks.

- `hscaffold.engine.orchestrator.limit.credit.check`: class `CreditCheck`
  - `POLL_INTERVAL_S: ClassVar[float]`
  - `def __init__(self, policy: CreditPolicy, folder: Optional[Path]=None, clock: Optional[Callable[[], datetime]]=None, poll_interval_s: Optional[float]=None, logger: Optional[Logger]=None) -> None`
  - `@property def folder(self) -> Path`
  - `@property def waiting(self) -> List[CreditWait]`
  - `def try_take(self, provider: str, task: str, share: CreditShare) -> Union[CreditGrant, CreditWait]`
  - `def shares(self, provider: str) -> List[CreditGrant]`
  - `def give_back(self, grant: CreditGrant) -> None`
  - `def active_hold(self, provider: str) -> Optional[CreditHold]`
  - `def report_rate_limit(self, provider: str, delay_s: Optional[float]=None, task: Optional[str]=None) -> CreditHold`
  - `async def take(self, provider: str, task: str, share: CreditShare, timeout_s: Optional[float]=None) -> CreditGrant`
- `hscaffold.engine.orchestrator.limit.throttle.exception`: re-exports `SEThrottleError`, `SEThrottleFolderError`
- `hscaffold.engine.orchestrator.limit.throttle.exception.throttle_errors`: class `SEThrottleError(SEError)`; class `SEThrottleFolderError(SEThrottleError)`
- `hscaffold.engine.orchestrator.limit.throttle.ledger.ledger`: class `ThrottleLedger`
  - `LOCK_TIMEOUT_S: ClassVar[float]`
  - `LEDGER_LOCK_NAME: ClassVar[str]`
  - `SLOTS_NAME: ClassVar[str]`
  - `SETTINGS_NAME: ClassVar[str]`
  - `STARTS_NAME: ClassVar[str]`
  - `JSON_SUFFIX: ClassVar[str]`
  - `LOCK_SUFFIX: ClassVar[str]`
  - `TEMPORARY_SUFFIX: ClassVar[str]`
  - `def __init__(self, folder: Path, logger: Optional[Logger]=None) -> None`
  - `@property def folder(self) -> Path`
  - `def lock(self) -> None`
  - `def unlock(self) -> None`
  - `def live_slots(self) -> List[ThrottleSlot]`
  - `def add_slot(self, slot: ThrottleSlot) -> None`
  - `def remove_slot(self, slot_id: str) -> bool`
  - `def starts(self, since: datetime) -> List[datetime]`
  - `def add_start(self, moment: datetime) -> None`
  - `def register(self, repository: str, config: OrchestratorThrottleConfig) -> None`
  - `def live_settings(self) -> List[OrchestratorThrottleConfig]`
- `hscaffold.engine.orchestrator.limit.throttle.setting.setting`: class `ThrottleSettingsReader`
  - `CONFIG_FILE: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def read(self, folder: Path) -> Optional[OrchestratorThrottleConfig]`
- `hscaffold.engine.orchestrator.limit.throttle.throttle`: class `MachineThrottle`
  - `POLL_INTERVAL_S: ClassVar[float]`
  - `def __init__(self, config: Optional[OrchestratorThrottleConfig], repository: str, run: Optional[str]=None, credit: Optional[CreditCheck]=None, folder: Optional[Path]=None, clock: Optional[Callable[[], datetime]]=None, poll_interval_s: Optional[float]=None, logger: Optional[Logger]=None) -> None`
  - `@property def folder(self) -> Path`
  - `@property def waiting(self) -> List[ThrottleWait]`
  - `def settings(self) -> Optional[OrchestratorThrottleConfig]`
  - `def try_take(self, task: str, provider: Optional[str]=None) -> Union[ThrottleSlot, ThrottleWait]`
  - `def give_back(self, slot: ThrottleSlot) -> None`
  - `def give_back_run(self, journal: RunJournal) -> List[str]`
  - `def state(self) -> ThrottleState`
  - `async def take(self, task: str, provider: Optional[str]=None) -> ThrottleSlot`
- `hscaffold.engine.orchestrator.run.agent.agent`: class `AgentRun(AsyncRunnable)`
  - `RUN_CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]]`
  - `STATUS_KEY: ClassVar[str]`
  - `def __init__(self, adapter: AiToolAdapter, request: AgentRequest, throttle: Optional[MachineThrottle]=None, logger: Optional[Logger]=None) -> None`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`
- `hscaffold.engine.orchestrator.run.agent.factory.factory`: class `AgentRunFactory(RunnableFactory[AgentRun])`
  - `def __init__(self, adapter: AiToolAdapter, request: AgentRequest, throttle: Optional[MachineThrottle]=None, logger: Optional[Logger]=None) -> None`
  - `def create(self) -> AgentRun`
- `hscaffold.engine.orchestrator.run.command.command`: class `FixedCommand(AsyncRunnable)`
  - `def __init__(self, argv: List[str], cwd: Path, environment: Optional[Mapping[str, str]]=None, logger: Optional[Logger]=None) -> None`
  - `@property def argv(self) -> List[str]`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`
- `hscaffold.engine.orchestrator.run.command.factory.factory`: class `FixedCommandFactory(RunnableFactory[FixedCommand])`
  - `def __init__(self, argv: List[str], cwd: Path, environment: Optional[Mapping[str, str]]=None, logger: Optional[Logger]=None) -> None`
  - `def create(self) -> FixedCommand`
- `hscaffold.engine.orchestrator.run.scratch.exception`: re-exports `SEScratchError`, `SEScratchFolderError`
- `hscaffold.engine.orchestrator.run.scratch.exception.scratch_errors`: class `SEScratchError(SEError)`; class `SEScratchFolderError(SEScratchError)`
- `hscaffold.engine.orchestrator.run.scratch.scratch`: class `ScratchFolder`
  - `SUFFIX: ClassVar[str]`
  - `VARIABLES: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, beside: Path, run: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `@property def path(self) -> Path`
  - `def create(self) -> Path`
  - `def apply(self, environment: Dict[str, str]) -> None`
  - `def remove(self) -> None`
- `hscaffold.model.core.config.orchestrator.config`: class `OrchestratorConfig(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `AGENTS_MIN: ClassVar[int]`
  - `PERCENT_MIN: ClassVar[int]`
  - `PERCENT_MAX: ClassVar[int]`
  - `REPORT_INTERVAL_S_MIN: ClassVar[int]`
  - `ROLE_PATTERN: ClassVar[str]`
  - `TOOL_PATTERN: ClassVar[str]`
  - `NAME_PATTERN: ClassVar[str]`
  - `DEFAULT_HAND_BACK_WAIT_S: ClassVar[int]`
  - `HAND_BACK_WAIT_S_MIN: ClassVar[int]`
  - `max_agents: int`
  - `max_cpu_percent: int`
  - `max_memory_percent: int`
  - `report_interval_s: int`
  - `ci_roles: Optional[Dict[str, List[str]]]`
  - `workflow: Optional[str]`
  - `routing: Optional[Dict[str, str]]`
  - `throttle: Optional[OrchestratorThrottleConfig]`
  - `hand_back_wait_s: Optional[int]`
  - `def serialize_section(self, handler: SerializerFunctionWrapHandler) -> Dict[str, JsonValue]`
  - `@property def effective_hand_back_wait_s(self) -> int`
- `hscaffold.model.core.config.orchestrator.exception`: re-exports `SEInvalidOrchestratorConfigException`, `SEOrchestratorConfigInvalidCiRoles`, `SEOrchestratorConfigInvalidHandBackWait`, `SEOrchestratorConfigInvalidMaxAgents`, `SEOrchestratorConfigInvalidMaxCpuPercent`, `SEOrchestratorConfigInvalidMaxMemoryPercent`, `SEOrchestratorConfigInvalidReportInterval`, `SEOrchestratorConfigInvalidRouting`, `SEOrchestratorConfigInvalidThrottle`, `SEOrchestratorConfigInvalidWorkflow`
- `hscaffold.model.core.config.orchestrator.exception.orchestrator_config_exceptions`: class `SEInvalidOrchestratorConfigException(SEInvalidHarnessConfigException)`; class `SEOrchestratorConfigInvalidCiRoles(SEInvalidOrchestratorConfigException)`; class `SEOrchestratorConfigInvalidHandBackWait(SEInvalidOrchestratorConfigException)`; class `SEOrchestratorConfigInvalidMaxAgents(SEInvalidOrchestratorConfigException)`; class `SEOrchestratorConfigInvalidMaxCpuPercent(SEInvalidOrchestratorConfigException)`; class `SEOrchestratorConfigInvalidMaxMemoryPercent(SEInvalidOrchestratorConfigException)`; class `SEOrchestratorConfigInvalidReportInterval(SEInvalidOrchestratorConfigException)`; class `SEOrchestratorConfigInvalidRouting(SEInvalidOrchestratorConfigException)`; class `SEOrchestratorConfigInvalidThrottle(SEInvalidOrchestratorConfigException)`; class `SEOrchestratorConfigInvalidWorkflow(SEInvalidOrchestratorConfigException)`
- `hscaffold.model.core.config.orchestrator.throttle.config`: class `OrchestratorThrottleConfig(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `MAX_RUNNING_MIN: ClassVar[int]`
  - `MAX_STARTS_PER_MINUTE_MIN: ClassVar[int]`
  - `START_WINDOW_S_MIN: ClassVar[int]`
  - `MAX_HOLD_S_MIN: ClassVar[int]`
  - `WAIT_LIMIT_S_MIN: ClassVar[int]`
  - `max_running: int`
  - `max_starts_per_minute: int`
  - `start_window_s: int`
  - `max_hold_s: int`
  - `wait_limit_s: int`
  - `def stricter(self, other: OrchestratorThrottleConfig) -> OrchestratorThrottleConfig`
- `hscaffold.model.core.config.orchestrator.throttle.exception`: re-exports `SEInvalidOrchestratorThrottleConfigException`, `SEOrchestratorThrottleConfigInvalidMaxHold`, `SEOrchestratorThrottleConfigInvalidMaxRunning`, `SEOrchestratorThrottleConfigInvalidMaxStartsPerMinute`, `SEOrchestratorThrottleConfigInvalidStartWindow`, `SEOrchestratorThrottleConfigInvalidWaitLimit`
- `hscaffold.model.core.config.orchestrator.throttle.exception.orchestrator_throttle_config_exceptions`: class `SEInvalidOrchestratorThrottleConfigException(SEInvalidHarnessConfigException)`; class `SEOrchestratorThrottleConfigInvalidMaxHold(SEInvalidOrchestratorThrottleConfigException)`; class `SEOrchestratorThrottleConfigInvalidMaxRunning(SEInvalidOrchestratorThrottleConfigException)`; class `SEOrchestratorThrottleConfigInvalidMaxStartsPerMinute(SEInvalidOrchestratorThrottleConfigException)`; class `SEOrchestratorThrottleConfigInvalidStartWindow(SEInvalidOrchestratorThrottleConfigException)`; class `SEOrchestratorThrottleConfigInvalidWaitLimit(SEInvalidOrchestratorThrottleConfigException)`
- `hscaffold.model.engine.orchestrator.limit.credit.hold.exception`: re-exports `SECreditHoldInvalidBackoffStep`, `SECreditHoldInvalidMetBy`, `SECreditHoldInvalidReportedAt`, `SECreditHoldInvalidUntil`, `SEInvalidCreditHoldException`
- `hscaffold.model.engine.orchestrator.limit.credit.hold.exception.credit_hold_exceptions`: class `SEInvalidCreditHoldException(SEInvalidModelException)`; class `SECreditHoldInvalidBackoffStep(SEInvalidCreditHoldException)`; class `SECreditHoldInvalidMetBy(SEInvalidCreditHoldException)`; class `SECreditHoldInvalidReportedAt(SEInvalidCreditHoldException)`; class `SECreditHoldInvalidUntil(SEInvalidCreditHoldException)`
- `hscaffold.model.engine.orchestrator.limit.credit.hold.hold`: class `CreditHold(BaseModel)`
  - `BACKOFF_STEP_MIN: ClassVar[int]`
  - `until: datetime`
  - `reported_at: datetime`
  - `backoff_step: int`
  - `met_by: Optional[str]`
  - `def active(self, now: datetime) -> bool`
- `hscaffold.model.engine.orchestrator.limit.throttle.slot.exception`: re-exports `SEInvalidThrottleSlotException`, `SEThrottleSlotInvalidForced`, `SEThrottleSlotInvalidRepository`, `SEThrottleSlotInvalidRun`, `SEThrottleSlotInvalidSlotId`, `SEThrottleSlotInvalidTakenAt`, `SEThrottleSlotInvalidTask`, `SEThrottleSlotInvalidWarning`
- `hscaffold.model.engine.orchestrator.limit.throttle.slot.exception.throttle_slot_exceptions`: class `SEInvalidThrottleSlotException(SEInvalidModelException)`; class `SEThrottleSlotInvalidForced(SEInvalidThrottleSlotException)`; class `SEThrottleSlotInvalidRepository(SEInvalidThrottleSlotException)`; class `SEThrottleSlotInvalidRun(SEInvalidThrottleSlotException)`; class `SEThrottleSlotInvalidSlotId(SEInvalidThrottleSlotException)`; class `SEThrottleSlotInvalidTakenAt(SEInvalidThrottleSlotException)`; class `SEThrottleSlotInvalidTask(SEInvalidThrottleSlotException)`; class `SEThrottleSlotInvalidWarning(SEInvalidThrottleSlotException)`
- `hscaffold.model.engine.orchestrator.limit.throttle.slot.slot`: class `ThrottleSlot(BaseModel)`
  - `SLOT_ID_PATTERN: ClassVar[str]`
  - `slot_id: Optional[str]`
  - `repository: str`
  - `run: Optional[str]`
  - `task: str`
  - `taken_at: datetime`
  - `forced: bool`
  - `warning: Optional[str]`
- `hscaffold.model.engine.orchestrator.limit.throttle.state.exception`: re-exports `SEInvalidThrottleStateException`, `SEThrottleStateInvalidHoldMetBy`, `SEThrottleStateInvalidHoldUntil`, `SEThrottleStateInvalidMaxRunning`, `SEThrottleStateInvalidMaxStarts`, `SEThrottleStateInvalidRunning`, `SEThrottleStateInvalidStarts`, `SEThrottleStateInvalidWaits`, `SEThrottleStateInvalidWarnings`, `SEThrottleStateInvalidWindow`
- `hscaffold.model.engine.orchestrator.limit.throttle.state.exception.throttle_state_exceptions`: class `SEInvalidThrottleStateException(SEInvalidModelException)`; class `SEThrottleStateInvalidHoldMetBy(SEInvalidThrottleStateException)`; class `SEThrottleStateInvalidHoldUntil(SEInvalidThrottleStateException)`; class `SEThrottleStateInvalidMaxRunning(SEInvalidThrottleStateException)`; class `SEThrottleStateInvalidMaxStarts(SEInvalidThrottleStateException)`; class `SEThrottleStateInvalidRunning(SEInvalidThrottleStateException)`; class `SEThrottleStateInvalidStarts(SEInvalidThrottleStateException)`; class `SEThrottleStateInvalidWaits(SEInvalidThrottleStateException)`; class `SEThrottleStateInvalidWarnings(SEInvalidThrottleStateException)`; class `SEThrottleStateInvalidWindow(SEInvalidThrottleStateException)`
- `hscaffold.model.engine.orchestrator.limit.throttle.state.state`: class `ThrottleState(BaseModel)`
  - `RUNNING_MIN: ClassVar[int]`
  - `MAX_RUNNING_MIN: ClassVar[int]`
  - `STARTS_MIN: ClassVar[int]`
  - `MAX_STARTS_MIN: ClassVar[int]`
  - `WINDOW_S_MIN: ClassVar[int]`
  - `running: int`
  - `max_running: int`
  - `starts: int`
  - `max_starts: int`
  - `window_s: int`
  - `hold_until: Optional[datetime]`
- … 85 more line(s) left out: read the files above.
