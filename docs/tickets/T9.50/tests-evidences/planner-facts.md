# 🧭 Planner facts: T9.50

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

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/conf/app.yaml, src/hscaffold/extension/adapter/ai/claude/claude.py, src/hscaffold/model/core/config/orchestrator, src/hscaffold/module/lifecycle/doctor, tests/extension/adapter/ai/claude). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

| Folder | Python files | Open tickets adding files |
| --- | --- | --- |
| `tests/extension/adapter/ai/claude/claude` | 5 of 5 | none |

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T9.43

Commits on `origin/develop`: `e8c42489f` T9.43: Untrusted content in agent briefs.

- `hscaffold.engine.brief.check.check`: class `BriefTemplateCheck`
  - `def __init__(self, renderer: Optional[BriefRenderer]=None, text_file: Optional[TextFile]=None, logger: Optional[Logger]=None) -> None`
  - `def check(self, template: str, text: str, fields: Sequence[str]) -> List[BriefViolation]`
  - `def check_all(self) -> List[BriefViolation]`
- `hscaffold.engine.brief.render.render`: class `BriefRenderer(TemplateRenderer)`
  - `SECTION: ClassVar[str]`
  - `def __init__(self, app: Optional[AppConfigFile]=None, text_file: Optional[TextFile]=None, logger: Optional[Logger]=None) -> None`
  - `def catalog(self) -> UntrustedBriefs`
  - `def name_of(self, path: Path) -> str`
  - `def fields(self, path: Path) -> List[str]`
  - `def fill(self, path: Path, values: Dict[str, str]) -> str`
- `hscaffold.engine.brief.report.report`: class `UntrustedReport`
  - `KEY: ClassVar[str]`
  - `EVENT_MARK: ClassVar[str]`
  - `EVENT: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def entries(self, result: Optional[AgentResult]) -> List[str]`
  - `def event(self, task_id: str, count: int) -> str`
  - `def runs(self, events: Sequence[str]) -> int`
- `hscaffold.engine.brief.untrusted.untrusted`: class `UntrustedBlock`
  - `INSTRUCTION: ClassVar[str]`
  - `OPEN: ClassVar[str]`
  - `CLOSE: ClassVar[str]`
  - `OPEN_PATTERN: ClassVar[Pattern[str]]`
  - `DELIMITER_PATTERN: ClassVar[Pattern[str]]`
  - `NEUTRAL: ClassVar[str]`
  - `UNKNOWN_SOURCE: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def neutralise(self, text: str) -> str`
  - `def source(self, name: str) -> str`
  - `def wrap(self, source: str, text: str) -> str`
