# 🧭 Planner facts: T9.01

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `ea2aae21` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T3.37** (open): `src/hscaffold/command/.graphify/`, `src/hscaffold/command/README.md`, `src/hscaffold/command/spec/change.py`, `src/hscaffold/command/spec/spec.py`, `src/hscaffold/model/core/config/.graphify/`, `src/hscaffold/model/core/config/README.md`, `src/hscaffold/model/core/config/harness/config/config.py`, `src/hscaffold/model/core/config/spec/__init__.py`, `src/hscaffold/model/core/config/spec/config.py`, `src/hscaffold/model/core/config/spec/enums.py`, `src/hscaffold/model/core/config/spec/exception/__init__.py`, `src/hscaffold/model/core/config/spec/exception/specs_config_exceptions.py`, `src/hscaffold/model/module/spec/.graphify/`, `src/hscaffold/model/module/spec/README.md`, `src/hscaffold/model/module/spec/change/__init__.py`, `src/hscaffold/model/module/spec/change/contradiction/__init__.py`, `src/hscaffold/model/module/spec/change/contradiction/contradiction.py`, `src/hscaffold/model/module/spec/change/contradiction/exception/__init__.py`, `src/hscaffold/model/module/spec/change/contradiction/exception/spec_change_contradiction_exceptions.py`, `src/hscaffold/model/module/spec/change/enums.py`, `src/hscaffold/model/module/spec/change/item/__init__.py`, `src/hscaffold/model/module/spec/change/item/exception/__init__.py`, `src/hscaffold/model/module/spec/change/item/exception/spec_change_item_exceptions.py`, `src/hscaffold/model/module/spec/change/item/item.py`, `src/hscaffold/model/module/spec/change/proposal/__init__.py`, `src/hscaffold/model/module/spec/change/proposal/exception/__init__.py`, `src/hscaffold/model/module/spec/change/proposal/exception/spec_change_proposal_exceptions.py`, `src/hscaffold/model/module/spec/change/proposal/proposal.py`, `src/hscaffold/module/spec/.graphify/`, `src/hscaffold/module/spec/README.md`, `src/hscaffold/module/spec/change/__init__.py`, `src/hscaffold/module/spec/change/archive/__init__.py`, `src/hscaffold/module/spec/change/archive/archive.py`, `src/hscaffold/module/spec/change/check/__init__.py`, `src/hscaffold/module/spec/change/check/check.py`, `src/hscaffold/module/spec/change/contradiction/__init__.py`, `src/hscaffold/module/spec/change/contradiction/search.py`, `src/hscaffold/module/spec/change/creation/__init__.py`, `src/hscaffold/module/spec/change/creation/creation.py`, `src/hscaffold/module/spec/change/exception/__init__.py`, `src/hscaffold/module/spec/change/exception/spec_change_errors.py`, `src/hscaffold/module/spec/change/flow.py`, `src/hscaffold/module/spec/change/merge/__init__.py`, `src/hscaffold/module/spec/change/merge/merge.py`, `src/hscaffold/module/spec/change/merge/preview/__init__.py`, `src/hscaffold/module/spec/change/merge/preview/preview.py`, `src/hscaffold/module/spec/change/page/__init__.py`, `src/hscaffold/module/spec/change/page/page.py`, `src/hscaffold/module/spec/change/plan/__init__.py`, `src/hscaffold/module/spec/change/plan/plan.py`, `src/hscaffold/module/spec/change/proposal/__init__.py`, `src/hscaffold/module/spec/change/proposal/file.py`, `src/hscaffold/module/spec/change/readme/__init__.py`, `src/hscaffold/module/spec/change/readme/readme.py`, `src/hscaffold/module/spec/change/tree/__init__.py`, `src/hscaffold/module/spec/change/tree/tree.py`, `src/hscaffold/module/spec/check/structure/reference/link.py`, `src/hscaffold/module/spec/tree/document/document.py`, `tests/command/spec/change/test_change.py`, `tests/command/spec/test_change.py`, `tests/model/core/config/harness/config/test_config.py`, `tests/model/core/config/spec/test_config.py`, `tests/model/core/config/spec/test_enums.py`, `tests/model/module/spec/change/contradiction/test_contradiction.py`, `tests/model/module/spec/change/item/test_item.py`, `tests/model/module/spec/change/proposal/test_proposal.py`, `tests/model/module/spec/change/test_enums.py`, `tests/module/spec/change/archive/test_archive.py`, `tests/module/spec/change/check/test_check.py`, `tests/module/spec/change/contradiction/test_search.py`, `tests/module/spec/change/creation/test_creation.py`, `tests/module/spec/change/exception/test_exit.py`, `tests/module/spec/change/helpers.py`, `tests/module/spec/change/merge/test_merge.py`, `tests/module/spec/change/merge/test_refusal.py`, `tests/module/spec/change/page/test_page.py`, `tests/module/spec/change/plan/test_plan.py`, `tests/module/spec/change/proposal/test_file.py`, `tests/module/spec/change/readme/test_readme.py`, `tests/module/spec/change/tree/test_link.py`, `tests/module/spec/change/tree/test_tree.py`
- **T5.26** (open): `src/hscaffold/extension/adapter/ai/open/__init__.py`, `src/hscaffold/extension/adapter/ai/open/agent/.graphify/`, `src/hscaffold/extension/adapter/ai/open/agent/.graphify/graph.svg`, `src/hscaffold/extension/adapter/ai/open/agent/README.md`, `src/hscaffold/extension/adapter/ai/open/agent/__init__.py`, `src/hscaffold/extension/adapter/ai/open/agent/agent.py`, `tests/extension/adapter/ai/open/agent/stand_in_tool.py`, `tests/extension/adapter/ai/open/agent/test_command.py`, `tests/extension/adapter/ai/open/agent/test_contract.py`, `tests/extension/adapter/ai/open/agent/test_provider.py`
- **T7.01** (open): `src/hscaffold/command/.graphify/`, `src/hscaffold/command/README.md`, `src/hscaffold/command/adoption/__init__.py`, `src/hscaffold/command/adoption/adopt.py`, `src/hscaffold/command/hscaffold.py`, `src/hscaffold/extension/adapter/git/bitbucket/.graphify/`, `src/hscaffold/extension/adapter/git/bitbucket/README.md`, `src/hscaffold/extension/adapter/git/bitbucket/bitbucket.py`, `src/hscaffold/extension/adapter/git/github/.graphify/`, `src/hscaffold/extension/adapter/git/github/README.md`, `src/hscaffold/extension/adapter/git/github/github.py`, `src/hscaffold/extension/adapter/git/gitlab/.graphify/`, `src/hscaffold/extension/adapter/git/gitlab/README.md`, `src/hscaffold/extension/adapter/git/gitlab/gitlab.py`, `src/hscaffold/extension/adapter/git/host.py`, `src/hscaffold/extension/pack/python/.graphify/`, `src/hscaffold/extension/pack/python/README.md`, `src/hscaffold/extension/pack/python/python.py`, `src/hscaffold/extension/pack/python/recognition/__init__.py`, `src/hscaffold/extension/pack/python/recognition/recogniser.py`, `src/hscaffold/model/module/adoption/.graphify/`, `src/hscaffold/model/module/adoption/README.md`, `src/hscaffold/model/module/adoption/__init__.py`, `src/hscaffold/model/module/adoption/rule/__init__.py`, `src/hscaffold/model/module/adoption/rule/enums.py`, `src/hscaffold/model/module/adoption/rule/exception/__init__.py`, `src/hscaffold/model/module/adoption/rule/exception/extracted_rule_exceptions.py`, `src/hscaffold/model/module/adoption/rule/rule.py`, `src/hscaffold/model/module/adoption/rule/secret/__init__.py`, `src/hscaffold/model/module/adoption/rule/secret/secret.py`, `src/hscaffold/model/module/adoption/rule/source/__init__.py`, `src/hscaffold/model/module/adoption/rule/source/enums.py`, `src/hscaffold/model/module/adoption/rule/source/exception/__init__.py`, `src/hscaffold/model/module/adoption/rule/source/exception/rule_source_exceptions.py`, `src/hscaffold/model/module/adoption/rule/source/source.py`, `src/hscaffold/model/module/adoption/scan/__init__.py`, `src/hscaffold/model/module/adoption/scan/enums.py`, `src/hscaffold/model/module/adoption/scan/file/__init__.py`, `src/hscaffold/model/module/adoption/scan/file/exception/__init__.py`, `src/hscaffold/model/module/adoption/scan/file/exception/file_finding_exceptions.py`, `src/hscaffold/model/module/adoption/scan/file/file.py`, `src/hscaffold/model/module/adoption/scan/gap/__init__.py`, `src/hscaffold/model/module/adoption/scan/gap/exception/__init__.py`, `src/hscaffold/model/module/adoption/scan/gap/exception/scan_gap_exceptions.py`, `src/hscaffold/model/module/adoption/scan/gap/gap.py`, `src/hscaffold/model/module/adoption/scan/host/__init__.py`, `src/hscaffold/model/module/adoption/scan/host/exception/__init__.py`, `src/hscaffold/model/module/adoption/scan/host/exception/host_finding_exceptions.py`, `src/hscaffold/model/module/adoption/scan/host/host.py`, `src/hscaffold/model/module/adoption/scan/language/__init__.py`, `src/hscaffold/model/module/adoption/scan/language/exception/__init__.py`, `src/hscaffold/model/module/adoption/scan/language/exception/language_finding_exceptions.py`, `src/hscaffold/model/module/adoption/scan/language/language.py`, `src/hscaffold/model/module/adoption/scan/result/__init__.py`, `src/hscaffold/model/module/adoption/scan/result/exception/__init__.py`, `src/hscaffold/model/module/adoption/scan/result/exception/scan_result_exceptions.py`, `src/hscaffold/model/module/adoption/scan/result/result.py`, `src/hscaffold/model/module/adoption/scan/tool/__init__.py`, `src/hscaffold/model/module/adoption/scan/tool/exception/__init__.py`, `src/hscaffold/model/module/adoption/scan/tool/exception/tool_finding_exceptions.py`, `src/hscaffold/model/module/adoption/scan/tool/tool.py`, `src/hscaffold/model/module/adoption/state/__init__.py`, `src/hscaffold/model/module/adoption/state/exception/__init__.py`, `src/hscaffold/model/module/adoption/state/exception/adopt_state_exceptions.py`, `src/hscaffold/model/module/adoption/state/state.py`, `src/hscaffold/model/module/adoption/step/__init__.py`, `src/hscaffold/model/module/adoption/step/enums.py`, `src/hscaffold/module/adoption/.graphify/`, `src/hscaffold/module/adoption/README.md`, `src/hscaffold/module/adoption/exception/__init__.py`, `src/hscaffold/module/adoption/exception/adoption_errors.py`, `src/hscaffold/module/adoption/flow/__init__.py`, `src/hscaffold/module/adoption/flow/flow.py`, `src/hscaffold/module/adoption/scan/__init__.py`, `src/hscaffold/module/adoption/scan/host/__init__.py`, `src/hscaffold/module/adoption/scan/host/host.py`, `src/hscaffold/module/adoption/scan/host/remote/__init__.py`, `src/hscaffold/module/adoption/scan/host/remote/remote.py`, `src/hscaffold/module/adoption/scan/language/__init__.py`, `src/hscaffold/module/adoption/scan/language/language.py`, `src/hscaffold/module/adoption/scan/place/__init__.py`, `src/hscaffold/module/adoption/scan/place/place.py`, `src/hscaffold/module/adoption/scan/plugin/__init__.py`, `src/hscaffold/module/adoption/scan/plugin/plugin.py`, `src/hscaffold/module/adoption/scan/scan.py`, `src/hscaffold/module/adoption/scan/step/__init__.py`, `src/hscaffold/module/adoption/scan/step/step.py`, `src/hscaffold/module/adoption/scan/tool/__init__.py`, `src/hscaffold/module/adoption/scan/tool/tool.py`, `src/hscaffold/module/adoption/scan/tree/__init__.py`, `src/hscaffold/module/adoption/scan/tree/tree.py`, `src/hscaffold/module/adoption/scan/view/__init__.py`, `src/hscaffold/module/adoption/scan/view/view.py`, `src/hscaffold/module/adoption/step/__init__.py`, `src/hscaffold/module/adoption/step/factory/__init__.py`, `src/hscaffold/module/adoption/step/factory/factory.py`, `src/hscaffold/module/adoption/step/registry/__init__.py`, `src/hscaffold/module/adoption/step/registry/registry.py`, `src/hscaffold/module/adoption/step/step.py`, `tests/command/adoption/sample_project.py`, `tests/command/adoption/test_adopt.py`, `tests/command/adoption/test_failure.py`, `tests/command/test_hscaffold.py`, `tests/extension/adapter/git/test_recognition.py`, `tests/extension/pack/python/recognition/test_recogniser.py`, `tests/extension/pack/python/test_other_operations.py`, `tests/model/module/adoption/rule/secret/test_secret.py`, `tests/model/module/adoption/rule/source/test_enums.py`, `tests/model/module/adoption/rule/source/test_source.py`, `tests/model/module/adoption/rule/test_enums.py`, `tests/model/module/adoption/rule/test_rule.py`, `tests/model/module/adoption/scan/file/test_file.py`, `tests/model/module/adoption/scan/gap/test_gap.py`, `tests/model/module/adoption/scan/host/test_host.py`, `tests/model/module/adoption/scan/language/test_language.py`, `tests/model/module/adoption/scan/result/test_result.py`, `tests/model/module/adoption/scan/test_enums.py`, `tests/model/module/adoption/scan/tool/test_tool.py`, `tests/model/module/adoption/state/test_state.py`, `tests/model/module/adoption/step/test_enums.py`, `tests/module/adoption/exception/test_adoption_errors.py`, `tests/module/adoption/flow/following_step.py`, `tests/module/adoption/flow/stopping_step.py`, `tests/module/adoption/flow/test_flow.py`, `tests/module/adoption/scan/host/remote/test_remote.py`, `tests/module/adoption/scan/host/test_host.py`, `tests/module/adoption/scan/language/test_language.py`, `tests/module/adoption/scan/place/test_place.py`, `tests/module/adoption/scan/plugin/test_plugin.py`, `tests/module/adoption/scan/step/test_step.py`, `tests/module/adoption/scan/test_neutrality.py`, `tests/module/adoption/scan/test_scan.py`, `tests/module/adoption/scan/tool/test_tool.py`, `tests/module/adoption/scan/tree/test_tree.py`, `tests/module/adoption/scan/view/test_view.py`, `tests/module/adoption/step/factory/test_factory.py`, `tests/module/adoption/step/recording_step.py`, `tests/module/adoption/step/registry/late_step.py`, `tests/module/adoption/step/registry/test_registry.py`, `tests/module/adoption/step/test_step.py`

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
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
| `src/hscaffold/module/README.md` | free |
| `uv.lock` | free |

