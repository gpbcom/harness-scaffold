# 🧭 Planner facts: T3.07

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `c9441fd8` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T4.09** (open): `docs/technical/adapters/github-projects.md`, `docs/technical/index.md`, `mkdocs.yml`, `pyproject.toml`, `src/hscaffold/adapter/pm/github/project/.graphify/GRAPH_REPORT.md`, `src/hscaffold/adapter/pm/github/project/.graphify/graph.svg`, `src/hscaffold/adapter/pm/github/project/README.md`, `src/hscaffold/adapter/pm/github/project/api/__init__.py`, `src/hscaffold/adapter/pm/github/project/api/client.py`, `src/hscaffold/adapter/pm/github/project/project.py`, `src/hscaffold/adapter/pm/github/project/query/__init__.py`, `src/hscaffold/adapter/pm/github/project/query/add-assignees.graphql`, `src/hscaffold/adapter/pm/github/project/query/add-project-item.graphql`, `src/hscaffold/adapter/pm/github/project/query/add-sub-issue.graphql`, `src/hscaffold/adapter/pm/github/project/query/close-issue.graphql`, `src/hscaffold/adapter/pm/github/project/query/create-issue.graphql`, `src/hscaffold/adapter/pm/github/project/query/create-label.graphql`, `src/hscaffold/adapter/pm/github/project/query/create-project.graphql`, `src/hscaffold/adapter/pm/github/project/query/issue.graphql`, `src/hscaffold/adapter/pm/github/project/query/library.py`, `src/hscaffold/adapter/pm/github/project/query/project-items.graphql`, `src/hscaffold/adapter/pm/github/project/query/projects.graphql`, `src/hscaffold/adapter/pm/github/project/query/remove-assignees.graphql`, `src/hscaffold/adapter/pm/github/project/query/remove-labels.graphql`, `src/hscaffold/adapter/pm/github/project/query/repository-issues.graphql`, `src/hscaffold/adapter/pm/github/project/query/repository.graphql`, `src/hscaffold/adapter/pm/github/project/query/set-status.graphql`, `src/hscaffold/adapter/pm/github/project/query/update-issue.graphql`, `src/hscaffold/adapter/pm/github/project/query/user.graphql`, `src/hscaffold/adapter/pm/github/project/query/viewer.graphql`, `tests/contract/.graphify/GRAPH_REPORT.md`, `tests/contract/.graphify/graph.svg`, `tests/contract/README.md`, `tests/contract/pm/github/project/api/test_client.py`, `tests/contract/pm/github/project/conftest.py`, `tests/contract/pm/github/project/query/test_library.py`, `tests/contract/pm/github/project/recording/answers.json`, `tests/contract/pm/github/project/recording/api.py`, `tests/contract/pm/github/project/recording/board.py`, `tests/contract/pm/github/project/recording/handler.py`, `tests/contract/pm/github/project/scope/test_page.py`, `tests/contract/pm/github/project/test_board.py`, `tests/contract/pm/github/project/test_contract.py`, `tests/contract/pm/github/project/test_link.py`, `tests/contract/pm/github/project/test_move.py`, `tests/contract/pm/github/project/test_token.py`, `uv.lock`
- **T4.12** (open): `pyproject.toml`, `src/hscaffold/adapter/pm/linear/.graphify/GRAPH_REPORT.md`, `src/hscaffold/adapter/pm/linear/.graphify/graph.svg`, `src/hscaffold/adapter/pm/linear/README.md`, `src/hscaffold/adapter/pm/linear/__init__.py`, `src/hscaffold/adapter/pm/linear/graphql/__init__.py`, `src/hscaffold/adapter/pm/linear/graphql/client.py`, `src/hscaffold/adapter/pm/linear/graphql/query.py`, `src/hscaffold/adapter/pm/linear/issue/__init__.py`, `src/hscaffold/adapter/pm/linear/issue/reader.py`, `src/hscaffold/adapter/pm/linear/linear.py`, `tests/adapter/pm/linear/graphql/test_client.py`, `tests/adapter/pm/linear/issue/test_reader.py`, `tests/adapter/pm/linear/test_linear.py`, `tests/contract/.graphify/GRAPH_REPORT.md`, `tests/contract/.graphify/graph.svg`, `tests/contract/README.md`, `tests/contract/pm/linear/conftest.py`, `tests/contract/pm/linear/fake/graphql_selection.py`, `tests/contract/pm/linear/fake/handler.py`, `tests/contract/pm/linear/fake/server.py`, `tests/contract/pm/linear/fake/workspace.py`, `tests/contract/pm/linear/recording/workspace.json`, `tests/contract/pm/linear/test_assignee.py`, `tests/contract/pm/linear/test_board.py`, `tests/contract/pm/linear/test_contract.py`, `tests/contract/pm/linear/test_move.py`, `tests/contract/pm/linear/test_token.py`, `tests/contract/pm/recorded/tools.py`, `uv.lock`
- **T4.13** (open): `pyproject.toml`, `src/hscaffold/adapter/pm/trello/.graphify/GRAPH_REPORT.md`, `src/hscaffold/adapter/pm/trello/.graphify/graph.svg`, `src/hscaffold/adapter/pm/trello/README.md`, `src/hscaffold/adapter/pm/trello/__init__.py`, `src/hscaffold/adapter/pm/trello/api/__init__.py`, `src/hscaffold/adapter/pm/trello/api/api.py`, `src/hscaffold/adapter/pm/trello/board/__init__.py`, `src/hscaffold/adapter/pm/trello/board/board.py`, `src/hscaffold/adapter/pm/trello/card/__init__.py`, `src/hscaffold/adapter/pm/trello/card/description.py`, `src/hscaffold/adapter/pm/trello/trello.py`, `tests/adapter/pm/trello/api/conftest.py`, `tests/adapter/pm/trello/api/test_api.py`, `tests/adapter/pm/trello/board/conftest.py`, `tests/adapter/pm/trello/board/test_board.py`, `tests/adapter/pm/trello/card/test_description.py`, `tests/adapter/pm/trello/trello/conftest.py`, `tests/adapter/pm/trello/trello/test_assignees.py`, `tests/adapter/pm/trello/trello/test_credentials.py`, `tests/adapter/pm/trello/trello/test_items.py`, `tests/adapter/pm/trello/trello/test_links.py`, `tests/adapter/pm/trello/trello/test_moves.py`, `tests/contract/.graphify/GRAPH_REPORT.md`, `tests/contract/.graphify/graph.svg`, `tests/contract/README.md`, `tests/contract/pm/trello/conftest.py`, `tests/contract/pm/trello/recording/trello-api.json`, `tests/contract/pm/trello/server/handler.py`, `tests/contract/pm/trello/server/server.py`, `tests/contract/pm/trello/server/test_server.py`, `tests/contract/pm/trello/test_contract.py`, `tests/contract/pm/trello/test_registration.py`, `tests/contract/pm/trello/test_secret.py`, `tests/contract/pm/trello/test_workflow.py`, `uv.lock`
- **T4.14** (open): `pyproject.toml`, `src/hscaffold/adapter/pm/README.md`, `src/hscaffold/adapter/pm/notion/.graphify/GRAPH_REPORT.md`, `src/hscaffold/adapter/pm/notion/.graphify/graph.svg`, `src/hscaffold/adapter/pm/notion/README.md`, `src/hscaffold/adapter/pm/notion/__init__.py`, `src/hscaffold/adapter/pm/notion/client/__init__.py`, `src/hscaffold/adapter/pm/notion/client/client.py`, `src/hscaffold/adapter/pm/notion/database/__init__.py`, `src/hscaffold/adapter/pm/notion/database/database.py`, `src/hscaffold/adapter/pm/notion/notion.py`, `src/hscaffold/adapter/pm/notion/page/__init__.py`, `src/hscaffold/adapter/pm/notion/page/page.py`, `src/hscaffold/model/config/.graphify/GRAPH_REPORT.md`, `src/hscaffold/model/config/.graphify/graph.svg`, `src/hscaffold/model/config/README.md`, `tests/adapter/pm/notion/client/conftest.py`, `tests/adapter/pm/notion/client/test_client.py`, `tests/adapter/pm/notion/database/test_database.py`, `tests/adapter/pm/notion/page/test_page.py`, `tests/contract/.graphify/GRAPH_REPORT.md`, `tests/contract/.graphify/graph.svg`, `tests/contract/README.md`, `tests/contract/pm/notion/conftest.py`, `tests/contract/pm/notion/recording/bot.json`, `tests/contract/pm/notion/recording/database-without-relation.json`, `tests/contract/pm/notion/recording/database.json`, `tests/contract/pm/notion/recording/forbidden-move.json`, `tests/contract/pm/notion/recording/not-found.json`, `tests/contract/pm/notion/recording/rate-limited.json`, `tests/contract/pm/notion/recording/unauthorized.json`, `tests/contract/pm/notion/recording/users.json`, `tests/contract/pm/notion/recording/validation-error.json`, `tests/contract/pm/notion/server/handler.py`, `tests/contract/pm/notion/server/server.py`, `tests/contract/pm/notion/test_board.py`, `tests/contract/pm/notion/test_contract.py`, `tests/contract/pm/notion/test_failures.py`, `tests/contract/pm/notion/test_registration.py`, `uv.lock`
- **T4.15** (open): `pyproject.toml`, `src/hscaffold/adapter/pm/shortcut/.graphify/GRAPH_REPORT.md`, `src/hscaffold/adapter/pm/shortcut/.graphify/graph.svg`, `src/hscaffold/adapter/pm/shortcut/README.md`, `src/hscaffold/adapter/pm/shortcut/__init__.py`, `src/hscaffold/adapter/pm/shortcut/rest/__init__.py`, `src/hscaffold/adapter/pm/shortcut/rest/client.py`, `src/hscaffold/adapter/pm/shortcut/shortcut.py`, `src/hscaffold/adapter/pm/shortcut/story/__init__.py`, `src/hscaffold/adapter/pm/shortcut/story/reader.py`, `tests/adapter/pm/shortcut/rest/test_client.py`, `tests/adapter/pm/shortcut/story/test_reader.py`, `tests/adapter/pm/shortcut/test_shortcut.py`, `tests/contract/.graphify/GRAPH_REPORT.md`, `tests/contract/.graphify/graph.svg`, `tests/contract/README.md`, `tests/contract/pm/shortcut/conftest.py`, `tests/contract/pm/shortcut/fake/handler.py`, `tests/contract/pm/shortcut/fake/server.py`, `tests/contract/pm/shortcut/fake/workspace.py`, `tests/contract/pm/shortcut/recording/workspace.json`, `tests/contract/pm/shortcut/test_assignee.py`, `tests/contract/pm/shortcut/test_board.py`, `tests/contract/pm/shortcut/test_contract.py`, `tests/contract/pm/shortcut/test_move.py`, `tests/contract/pm/shortcut/test_token.py`, `uv.lock`
- **T5.16** (open): `src/hscaffold/adapter/ai/README.md`, `src/hscaffold/adapter/ai/antigravity/README.md`, `src/hscaffold/adapter/ai/claude/.graphify/GRAPH_REPORT.md`, `src/hscaffold/adapter/ai/claude/.graphify/graph.svg`, `src/hscaffold/adapter/ai/claude/README.md`, `src/hscaffold/adapter/ai/claude/code.py`, `src/hscaffold/adapter/ai/codex/.graphify/GRAPH_REPORT.md`, `src/hscaffold/adapter/ai/codex/.graphify/graph.svg`, `src/hscaffold/adapter/ai/codex/README.md`, `src/hscaffold/adapter/ai/codex/codex.py`, `src/hscaffold/adapter/ai/cursor/.graphify/GRAPH_REPORT.md`, `src/hscaffold/adapter/ai/cursor/.graphify/graph.svg`, `src/hscaffold/adapter/ai/cursor/README.md`, `src/hscaffold/adapter/ai/cursor/cursor.py`, `src/hscaffold/adapter/ai/gemini/.graphify/GRAPH_REPORT.md`, `src/hscaffold/adapter/ai/gemini/.graphify/graph.svg`, `src/hscaffold/adapter/ai/gemini/README.md`, `src/hscaffold/adapter/ai/gemini/gemini.py`, `src/hscaffold/adapter/ai/tool.py`, `src/hscaffold/catalog/.graphify/GRAPH_REPORT.md`, `src/hscaffold/catalog/.graphify/graph.svg`, `src/hscaffold/catalog/README.md`, `src/hscaffold/catalog/__init__.py`, `src/hscaffold/catalog/data/anthropic.yaml`, `src/hscaffold/catalog/data/cursor.yaml`, `src/hscaffold/catalog/data/google.yaml`, `src/hscaffold/catalog/data/openai.yaml`, `src/hscaffold/catalog/exception/__init__.py`, `src/hscaffold/catalog/exception/catalog_errors.py`, `src/hscaffold/catalog/provider/__init__.py`, `src/hscaffold/catalog/provider/file.py`, `src/hscaffold/model/ai/enums.py`, `src/hscaffold/model/catalog/.graphify/GRAPH_REPORT.md`, `src/hscaffold/model/catalog/.graphify/graph.svg`, `src/hscaffold/model/catalog/README.md`, `src/hscaffold/model/catalog/__init__.py`, `src/hscaffold/model/catalog/entry/__init__.py`, `src/hscaffold/model/catalog/entry/entry.py`, `src/hscaffold/model/catalog/entry/exception/__init__.py`, `src/hscaffold/model/catalog/entry/exception/model_entry_exceptions.py`, `src/hscaffold/model/catalog/enums.py`, `src/hscaffold/model/catalog/provider/__init__.py`, `src/hscaffold/model/catalog/provider/exception/__init__.py`, `src/hscaffold/model/catalog/provider/exception/provider_catalog_exceptions.py`, `src/hscaffold/model/catalog/provider/provider.py`, `src/hscaffold/model/catalog/setting/__init__.py`, `src/hscaffold/model/catalog/setting/exception/__init__.py`, `src/hscaffold/model/catalog/setting/exception/reasoning_setting_exceptions.py`, `src/hscaffold/model/catalog/setting/setting.py`, `src/hscaffold/model/run/agent/request/exception/__init__.py`, `src/hscaffold/model/run/agent/request/exception/agent_request_exceptions.py`, `src/hscaffold/model/run/agent/request/request.py`, `tests/adapter/ai/antigravity/test_lacks.py`, `tests/adapter/ai/claude/code/test_headless.py`, `tests/adapter/ai/claude/code/test_tool.py`, `tests/adapter/ai/codex/test_files.py`, `tests/adapter/ai/codex/test_headless.py`, `tests/adapter/ai/codex/test_lacks.py`, `tests/adapter/ai/cursor/test_headless.py`, `tests/adapter/ai/cursor/test_lacks.py`, `tests/adapter/ai/gemini/templates/test_catalog.py`, `tests/adapter/ai/gemini/test_headless.py`, `tests/adapter/ai/gemini/test_lacks.py`, `tests/adapter/ai/gemini/test_scopes.py`, `tests/adapter/ai/tool/catalog_ai_tool.py`, `tests/adapter/ai/tool/test_catalog.py`, `tests/adapter/ai/tool/test_lack.py`, `tests/adapter/ai/tool/test_reasoning.py`, `tests/catalog/provider/test_file.py`, `tests/contract/.graphify/GRAPH_REPORT.md`, `tests/contract/.graphify/graph.svg`, `tests/contract/README.md`, `tests/contract/ai/catalog/conftest.py`, `tests/contract/ai/catalog/test_catalog.py`, `tests/contract/ai/catalog/test_command.py`, `tests/contract/ai/catalog/test_lack.py`, `tests/contract/ai/catalog/test_reasoning.py`, `tests/model/ai/test_enums.py`, `tests/model/catalog/entry/test_entry.py`, `tests/model/catalog/provider/test_provider.py`, `tests/model/catalog/setting/test_setting.py`, `tests/model/catalog/test_enums.py`, `tests/model/run/agent/request/test_request.py`

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `docs/technical/adapters/github-projects.md` | T4.09 |
| `docs/technical/index.md` | T4.09 |
| `mkdocs.yml` | T4.09 |
| `pyproject.toml` | T4.09, T4.12, T4.13, T4.14, T4.15 |
| `src/hscaffold/README.md` | free |
| `src/hscaffold/adapter/README.md` | free |
| `src/hscaffold/adapter/ai/README.md` | T5.16 |
| `src/hscaffold/adapter/git/README.md` | free |
| `src/hscaffold/adapter/pm/README.md` | T4.14 |
| `src/hscaffold/model/README.md` | free |
| `src/hscaffold/module/README.md` | free |
| `src/hscaffold/pack/README.md` | free |
| `uv.lock` | T4.09, T4.12, T4.13, T4.14, T4.15 |

