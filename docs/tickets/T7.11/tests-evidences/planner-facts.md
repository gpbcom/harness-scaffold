# 🧭 Planner facts: T7.11

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `bdee17bb6` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T5.26** (open): `src/hscaffold/extension/adapter/ai/open/__init__.py`, `src/hscaffold/extension/adapter/ai/open/agent/README.md`, `src/hscaffold/extension/adapter/ai/open/agent/__init__.py`, `src/hscaffold/extension/adapter/ai/open/agent/agent.py`, `tests/extension/adapter/ai/open/agent/stand_in_tool.py`, `tests/extension/adapter/ai/open/agent/test_command.py`, `tests/extension/adapter/ai/open/agent/test_contract.py`, `tests/extension/adapter/ai/open/agent/test_provider.py`
- **T6.08** (open): `docs/technical/adapters/github.md`, `src/hscaffold/command/README.md`, `src/hscaffold/command/hscaffold.py`, `src/hscaffold/command/whoami.py`, `src/hscaffold/core/config/README.md`, `src/hscaffold/core/config/file.py`, `src/hscaffold/core/config/people/__init__.py`, `src/hscaffold/core/config/people/account/__init__.py`, `src/hscaffold/core/config/people/account/account.py`, `src/hscaffold/core/config/people/exception/__init__.py`, `src/hscaffold/core/config/people/exception/people_errors.py`, `src/hscaffold/core/config/people/line/__init__.py`, `src/hscaffold/core/config/people/line/line.py`, `src/hscaffold/core/config/people/settings/__init__.py`, `src/hscaffold/core/config/people/settings/exception/__init__.py`, `src/hscaffold/core/config/people/settings/exception/personal_settings_errors.py`, `src/hscaffold/core/config/people/settings/settings.py`, `src/hscaffold/extension/adapter/git/bitbucket/README.md`, `src/hscaffold/extension/adapter/git/bitbucket/bitbucket.py`, `src/hscaffold/extension/adapter/git/github/README.md`, `src/hscaffold/extension/adapter/git/github/github.py`, `src/hscaffold/extension/adapter/git/gitlab/README.md`, `src/hscaffold/extension/adapter/git/gitlab/gitlab.py`, `src/hscaffold/extension/adapter/git/host.py`, `src/hscaffold/extension/adapter/git/plain/README.md`, `src/hscaffold/extension/adapter/git/plain/account/__init__.py`, `src/hscaffold/extension/adapter/git/plain/account/account.py`, `src/hscaffold/extension/adapter/git/plain/plain.py`, `src/hscaffold/model/core/config/README.md`, `src/hscaffold/model/core/config/harness/config/config.py`, `src/hscaffold/model/core/config/personal/__init__.py`, `src/hscaffold/model/core/config/personal/exception/__init__.py`, `src/hscaffold/model/core/config/personal/exception/personal_settings_exceptions.py`, `src/hscaffold/model/core/config/personal/settings.py`, `src/hscaffold/model/core/config/personal/team/__init__.py`, `src/hscaffold/model/core/config/personal/team/exception/__init__.py`, `src/hscaffold/model/core/config/personal/team/exception/personal_team_exceptions.py`, `src/hscaffold/model/core/config/personal/team/team.py`, `src/hscaffold/model/core/config/team/__init__.py`, `src/hscaffold/model/core/config/team/approver/__init__.py`, `src/hscaffold/model/core/config/team/approver/approver.py`, `src/hscaffold/model/core/config/team/approver/exception/__init__.py`, `src/hscaffold/model/core/config/team/approver/exception/team_approvers_exceptions.py`, `src/hscaffold/model/core/config/team/config.py`, `src/hscaffold/model/core/config/team/exception/__init__.py`, `src/hscaffold/model/core/config/team/exception/team_config_exceptions.py`, `src/hscaffold/model/core/config/team/person/__init__.py`, `src/hscaffold/model/core/config/team/person/exception/__init__.py`, `src/hscaffold/model/core/config/team/person/exception/team_person_exceptions.py`, `src/hscaffold/model/core/config/team/person/person.py`, `src/hscaffold/model/core/config/team/role/__init__.py`, `src/hscaffold/model/core/config/team/role/exception/__init__.py`, `src/hscaffold/model/core/config/team/role/exception/team_role_exceptions.py`, `src/hscaffold/model/core/config/team/role/role.py`, `src/hscaffold/model/module/lifecycle/README.md`, `src/hscaffold/model/module/lifecycle/doctor/check/enums.py`, `src/hscaffold/module/lifecycle/README.md`, `src/hscaffold/module/lifecycle/doctor/doctor.py`, `src/hscaffold/module/lifecycle/doctor/team/__init__.py`, `src/hscaffold/module/lifecycle/doctor/team/team.py`, `src/hscaffold/module/lifecycle/exception/__init__.py`, `src/hscaffold/module/lifecycle/exception/lifecycle_errors.py`, `src/hscaffold/module/lifecycle/identity/__init__.py`, `src/hscaffold/module/lifecycle/identity/identity.py`, `src/hscaffold/module/lifecycle/whoami/__init__.py`, `src/hscaffold/module/lifecycle/whoami/whoami.py`, `tests/command/test_whoami.py`, `tests/core/config/people/account/test_account.py`, `tests/core/config/people/exception/test_people_errors.py`, `tests/core/config/people/line/test_line.py`, `tests/core/config/people/settings/exception/test_personal_settings_errors.py`, `tests/core/config/people/settings/test_settings.py`, `tests/core/config/people/test_load.py`, `tests/extension/adapter/git/account/cassette/bitbucket-actor.yaml`, `tests/extension/adapter/git/account/cassette/gitlab-actor.yaml`, `tests/extension/adapter/git/account/ci_host.py`, `tests/extension/adapter/git/account/conftest.py`, `tests/extension/adapter/git/account/test_actor.py`, `tests/extension/adapter/git/account/test_host.py`, `tests/extension/adapter/git/account/test_plain.py`, `tests/model/core/config/harness/config/test_config.py`, `tests/model/core/config/personal/team/test_team.py`, `tests/model/core/config/personal/test_settings.py`, `tests/model/core/config/team/approver/test_approver.py`, `tests/model/core/config/team/person/test_person.py`, `tests/model/core/config/team/role/test_role.py`, `tests/model/core/config/team/test_config.py`, `tests/model/module/lifecycle/doctor/check/test_enums.py`, `tests/module/lifecycle/doctor/team/conftest.py`, `tests/module/lifecycle/doctor/team/helpers.py`, `tests/module/lifecycle/doctor/team/people_host.py`, `tests/module/lifecycle/doctor/team/test_people.py`, `tests/module/lifecycle/doctor/team/test_section.py`, `tests/module/lifecycle/doctor/team/test_user.py`, `tests/module/lifecycle/doctor/team/user/test_record.py`, `tests/module/lifecycle/doctor/team/user/test_user.py`, `tests/module/lifecycle/exception/test_lifecycle_errors.py`, `tests/module/lifecycle/identity/team_host.py`, `tests/module/lifecycle/identity/test_identity.py`, `tests/module/lifecycle/whoami/conftest.py`, `tests/module/lifecycle/whoami/helpers.py`, `tests/module/lifecycle/whoami/test_question.py`, `tests/module/lifecycle/whoami/test_statement.py`

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `docs/technical/adapters/github.md` | T6.08 |
| `pyproject.toml` | free |
| `src/hscaffold/README.md` | free |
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