The other 6 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (.github/workflows/package-binaries.yml, packaging/freeze). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

- None: every such folder holds fewer than 4 Python files.

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T4.03

Commits on `origin/develop`: `11623261d` T4.03: GitHub adapter.

- `hscaffold.module.lifecycle.doctor.doctor`: class `Doctor(LifecycleFlow)`
  - `COMMAND: ClassVar[str]`
  - `SECTIONS: ClassVar[Dict[AiToolScope, CheckSection]]`
  - `SECTION_SCOPES: ClassVar[Dict[CheckSection, AiToolScope]]`
  - `SECTION_TITLES: ClassVar[Dict[CheckSection, str]]`
  - `STATUS_WORDS: ClassVar[Dict[CheckStatus, str]]`
  - `STATUS_LINES: ClassVar[Dict[CheckStatus, LineKind]]`
  - `HEALTHY: ClassVar[str]`
  - `def __init__(self, roots: ScopeRoots, engine_version: str, scope: Optional[AiToolScope]=None, drift_only: bool=False, lookup: Optional[AdapterLookup]=None, console: Optional[TerminalConsole]=None, git_host: bool=True, packs: Optional[PackSet]=None, logger: Optional[Logger]=None) -> None`
  - `def display(self, diagnostic: Diagnostic) -> None`
  - `async def diagnose(self) -> Diagnostic`
  - `async def doctor(self) -> ExitCode`
