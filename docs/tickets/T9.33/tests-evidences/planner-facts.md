# 🧭 Planner facts: T9.33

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

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/model/module/board/watch, src/hscaffold/module/board/babysit, src/hscaffold/module/ticket/plan, tests/e2e/board/babysit, tests/module/board/babysit). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

- None: every such folder holds fewer than 4 Python files.

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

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

### T9.34

Commits on `origin/develop`: `0a13d2ac0` T9.34: The QA fleet on a pull request's build.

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
  - `release: Optional[ReleaseConfig]`
  - `qa: Optional[QaConfig]`
  - `tickets: Optional[TicketsConfig]`
  - `packs: Optional[PacksConfig]`
  - `extends: Optional[str]`
  - `@property def language_ids(self) -> List[str]`
  - `@property def company(self) -> Optional[CompanyReference]`
  - `def check_toolchains(self, toolchains: Sequence[PackToolchains]) -> None`
  - `def without_default_toolchains(self, toolchains: Sequence[PackToolchains]) -> HarnessConfig`
- `hscaffold.model.core.config.module.qa.config`: class `QaConfig(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `build_environment: Optional[List[str]]`
- `hscaffold.model.core.config.module.qa.exception`: re-exports `SEInvalidQaConfigException`, `SEQaConfigInvalidBuildEnvironment`
- `hscaffold.model.core.config.module.qa.exception.qa_config_exceptions`: class `SEInvalidQaConfigException(SEInvalidHarnessConfigException)`; class `SEQaConfigInvalidBuildEnvironment(SEInvalidQaConfigException)`
- `hscaffold.model.module.qa.commit.enums`: class `CommitVerdictReason(StrEnum)`
- `hscaffold.model.module.qa.commit.environment.environment`: class `BuildEnvironment(QaModel)`
  - `address: str`
  - `build: str`
  - `contract: Optional[str]`
- `hscaffold.model.module.qa.commit.environment.exception`: re-exports `SEBuildEnvironmentInvalidAddress`, `SEBuildEnvironmentInvalidBuild`, `SEBuildEnvironmentInvalidContract`, `SEInvalidBuildEnvironmentException`
- `hscaffold.model.module.qa.commit.environment.exception.build_environment_exceptions`: class `SEInvalidBuildEnvironmentException(SEInvalidModelException)`; class `SEBuildEnvironmentInvalidAddress(SEInvalidBuildEnvironmentException)`; class `SEBuildEnvironmentInvalidBuild(SEInvalidBuildEnvironmentException)`; class `SEBuildEnvironmentInvalidContract(SEInvalidBuildEnvironmentException)`
- `hscaffold.model.module.qa.commit.verdict.exception`: re-exports `SECommitVerdictInvalidBuild`, `SECommitVerdictInvalidCommit`, `SECommitVerdictInvalidNewFingerprints`, `SECommitVerdictInvalidPassed`, `SECommitVerdictInvalidReason`, `SECommitVerdictInvalidReleaseStatus`, `SECommitVerdictInvalidRunId`, `SECommitVerdictMismatch`, `SEInvalidCommitVerdictException`
- `hscaffold.model.module.qa.commit.verdict.exception.commit_verdict_exceptions`: class `SEInvalidCommitVerdictException(SEInvalidModelException)`; class `SECommitVerdictInvalidBuild(SEInvalidCommitVerdictException)`; class `SECommitVerdictInvalidCommit(SEInvalidCommitVerdictException)`; class `SECommitVerdictInvalidNewFingerprints(SEInvalidCommitVerdictException)`; class `SECommitVerdictInvalidPassed(SEInvalidCommitVerdictException)`; class `SECommitVerdictInvalidReason(SEInvalidCommitVerdictException)`; class `SECommitVerdictInvalidReleaseStatus(SEInvalidCommitVerdictException)`; class `SECommitVerdictInvalidRunId(SEInvalidCommitVerdictException)`; class `SECommitVerdictMismatch(SEInvalidCommitVerdictException)`
- `hscaffold.model.module.qa.commit.verdict.verdict`: class `CommitVerdict(QaModel)`
  - `COMMIT_PATTERN: ClassVar[str]`
  - `FINGERPRINT_PATTERN: ClassVar[str]`
  - `commit: str`
  - `passed: bool`
  - `reason: CommitVerdictReason`
  - `release_status: Optional[ReleaseStatus]`
  - `run_id: Optional[str]`
  - `build: Optional[str]`
  - `new_fingerprints: List[str]`
  - `def check_verdict(self) -> CommitVerdict`
- `hscaffold.module.qa.runner.commit.commit`: class `CommitRun(AsyncRunnable)`
  - `RELEASE_PREFIX: ClassVar[str]`
  - `COMMIT_DIGITS: ClassVar[int]`
  - `def __init__(self, config: HarnessConfig, commit: str, project: Path, specs: Path, code: Path, runs: Path, scenarios: Path, ledger: Path, ticket: Path, delivered: Sequence[str], settings: RunnerSettings, fleet_version: str, seed: str, command: Sequence[str], current: Optional[str]=None, baseline_run: Optional[str]=None, runtime: Optional[Sequence[str]]=None, allowlist: Optional[Path]=None, start_timeout_s: Optional[float]=None, logger: Optional[Logger]=None) -> None`
  - `def set_up(self) -> bool`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`
- `hscaffold.module.qa.runner.commit.factory.factory`: class `CommitRunFactory(RunnableFactory[CommitRun])`
  - `def __init__(self, config: HarnessConfig, commit: str, project: Path, specs: Path, code: Path, runs: Path, scenarios: Path, ledger: Path, ticket: Path, delivered: Sequence[str], settings: RunnerSettings, fleet_version: str, seed: str, command: Sequence[str], current: Optional[str]=None, baseline_run: Optional[str]=None, runtime: Optional[Sequence[str]]=None, allowlist: Optional[Path]=None, start_timeout_s: Optional[float]=None, logger: Optional[Logger]=None) -> None`
  - `def create(self) -> CommitRun`
- `hscaffold.module.qa.runner.commit.fingerprint.fingerprint`: class `RunFingerprints`
  - `def __init__(self, ledger: BugLedger, logger: Optional[Logger]=None) -> None`
  - `def of_run(self, run_id: str) -> List[str]`
- `hscaffold.module.qa.runner.commit.rule.rule`: class `CommitVerdictRule`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def not_set_up(self, commit: str) -> CommitVerdict`
  - `def judge(self, commit: str, verdict: Optional[RunVerdict], fingerprints: Sequence[str], baseline: Optional[Sequence[str]], build: Optional[str]=None) -> CommitVerdict`
- `hscaffold.module.qa.runner.environment.environment`: class `BuildEnvironmentProcess(AsyncRunnable)`
  - `START_TIMEOUT_S: ClassVar[float]`
  - `STOP_TIMEOUT_S: ClassVar[float]`
  - `POLL_INTERVAL_S: ClassVar[float]`
  - `CHUNK_B: ClassVar[int]`
  - `COMMIT_VARIABLE: ClassVar[str]`
  - `def __init__(self, command: Sequence[str], commit: str, folder: Path, start_timeout_s: Optional[float]=None, logger: Optional[Logger]=None) -> None`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`