- `hscaffold.engine.orchestrator.run.agent.retry.retry`: class `AgentRetry(AsyncRunnable)`
  - `ATTEMPTS_MAX: ClassVar[int]`
  - `WORK_SOURCE: ClassVar[str]`
  - `NOTES_SOURCE: ClassVar[str]`
  - `RETRY_BRIEF: ClassVar[str]`
  - `def __init__(self, adapter: AiToolAdapter, request: AgentRequest, worktree: Optional[Worktree]=None, logger: Optional[Logger]=None) -> None`
  - `@property def retried(self) -> bool`
  - `@property def failed(self) -> bool`
  - `@property def cause(self) -> Optional[AgentEndCause]`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`
- `hscaffold.model.engine.brief.untrusted.exception`: re-exports `SEInvalidUntrustedBriefsException`, `SEUntrustedBriefsInvalidTemplates`
- `hscaffold.model.engine.brief.untrusted.exception.untrusted_briefs_exceptions`: class `SEInvalidUntrustedBriefsException(SEInvalidModelException)`; class `SEUntrustedBriefsInvalidTemplates(SEInvalidUntrustedBriefsException)`
- `hscaffold.model.engine.brief.untrusted.untrusted`: class `UntrustedBriefs(BaseModel)`
  - `NAME_PATTERN: ClassVar[str]`
  - `templates: Dict[str, List[str]]`
- `hscaffold.model.engine.brief.violation.enums`: class `BriefViolationKind(StrEnum)`
- `hscaffold.model.engine.brief.violation.exception`: re-exports `SEBriefViolationInvalidKind`, `SEBriefViolationInvalidPlaceholder`, `SEBriefViolationInvalidTemplate`, `SEInvalidBriefViolationException`
- `hscaffold.model.engine.brief.violation.exception.brief_violation_exceptions`: class `SEInvalidBriefViolationException(SEInvalidModelException)`; class `SEBriefViolationInvalidKind(SEInvalidBriefViolationException)`; class `SEBriefViolationInvalidPlaceholder(SEInvalidBriefViolationException)`; class `SEBriefViolationInvalidTemplate(SEInvalidBriefViolationException)`
- `hscaffold.model.engine.brief.violation.violation`: class `BriefViolation(BaseModel)`
  - `template: str`
  - `placeholder: str`
  - `kind: BriefViolationKind`
  - `@property def message(self) -> str`
- `hscaffold.model.module.rule.efficiency.ticket.exception`: re-exports `SEInvalidTicketFactsException`, `SETicketFactsInvalidAgentTimeS`, `SETicketFactsInvalidCalls`, `SETicketFactsInvalidDone`, `SETicketFactsInvalidEvents`, `SETicketFactsInvalidPullRequestOpenS`, `SETicketFactsInvalidTicket`, `SETicketFactsInvalidTokens`, `SETicketFactsInvalidUntrustedRuns`
- `hscaffold.model.module.rule.efficiency.ticket.exception.ticket_facts_exceptions`: class `SEInvalidTicketFactsException(SEInvalidModelException)`; class `SETicketFactsInvalidAgentTimeS(SEInvalidTicketFactsException)`; class `SETicketFactsInvalidCalls(SEInvalidTicketFactsException)`; class `SETicketFactsInvalidDone(SEInvalidTicketFactsException)`; class `SETicketFactsInvalidEvents(SEInvalidTicketFactsException)`; class `SETicketFactsInvalidPullRequestOpenS(SEInvalidTicketFactsException)`; class `SETicketFactsInvalidTicket(SEInvalidTicketFactsException)`; class `SETicketFactsInvalidTokens(SEInvalidTicketFactsException)`; class `SETicketFactsInvalidUntrustedRuns(SEInvalidTicketFactsException)`
- `hscaffold.model.module.rule.efficiency.ticket.ticket`: class `TicketFacts(BaseModel)`
  - `TICKET_PATTERN: ClassVar[str]`
  - `ticket: str`
  - `done: bool`
  - `calls: int`
  - `agent_time_s: Optional[int]`
  - `tokens: Optional[Dict[str, Dict[str, int]]]`
  - `events: List[str]`
  - `pull_request_open_s: Optional[int]`
  - `untrusted_runs: int`
- `hscaffold.module.adoption.screen.spec.brief.brief`: class `DrawingBrief`
  - `TEMPLATE: ClassVar[str]`
  - `ANSWER_KEY: ClassVar[str]`
  - `MARK: ClassVar[str]`
  - `CODE_SOURCE: ClassVar[str]`
  - `SCREENSHOT_SOURCE: ClassVar[str]`
  - `NOTHING: ClassVar[str]`
  - `STATES_SOURCE: ClassVar[str]`
  - `REFUSED_SOURCE: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def drawing_brief(self, screen: FoundScreen, files: Sequence[str], screenshots: Sequence[str], template: str) -> str`
  - `def retry_brief(self, brief: str, findings: Sequence[DraftFinding]) -> str`
- `hscaffold.module.rule.efficiency.collect.collect`: class `EfficiencyCollection(RulesFlow)`
  - `NOT_KNOWN: ClassVar[str]`
  - `PHASE_LINE: ClassVar[str]`
  - `TICKET_LINE: ClassVar[str]`
  - `HOST_LINE: ClassVar[str]`
  - `UNTRUSTED_LINE: ClassVar[str]`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole]=None, reader: Optional[PhaseFactsReader]=None, phase_end: Optional[PhaseEnd]=None, logger: Optional[Logger]=None) -> None`
  - `def ticket_line(self, ticket: TicketFacts) -> str`
  - `def lines(self, facts: PhaseFacts) -> List[str]`
  - `def document(self, facts: PhaseFacts) -> str`
  - `async def collect(self, phase: str, as_json: bool) -> ExitCode`
