# 🧭 Planner facts: T6.03

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `5a660679d` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T5.18** (open): `src/hscaffold/command/README.md`, `src/hscaffold/command/ticket/ticket.py`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/app.yaml`, `src/hscaffold/module/ticket/README.md`, `src/hscaffold/module/ticket/group/planning/planning.py`, `src/hscaffold/module/ticket/opening/roadmap/roadmap.py`, `src/hscaffold/module/ticket/pack/__init__.py`, `src/hscaffold/module/ticket/pack/exception/__init__.py`, `src/hscaffold/module/ticket/pack/exception/ticket_pack_errors.py`, `src/hscaffold/module/ticket/pack/proposal/__init__.py`, `src/hscaffold/module/ticket/pack/proposal/proposal.py`, `src/hscaffold/module/ticket/pack/selection/__init__.py`, `src/hscaffold/module/ticket/pack/selection/selection.py`, `src/hscaffold/module/ticket/plan/document/document.py`, `src/hscaffold/module/ticket/plan/planning.py`, `src/hscaffold/module/ticket/plan/question/review/review.py`, `tests/command/ticket/test_workflow.py`, `tests/engine/orchestrator/pack/shipped/test_neutral.py`, `tests/engine/orchestrator/pack/shipped/test_quick.py`, `tests/engine/orchestrator/pack/shipped/test_sample.py`, `tests/engine/orchestrator/pack/shipped/test_thorough.py`, `tests/module/ticket/group/planning/test_workflow.py`, `tests/module/ticket/opening/roadmap/test_size.py`, `tests/module/ticket/pack/exception/test_ticket_pack_errors.py`, `tests/module/ticket/pack/proposal/test_proposal.py`, `tests/module/ticket/pack/selection/selection/helpers.py`, `tests/module/ticket/pack/selection/selection/test_named.py`, `tests/module/ticket/pack/selection/selection/test_proposed.py`, `tests/module/ticket/pack/selection/selection/test_recorded.py`, `tests/module/ticket/pack/selection/selection/test_unattended.py`, `tests/module/ticket/plan/document/workflow/test_record.py`, `tests/module/ticket/plan/document/workflow/test_show.py`, `tests/module/ticket/plan/planning/test_workflow.py`, `tests/module/ticket/plan/question/review/test_workflow.py`
- **T5.20** (committed on feature/tickets, not merged): `src/hscaffold/core/config/README.md`, `src/hscaffold/core/config/file.py`, `src/hscaffold/engine/orchestrator/README.md`, `src/hscaffold/engine/orchestrator/routing/__init__.py`, `src/hscaffold/engine/orchestrator/routing/exception/__init__.py`, `src/hscaffold/engine/orchestrator/routing/exception/routing_errors.py`, `src/hscaffold/engine/orchestrator/routing/performer/__init__.py`, `src/hscaffold/engine/orchestrator/routing/performer/performer.py`, `src/hscaffold/engine/orchestrator/routing/routing.py`, `src/hscaffold/engine/orchestrator/run/journal/journal.py`, `src/hscaffold/model/engine/orchestrator/run/journal/README.md`, `src/hscaffold/model/engine/orchestrator/run/journal/task/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/journal/task/exception/journal_task_exceptions.py`, `src/hscaffold/model/engine/orchestrator/run/journal/task/task.py`, `src/hscaffold/module/ticket/README.md`, `src/hscaffold/module/ticket/review/fix/fix.py`, `src/hscaffold/module/ticket/run/factory/factory.py`, `src/hscaffold/module/ticket/run/run.py`, `src/hscaffold/module/ticket/run/wave/wave.py`, `tests/core/config/test_routing_tool.py`, `tests/engine/orchestrator/routing/conftest.py`, `tests/engine/orchestrator/routing/exception/test_routing_errors.py`, `tests/engine/orchestrator/routing/pack/stand_in_first.py`, `tests/engine/orchestrator/routing/pack/stand_in_performer.py`, `tests/engine/orchestrator/routing/pack/stand_in_second.py`, `tests/engine/orchestrator/routing/pack/test_default.py`, `tests/engine/orchestrator/routing/performer/test_performer.py`, `tests/engine/orchestrator/routing/test_available.py`, `tests/engine/orchestrator/routing/test_credit.py`, `tests/engine/orchestrator/routing/test_routing.py`, `tests/engine/orchestrator/routing/tool/first.py`, `tests/engine/orchestrator/routing/tool/second.py`, `tests/engine/orchestrator/run/journal/test_tool.py`, `tests/model/engine/orchestrator/run/journal/task/test_tool.py`, `tests/module/ticket/review/fix/test_routing.py`, `tests/module/ticket/run/factory/test_routing.py`, `tests/module/ticket/run/run/test_routing.py`, `tests/module/ticket/run/tool/first.py`, `tests/module/ticket/run/tool/second.py`, `tests/module/ticket/run/wave/test_routing.py`
- **T5.21** (open): `src/hscaffold/model/engine/orchestrator/pack/README.md`, `src/hscaffold/model/engine/orchestrator/pack/enums.py`, `src/hscaffold/model/engine/orchestrator/pack/step/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/pack/step/exception/workflow_step_exceptions.py`, `src/hscaffold/model/engine/orchestrator/pack/step/step.py`, `src/hscaffold/module/ticket/README.md`, `src/hscaffold/module/ticket/review/agent/agent.py`, `src/hscaffold/module/ticket/review/choice/__init__.py`, `src/hscaffold/module/ticket/review/choice/choice.py`, `src/hscaffold/module/ticket/review/panel/__init__.py`, `src/hscaffold/module/ticket/review/panel/panel.py`, `src/hscaffold/module/ticket/review/review.py`, `tests/model/engine/orchestrator/pack/step/test_lens.py`, `tests/model/engine/orchestrator/pack/test_enums.py`, `tests/module/ticket/review/agent/test_lens.py`, `tests/module/ticket/review/choice/test_choice.py`, `tests/module/ticket/review/panel/panel/helpers.py`, `tests/module/ticket/review/panel/panel/stand_in_lens_reviewer.py`, `tests/module/ticket/review/panel/panel/test_assignment.py`, `tests/module/ticket/review/panel/panel/test_limit.py`, `tests/module/ticket/review/panel/panel/test_verdict.py`, `tests/module/ticket/review/review/lensed/choice/stand_in_lens_choice.py`, `tests/module/ticket/review/review/lensed/helpers.py`, `tests/module/ticket/review/review/lensed/stand_in_lens_agent.py`, `tests/module/ticket/review/review/lensed/stand_in_lens_choice.py`, `tests/module/ticket/review/review/lensed/test_confirm.py`, `tests/module/ticket/review/review/lensed/test_full.py`
- **T5.26** (open): `src/hscaffold/extension/adapter/ai/open/__init__.py`, `src/hscaffold/extension/adapter/ai/open/agent/README.md`, `src/hscaffold/extension/adapter/ai/open/agent/__init__.py`, `src/hscaffold/extension/adapter/ai/open/agent/agent.py`, `tests/extension/adapter/ai/open/agent/stand_in_tool.py`, `tests/extension/adapter/ai/open/agent/test_command.py`, `tests/extension/adapter/ai/open/agent/test_contract.py`, `tests/extension/adapter/ai/open/agent/test_provider.py`
- **T6.10** (open): `docs/technical/interfaces/pm-tool.md`, `src/hscaffold/extension/adapter/pm/README.md`, `src/hscaffold/extension/adapter/pm/github/README.md`, `src/hscaffold/extension/adapter/pm/github/github.py`, `src/hscaffold/extension/adapter/pm/tool.py`, `src/hscaffold/module/ticket/README.md`, `src/hscaffold/module/ticket/start/rule/rule.py`, `src/hscaffold/module/ticket/start/rule/team/__init__.py`, `src/hscaffold/module/ticket/start/rule/team/change/__init__.py`, `src/hscaffold/module/ticket/start/rule/team/change/change.py`, `src/hscaffold/module/ticket/start/rule/team/publication/__init__.py`, `src/hscaffold/module/ticket/start/rule/team/publication/publication.py`, `src/hscaffold/module/ticket/start/rule/team/team.py`, `tests/contract/pm/github/comment/test_comment.py`, `tests/contract/pm/github/recording/api.py`, `tests/contract/pm/github/recording/board.py`, `tests/extension/adapter/pm/test_comment.py`, `tests/module/ticket/start/rule/rule/team/conftest.py`, `tests/module/ticket/start/rule/rule/team/helpers.py`, `tests/module/ticket/start/rule/rule/team/lock/test_plain.py`, `tests/module/ticket/start/rule/rule/team/lock/test_pull.py`, `tests/module/ticket/start/rule/rule/team/lock/test_ticket.py`, `tests/module/ticket/start/rule/rule/team/refusal/test_publish.py`, `tests/module/ticket/start/rule/rule/team/refusal/test_unreachable.py`, `tests/module/ticket/start/rule/rule/team/test_force.py`, `tests/module/ticket/start/rule/rule/team/test_prerequisite.py`, `tests/module/ticket/start/rule/team/change/test_change.py`, `tests/module/ticket/start/rule/team/publication/test_publication.py`, `tests/module/ticket/start/rule/team/stand_in_host.py`, `tests/module/ticket/start/rule/team/stand_in_tool.py`, `tests/module/ticket/start/rule/team/team/helpers.py`, `tests/module/ticket/start/rule/team/team/test_forced.py`, `tests/module/ticket/start/rule/team/team/test_publish.py`, `tests/module/ticket/start/rule/team/team/test_read.py`
- **T7.09** (committed on feature/tickets, not merged): `src/hscaffold/model/module/adoption/README.md`, `src/hscaffold/model/module/adoption/capture/__init__.py`, `src/hscaffold/model/module/adoption/capture/enums.py`, `src/hscaffold/model/module/adoption/capture/result/__init__.py`, `src/hscaffold/model/module/adoption/capture/result/exception/__init__.py`, `src/hscaffold/model/module/adoption/capture/result/exception/application_shot_result_exceptions.py`, `src/hscaffold/model/module/adoption/capture/result/result.py`, `src/hscaffold/model/module/adoption/capture/shot/__init__.py`, `src/hscaffold/model/module/adoption/capture/shot/exception/__init__.py`, `src/hscaffold/model/module/adoption/capture/shot/exception/application_shot_exceptions.py`, `src/hscaffold/model/module/adoption/capture/shot/shot.py`, `src/hscaffold/model/module/adoption/capture/target/__init__.py`, `src/hscaffold/model/module/adoption/capture/target/exception/__init__.py`, `src/hscaffold/model/module/adoption/capture/target/exception/application_target_exceptions.py`, `src/hscaffold/model/module/adoption/capture/target/target.py`, `src/hscaffold/model/module/adoption/step/enums.py`, `src/hscaffold/model/module/spec/README.md`, `src/hscaffold/model/module/spec/screenshot/manifest/entry/entry.py`, `src/hscaffold/model/module/spec/screenshot/manifest/entry/exception/__init__.py`, `src/hscaffold/model/module/spec/screenshot/manifest/entry/exception/screenshot_entry_exceptions.py`, `src/hscaffold/module/adoption/README.md`, `src/hscaffold/module/adoption/capture/__init__.py`, `src/hscaffold/module/adoption/capture/account/__init__.py`, `src/hscaffold/module/adoption/capture/account/account.py`, `src/hscaffold/module/adoption/capture/browser/__init__.py`, `src/hscaffold/module/adoption/capture/browser/browser.py`, `src/hscaffold/module/adoption/capture/browser/factory/__init__.py`, `src/hscaffold/module/adoption/capture/browser/factory/factory.py`, `src/hscaffold/module/adoption/capture/exception/__init__.py`, `src/hscaffold/module/adoption/capture/exception/adoption_capture_errors.py`, `src/hscaffold/module/adoption/capture/plan/__init__.py`, `src/hscaffold/module/adoption/capture/plan/plan.py`, `src/hscaffold/module/adoption/capture/report/__init__.py`, `src/hscaffold/module/adoption/capture/report/report.py`, `src/hscaffold/module/adoption/capture/request/__init__.py`, `src/hscaffold/module/adoption/capture/request/request.py`, `src/hscaffold/module/adoption/capture/run/__init__.py`, `src/hscaffold/module/adoption/capture/run/factory/__init__.py`, `src/hscaffold/module/adoption/capture/run/factory/factory.py`, `src/hscaffold/module/adoption/capture/run/run.py`, `src/hscaffold/module/adoption/capture/source/__init__.py`, `src/hscaffold/module/adoption/capture/source/source.py`, `src/hscaffold/module/adoption/capture/step/__init__.py`, `src/hscaffold/module/adoption/capture/step/step.py`, `tests/model/module/adoption/capture/result/test_result.py`, `tests/model/module/adoption/capture/shot/test_shot.py`, `tests/model/module/adoption/capture/target/test_target.py`, `tests/model/module/adoption/capture/test_enums.py`, `tests/model/module/adoption/step/test_enums.py`, `tests/model/module/spec/screenshot/manifest/entry/test_entry.py`, `tests/model/module/spec/screenshot/manifest/test_manifest.py`, `tests/module/adoption/capture/account/test_account.py`, `tests/module/adoption/capture/browser/conftest.py`, `tests/module/adoption/capture/browser/factory/test_factory.py`, `tests/module/adoption/capture/browser/stand_in_site.py`, `tests/module/adoption/capture/browser/test_browser.py`, `tests/module/adoption/capture/exception/test_adoption_capture_errors.py`, `tests/module/adoption/capture/plan/test_plan.py`, `tests/module/adoption/capture/report/test_report.py`, `tests/module/adoption/capture/request/test_request.py`, `tests/module/adoption/capture/run/factory/test_factory.py`, `tests/module/adoption/capture/run/run/conftest.py`, `tests/module/adoption/capture/run/run/helpers.py`, `tests/module/adoption/capture/run/run/test_cleanup.py`, `tests/module/adoption/capture/run/run/test_outcome.py`, `tests/module/adoption/capture/run/run/test_refusal.py`, `tests/module/adoption/capture/run/stand_in_capture.py`, `tests/module/adoption/capture/run/stand_in_factory.py`, `tests/module/adoption/capture/source/test_source.py`, `tests/module/adoption/capture/step/step/conftest.py`, `tests/module/adoption/capture/step/step/helpers.py`, `tests/module/adoption/capture/step/step/test_capture.py`, `tests/module/adoption/capture/step/step/test_cleanup.py`, `tests/module/adoption/capture/step/step/test_refusal.py`, `tests/module/adoption/capture/step/step/test_secret.py`, `tests/module/spec/screenshot/manifest/test_manifest.py`
- **T9.07** (committed on feature/tickets, not merged): `.github/workflows/README.md`, `.github/workflows/package-binaries.yml`, `.github/workflows/package-homebrew.yml`, `.github/workflows/package-pypi.yml`, `.github/workflows/release.yml`, `packaging/README.md`, `packaging/release/assets.py`, `packaging/release/plan.py`, `packaging/release/push.sh`, `packaging/release/summary.py`, `tests/ci/workflows/test_package_workflows.py`, `tests/packaging/freeze/workflow/test_package_binaries.py`, `tests/packaging/homebrew/workflow/test_package_homebrew.py`, `tests/packaging/pypi/test_workflow.py`, `tests/packaging/release/test_assets.py`, `tests/packaging/release/test_plan.py`, `tests/packaging/release/test_push.py`, `tests/packaging/release/test_summary.py`, `tests/packaging/release/workflow/test_build.py`, `tests/packaging/release/workflow/test_publish.py`, `tests/packaging/release/workflow/test_summary.py`, `tests/packaging/release/workflow/test_trigger.py`, `tests/packaging/release/workflow/test_verify.py`

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `docs/technical/interfaces/pm-tool.md` | T6.10 |
| `packaging/README.md` | T9.07 |
| `pyproject.toml` | free |
| `src/hscaffold/README.md` | free |
| `src/hscaffold/command/README.md` | T5.18 |
| `src/hscaffold/core/README.md` | free |
| `src/hscaffold/engine/README.md` | free |
| `src/hscaffold/extension/README.md` | free |
| `src/hscaffold/extension/adapter/README.md` | free |
| `src/hscaffold/extension/adapter/ai/README.md` | free |
| `src/hscaffold/extension/adapter/git/README.md` | free |
| `src/hscaffold/extension/adapter/pm/README.md` | T6.10 |
| `src/hscaffold/extension/pack/README.md` | free |
| `src/hscaffold/model/README.md` | free |
| `src/hscaffold/model/engine/orchestrator/README.md` | free |
| `src/hscaffold/model/module/setup/README.md` | free |
| `src/hscaffold/model/module/spec/README.md` | T7.09 |
| `src/hscaffold/module/README.md` | free |
| `src/hscaffold/module/spec/README.md` | free |
| `uv.lock` | free |

The other 15 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/command/board/show.py, src/hscaffold/core/terminal/output/view/board, src/hscaffold/module/board/view, tests/module/board/view). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

- None: every such folder holds fewer than 4 Python files.

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T6.02

Commits on `origin/develop`: `0f363f403` T6.02: Cards moved as tickets progress.

- `hscaffold.model.core.config.board.config`: class `BoardConfig(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `close_done: bool`
- `hscaffold.model.core.config.board.exception`: re-exports `SEBoardConfigInvalidCloseDone`, `SEInvalidBoardConfigException`
- `hscaffold.model.core.config.board.exception.board_config_exceptions`: class `SEInvalidBoardConfigException(SEInvalidModelException)`; class `SEBoardConfigInvalidCloseDone(SEInvalidBoardConfigException)`
- `hscaffold.model.core.config.harness.config.config`: class `HarnessConfig(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `project: ProjectConfig`
  - `languages: List[LanguageConfig]`
  - `git: GitConfig`
  - `project_management: ProjectManagementConfig`
  - `ai_tools: List[AiToolConfig]`
  - `modules: ModulesConfig`
  - `rules: Optional[RulesConfig]`
  - `specs: Optional[SpecsConfig]`
  - `telemetry: Optional[bool]`
  - `orchestrator: Optional[OrchestratorConfig]`
  - `gui: Optional[GuiConfig]`
  - `team: Optional[TeamConfig]`
  - `board: Optional[BoardConfig]`
  - `@property def language_ids(self) -> List[str]`
  - `def check_toolchains(self, toolchains: Mapping[str, Sequence[str]]) -> None`
  - `def without_default_toolchains(self, toolchains: Mapping[str, Sequence[str]]) -> HarnessConfig`
- `hscaffold.model.core.config.pm.column.config`: class `ProjectManagementColumnsConfig(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `ACTION: ClassVar[str]`
  - `backlog: str`
  - `ready: str`
  - `planned: str`
  - `running: str`
  - `in_review: str`
  - `done: str`
- `hscaffold.model.core.config.pm.column.exception`: re-exports `SEInvalidProjectManagementColumnsConfigException`, `SEProjectManagementColumnsConfigInvalidBacklog`, `SEProjectManagementColumnsConfigInvalidDone`, `SEProjectManagementColumnsConfigInvalidInReview`, `SEProjectManagementColumnsConfigInvalidPlanned`, `SEProjectManagementColumnsConfigInvalidReady`, `SEProjectManagementColumnsConfigInvalidRunning`
- `hscaffold.model.core.config.pm.column.exception.project_management_columns_config_exceptions`: class `SEInvalidProjectManagementColumnsConfigException(SEInvalidModelException)`; class `SEProjectManagementColumnsConfigInvalidBacklog(SEInvalidProjectManagementColumnsConfigException)`; class `SEProjectManagementColumnsConfigInvalidDone(SEInvalidProjectManagementColumnsConfigException)`; class `SEProjectManagementColumnsConfigInvalidInReview(SEInvalidProjectManagementColumnsConfigException)`; class `SEProjectManagementColumnsConfigInvalidPlanned(SEInvalidProjectManagementColumnsConfigException)`; class `SEProjectManagementColumnsConfigInvalidReady(SEInvalidProjectManagementColumnsConfigException)`; class `SEProjectManagementColumnsConfigInvalidRunning(SEInvalidProjectManagementColumnsConfigException)`
- `hscaffold.model.core.config.pm.config`: class `ProjectManagementConfig(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `SITE_SCHEMES: ClassVar[Tuple[str, ...]]`
  - `tool: ProjectManagementTool`
  - `site: Optional[str]`
  - `project: Optional[str]`
  - `columns: Optional[ProjectManagementColumnsConfig]`
- `hscaffold.model.module.board.cache.cache`: class `BoardCache(BaseModel)`
  - `entries: List[CacheEntry]`
  - `pending: List[PendingMove]`
  - `def find(self, roadmap_id: str) -> Optional[CacheEntry]`
  - `def state_of(self, roadmap_id: str) -> Optional[TicketState]`
  - `def is_closed(self, roadmap_id: str) -> bool`
  - `def moved(self, roadmap_id: str, state: TicketState) -> BoardCache`
  - `def closed_item(self, roadmap_id: str) -> BoardCache`
  - `def queued(self, roadmap_id: str, state: TicketState) -> BoardCache`
- `hscaffold.model.module.board.cache.entry.entry`: class `CacheEntry(BaseModel)`
  - `REQUIRED: ClassVar[Dict[str, str]]`
  - `roadmap_id: str`
  - `column: Optional[TicketState]`
  - `closed: bool`
- `hscaffold.model.module.board.cache.entry.exception`: re-exports `SECacheEntryInvalidClosed`, `SECacheEntryInvalidColumn`, `SECacheEntryInvalidRoadmapId`, `SEInvalidCacheEntryException`
- `hscaffold.model.module.board.cache.entry.exception.cache_entry_exceptions`: class `SEInvalidCacheEntryException(SEInvalidModelException)`; class `SECacheEntryInvalidClosed(SEInvalidCacheEntryException)`; class `SECacheEntryInvalidColumn(SEInvalidCacheEntryException)`; class `SECacheEntryInvalidRoadmapId(SEInvalidCacheEntryException)`
- `hscaffold.model.module.board.cache.exception`: re-exports `SEBoardCacheDuplicateEntry`, `SEBoardCacheDuplicatePending`, `SEBoardCacheInvalidEntries`, `SEBoardCacheInvalidPending`, `SEInvalidBoardCacheException`
- `hscaffold.model.module.board.cache.exception.board_cache_exceptions`: class `SEInvalidBoardCacheException(SEInvalidModelException)`; class `SEBoardCacheDuplicateEntry(SEInvalidBoardCacheException)`; class `SEBoardCacheDuplicatePending(SEInvalidBoardCacheException)`; class `SEBoardCacheInvalidEntries(SEInvalidBoardCacheException)`; class `SEBoardCacheInvalidPending(SEInvalidBoardCacheException)`
- `hscaffold.model.module.board.cache.pending.exception`: re-exports `SEInvalidPendingMoveException`, `SEPendingMoveInvalidRoadmapId`, `SEPendingMoveInvalidState`
- `hscaffold.model.module.board.cache.pending.exception.pending_move_exceptions`: class `SEInvalidPendingMoveException(SEInvalidModelException)`; class `SEPendingMoveInvalidRoadmapId(SEInvalidPendingMoveException)`; class `SEPendingMoveInvalidState(SEInvalidPendingMoveException)`
- `hscaffold.model.module.board.cache.pending.pending`: class `PendingMove(BaseModel)`
  - `REQUIRED: ClassVar[Dict[str, str]]`
  - `roadmap_id: str`
  - `state: TicketState`
- `hscaffold.model.module.board.move.enums`: class `BoardMoveOutcome(StrEnum)`; class `TicketStep(StrEnum)`
- `hscaffold.module.board.column.column`: class `BoardColumn`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def mapping(self, config: HarnessConfig) -> ColumnMapping`
  - `def missing(self, adapter: ProjectToolAdapter, mapping: ColumnMapping, state: TicketState) -> Optional[str]`
- `hscaffold.module.board.column.parent.parent`: class `ParentColumn`
  - `UNDER_WAY: ClassVar[FrozenSet[TicketState]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def state(self, children: Sequence[TicketState]) -> TicketState`
- `hscaffold.module.board.move.cache.cache`: class `BoardCacheFile`
  - `FOLDER: ClassVar[str]`
  - `NAME: ClassVar[str]`
  - `GIT_DIR_PREFIX: ClassVar[str]`
  - `def __init__(self, root: Path, logger: Optional[Logger]=None) -> None`
  - `def path(self) -> Path`
  - `def read(self) -> BoardCache`
  - `def write(self, cache: BoardCache) -> None`
- `hscaffold.module.board.move.closing.closing`: class `BoardClosing`
  - `LINE: ClassVar[str]`
  - `def __init__(self, adapter: ProjectToolAdapter, console: TerminalConsole, logger: Optional[Logger]=None) -> None`
  - `def close(self, cache: BoardCache, register: BoardRegister, record: BoardRecord) -> BoardCache`
- `hscaffold.module.board.move.exception`: re-exports `SEBoardMoveCacheUnwritable`, `SEBoardMoveError`
- `hscaffold.module.board.move.exception.board_move_errors`: class `SEBoardMoveError(SEBoardError)`; class `SEBoardMoveCacheUnwritable(SEBoardMoveError)`
- `hscaffold.module.board.move.move`: class `BoardMove(BoardFlow)`
  - `NO_ITEM_LINE: ClassVar[str]`
  - `COLUMN_LINE: ClassVar[str]`
  - `PENDING_LINE: ClassVar[str]`
  - `CREDENTIAL_LINE: ClassVar[str]`
  - `DEGRADED_LINE: ClassVar[str]`
  - `CACHE_LINE: ClassVar[str]`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole]=None, adapter: Optional[ProjectToolAdapter]=None, board_file: Optional[BoardFile]=None, cache_file: Optional[BoardCacheFile]=None, logger: Optional[Logger]=None) -> None`
  - `def state_of(self, step: TicketStep) -> TicketState`
  - `def step(self, ticket_id: str, step: TicketStep) -> BoardMoveOutcome`
  - `def move(self, ticket_id: str, state: TicketState) -> BoardMoveOutcome`
- `hscaffold.module.board.move.parent.parent`: class `ParentMove`
  - `LINE: ClassVar[str]`
  - `def __init__(self, adapter: ProjectToolAdapter, console: TerminalConsole, logger: Optional[Logger]=None) -> None`
  - `def follow(self, cache: BoardCache, register: BoardRegister, record: BoardRecord) -> BoardCache`
- `hscaffold.module.board.move.replay.replay`: class `PendingReplay`
  - `def __init__(self, adapter: ProjectToolAdapter, logger: Optional[Logger]=None) -> None`
  - `def replay(self, cache: BoardCache, register: BoardRegister, skip: str) -> BoardCache`