The other 15 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/module/adoption/importer, tests/module/adoption/importer). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

- None: every such folder holds fewer than 4 Python files.

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T3.06

Commits on `origin/develop`: `af0e754ac` T3.06: Page creation with its next free ID.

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
  - `def __init__(self, roots: ScopeRoots, folder: Optional[str]=None, console: Optional[TerminalConsole]=None, report_format: SpecReportFormat=SpecReportFormat.TEXT, checks: Optional[Sequence[SemanticCheck]]=None, logger: Optional[Logger]=None) -> None`
  - `def read(self) -> SpecTree`
  - `def findings(self, tree: SpecTree, config: HarnessConfig) -> List[SpecFinding]`
  - `def write_report(self, page_count: int, kind_count: int, findings: Sequence[SpecFinding]) -> None`
  - `def write_json(self, findings: Sequence[SpecFinding], questions: Sequence[ClarificationQuestion]) -> None`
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

### T3.30

Commits on `origin/develop`: `1cc59a650` T3.30: Every write approved by the person, never into the engine's own repository.

- `hscaffold.extension.adapter.ai.claude.claude`: class `ClaudeCodeAdapter(AiToolAdapter[ClaudeCodeOutputReader])`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `EXECUTABLE: ClassVar[str]`
  - `CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]]`
  - `CATALOG_PROVIDER: ClassVar[Optional[str]]`
  - `REASONING_ARGUMENTS: ClassVar[Tuple[str, ...]]`
  - `TURN_ARGUMENTS: ClassVar[Tuple[str, ...]]`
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
  - `AGENT_NAMES: ClassVar[Tuple[str, ...]]`
  - `SKILL_NAMES: ClassVar[Tuple[str, ...]]`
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
  - `def scope_folder(self, scope: AiToolScope, project_root: Path, home_root: Path) -> Path`
  - `def file_in_force(self, kind: FileKind, name: str, project_root: Path, home_root: Path) -> Optional[Path]`
