# 🧭 Planner facts: T9.46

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

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/engine/orchestrator/run/agent/request.py, src/hscaffold/engine/orchestrator/run/journal/journal.py, src/hscaffold/extension/adapter/ai/antigravity/output, src/hscaffold/extension/adapter/ai/claude/output, src/hscaffold/extension/adapter/ai/codex/output, src/hscaffold/extension/adapter/ai/common/output, src/hscaffold/extension/adapter/ai/cursor/output, src/hscaffold/extension/adapter/ai/gemini/output, src/hscaffold/extension/adapter/ai/opencode/output, src/hscaffold/module/rule/efficiency/report, tests/engine/orchestrator/run/journal). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

| Folder | Python files | Open tickets adding files |
| --- | --- | --- |
| `tests/engine/orchestrator/run/journal` | 5 of 5 | none |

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
