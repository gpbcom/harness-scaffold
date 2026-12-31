# 🧭 Planner facts: T9.32

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `79e1d9516` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T9.20** (open): `docs/technical/interfaces/ai-tool.md`, `src/hscaffold/extension/adapter/ai/README.md`, `src/hscaffold/extension/adapter/ai/antigravity/README.md`, `src/hscaffold/extension/adapter/ai/antigravity/antigravity.py`, `src/hscaffold/extension/adapter/ai/claude/README.md`, `src/hscaffold/extension/adapter/ai/claude/claude.py`, `src/hscaffold/extension/adapter/ai/codex/README.md`, `src/hscaffold/extension/adapter/ai/codex/codex.py`, `src/hscaffold/extension/adapter/ai/common/README.md`, `src/hscaffold/extension/adapter/ai/common/md.py`, `src/hscaffold/extension/adapter/ai/cursor/README.md`, `src/hscaffold/extension/adapter/ai/cursor/cursor.py`, `src/hscaffold/extension/adapter/ai/gemini/README.md`, `src/hscaffold/extension/adapter/ai/gemini/gemini.py`, `src/hscaffold/extension/adapter/ai/opencode/README.md`, `src/hscaffold/extension/adapter/ai/opencode/opencode.py`, `src/hscaffold/extension/adapter/ai/output.py`, `src/hscaffold/model/extension/adapter/ai/enums.py`, `tests/contract/README.md`, `tests/contract/ai/catalog/conftest.py`, `tests/contract/ai/common/test_lack.py`, `tests/contract/ai/contract.py`, `tests/contract/ai/fake/blind_ai_tool.py`, `tests/contract/ai/fake/claim_ai_tool.py`, `tests/contract/ai/fake/tool.py`, `tests/contract/ai/headless/conftest.py`, `tests/contract/ai/opencode/test_lacks.py`, `tests/contract/ai/test_contract.py`, `tests/contract/ai/test_failures.py`, `tests/engine/orchestrator/pack/check/capability/test_capability.py`, `tests/extension/adapter/ai/antigravity/test_lacks.py`, `tests/extension/adapter/ai/claude/claude/test_tool.py`, `tests/extension/adapter/ai/codex/test_lacks.py`, `tests/extension/adapter/ai/cursor/test_lacks.py`, `tests/extension/adapter/ai/gemini/test_lacks.py`, `tests/extension/adapter/ai/output/limited_reader.py`, `tests/extension/adapter/ai/output/test_limit.py`, `tests/model/extension/adapter/ai/test_enums.py`, `tests/module/lifecycle/doctor/layer/test_layer.py`, `tests/module/lifecycle/doctor/rate/test_lack.py`
- **T9.21** (open): `src/hscaffold/model/module/adoption/README.md`, `src/hscaffold/model/module/adoption/inference/answer/__init__.py`, `src/hscaffold/model/module/adoption/inference/answer/answer.py`, `src/hscaffold/model/module/adoption/inference/answer/exception/__init__.py`, `src/hscaffold/model/module/adoption/inference/answer/exception/inference_answer_exceptions.py`, `src/hscaffold/model/module/adoption/screen/answer/__init__.py`, `src/hscaffold/model/module/adoption/screen/answer/answer.py`, `src/hscaffold/model/module/adoption/screen/answer/exception/__init__.py`, `src/hscaffold/model/module/adoption/screen/answer/exception/drawing_answer_exceptions.py`, `src/hscaffold/model/module/qa/README.md`, `src/hscaffold/model/module/qa/persona/answer/__init__.py`, `src/hscaffold/model/module/qa/persona/answer/answer.py`, `src/hscaffold/model/module/qa/persona/answer/exception/__init__.py`, `src/hscaffold/model/module/qa/persona/answer/exception/persona_answer_exceptions.py`, `src/hscaffold/module/adoption/README.md`, `src/hscaffold/module/adoption/inference/answer/answer.py`, `src/hscaffold/module/adoption/inference/exception/__init__.py`, `src/hscaffold/module/adoption/inference/exception/inference_errors.py`, `src/hscaffold/module/adoption/inference/inference/inference.py`, `src/hscaffold/module/adoption/inference/request/__init__.py`, `src/hscaffold/module/adoption/inference/request/request.py`, `src/hscaffold/module/adoption/inference/step/step.py`, `src/hscaffold/module/adoption/screen/spec/agent/agent.py`, `src/hscaffold/module/adoption/screen/spec/drawing/drawing.py`, `src/hscaffold/module/qa/README.md`, `src/hscaffold/module/qa/persona/agent/agent.py`, `src/hscaffold/module/qa/persona/flow.py`, `src/hscaffold/module/qa/scenario/agent/agent.py`, `src/hscaffold/module/qa/verdict/triage/agent/agent.py`, `tests/model/module/adoption/inference/answer/test_answer.py`, `tests/model/module/adoption/screen/answer/test_answer.py`, `tests/model/module/qa/persona/answer/test_answer.py`, `tests/module/adoption/inference/answer/test_answer.py`, `tests/module/adoption/inference/exception/test_inference_errors.py`, `tests/module/adoption/inference/fake/tool.py`, `tests/module/adoption/inference/inference/conftest.py`, `tests/module/adoption/inference/inference/helpers.py`, `tests/module/adoption/inference/inference/test_merge.py`, `tests/module/adoption/inference/inference/test_proposal.py`, `tests/module/adoption/inference/inference/test_refusal.py`, `tests/module/adoption/inference/inference/test_retry.py`, `tests/module/adoption/inference/request/test_request.py`, `tests/module/adoption/screen/spec/agent/stand_in_tool.py`, `tests/module/adoption/screen/spec/agent/test_agent.py`, `tests/module/adoption/screen/spec/drawing/drawing/conftest.py`, `tests/module/adoption/screen/spec/drawing/drawing/helpers.py`, `tests/module/adoption/screen/spec/drawing/drawing/test_refusal.py`, `tests/module/adoption/screen/spec/drawing/stand_in_tool.py`, `tests/module/qa/persona/agent/test_agent.py`, `tests/module/qa/persona/fake/adapter.py`, `tests/module/qa/persona/flow/conftest.py`, `tests/module/qa/persona/flow/helpers.py`, `tests/module/qa/persona/flow/test_flow.py`, `tests/module/qa/persona/flow/test_refusal.py`, `tests/module/qa/persona/flow/test_rerun.py`, `tests/module/qa/scenario/agent/stand_in_adapter.py`, `tests/module/qa/scenario/agent/test_agent.py`, `tests/module/qa/scenario/run/run/test_answer.py`, `tests/module/qa/verdict/run/stand_in_agent.py`, `tests/module/qa/verdict/triage/agent/stand_in_adapter.py`, `tests/module/qa/verdict/triage/agent/test_agent.py`, `tests/module/qa/verdict/triage/test_triage.py`
- **T9.22** (open): `src/hscaffold/model/module/setup/README.md`, `src/hscaffold/model/module/setup/interview/README.md`, `src/hscaffold/model/module/setup/interview/panel/answer/__init__.py`, `src/hscaffold/model/module/setup/interview/panel/answer/answer.py`, `src/hscaffold/model/module/setup/interview/panel/answer/exception/__init__.py`, `src/hscaffold/model/module/setup/interview/panel/answer/exception/panel_answer_exceptions.py`, `src/hscaffold/model/module/setup/interview/panel/question/__init__.py`, `src/hscaffold/model/module/setup/interview/panel/question/exception/__init__.py`, `src/hscaffold/model/module/setup/interview/panel/question/exception/panel_question_exceptions.py`, `src/hscaffold/model/module/setup/interview/panel/question/question.py`, `src/hscaffold/model/module/spec/README.md`, `src/hscaffold/model/module/spec/contradiction/judgement/__init__.py`, `src/hscaffold/model/module/spec/contradiction/judgement/exception/__init__.py`, `src/hscaffold/model/module/spec/contradiction/judgement/exception/contradiction_judgement_exceptions.py`, `src/hscaffold/model/module/spec/contradiction/judgement/judgement.py`, `src/hscaffold/model/module/spec/duplicate/judgement/__init__.py`, `src/hscaffold/model/module/spec/duplicate/judgement/exception/__init__.py`, `src/hscaffold/model/module/spec/duplicate/judgement/exception/duplicate_judgement_exceptions.py`, `src/hscaffold/model/module/spec/duplicate/judgement/judgement.py`, `src/hscaffold/model/module/spec/generation/handback/__init__.py`, `src/hscaffold/model/module/spec/generation/handback/exception/__init__.py`, `src/hscaffold/model/module/spec/generation/handback/exception/generation_handback_exceptions.py`, `src/hscaffold/model/module/spec/generation/handback/handback.py`, `src/hscaffold/model/module/spec/generation/review/__init__.py`, `src/hscaffold/model/module/spec/generation/review/exception/__init__.py`, `src/hscaffold/model/module/spec/generation/review/exception/generation_review_exceptions.py`, `src/hscaffold/model/module/spec/generation/review/review.py`, `src/hscaffold/model/module/spec/mockup/drawing/__init__.py`, `src/hscaffold/model/module/spec/mockup/drawing/drawing.py`, `src/hscaffold/model/module/spec/mockup/drawing/exception/__init__.py`, `src/hscaffold/model/module/spec/mockup/drawing/exception/mockup_drawing_exceptions.py`, `src/hscaffold/module/setup/README.md`, `src/hscaffold/module/setup/interview/facilitation/agent/headless/headless.py`, `src/hscaffold/module/spec/README.md`, `src/hscaffold/module/spec/contradiction/agent/agent.py`, `src/hscaffold/module/spec/contradiction/contradiction.py`, `src/hscaffold/module/spec/data/model/README.md`, `src/hscaffold/module/spec/data/model/agent/headless/headless.py`, `src/hscaffold/module/spec/duplicate/agent/agent.py`, `src/hscaffold/module/spec/duplicate/duplicate.py`, `src/hscaffold/module/spec/generation/agent/agent.py`, `src/hscaffold/module/spec/generation/generation.py`, `src/hscaffold/module/spec/mockup/generation/generation.py`, `src/hscaffold/module/spec/mockup/mockup.py`, `tests/extension/registry/capture/caller/test_mockup.py`, `tests/model/module/setup/interview/panel/answer/test_answer.py`, `tests/model/module/setup/interview/panel/question/test_question.py`, `tests/model/module/spec/contradiction/judgement/test_judgement.py`, `tests/model/module/spec/duplicate/judgement/test_judgement.py`, `tests/model/module/spec/generation/handback/test_handback.py`, `tests/model/module/spec/generation/review/test_review.py`, `tests/model/module/spec/mockup/drawing/test_drawing.py`, `tests/module/setup/interview/facilitation/agent/headless/conftest.py`, `tests/module/setup/interview/facilitation/agent/headless/test_headless.py`, `tests/module/spec/contradiction/agent/test_agent.py`, `tests/module/spec/contradiction/conftest.py`, `tests/module/spec/contradiction/contradiction/helpers.py`, `tests/module/spec/contradiction/contradiction/test_confirmation.py`, `tests/module/spec/contradiction/contradiction/test_question.py`, `tests/module/spec/contradiction/contradiction/test_record.py`, `tests/module/spec/contradiction/contradiction/test_skip.py`, `tests/module/spec/data/model/agent/headless/conftest.py`, `tests/module/spec/data/model/agent/headless/test_headless.py`, `tests/module/spec/duplicate/agent/test_agent.py`, `tests/module/spec/duplicate/conftest.py`, `tests/module/spec/duplicate/duplicate/helpers.py`, `tests/module/spec/duplicate/duplicate/stand_in_tool.py`, `tests/module/spec/duplicate/duplicate/test_confirm.py`, `tests/module/spec/duplicate/duplicate/test_finding.py`, `tests/module/spec/duplicate/duplicate/test_questions.py`, `tests/module/spec/generation/agent/conftest.py`, `tests/module/spec/generation/agent/stand_in_agent.py`, `tests/module/spec/generation/agent/stand_in_tool.py`, `tests/module/spec/generation/agent/test_agent.py`, `tests/module/spec/generation/conftest.py`, `tests/module/spec/generation/helpers.py`, `tests/module/spec/generation/test_generation.py`, `tests/module/spec/mockup/conftest.py`, `tests/module/spec/mockup/generation/stand_in_agent.py`, `tests/module/spec/mockup/generation/stand_in_tool.py`, `tests/module/spec/mockup/generation/test_generation.py`, `tests/module/spec/mockup/helpers.py`, `tests/module/spec/mockup/test_mockup.py`
- **T9.23** (open): `src/hscaffold/model/module/rule/README.md`, `src/hscaffold/model/module/rule/efficiency/analyst/__init__.py`, `src/hscaffold/model/module/rule/efficiency/analyst/analyst.py`, `src/hscaffold/model/module/rule/efficiency/analyst/exception/__init__.py`, `src/hscaffold/model/module/rule/efficiency/analyst/exception/efficiency_analyst_answer_exceptions.py`, `src/hscaffold/model/module/rule/efficiency/ticket/exception/__init__.py`, `src/hscaffold/model/module/rule/efficiency/ticket/exception/ticket_facts_exceptions.py`, `src/hscaffold/model/module/rule/efficiency/ticket/ticket.py`, `src/hscaffold/model/module/ticket/README.md`, `src/hscaffold/model/module/ticket/run/integrator/__init__.py`, `src/hscaffold/model/module/ticket/run/integrator/exception/__init__.py`, `src/hscaffold/model/module/ticket/run/integrator/exception/integrator_answer_exceptions.py`, `src/hscaffold/model/module/ticket/run/integrator/integrator.py`, `src/hscaffold/module/rule/README.md`, `src/hscaffold/module/rule/efficiency/fact/fact.py`, `src/hscaffold/module/rule/efficiency/writing/writing.py`, `src/hscaffold/module/ticket/README.md`, `src/hscaffold/module/ticket/agent/agent.py`, `src/hscaffold/module/ticket/agent/request/__init__.py`, `src/hscaffold/module/ticket/agent/request/request.py`, `src/hscaffold/module/ticket/review/agent/agent.py`, `src/hscaffold/module/ticket/run/integration/integration.py`, `tests/e2e/parity/progress/test_efficiency.py`, `tests/model/module/rule/efficiency/analyst/test_analyst.py`, `tests/model/module/rule/efficiency/ticket/test_ticket.py`, `tests/model/module/ticket/run/integrator/test_integrator.py`, `tests/module/rule/efficiency/epic/writing/helpers.py`, `tests/module/rule/efficiency/epic/writing/test_writing.py`, `tests/module/rule/efficiency/fact/helpers.py`, `tests/module/rule/efficiency/fact/test_journal.py`, `tests/module/rule/efficiency/writing/helpers.py`, `tests/module/rule/efficiency/writing/stand_in_analyst.py`, `tests/module/rule/efficiency/writing/test_writing.py`, `tests/module/ticket/agent/conftest.py`, `tests/module/ticket/agent/request/test_request.py`, `tests/module/ticket/agent/test_agent.py`, `tests/module/ticket/agent/test_untrusted.py`, `tests/module/ticket/review/agent/stand_in_reviewer.py`, `tests/module/ticket/review/agent/test_agent.py`, `tests/module/ticket/review/agent/test_lens.py`, `tests/module/ticket/run/integration/test_document.py`, `tests/module/ticket/run/integration/test_forward.py`, `tests/module/ticket/run/integration/test_integration.py`, `tests/module/ticket/run/integration/test_reading.py`, `tests/module/ticket/run/integration/test_tests_first.py`
- **T9.29** (open): `src/hscaffold/engine/orchestrator/README.md`, `src/hscaffold/engine/orchestrator/run/journal/journal.py`, `src/hscaffold/engine/orchestrator/run/progress/source/journal/journal.py`, `src/hscaffold/model/engine/orchestrator/run/journal/README.md`, `src/hscaffold/model/engine/orchestrator/run/journal/task/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/journal/task/exception/journal_task_exceptions.py`, `src/hscaffold/model/engine/orchestrator/run/journal/task/task.py`, `src/hscaffold/module/ticket/README.md`, `src/hscaffold/module/ticket/run/wave/credit/__init__.py`, `src/hscaffold/module/ticket/run/wave/credit/credit.py`, `src/hscaffold/module/ticket/run/wave/wave.py`, `tests/engine/orchestrator/run/journal/journal/test_credit.py`, `tests/engine/orchestrator/run/progress/source/journal/test_credit.py`, `tests/model/engine/orchestrator/run/journal/task/test_credit.py`, `tests/module/ticket/run/wave/credit/share/limited_tool.py`, `tests/module/ticket/run/wave/credit/share/test_limit.py`, `tests/module/ticket/run/wave/credit/share/test_session.py`, `tests/module/ticket/run/wave/credit/share/test_share.py`, `tests/module/ticket/run/wave/credit/test_credit.py`

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `docs/technical/interfaces/ai-tool.md` | T9.20 |
| `packaging/README.md` | free |
| `pyproject.toml` | free |
| `src/hscaffold/README.md` | free |
| `src/hscaffold/command/README.md` | free |
| `src/hscaffold/core/README.md` | free |
| `src/hscaffold/engine/README.md` | free |
| `src/hscaffold/extension/README.md` | free |
| `src/hscaffold/extension/adapter/README.md` | free |
| `src/hscaffold/extension/adapter/ai/README.md` | T9.20 |
| `src/hscaffold/extension/adapter/capture/README.md` | free |
| `src/hscaffold/extension/adapter/git/README.md` | free |
| `src/hscaffold/extension/adapter/pm/README.md` | free |
| `src/hscaffold/extension/pack/README.md` | free |
| `src/hscaffold/model/README.md` | free |
| `src/hscaffold/model/engine/orchestrator/README.md` | free |
| `src/hscaffold/model/module/setup/README.md` | T9.22 |
| `src/hscaffold/model/module/spec/README.md` | T9.22 |
| `src/hscaffold/module/README.md` | free |
| `src/hscaffold/module/spec/README.md` | T9.22 |
| `uv.lock` | free |