- `hscaffold.module.setup.check.verification.verification`: class `SetupVerification`
  - `def __init__(self, roots: ScopeRoots, engine_version: str, lookup: Optional[AdapterLookup]=None, logger: Optional[Logger]=None) -> None`
  - `def problems(self, diagnostic: Diagnostic) -> List[Tuple[str, str]]`
  - `def check(self, diagnostic: Diagnostic) -> None`
  - `async def verify(self) -> Diagnostic`

### T4.04

Commits on `origin/develop`: `71bb436c9` T4.04: GitLab adapter.

- No Python or TypeScript source module: nothing to pin.

### T4.05

Commits on `origin/develop`: `3ed5675ef` T4.05: Bitbucket adapter.

- No Python or TypeScript source module: nothing to pin.

### T4.06

Commits on `origin/develop`: `b82b1ff17` T4.06: Plain Git adapter.

- No Python or TypeScript source module: nothing to pin.

### T4.09

Commits on `origin/develop`: `023096ef0` T4.09: GitHub Projects adapter.

- No Python or TypeScript source module: nothing to pin.

### T4.10

Commits on `origin/develop`: `c9441fd80` T4.10: Jira adapter.

- No Python or TypeScript source module: nothing to pin.

### T4.11

Commits on `origin/develop`: `b9934432f` T4.11: GitLab issues and boards adapter.

