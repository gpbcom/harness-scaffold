# 🧭 Planner facts: T7.10

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `1164f3eaa` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T5.26** (open): `src/hscaffold/extension/adapter/ai/open/__init__.py`, `src/hscaffold/extension/adapter/ai/open/agent/README.md`, `src/hscaffold/extension/adapter/ai/open/agent/__init__.py`, `src/hscaffold/extension/adapter/ai/open/agent/agent.py`, `tests/extension/adapter/ai/open/agent/stand_in_tool.py`, `tests/extension/adapter/ai/open/agent/test_command.py`, `tests/extension/adapter/ai/open/agent/test_contract.py`, `tests/extension/adapter/ai/open/agent/test_provider.py`
- **T6.03** (open): `src/hscaffold/command/board/board.py`, `src/hscaffold/command/board/show/__init__.py`, `src/hscaffold/command/board/show/show.py`, `src/hscaffold/core/terminal/README.md`, `src/hscaffold/core/terminal/output/view/board/__init__.py`, `src/hscaffold/core/terminal/output/view/board/board.py`, `src/hscaffold/model/module/board/README.md`, `src/hscaffold/model/module/board/view/__init__.py`, `src/hscaffold/model/module/board/view/enums.py`, `src/hscaffold/model/module/board/view/link/__init__.py`, `src/hscaffold/model/module/board/view/link/exception/__init__.py`, `src/hscaffold/model/module/board/view/link/exception/board_link_exceptions.py`, `src/hscaffold/model/module/board/view/link/link.py`, `src/hscaffold/model/module/board/view/phase/__init__.py`, `src/hscaffold/model/module/board/view/phase/exception/__init__.py`, `src/hscaffold/model/module/board/view/phase/exception/board_phase_block_exceptions.py`, `src/hscaffold/model/module/board/view/phase/phase.py`, `src/hscaffold/model/module/board/view/screen/__init__.py`, `src/hscaffold/model/module/board/view/screen/exception/__init__.py`, `src/hscaffold/model/module/board/view/screen/exception/board_screen_exceptions.py`, `src/hscaffold/model/module/board/view/screen/screen.py`, `src/hscaffold/model/module/board/view/ticket/__init__.py`, `src/hscaffold/model/module/board/view/ticket/exception/__init__.py`, `src/hscaffold/model/module/board/view/ticket/exception/board_ticket_line_exceptions.py`, `src/hscaffold/model/module/board/view/ticket/ticket.py`, `src/hscaffold/module/board/README.md`, `src/hscaffold/module/board/view/__init__.py`, `src/hscaffold/module/board/view/advice/__init__.py`, `src/hscaffold/module/board/view/advice/advice.py`, `src/hscaffold/module/board/view/link/__init__.py`, `src/hscaffold/module/board/view/link/link.py`, `src/hscaffold/module/board/view/screen/__init__.py`, `src/hscaffold/module/board/view/screen/screen.py`, `src/hscaffold/module/board/view/state/__init__.py`, `src/hscaffold/module/board/view/state/state.py`, `src/hscaffold/module/board/view/sync/__init__.py`, `src/hscaffold/module/board/view/sync/sync.py`, `src/hscaffold/module/board/view/view.py`, `tests/command/board/show/test_show.py`, `tests/core/terminal/output/view/board/board/helpers.py`, `tests/core/terminal/output/view/board/board/test_narrow.py`, `tests/core/terminal/output/view/board/board/test_plain.py`, `tests/core/terminal/output/view/board/board/test_rich.py`, `tests/core/terminal/output/view/board/board/test_state.py`, `tests/model/module/board/view/link/test_link.py`, `tests/model/module/board/view/phase/test_phase.py`, `tests/model/module/board/view/screen/test_screen.py`, `tests/model/module/board/view/test_enums.py`, `tests/model/module/board/view/ticket/test_ticket.py`, `tests/module/board/view/advice/stand_in_rule.py`, `tests/module/board/view/advice/test_advice.py`, `tests/module/board/view/link/stand_in_host.py`, `tests/module/board/view/link/test_link.py`, `tests/module/board/view/screen/test_screen.py`, `tests/module/board/view/state/test_state.py`, `tests/module/board/view/sync/stand_in_tool.py`, `tests/module/board/view/sync/test_sync.py`, `tests/module/board/view/view/conftest.py`, `tests/module/board/view/view/helpers.py`, `tests/module/board/view/view/stand_in_host.py`, `tests/module/board/view/view/stand_in_tool.py`, `tests/module/board/view/view/test_degraded.py`, `tests/module/board/view/view/test_show.py`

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

The other 16 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/module/adoption/screen/spec, tests/module/adoption/screen/spec). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

- None: every such folder holds fewer than 4 Python files.

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T3.07

Commits on `origin/develop`: `dce864bfa` T3.07: Specification checks: sections, IDs, links, navigation.