- `hscaffold.module.rule.efficiency.fact.fact`: class `PhaseFactsReader`
  - `PHASE_PATTERN: ClassVar[str]`
  - `TICKETS_FOLDER: ClassVar[str]`
  - `CONFIG_FILE: ClassVar[str]`
  - `def __init__(self, root: Path, roadmap: Optional[Roadmap]=None, done: Optional[DoneTickets]=None, logger: Optional[Logger]=None) -> None`
  - `def phase(self, text: str) -> str`
  - `def ticket_ids(self, phase: str) -> List[str]`
  - `def ticket(self, ticket_id: str, done: bool) -> TicketFacts`
  - `async def read(self, phase: str) -> PhaseFacts`
- `hscaffold.module.ticket.agent.agent`: class `TicketAgent`
  - `TIMEOUT_S: ClassVar[int]`
  - `def __init__(self, root: Path, adapter: Optional[AiToolAdapter]=None, lookup: Optional[AdapterLookup]=None, logger: Optional[Logger]=None) -> None`
  - `def adapter_for(self, config: HarnessConfig) -> AiToolAdapter`
  - `async def ask(self, config: HarnessConfig, kind: AgentKind, ticket_id: str, template: Path, values: Dict[str, str], answer: Type[AnswerT]) -> AnswerT`
- `hscaffold.module.ticket.run.prompt.prompt`: class `WorkerPrompt`
  - `TEMPLATE_OWNER: ClassVar[Tuple[str, ...]]`
  - `WORKER_FILE: ClassVar[str]`
  - `INTEGRATOR_FILE: ClassVar[str]`
  - `NONE: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def worker(self, ticket_id: str, task: PlanTask, instruction: str='') -> str`
  - `def integrator(self, ticket_id: str, task: PlanTask, patch: str, owners: Dict[str, str]) -> str`