- `hscaffold.extension.adapter.pm.gitlab.board.board`: class `GitLabIssueBoard`
  - `BOARD_NAME: ClassVar[str]`
  - `LABEL_COLOUR: ClassVar[str]`
  - `BAD_BOARD_CAUSE: ClassVar[str]`
  - `BAD_LABEL_CAUSE: ClassVar[str]`
  - `BAD_ACTION: ClassVar[str]`
  - `def __init__(self, client: GitLabIssueClient, logger: Optional[Logger]=None) -> None`
  - `def columns(self, operation: str) -> List[str]`
  - `def url(self, operation: str) -> str`
  - `def ensure_labels(self, operation: str, labels: List[str]) -> Dict[str, int]`
  - `def ensure(self, operation: str, mapping: Optional[ColumnMapping]=None) -> ProjectBoard`
- `hscaffold.extension.adapter.pm.gitlab.client.client`: class `GitLabIssueClient(ProjectToolClient)`
  - `ADAPTER_ID: ClassVar[str]`
  - `SERVICE: ClassVar[str]`
  - `CREDENTIAL: ClassVar[CredentialName]`
  - `DEFAULT_SITE: ClassVar[str]`
  - `API_PATH: ClassVar[str]`
  - `TOKEN_HEADER: ClassVar[str]`
  - `PAGE_SIZE_ITEMS: ClassVar[int]`
  - `RETRY_WAIT_S: ClassVar[float]`
  - `UNREACHABLE_ACTION: ClassVar[str]`
  - `NOT_JSON_ACTION: ClassVar[str]`
  - `NO_PROJECT_CAUSE: ClassVar[str]`
  - `NO_PROJECT_ACTION: ClassVar[str]`
  - `BAD_ID_CAUSE: ClassVar[str]`
  - `BAD_ID_ACTION: ClassVar[str]`
  - `REFUSED_CAUSE: ClassVar[str]`
  - `REFUSED_ACTION: ClassVar[str]`
  - `FORBIDDEN_CAUSE: ClassVar[str]`
  - `NOT_LIST_CAUSE: ClassVar[str]`
  - `NOT_OBJECT_CAUSE: ClassVar[str]`
  - `def __init__(self, site: Optional[str]=None, project: Optional[str]=None, store: Optional[CredentialStore]=None, retry_wait_s: Optional[float]=None, timeout_s: Optional[float]=None, logger: Optional[Logger]=None) -> None`
  - `def project_path(self, operation: str, path: str='') -> str`
  - `def issue_path(self, operation: str, tool_id: str, path: str='') -> str`
  - `def request(self, operation: str, method: str, path: str, query: Optional[Dict[str, str]]=None, body: Optional[Dict[str, JsonValue]]=None) -> JsonValue`
  - `def get_all(self, operation: str, path: str, query: Optional[Dict[str, str]]=None) -> List[Dict[str, JsonValue]]`
  - `def details(self, operation: str) -> Dict[str, JsonValue]`
