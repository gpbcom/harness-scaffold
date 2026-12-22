# 🧭 Planner facts: T3.11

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

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/command/spec/screenshots.py, src/hscaffold/module/spec/screenshot, tests/module/spec/screenshot). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

- None: every such folder holds fewer than 4 Python files.

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T2.03

Commits on `origin/develop`: `d53fd4947` T2.03: TypeScript pack: pnpm, Vite, ESLint, Prettier, Vitest, Playwright.

- No Python or TypeScript source module: nothing to pin.

### T3.10

Commits on `origin/develop`: `f26036050` T3.10: keep the QA and wording text of the READMEs that develop added; `7e487a0d6` T3.10: HTML mock-ups of every screen state from the screen, entity and persona specifications.

- `hscaffold.command.spec.mockups`: class `SpecMockupsCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `MOCKUPS_HELP: ClassVar[str]`
  - `SCREEN_HELP: ClassVar[str]`
  - `STATE_HELP: ClassVar[str]`
  - `PERSONA_HELP: ClassVar[str]`
  - `INTERFACE_HELP: ClassVar[str]`
  - `FORCE_HELP: ClassVar[str]`
  - `FORMAT_HELP: ClassVar[str]`
  - `FOLDER_HELP: ClassVar[str]`
  - `def __init__(self, version: Optional[PackageVersion]=None, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def register(self, app: typer.Typer) -> None`
  - `def mockups(self, ctx: typer.Context, screen: Annotated[Optional[str], typer.Option('--screen', help=SpecMockupsCommand.SCREEN_HELP)]=None, state: Annotated[Optional[str], typer.Option('--state', help=SpecMockupsCommand.STATE_HELP)]=None, persona: Annotated[Optional[str], typer.Option('--persona', help=SpecMockupsCommand.PERSONA_HELP)]=None, interface: Annotated[Optional[str], typer.Option('--interface', help=SpecMockupsCommand.INTERFACE_HELP)]=None, force: Annotated[bool, typer.Option('--force', help=SpecMockupsCommand.FORCE_HELP)]=False, report_format: Annotated[MockupReportFormat, typer.Option('--format', help=SpecMockupsCommand.FORMAT_HELP)]=MockupReportFormat.TEXT, folder: Annotated[Optional[str], typer.Option('--folder', help=SpecMockupsCommand.FOLDER_HELP)]=None) -> None`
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
- `hscaffold.model.module.spec.mockup.enums`: class `MockupOutcome(StrEnum)`; class `MockupReportFormat(StrEnum)`
- `hscaffold.model.module.spec.mockup.exception`: re-exports `SEInvalidMockupException`, `SEMockupInvalidDevice`, `SEMockupInvalidGeneratedBy`, `SEMockupInvalidInterface`, `SEMockupInvalidPath`, `SEMockupInvalidPersona`, `SEMockupInvalidScreen`, `SEMockupInvalidSources`, `SEMockupInvalidState`
- `hscaffold.model.module.spec.mockup.exception.mockup_exceptions`: class `SEInvalidMockupException(SEInvalidModelException)`; class `SEMockupInvalidDevice(SEInvalidMockupException)`; class `SEMockupInvalidGeneratedBy(SEInvalidMockupException)`; class `SEMockupInvalidInterface(SEInvalidMockupException)`; class `SEMockupInvalidPath(SEInvalidMockupException)`; class `SEMockupInvalidPersona(SEInvalidMockupException)`; class `SEMockupInvalidScreen(SEInvalidMockupException)`; class `SEMockupInvalidSources(SEInvalidMockupException)`; class `SEMockupInvalidState(SEInvalidMockupException)`
- `hscaffold.model.module.spec.mockup.mockup`: class `Mockup(BaseModel)`
  - `SCREEN_PATTERN: ClassVar[str]`
  - `WORD_PATTERN: ClassVar[str]`
  - `PERSONA_PATTERN: ClassVar[str]`
  - `SOURCES_PATTERN: ClassVar[str]`
  - `DRIVE_PATTERN: ClassVar[str]`
  - `path: str`
  - `screen: str`
  - `state: str`
  - `interface: str`
  - `device: str`
  - `persona: Optional[str]`
  - `sources: str`
  - `generated_by: str`
- `hscaffold.model.module.spec.mockup.privacy.enums`: class `PrivacyKind(StrEnum)`
- `hscaffold.model.module.spec.mockup.privacy.exception`: re-exports `SEInvalidMockupPrivacyException`, `SEMockupPrivacyInvalidFictionalPhonePrefixes`, `SEMockupPrivacyInvalidReservedDomains`, `SEMockupPrivacyInvalidReservedTlds`
- `hscaffold.model.module.spec.mockup.privacy.exception.mockup_privacy_exceptions`: class `SEInvalidMockupPrivacyException(SEInvalidModelException)`; class `SEMockupPrivacyInvalidFictionalPhonePrefixes(SEInvalidMockupPrivacyException)`; class `SEMockupPrivacyInvalidReservedDomains(SEInvalidMockupPrivacyException)`; class `SEMockupPrivacyInvalidReservedTlds(SEInvalidMockupPrivacyException)`
- `hscaffold.model.module.spec.mockup.privacy.finding.exception`: re-exports `SEInvalidPrivacyFindingException`, `SEPrivacyFindingInvalidKind`, `SEPrivacyFindingInvalidText`
- `hscaffold.model.module.spec.mockup.privacy.finding.exception.privacy_finding_exceptions`: class `SEInvalidPrivacyFindingException(SEInvalidModelException)`; class `SEPrivacyFindingInvalidKind(SEInvalidPrivacyFindingException)`; class `SEPrivacyFindingInvalidText(SEInvalidPrivacyFindingException)`
- `hscaffold.model.module.spec.mockup.privacy.finding.finding`: class `PrivacyFinding(BaseModel)`
  - `kind: PrivacyKind`
  - `text: str`
- `hscaffold.model.module.spec.mockup.privacy.privacy`: class `MockupPrivacy(BaseModel)`
  - `DOMAIN_PATTERN: ClassVar[Pattern[str]]`
  - `TLD_PATTERN: ClassVar[Pattern[str]]`
  - `DIGITS_PATTERN: ClassVar[Pattern[str]]`
  - `reserved_domains: List[str]`
  - `reserved_tlds: List[str]`
  - `fictional_phone_prefixes: List[str]`
- `hscaffold.model.module.spec.mockup.render.exception`: re-exports `SEInvalidMockupRenderException`, `SEMockupRenderInvalidBlockedRequests`, `SEMockupRenderInvalidConsoleErrors`, `SEMockupRenderInvalidFailedRequests`, `SEMockupRenderInvalidPath`
- `hscaffold.model.module.spec.mockup.render.exception.mockup_render_exceptions`: class `SEInvalidMockupRenderException(SEInvalidModelException)`; class `SEMockupRenderInvalidBlockedRequests(SEInvalidMockupRenderException)`; class `SEMockupRenderInvalidConsoleErrors(SEInvalidMockupRenderException)`; class `SEMockupRenderInvalidFailedRequests(SEInvalidMockupRenderException)`; class `SEMockupRenderInvalidPath(SEInvalidMockupRenderException)`
- `hscaffold.model.module.spec.mockup.render.render`: class `MockupRender(BaseModel)`
  - `path: str`
  - `console_errors: List[str]`
  - `failed_requests: List[str]`
  - `blocked_requests: List[str]`
  - `@property def is_clean(self) -> bool`
- `hscaffold.model.module.spec.mockup.result.exception`: re-exports `SEInvalidMockupResultException`, `SEMockupResultInvalidDevice`, `SEMockupResultInvalidMessage`, `SEMockupResultInvalidOutcome`, `SEMockupResultInvalidPath`, `SEMockupResultInvalidPersona`, `SEMockupResultInvalidScreen`, `SEMockupResultInvalidState`
- `hscaffold.model.module.spec.mockup.result.exception.mockup_result_exceptions`: class `SEInvalidMockupResultException(SEInvalidModelException)`; class `SEMockupResultInvalidDevice(SEInvalidMockupResultException)`; class `SEMockupResultInvalidMessage(SEInvalidMockupResultException)`; class `SEMockupResultInvalidOutcome(SEInvalidMockupResultException)`; class `SEMockupResultInvalidPath(SEInvalidMockupResultException)`; class `SEMockupResultInvalidPersona(SEInvalidMockupResultException)`; class `SEMockupResultInvalidScreen(SEInvalidMockupResultException)`; class `SEMockupResultInvalidState(SEInvalidMockupResultException)`
- `hscaffold.model.module.spec.mockup.result.result`: class `MockupResult(BaseModel)`
  - `path: str`
  - `screen: str`
  - `state: str`
  - `device: str`
  - `persona: Optional[str]`
  - `outcome: MockupOutcome`
  - `message: Optional[str]`
- `hscaffold.model.module.spec.mockup.state.exception`: re-exports `SEInvalidScreenStateException`, `SEScreenStateInvalidDevices`, `SEScreenStateInvalidEntities`, `SEScreenStateInvalidImages`, `SEScreenStateInvalidLine`, `SEScreenStateInvalidLinks`, `SEScreenStateInvalidOwner`, `SEScreenStateInvalidPage`, `SEScreenStateInvalidPersonas`, `SEScreenStateInvalidScreen`, `SEScreenStateInvalidState`
- `hscaffold.model.module.spec.mockup.state.exception.screen_state_exceptions`: class `SEInvalidScreenStateException(SEInvalidModelException)`; class `SEScreenStateInvalidDevices(SEInvalidScreenStateException)`; class `SEScreenStateInvalidEntities(SEInvalidScreenStateException)`; class `SEScreenStateInvalidImages(SEInvalidScreenStateException)`; class `SEScreenStateInvalidLine(SEInvalidScreenStateException)`; class `SEScreenStateInvalidLinks(SEInvalidScreenStateException)`; class `SEScreenStateInvalidOwner(SEInvalidScreenStateException)`; class `SEScreenStateInvalidPage(SEInvalidScreenStateException)`; class `SEScreenStateInvalidPersonas(SEInvalidScreenStateException)`; class `SEScreenStateInvalidScreen(SEInvalidScreenStateException)`; class `SEScreenStateInvalidState(SEInvalidScreenStateException)`
- `hscaffold.model.module.spec.mockup.state.state`: class `ScreenState(BaseModel)`
  - `LINE_MIN: ClassVar[int]`
  - `SCREEN_PATTERN: ClassVar[str]`
  - `OWNER_PATTERN: ClassVar[str]`
  - `WORD_PATTERN: ClassVar[str]`
  - `PERSONA_PATTERN: ClassVar[str]`
  - `ENTITY_PATTERN: ClassVar[str]`
  - `DRIVE_PATTERN: ClassVar[str]`
  - `GENERATED: ClassVar[str]`
  - `NONE_PREFIX: ClassVar[str]`
  - `screen: str`
  - `owner: str`
  - `state: str`
  - `personas: List[str]`
  - `entities: List[str]`
  - `links: List[str]`
  - `devices: List[str]`
  - `images: str`
  - `page: str`
  - `line: int`
  - `@property def stem(self) -> str`
  - `@property def has_images(self) -> bool`
- `hscaffold.module.spec.mockup.browser.browser`: class `MockupBrowser(AsyncRunnable)`
  - `TIMEOUT_S: ClassVar[int]`
  - `LOCAL_SCHEMES: ClassVar[Tuple[str, ...]]`
  - `MISSING_CAUSE: ClassVar[str]`
  - `MISSING_ACTION: ClassVar[str]`
  - `def __init__(self, paths: Sequence[Path], executable: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`
- `hscaffold.module.spec.mockup.browser.factory.factory`: class `MockupBrowserFactory(RunnableFactory[MockupBrowser])`
  - `def __init__(self, paths: Sequence[Path], executable: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def create(self) -> MockupBrowser`
- `hscaffold.module.spec.mockup.exception`: re-exports `SESpecMockupAgentFailed`, `SESpecMockupBrowserMissing`, `SESpecMockupError`, `SESpecMockupPrivacyUnreadable`, `SESpecMockupRenderFailed`, `SESpecMockupUnwritable`
- `hscaffold.module.spec.mockup.exception.spec_mockup_errors`: class `SESpecMockupError(SESpecError)`; class `SESpecMockupAgentFailed(SESpecMockupError)`; class `SESpecMockupBrowserMissing(SESpecMockupError)`; class `SESpecMockupPrivacyUnreadable(SESpecMockupError)`; class `SESpecMockupRenderFailed(SESpecMockupError)`; class `SESpecMockupUnwritable(SESpecMockupError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.module.spec.mockup.file.file`: class `MockupFile`
  - `SOURCES_META: ClassVar[str]`
  - `GENERATED_BY_META: ClassVar[str]`
  - `SKELETON_META: ClassVar[str]`
  - `STAGING_SUFFIX: ClassVar[str]`
  - `STAMP_PATTERN: ClassVar[str]`
  - `HEAD_PATTERN: ClassVar[str]`
  - `HTML_PATTERN: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def sources(self, path: Path) -> Optional[str]`
  - `def is_skeleton(self, path: Path) -> bool`
  - `def stamp(self, html: str, sources: str, generated_by: str, skeleton: bool=False) -> str`
  - `def staging_path(self, path: Path) -> Path`
  - `def write(self, path: Path, html: str) -> None`
  - `def remove(self, path: Path) -> None`
- `hscaffold.module.spec.mockup.generation.generation`: class `MockupGeneration`
  - `TIMEOUT_S: ClassVar[int]`
  - `ANSWER_KEY: ClassVar[str]`
  - `TEMPLATE: ClassVar[str]`
  - `EVERY_PERSONA: ClassVar[str]`
  - `ANSWER_PLACEHOLDER: ClassVar[str]`
- … 59 more line(s) left out: read the files above.