- `hscaffold.command.spec.spec`: class `SpecCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `INIT_HELP: ClassVar[str]`
  - `NEW_HELP: ClassVar[str]`
  - `CHECK_HELP: ClassVar[str]`
  - `FOLDER_HELP: ClassVar[str]`
  - `FORMAT_HELP: ClassVar[str]`
  - `YES_HELP: ClassVar[str]`
  - `KIND_HELP: ClassVar[str]`
  - `OWNER_HELP: ClassVar[str]`
  - `TITLE_HELP: ClassVar[str]`
  - `BATCH_HELP: ClassVar[str]`
  - `VARIANT_HELP: ClassVar[str]`
  - `def __init__(self, version: Optional[PackageVersion]=None, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def register(self, app: typer.Typer) -> None`
  - `def init(self, ctx: typer.Context, folder: Annotated[Optional[str], typer.Option('--folder', help=SpecCommand.FOLDER_HELP)]=None, assume_yes: Annotated[bool, typer.Option('--yes', help=SpecCommand.YES_HELP)]=False) -> None`
  - `def new(self, ctx: typer.Context, kind: Annotated[Optional[str], typer.Argument(help=SpecCommand.KIND_HELP)]=None, owner: Annotated[Optional[str], typer.Option('--owner', help=SpecCommand.OWNER_HELP)]=None, title: Annotated[Optional[str], typer.Option('--title', help=SpecCommand.TITLE_HELP)]=None, batch: Annotated[Optional[str], typer.Option('--batch', help=SpecCommand.BATCH_HELP)]=None, folder: Annotated[Optional[str], typer.Option('--folder', help=SpecCommand.FOLDER_HELP)]=None, variant: Annotated[Optional[str], typer.Option('--variant', help=SpecCommand.VARIANT_HELP)]=None) -> None`
  - `def check(self, ctx: typer.Context, folder: Annotated[Optional[str], typer.Option('--folder', help=SpecCommand.FOLDER_HELP)]=None, report_format: Annotated[SpecReportFormat, typer.Option('--format', help=SpecCommand.FORMAT_HELP)]=SpecReportFormat.TEXT) -> None`
- `hscaffold.module.spec.check.check`: class `SpecCheck(SpecFlow)`
  - `COMMAND: ClassVar[str]`
  - `FOLDER_KEY: ClassVar[str]`
  - `MISSING_ACTION: ClassVar[str]`
  - `ORDER: ClassVar[Tuple[SpecCheckName, ...]]`
  - `WIDTH_COLS_MIN: ClassVar[int]`
  - `REFUSING: ClassVar[Tuple[ClarificationCheck, ...]]`
  - `REFUSAL: ClassVar[str]`
  - `def __init__(self, roots: ScopeRoots, folder: Optional[str]=None, console: Optional[TerminalConsole]=None, report_format: SpecReportFormat=SpecReportFormat.TEXT, checks: Optional[Sequence[SemanticCheck]]=None, logger: Optional[Logger]=None) -> None`
  - `def read(self) -> SpecTree`
  - `def findings(self, tree: SpecTree, config: HarnessConfig) -> List[SpecFinding]`
  - `def write_report(self, page_count: int, kind_count: int, findings: Sequence[SpecFinding]) -> None`
  - `def write_json(self, findings: Sequence[SpecFinding], questions: Sequence[ClarificationQuestion]) -> None`
  - `def refusals(self, questions: Sequence[ClarificationQuestion]) -> List[ClarificationQuestion]`
  - `def write_refusals(self, refused: Sequence[ClarificationQuestion]) -> None`
  - `def check(self) -> ExitCode`
- `hscaffold.module.spec.exception`: re-exports `SESpecBaseUnreadable`, `SESpecContentsUnparsable`, `SESpecCoverageUnreadable`, `SESpecDateInvalid`, `SESpecError`, `SESpecFactsInvalid`, `SESpecFolderForeignFile`, `SESpecFolderInvalid`, `SESpecFolderMissing`, `SESpecIdRecordUnreadable`, `SESpecIdUnknown`, `SESpecInterfaceMissing`, `SESpecJournalMissing`, `SESpecKindCatalogUnreadable`, `SESpecKindUnknown`, `SESpecModuleOff`, `SESpecNavigationUnparsable`, `SESpecOwnerFolderMissing`, `SESpecOwnerInvalid`, `SESpecPageRequestInvalid`, `SESpecPageUnreadable`, `SESpecPageUnwritable`, `SESpecTemplateNoSection`, `SESpecTemplateSectionRemoved`, `SESpecTemplateSetUnreadable`
- `hscaffold.module.spec.exception.spec_errors`: class `SESpecError(SEError)`; class `SESpecBaseUnreadable(SESpecError)`; class `SESpecContentsUnparsable(SESpecError)`; class `SESpecCoverageUnreadable(SESpecError)`; class `SESpecDateInvalid(SESpecError)`; class `SESpecFactsInvalid(SESpecError)`; class `SESpecFolderForeignFile(SESpecError)`; class `SESpecFolderInvalid(SESpecError)`; class `SESpecFolderMissing(SESpecError)`; class `SESpecIdRecordUnreadable(SESpecError)`; class `SESpecIdUnknown(SESpecError)`; class `SESpecInterfaceMissing(SESpecError)`; class `SESpecJournalMissing(SESpecError)`; class `SESpecKindCatalogUnreadable(SESpecError)`; class `SESpecKindUnknown(SESpecError)`; class `SESpecModuleOff(SESpecError)`; class `SESpecNavigationUnparsable(SESpecError)`; class `SESpecOwnerFolderMissing(SESpecError)`; class `SESpecOwnerInvalid(SESpecError)`; class `SESpecPageRequestInvalid(SESpecError)`; class `SESpecPageUnreadable(SESpecError)`; class `SESpecPageUnwritable(SESpecError)`; class `SESpecTemplateNoSection(SESpecError)`; class `SESpecTemplateSectionRemoved(SESpecError)`; class `SESpecTemplateSetUnreadable(SESpecError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.module.spec.flow`: class `SpecFlow(LifecycleFlow)`
  - `DEFAULT_FOLDER: ClassVar[str]`
  - `MODULE_KEY: ClassVar[str]`
  - `def __init__(self, roots: ScopeRoots, folder: Optional[str]=None, console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) -> None`
- `hscaffold.module.spec.folder.folder`: class `SpecFolder(SpecFlow)`
  - `COMMAND: ClassVar[str]`
  - `OVERRIDE_REASON: ClassVar[str]`
  - `WRITE_QUESTION: ClassVar[str]`
  - `REPLACE_QUESTION: ClassVar[str]`
  - `DECLINED: ClassVar[str]`
  - `NEXT_STEP: ClassVar[str]`
  - `SPEC_SUFFIXES: ClassVar[Tuple[str, ...]]`
  - `TOOL: ClassVar[str]`
  - `def __init__(self, roots: ScopeRoots, engine_version: str, folder: Optional[str]=None, assume_yes: bool=False, template: Optional[SpecPageTemplate]=None, console: Optional[TerminalConsole]=None, icons: Optional[DocumentIcons]=None, logger: Optional[Logger]=None) -> None`
  - `def first_foreign(self, managed: Iterable[str]) -> Optional[str]`
  - `def check(self, managed: Iterable[str]) -> None`
  - `def render(self, config: HarnessConfig) -> Tuple[List[Tuple[ManagedFile, bytes]], OverrideReport]`
  - `def init(self) -> ExitCode`
- `hscaffold.module.spec.page.creation`: class `SpecPageCreation(SpecFlow)`
  - `COMMAND: ClassVar[str]`
  - `README: ClassVar[str]`
  - `OWNER_PATTERN: ClassVar[str]`
  - `SUFFIX: ClassVar[str]`
  - `NAME_CHARS_MAX: ClassVar[int]`
  - `def __init__(self, roots: ScopeRoots, folder: Optional[str]=None, lock_timeout_s: Optional[float]=None, catalog: Optional[SpecKindCatalog]=None, console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) -> None`
  - `def slug(self, title: str) -> str`
  - `def file_name(self, spec_id: SpecId, title: str) -> str`
  - `def read_batch(self, path: Path) -> List[SpecPageRequest]`
  - `def owner_folder(self, kind: SpecKind, owner: Optional[str]) -> Path`
  - `def create_all(self, requests: Sequence[SpecPageRequest]) -> List[Tuple[str, str]]`
  - `def new(self, kind: Optional[str], owner: Optional[str], title: Optional[str], batch: Optional[str], variant: Optional[str]=None) -> ExitCode`

### T3.08

Commits on `origin/develop`: `cbf0180e9` T3.08: Retro-specs: inventory per language pack, coverage and gate.

- `hscaffold.command.spec.retro`: class `RetroCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `INVENTORY_HELP: ClassVar[str]`
  - `SKELETON_HELP: ClassVar[str]`
  - `NEW_HELP: ClassVar[str]`
  - `CHECK_HELP: ClassVar[str]`
  - `GATE_HELP: ClassVar[str]`
  - `FINDINGS_HELP: ClassVar[str]`
  - `FOLDER_HELP: ClassVar[str]`
  - `OWNER_HELP: ClassVar[str]`
  - `OWNER_REQUIRED_HELP: ClassVar[str]`
  - `JSON_HELP: ClassVar[str]`
  - `KIND_HELP: ClassVar[str]`
  - `TITLE_HELP: ClassVar[str]`
  - `FACTS_HELP: ClassVar[str]`
  - `SUMMARY_HELP: ClassVar[str]`
  - `FILES_HELP: ClassVar[str]`
  - `BASE_HELP: ClassVar[str]`
  - `JOURNALS_HELP: ClassVar[str]`
  - `DATE_HELP: ClassVar[str]`
  - `OUT_HELP: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def register(self, app: typer.Typer) -> None`
  - `def inventory(self, ctx: typer.Context, owner: Annotated[Optional[str], typer.Option('--owner', help=RetroCommand.OWNER_HELP)]=None, as_json: Annotated[bool, typer.Option('--json', help=RetroCommand.JSON_HELP)]=False, folder: Annotated[Optional[str], typer.Option('--folder', help=RetroCommand.FOLDER_HELP)]=None) -> None`
  - `def skeleton(self, ctx: typer.Context, owner: Annotated[str, typer.Option('--owner', help=RetroCommand.OWNER_REQUIRED_HELP)], folder: Annotated[Optional[str], typer.Option('--folder', help=RetroCommand.FOLDER_HELP)]=None) -> None`
  - `def new(self, ctx: typer.Context, kind: Annotated[str, typer.Argument(help=RetroCommand.KIND_HELP)], title: Annotated[str, typer.Option('--title', help=RetroCommand.TITLE_HELP)], owner: Annotated[Optional[str], typer.Option('--owner', help=RetroCommand.OWNER_HELP)]=None, facts: Annotated[Optional[str], typer.Option('--facts', help=RetroCommand.FACTS_HELP)]=None, folder: Annotated[Optional[str], typer.Option('--folder', help=RetroCommand.FOLDER_HELP)]=None) -> None`
  - `def check(self, ctx: typer.Context, owner: Annotated[Optional[str], typer.Option('--owner', help=RetroCommand.OWNER_HELP)]=None, summary: Annotated[bool, typer.Option('--summary', help=RetroCommand.SUMMARY_HELP)]=False, folder: Annotated[Optional[str], typer.Option('--folder', help=RetroCommand.FOLDER_HELP)]=None) -> None`
  - `def gate(self, ctx: typer.Context, files: Annotated[Optional[List[str]], typer.Argument(help=RetroCommand.FILES_HELP)]=None, base: Annotated[Optional[str], typer.Option('--base', help=RetroCommand.BASE_HELP)]=None, folder: Annotated[Optional[str], typer.Option('--folder', help=RetroCommand.FOLDER_HELP)]=None) -> None`
  - `def findings(self, ctx: typer.Context, journals: Annotated[List[str], typer.Argument(help=RetroCommand.JOURNALS_HELP)], date: Annotated[Optional[str], typer.Option('--date', help=RetroCommand.DATE_HELP)]=None, out: Annotated[Optional[str], typer.Option('--out', help=RetroCommand.OUT_HELP)]=None, folder: Annotated[Optional[str], typer.Option('--folder', help=RetroCommand.FOLDER_HELP)]=None) -> None`
- `hscaffold.command.spec.spec`: class `SpecCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `INIT_HELP: ClassVar[str]`
  - `NEW_HELP: ClassVar[str]`
  - `CHECK_HELP: ClassVar[str]`
  - `FOLDER_HELP: ClassVar[str]`
  - `FORMAT_HELP: ClassVar[str]`
  - `YES_HELP: ClassVar[str]`
  - `KIND_HELP: ClassVar[str]`
  - `OWNER_HELP: ClassVar[str]`
  - `TITLE_HELP: ClassVar[str]`
  - `BATCH_HELP: ClassVar[str]`
  - `VARIANT_HELP: ClassVar[str]`
  - `def __init__(self, version: Optional[PackageVersion]=None, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def register(self, app: typer.Typer) -> None`
  - `def init(self, ctx: typer.Context, folder: Annotated[Optional[str], typer.Option('--folder', help=SpecCommand.FOLDER_HELP)]=None, assume_yes: Annotated[bool, typer.Option('--yes', help=SpecCommand.YES_HELP)]=False) -> None`
  - `def new(self, ctx: typer.Context, kind: Annotated[Optional[str], typer.Argument(help=SpecCommand.KIND_HELP)]=None, owner: Annotated[Optional[str], typer.Option('--owner', help=SpecCommand.OWNER_HELP)]=None, title: Annotated[Optional[str], typer.Option('--title', help=SpecCommand.TITLE_HELP)]=None, batch: Annotated[Optional[str], typer.Option('--batch', help=SpecCommand.BATCH_HELP)]=None, folder: Annotated[Optional[str], typer.Option('--folder', help=SpecCommand.FOLDER_HELP)]=None, variant: Annotated[Optional[str], typer.Option('--variant', help=SpecCommand.VARIANT_HELP)]=None) -> None`
  - `def check(self, ctx: typer.Context, folder: Annotated[Optional[str], typer.Option('--folder', help=SpecCommand.FOLDER_HELP)]=None, report_format: Annotated[SpecReportFormat, typer.Option('--format', help=SpecCommand.FORMAT_HELP)]=SpecReportFormat.TEXT) -> None`
- `hscaffold.extension.pack.pack`: class `LanguagePack(ABC)`
  - `INTERFACE_VERSION: ClassVar[str]`
  - `OPERATIONS: ClassVar[Tuple[str, ...]]`
  - `TAKES_COMMANDS: ClassVar[bool]`
  - `COMMAND_NAMES: ClassVar[Tuple[str, ...]]`
  - `CONTRACT: ClassVar[RegistryContract]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def scanned_kinds(self) -> List[CodeItemKind]`
  - `def tree_languages(self) -> List[TreeLanguage]`
  - `def code_models(self, path: str, source: str) -> List[CodeModel]`
  - `def mergeable_files(self) -> List[MergeableFile]`
  - `def configured(self, config: HarnessConfig) -> LanguagePack`
  - `def lacks(self) -> List[PackLack]`
  - `def propose_commands(self, folder: Path) -> List[CommandProposal]`
  - `def describe(self) -> PackDescription`
  - `def recognise(self, folder: Path) -> Optional[PackRecognition]`
  - `def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]`
  - `def commands(self, toolchain: str) -> List[ToolchainCommand]`
  - `def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]`
  - `def hook_commands(self, path: str) -> List[ToolchainCommand]`
  - `def ci_steps(self, config: HarnessConfig) -> List[CiStep]`
  - `def config_files(self) -> List[str]`
  - `def read_settings(self, file: Path) -> List[PackSetting]`
  - `def rules(self) -> List[PackRule]`
  - `def agent_instructions(self, kind: str) -> List[str]`
  - `def scan(self, path: str, source: str) -> List[CodeItem]`
- `hscaffold.extension.pack.python.code.item.scanner`: class `PythonCodeItemScanner(CodeItemScanner)`
  - `KINDS: ClassVar[Tuple[CodeItemKind, ...]]`
  - `EXTENSIONS: ClassVar[Tuple[str, ...]]`
  - `ROUTE_METHODS: ClassVar[Tuple[str, ...]]`
  - `API_ROUTE: ClassVar[str]`
  - `WEBSOCKET: ClassVar[str]`
  - `DEFAULT_METHOD: ClassVar[str]`
  - `ROUTER_CLASS: ClassVar[str]`
  - `JOB_DECORATORS: ClassVar[Tuple[str, ...]]`
  - `EVENT_SUFFIX: ClassVar[str]`
  - `STATE_SUFFIXES: ClassVar[Tuple[str, ...]]`
  - `ENUM_BASES: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def items_of(self, path: str, source: str) -> List[CodeItem]`
- `hscaffold.extension.pack.python.python`: class `PythonPack(LanguagePack)`
  - `ID: ClassVar[str]`
  - `NAME: ClassVar[str]`
  - `EXTENSIONS: ClassVar[Tuple[str, ...]]`
  - `COMMENT_STYLES: ClassVar[Dict[str, CommentStyle]]`
  - `DEFAULT_TOOLCHAIN: ClassVar[str]`
  - `TOOLCHAINS: ClassVar[Dict[str, Dict[str, Tuple[str, ...]]]]`
  - `TOOL_VERSIONS: ClassVar[Dict[str, Dict[str, str]]]`
  - `CI_COMMAND_NAMES: ClassVar[Tuple[str, ...]]`
  - `HEAVY_COMMANDS: ClassVar[Tuple[str, ...]]`
  - `PYPROJECT_TEMPLATES: ClassVar[Dict[str, str]]`
  - `PACKAGE_TEMPLATE: ClassVar[str]`
  - `TEST_TEMPLATE: ClassVar[str]`
  - `TEST_FILE: ClassVar[str]`
  - `PACKAGE_FALLBACK: ClassVar[str]`
  - `TREE_LANGUAGES: ClassVar[Tuple[TreeLanguage, ...]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def describe(self) -> PackDescription`
  - `def tree_languages(self) -> List[TreeLanguage]`
  - `def code_models(self, path: str, source: str) -> List[CodeModel]`
  - `def recognise(self, folder: Path) -> Optional[PackRecognition]`
  - `def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]`
  - `def toolchain_skeleton(self, config: HarnessConfig, folders: Sequence[str], toolchain: str) -> List[SkeletonFile]`
  - `def commands(self, toolchain: str) -> List[ToolchainCommand]`
  - `def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]`
  - `def hook_commands(self, path: str) -> List[ToolchainCommand]`
  - `def ci_steps(self, config: HarnessConfig) -> List[CiStep]`
  - `def config_files(self) -> List[str]`
  - `def read_settings(self, file: Path) -> List[PackSetting]`
  - `def rules(self) -> List[PackRule]`
  - `def agent_instructions(self, kind: str) -> List[str]`
  - `def scan(self, path: str, source: str) -> List[CodeItem]`
  - `def package_name(self, config: HarnessConfig) -> str`
  - `def template_path(self, template: str) -> Path`
- `hscaffold.extension.pack.scanner`: class `CodeItemScanner`
  - `KINDS: ClassVar[Tuple[CodeItemKind, ...]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def items_of(self, path: str, source: str) -> List[CodeItem]`
- `hscaffold.extension.pack.typescript.code.scanner`: class `TypeScriptCodeItemScanner(CodeItemScanner)`
  - `KINDS: ClassVar[Tuple[CodeItemKind, ...]]`
  - `EXTENSIONS: ClassVar[Tuple[str, ...]]`
  - `OPENERS: ClassVar[Dict[str, str]]`
  - `REGEX_BEFORE: ClassVar[str]`
  - `NAME: ClassVar[str]`
  - `CLASS_PATTERN: ClassVar[Pattern[str]]`
  - `FUNCTION_PATTERN: ClassVar[Pattern[str]]`
  - `VARIABLE_PATTERN: ClassVar[Pattern[str]]`
  - `SCRIPT_PATTERN: ClassVar[Pattern[str]]`
  - `ROUTE_PATTERN: ClassVar[Pattern[str]]`
  - `COMPONENT_PATTERN: ClassVar[Pattern[str]]`
  - `IMPORT_PATTERN: ClassVar[Pattern[str]]`
  - `ELEMENT_PATTERN: ClassVar[Pattern[str]]`
  - `TAG_PATTERN: ClassVar[Pattern[str]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def items_of(self, path: str, source: str) -> List[CodeItem]`
- `hscaffold.model.core.config.harness.config.config`: class `HarnessConfig(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `project: ProjectConfig`
  - `languages: List[LanguageConfig]`
- … 219 more line(s) left out: read the files above.

### T3.09

Commits on `origin/develop`: `fc2451b1f` T3.09: Graphical interfaces declared and GUI screen specifications.

- `hscaffold.command.spec.spec`: class `SpecCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `INIT_HELP: ClassVar[str]`
  - `NEW_HELP: ClassVar[str]`
  - `CHECK_HELP: ClassVar[str]`
  - `FOLDER_HELP: ClassVar[str]`
  - `FORMAT_HELP: ClassVar[str]`
  - `YES_HELP: ClassVar[str]`
  - `KIND_HELP: ClassVar[str]`
  - `OWNER_HELP: ClassVar[str]`
  - `TITLE_HELP: ClassVar[str]`
  - `BATCH_HELP: ClassVar[str]`
  - `VARIANT_HELP: ClassVar[str]`
  - `def __init__(self, version: Optional[PackageVersion]=None, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def register(self, app: typer.Typer) -> None`
  - `def init(self, ctx: typer.Context, folder: Annotated[Optional[str], typer.Option('--folder', help=SpecCommand.FOLDER_HELP)]=None, assume_yes: Annotated[bool, typer.Option('--yes', help=SpecCommand.YES_HELP)]=False) -> None`
  - `def new(self, ctx: typer.Context, kind: Annotated[Optional[str], typer.Argument(help=SpecCommand.KIND_HELP)]=None, owner: Annotated[Optional[str], typer.Option('--owner', help=SpecCommand.OWNER_HELP)]=None, title: Annotated[Optional[str], typer.Option('--title', help=SpecCommand.TITLE_HELP)]=None, batch: Annotated[Optional[str], typer.Option('--batch', help=SpecCommand.BATCH_HELP)]=None, folder: Annotated[Optional[str], typer.Option('--folder', help=SpecCommand.FOLDER_HELP)]=None, variant: Annotated[Optional[str], typer.Option('--variant', help=SpecCommand.VARIANT_HELP)]=None) -> None`
  - `def check(self, ctx: typer.Context, folder: Annotated[Optional[str], typer.Option('--folder', help=SpecCommand.FOLDER_HELP)]=None, report_format: Annotated[SpecReportFormat, typer.Option('--format', help=SpecCommand.FORMAT_HELP)]=SpecReportFormat.TEXT) -> None`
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
- `hscaffold.model.core.config.interface.config`: class `InterfaceConfig(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `NAME_PATTERN: ClassVar[str]`
  - `OWNER_PATTERN: ClassVar[str]`
  - `UNSAFE_PATH: ClassVar[re.Pattern[str]]`
  - `name: str`
  - `kind: InterfaceKind`
  - `devices: List[DeviceConfig]`
  - `themes: List[str]`
  - `design_tokens: Optional[str]`
  - `screens_owner: Optional[str]`
  - `engine: Optional[InterfaceEngine]`
- `hscaffold.model.core.config.interface.device.config`: class `DeviceConfig(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `NAME_PATTERN: ClassVar[str]`
  - `DEFAULTS_PX: ClassVar[Dict[str, Tuple[int, int]]]`
  - `WIDTH_PX_MIN: ClassVar[int]`
  - `HEIGHT_PX_MIN: ClassVar[int]`
  - `name: str`
  - `width_px: int`
  - `height_px: int`
  - `scale_factor: float`
  - `mobile: bool`
- `hscaffold.model.core.config.interface.device.exception`: re-exports `SEDeviceConfigInvalidHeightPx`, `SEDeviceConfigInvalidMobile`, `SEDeviceConfigInvalidName`, `SEDeviceConfigInvalidScaleFactor`, `SEDeviceConfigInvalidWidthPx`, `SEDeviceConfigNoSize`, `SEInvalidDeviceConfigException`
- `hscaffold.model.core.config.interface.device.exception.device_config_exceptions`: class `SEInvalidDeviceConfigException(SEInvalidHarnessConfigException)`; class `SEDeviceConfigInvalidHeightPx(SEInvalidDeviceConfigException)`; class `SEDeviceConfigInvalidMobile(SEInvalidDeviceConfigException)`; class `SEDeviceConfigInvalidName(SEInvalidDeviceConfigException)`; class `SEDeviceConfigInvalidScaleFactor(SEInvalidDeviceConfigException)`; class `SEDeviceConfigInvalidWidthPx(SEInvalidDeviceConfigException)`; class `SEDeviceConfigNoSize(SEInvalidDeviceConfigException)`
- `hscaffold.model.core.config.interface.enums`: class `InterfaceEngine(StrEnum)`; class `InterfaceKind(StrEnum)`
- `hscaffold.model.core.config.interface.exception`: re-exports `SEInterfaceConfigInvalidDesignTokens`, `SEInterfaceConfigInvalidDevices`, `SEInterfaceConfigInvalidEngine`, `SEInterfaceConfigInvalidKind`, `SEInterfaceConfigInvalidName`, `SEInterfaceConfigInvalidScreensOwner`, `SEInterfaceConfigInvalidThemes`, `SEInvalidInterfaceConfigException`
- `hscaffold.model.core.config.interface.exception.interface_config_exceptions`: class `SEInvalidInterfaceConfigException(SEInvalidHarnessConfigException)`; class `SEInterfaceConfigInvalidDesignTokens(SEInvalidInterfaceConfigException)`; class `SEInterfaceConfigInvalidDevices(SEInvalidInterfaceConfigException)`; class `SEInterfaceConfigInvalidEngine(SEInvalidInterfaceConfigException)`; class `SEInterfaceConfigInvalidKind(SEInvalidInterfaceConfigException)`; class `SEInterfaceConfigInvalidName(SEInvalidInterfaceConfigException)`; class `SEInterfaceConfigInvalidScreensOwner(SEInvalidInterfaceConfigException)`; class `SEInterfaceConfigInvalidThemes(SEInvalidInterfaceConfigException)`
- `hscaffold.model.core.config.interface.gui.config`: class `GuiConfig(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `STATE_PATTERN: ClassVar[str]`
  - `LANGUAGE_PATTERN: ClassVar[str]`
  - `DEFAULT_STATES: ClassVar[List[str]]`
  - `interfaces: List[InterfaceConfig]`
  - `states: List[str]`
  - `default_language: str`
  - `capture: Optional[CaptureConfig]`
  - `mockups: Optional[MockupConfig]`
  - `screenshots: Optional[ScreenshotConfig]`
  - `adopt: Optional[AdoptConfig]`
  - `@property def is_declared(self) -> bool`
- `hscaffold.model.core.config.interface.gui.exception`: re-exports `SEGuiConfigInvalidDefaultLanguage`, `SEGuiConfigInvalidInterfaces`, `SEGuiConfigInvalidStates`, `SEInvalidGuiConfigException`
- `hscaffold.model.core.config.interface.gui.exception.gui_config_exceptions`: class `SEInvalidGuiConfigException(SEInvalidHarnessConfigException)`; class `SEGuiConfigInvalidDefaultLanguage(SEInvalidGuiConfigException)`; class `SEGuiConfigInvalidInterfaces(SEInvalidGuiConfigException)`; class `SEGuiConfigInvalidStates(SEInvalidGuiConfigException)`
- `hscaffold.model.core.config.interface.picture.config`: class `PictureConfig(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `UNSAFE_PATH: ClassVar[re.Pattern[str]]`
  - `folder: Optional[str]`
- `hscaffold.model.core.config.interface.picture.exception`: re-exports `SEInvalidPictureConfigException`, `SEPictureConfigInvalidFolder`
- `hscaffold.model.core.config.interface.picture.exception.picture_config_exceptions`: class `SEInvalidPictureConfigException(SEInvalidHarnessConfigException)`; class `SEPictureConfigInvalidFolder(SEInvalidPictureConfigException)`
- `hscaffold.model.core.config.interface.picture.mockup.config`: class `MockupConfig(PictureConfig)`
  - `SECTION: ClassVar[str]`
- `hscaffold.model.core.config.interface.picture.screenshot.config`: class `ScreenshotConfig(PictureConfig)`
  - `SECTION: ClassVar[str]`
- `hscaffold.model.module.spec.page.enums`: class `SpecPageVariant(StrEnum)`
- `hscaffold.model.module.spec.page.exception`: re-exports `SEInvalidSpecPageRequestException`, `SESpecPageRequestInvalidKind`, `SESpecPageRequestInvalidOwner`, `SESpecPageRequestInvalidTitle`, `SESpecPageRequestInvalidVariant`
- `hscaffold.model.module.spec.page.exception.spec_page_request_exceptions`: class `SEInvalidSpecPageRequestException(SEInvalidModelException)`; class `SESpecPageRequestInvalidKind(SEInvalidSpecPageRequestException)`; class `SESpecPageRequestInvalidOwner(SEInvalidSpecPageRequestException)`; class `SESpecPageRequestInvalidTitle(SEInvalidSpecPageRequestException)`; class `SESpecPageRequestInvalidVariant(SEInvalidSpecPageRequestException)`
- `hscaffold.model.module.spec.page.request`: class `SpecPageRequest(BaseModel)`
  - `LINE_BREAKS: ClassVar[str]`
  - `kind: str`
  - `owner: Optional[str]`
  - `title: str`
  - `variant: Optional[SpecPageVariant]`
- `hscaffold.module.spec.check.check`: class `SpecCheck(SpecFlow)`
  - `COMMAND: ClassVar[str]`
  - `FOLDER_KEY: ClassVar[str]`
  - `MISSING_ACTION: ClassVar[str]`
  - `ORDER: ClassVar[Tuple[SpecCheckName, ...]]`
  - `WIDTH_COLS_MIN: ClassVar[int]`
  - `REFUSING: ClassVar[Tuple[ClarificationCheck, ...]]`
  - `REFUSAL: ClassVar[str]`
  - `def __init__(self, roots: ScopeRoots, folder: Optional[str]=None, console: Optional[TerminalConsole]=None, report_format: SpecReportFormat=SpecReportFormat.TEXT, checks: Optional[Sequence[SemanticCheck]]=None, logger: Optional[Logger]=None) -> None`
  - `def read(self) -> SpecTree`
  - `def findings(self, tree: SpecTree, config: HarnessConfig) -> List[SpecFinding]`
  - `def write_report(self, page_count: int, kind_count: int, findings: Sequence[SpecFinding]) -> None`
  - `def write_json(self, findings: Sequence[SpecFinding], questions: Sequence[ClarificationQuestion]) -> None`
  - `def refusals(self, questions: Sequence[ClarificationQuestion]) -> List[ClarificationQuestion]`
  - `def write_refusals(self, refused: Sequence[ClarificationQuestion]) -> None`
  - `def check(self) -> ExitCode`
- `hscaffold.module.spec.check.structure.page.section`: class `SpecSectionCheck(StructuralCheck)`
  - `NAME: ClassVar[SpecCheckName]`
  - `COMMENT: ClassVar[str]`
  - `HEADING: ClassVar[str]`
  - `FENCE: ClassVar[str]`
  - `PREFIX: ClassVar[str]`
  - `def __init__(self, templates: Dict[str, List[str]], alternatives: Optional[Dict[str, List[List[str]]]]=None, logger: Optional[Logger]=None) -> None`
  - `def check(self, tree: SpecTree) -> List[SpecFinding]`
- `hscaffold.module.spec.exception`: re-exports `SESpecBaseUnreadable`, `SESpecContentsUnparsable`, `SESpecCoverageUnreadable`, `SESpecDateInvalid`, `SESpecError`, `SESpecFactsInvalid`, `SESpecFolderForeignFile`, `SESpecFolderInvalid`, `SESpecFolderMissing`, `SESpecIdRecordUnreadable`, `SESpecIdUnknown`, `SESpecInterfaceMissing`, `SESpecJournalMissing`, `SESpecKindCatalogUnreadable`, `SESpecKindUnknown`, `SESpecModuleOff`, `SESpecNavigationUnparsable`, `SESpecOwnerFolderMissing`, `SESpecOwnerInvalid`, `SESpecPageRequestInvalid`, `SESpecPageUnreadable`, `SESpecPageUnwritable`, `SESpecTemplateNoSection`, `SESpecTemplateSectionRemoved`, `SESpecTemplateSetUnreadable`
- `hscaffold.module.spec.exception.spec_errors`: class `SESpecError(SEError)`; class `SESpecBaseUnreadable(SESpecError)`; class `SESpecContentsUnparsable(SESpecError)`; class `SESpecCoverageUnreadable(SESpecError)`; class `SESpecDateInvalid(SESpecError)`; class `SESpecFactsInvalid(SESpecError)`; class `SESpecFolderForeignFile(SESpecError)`; class `SESpecFolderInvalid(SESpecError)`; class `SESpecFolderMissing(SESpecError)`; class `SESpecIdRecordUnreadable(SESpecError)`; class `SESpecIdUnknown(SESpecError)`; class `SESpecInterfaceMissing(SESpecError)`; class `SESpecJournalMissing(SESpecError)`; class `SESpecKindCatalogUnreadable(SESpecError)`; class `SESpecKindUnknown(SESpecError)`; class `SESpecModuleOff(SESpecError)`; class `SESpecNavigationUnparsable(SESpecError)`; class `SESpecOwnerFolderMissing(SESpecError)`; class `SESpecOwnerInvalid(SESpecError)`; class `SESpecPageRequestInvalid(SESpecError)`; class `SESpecPageUnreadable(SESpecError)`; class `SESpecPageUnwritable(SESpecError)`; class `SESpecTemplateNoSection(SESpecError)`; class `SESpecTemplateSectionRemoved(SESpecError)`; class `SESpecTemplateSetUnreadable(SESpecError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- … 39 more line(s) left out: read the files above.

### T5.02

Commits on `origin/develop`: `a268f84c7` T5.02: Agent runs through each AI coding tool's headless mode.

- No Python or TypeScript source module: nothing to pin.

### T7.09

Commits on `origin/develop`: `715a8da67` T7.09: Screenshots of an existing application.

- `hscaffold.model.module.adoption.capture.enums`: class `ApplicationShotOutcome(StrEnum)`
- `hscaffold.model.module.adoption.capture.result.exception`: re-exports `SEApplicationShotResultInvalidAccount`, `SEApplicationShotResultInvalidCause`, `SEApplicationShotResultInvalidDevice`, `SEApplicationShotResultInvalidOutcome`, `SEApplicationShotResultInvalidPath`, `SEApplicationShotResultInvalidRoute`, `SEApplicationShotResultInvalidScreen`, `SEApplicationShotResultInvalidState`, `SEApplicationShotResultInvalidTheme`, `SEInvalidApplicationShotResultException`
- `hscaffold.model.module.adoption.capture.result.exception.application_shot_result_exceptions`: class `SEInvalidApplicationShotResultException(SEInvalidModelException)`; class `SEApplicationShotResultInvalidAccount(SEInvalidApplicationShotResultException)`; class `SEApplicationShotResultInvalidCause(SEInvalidApplicationShotResultException)`; class `SEApplicationShotResultInvalidDevice(SEInvalidApplicationShotResultException)`; class `SEApplicationShotResultInvalidOutcome(SEInvalidApplicationShotResultException)`; class `SEApplicationShotResultInvalidPath(SEInvalidApplicationShotResultException)`; class `SEApplicationShotResultInvalidRoute(SEInvalidApplicationShotResultException)`; class `SEApplicationShotResultInvalidScreen(SEInvalidApplicationShotResultException)`; class `SEApplicationShotResultInvalidState(SEInvalidApplicationShotResultException)`; class `SEApplicationShotResultInvalidTheme(SEInvalidApplicationShotResultException)`
- `hscaffold.model.module.adoption.capture.result.result`: class `ApplicationShotResult(BaseModel)`
  - `path: str`
  - `screen: str`
  - `route: str`
  - `state: str`
  - `account: Optional[str]`
  - `device: str`
  - `theme: str`
  - `outcome: ApplicationShotOutcome`
  - `cause: Optional[str]`
- `hscaffold.model.module.adoption.capture.shot.exception`: re-exports `SEApplicationShotInvalidAccount`, `SEApplicationShotInvalidDevice`, `SEApplicationShotInvalidInterface`, `SEApplicationShotInvalidPath`, `SEApplicationShotInvalidRoute`, `SEApplicationShotInvalidScreen`, `SEApplicationShotInvalidSources`, `SEApplicationShotInvalidState`, `SEApplicationShotInvalidTheme`, `SEInvalidApplicationShotException`
- `hscaffold.model.module.adoption.capture.shot.exception.application_shot_exceptions`: class `SEInvalidApplicationShotException(SEInvalidModelException)`; class `SEApplicationShotInvalidAccount(SEInvalidApplicationShotException)`; class `SEApplicationShotInvalidDevice(SEInvalidApplicationShotException)`; class `SEApplicationShotInvalidInterface(SEInvalidApplicationShotException)`; class `SEApplicationShotInvalidPath(SEInvalidApplicationShotException)`; class `SEApplicationShotInvalidRoute(SEInvalidApplicationShotException)`; class `SEApplicationShotInvalidScreen(SEInvalidApplicationShotException)`; class `SEApplicationShotInvalidSources(SEInvalidApplicationShotException)`; class `SEApplicationShotInvalidState(SEInvalidApplicationShotException)`; class `SEApplicationShotInvalidTheme(SEInvalidApplicationShotException)`
- `hscaffold.model.module.adoption.capture.shot.shot`: class `ApplicationShot(BaseModel)`
  - `SOURCES_PATTERN: ClassVar[str]`
  - `DRIVE_PATTERN: ClassVar[str]`
  - `path: str`
  - `screen: str`
  - `route: str`
  - `state: str`
  - `account: Optional[str]`
  - `interface: str`
  - `device: str`
  - `theme: str`
  - `sources: str`
- `hscaffold.model.module.adoption.capture.target.exception`: re-exports `SEApplicationTargetInvalidAccount`, `SEApplicationTargetInvalidInterface`, `SEApplicationTargetInvalidRoute`, `SEApplicationTargetInvalidScreen`, `SEApplicationTargetInvalidState`, `SEInvalidApplicationTargetException`
- `hscaffold.model.module.adoption.capture.target.exception.application_target_exceptions`: class `SEInvalidApplicationTargetException(SEInvalidModelException)`; class `SEApplicationTargetInvalidAccount(SEInvalidApplicationTargetException)`; class `SEApplicationTargetInvalidInterface(SEInvalidApplicationTargetException)`; class `SEApplicationTargetInvalidRoute(SEInvalidApplicationTargetException)`; class `SEApplicationTargetInvalidScreen(SEInvalidApplicationTargetException)`; class `SEApplicationTargetInvalidState(SEInvalidApplicationTargetException)`
- `hscaffold.model.module.adoption.capture.target.target`: class `ApplicationTarget(BaseModel)`
  - `screen: str`
  - `route: str`
  - `state: str`
  - `account: Optional[str]`
  - `interface: str`
- `hscaffold.model.module.adoption.step.enums`: class `AdoptStage(StrEnum)`
- `hscaffold.model.module.spec.screenshot.manifest.entry.entry`: class `ScreenshotEntry(BaseModel)`
  - `SOURCES_PATTERN: ClassVar[str]`
  - `DIGEST_PATTERN: ClassVar[str]`
  - `WIDTH_PX_MIN: ClassVar[int]`
  - `HEIGHT_PX_MIN: ClassVar[int]`
  - `path: str`
  - `screen: str`
  - `state: str`
  - `persona: Optional[str]`
  - `device: str`
  - `theme: str`
  - `sources: str`
  - `width_px: int`
  - `height_px: int`
  - `digest: str`
  - `browser: str`
  - `system: str`
  - `origin: CaptureOrigin`
  - `account: Optional[str]`
  - `route: Optional[str]`
- `hscaffold.model.module.spec.screenshot.manifest.entry.exception`: re-exports `SEInvalidScreenshotEntryException`, `SEScreenshotEntryInvalidAccount`, `SEScreenshotEntryInvalidBrowser`, `SEScreenshotEntryInvalidDevice`, `SEScreenshotEntryInvalidDigest`, `SEScreenshotEntryInvalidHeightPx`, `SEScreenshotEntryInvalidOrigin`, `SEScreenshotEntryInvalidPath`, `SEScreenshotEntryInvalidPersona`, `SEScreenshotEntryInvalidRoute`, `SEScreenshotEntryInvalidScreen`, `SEScreenshotEntryInvalidSources`, `SEScreenshotEntryInvalidState`, `SEScreenshotEntryInvalidSystem`, `SEScreenshotEntryInvalidTheme`, `SEScreenshotEntryInvalidWidthPx`
- `hscaffold.model.module.spec.screenshot.manifest.entry.exception.screenshot_entry_exceptions`: class `SEInvalidScreenshotEntryException(SEInvalidModelException)`; class `SEScreenshotEntryInvalidAccount(SEInvalidScreenshotEntryException)`; class `SEScreenshotEntryInvalidBrowser(SEInvalidScreenshotEntryException)`; class `SEScreenshotEntryInvalidDevice(SEInvalidScreenshotEntryException)`; class `SEScreenshotEntryInvalidDigest(SEInvalidScreenshotEntryException)`; class `SEScreenshotEntryInvalidHeightPx(SEInvalidScreenshotEntryException)`; class `SEScreenshotEntryInvalidOrigin(SEInvalidScreenshotEntryException)`; class `SEScreenshotEntryInvalidPath(SEInvalidScreenshotEntryException)`; class `SEScreenshotEntryInvalidPersona(SEInvalidScreenshotEntryException)`; class `SEScreenshotEntryInvalidRoute(SEInvalidScreenshotEntryException)`; class `SEScreenshotEntryInvalidScreen(SEInvalidScreenshotEntryException)`; class `SEScreenshotEntryInvalidSources(SEInvalidScreenshotEntryException)`; class `SEScreenshotEntryInvalidState(SEInvalidScreenshotEntryException)`; class `SEScreenshotEntryInvalidSystem(SEInvalidScreenshotEntryException)`; class `SEScreenshotEntryInvalidTheme(SEInvalidScreenshotEntryException)`; class `SEScreenshotEntryInvalidWidthPx(SEInvalidScreenshotEntryException)`
- `hscaffold.module.adoption.capture.account.account`: class `CaptureAccountGuard`
  - `TEST_KIND: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def refuse_real(self, accounts: Sequence[Tuple[str, Optional[str]]]) -> None`
- `hscaffold.module.adoption.capture.browser.browser`: class `ApplicationBrowserCapture(BrowserCapture)`
  - `REFUSED_ACTION: ClassVar[str]`
  - `DEFAULT_PORTS: ClassVar[Dict[str, int]]`
  - `REDIRECT_STATUSES: ClassVar[FrozenSet[int]]`
  - `REDIRECTS_MAX: ClassVar[int]`
  - `def __init__(self, requests: Sequence[CaptureRequest], base_url: str, executable: Optional[str]=None, limit: int=1, logger: Optional[Logger]=None) -> None`
  - `def capabilities(self) -> CaptureCapabilities`
  - `async def capture(self, request: CaptureRequest) -> CaptureResult`
- `hscaffold.module.adoption.capture.browser.factory.factory`: class `ApplicationBrowserCaptureFactory(RunnableFactory[ApplicationBrowserCapture])`
  - `def __init__(self, requests: Sequence[CaptureRequest], base_url: str, executable: Optional[str]=None, limit: int=1, logger: Optional[Logger]=None) -> None`
  - `def create(self) -> ApplicationBrowserCapture`
- `hscaffold.module.adoption.capture.exception`: re-exports `SEAdoptionCaptureError`, `SEAdoptionCaptureRealAccountError`, `SEAdoptionCaptureSourceError`
- `hscaffold.module.adoption.capture.exception.adoption_capture_errors`: class `SEAdoptionCaptureError(SEAdoptionError)`; class `SEAdoptionCaptureRealAccountError(SEAdoptionCaptureError)`; class `SEAdoptionCaptureSourceError(SEAdoptionCaptureError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.module.adoption.capture.plan.plan`: class `ApplicationShotPlan`
  - `OWNER: ClassVar[str]`
  - `SEPARATOR_PATTERN: ClassVar[str]`
  - `FALLBACK_STEM: ClassVar[str]`
  - `def __init__(self, screen: Optional[str]=None, device: Optional[str]=None, theme: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def stem(self, name: str) -> str`
  - `def sources(self, target: ApplicationTarget, device: DeviceConfig, theme: str, capture: CaptureConfig) -> str`
  - `def shots(self, targets: Sequence[ApplicationTarget], interfaces: Sequence[InterfaceConfig], folder: str, capture: CaptureConfig) -> List[ApplicationShot]`
- `hscaffold.module.adoption.capture.report.report`: class `ApplicationCaptureReport`
  - `ORIGIN: ClassVar[str]`
  - `LABELS: ClassVar[Dict[ApplicationShotOutcome, str]]`
  - `def __init__(self, console: TerminalConsole, logger: Optional[Logger]=None) -> None`
  - `def describe(self, result: ApplicationShotResult) -> str`
  - `def summary(self, results: Sequence[ApplicationShotResult]) -> str`
  - `def write_results(self, results: Sequence[ApplicationShotResult]) -> None`
- `hscaffold.module.adoption.capture.request.request`: class `ApplicationRequestBuilder`
  - `def __init__(self, root: Path, base_url: str, logger: Optional[Logger]=None) -> None`
  - `def target(self, route: str) -> str`
  - `def request(self, shot: ApplicationShot, interface: InterfaceConfig, capture: CaptureConfig) -> CaptureRequest`
- `hscaffold.module.adoption.capture.run.factory.factory`: class `ApplicationCaptureRunFactory(RunnableFactory[ApplicationCaptureRun])`
  - `def __init__(self, root: Path, folder: str, shots: Sequence[ApplicationShot], requests: Sequence[CaptureRequest], base_url: str, executable: Optional[str]=None, factory: Optional[RunnableFactory[Capture]]=None, logger: Optional[Logger]=None) -> None`
  - `def create(self) -> ApplicationCaptureRun`
- `hscaffold.module.adoption.capture.run.run`: class `ApplicationCaptureRun(AsyncRunnable)`
  - `STOPPED_CAUSE: ClassVar[str]`
  - `def __init__(self, root: Path, folder: str, shots: Sequence[ApplicationShot], requests: Sequence[CaptureRequest], base_url: str, executable: Optional[str]=None, factory: Optional[RunnableFactory[Capture]]=None, logger: Optional[Logger]=None) -> None`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`
- `hscaffold.module.adoption.capture.source.source`: class `CaptureSource`
  - `CONFIG_NAME: ClassVar[str]`
  - `def __init__(self, root: Path, logger: Optional[Logger]=None) -> None`
  - `def interfaces(self) -> List[InterfaceConfig]`
  - `def settings(self) -> CaptureConfig`
  - `def folder(self) -> str`
  - `def accounts(self) -> List[Tuple[str, Optional[str]]]`
  - `def base_url(self) -> str`
  - `def targets(self) -> List[ApplicationTarget]`
- `hscaffold.module.adoption.capture.step.step`: class `AdoptCaptureStep(AdoptStep)`
  - `STAGE: ClassVar[AdoptStage]`
  - `KILLED: ClassVar[str]`
  - `def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger]=None) -> None`
  - `async def perform(self) -> None`