The other 17 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/command/board/babysit.py, src/hscaffold/command/board/watch.py, src/hscaffold/conf/app.yaml, src/hscaffold/model/core/config/board, src/hscaffold/model/module/board/watch, src/hscaffold/module/board/watch, src/hscaffold/module/mcp, tests/module/board/watch). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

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
  - `INSTRUCTION_PATHS: ClassVar[Tuple[str, ...]]`
- … 311 more line(s) left out: read the files above.

### T9.31

Commits on `origin/develop`: `3e3421153` T9.31: wrap the review_comments signature of the Git host interface page as ruff formats it; `87f353710` T9.31: Pull request comments, answers and a lease push on every Git host.

- `hscaffold.extension.adapter.git.bitbucket.bitbucket`: class `BitbucketAdapter(GitHostAdapter)`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `REMOTE_HOSTS: ClassVar[Tuple[str, ...]]`
  - `CI_PATHS: ClassVar[Tuple[str, ...]]`
  - `CI_FLAG: ClassVar[str]`
  - `CI_ACTOR: ClassVar[str]`
  - `PIPELINE_PATH: ClassVar[str]`
  - `PIPELINE_TEMPLATE: ClassVar[str]`
  - `CAPABILITIES: ClassVar[FrozenSet[GitHostCapability]]`
  - `REASONS: ClassVar[Dict[str, str]]`
  - `INSTEAD: ClassVar[Dict[str, str]]`
  - `def __init__(self, config: GitConfig, caller: GitCaller=GitCaller.AGENT, api: Optional[BitbucketApi]=None, logger: Optional[Logger]=None) -> None`
  - `def release_assets(self, tag: str) -> Union[List[str], Degradation]`
  - `def secret_exists(self, name: str) -> Union[bool, Degradation]`
  - `def check_access(self) -> Union[GitAccess, Degradation]`
  - `def current_account(self) -> Union[GitAccount, Degradation]`
  - `def find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]`
  - `def list_branches(self) -> Union[List[GitBranch], Degradation]`
  - `def find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]`
  - `def open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool=False) -> Union[PullRequest, Degradation]`
  - `def get_pull_request(self, number: int) -> Union[PullRequest, Degradation]`
  - `def list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]`
  - `def ensure_label(self, name: str, colour: str) -> Optional[Degradation]`
  - `def label_pull_request(self, number: int, label: str) -> Optional[Degradation]`
  - `def enable_automerge(self, number: int) -> Optional[Degradation]`
  - `def check_status(self, ref: str) -> Union[List[CheckRun], Degradation]`
  - `def read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]`
  - `def approvals(self, number: int) -> Union[List[Approval], Degradation]`
  - `def review_comments(self, number: int, since: Optional[datetime]=None) -> Union[List[ReviewComment], Degradation]`
  - `def reply_to_comment(self, number: int, comment: ReviewComment, body: str) -> Union[ReviewComment, Degradation]`
  - `def milestones(self) -> Union[List[str], Degradation]`
  - `def close_milestone(self, name: str) -> Optional[Degradation]`
  - `def create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]`
  - `def issue_form_files(self) -> Union[List[PipelineFile], Degradation]`
  - `def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]`
  - `def follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]`