The other 3 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (docs/specs, src/hscaffold/command/spec/check.py, src/hscaffold/module/spec/check, tests/module/spec/check). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

- None: every such folder holds fewer than 4 Python files.

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T3.06

Commits on `origin/develop`: `af0e754ac` T3.06: Page creation with its next free ID.

- `hscaffold.command.spec.new`: class `SpecNewCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `KIND_HELP: ClassVar[str]`
  - `OWNER_HELP: ClassVar[str]`
  - `TITLE_HELP: ClassVar[str]`
  - `BATCH_HELP: ClassVar[str]`
  - `FOLDER_HELP: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def new(self, ctx: typer.Context, kind: Annotated[Optional[str], typer.Argument(help=SpecNewCommand.KIND_HELP)]=None, owner: Annotated[Optional[str], typer.Option('--owner', help=SpecNewCommand.OWNER_HELP)]=None, title: Annotated[Optional[str], typer.Option('--title', help=SpecNewCommand.TITLE_HELP)]=None, batch: Annotated[Optional[str], typer.Option('--batch', help=SpecNewCommand.BATCH_HELP)]=None, folder: Annotated[Optional[str], typer.Option('--folder', help=SpecNewCommand.FOLDER_HELP)]=None) -> None`
- `hscaffold.command.spec.spec`: class `SpecCommand`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `def __init__(self, version: Optional[PackageVersion]=None, logger: Optional[Logger]=None) -> None`
  - `def add_to(self, app: typer.Typer) -> None`
- `hscaffold.model.spec.id.exception`: re-exports `SEInvalidSpecIdException`, `SESpecIdInvalidDigits`, `SESpecIdInvalidNumber`, `SESpecIdInvalidOwner`, `SESpecIdInvalidPrefix`
- `hscaffold.model.spec.id.exception.spec_id_exceptions`: class `SEInvalidSpecIdException(SEInvalidModelException)`; class `SESpecIdInvalidDigits(SEInvalidSpecIdException)`; class `SESpecIdInvalidNumber(SEInvalidSpecIdException)`; class `SESpecIdInvalidOwner(SEInvalidSpecIdException)`; class `SESpecIdInvalidPrefix(SEInvalidSpecIdException)`
- `hscaffold.model.spec.id.id`: class `SpecId(BaseModel)`
  - `PREFIX_PATTERN: ClassVar[str]`
  - `OWNER_PATTERN: ClassVar[str]`
  - `NUMBER_MIN: ClassVar[int]`
  - `DIGITS_MIN: ClassVar[int]`
  - `DIGITS_MAX: ClassVar[int]`
  - `SEPARATOR: ClassVar[str]`
  - `prefix: str`
  - `owner: Optional[str]`
  - `number: int`
  - `digits: int`
  - `@property def text(self) -> str`
  - `@property def slug(self) -> str`
- `hscaffold.model.spec.kind.enums`: class `SpecOwnerKind(StrEnum)`
- `hscaffold.model.spec.kind.exception`: re-exports `SEInvalidSpecKindException`, `SESpecKindInvalidCode`, `SESpecKindInvalidDigits`, `SESpecKindInvalidFolder`, `SESpecKindInvalidIcon`, `SESpecKindInvalidOwner`, `SESpecKindInvalidPrefix`, `SESpecKindInvalidSection`, `SESpecKindInvalidTemplate`
- `hscaffold.model.spec.kind.exception.spec_kind_exceptions`: class `SEInvalidSpecKindException(SEInvalidModelException)`; class `SESpecKindInvalidCode(SEInvalidSpecKindException)`; class `SESpecKindInvalidDigits(SEInvalidSpecKindException)`; class `SESpecKindInvalidFolder(SEInvalidSpecKindException)`; class `SESpecKindInvalidIcon(SEInvalidSpecKindException)`; class `SESpecKindInvalidOwner(SEInvalidSpecKindException)`; class `SESpecKindInvalidPrefix(SEInvalidSpecKindException)`; class `SESpecKindInvalidSection(SEInvalidSpecKindException)`; class `SESpecKindInvalidTemplate(SEInvalidSpecKindException)`
- `hscaffold.model.spec.kind.kind`: class `SpecKind(BaseModel)`
  - `CODE_PATTERN: ClassVar[str]`
  - `PREFIX_PATTERN: ClassVar[str]`
  - `TEMPLATE_PATTERN: ClassVar[str]`
  - `DIGITS_MIN: ClassVar[int]`
  - `DIGITS_MAX: ClassVar[int]`
  - `PATH_SEPARATOR: ClassVar[str]`
  - `DRIVE_PATTERN: ClassVar[str]`
  - `code: str`
  - `prefix: str`
  - `template: str`
  - `icon: str`
  - `section: str`
  - `folder: Optional[str]`
  - `owner: SpecOwnerKind`
  - `digits: int`
- `hscaffold.model.spec.page.exception`: re-exports `SEInvalidSpecPageRequestException`, `SESpecPageRequestInvalidKind`, `SESpecPageRequestInvalidOwner`, `SESpecPageRequestInvalidTitle`
- `hscaffold.model.spec.page.exception.spec_page_request_exceptions`: class `SEInvalidSpecPageRequestException(SEInvalidModelException)`; class `SESpecPageRequestInvalidKind(SEInvalidSpecPageRequestException)`; class `SESpecPageRequestInvalidOwner(SEInvalidSpecPageRequestException)`; class `SESpecPageRequestInvalidTitle(SEInvalidSpecPageRequestException)`
- `hscaffold.model.spec.page.request`: class `SpecPageRequest(BaseModel)`
  - `LINE_BREAKS: ClassVar[str]`
  - `kind: str`
  - `owner: Optional[str]`
  - `title: str`
- `hscaffold.module.spec.exception`: re-exports `SESpecContentsUnparsable`, `SESpecError`, `SESpecFolderForeignFile`, `SESpecFolderInvalid`, `SESpecIdLockTimeout`, `SESpecIdRecordUnreadable`, `SESpecKindCatalogUnreadable`, `SESpecKindUnknown`, `SESpecModuleOff`, `SESpecNavigationUnparsable`, `SESpecOwnerFolderMissing`, `SESpecOwnerInvalid`, `SESpecPageRequestInvalid`, `SESpecPageUnwritable`, `SESpecTemplateNoSection`, `SESpecTemplateSectionRemoved`, `SESpecTemplateSetUnreadable`
- `hscaffold.module.spec.exception.spec_errors`: class `SESpecError(SEError)`; class `SESpecContentsUnparsable(SESpecError)`; class `SESpecFolderForeignFile(SESpecError)`; class `SESpecFolderInvalid(SESpecError)`; class `SESpecIdLockTimeout(SESpecError)`; class `SESpecIdRecordUnreadable(SESpecError)`; class `SESpecKindCatalogUnreadable(SESpecError)`; class `SESpecKindUnknown(SESpecError)`; class `SESpecModuleOff(SESpecError)`; class `SESpecNavigationUnparsable(SESpecError)`; class `SESpecOwnerFolderMissing(SESpecError)`; class `SESpecOwnerInvalid(SESpecError)`; class `SESpecPageRequestInvalid(SESpecError)`; class `SESpecPageUnwritable(SESpecError)`; class `SESpecTemplateNoSection(SESpecError)`; class `SESpecTemplateSectionRemoved(SESpecError)`; class `SESpecTemplateSetUnreadable(SESpecError)`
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
- `hscaffold.module.spec.id.allocator`: class `SpecIdAllocator`
  - `README_NAME: ClassVar[str]`
  - `def __init__(self, record: Optional[RetiredIdRecord]=None, logger: Optional[Logger]=None) -> None`
  - `def parse(self, text: str, kind: SpecKind, owner: Optional[str]) -> Optional[SpecId]`
  - `def next_id(self, kind: SpecKind, owner: Optional[str], folder: Path) -> SpecId`
- `hscaffold.module.spec.id.lock`: class `IdAllocationLock`
  - `FILE_NAME: ClassVar[str]`
  - `TIMEOUT_S: ClassVar[float]`
  - `POLL_INTERVAL_S: ClassVar[float]`
  - `def __init__(self, folder: Path, timeout_s: Optional[float]=None, poll_interval_s: Optional[float]=None, logger: Optional[Logger]=None) -> None`
  - `def holder(self) -> Optional[str]`
  - `def acquire(self) -> None`
  - `def release(self) -> None`
- `hscaffold.module.spec.id.record`: class `RetiredIdRecord`
  - `FILE_NAME: ClassVar[str]`
  - `HEADER: ClassVar[str]`
  - `ENTRY_PATTERN: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def read(self, folder: Path) -> List[str]`
  - `def render(self, folder: Path, spec_id: SpecId) -> str`
- `hscaffold.module.spec.page.batch`: class `PageBatchFile`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def read(self, path: Path) -> List[SpecPageRequest]`
- `hscaffold.module.spec.page.creation`: class `SpecPageCreation(LifecycleFlow)`
  - `COMMAND: ClassVar[str]`
  - `DEFAULT_FOLDER: ClassVar[str]`
  - `MODULE_KEY: ClassVar[str]`
  - `README: ClassVar[str]`
  - `OWNER_PATTERN: ClassVar[str]`
  - `def __init__(self, roots: ScopeRoots, folder: Optional[str]=None, lock_timeout_s: Optional[float]=None, catalog: Optional[SpecKindCatalog]=None, console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) -> None`
  - `def owner_folder(self, kind: SpecKind, owner: Optional[str]) -> Path`
  - `def create_all(self, requests: Sequence[SpecPageRequest]) -> List[Tuple[str, str]]`
  - `def new(self, kind: Optional[str], owner: Optional[str], title: Optional[str], batch: Optional[str]) -> ExitCode`