- `hscaffold.extension.adapter.ai.claude.hook.mapping`: class `ClaudeCodeHookMapping(HookMapping)`
  - `TOOL_ID: ClassVar[str]`
  - `WIRINGS: ClassVar[Dict[HookName, Tuple[str, Optional[str]]]]`
- `hscaffold.extension.adapter.ai.codex.hook.mapping`: class `CodexHookMapping(HookMapping)`
  - `TOOL_ID: ClassVar[str]`
  - `SHELL_EVENTS_ONLY: ClassVar[bool]`
  - `WIRINGS: ClassVar[Dict[HookName, Tuple[str, Optional[str]]]]`
  - `LACKS: ClassVar[Dict[HookName, Tuple[str, str]]]`
  - `STATUS_LINE_LACK: ClassVar[Optional[Tuple[str, str]]]`
- `hscaffold.extension.adapter.ai.cursor.hook.mapping`: class `CursorHookMapping(HookMapping)`
  - `TOOL_ID: ClassVar[str]`
  - `WIRINGS: ClassVar[Dict[HookName, Tuple[str, Optional[str]]]]`
  - `LACKS: ClassVar[Dict[HookName, Tuple[str, str]]]`
  - `STATUS_LINE_LACK: ClassVar[Optional[Tuple[str, str]]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
- `hscaffold.extension.adapter.ai.gemini.hook.mapping`: class `GeminiHookMapping(HookMapping)`
  - `TOOL_ID: ClassVar[str]`
  - `WIRINGS: ClassVar[Dict[HookName, Tuple[str, Optional[str]]]]`
  - `LACKS: ClassVar[Dict[HookName, Tuple[str, str]]]`
  - `STATUS_LINE_LACK: ClassVar[Optional[Tuple[str, str]]]`
- `hscaffold.extension.adapter.ai.hook`: class `HookMapping(ABC)`
  - `CONTRACT_VERSION: ClassVar[str]`
  - `REFUSAL_CODE: ClassVar[int]`
  - `TOOL_ID: ClassVar[str]`
  - `WIRINGS: ClassVar[Dict[HookName, Tuple[str, Optional[str]]]]`
  - `LACKS: ClassVar[Dict[HookName, Tuple[str, str]]]`
  - `STATUS_LINE_LACK: ClassVar[Optional[Tuple[str, str]]]`
  - `SHELL_EVENTS_ONLY: ClassVar[bool]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def hook_events(self) -> Dict[HookName, Union[HookWiring, Lack]]`
  - `def hook_lacks(self) -> List[Lack]`
  - `def read_event(self, name: HookName, raw: str, mode: HookMode=HookMode.LOCAL) -> HookEvent`
  - `def write_decision(self, decision: HookDecision) -> HookAnswer`
- `hscaffold.model.module.lifecycle.approval.change.change`: class `RequiredChange(BaseModel)`
  - `HARNESS_FOLDERS: ClassVar[Tuple[str, ...]]`
  - `file: ManagedFile`
  - `content: str`
  - `summary: str`
  - `caller: str`
  - `caller_kind: ChangeCaller`
- `hscaffold.model.module.lifecycle.approval.change.enums`: class `ChangeCaller(StrEnum)`
- `hscaffold.model.module.lifecycle.approval.change.exception`: re-exports `SEInvalidRequiredChangeException`, `SERequiredChangeInvalidCaller`, `SERequiredChangeInvalidCallerKind`, `SERequiredChangeInvalidContent`, `SERequiredChangeInvalidFile`, `SERequiredChangeInvalidSummary`, `SERequiredChangeOutsideHarness`
- `hscaffold.model.module.lifecycle.approval.change.exception.required_change_exceptions`: class `SEInvalidRequiredChangeException(SEInvalidModelException)`; class `SERequiredChangeInvalidCaller(SEInvalidRequiredChangeException)`; class `SERequiredChangeInvalidCallerKind(SEInvalidRequiredChangeException)`; class `SERequiredChangeInvalidContent(SEInvalidRequiredChangeException)`; class `SERequiredChangeInvalidFile(SEInvalidRequiredChangeException)`; class `SERequiredChangeInvalidSummary(SEInvalidRequiredChangeException)`; class `SERequiredChangeOutsideHarness(SEInvalidRequiredChangeException)`
- `hscaffold.model.module.lifecycle.approval.change.set.exception`: re-exports `SEInvalidRequiredChangeSetException`, `SERequiredChangeSetDuplicatePath`, `SERequiredChangeSetInvalidChanges`
- `hscaffold.model.module.lifecycle.approval.change.set.exception.required_change_set_exceptions`: class `SEInvalidRequiredChangeSetException(SEInvalidModelException)`; class `SERequiredChangeSetDuplicatePath(SEInvalidRequiredChangeSetException)`; class `SERequiredChangeSetInvalidChanges(SEInvalidRequiredChangeSetException)`
- `hscaffold.model.module.lifecycle.approval.change.set.set`: class `RequiredChangeSet(BaseModel)`
  - `changes: List[RequiredChange]`
  - `@property def paths(self) -> List[str]`
- `hscaffold.model.module.rule.hook.enums`: class `HookKind(StrEnum)`; class `HookMode(StrEnum)`; class `HookName(StrEnum)`; class `HookVerdict(StrEnum)`
- `hscaffold.model.module.rule.hook.event.event`: class `HookEvent(BaseModel)`
  - `name: HookName`
  - `tool: str`
  - `cwd: str`
  - `paths: List[str]`
  - `agent_id: Optional[str]`
  - `mode: HookMode`
  - `command: Optional[str]`
  - `tool_name: Optional[str]`
  - `@property def kind(self) -> HookKind`
- `hscaffold.module.lifecycle.approval.approval`: class `WriteApproval`
  - `YES_OPTION: ClassVar[str]`
  - `UNATTENDED: ClassVar[str]`
  - `DECLINED: ClassVar[str]`
  - `def __init__(self, console: TerminalConsole, assume_yes: bool=False, logger: Optional[Logger]=None) -> None`
  - `def confirm(self, question: str) -> ConfirmAnswer`
  - `def settle(self, answer: ConfirmAnswer, command: str) -> Optional[ExitCode]`
- `hscaffold.module.lifecycle.approval.change.change`: class `ChangeSetApproval`
  - `WRITE_QUESTION: ClassVar[str]`
  - `def __init__(self, root: Path, engine_version: str, command: str, assume_yes: bool=False, dry_run: bool=False, console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) -> None`
  - `def preview(self, changes: RequiredChangeSet) -> ChangePreview`
  - `def apply(self, changes: RequiredChangeSet) -> ExitCode`
- `hscaffold.module.lifecycle.approval.repository.repository`: class `OwnRepositoryGuard`
  - `PROJECT_NAME: ClassVar[str]`
  - `PROJECT_FILE: ClassVar[str]`
  - `CONFIG_FILE: ClassVar[str]`
  - `DOGFOODING_KEY: ClassVar[str]`
  - `REMOTE: ClassVar[str]`
  - `GIT_TIMEOUT_S: ClassVar[int]`
  - `def __init__(self, executable: str='git', logger: Optional[Logger]=None) -> None`
  - `def is_own(self, root: Path) -> bool`
  - `def dogfooding_on(self, root: Path) -> bool`
  - `def check(self, root: Path) -> None`
- `hscaffold.module.lifecycle.exception`: re-exports `SELifecycleBackupFailed`, `SELifecycleConfigRefused`, `SELifecycleDogfoodingOff`, `SELifecycleError`, `SELifecycleManifestUnreadable`, `SELifecyclePathOutsideScope`, `SELifecycleScopeMissing`
- `hscaffold.module.lifecycle.exception.lifecycle_errors`: class `SELifecycleError(SEError)`; class `SELifecycleBackupFailed(SELifecycleError)`; class `SELifecycleConfigRefused(SELifecycleError)`; class `SELifecycleDogfoodingOff(SELifecycleError)`; class `SELifecycleManifestUnreadable(SELifecycleError)`; class `SELifecyclePathOutsideScope(SELifecycleError)`; class `SELifecycleScopeMissing(SELifecycleError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.module.lifecycle.uninstall.uninstall`: class `Uninstall(LifecycleFlow)`
  - `COMMAND: ClassVar[str]`
  - `REMOVE_QUESTION: ClassVar[str]`
  - `REMOVE_EDITED_QUESTION: ClassVar[str]`
  - `MANAGED: ClassVar[str]`
  - `EDITED_BY_HAND: ClassVar[str]`
  - `def __init__(self, roots: ScopeRoots, scope: Optional[AiToolScope]=None, dry_run: bool=False, assume_yes: bool=False, purge_overrides: bool=False, console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) -> None`
  - `def uninstall(self) -> ExitCode`
- `hscaffold.module.lifecycle.upgrade.upgrade`: class `Upgrade(LifecycleFlow)`
  - `COMMAND: ClassVar[str]`
  - `WRITE_QUESTION: ClassVar[str]`
  - `REPLACE_QUESTION: ClassVar[str]`
  - `NO_TOOL: ClassVar[str]`
  - `UNATTENDED: ClassVar[str]`
  - `DECLINED: ClassVar[str]`
- … 23 more line(s) left out: read the files above.

### T3.37

Commits on `origin/develop`: `d54451eeb` T3.37: Change proposals as deltas, opt-in.

- `hscaffold.command.spec.change`: class `SpecChangeCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `NEW_HELP: ClassVar[str]`
  - `CHECK_HELP: ClassVar[str]`
  - `MERGE_HELP: ClassVar[str]`
  - `ARCHIVE_HELP: ClassVar[str]`
  - `TICKET_HELP: ClassVar[str]`
  - `FOLDER_HELP: ClassVar[str]`
  - `YES_HELP: ClassVar[str]`
  - `DRY_RUN_HELP: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def register(self, app: typer.Typer) -> None`
  - `def new(self, ctx: typer.Context, ticket: Annotated[str, typer.Argument(help=SpecChangeCommand.TICKET_HELP)], folder: Annotated[Optional[str], typer.Option('--folder', help=SpecChangeCommand.FOLDER_HELP)]=None) -> None`
  - `def check(self, ctx: typer.Context, ticket: Annotated[str, typer.Argument(help=SpecChangeCommand.TICKET_HELP)], folder: Annotated[Optional[str], typer.Option('--folder', help=SpecChangeCommand.FOLDER_HELP)]=None) -> None`
  - `def merge(self, ctx: typer.Context, ticket: Annotated[str, typer.Argument(help=SpecChangeCommand.TICKET_HELP)], folder: Annotated[Optional[str], typer.Option('--folder', help=SpecChangeCommand.FOLDER_HELP)]=None, assume_yes: Annotated[bool, typer.Option('--yes', help=SpecChangeCommand.YES_HELP)]=False, dry_run: Annotated[bool, typer.Option('--dry-run', help=SpecChangeCommand.DRY_RUN_HELP)]=False) -> None`
  - `def archive(self, ctx: typer.Context, ticket: Annotated[str, typer.Argument(help=SpecChangeCommand.TICKET_HELP)]) -> None`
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
- `hscaffold.model.core.config.spec.config`: class `SpecsConfig(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `OWNER_PATTERN: ClassVar[re.Pattern[str]]`
  - `UNSAFE_PATH: ClassVar[re.Pattern[str]]`
  - `owners: Dict[str, str]`
  - `retro: SpecsRetroConfig`
  - `change_format: SpecChangeFormat`
- `hscaffold.model.core.config.spec.enums`: class `SpecChangeFormat(StrEnum)`
- `hscaffold.model.core.config.spec.exception`: re-exports `SEInvalidSpecsConfigException`, `SESpecsConfigInvalidChangeFormat`, `SESpecsConfigInvalidOwners`, `SESpecsConfigInvalidRetro`
- `hscaffold.model.core.config.spec.exception.specs_config_exceptions`: class `SEInvalidSpecsConfigException(SEInvalidHarnessConfigException)`; class `SESpecsConfigInvalidChangeFormat(SEInvalidSpecsConfigException)`; class `SESpecsConfigInvalidOwners(SEInvalidSpecsConfigException)`; class `SESpecsConfigInvalidRetro(SEInvalidSpecsConfigException)`
- `hscaffold.model.module.spec.change.contradiction.contradiction`: class `SpecChangeContradiction(BaseModel)`
  - `LINE_MIN: ClassVar[int]`
  - `OTHER_LINE_MIN: ClassVar[int]`
  - `OPTIONS_MIN: ClassVar[int]`
  - `LINE_BREAKS: ClassVar[str]`
  - `page: str`
  - `line: int`
  - `other_page: str`
  - `other_line: int`
  - `finding: str`
  - `options: List[str]`
- `hscaffold.model.module.spec.change.contradiction.exception`: re-exports `SEInvalidSpecChangeContradictionException`, `SESpecChangeContradictionInvalidFinding`, `SESpecChangeContradictionInvalidLine`, `SESpecChangeContradictionInvalidOptions`, `SESpecChangeContradictionInvalidOtherLine`, `SESpecChangeContradictionInvalidOtherPage`, `SESpecChangeContradictionInvalidPage`
- `hscaffold.model.module.spec.change.contradiction.exception.spec_change_contradiction_exceptions`: class `SEInvalidSpecChangeContradictionException(SEInvalidModelException)`; class `SESpecChangeContradictionInvalidFinding(SEInvalidSpecChangeContradictionException)`; class `SESpecChangeContradictionInvalidLine(SEInvalidSpecChangeContradictionException)`; class `SESpecChangeContradictionInvalidOptions(SEInvalidSpecChangeContradictionException)`; class `SESpecChangeContradictionInvalidOtherLine(SEInvalidSpecChangeContradictionException)`; class `SESpecChangeContradictionInvalidOtherPage(SEInvalidSpecChangeContradictionException)`; class `SESpecChangeContradictionInvalidPage(SEInvalidSpecChangeContradictionException)`
- `hscaffold.model.module.spec.change.enums`: class `SpecChangeState(StrEnum)`
- `hscaffold.model.module.spec.change.item.exception`: re-exports `SEInvalidSpecChangeItemException`, `SESpecChangeItemInvalidId`, `SESpecChangeItemInvalidText`, `SESpecChangeItemNoHeading`
- `hscaffold.model.module.spec.change.item.exception.spec_change_item_exceptions`: class `SEInvalidSpecChangeItemException(SEInvalidModelException)`; class `SESpecChangeItemInvalidId(SEInvalidSpecChangeItemException)`; class `SESpecChangeItemInvalidText(SEInvalidSpecChangeItemException)`; class `SESpecChangeItemNoHeading(SEInvalidSpecChangeItemException)`
- `hscaffold.model.module.spec.change.item.item`: class `SpecChangeItem(BaseModel)`
  - `ID_PATTERN: ClassVar[str]`
  - `HEADING_START: ClassVar[str]`
  - `id: str`
  - `text: str`
  - `@property def heading(self) -> str`
  - `@property def title(self) -> str`
- `hscaffold.model.module.spec.change.proposal.exception`: re-exports `SEInvalidSpecChangeProposalException`, `SESpecChangeProposalDuplicateId`, `SESpecChangeProposalInvalidAdded`, `SESpecChangeProposalInvalidBase`, `SESpecChangeProposalInvalidMergedAt`, `SESpecChangeProposalInvalidModified`, `SESpecChangeProposalInvalidRemoved`, `SESpecChangeProposalInvalidState`, `SESpecChangeProposalInvalidTicket`, `SESpecChangeProposalNoItem`
- `hscaffold.model.module.spec.change.proposal.exception.spec_change_proposal_exceptions`: class `SEInvalidSpecChangeProposalException(SEInvalidModelException)`; class `SESpecChangeProposalDuplicateId(SEInvalidSpecChangeProposalException)`; class `SESpecChangeProposalInvalidAdded(SEInvalidSpecChangeProposalException)`; class `SESpecChangeProposalInvalidBase(SEInvalidSpecChangeProposalException)`; class `SESpecChangeProposalInvalidMergedAt(SEInvalidSpecChangeProposalException)`; class `SESpecChangeProposalInvalidModified(SEInvalidSpecChangeProposalException)`; class `SESpecChangeProposalInvalidRemoved(SEInvalidSpecChangeProposalException)`; class `SESpecChangeProposalInvalidState(SEInvalidSpecChangeProposalException)`; class `SESpecChangeProposalInvalidTicket(SEInvalidSpecChangeProposalException)`; class `SESpecChangeProposalNoItem(SEInvalidSpecChangeProposalException)`
- `hscaffold.model.module.spec.change.proposal.proposal`: class `SpecChangeProposal(BaseModel)`
  - `TICKET_PATTERN: ClassVar[str]`
  - `ticket: str`
  - `added: List[SpecChangeItem]`
  - `modified: List[SpecChangeItem]`
  - `removed: List[str]`
  - `state: SpecChangeState`
  - `merged_at: Optional[date]`
  - `base: Dict[str, str]`
- `hscaffold.module.spec.change.archive.archive`: class `SpecChangeArchive(SpecChangeFlow)`
  - `def __init__(self, roots: ScopeRoots, folder: Optional[str]=None, console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) -> None`
  - `def archive(self, ticket: str) -> ExitCode`
- `hscaffold.module.spec.change.check.check`: class `SpecChangeCheck(SpecChangeFlow)`
  - `WARNING_LABEL: ClassVar[str]`
  - `INDENT: ClassVar[str]`
  - `def __init__(self, roots: ScopeRoots, folder: Optional[str]=None, console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) -> None`
  - `def judge(self, ticket: str) -> bool`
  - `def check(self, ticket: str) -> ExitCode`
- `hscaffold.module.spec.change.contradiction.search`: class `SpecChangeContradictionSearch`
  - `SHARED_IDS_MIN: ClassVar[int]`
  - `LINE: ClassVar[str]`
  - `MEASURE: ClassVar[str]`
  - `PERCENT: ClassVar[str]`
  - `PLURAL: ClassVar[str]`
  - `JOINING: ClassVar[Tuple[str, ...]]`
  - `OPTIONS: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def search(self, tree: SpecTree, changed: Sequence[Path]) -> List[SpecChangeContradiction]`
- `hscaffold.module.spec.change.creation.creation`: class `SpecChangeCreation(SpecChangeFlow)`
  - `def __init__(self, roots: ScopeRoots, folder: Optional[str]=None, console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) -> None`
  - `def new(self, ticket: str) -> ExitCode`
- `hscaffold.module.spec.change.exception`: re-exports `SESpecChangeError`, `SESpecChangeFormatOff`, `SESpecChangeNotMerged`, `SESpecChangeNotOpen`, `SESpecChangeProposalExists`, `SESpecChangeProposalInvalid`, `SESpecChangeProposalMissing`, `SESpecChangeTicketInvalid`
- `hscaffold.module.spec.change.exception.spec_change_errors`: class `SESpecChangeError(SESpecError)`; class `SESpecChangeFormatOff(SESpecChangeError)`; class `SESpecChangeNotMerged(SESpecChangeError)`; class `SESpecChangeNotOpen(SESpecChangeError)`; class `SESpecChangeProposalExists(SESpecChangeError)`; class `SESpecChangeProposalInvalid(SESpecChangeError)`; class `SESpecChangeProposalMissing(SESpecChangeError)`; class `SESpecChangeTicketInvalid(SESpecChangeError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.module.spec.change.flow`: class `SpecChangeFlow(SpecFlow)`
  - `CHANGE_KEY: ClassVar[str]`
  - `CHANGES_FOLDER: ClassVar[str]`
  - `ARCHIVE_FOLDER: ClassVar[str]`
  - `SUFFIX: ClassVar[str]`
  - `def __init__(self, roots: ScopeRoots, folder: Optional[str]=None, console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) -> None`
  - `def proposal_path(self, ticket: str) -> Path`
  - `def archive_path(self, ticket: str) -> Path`
- `hscaffold.module.spec.change.merge.merge`: class `SpecChangeMerge(SpecChangeFlow)`
  - `YES_OPTION: ClassVar[str]`
  - `BOTH_QUESTION: ClassVar[str]`
  - `MERGE_QUESTION: ClassVar[str]`
  - `STALE_LINE: ClassVar[str]`
  - `STALE_ADVICE: ClassVar[str]`
  - `LIVING_TITLE: ClassVar[str]`
  - `PROPOSED_TITLE: ClassVar[str]`
  - `DECLINED: ClassVar[str]`
  - `UNATTENDED: ClassVar[str]`
  - `CHANGED_LINE: ClassVar[str]`
  - `ARCHIVE_ADVICE: ClassVar[str]`
  - `def __init__(self, roots: ScopeRoots, folder: Optional[str]=None, assume_yes: bool=False, dry_run: bool=False, console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) -> None`
  - `def merge(self, ticket: str) -> ExitCode`
- `hscaffold.module.spec.change.merge.preview.preview`: class `SpecChangePreview(TerminalView[List[FileChange]])`
  - `LINES: ClassVar[Dict[ChangeKind, LineKind]]`
  - `def __init__(self, console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) -> None`
  - `def display(self, shown: List[FileChange]) -> None`
- `hscaffold.module.spec.change.page.page`: class `SpecChangePage`
  - `WITHDRAWN: ClassVar[str]`
  - `LINE_END: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def body(self, document: SpecDocument) -> str`
  - `def digest(self, document: SpecDocument) -> str`
  - `def replaced(self, document: SpecDocument, item: SpecChangeItem) -> str`
  - `def withdrawn(self, document: SpecDocument) -> str`
  - `def relabelled(self, text: str, file_name: str, label: str) -> str`
- `hscaffold.module.spec.change.plan.plan`: class `SpecChangePlan`
- … 82 more line(s) left out: read the files above.

### T7.01

Commits on `origin/develop`: `51a22aed4` T7.01: Scan of an existing project.

- `hscaffold.command.adoption.adopt`: class `AdoptCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `SCAN_ONLY_HELP: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def adopt(self, ctx: typer.Context, scan_only: Annotated[bool, typer.Option('--scan-only', help=AdoptCommand.SCAN_ONLY_HELP)]=False) -> None`
- `hscaffold.command.hscaffold`: class `HscaffoldCommand`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `VERSION_HELP: ClassVar[str]`
  - `def __init__(self, version: Optional[PackageVersion]=None, probe: Optional[ModeProbe]=None, telemetry: Optional[Telemetry]=None, logger: Optional[Logger]=None) -> None`
  - `def application(self) -> typer.Typer`
  - `def main() -> None`
- `hscaffold.extension.adapter.git.bitbucket.bitbucket`: class `BitbucketAdapter(GitHostAdapter)`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `REMOTE_HOSTS: ClassVar[Tuple[str, ...]]`
  - `CI_PATHS: ClassVar[Tuple[str, ...]]`
  - `PIPELINE_PATH: ClassVar[str]`
  - `PIPELINE_TEMPLATE: ClassVar[str]`
  - `CAPABILITIES: ClassVar[FrozenSet[GitHostCapability]]`
  - `REASONS: ClassVar[Dict[str, str]]`
  - `INSTEAD: ClassVar[Dict[str, str]]`
  - `def __init__(self, config: GitConfig, caller: GitCaller=GitCaller.AGENT, api: Optional[BitbucketApi]=None, logger: Optional[Logger]=None) -> None`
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
  - `def milestones(self) -> Union[List[str], Degradation]`
  - `def close_milestone(self, name: str) -> Optional[Degradation]`
  - `def create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]`
  - `def issue_form_files(self) -> Union[List[PipelineFile], Degradation]`
  - `def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]`
  - `def follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]`
- `hscaffold.extension.adapter.git.github.github`: class `GitHubAdapter(GitHostAdapter)`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `REMOTE_HOSTS: ClassVar[Tuple[str, ...]]`
  - `CI_PATHS: ClassVar[Tuple[str, ...]]`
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
  - `def milestones(self) -> Union[List[str], Degradation]`
  - `def close_milestone(self, name: str) -> Optional[Degradation]`
  - `def create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]`
  - `def issue_form_files(self) -> Union[List[PipelineFile], Degradation]`
  - `def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]`
  - `def follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]`
- `hscaffold.extension.adapter.git.gitlab.gitlab`: class `GitLabAdapter(GitHostAdapter)`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `REMOTE_HOSTS: ClassVar[Tuple[str, ...]]`
  - `CI_PATHS: ClassVar[Tuple[str, ...]]`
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
  - `def milestones(self) -> Union[List[str], Degradation]`
  - `def close_milestone(self, name: str) -> Optional[Degradation]`
  - `def create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]`
  - `def issue_form_files(self) -> Union[List[PipelineFile], Degradation]`
  - `def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]`
  - `def follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]`
- `hscaffold.extension.adapter.git.host`: class `GitHostAdapter(ABC)`
  - `INTERFACE_VERSION: ClassVar[str]`
  - `ID: ClassVar[str]`
  - `CAPABILITIES: ClassVar[FrozenSet[GitHostCapability]]`
  - `OPERATIONS: ClassVar[Tuple[str, ...]]`
  - `RESERVED_OPERATIONS: ClassVar[Tuple[str, ...]]`
  - `LONG_LIVED_OPERATIONS: ClassVar[Tuple[str, ...]]`
  - `CAPABILITY_OPERATIONS: ClassVar[Dict[GitHostCapability, Tuple[str, ...]]]`
  - `CONTRACT: ClassVar[RegistryContract]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `REMOTE_HOSTS: ClassVar[Tuple[str, ...]]`
  - `CI_PATHS: ClassVar[Tuple[str, ...]]`
  - `GIT_REMOTE: ClassVar[str]`
  - `GIT_EXECUTABLE: ClassVar[str]`
  - `GIT_TIMEOUT_S: ClassVar[int]`
  - `def __init__(self, config: GitConfig, caller: GitCaller=GitCaller.AGENT, logger: Optional[Logger]=None) -> None`
  - `def describe(self) -> GitHostDescription`
  - `def claims_remote(self, host: str) -> bool`
  - `def ci_files(self, root: Path) -> List[Path]`
  - `def reserved_operations(self) -> List[str]`
  - `def agent_operations(self) -> List[str]`
  - `def long_lived_branches(self) -> List[str]`
  - `def check_caller(self, operation: str) -> None`
  - `def check_branch(self, operation: str, branch: str) -> None`
  - `def degrade(self, operation: str, reason: str, instead: str, off: bool=False) -> Degradation`
  - `def push_branch(self, branch: str) -> Union[GitBranch, Degradation]`
  - `def delete_branch(self, name: str) -> Optional[Degradation]`
  - `def merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]`
  - `def set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]`
  - `def start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]`
  - `def create_release(self, tag: str, notes: str) -> Optional[Degradation]`
  - `def check_access(self) -> Union[GitAccess, Degradation]`
- … 244 more line(s) left out: read the files above.