- `hscaffold.extension.adapter.git.bitbucket.reader.reader`: class `BitbucketReader`
  - `NEEDED_SCOPES: ClassVar[Tuple[str, ...]]`
  - `OPERATION_LIST: ClassVar[str]`
  - `OPERATION_DELETE: ClassVar[str]`
  - `PULL_STATES: ClassVar[Dict[PullRequestState, str]]`
  - `CHECK_STATES: ClassVar[Dict[str, CheckState]]`
  - `KIND_APPROVALS: ClassVar[str]`
  - `KIND_BUILDS: ClassVar[str]`
  - `KIND_FORCE: ClassVar[str]`
  - `MATCH_KIND: ClassVar[str]`
  - `OPERATION_COMMENTS: ClassVar[str]`
  - `OPERATION_REPLY: ClassVar[str]`
  - `FORBIDDEN_MARK: ClassVar[str]`
  - `def __init__(self, api: BitbucketApi, logger: Optional[Logger]=None) -> None`
  - `def me(self) -> GitAccount`
  - `def look_up(self, handle: str) -> Optional[GitAccount]`
  - `def access(self) -> GitAccess`
  - `def branches(self) -> List[GitBranch]`
  - `def remove_branch(self, name: str) -> None`
  - `def find_open_pull_request(self, branch: str) -> Optional[PullRequest]`
  - `def open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool=False) -> PullRequest`
  - `def read_pull_request(self, number: int) -> PullRequest`
  - `def pull_requests_in_state(self, state: PullRequestState) -> List[PullRequest]`
  - `def approvals_of(self, number: int) -> List[Approval]`
  - `def merge_pull_request(self, number: int) -> PullRequest`
  - `def checks_of_ref(self, ref: str) -> List[CheckRun]`
  - `def checks_of_pull_request(self, number: int) -> List[CheckRun]`
  - `def read_protection(self, branch: str) -> BranchProtection`
  - `def write_protection(self, branch: str, rules: BranchProtection) -> None`
  - `def comments_of(self, number: int) -> List[ReviewComment]`
  - `def reply(self, number: int, comment: ReviewComment, body: str) -> ReviewComment`