- `hscaffold.extension.adapter.pm.gitlab.gitlab`: class `GitLabIssueAdapter(ProjectToolAdapter)`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `CAPABILITIES: ClassVar[FrozenSet[PmCapability]]`
  - `TOKEN_SCOPES: ClassVar[Dict[str, Tuple[str, ...]]]`
  - `FINGERPRINT_MARKER: ClassVar[str]`
  - `SELF_LINK: ClassVar[str]`
  - `ISSUE_QUERY: ClassVar[Dict[str, str]]`
  - `def __init__(self, project: Optional[ProjectManagementConfig]=None, mapping: Optional[ColumnMapping]=None, client: Optional[GitLabIssueClient]=None, logger: Optional[Logger]=None) -> None`
  - `def check_access(self) -> Union[AccessCheck, Degradation]`
  - `def ensure_project(self) -> Union[ProjectBoard, Degradation]`
  - `def columns(self) -> Union[List[str], Degradation]`
  - `def check_columns(self, mapping: ColumnMapping) -> List[TicketState]`
  - `def create_item(self, kind: BoardItemKind, roadmap_id: str, title: str, body: str, labels: List[str], milestone: Optional[str]) -> Union[BoardItem, Degradation]`
  - `def update_item(self, tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation]`
  - `def read_item(self, tool_id: str) -> Union[BoardItem, Degradation]`
  - `def list_items(self) -> List[BoardItem]`
  - `def link(self, kind: LinkKind, from_id: str, to_id: str) -> Union[ItemLink, Degradation]`
  - `def move_item(self, tool_id: str, state: TicketState) -> Union[BoardItem, Degradation]`
  - `def close_item(self, tool_id: str) -> Union[BoardItem, Degradation]`
  - `def ensure_milestone(self, name: str) -> Optional[Degradation]`
  - `def close_milestone(self, name: str) -> Optional[Degradation]`
  - `def ensure_labels(self, labels: List[str]) -> Optional[Degradation]`
  - `def assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]`
  - `def unassign(self, tool_id: str) -> Optional[Degradation]`
  - `def find_account(self, handle: str) -> Optional[ToolAccount]`
  - `def remove_label(self, tool_id: str, label: str) -> Optional[Degradation]`
  - `def file_issue(self, title: str, body: str, labels: List[str], fingerprint: str, kind: FiledIssueKind) -> Union[FiledIssue, Degradation]`
  - `def board_url(self) -> Optional[str]`
