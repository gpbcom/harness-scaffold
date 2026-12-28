# 🧭 Planner facts: T9.12

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `b9289bf80` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

- None: no other ticket is open or waiting to be merged.

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `packaging/README.md` | free |
| `pyproject.toml` | free |
| `src/hscaffold/README.md` | free |
| `src/hscaffold/command/README.md` | free |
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

The other 17 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (CHANGELOG.md, docs/releases). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

- None: every such folder holds fewer than 4 Python files.

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T6.06

Commits on `origin/develop`: `c1f19a584` T6.06: a Windows input is a terminal only when it is a console, so NUL asks nothing; `e5b72de92` T6.06: Release with its changelog and notes.

- `hscaffold.command.board.board`: class `BoardCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def register(self, app: typer.Typer) -> None`
- `hscaffold.command.board.release`: class `ReleaseCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `VERSION_HELP: ClassVar[str]`
  - `DRY_RUN_HELP: ClassVar[str]`
  - `LOCAL_HELP: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def register(self, app: typer.Typer) -> None`
  - `def release(self, ctx: typer.Context, version: Annotated[Optional[str], typer.Argument(help=ReleaseCommand.VERSION_HELP)]=None, dry_run: Annotated[bool, typer.Option('--dry-run', help=ReleaseCommand.DRY_RUN_HELP)]=False, local: Annotated[bool, typer.Option('--local', help=ReleaseCommand.LOCAL_HELP, hidden=True)]=False) -> None`
- `hscaffold.core.terminal.output.mode.mode`: class `ModeProbe`
  - `NO_COLOR_VARIABLE: ClassVar[str]`
  - `TERM_VARIABLE: ClassVar[str]`
  - `DUMB_TERM: ClassVar[str]`
  - `CI_VARIABLE: ClassVar[str]`
  - `COLUMNS_VARIABLE: ClassVar[str]`
  - `WIDTH_COLS_MIN: ClassVar[int]`
  - `RICH_MARKUP: ClassVar[Literal['rich']]`
  - `WINDOWS_NAME: ClassVar[str]`
  - `WINDOWS_MODULE: ClassVar[str]`
  - `WINDOWS_LIBRARIES: ClassVar[str]`
  - `def __init__(self, environment: Optional[Mapping[str, str]]=None, stdout: Optional[TextIO]=None, stdin: Optional[TextIO]=None, plain: bool=False, non_interactive: bool=False, logger: Optional[Logger]=None) -> None`
  - `def out_stream(self) -> TextIO`
  - `def in_stream(self) -> TextIO`
  - `def encoding(self) -> str`
  - `def is_interactive(self) -> bool`
  - `def is_plain(self) -> bool`
  - `def width(self) -> Optional[int]`
  - `def help_markup(self) -> Optional[Literal['rich']]`
- `hscaffold.model.module.board.release.change.change`: class `ReleaseChange(BaseModel)`
  - `REQUIRED: ClassVar[List[str]]`
  - `number: Optional[int]`
  - `title: str`
  - `branch: Optional[str]`
  - `kind: ChangeKind`
- `hscaffold.model.module.board.release.change.exception`: re-exports `SEInvalidReleaseChangeException`, `SEReleaseChangeInvalidBranch`, `SEReleaseChangeInvalidKind`, `SEReleaseChangeInvalidNumber`, `SEReleaseChangeInvalidTitle`
- `hscaffold.model.module.board.release.change.exception.release_change_exceptions`: class `SEInvalidReleaseChangeException(SEInvalidModelException)`; class `SEReleaseChangeInvalidBranch(SEInvalidReleaseChangeException)`; class `SEReleaseChangeInvalidKind(SEInvalidReleaseChangeException)`; class `SEReleaseChangeInvalidNumber(SEInvalidReleaseChangeException)`; class `SEReleaseChangeInvalidTitle(SEInvalidReleaseChangeException)`
- `hscaffold.model.module.board.release.enums`: class `ChangeKind(StrEnum)`; class `ReleaseOutcome(StrEnum)`; class `ReleaseState(StrEnum)`
- `hscaffold.model.module.board.release.record.exception`: re-exports `SEInvalidReleaseRecordException`, `SEReleaseRecordInvalidBranch`, `SEReleaseRecordInvalidCommit`, `SEReleaseRecordInvalidPath`, `SEReleaseRecordInvalidSuites`, `SEReleaseRecordInvalidTag`, `SEReleaseRecordInvalidVerdict`, `SEReleaseRecordInvalidVersion`
- `hscaffold.model.module.board.release.record.exception.release_record_exceptions`: class `SEInvalidReleaseRecordException(SEInvalidModelException)`; class `SEReleaseRecordInvalidBranch(SEInvalidReleaseRecordException)`; class `SEReleaseRecordInvalidCommit(SEInvalidReleaseRecordException)`; class `SEReleaseRecordInvalidPath(SEInvalidReleaseRecordException)`; class `SEReleaseRecordInvalidSuites(SEInvalidReleaseRecordException)`; class `SEReleaseRecordInvalidTag(SEInvalidReleaseRecordException)`; class `SEReleaseRecordInvalidVerdict(SEInvalidReleaseRecordException)`; class `SEReleaseRecordInvalidVersion(SEInvalidReleaseRecordException)`
- `hscaffold.model.module.board.release.record.record`: class `ReleaseRecord(BaseModel)`
  - `VERSION_PATTERN: ClassVar[str]`
  - `REQUIRED: ClassVar[Dict[str, str]]`
  - `version: str`
  - `tag: str`
  - `branch: str`
  - `from_commit: str`
  - `last_tag: Optional[str]`
  - `started_by: Optional[str]`
  - `suites: List[SuiteResult]`
  - `verdict: ReleaseOutcome`
  - `changes: List[ReleaseChange]`
  - `notes_path: str`
  - `report_path: str`
  - `raw_reports_dir: str`
  - `pull_requests: List[int]`
  - `state: ReleaseState`
- `hscaffold.model.module.board.release.suite.exception`: re-exports `SEInvalidSuiteResultException`, `SESuiteResultInvalidCount`, `SESuiteResultInvalidName`, `SESuiteResultInvalidTime`
- `hscaffold.model.module.board.release.suite.exception.suite_result_exceptions`: class `SEInvalidSuiteResultException(SEInvalidModelException)`; class `SESuiteResultInvalidCount(SEInvalidSuiteResultException)`; class `SESuiteResultInvalidName(SEInvalidSuiteResultException)`; class `SESuiteResultInvalidTime(SEInvalidSuiteResultException)`
- `hscaffold.model.module.board.release.suite.suite`: class `SuiteResult(BaseModel)`
  - `REQUIRED: ClassVar[List[str]]`
  - `name: str`
  - `passed: int`
  - `failed: int`
  - `skipped: int`
  - `time_s: float`
- `hscaffold.module.board.release.document.document`: class `ReleaseDocuments`
  - `CHANGELOG_FILE: ClassVar[str]`
  - `CHANGELOG_TITLE: ClassVar[str]`
  - `NOTES_FOLDER: ClassVar[str]`
  - `NOTES_FILE: ClassVar[str]`
  - `REPORT_FILE: ClassVar[str]`
  - `RAW_FOLDER: ClassVar[str]`
  - `TEMPLATE_OWNER: ClassVar[Tuple[str, ...]]`
  - `SECTION_START: ClassVar[str]`
  - `def __init__(self, root: Path, logger: Optional[Logger]=None) -> None`
  - `def paths(self, version: str) -> Tuple[str, str, str]`
  - `def changelog_section(self, record: ReleaseRecord) -> str`
  - `def write(self, record: ReleaseRecord, reports: Path) -> List[str]`
- `hscaffold.module.board.release.exception`: re-exports `SEReleaseBranchNotPushed`, `SEReleaseCredentialMissing`, `SEReleaseError`, `SEReleaseReportMissing`, `SEReleaseReserved`, `SEReleaseSuiteFailed`, `SEReleaseVersionRefused`, `SEReleaseWorkflowRefused`
- `hscaffold.module.board.release.exception.release_errors`: class `SEReleaseError(SEError)`; class `SEReleaseBranchNotPushed(SEReleaseError)`; class `SEReleaseCredentialMissing(SEReleaseError)`; class `SEReleaseReportMissing(SEReleaseError)`; class `SEReleaseReserved(SEReleaseError)`; class `SEReleaseSuiteFailed(SEReleaseError)`; class `SEReleaseVersionRefused(SEReleaseError)`; class `SEReleaseWorkflowRefused(SEReleaseError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.module.board.release.history.history`: class `ReleaseHistory`
  - `KIND_PREFIXES: ClassVar[Dict[str, ChangeKind]]`
  - `GIT_TIMEOUT_S: ClassVar[int]`
  - `REMOTE: ClassVar[str]`
  - `NUMBER_PATTERN: ClassVar[str]`
  - `BRANCH_PATTERN: ClassVar[str]`
  - `MERGE_SUBJECT: ClassVar[str]`
  - `RECORD_SEPARATOR: ClassVar[str]`
  - `FIELD_SEPARATOR: ClassVar[str]`
  - `ACTION: ClassVar[str]`
  - `def __init__(self, root: Path, logger: Optional[Logger]=None) -> None`
  - `async def tags(self) -> List[str]`
  - `async def head(self, branch: str) -> str`
  - `async def pushed(self, branch: str) -> bool`
  - `async def changes(self, since: Optional[str], branch: str) -> List[ReleaseChange]`
- `hscaffold.module.board.release.release`: class `ReleaseFlow(BoardFlow)`
  - `AGENT_VARIABLE: ClassVar[str]`
  - `CONFIRM_QUESTION: ClassVar[str]`
  - `DECLINED: ClassVar[str]`
  - `FOLLOW_INTERVAL_S: ClassVar[float]`
  - `FOLLOW_TIMEOUT_S: ClassVar[float]`
  - `INPUT: ClassVar[str]`
  - `NOT_DONE: ClassVar[Tuple[str, ...]]`
  - `UPGRADE: ClassVar[str]`
  - `PLAN: ClassVar[str]`
  - `NO_TAG: ClassVar[str]`
  - `WRITTEN: ClassVar[str]`
  - `NOT_DONE_LINE: ClassVar[str]`
  - `COMMANDS_TITLE: ClassVar[str]`
  - `COMMANDS: ClassVar[Tuple[str, ...]]`
  - `STATE_LINE: ClassVar[str]`
  - `TIMED_OUT: ClassVar[str]`
  - `KEEP_APPROVAL: ClassVar[str]`
  - `def __init__(self, root: Path, version: Optional[str]=None, dry_run: bool=False, local: bool=False, host: Optional[GitHostAdapter]=None, packs: Optional[PackSet]=None, console: Optional[TerminalConsole]=None, guard: Optional[ApprovalGuard]=None, logger: Optional[Logger]=None) -> None`
  - `async def release(self) -> int`
- `hscaffold.module.board.release.report.report`: class `ReleaseReports`
  - `REPORT_SUFFIX: ClassVar[str]`
  - `SUITES_TAG: ClassVar[str]`
  - `SUITE_TAG: ClassVar[str]`
  - `ACTION: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def read(self, folder: Path, suites: Sequence[str]) -> List[SuiteResult]`
  - `def verdict(self, results: Sequence[SuiteResult]) -> ReleaseOutcome`
- `hscaffold.module.board.release.suite.factory.factory`: class `ReleaseSuitesFactory(RunnableFactory[ReleaseSuites])`
  - `def __init__(self, root: Path, config: HarnessConfig, folder: Path, packs: Optional[PackSet]=None, logger: Optional[Logger]=None) -> None`
  - `def create(self) -> ReleaseSuites`
- `hscaffold.module.board.release.suite.suite`: class `ReleaseSuites(AsyncRunnable)`
  - `REPORT_SUFFIX: ClassVar[str]`
  - `def __init__(self, root: Path, config: HarnessConfig, folder: Path, packs: Optional[PackSet]=None, logger: Optional[Logger]=None) -> None`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`
- `hscaffold.module.board.release.version.version`: class `ReleaseVersions`
  - `FIRST_VERSION: ClassVar[str]`
  - `TAG_PREFIX: ClassVar[str]`
- … 20 more line(s) left out: read the files above.

### T9.08

Commits on `origin/develop`: `034e2675c` T9.08: User manual.

- No Python or TypeScript source module: nothing to pin.

### T9.10

Commits on `origin/develop`: `5a9fd9e48` T9.10: the manual's navigation test reads the tags of mkdocs.yml; `dbd9f00cd` T9.10: Documentation site published at each release.

- No Python or TypeScript source module: nothing to pin.

### T9.11

Commits on `origin/develop`: `39e211e7c` T9.11: README with the owner's logo.

- No Python or TypeScript source module: nothing to pin.

### T9.13

Commits on `origin/develop`: `defa9de29` T9.13: A plugin in the AI coding tools' marketplaces.

- `hscaffold.model.core.packaging.marketplace.catalogue.catalogue`: class `MarketplaceCatalogue(BaseModel)`
  - `KEBAB_CASE: ClassVar[re.Pattern[str]]`
  - `model_config: ClassVar[ConfigDict]`
  - `name: str`
  - `owner: Dict[str, str]`
  - `plugins: List[CatalogueEntry]`
- `hscaffold.model.core.packaging.marketplace.catalogue.exception`: re-exports `SEInvalidMarketplaceCatalogueException`, `SEMarketplaceCatalogueInvalidName`, `SEMarketplaceCatalogueInvalidOwner`, `SEMarketplaceCatalogueInvalidPlugins`
- `hscaffold.model.core.packaging.marketplace.catalogue.exception.marketplace_catalogue_exceptions`: class `SEInvalidMarketplaceCatalogueException(SEInvalidModelException)`; class `SEMarketplaceCatalogueInvalidName(SEInvalidMarketplaceCatalogueException)`; class `SEMarketplaceCatalogueInvalidOwner(SEInvalidMarketplaceCatalogueException)`; class `SEMarketplaceCatalogueInvalidPlugins(SEInvalidMarketplaceCatalogueException)`
- `hscaffold.model.core.packaging.marketplace.entry.entry`: class `CatalogueEntry(BaseModel)`
  - `KEBAB_CASE: ClassVar[re.Pattern[str]]`
  - `model_config: ClassVar[ConfigDict]`
  - `name: str`
  - `source: str`
  - `description: str`
  - `version: str`
- `hscaffold.model.core.packaging.marketplace.entry.exception`: re-exports `SECatalogueEntryInvalidDescription`, `SECatalogueEntryInvalidName`, `SECatalogueEntryInvalidSource`, `SECatalogueEntryInvalidVersion`, `SEInvalidCatalogueEntryException`
- `hscaffold.model.core.packaging.marketplace.entry.exception.catalogue_entry_exceptions`: class `SEInvalidCatalogueEntryException(SEInvalidModelException)`; class `SECatalogueEntryInvalidDescription(SEInvalidCatalogueEntryException)`; class `SECatalogueEntryInvalidName(SEInvalidCatalogueEntryException)`; class `SECatalogueEntryInvalidSource(SEInvalidCatalogueEntryException)`; class `SECatalogueEntryInvalidVersion(SEInvalidCatalogueEntryException)`
- `hscaffold.model.core.packaging.marketplace.layout.exception`: re-exports `SEInvalidToolLayoutException`, `SEToolLayoutInvalidCatalogue`, `SEToolLayoutInvalidManifest`, `SEToolLayoutInvalidSkills`, `SEToolLayoutInvalidValidator`
- `hscaffold.model.core.packaging.marketplace.layout.exception.tool_layout_exceptions`: class `SEInvalidToolLayoutException(SEInvalidModelException)`; class `SEToolLayoutInvalidCatalogue(SEInvalidToolLayoutException)`; class `SEToolLayoutInvalidManifest(SEInvalidToolLayoutException)`; class `SEToolLayoutInvalidSkills(SEInvalidToolLayoutException)`; class `SEToolLayoutInvalidValidator(SEInvalidToolLayoutException)`
- `hscaffold.model.core.packaging.marketplace.layout.layout`: class `ToolLayout(BaseModel)`
  - `SHELL_OPERATORS: ClassVar[FrozenSet[str]]`
  - `model_config: ClassVar[ConfigDict]`
  - `catalogue: str`
  - `manifest: str`
  - `skills: str`
  - `validator: str`
- `hscaffold.model.core.packaging.marketplace.manifest.exception`: re-exports `SEInvalidPluginManifestException`, `SEPluginManifestInvalidDescription`, `SEPluginManifestInvalidHomepage`, `SEPluginManifestInvalidLicense`, `SEPluginManifestInvalidName`, `SEPluginManifestInvalidRepository`, `SEPluginManifestInvalidVersion`
- `hscaffold.model.core.packaging.marketplace.manifest.exception.plugin_manifest_exceptions`: class `SEInvalidPluginManifestException(SEInvalidModelException)`; class `SEPluginManifestInvalidDescription(SEInvalidPluginManifestException)`; class `SEPluginManifestInvalidHomepage(SEInvalidPluginManifestException)`; class `SEPluginManifestInvalidLicense(SEInvalidPluginManifestException)`; class `SEPluginManifestInvalidName(SEInvalidPluginManifestException)`; class `SEPluginManifestInvalidRepository(SEInvalidPluginManifestException)`; class `SEPluginManifestInvalidVersion(SEInvalidPluginManifestException)`
- `hscaffold.model.core.packaging.marketplace.manifest.manifest`: class `PluginManifest(BaseModel)`
  - `KEBAB_CASE: ClassVar[re.Pattern[str]]`
  - `model_config: ClassVar[ConfigDict]`
  - `name: str`
  - `version: str`
  - `description: str`
  - `homepage: str`
  - `repository: str`
  - `license: str`
- `hscaffold.model.core.packaging.marketplace.skill.exception`: re-exports `SEInvalidPluginSkillException`, `SEPluginSkillInvalidName`, `SEPluginSkillInvalidText`
- `hscaffold.model.core.packaging.marketplace.skill.exception.plugin_skill_exceptions`: class `SEInvalidPluginSkillException(SEInvalidModelException)`; class `SEPluginSkillInvalidName(SEInvalidPluginSkillException)`; class `SEPluginSkillInvalidText(SEInvalidPluginSkillException)`
- `hscaffold.model.core.packaging.marketplace.skill.skill`: class `PluginSkill(BaseModel)`
  - `KEBAB_CASE: ClassVar[re.Pattern[str]]`
  - `model_config: ClassVar[ConfigDict]`
  - `name: str`
  - `text: str`

### T9.15

Commits on `origin/develop`: `dd5dd2e38` T9.15: The head-to-head against BMAD and OpenSpec.

- No Python or TypeScript source module: nothing to pin.