- `hscaffold.extension.adapter.git.github.github`: class `GitHubAdapter(GitHostAdapter)`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `REMOTE_HOSTS: ClassVar[Tuple[str, ...]]`
  - `CI_PATHS: ClassVar[Tuple[str, ...]]`
  - `CI_FLAG: ClassVar[str]`
  - `CI_ACTOR: ClassVar[str]`
  - `CAPABILITIES: ClassVar[FrozenSet[GitHostCapability]]`
  - `NEEDED_SCOPES: ClassVar[Tuple[str, ...]]`
  - `AUTOMERGE_LABEL: ClassVar[str]`
  - `PERSON_LABEL: ClassVar[str]`
  - `LABEL_COLOUR: ClassVar[str]`
  - `PERSON_LABEL_COLOUR: ClassVar[str]`
  - `CI_FOLDER: ClassVar[str]`
  - `PIPELINE_PATH: ClassVar[str]`
  - `PIPELINE_TEMPLATE: ClassVar[str]`
  - `ISSUE_FORMS: ClassVar[Tuple[str, ...]]`
  - `ISSUE_FOLDER: ClassVar[str]`
  - `MERGE_MUTATION: ClassVar[str]`
  - `def __init__(self, config: GitConfig, caller: GitCaller=GitCaller.AGENT, store: Optional[CredentialStore]=None, folder: Optional[Path]=None, logger: Optional[Logger]=None) -> None`
  - `def automerge_label(self) -> str`
  - `def check_access(self) -> Union[GitAccess, Degradation]`
  - `def current_account(self) -> Union[GitAccount, Degradation]`
  - `def find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]`
  - `def list_branches(self) -> Union[List[GitBranch], Degradation]`
  - `def find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]`
  - `def open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool=False) -> Union[PullRequest, Degradation]`
  - `def get_pull_request(self, number: int) -> Union[PullRequest, Degradation]`
  - `def list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]`
  - `def ensure_label(self, name: str, colour: str) -> Optional[Degradation]`
  - `def label_pull_request(self, number: int, label: str) -> Optional[Degradation]`
  - `def enable_automerge(self, number: int) -> Optional[Degradation]`
  - `def check_status(self, ref: str) -> Union[List[CheckRun], Degradation]`
  - `def read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]`
  - `def approvals(self, number: int) -> Union[List[Approval], Degradation]`
  - `def review_comments(self, number: int, since: Optional[datetime]=None) -> Union[List[ReviewComment], Degradation]`
  - `def reply_to_comment(self, number: int, comment: ReviewComment, body: str) -> Union[ReviewComment, Degradation]`
  - `def milestones(self) -> Union[List[str], Degradation]`
  - `def close_milestone(self, name: str) -> Optional[Degradation]`
  - `def create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]`
  - `def issue_form_files(self) -> Union[List[PipelineFile], Degradation]`
  - `def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]`
  - `def follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]`
  - `def release_assets(self, tag: str) -> Union[List[str], Degradation]`
  - `def secret_exists(self, name: str) -> Union[bool, Degradation]`