- `hscaffold.module.ticket.run.worker.worker`: class `TaskWorker(AsyncRunnable)`
  - `TIMEOUT_S: ClassVar[int]`
  - `TESTS_AGENT: ClassVar[str]`
  - `BLOCKED_KEY: ClassVar[str]`
  - `ASSUMPTIONS_KEY: ClassVar[str]`
  - `PROBLEM_KEY: ClassVar[str]`
  - `RETRY_PROBLEM: ClassVar[str]`
  - `def __init__(self, root: Path, ticket_id: str, task: PlanTask, adapter: AiToolAdapter, load: TicketTestLoad, instruction: str='', logger: Optional[Logger]=None) -> None`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`

### T9.44

Commits on `origin/develop`: `6e227ce8b` T9.44: Neutral agent and skill packs rendered into every adapter.

- `hscaffold.core.agent.exception`: re-exports `SEAgentPackBodyMissing`, `SEAgentPackError`, `SEAgentPackFileInvalid`, `SEAgentPackFileUnreadable`, `SEAgentPackSectionInvalid`
- `hscaffold.core.agent.exception.agent_pack_errors`: class `SEAgentPackError(SEError)`; class `SEAgentPackBodyMissing(SEAgentPackError)`; class `SEAgentPackFileInvalid(SEAgentPackError)`; class `SEAgentPackFileUnreadable(SEAgentPackError)`; class `SEAgentPackSectionInvalid(SEAgentPackError)`
- `hscaffold.core.agent.pack.pack`: class `AgentPackFile`
  - `SECTION: ClassVar[str]`
  - `BODY_OWNER: ClassVar[Tuple[str, ...]]`
  - `PACK_FOLDER: ClassVar[str]`
  - `BODY_SUFFIX: ClassVar[str]`
  - `SECTION_KEYS: ClassVar[Tuple[str, ...]]`
  - `TEXT_KEYS: ClassVar[Tuple[str, ...]]`
  - `FRONT_MATTER_PATTERN: ClassVar[str]`
  - `def __init__(self, app_config: Optional[AppConfigFile]=None, logger: Optional[Logger]=None) -> None`
  - `def body_path(self, kind: AgentKind) -> Path`
  - `def read(self) -> AgentPack`
  - `def parse(self, kind: str, text: str) -> AgentDefinition`
  - `def read_folder(self, folder: Path) -> AgentPack`
- `hscaffold.core.skill.exception`: re-exports `SESkillCatalogInvalid`, `SESkillError`, `SESkillPackInvalid`, `SESkillPackUnreadable`
- `hscaffold.core.skill.exception.skill_errors`: class `SESkillError(SEError)`; class `SESkillCatalogInvalid(SESkillError)`; class `SESkillPackInvalid(SESkillError)`; class `SESkillPackUnreadable(SESkillError)`
- `hscaffold.core.skill.pack.pack`: class `SkillPackFile`
  - `OWNER: ClassVar[Tuple[str, ...]]`
  - `FILE_NAME: ClassVar[str]`
  - `BODY_KEY: ClassVar[str]`
  - `FRONT_MATTER_PATTERN: ClassVar[str]`
  - `def __init__(self, app_config: Optional[AppConfigFile]=None, logger: Optional[Logger]=None) -> None`
  - `def folder(self) -> Path`
  - `def names(self) -> List[str]`
  - `def path(self, name: str) -> Path`
  - `def parse(self, name: str, text: str) -> SkillDefinition`
  - `def read(self) -> List[SkillDefinition]`
- `hscaffold.engine.managed.agent.agent`: class `AgentPackResolver`
  - `def __init__(self, root: Path, packs: Optional[AgentPackFile]=None, source: Optional[PackSource]=None, store: Optional[PackStore]=None, logger: Optional[Logger]=None) -> None`
  - `def pinned(self) -> List[AgentPack]`
  - `def resolve(self) -> AgentPack`
- `hscaffold.engine.managed.override.neutral.neutral`: class `NeutralOverride`
  - `AGENT_FOLDER: ClassVar[str]`
  - `SKILL_FOLDER: ClassVar[str]`
  - `SKILL_FILE: ClassVar[str]`
  - `def __init__(self, root: Path, overrides: Optional[OverrideFolder]=None, logger: Optional[Logger]=None) -> None`
  - `def agent_path(self, kind: AgentKind) -> str`
  - `def skill_path(self, name: str) -> str`
  - `def agent(self, definition: AgentDefinition) -> AgentDefinition`
  - `def skill(self, name: str, text: str) -> str`
  - `def applied(self) -> List[str]`
- `hscaffold.engine.managed.override.override`: class `OverrideFolder`
  - `DEFAULT_FOLDER: ClassVar[str]`
  - `HEADER_TEXT: ClassVar[str]`
  - `THREE_WAY_TEXT: ClassVar[str]`
  - `JSON_SUFFIXES: ClassVar[FrozenSet[str]]`
  - `YAML_SUFFIXES: ClassVar[FrozenSet[str]]`
  - `TOML_SUFFIXES: ClassVar[FrozenSet[str]]`
  - `STYLES_SECTION: ClassVar[str]`
  - `TEAM_OWNED_CAUSE: ClassVar[str]`
  - `TEAM_OWNED_ACTION: ClassVar[str]`
  - `NEUTRAL_FOLDERS: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, root: Path, folder: Optional[str]=None, comment_styles: Optional[Mapping[str, CommentStyle]]=None, app_config: Optional[AppConfigFile]=None, team_owned: Optional[Iterable[str]]=None, logger: Optional[Logger]=None) -> None`
  - `def target_format(self, path: str) -> OverrideFormat`
  - `def header(self, path: str) -> str`
  - `def three_way_header(self, path: str) -> str`
  - `def parse(self, path: str, text: str) -> Override`
  - `def merge_override(self, generated: str, override: Override) -> str`
  - `def is_neutral(self, target: str) -> bool`
  - `def targets(self) -> List[str]`
  - `def neutral_targets(self) -> List[str]`
  - `def read(self, target: str) -> Optional[Override]`
  - `def refused(self) -> List[str]`
  - `def orphans(self, generated: Iterable[str]) -> List[str]`
  - `def merge_all(self, rendered: Mapping[str, str]) -> OverrideReport`
- `hscaffold.engine.managed.render.render`: class `AdapterFileRender`
  - `def __init__(self, scope_root: Path, agents: Optional[AgentPackResolver]=None, neutral: Optional[NeutralOverride]=None, logger: Optional[Logger]=None) -> None`
  - `def pack(self) -> AgentPack`
  - `def render(self, adapter: AiToolAdapter, spec: FileSpec, templates: Sequence[Template], config: HarnessConfig) -> str`
- `hscaffold.extension.adapter.ai.antigravity.antigravity`: class `AntigravityAdapter(AiToolAdapter[AntigravityOutputReader])`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `EXECUTABLE: ClassVar[str]`
  - `CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]]`
  - `GLOBAL_ROOT: ClassVar[Optional[str]]`
  - `RULES_INDEX_NAME: ClassVar[str]`
  - `USER_SETTINGS_PATH: ClassVar[str]`
  - `PROJECT_KINDS: ClassVar[Tuple[FileKind, ...]]`
  - `GLOBAL_KINDS: ClassVar[Tuple[FileKind, ...]]`
  - `VERSION_TIMEOUT_S: ClassVar[int]`
  - `PROJECT_PREFIX: ClassVar[str]`
  - `INSTRUCTIONS_FILE: ClassVar[str]`
  - `PROMPT_OPTION: ClassVar[str]`
  - `MODEL_OPTION: ClassVar[str]`
  - `FORMAT_OPTIONS: ClassVar[Tuple[str, str]]`
  - `TEMPLATES: ClassVar[Tuple[Tuple[FileKind, str, str, bool], ...]]`
  - `TOOL_FOLDERS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]]`
  - `KEY_MANAGED_PATHS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]]`
  - `INSTRUCTION_PATHS: ClassVar[Tuple[str, ...]]`
  - `INSTRUCTION_GLOBS: ClassVar[Tuple[Tuple[str, str], ...]]`
  - `TIER_MODELS: ClassVar[Dict[AgentTier, str]]`
  - `TOOL_NAMES: ClassVar[Dict[AgentTool, Tuple[str, ...]]]`
  - `FORBIDDEN_ACTIONS: ClassVar[Tuple[str, ...]]`
  - `LACKS: ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]]`
  - `CI_LACKS: ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]]`
  - `def __init__(self, executable: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def render_agent(self, agent: AgentDefinition) -> str`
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
  - `def __init__(self, executable: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def rule_layout(self) -> Optional[RuleLayout]`
  - `def instruction_reader(self) -> Optional[InstructionReader]`
  - `def hook_mapping(self) -> Optional[HookMapping]`
  - `def templates(self) -> List[Template]`
  - `def settings_problems(self, settings: Dict[str, JsonValue]) -> List[str]`
  - `def finish_file(self, spec: FileSpec, text: str) -> str`
  - `def scope_folder(self, scope: AiToolScope, project_root: Path, home_root: Path) -> Path`
  - `def file_in_force(self, kind: FileKind, name: str, project_root: Path, home_root: Path) -> Optional[Path]`
- `hscaffold.extension.adapter.ai.codex.codex`: class `CodexAdapter(AiToolAdapter[CodexOutputReader])`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `EXECUTABLE: ClassVar[str]`
  - `CATALOG_PROVIDER: ClassVar[Optional[str]]`
- … 294 more line(s) left out: read the files above.
