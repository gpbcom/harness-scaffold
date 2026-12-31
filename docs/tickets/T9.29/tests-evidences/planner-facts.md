# 🧭 Planner facts: T9.29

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

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/module/ticket/run/factory, src/hscaffold/module/ticket/run/wave, tests/module/ticket/run/wave). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

| Folder | Python files | Open tickets adding files |
| --- | --- | --- |
| `tests/module/ticket/run/wave` | 5 of 5 | none |

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T9.19

Commits on `origin/develop`: `4cca2cb58` T9.19: The one-shot agent call, with its credit, journal and cost.

- `hscaffold.engine.orchestrator.run.agent.call.call`: class `OneShotAgent(AsyncRunnable, Generic[AnswerT])`
  - `POLICY: ClassVar[str]`
  - `def __init__(self, kind: AgentKind, task: str, brief: str, answer: Type[AnswerT], config: HarnessConfig, project: Path, folder: Optional[Path]=None, ticket: Optional[str]=None, command: Optional[str]=None, routing: Optional[AgentRouting]=None, requests: Optional[AgentRunRequestBuilder]=None, throttle: Optional[MachineThrottle]=None, credit: Optional[CreditCheck]=None, journal: Optional[CallJournal]=None, logger: Optional[Logger]=None) -> None`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`
- `hscaffold.engine.orchestrator.run.agent.call.factory.factory`: class `OneShotAgentFactory(RunnableFactory[OneShotAgent[AnswerT]], Generic[AnswerT])`
  - `def __init__(self, kind: AgentKind, task: str, brief: str, answer: Type[AnswerT], config: HarnessConfig, project: Path, folder: Optional[Path]=None, ticket: Optional[str]=None, command: Optional[str]=None, routing: Optional[AgentRouting]=None, requests: Optional[AgentRunRequestBuilder]=None, throttle: Optional[MachineThrottle]=None, credit: Optional[CreditCheck]=None, journal: Optional[CallJournal]=None, logger: Optional[Logger]=None) -> None`
  - `def create(self) -> OneShotAgent[AnswerT]`
- `hscaffold.engine.orchestrator.run.agent.call.usage.usage`: class `CallUsageMeter`
  - `def __init__(self, catalog: Optional[ProviderCatalog]=None, logger: Optional[Logger]=None) -> None`
  - `def add(self, output: AgentOutput) -> None`
  - `def usage(self) -> CallUsage`
- `hscaffold.engine.orchestrator.run.agent.exception`: re-exports `SEAgentAnswerInvalid`, `SEAgentKindCatalogUnreadable`, `SEAgentKindError`, `SEAgentNotDone`, `SEAgentOutputUnreadable`, `SEAgentRunError`, `SEAgentTimeout`, `SEAgentUnavailable`
- `hscaffold.engine.orchestrator.run.agent.exception.agent_run_errors`: class `SEAgentRunError(SEError)`; class `SEAgentAnswerInvalid(SEAgentRunError)`; class `SEAgentNotDone(SEAgentRunError)`; class `SEAgentOutputUnreadable(SEAgentRunError)`; class `SEAgentTimeout(SEAgentRunError)`; class `SEAgentUnavailable(SEAgentRunError)`
  - `def __init__(self, task_id: str, tool: str, cause: str, action: str) -> None`
  - `def __init__(self, task_id: str, tool: str, kind: str, field: str, cause: str, action: str) -> None`
  - `def __init__(self, task_id: str, tool: str, status: str, cause: str, action: str) -> None`
- `hscaffold.engine.orchestrator.run.journal.call.call`: class `CallJournal`
  - `FILE_NAME: ClassVar[str]`
  - `GIT_FOLDER: ClassVar[str]`
  - `ENGINE_FOLDER: ClassVar[str]`
  - `HOME_FOLDER: ClassVar[str]`
  - `CALLS_FOLDER: ClassVar[str]`
  - `SUFFIX: ClassVar[str]`
  - `LOCK_SUFFIX: ClassVar[str]`
  - `LOCK_TIMEOUT_S: ClassVar[float]`
  - `def __init__(self, project: Path, home: Optional[Path]=None, logger: Optional[Logger]=None) -> None`
  - `@property def path(self) -> Path`
  - `def append(self, record: CallRecord) -> None`
  - `def read(self) -> List[CallRecord]`
- `hscaffold.engine.orchestrator.run.journal.call.exception`: re-exports `SECallJournalError`, `SECallJournalUnreadable`, `SECallJournalUnwritable`
- `hscaffold.engine.orchestrator.run.journal.call.exception.call_journal_errors`: class `SECallJournalError(SEError)`; class `SECallJournalUnreadable(SECallJournalError)`; class `SECallJournalUnwritable(SECallJournalError)`
- `hscaffold.model.core.config.orchestrator.config`: class `OrchestratorConfig(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `AGENTS_MIN: ClassVar[int]`
  - `PERCENT_MIN: ClassVar[int]`
  - `PERCENT_MAX: ClassVar[int]`
  - `REPORT_INTERVAL_S_MIN: ClassVar[int]`
  - `STALL_AFTER_S_MIN: ClassVar[int]`
  - `ROLE_PATTERN: ClassVar[str]`
  - `TOOL_PATTERN: ClassVar[str]`
  - `NAME_PATTERN: ClassVar[str]`
  - `DEFAULT_HAND_BACK_WAIT_S: ClassVar[int]`
  - `HAND_BACK_WAIT_S_MIN: ClassVar[int]`
  - `max_agents: int`
  - `max_cpu_percent: int`
  - `max_memory_percent: int`
  - `report_interval_s: int`
  - `stall_after_s: int`
  - `ci_roles: Optional[Dict[str, List[str]]]`
  - `workflow: Optional[str]`
  - `routing: Optional[Dict[str, str]]`
  - `throttle: Optional[OrchestratorThrottleConfig]`
  - `hand_back_wait_s: Optional[int]`
  - `credit: Optional[CreditPolicy]`
  - `def serialize_section(self, handler: SerializerFunctionWrapHandler) -> Dict[str, JsonValue]`
  - `@property def effective_hand_back_wait_s(self) -> int`
- `hscaffold.model.core.config.orchestrator.exception`: re-exports `SEInvalidOrchestratorConfigException`, `SEOrchestratorConfigInvalidCiRoles`, `SEOrchestratorConfigInvalidCredit`, `SEOrchestratorConfigInvalidHandBackWait`, `SEOrchestratorConfigInvalidMaxAgents`, `SEOrchestratorConfigInvalidMaxCpuPercent`, `SEOrchestratorConfigInvalidMaxMemoryPercent`, `SEOrchestratorConfigInvalidReportInterval`, `SEOrchestratorConfigInvalidRouting`, `SEOrchestratorConfigInvalidStallAfter`, `SEOrchestratorConfigInvalidThrottle`, `SEOrchestratorConfigInvalidWorkflow`
- `hscaffold.model.core.config.orchestrator.exception.orchestrator_config_exceptions`: class `SEInvalidOrchestratorConfigException(SEInvalidHarnessConfigException)`; class `SEOrchestratorConfigInvalidCiRoles(SEInvalidOrchestratorConfigException)`; class `SEOrchestratorConfigInvalidCredit(SEInvalidOrchestratorConfigException)`; class `SEOrchestratorConfigInvalidHandBackWait(SEInvalidOrchestratorConfigException)`; class `SEOrchestratorConfigInvalidMaxAgents(SEInvalidOrchestratorConfigException)`; class `SEOrchestratorConfigInvalidMaxCpuPercent(SEInvalidOrchestratorConfigException)`; class `SEOrchestratorConfigInvalidMaxMemoryPercent(SEInvalidOrchestratorConfigException)`; class `SEOrchestratorConfigInvalidReportInterval(SEInvalidOrchestratorConfigException)`; class `SEOrchestratorConfigInvalidRouting(SEInvalidOrchestratorConfigException)`; class `SEOrchestratorConfigInvalidStallAfter(SEInvalidOrchestratorConfigException)`; class `SEOrchestratorConfigInvalidThrottle(SEInvalidOrchestratorConfigException)`; class `SEOrchestratorConfigInvalidWorkflow(SEInvalidOrchestratorConfigException)`
- `hscaffold.model.engine.orchestrator.run.journal.call.call`: class `CallRecord(BaseModel)`
  - `NOT_KNOWN: ClassVar[str]`
  - `CALL_PATTERN: ClassVar[str]`
  - `ERROR_PATTERN: ClassVar[str]`
  - `ATTEMPTS_MIN: ClassVar[int]`
  - `WAITED_S_MIN: ClassVar[float]`
  - `TOKENS_MIN: ClassVar[int]`
  - `COST_MIN: ClassVar[float]`
  - `call: str`
  - `kind: AgentKind`
  - `task: str`
  - `ticket: Optional[str]`
  - `command: Optional[str]`
  - `tool: str`
  - `provider: Optional[str]`
  - `model: Optional[str]`
  - `reasoning: Optional[ReasoningLevel]`
  - `started: datetime`
  - `ended: datetime`
  - `attempts: int`
  - `waited_s: float`
  - `status: CallStatus`
  - `error: Optional[str]`
  - `tokens: Optional[Dict[str, int]]`
  - `cost: Optional[float]`
  - `def serialize_unknown(self, value: Union[Dict[str, int], float, None]) -> Union[Dict[str, int], float, str]`
  - `def line(self) -> str`
- `hscaffold.model.engine.orchestrator.run.journal.call.enums`: class `CallStatus(StrEnum)`
- `hscaffold.model.engine.orchestrator.run.journal.call.exception`: re-exports `SECallRecordEndedBeforeStarted`, `SECallRecordInvalidAttempts`, `SECallRecordInvalidCall`, `SECallRecordInvalidCommand`, `SECallRecordInvalidCost`, `SECallRecordInvalidEnded`, `SECallRecordInvalidError`, `SECallRecordInvalidKind`, `SECallRecordInvalidModel`, `SECallRecordInvalidProvider`, `SECallRecordInvalidReasoning`, `SECallRecordInvalidStarted`, `SECallRecordInvalidStatus`, `SECallRecordInvalidTask`, `SECallRecordInvalidTicket`, `SECallRecordInvalidTokens`, `SECallRecordInvalidTool`, `SECallRecordInvalidWaitedS`, `SEInvalidCallRecordException`
- `hscaffold.model.engine.orchestrator.run.journal.call.exception.call_record_exceptions`: class `SEInvalidCallRecordException(SEInvalidModelException)`; class `SECallRecordEndedBeforeStarted(SEInvalidCallRecordException)`; class `SECallRecordInvalidAttempts(SEInvalidCallRecordException)`; class `SECallRecordInvalidCall(SEInvalidCallRecordException)`; class `SECallRecordInvalidCommand(SEInvalidCallRecordException)`; class `SECallRecordInvalidCost(SEInvalidCallRecordException)`; class `SECallRecordInvalidEnded(SEInvalidCallRecordException)`; class `SECallRecordInvalidError(SEInvalidCallRecordException)`; class `SECallRecordInvalidKind(SEInvalidCallRecordException)`; class `SECallRecordInvalidModel(SEInvalidCallRecordException)`; class `SECallRecordInvalidProvider(SEInvalidCallRecordException)`; class `SECallRecordInvalidReasoning(SEInvalidCallRecordException)`; class `SECallRecordInvalidStarted(SEInvalidCallRecordException)`; class `SECallRecordInvalidStatus(SEInvalidCallRecordException)`; class `SECallRecordInvalidTask(SEInvalidCallRecordException)`; class `SECallRecordInvalidTicket(SEInvalidCallRecordException)`; class `SECallRecordInvalidTokens(SEInvalidCallRecordException)`; class `SECallRecordInvalidTool(SEInvalidCallRecordException)`; class `SECallRecordInvalidWaitedS(SEInvalidCallRecordException)`
- `hscaffold.model.engine.orchestrator.run.journal.call.usage.exception`: re-exports `SECallUsageInvalidCost`, `SECallUsageInvalidTokens`, `SEInvalidCallUsageException`
- `hscaffold.model.engine.orchestrator.run.journal.call.usage.exception.call_usage_exceptions`: class `SEInvalidCallUsageException(SEInvalidModelException)`; class `SECallUsageInvalidCost(SEInvalidCallUsageException)`; class `SECallUsageInvalidTokens(SEInvalidCallUsageException)`
- `hscaffold.model.engine.orchestrator.run.journal.call.usage.usage`: class `CallUsage(BaseModel)`
  - `NOT_KNOWN: ClassVar[str]`
  - `TOKENS_MIN: ClassVar[int]`
  - `COST_MIN: ClassVar[float]`
  - `tokens: Optional[Dict[str, int]]`
  - `cost: Optional[float]`
- `hscaffold.model.extension.adapter.ai.run.output.exception`: re-exports `SEAgentOutputInvalidCostUsd`, `SEAgentOutputInvalidRateLimited`, `SEAgentOutputInvalidRefusals`, `SEAgentOutputInvalidResult`, `SEAgentOutputInvalidText`, `SEAgentOutputInvalidTokens`, `SEAgentOutputInvalidToolCalls`, `SEInvalidAgentOutputException`
- `hscaffold.model.extension.adapter.ai.run.output.exception.agent_output_exceptions`: class `SEInvalidAgentOutputException(SEInvalidModelException)`; class `SEAgentOutputInvalidCostUsd(SEInvalidAgentOutputException)`; class `SEAgentOutputInvalidRateLimited(SEInvalidAgentOutputException)`; class `SEAgentOutputInvalidRefusals(SEInvalidAgentOutputException)`; class `SEAgentOutputInvalidResult(SEInvalidAgentOutputException)`; class `SEAgentOutputInvalidText(SEInvalidAgentOutputException)`; class `SEAgentOutputInvalidTokens(SEInvalidAgentOutputException)`; class `SEAgentOutputInvalidToolCalls(SEInvalidAgentOutputException)`
- `hscaffold.model.extension.adapter.ai.run.output.output`: class `AgentOutput(BaseModel)`
  - `COST_USD_MIN: ClassVar[float]`
  - `text: str`
  - `result: Optional[Dict[str, JsonValue]]`
  - `tokens: Optional[Dict[str, int]]`
  - `rate_limited: bool`
  - `cost_usd: Optional[float]`
  - `tool_calls: Optional[Dict[str, int]]`
  - `refusals: Optional[List[HookRefusal]]`
- `hscaffold.model.extension.adapter.ai.run.request.exception`: re-exports `SEAgentRequestInvalidAgentKind`, `SEAgentRequestInvalidMaxTurns`, `SEAgentRequestInvalidPrompt`, `SEAgentRequestInvalidReasoning`, `SEAgentRequestInvalidTaskId`, `SEAgentRequestInvalidTier`, `SEAgentRequestInvalidTimeout`, `SEAgentRequestInvalidTools`, `SEAgentRequestInvalidWorktree`, `SEInvalidAgentRequestException`
- `hscaffold.model.extension.adapter.ai.run.request.exception.agent_request_exceptions`: class `SEInvalidAgentRequestException(SEInvalidModelException)`; class `SEAgentRequestInvalidAgentKind(SEInvalidAgentRequestException)`; class `SEAgentRequestInvalidMaxTurns(SEInvalidAgentRequestException)`; class `SEAgentRequestInvalidPrompt(SEInvalidAgentRequestException)`; class `SEAgentRequestInvalidReasoning(SEInvalidAgentRequestException)`; class `SEAgentRequestInvalidTaskId(SEInvalidAgentRequestException)`; class `SEAgentRequestInvalidTier(SEInvalidAgentRequestException)`; class `SEAgentRequestInvalidTimeout(SEInvalidAgentRequestException)`; class `SEAgentRequestInvalidTools(SEInvalidAgentRequestException)`; class `SEAgentRequestInvalidWorktree(SEInvalidAgentRequestException)`
- `hscaffold.model.extension.adapter.ai.run.request.request`: class `AgentRequest(BaseModel)`
  - `TIMEOUT_S_MIN: ClassVar[int]`
  - `TURNS_MIN: ClassVar[int]`
  - `task_id: str`
  - `agent_kind: Optional[AgentKind]`
  - `tier: AgentTier`
  - `prompt: str`
  - `tools: List[AgentTool]`
  - `worktree: str`
  - `timeout_s: int`
  - `reasoning: Optional[ReasoningLevel]`
  - `max_turns: Optional[int]`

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
  - `STALL_AFTER_S_MIN: ClassVar[int]`
  - `ROLE_PATTERN: ClassVar[str]`
  - `TOOL_PATTERN: ClassVar[str]`
  - `NAME_PATTERN: ClassVar[str]`
  - `DEFAULT_HAND_BACK_WAIT_S: ClassVar[int]`
  - `HAND_BACK_WAIT_S_MIN: ClassVar[int]`
  - `max_agents: int`
  - `max_cpu_percent: int`
  - `max_memory_percent: int`
  - `report_interval_s: int`
  - `stall_after_s: int`
  - `ci_roles: Optional[Dict[str, List[str]]]`
  - `workflow: Optional[str]`
  - `routing: Optional[Dict[str, str]]`
  - `throttle: Optional[OrchestratorThrottleConfig]`
  - `hand_back_wait_s: Optional[int]`
  - `credit: Optional[CreditPolicy]`
  - `def serialize_section(self, handler: SerializerFunctionWrapHandler) -> Dict[str, JsonValue]`
  - `@property def effective_hand_back_wait_s(self) -> int`
- `hscaffold.model.core.config.orchestrator.exception`: re-exports `SEInvalidOrchestratorConfigException`, `SEOrchestratorConfigInvalidCiRoles`, `SEOrchestratorConfigInvalidCredit`, `SEOrchestratorConfigInvalidHandBackWait`, `SEOrchestratorConfigInvalidMaxAgents`, `SEOrchestratorConfigInvalidMaxCpuPercent`, `SEOrchestratorConfigInvalidMaxMemoryPercent`, `SEOrchestratorConfigInvalidReportInterval`, `SEOrchestratorConfigInvalidRouting`, `SEOrchestratorConfigInvalidStallAfter`, `SEOrchestratorConfigInvalidThrottle`, `SEOrchestratorConfigInvalidWorkflow`
- `hscaffold.model.core.config.orchestrator.exception.orchestrator_config_exceptions`: class `SEInvalidOrchestratorConfigException(SEInvalidHarnessConfigException)`; class `SEOrchestratorConfigInvalidCiRoles(SEInvalidOrchestratorConfigException)`; class `SEOrchestratorConfigInvalidCredit(SEInvalidOrchestratorConfigException)`; class `SEOrchestratorConfigInvalidHandBackWait(SEInvalidOrchestratorConfigException)`; class `SEOrchestratorConfigInvalidMaxAgents(SEInvalidOrchestratorConfigException)`; class `SEOrchestratorConfigInvalidMaxCpuPercent(SEInvalidOrchestratorConfigException)`; class `SEOrchestratorConfigInvalidMaxMemoryPercent(SEInvalidOrchestratorConfigException)`; class `SEOrchestratorConfigInvalidReportInterval(SEInvalidOrchestratorConfigException)`; class `SEOrchestratorConfigInvalidRouting(SEInvalidOrchestratorConfigException)`; class `SEOrchestratorConfigInvalidStallAfter(SEInvalidOrchestratorConfigException)`; class `SEOrchestratorConfigInvalidThrottle(SEInvalidOrchestratorConfigException)`; class `SEOrchestratorConfigInvalidWorkflow(SEInvalidOrchestratorConfigException)`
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
- … 88 more line(s) left out: read the files above.