- `hscaffold.extension.adapter.git.github.reader.reader`: class `GitHubAnswer`
  - `ADAPTER_ID: ClassVar[str]`
  - `SUCCESS_CONCLUSIONS: ClassVar[Tuple[str, ...]]`
  - `SUCCESS_STATUSES: ClassVar[Tuple[str, ...]]`
  - `PENDING_STATUSES: ClassVar[Tuple[str, ...]]`
  - `VERDICT_STATES: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def account(self, data: JsonValue) -> GitAccount`
  - `def branch(self, data: JsonValue) -> GitBranch`
  - `def pull_request(self, data: JsonValue, checks: Optional[List[CheckRun]]=None, approvals: Optional[List[Approval]]=None, review_state: ReviewState=ReviewState.NONE) -> PullRequest`
  - `def check_runs(self, runs: JsonValue, statuses: JsonValue) -> List[CheckRun]`
  - `def approvals(self, reviews: JsonValue) -> List[Approval]`
  - `def review_state(self, reviews: JsonValue) -> ReviewState`
  - `def review_comment(self, data: JsonValue) -> ReviewComment`
  - `def protection(self, branch: str, data: JsonValue) -> BranchProtection`
  - `def workflow_run(self, data: JsonValue, workflow: str) -> WorkflowRun`
  - `def issue(self, data: JsonValue) -> GitIssue`