- `hscaffold.module.spec.page.kind.catalog`: class `SpecKindCatalog`
  - `CATALOG_FILE: ClassVar[str]`
  - `LIST_KEY: ClassVar[str]`
  - `def __init__(self, folder: Optional[Path]=None, logger: Optional[Logger]=None) -> None`
  - `def kinds(self) -> List[SpecKind]`
  - `def find(self, code: str) -> SpecKind`
- `hscaffold.module.spec.page.name`: class `PageFileName`
  - `SUFFIX: ClassVar[str]`
  - `NAME_CHARS_MAX: ClassVar[int]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def slug(self, title: str) -> str`
  - `def file_name(self, spec_id: SpecId, title: str) -> str`
- `hscaffold.module.spec.page.navigation.contents`: class `SpecFolderContents`
  - `HEADING: ClassVar[str]`
  - `TABLE_HEADER: ClassVar[str]`
  - `TABLE_RULE: ClassVar[str]`
  - `STATUS: ClassVar[str]`
  - `CELLS: ClassVar[int]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def ids(self, text: str, readme: Path) -> List[str]`
  - `def added(self, text: str, readme: Path, icon: str, spec_id: SpecId, title: str, link: str) -> str`
- `hscaffold.module.spec.page.navigation.link`: class `SpecPageNavigation`
  - `SEPARATOR: ClassVar[str]`
  - `FOOTER_SEPARATOR: ClassVar[str]`
  - `PREVIOUS: ClassVar[str]`
  - `UP: ClassVar[str]`
  - `NEXT: ClassVar[str]`
  - `RULE: ClassVar[str]`
  - `HEADING: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def breadcrumb(self, specs_root: Path, folder: Path, last: str) -> str`
  - `def link(self, path: Path) -> str`
  - `def footer(self, previous_link: Optional[str]) -> str`
  - `def linked(self, text: str, path: Path, next_link: str) -> str`
- `hscaffold.module.spec.page.template`: class `PageTemplateSource`
  - `TEMPLATES_FOLDER: ClassVar[str]`
  - `STATUS_PREFIX: ClassVar[str]`
  - `STATUS: ClassVar[str]`
  - `def __init__(self, root: Path, folder: str, template_set: Optional[SpecTemplateSet]=None, section_check: Optional[TemplateSectionCheck]=None, logger: Optional[Logger]=None) -> None`
  - `def text(self, kind: SpecKind, config: HarnessConfig) -> str`
  - `def page(self, template_text: str, heading: str, breadcrumb: str, footer: str) -> str`
- … 4 more line(s) left out: read the files above.
