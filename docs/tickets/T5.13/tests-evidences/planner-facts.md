# 🧭 Planner facts: T5.13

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

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/command/spec/generate.py, src/hscaffold/module/spec/generation, tests/module/spec/generation). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

- None: every such folder holds fewer than 4 Python files.

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T3.05

Commits on `origin/develop`: `a4c351b05` T3.05: Specifications folder from the templates.

- No Python or TypeScript source module: nothing to pin.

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

### T5.05

Commits on `origin/develop`: `233f46391` T5.05: Progress report every two minutes.

- No Python or TypeScript source module: nothing to pin.

### T5.30

Commits on `origin/develop`: `555b7c75a` T5.30: the icon test checks the document templates, and the mock-up brief for an AI tool keeps no icon; `e7d09dca0` T5.30: The icons of every generated document, from one list.

- `hscaffold.model.module.document.catalog.catalog`: class `DocumentIconCatalog(BaseModel)`
  - `icons: List[DocumentIcon]`
- `hscaffold.model.module.document.catalog.exception`: re-exports `SEDocumentIconCatalogDuplicateIcon`, `SEDocumentIconCatalogDuplicateName`, `SEDocumentIconCatalogInvalidIcons`, `SEInvalidDocumentIconCatalogException`
- `hscaffold.model.module.document.catalog.exception.document_icon_catalog_exceptions`: class `SEInvalidDocumentIconCatalogException(SEInvalidModelException)`; class `SEDocumentIconCatalogDuplicateIcon(SEInvalidDocumentIconCatalogException)`; class `SEDocumentIconCatalogDuplicateName(SEInvalidDocumentIconCatalogException)`; class `SEDocumentIconCatalogInvalidIcons(SEInvalidDocumentIconCatalogException)`
- `hscaffold.model.module.document.icon.enums`: class `DocumentIconGroup(StrEnum)`
- `hscaffold.model.module.document.icon.exception`: re-exports `SEDocumentIconInvalidGroup`, `SEDocumentIconInvalidIcon`, `SEDocumentIconInvalidName`, `SEDocumentIconInvalidWords`, `SEInvalidDocumentIconException`
- `hscaffold.model.module.document.icon.exception.document_icon_exceptions`: class `SEInvalidDocumentIconException(SEInvalidModelException)`; class `SEDocumentIconInvalidGroup(SEInvalidDocumentIconException)`; class `SEDocumentIconInvalidIcon(SEInvalidDocumentIconException)`; class `SEDocumentIconInvalidName(SEInvalidDocumentIconException)`; class `SEDocumentIconInvalidWords(SEInvalidDocumentIconException)`
- `hscaffold.model.module.document.icon.icon`: class `DocumentIcon(BaseModel)`
  - `NAME_PATTERN: ClassVar[str]`
  - `name: str`
  - `group: DocumentIconGroup`
  - `icon: str`
  - `words: List[str]`