- `hscaffold.extension.adapter.git.gitlab.gitlab`: class `GitLabAdapter(GitHostAdapter)`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `REMOTE_HOSTS: ClassVar[Tuple[str, ...]]`
  - `CI_PATHS: ClassVar[Tuple[str, ...]]`
  - `CI_FLAG: ClassVar[str]`
  - `CI_ACTOR: ClassVar[str]`
  - `CAPABILITIES: ClassVar[FrozenSet[GitHostCapability]]`
  - `NEEDED_SCOPES: ClassVar[Tuple[str, ...]]`
  - `ISSUE_TEMPLATES: ClassVar[Tuple[str, ...]]`
  - `DEGRADED_OPERATIONS: ClassVar[Tuple[str, ...]]`
  - `ISSUE_FOLDER: ClassVar[str]`
  - `PIPELINE_PATH: ClassVar[str]`
  - `PIPELINE_TEMPLATE: ClassVar[str]`
  - `def __init__(self, config: GitConfig, caller: GitCaller=GitCaller.AGENT, logger: Optional[Logger]=None) -> None`
  - `def degradations(self) -> List[Degradation]`
  - `def check_access(self) -> Union[GitAccess, Degradation]`
  - `def current_account(self) -> Union[GitAccount, Degradation]`
  - `def find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]`
  - `def list_branches(self) -> Union[List[GitBranch], Degradation]`
- … 185 more line(s) left out: read the files above.

### T9.35

Commits on `origin/develop`: `3f4bee3c8` T9.35: The read-only `hscaffold` MCP server.

- `hscaffold.command.hscaffold`: class `HscaffoldCommand`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `VERSION_HELP: ClassVar[str]`
  - `def __init__(self, version: Optional[PackageVersion]=None, probe: Optional[ModeProbe]=None, telemetry: Optional[Telemetry]=None, logger: Optional[Logger]=None) -> None`
  - `def application(self) -> typer.Typer`
  - `def main() -> None`