- `hscaffold.extension.adapter.pm.gitlab.link.link`: class `GitLabIssueLinks`
  - `OPERATION: ClassVar[str]`
  - `EPIC_LINK: ClassVar[str]`
  - `BLOCKED_LINK: ClassVar[str]`
  - `RELATED_LINK: ClassVar[str]`
  - `EPIC_MARKER: ClassVar[str]`
  - `def __init__(self, client: GitLabIssueClient, reader: GitLabIssueReader, logger: Optional[Logger]=None) -> None`
  - `def of_issue(self, operation: str, tool_id: str) -> List[Dict[str, JsonValue]]`
  - `def parent(self, from_id: str, to_id: str) -> ItemLink`
  - `def blocked_by(self, from_id: str, to_id: str) -> ItemLink`
- `hscaffold.extension.adapter.pm.gitlab.reader.reader`: class `GitLabIssueReader`
  - `ROADMAP_ID_PATTERN: ClassVar[str]`
  - `OPEN_COLUMN: ClassVar[str]`
  - `CLOSED_COLUMN: ClassVar[str]`
  - `SCOPE_SEPARATOR: ClassVar[str]`
  - `FINGERPRINT_PATTERN: ClassVar[str]`
  - `def __init__(self, mapping: Optional[ColumnMapping]=None, logger: Optional[Logger]=None) -> None`
  - `def roadmap_id(self, title: str) -> Optional[str]`
  - `def kind_of(self, roadmap_id: str) -> BoardItemKind`
  - `def fingerprint_of(self, issue: Dict[str, JsonValue]) -> Optional[str]`
  - `def account_of(self, user: JsonValue) -> Optional[ToolAccount]`
  - `def column_of(self, issue: Dict[str, JsonValue]) -> Optional[TicketState]`
  - `def stale_columns(self, issue: Dict[str, JsonValue], column: str) -> List[str]`
  - `def read(self, issue: Dict[str, JsonValue], links: List[Dict[str, JsonValue]]) -> Optional[BoardItem]`