- `hscaffold.module.document.exception`: re-exports `SEDocumentError`, `SEDocumentIconListInvalid`, `SEDocumentIconListUnreadable`, `SEDocumentIconUnknown`, `SEDocumentIconWordUnknown`
- `hscaffold.module.document.exception.document_errors`: class `SEDocumentError(SEError)`; class `SEDocumentIconListInvalid(SEDocumentError)`; class `SEDocumentIconListUnreadable(SEDocumentError)`; class `SEDocumentIconUnknown(SEDocumentError)`; class `SEDocumentIconWordUnknown(SEDocumentError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.module.document.heading.heading`: class `DocumentHeading`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def words(self, line: str) -> str`
  - `def same(self, left: str, right: str) -> bool`
- `hscaffold.module.document.icon.icon`: class `DocumentIcons`
  - `SECTION: ClassVar[str]`
  - `LIST_KEY: ClassVar[str]`
  - `ICON_PATTERN: ClassVar[Pattern[str]]`
  - `BADGE_PATTERN: ClassVar[Pattern[str]]`
  - `LEGEND_PLACEHOLDER: ClassVar[str]`
  - `def __init__(self, catalog: Optional[DocumentIconCatalog]=None, app_config: Optional[AppConfigFile]=None, logger: Optional[Logger]=None) -> None`
  - `def catalog(self) -> DocumentIconCatalog`
  - `def entry(self, name: str) -> DocumentIcon`
  - `def icon(self, name: str) -> str`
  - `def word(self, name: str) -> str`
  - `def badge(self, name: str, word: Optional[str]=None) -> str`
  - `def heading(self, level: int, name: str, text: str) -> str`
  - `def every_icon(self) -> List[str]`
  - `def fill(self, text: str) -> str`
- `hscaffold.module.document.legend.legend`: class `DocumentIconLegend`
  - `GROUP_TITLES: ClassVar[Dict[DocumentIconGroup, str]]`
  - `GROUP_ORDER: ClassVar[List[DocumentIconGroup]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def render(self, catalog: DocumentIconCatalog) -> str`
- `hscaffold.module.rule.index.page.page`: class `RulePageFile`
  - `PARTS: ClassVar[Tuple[str, ...]]`
  - `PART_ENTRIES: ClassVar[Tuple[str, ...]]`
  - `SUFFIX: ClassVar[str]`
  - `DEFINITION_SUFFIX: ClassVar[str]`
  - `def __init__(self, text: Optional[TextFile]=None, icons: Optional[DocumentIcons]=None, logger: Optional[Logger]=None) -> None`
  - `def page_path(self, folder: Path, rule_id: str) -> Path`
  - `def definition_path(self, pages_dir: Path, rule_id: str) -> Path`
  - `def render_page(self, page: RulePage) -> str`
  - `def render_definition(self, definition: RuleDefinition) -> str`
  - `def missing_parts(self, text: str) -> List[str]`
  - `def ids(self, folder: Path) -> List[str]`
  - `def add(self, path: Path, page: RulePage) -> bool`
  - `def read_definition(self, path: Path) -> Optional[RuleDefinition]`
- `hscaffold.module.spec.change.page.page`: class `SpecChangePage`
  - `WITHDRAWN: ClassVar[str]`
  - `LINE_END: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def body(self, document: SpecDocument) -> str`
  - `def digest(self, document: SpecDocument) -> str`
  - `def replaced(self, document: SpecDocument, item: SpecChangeItem) -> str`
  - `def withdrawn(self, document: SpecDocument) -> str`
  - `def relabelled(self, text: str, file_name: str, label: str) -> str`
- `hscaffold.module.spec.change.readme.readme`: class `SpecChangeReadme`
  - `WITHDRAWN: ClassVar[str]`
  - `LABEL: ClassVar[str]`
  - `ID_CELL: ClassVar[int]`
  - `TITLE_CELL: ClassVar[int]`
  - `STATUS_CELL: ClassVar[int]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def withdrawn(self, text: str, spec_id: str) -> str`
  - `def retitled(self, text: str, spec_id: str, title: str) -> str`
- `hscaffold.module.spec.check.structure.page.flowchart`: class `SpecFlowchartCheck(StructuralCheck)`
  - `NAME: ClassVar[SpecCheckName]`
  - `KINDS: ClassVar[Tuple[str, ...]]`
  - `FLOWCHART_OPENINGS: ClassVar[Tuple[str, ...]]`
  - `SEQUENCE_OPENING: ClassVar[str]`
  - `FLOWCHART_MESSAGE: ClassVar[str]`
  - `SEQUENCE_MESSAGE: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def check(self, tree: SpecTree) -> List[SpecFinding]`
- `hscaffold.module.spec.check.structure.page.navigation`: class `SpecNavigationCheck(StructuralCheck)`
  - `NAME: ClassVar[SpecCheckName]`
  - `SCHEME: ClassVar[str]`
  - `SELECTOR: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def check(self, tree: SpecTree) -> List[SpecFinding]`
- `hscaffold.module.spec.check.structure.page.section`: class `SpecSectionCheck(StructuralCheck)`
  - `NAME: ClassVar[SpecCheckName]`
  - `COMMENT: ClassVar[str]`
  - `HEADING: ClassVar[str]`
  - `FENCE: ClassVar[str]`
  - `PREFIX: ClassVar[str]`
  - `def __init__(self, templates: Dict[str, List[str]], alternatives: Optional[Dict[str, List[List[str]]]]=None, logger: Optional[Logger]=None) -> None`
  - `def check(self, tree: SpecTree) -> List[SpecFinding]`
- `hscaffold.module.spec.clarification.report.report`: class `ClarificationReport`
  - `ICON_ENTRY: ClassVar[str]`
  - `WIDTH_COLS_MIN: ClassVar[int]`
  - `INDENT: ClassVar[str]`
  - `WARNING_INDENT: ClassVar[str]`
  - `PLAIN_LABEL: ClassVar[str]`
  - `def __init__(self, console: TerminalConsole, icons: Optional[DocumentIcons]=None, logger: Optional[Logger]=None) -> None`
  - `def write_list(self, questions: Sequence[ClarificationQuestion], failure_count: int) -> None`
  - `def write_question(self, question: ClarificationQuestion, number: int, count: int) -> None`
  - `def write_warnings(self, questions: Sequence[ClarificationQuestion]) -> None`
  - `def write_edit(self, edit: ClarificationEdit, lines: Sequence[str]) -> None`
  - `def write_notice(self, text: str) -> None`
  - `def write_summary(self, questions: Sequence[ClarificationQuestion], code: ExitCode) -> None`
- `hscaffold.module.spec.coverage.drawing.drawing`: class `SpecPageDrawing(SpecFlow)`
  - `STATUS: ClassVar[str]`
  - `PROPOSED: ClassVar[str]`
  - `RULE: ClassVar[str]`
  - `MERMAID: ClassVar[str]`
  - `def __init__(self, roots: ScopeRoots, folder: Optional[str]=None, console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) -> None`
  - `def new(self, kind: str, owner: Optional[str], title: str, facts: Optional[str]=None) -> ExitCode`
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
- `hscaffold.module.spec.page.navigation.navigation`: class `SpecPageNavigation`
  - `SEPARATOR: ClassVar[str]`
  - `FOOTER_SEPARATOR: ClassVar[str]`
  - `UP: ClassVar[str]`
  - `UP_LINK: ClassVar[str]`
  - `PREVIOUS_ENTRY: ClassVar[str]`
  - `UP_ENTRY: ClassVar[str]`
  - `NEXT_ENTRY: ClassVar[str]`
  - `RULE: ClassVar[str]`
  - `HEADING: ClassVar[str]`
  - `CONTENTS: ClassVar[str]`
  - `TABLE_HEADER: ClassVar[str]`
  - `TABLE_RULE: ClassVar[str]`
  - `ROW_STATUS_ENTRY: ClassVar[str]`
  - `ROW_CELLS: ClassVar[int]`
  - `def __init__(self, icons: Optional[DocumentIcons]=None, logger: Optional[Logger]=None) -> None`
  - `def breadcrumb(self, specs_root: Path, folder: Path, last: str) -> str`
- … 122 more line(s) left out: read the files above.