- `hscaffold.command.mcp.mcp`: class `McpCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `SERVE_HELP: ClassVar[str]`
  - `def __init__(self, version: Optional[PackageVersion]=None, library: Optional[McpLibrary]=None, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def register(self, app: typer.Typer) -> None`
  - `def serve(self, ctx: typer.Context) -> None`
- `hscaffold.model.module.mcp.answer.answer`: class `McpAnswer(BaseModel)`
  - `TOOL_PATTERN: ClassVar[str]`
  - `tool: str`
  - `result: Dict[str, JsonValue]`
  - `untrusted: List[McpUntrustedText]`
- `hscaffold.model.module.mcp.answer.exception`: re-exports `SEInvalidMcpAnswerException`, `SEMcpAnswerInvalidResult`, `SEMcpAnswerInvalidTool`, `SEMcpAnswerInvalidUntrusted`
- `hscaffold.model.module.mcp.answer.exception.mcp_answer_exceptions`: class `SEInvalidMcpAnswerException(SEInvalidModelException)`; class `SEMcpAnswerInvalidResult(SEInvalidMcpAnswerException)`; class `SEMcpAnswerInvalidTool(SEInvalidMcpAnswerException)`; class `SEMcpAnswerInvalidUntrusted(SEInvalidMcpAnswerException)`
- `hscaffold.model.module.mcp.answer.text.exception`: re-exports `SEInvalidMcpUntrustedTextException`, `SEMcpUntrustedTextInvalidPath`, `SEMcpUntrustedTextInvalidText`
- `hscaffold.model.module.mcp.answer.text.exception.mcp_untrusted_text_exceptions`: class `SEInvalidMcpUntrustedTextException(SEInvalidModelException)`; class `SEMcpUntrustedTextInvalidPath(SEInvalidMcpUntrustedTextException)`; class `SEMcpUntrustedTextInvalidText(SEInvalidMcpUntrustedTextException)`
- `hscaffold.model.module.mcp.answer.text.text`: class `McpUntrustedText(BaseModel)`
  - `PATH_PATTERN: ClassVar[str]`
  - `path: str`
  - `text: str`
- `hscaffold.model.module.mcp.argument.argument`: class `McpToolArguments(BaseModel)`
  - `TICKET_PATTERN: ClassVar[str]`
  - `PHASE_PATTERN: ClassVar[str]`
  - `ticket: Optional[str]`
  - `phase: Optional[str]`
  - `scope: Optional[AiToolScope]`
- `hscaffold.model.module.mcp.argument.exception`: re-exports `SEInvalidMcpToolArgumentsException`, `SEMcpToolArgumentsInvalidPhase`, `SEMcpToolArgumentsInvalidScope`, `SEMcpToolArgumentsInvalidTicket`
- `hscaffold.model.module.mcp.argument.exception.mcp_tool_arguments_exceptions`: class `SEInvalidMcpToolArgumentsException(SEInvalidModelException)`; class `SEMcpToolArgumentsInvalidPhase(SEInvalidMcpToolArgumentsException)`; class `SEMcpToolArgumentsInvalidScope(SEInvalidMcpToolArgumentsException)`; class `SEMcpToolArgumentsInvalidTicket(SEInvalidMcpToolArgumentsException)`
- `hscaffold.model.module.mcp.catalog.catalog`: class `McpCatalog(BaseModel)`
  - `tools: List[McpToolEntry]`
  - `def entry(self, name: str) -> Optional[McpToolEntry]`
- `hscaffold.model.module.mcp.catalog.entry.entry`: class `McpToolEntry(BaseModel)`
  - `NAME_PATTERN: ClassVar[str]`
  - `OUTPUT_MODEL_PATTERN: ClassVar[str]`
  - `UNTRUSTED_PATTERN: ClassVar[str]`
  - `name: str`
  - `description: str`
  - `operation: McpOperation`
  - `input_schema: Dict[str, JsonValue]`
  - `output_model: str`
  - `untrusted: List[str]`
- `hscaffold.model.module.mcp.catalog.entry.enums`: class `McpOperation(StrEnum)`
- `hscaffold.model.module.mcp.catalog.entry.exception`: re-exports `SEInvalidMcpToolEntryException`, `SEMcpToolEntryInvalidDescription`, `SEMcpToolEntryInvalidInputSchema`, `SEMcpToolEntryInvalidName`, `SEMcpToolEntryInvalidOperation`, `SEMcpToolEntryInvalidOutputModel`, `SEMcpToolEntryInvalidUntrusted`
- `hscaffold.model.module.mcp.catalog.entry.exception.mcp_tool_entry_exceptions`: class `SEInvalidMcpToolEntryException(SEInvalidModelException)`; class `SEMcpToolEntryInvalidDescription(SEInvalidMcpToolEntryException)`; class `SEMcpToolEntryInvalidInputSchema(SEInvalidMcpToolEntryException)`; class `SEMcpToolEntryInvalidName(SEInvalidMcpToolEntryException)`; class `SEMcpToolEntryInvalidOperation(SEInvalidMcpToolEntryException)`; class `SEMcpToolEntryInvalidOutputModel(SEInvalidMcpToolEntryException)`; class `SEMcpToolEntryInvalidUntrusted(SEInvalidMcpToolEntryException)`
- `hscaffold.model.module.mcp.catalog.exception`: re-exports `SEInvalidMcpCatalogException`, `SEMcpCatalogDuplicateTool`, `SEMcpCatalogInvalidTools`
- `hscaffold.model.module.mcp.catalog.exception.mcp_catalog_exceptions`: class `SEInvalidMcpCatalogException(SEInvalidModelException)`; class `SEMcpCatalogDuplicateTool(SEInvalidMcpCatalogException)`; class `SEMcpCatalogInvalidTools(SEInvalidMcpCatalogException)`
- `hscaffold.model.module.mcp.description.description`: class `McpToolDescription(BaseModel)`
  - `NAME_PATTERN: ClassVar[str]`
  - `name: str`
  - `description: str`
  - `input_schema: Dict[str, JsonValue]`
  - `output_model: str`
  - `output_schema: Dict[str, JsonValue]`
- `hscaffold.model.module.mcp.description.exception`: re-exports `SEInvalidMcpToolDescriptionException`, `SEMcpToolDescriptionInvalidDescription`, `SEMcpToolDescriptionInvalidInputSchema`, `SEMcpToolDescriptionInvalidName`, `SEMcpToolDescriptionInvalidOutputModel`, `SEMcpToolDescriptionInvalidOutputSchema`
- `hscaffold.model.module.mcp.description.exception.mcp_tool_description_exceptions`: class `SEInvalidMcpToolDescriptionException(SEInvalidModelException)`; class `SEMcpToolDescriptionInvalidDescription(SEInvalidMcpToolDescriptionException)`; class `SEMcpToolDescriptionInvalidInputSchema(SEInvalidMcpToolDescriptionException)`; class `SEMcpToolDescriptionInvalidName(SEInvalidMcpToolDescriptionException)`; class `SEMcpToolDescriptionInvalidOutputModel(SEInvalidMcpToolDescriptionException)`; class `SEMcpToolDescriptionInvalidOutputSchema(SEInvalidMcpToolDescriptionException)`
- `hscaffold.model.module.mcp.progress.exception`: re-exports `SEInvalidTicketProgressException`, `SETicketProgressInvalidAssumptions`, `SETicketProgressInvalidEvents`, `SETicketProgressInvalidFollowUps`, `SETicketProgressInvalidTicket`
- `hscaffold.model.module.mcp.progress.exception.ticket_progress_exceptions`: class `SEInvalidTicketProgressException(SEInvalidModelException)`; class `SETicketProgressInvalidAssumptions(SEInvalidTicketProgressException)`; class `SETicketProgressInvalidEvents(SEInvalidTicketProgressException)`; class `SETicketProgressInvalidFollowUps(SEInvalidTicketProgressException)`; class `SETicketProgressInvalidTicket(SEInvalidTicketProgressException)`
- `hscaffold.model.module.mcp.progress.progress`: class `TicketProgress(BaseModel)`
  - `TICKET_PATTERN: ClassVar[str]`
  - `ticket: str`
  - `assumptions: List[str]`
  - `events: List[str]`
  - `follow_ups: List[str]`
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
  - `def __init__(self, roots: ScopeRoots, engine_version: str, scope: Optional[AiToolScope]=None, drift_only: bool=False, lookup: Optional[AdapterLookup]=None, console: Optional[TerminalConsole]=None, git_host: bool=True, packs: Optional[PackSet]=None, library: Optional[McpLibrary]=None, mcp_check: Optional[McpServerCheck]=None, capture: Optional[CaptureDriver]=None, withdrawals: Optional[PackWithdrawalCheck]=None, logger: Optional[Logger]=None) -> None`
  - `def display(self, diagnostic: Diagnostic) -> None`
  - `async def diagnose(self) -> Diagnostic`
  - `async def doctor(self) -> ExitCode`
- `hscaffold.module.mcp.answer.answer`: class `McpAnswerBuilder`
  - `def __init__(self, mask: Optional[SecretMask]=None, logger: Optional[Logger]=None) -> None`
  - `def build(self, entry: McpToolEntry, output: BaseModel) -> McpAnswer`
  - `def restore(self, answer: McpAnswer, model: Type[BaseModelT]) -> BaseModelT`
- `hscaffold.module.mcp.catalog.catalog`: class `McpCatalogSection`
  - `SECTION: ClassVar[str]`
  - `def __init__(self, config: Optional[AppConfigFile]=None, logger: Optional[Logger]=None) -> None`
  - `def read(self) -> McpCatalog`
- `hscaffold.module.mcp.dispatch.dispatch`: class `McpDispatch`
  - `def __init__(self, catalog: McpCatalog, tools: List[McpTool], builder: Optional[McpAnswerBuilder]=None, logger: Optional[Logger]=None) -> None`
  - `def describe(self) -> List[McpToolDescription]`
  - `async def call(self, name: str, arguments: Dict[str, JsonValue]) -> McpAnswer`
- `hscaffold.module.mcp.exception`: re-exports `SEMcpAnswerUnrestorable`, `SEMcpBoardUnreadable`, `SEMcpCatalogMismatch`, `SEMcpCatalogUnreadable`, `SEMcpError`, `SEMcpLibraryMissing`, `SEMcpTicketUnknown`, `SEMcpToolArgumentMissing`, `SEMcpToolArgumentsInvalid`, `SEMcpToolUnknown`
- `hscaffold.module.mcp.exception.mcp_errors`: class `SEMcpError(SEError)`; class `SEMcpAnswerUnrestorable(SEMcpError)`; class `SEMcpBoardUnreadable(SEMcpError)`; class `SEMcpCatalogMismatch(SEMcpError)`; class `SEMcpCatalogUnreadable(SEMcpError)`; class `SEMcpLibraryMissing(SEMcpError)`; class `SEMcpTicketUnknown(SEMcpError)`; class `SEMcpToolArgumentMissing(SEMcpError)`; class `SEMcpToolArgumentsInvalid(SEMcpError)`; class `SEMcpToolUnknown(SEMcpError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.module.mcp.library.library`: class `McpLibrary`
  - `MODULE: ClassVar[str]`
  - `EXTRA: ClassVar[str]`
  - `def __init__(self, module: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def available(self) -> bool`
  - `def require(self) -> None`
  - `def load(self, name: str) -> ModuleType`
- `hscaffold.module.mcp.server.factory.factory`: class `McpServerFactory(RunnableFactory[McpServer])`
  - `def __init__(self, roots: ScopeRoots, engine_version: str, lookup: Optional[AdapterLookup]=None, catalog: Optional[McpCatalog]=None, library: Optional[McpLibrary]=None, logger: Optional[Logger]=None) -> None`
  - `def create(self) -> McpServer`
- `hscaffold.module.mcp.server.server`: class `McpServer(AsyncRunnable)`
  - `NAME: ClassVar[str]`
  - `LOWLEVEL_MODULE: ClassVar[str]`
  - `STDIO_MODULE: ClassVar[str]`
  - `TYPES_MODULE: ClassVar[str]`
  - `def __init__(self, dispatch: McpDispatch, version: str, library: Optional[McpLibrary]=None, logger: Optional[Logger]=None) -> None`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`
- `hscaffold.module.mcp.tool.board.board`: class `BoardShowTool(McpTool)`
  - `OPERATION: ClassVar[McpOperation]`
  - `OUTPUT_MODEL: ClassVar[Type[BaseModel]]`
  - `def __init__(self, root: Path, board: Optional[BoardView]=None, logger: Optional[Logger]=None) -> None`
  - `async def answer(self, arguments: McpToolArguments) -> BoardScreen`
- `hscaffold.module.mcp.tool.doctor.doctor`: class `DoctorTool(McpTool)`
  - `OPERATION: ClassVar[McpOperation]`
  - `OUTPUT_MODEL: ClassVar[Type[BaseModel]]`
  - `def __init__(self, roots: ScopeRoots, engine_version: str, lookup: Optional[AdapterLookup]=None, logger: Optional[Logger]=None) -> None`
  - `async def answer(self, arguments: McpToolArguments) -> Diagnostic`
- `hscaffold.module.mcp.tool.progress.progress`: class `ProgressReportTool(McpTool)`
  - `OPERATION: ClassVar[McpOperation]`
  - `OUTPUT_MODEL: ClassVar[Type[BaseModel]]`
  - `TICKETS_FOLDER: ClassVar[str]`
  - `def __init__(self, root: Path, logger: Optional[Logger]=None) -> None`
  - `async def answer(self, arguments: McpToolArguments) -> TicketProgress`
- `hscaffold.module.mcp.tool.ticket.ticket`: class `TicketStatusTool(McpTool)`
  - `OPERATION: ClassVar[McpOperation]`
  - `OUTPUT_MODEL: ClassVar[Type[BaseModel]]`
  - `def __init__(self, root: Path, board: Optional[BoardView]=None, logger: Optional[Logger]=None) -> None`
  - `async def answer(self, arguments: McpToolArguments) -> BoardTicketLine`
- `hscaffold.module.mcp.tool.tool`: class `McpTool(ABC)`
  - `OPERATION: ClassVar[McpOperation]`
  - `OUTPUT_MODEL: ClassVar[Type[BaseModel]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `async def answer(self, arguments: McpToolArguments) -> BaseModel`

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
  - `notify: Optional[OrchestratorNotifyConfig]`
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