- `hscaffold.module.qa.runner.environment.factory.factory`: class `BuildEnvironmentFactory(RunnableFactory[BuildEnvironmentProcess])`
  - `def __init__(self, command: Sequence[str], commit: str, folder: Path, start_timeout_s: Optional[float]=None, logger: Optional[Logger]=None) -> None`
  - `def create(self) -> BuildEnvironmentProcess`
- `hscaffold.module.qa.runner.exception`: re-exports `SEQaRunnerAllowlistUnreadable`, `SEQaRunnerEgressFailed`, `SEQaRunnerEnvironmentFailed`, `SEQaRunnerError`, `SEQaRunnerIsolationAborted`, `SEQaRunnerLedgerUnreadable`, `SEQaRunnerRuntimeMissing`, `SEQaRunnerSettingsUnreadable`
- `hscaffold.module.qa.runner.exception.qa_runner_errors`: class `SEQaRunnerError(SEQaError)`; class `SEQaRunnerAllowlistUnreadable(SEQaRunnerError)`; class `SEQaRunnerEgressFailed(SEQaRunnerError)`; class `SEQaRunnerEnvironmentFailed(SEQaRunnerError)`; class `SEQaRunnerLedgerUnreadable(SEQaRunnerError)`; class `SEQaRunnerRuntimeMissing(SEQaRunnerError)`; class `SEQaRunnerSettingsUnreadable(SEQaRunnerError)`; class `SEQaRunnerIsolationAborted(SEQaRunnerError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `def __init__(self, cause: str, action: str, reason: IncidentReason=IncidentReason.CODE_FILE, path: Optional[str]=None) -> None`
- `hscaffold.module.qa.scenario.commit.commit`: class `CommitScenarios`
  - `def __init__(self, store: ScenarioStore, logger: Optional[Logger]=None) -> None`
  - `def select(self, delivered: Sequence[str], current: Optional[str], spec_ids: Sequence[str], known_ids: Optional[Sequence[str]]=None) -> List[QaScenario]`
- `hscaffold.module.qa.scenario.commit.item.item`: class `TicketItems`
  - `ID_PATTERN: ClassVar[str]`
  - `ID_SEPARATOR: ClassVar[str]`
  - `LINK_PATTERN: ClassVar[str]`
  - `STRIPPED_CHARACTERS: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def read(self, ticket: Path) -> List[str]`
- `hscaffold.module.qa.scenario.exception`: re-exports `SEScenarioAnswerInvalid`, `SEScenarioCompileFailed`, `SEScenarioError`, `SEScenarioPersonaMissing`, `SEScenarioRefused`, `SEScenarioSpecUnreadable`, `SEScenarioTicketUnreadable`, `SEScenarioToolMissing`, `SEScenarioUnwritable`
- `hscaffold.module.qa.scenario.exception.scenario_errors`: class `SEScenarioError(SEQaError)`; class `SEScenarioAnswerInvalid(SEScenarioError)`; class `SEScenarioCompileFailed(SEScenarioError)`; class `SEScenarioPersonaMissing(SEScenarioError)`; class `SEScenarioRefused(SEScenarioError)`; class `SEScenarioSpecUnreadable(SEScenarioError)`; class `SEScenarioTicketUnreadable(SEScenarioError)`; class `SEScenarioToolMissing(SEScenarioError)`; class `SEScenarioUnwritable(SEScenarioError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.module.qa.verdict.store.store`: class `VerdictStore`
  - `FILE_NAME: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def dump(self, verdict: RunVerdict) -> bytes`
  - `def read(self, folder: Path) -> Optional[RunVerdict]`
  - `def write(self, folder: Path, verdict: RunVerdict) -> Path`

### T9.60

Commits on `origin/develop`: `94acefbec` T9.60: Finish and the fix-up commit.

- `hscaffold.command.ticket.ticket`: class `TicketCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `OPEN_HELP: ClassVar[str]`
  - `PLAN_HELP: ClassVar[str]`
  - `APPROVE_HELP: ClassVar[str]`
  - `RUN_HELP: ClassVar[str]`
  - `FIXUP_HELP: ClassVar[str]`
  - `DIFF_HELP: ClassVar[str]`
  - `ID_HELP: ClassVar[str]`
  - `REFS_HELP: ClassVar[str]`
  - `TICKET_REFS_HELP: ClassVar[str]`
  - `WORKFLOW_HELP: ClassVar[str]`
  - `SUBJECT_HELP: ClassVar[str]`
  - `PATHS_HELP: ClassVar[str]`
  - `DRY_RUN_HELP: ClassVar[str]`
  - `FORCE_HELP: ClassVar[str]`
  - `NO_PILOTS_HELP: ClassVar[str]`
  - `REVIEW_HELP: ClassVar[str]`
  - `STATUS_HELP: ClassVar[str]`
  - `SETUP_HELP: ClassVar[str]`
  - `START_HELP: ClassVar[str]`
  - `END_HELP: ClassVar[str]`
  - `WATCH_HELP: ClassVar[str]`
  - `STOPPED_HELP: ClassVar[str]`
  - `RUN_OPTION_HELP: ClassVar[str]`
  - `REASON_HELP: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def register(self, app: typer.Typer) -> None`
  - `def open_ticket(self, ctx: typer.Context, ticket_id: Annotated[str, typer.Argument(metavar='ID', help=TicketCommand.ID_HELP)]) -> None`
  - `def plan_ticket(self, ctx: typer.Context, refs: Annotated[List[str], typer.Argument(metavar='REFS', help=TicketCommand.REFS_HELP)], workflow: Annotated[Optional[str], typer.Option('--workflow', help=TicketCommand.WORKFLOW_HELP)]=None) -> None`
  - `def approve_tickets(self, ctx: typer.Context, refs: Annotated[List[str], typer.Argument(metavar='REFS', help=TicketCommand.REFS_HELP)]) -> None`
  - `def run_ticket(self, ctx: typer.Context, refs: Annotated[List[str], typer.Argument(metavar='REFS', help=TicketCommand.REFS_HELP)], force: Annotated[bool, typer.Option('--force', help=TicketCommand.FORCE_HELP)]=False, no_pilots: Annotated[bool, typer.Option('--no-pilots', help=TicketCommand.NO_PILOTS_HELP)]=False) -> None`
  - `def fixup_ticket(self, ctx: typer.Context, ticket_id: Annotated[str, typer.Argument(metavar='ID', help=TicketCommand.ID_HELP)], paths: Annotated[List[str], typer.Argument(metavar='PATHS', help=TicketCommand.PATHS_HELP)], subject: Annotated[str, typer.Option('--subject', help=TicketCommand.SUBJECT_HELP)], dry_run: Annotated[bool, typer.Option('--dry-run', help=TicketCommand.DRY_RUN_HELP)]=False) -> None`
  - `def diff_ticket(self, ctx: typer.Context, ticket_id: Annotated[str, typer.Argument(metavar='ID', help=TicketCommand.ID_HELP)]) -> None`
  - `def review_ticket(self, ctx: typer.Context, ticket_id: Annotated[str, typer.Argument(metavar='ID', help=TicketCommand.ID_HELP)], start: Annotated[bool, typer.Option('--start', help=TicketCommand.START_HELP)]=False, end: Annotated[bool, typer.Option('--end', help=TicketCommand.END_HELP)]=False) -> None`
  - `def status_tickets(self, ctx: typer.Context, refs: Annotated[Optional[List[str]], typer.Argument(metavar='REFS', help=TicketCommand.TICKET_REFS_HELP)]=None, watch: Annotated[bool, typer.Option('--watch', help=TicketCommand.WATCH_HELP)]=False, stopped: Annotated[bool, typer.Option('--stopped', help=TicketCommand.STOPPED_HELP)]=False, run: Annotated[Optional[str], typer.Option('--run', help=TicketCommand.RUN_OPTION_HELP)]=None, reason: Annotated[Optional[str], typer.Option('--reason', help=TicketCommand.REASON_HELP)]=None) -> None`
  - `def setup_clone(self, ctx: typer.Context) -> None`
- `hscaffold.module.ticket.finish.exception`: re-exports `SETicketFinishBranchRefused`, `SETicketFinishCheckFailed`, `SETicketFinishConflict`, `SETicketFinishError`, `SETicketFinishNoChange`, `SETicketFinishPullRequestFailed`, `SETicketFinishPushFailed`, `SETicketFinishRegenerationFailed`
- `hscaffold.module.ticket.finish.exception.ticket_finish_errors`: class `SETicketFinishError(SETicketError)`; class `SETicketFinishBranchRefused(SETicketFinishError)`; class `SETicketFinishCheckFailed(SETicketFinishError)`; class `SETicketFinishConflict(SETicketFinishError)`; class `SETicketFinishNoChange(SETicketFinishError)`; class `SETicketFinishPullRequestFailed(SETicketFinishError)`; class `SETicketFinishPushFailed(SETicketFinishError)`; class `SETicketFinishRegenerationFailed(SETicketFinishError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.module.ticket.finish.finish`: class `TicketFinish(AsyncRunnable)`
  - `BRANCH: ClassVar[str]`
  - `MESSAGE: ClassVar[str]`
  - `TICKET_FILE: ClassVar[str]`
  - `COMMIT_EVENT: ClassVar[str]`
  - `PULL_REQUEST_EVENT: ClassVar[str]`
  - `NO_PULL_REQUEST_EVENT: ClassVar[str]`
  - `FOREIGN_LINE: ClassVar[str]`
  - `COMMIT_LINE: ClassVar[str]`
  - `PULL_REQUEST_LINE: ClassVar[str]`
  - `NO_PULL_REQUEST_LINE: ClassVar[str]`
  - `FINISH_LOCK: ClassVar[str]`
  - `LOCK_TIMEOUT_S: ClassVar[float]`
  - `def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole]=None, host: Optional[GitHostAdapter]=None, mergeable: Optional[MergeableFileSet]=None, git: Optional[GitProcess]=None, packs: Optional[PackSet]=None, logger: Optional[Logger]=None) -> None`
  - `def title(self) -> str`
  - `def message(self) -> str`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`
- `hscaffold.module.ticket.finish.fixup.checkout.checkout`: class `FixupCheckout`
  - `BRANCH: ClassVar[str]`
  - `REMOTE: ClassVar[str]`
  - `def __init__(self, root: Path, ticket_id: str, development_branch: str, host: GitHostAdapter, git: Optional[GitProcess]=None, logger: Optional[Logger]=None) -> None`
  - `def branch(self) -> str`
  - `async def locate(self) -> Path`
  - `async def verify(self, checkout: Path) -> Optional[PullRequest]`
  - `async def unmoved(self, checkout: Path) -> None`
- `hscaffold.module.ticket.finish.fixup.commit.commit`: class `FixupCommit`
  - `MESSAGE: ClassVar[str]`
  - `MERGE_MESSAGE: ClassVar[str]`
  - `FOLDER_SUFFIX: ClassVar[str]`
  - `REMOTE: ClassVar[str]`
  - `ENVIRONMENT: ClassVar[Dict[str, str]]`
  - `def __init__(self, root: Path, checkout: Path, ticket_id: str, branch: str, development_branch: str, mergeable: MergeableFileSet, git: Optional[GitProcess]=None, logger: Optional[Logger]=None) -> None`
  - `def message(self, subject: str) -> str`
  - `def folder(self) -> Path`
  - `async def changed(self, paths: Sequence[str]) -> List[str]`
  - `async def kept(self, subject: str) -> Optional[str]`
  - `async def pushed(self, subject: str) -> Optional[str]`
  - `async def conflicts(self) -> bool`
  - `async def merge_development(self) -> str`
  - `async def commit(self, paths: Sequence[str], subject: str) -> str`
  - `async def remove(self) -> None`
- `hscaffold.module.ticket.finish.fixup.exception`: re-exports `SETicketFixupCheckFailed`, `SETicketFixupConflict`, `SETicketFixupError`, `SETicketFixupNotFinished`, `SETicketFixupPathHeld`, `SETicketFixupPathUnchanged`, `SETicketFixupRefused`, `SETicketFixupRemoteMoved`, `SETicketFixupSubjectEmpty`
- `hscaffold.module.ticket.finish.fixup.exception.ticket_fixup_errors`: class `SETicketFixupError(SETicketFinishError)`; class `SETicketFixupCheckFailed(SETicketFixupError)`; class `SETicketFixupConflict(SETicketFixupError)`; class `SETicketFixupNotFinished(SETicketFixupError)`; class `SETicketFixupPathHeld(SETicketFixupError)`; class `SETicketFixupPathUnchanged(SETicketFixupError)`; class `SETicketFixupRefused(SETicketFixupError)`; class `SETicketFixupRemoteMoved(SETicketFixupError)`; class `SETicketFixupSubjectEmpty(SETicketFixupError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.module.ticket.finish.fixup.factory.factory`: class `TicketFixupFactory(RunnableFactory[TicketFixup])`
  - `def __init__(self, root: Path, ticket_id: str, subject: str, paths: Sequence[str], dry_run: bool=False, console: Optional[TerminalConsole]=None, host: Optional[GitHostAdapter]=None, logger: Optional[Logger]=None) -> None`
  - `def create(self) -> TicketFixup`
- `hscaffold.module.ticket.finish.fixup.fixup`: class `TicketFixup(AsyncRunnable)`
  - `EVENT: ClassVar[str]`
  - `PUSHED_LINE: ClassVar[str]`
  - `PULL_REQUEST_LINE: ClassVar[str]`
  - `NOTHING_LINE: ClassVar[str]`
  - `DRY_RUN_LINE: ClassVar[str]`
  - `def __init__(self, root: Path, ticket_id: str, subject: str, paths: Sequence[str], dry_run: bool=False, console: Optional[TerminalConsole]=None, host: Optional[GitHostAdapter]=None, mergeable: Optional[MergeableFileSet]=None, packs: Optional[PackSet]=None, git: Optional[GitProcess]=None, logger: Optional[Logger]=None) -> None`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`
- `hscaffold.module.ticket.push.diff.diff`: class `TicketDiff`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole]=None, git: Optional[GitProcess]=None, logger: Optional[Logger]=None) -> None`
  - `async def text(self, ticket_id: str) -> str`
  - `async def show(self, ticket_id: str) -> ExitCode`

## 📥 Importers of the public names of the ticket's areas

A task that renames, moves, removes or changes the signature of one of these names lists it in `changes`, and every file below it has an owner task: `check_plan.py` refuses the plan otherwise (TKT-3, TKT-4).

- `hscaffold.model.module.board.watch.catalog.catalog.BoardWatchCatalog` (`src/hscaffold/model/module/board/watch/catalog/catalog.py`): `src/hscaffold/module/board/watch/bound/bound.py`, `src/hscaffold/module/board/watch/catalog/catalog.py`, `src/hscaffold/module/board/watch/judge/judge.py`, `src/hscaffold/module/board/watch/record/record.py`, `src/hscaffold/module/board/watch/sort/sort.py`, `src/hscaffold/module/board/watch/watch.py`, `tests/model/module/board/watch/catalog/test_catalog.py`, `tests/module/board/watch/catalog/test_catalog.py`, `tests/module/board/watch/watch/helpers.py`
- `hscaffold.model.module.board.watch.catalog.enums.WatchReason` (`src/hscaffold/model/module/board/watch/catalog/enums.py`): `src/hscaffold/model/module/board/watch/catalog/catalog.py`, `src/hscaffold/module/board/watch/bound/bound.py`, `src/hscaffold/module/board/watch/judge/judge.py`, `src/hscaffold/module/board/watch/record/record.py`, `src/hscaffold/module/board/watch/watch.py`, `tests/model/module/board/watch/catalog/test_catalog.py`, `tests/model/module/board/watch/catalog/test_enums.py`, `tests/module/board/watch/bound/test_bound.py`, `tests/module/board/watch/catalog/test_catalog.py`, `tests/module/board/watch/watch/helpers.py` and 2 more
- `hscaffold.model.module.board.watch.catalog.exception.board_watch_catalog_exceptions.SEBoardWatchCatalogInvalidOwnMarker` (`src/hscaffold/model/module/board/watch/catalog/exception/board_watch_catalog_exceptions.py`): `src/hscaffold/model/module/board/watch/catalog/catalog.py`, `src/hscaffold/model/module/board/watch/catalog/exception/__init__.py`, `tests/model/module/board/watch/catalog/test_catalog.py`
- `hscaffold.model.module.board.watch.catalog.exception.board_watch_catalog_exceptions.SEBoardWatchCatalogInvalidProtectedNames` (`src/hscaffold/model/module/board/watch/catalog/exception/board_watch_catalog_exceptions.py`): `src/hscaffold/model/module/board/watch/catalog/catalog.py`, `src/hscaffold/model/module/board/watch/catalog/exception/__init__.py`, `tests/model/module/board/watch/catalog/test_catalog.py`
- `hscaffold.model.module.board.watch.catalog.exception.board_watch_catalog_exceptions.SEBoardWatchCatalogInvalidProtectedPaths` (`src/hscaffold/model/module/board/watch/catalog/exception/board_watch_catalog_exceptions.py`): `src/hscaffold/model/module/board/watch/catalog/catalog.py`, `src/hscaffold/model/module/board/watch/catalog/exception/__init__.py`, `tests/model/module/board/watch/catalog/test_catalog.py`
- `hscaffold.model.module.board.watch.catalog.exception.board_watch_catalog_exceptions.SEBoardWatchCatalogInvalidReasons` (`src/hscaffold/model/module/board/watch/catalog/exception/board_watch_catalog_exceptions.py`): `src/hscaffold/model/module/board/watch/catalog/catalog.py`, `src/hscaffold/model/module/board/watch/catalog/exception/__init__.py`, `tests/model/module/board/watch/catalog/test_catalog.py`
- `hscaffold.model.module.board.watch.catalog.exception.board_watch_catalog_exceptions.SEBoardWatchCatalogInvalidReservedWords` (`src/hscaffold/model/module/board/watch/catalog/exception/board_watch_catalog_exceptions.py`): `src/hscaffold/model/module/board/watch/catalog/catalog.py`, `src/hscaffold/model/module/board/watch/catalog/exception/__init__.py`, `tests/model/module/board/watch/catalog/test_catalog.py`
- `hscaffold.model.module.board.watch.catalog.exception.board_watch_catalog_exceptions.SEBoardWatchCatalogMissingReason` (`src/hscaffold/model/module/board/watch/catalog/exception/board_watch_catalog_exceptions.py`): `src/hscaffold/model/module/board/watch/catalog/catalog.py`, `src/hscaffold/model/module/board/watch/catalog/exception/__init__.py`, `tests/model/module/board/watch/catalog/test_catalog.py`
- `hscaffold.model.module.board.watch.catalog.exception.board_watch_catalog_exceptions.SEInvalidBoardWatchCatalogException` (`src/hscaffold/model/module/board/watch/catalog/exception/board_watch_catalog_exceptions.py`): `src/hscaffold/model/module/board/watch/catalog/catalog.py`, `src/hscaffold/model/module/board/watch/catalog/exception/__init__.py`, `tests/model/module/board/watch/catalog/test_catalog.py`
- `hscaffold.model.module.board.watch.classification.classification.CommentClassification` (`src/hscaffold/model/module/board/watch/classification/classification.py`): `src/hscaffold/module/board/watch/classifier/classifier.py`, `tests/model/module/board/watch/classification/test_classification.py`, `tests/module/board/watch/classifier/stand_in_classifier.py`, `tests/module/board/watch/classifier/test_classifier.py`, `tests/module/board/watch/watch/fake/classifier.py`, `tests/module/board/watch/watch/test_fix.py`, `tests/module/board/watch/watch/test_sorting.py`, `tests/module/mcp/tool/watch/counting_classifier.py`
- `hscaffold.model.module.board.watch.classification.enums.ClassifierReason` (`src/hscaffold/model/module/board/watch/classification/enums.py`): `src/hscaffold/model/module/board/watch/classification/classification.py`, `tests/model/module/board/watch/classification/test_classification.py`, `tests/model/module/board/watch/classification/test_enums.py`, `tests/module/board/watch/classifier/test_classifier.py`, `tests/module/board/watch/watch/fake/classifier.py`, `tests/module/board/watch/watch/test_fix.py`, `tests/module/board/watch/watch/test_sorting.py`, `tests/module/mcp/tool/watch/counting_classifier.py`
- `hscaffold.model.module.board.watch.classification.enums.ClassifierVerdict` (`src/hscaffold/model/module/board/watch/classification/enums.py`): `src/hscaffold/model/module/board/watch/classification/classification.py`, `src/hscaffold/module/board/watch/judge/judge.py`, `tests/model/module/board/watch/classification/test_classification.py`, `tests/model/module/board/watch/classification/test_enums.py`, `tests/module/board/watch/classifier/test_classifier.py`, `tests/module/board/watch/watch/fake/classifier.py`, `tests/module/board/watch/watch/test_fix.py`, `tests/module/board/watch/watch/test_sorting.py`, `tests/module/mcp/tool/watch/counting_classifier.py`
- `hscaffold.model.module.board.watch.classification.exception.comment_classification_exceptions.SECommentClassificationInvalidReason` (`src/hscaffold/model/module/board/watch/classification/exception/comment_classification_exceptions.py`): `src/hscaffold/model/module/board/watch/classification/classification.py`, `src/hscaffold/model/module/board/watch/classification/exception/__init__.py`, `tests/model/module/board/watch/classification/test_classification.py`
- `hscaffold.model.module.board.watch.classification.exception.comment_classification_exceptions.SECommentClassificationInvalidVerdict` (`src/hscaffold/model/module/board/watch/classification/exception/comment_classification_exceptions.py`): `src/hscaffold/model/module/board/watch/classification/classification.py`, `src/hscaffold/model/module/board/watch/classification/exception/__init__.py`, `tests/model/module/board/watch/classification/test_classification.py`
- `hscaffold.model.module.board.watch.classification.exception.comment_classification_exceptions.SECommentClassificationReasonMismatch` (`src/hscaffold/model/module/board/watch/classification/exception/comment_classification_exceptions.py`): `src/hscaffold/model/module/board/watch/classification/classification.py`, `src/hscaffold/model/module/board/watch/classification/exception/__init__.py`, `tests/model/module/board/watch/classification/test_classification.py`
- `hscaffold.model.module.board.watch.classification.exception.comment_classification_exceptions.SEInvalidCommentClassificationException` (`src/hscaffold/model/module/board/watch/classification/exception/comment_classification_exceptions.py`): `src/hscaffold/model/module/board/watch/classification/exception/__init__.py`, `tests/model/module/board/watch/classification/test_classification.py`
- `hscaffold.model.module.board.watch.comment.comment.WatchedComment` (`src/hscaffold/model/module/board/watch/comment/comment.py`): `src/hscaffold/model/module/board/watch/watch.py`, `src/hscaffold/module/board/watch/judge/judge.py`, `src/hscaffold/module/board/watch/notice/notice.py`, `src/hscaffold/module/board/watch/record/record.py`, `src/hscaffold/module/board/watch/watch.py`, `tests/model/module/board/watch/comment/test_comment.py`, `tests/model/module/board/watch/test_watch.py`, `tests/module/board/watch/notice/test_notice.py`, `tests/module/board/watch/status/test_status.py`, `tests/module/board/watch/store/test_store.py` and 2 more
- `hscaffold.model.module.board.watch.comment.exception.watched_comment_exceptions.SEInvalidWatchedCommentException` (`src/hscaffold/model/module/board/watch/comment/exception/watched_comment_exceptions.py`): `src/hscaffold/model/module/board/watch/comment/exception/__init__.py`, `tests/model/module/board/watch/comment/test_comment.py`
- `hscaffold.model.module.board.watch.comment.exception.watched_comment_exceptions.SEWatchedCommentInvalidAllowed` (`src/hscaffold/model/module/board/watch/comment/exception/watched_comment_exceptions.py`): `src/hscaffold/model/module/board/watch/comment/comment.py`, `src/hscaffold/model/module/board/watch/comment/exception/__init__.py`, `tests/model/module/board/watch/comment/test_comment.py`
- `hscaffold.model.module.board.watch.comment.exception.watched_comment_exceptions.SEWatchedCommentInvalidAuthor` (`src/hscaffold/model/module/board/watch/comment/exception/watched_comment_exceptions.py`): `src/hscaffold/model/module/board/watch/comment/comment.py`, `src/hscaffold/model/module/board/watch/comment/exception/__init__.py`, `tests/model/module/board/watch/comment/test_comment.py`
- `hscaffold.model.module.board.watch.comment.exception.watched_comment_exceptions.SEWatchedCommentInvalidBodySha` (`src/hscaffold/model/module/board/watch/comment/exception/watched_comment_exceptions.py`): `src/hscaffold/model/module/board/watch/comment/comment.py`, `src/hscaffold/model/module/board/watch/comment/exception/__init__.py`, `tests/model/module/board/watch/comment/test_comment.py`
- `hscaffold.model.module.board.watch.comment.exception.watched_comment_exceptions.SEWatchedCommentInvalidFixSha` (`src/hscaffold/model/module/board/watch/comment/exception/watched_comment_exceptions.py`): `src/hscaffold/model/module/board/watch/comment/comment.py`, `src/hscaffold/model/module/board/watch/comment/exception/__init__.py`, `tests/model/module/board/watch/comment/test_comment.py`
- `hscaffold.model.module.board.watch.comment.exception.watched_comment_exceptions.SEWatchedCommentInvalidId` (`src/hscaffold/model/module/board/watch/comment/exception/watched_comment_exceptions.py`): `src/hscaffold/model/module/board/watch/comment/comment.py`, `src/hscaffold/model/module/board/watch/comment/exception/__init__.py`, `tests/model/module/board/watch/comment/test_comment.py`
- `hscaffold.model.module.board.watch.comment.exception.watched_comment_exceptions.SEWatchedCommentInvalidLine` (`src/hscaffold/model/module/board/watch/comment/exception/watched_comment_exceptions.py`): `src/hscaffold/model/module/board/watch/comment/comment.py`, `src/hscaffold/model/module/board/watch/comment/exception/__init__.py`, `tests/model/module/board/watch/comment/test_comment.py`
- `hscaffold.model.module.board.watch.comment.exception.watched_comment_exceptions.SEWatchedCommentInvalidOutcome` (`src/hscaffold/model/module/board/watch/comment/exception/watched_comment_exceptions.py`): `src/hscaffold/model/module/board/watch/comment/comment.py`, `src/hscaffold/model/module/board/watch/comment/exception/__init__.py`, `tests/model/module/board/watch/comment/test_comment.py`
- `hscaffold.model.module.board.watch.comment.exception.watched_comment_exceptions.SEWatchedCommentInvalidPath` (`src/hscaffold/model/module/board/watch/comment/exception/watched_comment_exceptions.py`): `src/hscaffold/model/module/board/watch/comment/comment.py`, `src/hscaffold/model/module/board/watch/comment/exception/__init__.py`, `tests/model/module/board/watch/comment/test_comment.py`
- `hscaffold.model.module.board.watch.comment.exception.watched_comment_exceptions.SEWatchedCommentInvalidReason` (`src/hscaffold/model/module/board/watch/comment/exception/watched_comment_exceptions.py`): `src/hscaffold/model/module/board/watch/comment/comment.py`, `src/hscaffold/model/module/board/watch/comment/exception/__init__.py`, `tests/model/module/board/watch/comment/test_comment.py`
- `hscaffold.model.module.board.watch.comment.exception.watched_comment_exceptions.SEWatchedCommentInvalidVerdict` (`src/hscaffold/model/module/board/watch/comment/exception/watched_comment_exceptions.py`): `src/hscaffold/model/module/board/watch/comment/comment.py`, `src/hscaffold/model/module/board/watch/comment/exception/__init__.py`, `tests/model/module/board/watch/comment/test_comment.py`
- `hscaffold.model.module.board.watch.comment.exception.watched_comment_exceptions.SEWatchedCommentLineWithoutPath` (`src/hscaffold/model/module/board/watch/comment/exception/watched_comment_exceptions.py`): `src/hscaffold/model/module/board/watch/comment/comment.py`, `src/hscaffold/model/module/board/watch/comment/exception/__init__.py`, `tests/model/module/board/watch/comment/test_comment.py`
- `hscaffold.model.module.board.watch.comment.exception.watched_comment_exceptions.SEWatchedCommentVerdictMissing` (`src/hscaffold/model/module/board/watch/comment/exception/watched_comment_exceptions.py`): `src/hscaffold/model/module/board/watch/comment/comment.py`, `src/hscaffold/model/module/board/watch/comment/exception/__init__.py`, `tests/model/module/board/watch/comment/test_comment.py`
- `hscaffold.model.module.board.watch.enums.CommentOutcome` (`src/hscaffold/model/module/board/watch/enums.py`): `src/hscaffold/model/module/board/watch/comment/comment.py`, `src/hscaffold/module/board/watch/judge/judge.py`, `src/hscaffold/module/board/watch/record/record.py`, `src/hscaffold/module/board/watch/table/table.py`, `src/hscaffold/module/board/watch/watch.py`, `tests/model/module/board/watch/comment/test_comment.py`, `tests/model/module/board/watch/test_enums.py`, `tests/module/board/watch/status/test_status.py`, `tests/module/board/watch/store/test_store.py`, `tests/module/board/watch/table/test_table.py` and 3 more
- `hscaffold.model.module.board.watch.enums.CommentVerdict` (`src/hscaffold/model/module/board/watch/enums.py`): `src/hscaffold/model/module/board/watch/comment/comment.py`, `src/hscaffold/module/board/watch/judge/judge.py`, `src/hscaffold/module/board/watch/record/record.py`, `src/hscaffold/module/board/watch/watch.py`, `tests/model/module/board/watch/comment/test_comment.py`, `tests/model/module/board/watch/test_enums.py`, `tests/module/board/watch/status/test_status.py`, `tests/module/board/watch/store/test_store.py`, `tests/module/board/watch/table/test_table.py`, `tests/module/board/watch/watch/test_fix.py` and 1 more
- `hscaffold.model.module.board.watch.enums.MergeStatus` (`src/hscaffold/model/module/board/watch/enums.py`): `src/hscaffold/model/module/board/watch/watch.py`, `src/hscaffold/module/board/watch/status/status.py`, `tests/model/module/board/watch/test_enums.py`, `tests/model/module/board/watch/test_watch.py`, `tests/module/board/watch/classifier/test_classifier.py`, `tests/module/board/watch/status/test_status.py`, `tests/module/board/watch/store/test_store.py`, `tests/module/board/watch/table/test_table.py`, `tests/module/board/watch/watch/test_status.py`, `tests/module/mcp/tool/watch/test_watch.py`
- `hscaffold.model.module.board.watch.enums.RoundGate` (`src/hscaffold/model/module/board/watch/enums.py`): `src/hscaffold/model/module/board/watch/round/round.py`, `src/hscaffold/module/board/watch/fix/wait/wait.py`, `src/hscaffold/module/board/watch/table/table.py`, `tests/model/module/board/watch/round/test_round.py`, `tests/model/module/board/watch/test_enums.py`, `tests/model/module/board/watch/test_watch.py`, `tests/module/board/watch/fix/wait/test_wait.py`, `tests/module/board/watch/status/test_status.py`, `tests/module/board/watch/store/test_store.py`, `tests/module/board/watch/table/test_table.py` and 1 more
- `hscaffold.model.module.board.watch.exception.pull_request_watch_exceptions.SEInvalidPullRequestWatchException` (`src/hscaffold/model/module/board/watch/exception/pull_request_watch_exceptions.py`): `src/hscaffold/model/module/board/watch/exception/__init__.py`, `tests/model/module/board/watch/test_watch.py`
- `hscaffold.model.module.board.watch.exception.pull_request_watch_exceptions.SEPullRequestWatchDuplicateComment` (`src/hscaffold/model/module/board/watch/exception/pull_request_watch_exceptions.py`): `src/hscaffold/model/module/board/watch/exception/__init__.py`, `src/hscaffold/model/module/board/watch/watch.py`, `tests/model/module/board/watch/test_watch.py`
- `hscaffold.model.module.board.watch.exception.pull_request_watch_exceptions.SEPullRequestWatchInvalidAutomerge` (`src/hscaffold/model/module/board/watch/exception/pull_request_watch_exceptions.py`): `src/hscaffold/model/module/board/watch/exception/__init__.py`, `src/hscaffold/model/module/board/watch/watch.py`, `tests/model/module/board/watch/test_watch.py`
- `hscaffold.model.module.board.watch.exception.pull_request_watch_exceptions.SEPullRequestWatchInvalidBase` (`src/hscaffold/model/module/board/watch/exception/pull_request_watch_exceptions.py`): `src/hscaffold/model/module/board/watch/exception/__init__.py`, `src/hscaffold/model/module/board/watch/watch.py`, `tests/model/module/board/watch/test_watch.py`
- `hscaffold.model.module.board.watch.exception.pull_request_watch_exceptions.SEPullRequestWatchInvalidChecks` (`src/hscaffold/model/module/board/watch/exception/pull_request_watch_exceptions.py`): `src/hscaffold/model/module/board/watch/exception/__init__.py`, `src/hscaffold/model/module/board/watch/watch.py`, `tests/model/module/board/watch/test_watch.py`
- `hscaffold.model.module.board.watch.exception.pull_request_watch_exceptions.SEPullRequestWatchInvalidComments` (`src/hscaffold/model/module/board/watch/exception/pull_request_watch_exceptions.py`): `src/hscaffold/model/module/board/watch/exception/__init__.py`, `src/hscaffold/model/module/board/watch/watch.py`, `tests/model/module/board/watch/test_watch.py`
- `hscaffold.model.module.board.watch.exception.pull_request_watch_exceptions.SEPullRequestWatchInvalidDraft` (`src/hscaffold/model/module/board/watch/exception/pull_request_watch_exceptions.py`): `src/hscaffold/model/module/board/watch/exception/__init__.py`, `src/hscaffold/model/module/board/watch/watch.py`, `tests/model/module/board/watch/test_watch.py`
- `hscaffold.model.module.board.watch.exception.pull_request_watch_exceptions.SEPullRequestWatchInvalidFailedChecks` (`src/hscaffold/model/module/board/watch/exception/pull_request_watch_exceptions.py`): `src/hscaffold/model/module/board/watch/exception/__init__.py`, `src/hscaffold/model/module/board/watch/watch.py`, `tests/model/module/board/watch/test_watch.py`
- `hscaffold.model.module.board.watch.exception.pull_request_watch_exceptions.SEPullRequestWatchInvalidHead` (`src/hscaffold/model/module/board/watch/exception/pull_request_watch_exceptions.py`): `src/hscaffold/model/module/board/watch/exception/__init__.py`, `src/hscaffold/model/module/board/watch/watch.py`, `tests/model/module/board/watch/test_watch.py`
- `hscaffold.model.module.board.watch.exception.pull_request_watch_exceptions.SEPullRequestWatchInvalidHeadSha` (`src/hscaffold/model/module/board/watch/exception/pull_request_watch_exceptions.py`): `src/hscaffold/model/module/board/watch/exception/__init__.py`, `src/hscaffold/model/module/board/watch/watch.py`, `tests/model/module/board/watch/test_watch.py`
- `hscaffold.model.module.board.watch.exception.pull_request_watch_exceptions.SEPullRequestWatchInvalidMerge` (`src/hscaffold/model/module/board/watch/exception/pull_request_watch_exceptions.py`): `src/hscaffold/model/module/board/watch/exception/__init__.py`, `src/hscaffold/model/module/board/watch/watch.py`, `tests/model/module/board/watch/test_watch.py`
- `hscaffold.model.module.board.watch.exception.pull_request_watch_exceptions.SEPullRequestWatchInvalidNumber` (`src/hscaffold/model/module/board/watch/exception/pull_request_watch_exceptions.py`): `src/hscaffold/model/module/board/watch/exception/__init__.py`, `src/hscaffold/model/module/board/watch/watch.py`, `tests/model/module/board/watch/test_watch.py`
- `hscaffold.model.module.board.watch.exception.pull_request_watch_exceptions.SEPullRequestWatchInvalidReadAt` (`src/hscaffold/model/module/board/watch/exception/pull_request_watch_exceptions.py`): `src/hscaffold/model/module/board/watch/exception/__init__.py`, `src/hscaffold/model/module/board/watch/watch.py`, `tests/model/module/board/watch/test_watch.py`
- `hscaffold.model.module.board.watch.exception.pull_request_watch_exceptions.SEPullRequestWatchInvalidReview` (`src/hscaffold/model/module/board/watch/exception/pull_request_watch_exceptions.py`): `src/hscaffold/model/module/board/watch/exception/__init__.py`, `src/hscaffold/model/module/board/watch/watch.py`, `tests/model/module/board/watch/test_watch.py`
- `hscaffold.model.module.board.watch.exception.pull_request_watch_exceptions.SEPullRequestWatchInvalidRound` (`src/hscaffold/model/module/board/watch/exception/pull_request_watch_exceptions.py`): `src/hscaffold/model/module/board/watch/exception/__init__.py`, `src/hscaffold/model/module/board/watch/watch.py`, `tests/model/module/board/watch/test_watch.py`
- `hscaffold.model.module.board.watch.exception.pull_request_watch_exceptions.SEPullRequestWatchInvalidTicket` (`src/hscaffold/model/module/board/watch/exception/pull_request_watch_exceptions.py`): `src/hscaffold/model/module/board/watch/exception/__init__.py`, `src/hscaffold/model/module/board/watch/watch.py`, `tests/model/module/board/watch/test_watch.py`
- `hscaffold.model.module.board.watch.exception.pull_request_watch_exceptions.SEPullRequestWatchInvalidTitle` (`src/hscaffold/model/module/board/watch/exception/pull_request_watch_exceptions.py`): `src/hscaffold/model/module/board/watch/exception/__init__.py`, `src/hscaffold/model/module/board/watch/watch.py`, `tests/model/module/board/watch/test_watch.py`
- `hscaffold.model.module.board.watch.exception.pull_request_watch_exceptions.SEPullRequestWatchInvalidUrl` (`src/hscaffold/model/module/board/watch/exception/pull_request_watch_exceptions.py`): `src/hscaffold/model/module/board/watch/exception/__init__.py`, `src/hscaffold/model/module/board/watch/watch.py`, `tests/model/module/board/watch/test_watch.py`
- `hscaffold.model.module.board.watch.exception.pull_request_watch_exceptions.SEPullRequestWatchRoundUnknownComment` (`src/hscaffold/model/module/board/watch/exception/pull_request_watch_exceptions.py`): `src/hscaffold/model/module/board/watch/exception/__init__.py`, `src/hscaffold/model/module/board/watch/watch.py`, `tests/model/module/board/watch/test_watch.py`
- `hscaffold.model.module.board.watch.round.exception.fix_round_exceptions.SEFixRoundInvalidComments` (`src/hscaffold/model/module/board/watch/round/exception/fix_round_exceptions.py`): `src/hscaffold/model/module/board/watch/round/exception/__init__.py`, `src/hscaffold/model/module/board/watch/round/round.py`, `tests/model/module/board/watch/round/test_round.py`
- `hscaffold.model.module.board.watch.round.exception.fix_round_exceptions.SEFixRoundInvalidGate` (`src/hscaffold/model/module/board/watch/round/exception/fix_round_exceptions.py`): `src/hscaffold/model/module/board/watch/round/exception/__init__.py`, `src/hscaffold/model/module/board/watch/round/round.py`, `tests/model/module/board/watch/round/test_round.py`
- `hscaffold.model.module.board.watch.round.exception.fix_round_exceptions.SEFixRoundInvalidId` (`src/hscaffold/model/module/board/watch/round/exception/fix_round_exceptions.py`): `src/hscaffold/model/module/board/watch/round/exception/__init__.py`, `src/hscaffold/model/module/board/watch/round/round.py`, `tests/model/module/board/watch/round/test_round.py`
- `hscaffold.model.module.board.watch.round.exception.fix_round_exceptions.SEFixRoundInvalidQaRun` (`src/hscaffold/model/module/board/watch/round/exception/fix_round_exceptions.py`): `src/hscaffold/model/module/board/watch/round/exception/__init__.py`, `src/hscaffold/model/module/board/watch/round/round.py`, `tests/model/module/board/watch/round/test_round.py`
- `hscaffold.model.module.board.watch.round.exception.fix_round_exceptions.SEFixRoundInvalidReason` (`src/hscaffold/model/module/board/watch/round/exception/fix_round_exceptions.py`): `src/hscaffold/model/module/board/watch/round/exception/__init__.py`, `src/hscaffold/model/module/board/watch/round/round.py`, `tests/model/module/board/watch/round/test_round.py`
- `hscaffold.model.module.board.watch.round.exception.fix_round_exceptions.SEInvalidFixRoundException` (`src/hscaffold/model/module/board/watch/round/exception/fix_round_exceptions.py`): `src/hscaffold/model/module/board/watch/round/exception/__init__.py`, `tests/model/module/board/watch/round/test_round.py`
- `hscaffold.model.module.board.watch.round.round.FixRound` (`src/hscaffold/model/module/board/watch/round/round.py`): `src/hscaffold/model/module/board/watch/watch.py`, `src/hscaffold/module/board/watch/fix/fix.py`, `src/hscaffold/module/board/watch/fix/wait/wait.py`, `tests/model/module/board/watch/round/test_round.py`, `tests/model/module/board/watch/test_watch.py`, `tests/module/board/watch/fix/wait/test_wait.py`, `tests/module/board/watch/status/test_status.py`, `tests/module/board/watch/store/test_store.py`, `tests/module/board/watch/table/test_table.py`, `tests/module/board/watch/watch/helpers.py`
- `hscaffold.model.module.board.watch.table.exception.watch_table_exceptions.SEInvalidWatchTableException` (`src/hscaffold/model/module/board/watch/table/exception/watch_table_exceptions.py`): `src/hscaffold/model/module/board/watch/table/exception/__init__.py`, `tests/model/module/board/watch/table/test_table.py`
- `hscaffold.model.module.board.watch.table.exception.watch_table_exceptions.SEWatchTableInvalidClosed` (`src/hscaffold/model/module/board/watch/table/exception/watch_table_exceptions.py`): `src/hscaffold/model/module/board/watch/table/exception/__init__.py`, `src/hscaffold/model/module/board/watch/table/table.py`, `tests/model/module/board/watch/table/test_table.py`
- `hscaffold.model.module.board.watch.table.exception.watch_table_exceptions.SEWatchTableInvalidHeld` (`src/hscaffold/model/module/board/watch/table/exception/watch_table_exceptions.py`): `src/hscaffold/model/module/board/watch/table/exception/__init__.py`, `src/hscaffold/model/module/board/watch/table/table.py`, `tests/model/module/board/watch/table/test_table.py`
- `hscaffold.model.module.board.watch.table.exception.watch_table_exceptions.SEWatchTableInvalidReachable` (`src/hscaffold/model/module/board/watch/table/exception/watch_table_exceptions.py`): `src/hscaffold/model/module/board/watch/table/exception/__init__.py`, `src/hscaffold/model/module/board/watch/table/table.py`, `tests/model/module/board/watch/table/test_table.py`
- `hscaffold.model.module.board.watch.table.exception.watch_table_exceptions.SEWatchTableInvalidSetAside` (`src/hscaffold/model/module/board/watch/table/exception/watch_table_exceptions.py`): `src/hscaffold/model/module/board/watch/table/exception/__init__.py`, `src/hscaffold/model/module/board/watch/table/table.py`, `tests/model/module/board/watch/table/test_table.py`
- `hscaffold.model.module.board.watch.table.exception.watch_table_exceptions.SEWatchTableInvalidWatches` (`src/hscaffold/model/module/board/watch/table/exception/watch_table_exceptions.py`): `src/hscaffold/model/module/board/watch/table/exception/__init__.py`, `src/hscaffold/model/module/board/watch/table/table.py`, `tests/model/module/board/watch/table/test_table.py`
- `hscaffold.model.module.board.watch.table.table.WatchTable` (`src/hscaffold/model/module/board/watch/table/table.py`): `src/hscaffold/module/board/watch/table/table.py`, `src/hscaffold/module/board/watch/watch.py`, `src/hscaffold/module/mcp/tool/watch/watch.py`, `tests/contract/mcp/catalog/contract.py`, `tests/contract/mcp/server/test_untrusted.py`, `tests/model/module/board/watch/table/test_table.py`, `tests/module/board/watch/table/test_table.py`, `tests/module/mcp/tool/watch/spy_board.py`, `tests/module/mcp/tool/watch/test_watch.py`
- `hscaffold.model.module.board.watch.watch.PullRequestWatch` (`src/hscaffold/model/module/board/watch/watch.py`): `src/hscaffold/model/module/board/watch/table/table.py`, `src/hscaffold/module/board/watch/classifier/classifier.py`, `src/hscaffold/module/board/watch/fix/fix.py`, `src/hscaffold/module/board/watch/fix/wait/wait.py`, `src/hscaffold/module/board/watch/judge/judge.py`, `src/hscaffold/module/board/watch/notice/notice.py`, `src/hscaffold/module/board/watch/record/record.py`, `src/hscaffold/module/board/watch/status/status.py`, `src/hscaffold/module/board/watch/store/store.py`, `src/hscaffold/module/board/watch/table/table.py` and 10 more
- `hscaffold.module.ticket.plan.approval.gate.PlanApprovalGate` (`src/hscaffold/module/ticket/plan/approval/gate.py`): `src/hscaffold/module/ticket/group/approval/approval.py`, `src/hscaffold/module/ticket/run/gate/gate.py`, `tests/e2e/parity/plan/test_approval.py`, `tests/e2e/parity/run/test_wave.py`, `tests/module/ticket/approval/plan/test_gate.py`, `tests/module/ticket/plan/approval/test_gate.py`, `tests/module/ticket/run/run/test_push.py`, `tests/module/ticket/run/run/test_resume.py`
- `hscaffold.module.ticket.plan.arrangement.arrangement.PlanArrangement` (`src/hscaffold/module/ticket/plan/arrangement/arrangement.py`): `src/hscaffold/module/ticket/plan/document/document.py`, `src/hscaffold/module/ticket/plan/planning.py`, `src/hscaffold/module/ticket/plan/question/detection/detection.py`, `src/hscaffold/module/ticket/plan/question/review/review.py`, `src/hscaffold/module/ticket/plan/question/task/task.py`, `tests/contract/ai/pack/neutral/test_kind.py`, `tests/e2e/parity/plan/test_graph.py`, `tests/module/ticket/plan/arrangement/test_arrangement.py`, `tests/module/ticket/plan/arrangement/test_interface.py`, `tests/module/ticket/plan/document/test_file.py` and 1 more
- `hscaffold.module.ticket.plan.document.document.TicketPlanFile` (`src/hscaffold/module/ticket/plan/document/document.py`): `src/hscaffold/module/board/activity/approval/approval.py`, `src/hscaffold/module/board/sync/state/state.py`, `src/hscaffold/module/board/view/state/state.py`, `src/hscaffold/module/rule/hook/check/failure/owner/owner.py`, `src/hscaffold/module/rule/hook/guard/ownership/ownership.py`, `src/hscaffold/module/spec/impact/plan/plan.py`, `src/hscaffold/module/spec/impact/project/project.py`, `src/hscaffold/module/ticket/done/check/check.py`, `src/hscaffold/module/ticket/group/approval/approval.py`, `src/hscaffold/module/ticket/group/planning/planning.py` and 74 more
- `hscaffold.module.ticket.plan.fact.fact.PlannerFacts` (`src/hscaffold/module/ticket/plan/fact/fact.py`): `src/hscaffold/module/rule/hook/check/failure/owner/owner.py`, `src/hscaffold/module/ticket/finish/fixup/fixup.py`, `src/hscaffold/module/ticket/plan/planning.py`, `src/hscaffold/module/ticket/start/rule/area/area.py`, `src/hscaffold/module/ticket/start/rule/rule.py`, `tests/e2e/parity/plan/test_approval.py`, `tests/module/ticket/plan/fact/test_facts.py`, `tests/module/ticket/plan/fact/test_holding.py`
- `hscaffold.module.ticket.plan.planning.TicketPlanning` (`src/hscaffold/module/ticket/plan/planning.py`): `src/hscaffold/module/ticket/group/planning/planning.py`, `tests/e2e/parity/plan/conftest.py`, `tests/module/ticket/plan/planning/helpers.py`, `tests/module/ticket/plan/planning/test_assignee.py`, `tests/module/ticket/plan/planning/test_plan.py`, `tests/module/ticket/plan/planning/test_workflow.py`, `tests/module/ticket/plan/question/test_planning.py`
- `hscaffold.module.ticket.plan.question.detection.detection.PlanQuestionDetection` (`src/hscaffold/module/ticket/plan/question/detection/detection.py`): `src/hscaffold/module/ticket/plan/question/review/review.py`, `tests/module/ticket/plan/question/detection/test_catalog.py`, `tests/module/ticket/plan/question/detection/test_detection.py`, `tests/module/ticket/plan/question/detection/test_words.py`, `tests/module/ticket/plan/question/review/helpers.py`
- `hscaffold.module.ticket.plan.question.review.review.PlanQuestionReview` (`src/hscaffold/module/ticket/plan/question/review/review.py`): `src/hscaffold/module/ticket/plan/planning.py`, `tests/module/ticket/plan/question/review/helpers.py`, `tests/module/ticket/plan/question/review/test_answer.py`, `tests/module/ticket/plan/question/review/test_workflow.py`
- `hscaffold.module.ticket.plan.question.task.task.PlanTaskPrompt` (`src/hscaffold/module/ticket/plan/question/task/task.py`): `src/hscaffold/module/ticket/plan/question/review/review.py`, `tests/module/ticket/plan/question/task/test_task.py`
- `hscaffold.module.ticket.plan.question.view.view.PlanQuestionView` (`src/hscaffold/module/ticket/plan/question/view/view.py`): `src/hscaffold/module/ticket/plan/question/review/review.py`, `tests/module/ticket/plan/question/view/test_view.py`
