# 🧭 Planner facts: T9.48

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `d88798181` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T9.32** (open): `docs/technical/configuration.md`, `src/hscaffold/command/board/babysit/__init__.py`, `src/hscaffold/command/board/babysit/babysit.py`, `src/hscaffold/command/board/board.py`, `src/hscaffold/command/board/watch/__init__.py`, `src/hscaffold/command/board/watch/watch.py`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/app.yaml`, `src/hscaffold/conf/templates/board/watch/classifier.md`, `src/hscaffold/model/core/config/README.md`, `src/hscaffold/model/core/config/board/config.py`, `src/hscaffold/model/core/config/board/exception/__init__.py`, `src/hscaffold/model/core/config/board/exception/board_config_exceptions.py`, `src/hscaffold/model/core/config/board/watch/__init__.py`, `src/hscaffold/model/core/config/board/watch/exception/__init__.py`, `src/hscaffold/model/core/config/board/watch/exception/board_watch_config_exceptions.py`, `src/hscaffold/model/core/config/board/watch/watch.py`, `src/hscaffold/model/module/board/README.md`, `src/hscaffold/model/module/board/watch/__init__.py`, `src/hscaffold/model/module/board/watch/catalog/__init__.py`, `src/hscaffold/model/module/board/watch/catalog/catalog.py`, `src/hscaffold/model/module/board/watch/catalog/enums.py`, `src/hscaffold/model/module/board/watch/catalog/exception/__init__.py`, `src/hscaffold/model/module/board/watch/catalog/exception/board_watch_catalog_exceptions.py`, `src/hscaffold/model/module/board/watch/classification/__init__.py`, `src/hscaffold/model/module/board/watch/classification/classification.py`, `src/hscaffold/model/module/board/watch/classification/enums.py`, `src/hscaffold/model/module/board/watch/classification/exception/__init__.py`, `src/hscaffold/model/module/board/watch/classification/exception/comment_classification_exceptions.py`, `src/hscaffold/model/module/board/watch/comment/__init__.py`, `src/hscaffold/model/module/board/watch/comment/comment.py`, `src/hscaffold/model/module/board/watch/comment/exception/__init__.py`, `src/hscaffold/model/module/board/watch/comment/exception/watched_comment_exceptions.py`, `src/hscaffold/model/module/board/watch/enums.py`, `src/hscaffold/model/module/board/watch/exception/__init__.py`, `src/hscaffold/model/module/board/watch/exception/pull_request_watch_exceptions.py`, `src/hscaffold/model/module/board/watch/round/__init__.py`, `src/hscaffold/model/module/board/watch/round/exception/__init__.py`, `src/hscaffold/model/module/board/watch/round/exception/fix_round_exceptions.py`, `src/hscaffold/model/module/board/watch/round/round.py`, `src/hscaffold/model/module/board/watch/table/__init__.py`, `src/hscaffold/model/module/board/watch/table/exception/__init__.py`, `src/hscaffold/model/module/board/watch/table/exception/watch_table_exceptions.py`, `src/hscaffold/model/module/board/watch/table/table.py`, `src/hscaffold/model/module/board/watch/watch.py`, `src/hscaffold/model/module/mcp/README.md`, `src/hscaffold/model/module/mcp/argument/argument.py`, `src/hscaffold/model/module/mcp/argument/exception/__init__.py`, `src/hscaffold/model/module/mcp/argument/exception/mcp_tool_arguments_exceptions.py`, `src/hscaffold/model/module/mcp/catalog/entry/enums.py`, `src/hscaffold/module/board/README.md`, `src/hscaffold/module/board/watch/__init__.py`, `src/hscaffold/module/board/watch/bound/__init__.py`, `src/hscaffold/module/board/watch/bound/bound.py`, `src/hscaffold/module/board/watch/catalog/__init__.py`, `src/hscaffold/module/board/watch/catalog/catalog.py`, `src/hscaffold/module/board/watch/classifier/__init__.py`, `src/hscaffold/module/board/watch/classifier/classifier.py`, `src/hscaffold/module/board/watch/diff/__init__.py`, `src/hscaffold/module/board/watch/diff/diff.py`, `src/hscaffold/module/board/watch/exception/__init__.py`, `src/hscaffold/module/board/watch/exception/watch_errors.py`, `src/hscaffold/module/board/watch/fix/__init__.py`, `src/hscaffold/module/board/watch/fix/fix.py`, `src/hscaffold/module/board/watch/fix/wait/__init__.py`, `src/hscaffold/module/board/watch/fix/wait/wait.py`, `src/hscaffold/module/board/watch/host/__init__.py`, `src/hscaffold/module/board/watch/host/host.py`, `src/hscaffold/module/board/watch/judge/__init__.py`, `src/hscaffold/module/board/watch/judge/judge.py`, `src/hscaffold/module/board/watch/notice/__init__.py`, `src/hscaffold/module/board/watch/notice/notice.py`, `src/hscaffold/module/board/watch/record/__init__.py`, `src/hscaffold/module/board/watch/record/record.py`, `src/hscaffold/module/board/watch/sort/__init__.py`, `src/hscaffold/module/board/watch/sort/sort.py`, `src/hscaffold/module/board/watch/status/__init__.py`, `src/hscaffold/module/board/watch/status/status.py`, `src/hscaffold/module/board/watch/store/__init__.py`, `src/hscaffold/module/board/watch/store/store.py`, `src/hscaffold/module/board/watch/table/__init__.py`, `src/hscaffold/module/board/watch/table/table.py`, `src/hscaffold/module/board/watch/watch.py`, `src/hscaffold/module/mcp/README.md`, `src/hscaffold/module/mcp/server/factory/factory.py`, `src/hscaffold/module/mcp/tool/watch/__init__.py`, `src/hscaffold/module/mcp/tool/watch/watch.py`, `tests/command/board/babysit/test_babysit.py`, `tests/command/board/test_board.py`, `tests/command/board/watch/test_watch.py`, `tests/contract/mcp/catalog/contract.py`, `tests/contract/mcp/catalog/test_catalog.py`, `tests/contract/mcp/server/conftest.py`, `tests/contract/mcp/server/test_stdio.py`, `tests/contract/mcp/server/test_untrusted.py`, `tests/model/core/config/board/test_config.py`, `tests/model/core/config/board/watch/test_watch.py`, `tests/model/module/board/watch/catalog/test_catalog.py`, `tests/model/module/board/watch/catalog/test_enums.py`, `tests/model/module/board/watch/classification/test_classification.py`, `tests/model/module/board/watch/classification/test_enums.py`, `tests/model/module/board/watch/comment/test_comment.py`, `tests/model/module/board/watch/round/test_round.py`, `tests/model/module/board/watch/table/test_table.py`, `tests/model/module/board/watch/test_enums.py`, `tests/model/module/board/watch/test_watch.py`, `tests/model/module/mcp/argument/test_argument.py`, `tests/model/module/mcp/catalog/entry/test_enums.py`, `tests/module/board/watch/bound/test_bound.py`, `tests/module/board/watch/catalog/test_catalog.py`, `tests/module/board/watch/classifier/stand_in_classifier.py`, `tests/module/board/watch/classifier/test_classifier.py`, `tests/module/board/watch/diff/test_diff.py`, `tests/module/board/watch/exception/test_watch_errors.py`, `tests/module/board/watch/fix/wait/test_wait.py`, `tests/module/board/watch/notice/recording_sink.py`, `tests/module/board/watch/notice/test_notice.py`, `tests/module/board/watch/sort/test_sort.py`, `tests/module/board/watch/status/test_status.py`, `tests/module/board/watch/store/test_store.py`, `tests/module/board/watch/table/test_table.py`, `tests/module/board/watch/watch/conftest.py`, `tests/module/board/watch/watch/fake/classifier.py`, `tests/module/board/watch/watch/fake/host.py`, `tests/module/board/watch/watch/fake/lookup.py`, `tests/module/board/watch/watch/fake/sink.py`, `tests/module/board/watch/watch/helpers.py`, `tests/module/board/watch/watch/test_fix.py`, `tests/module/board/watch/watch/test_safety.py`, `tests/module/board/watch/watch/test_sorting.py`, `tests/module/board/watch/watch/test_status.py`, `tests/module/mcp/server/factory/test_factory.py`, `tests/module/mcp/tool/watch/counting_classifier.py`, `tests/module/mcp/tool/watch/spy_board.py`, `tests/module/mcp/tool/watch/stand_in_lookup.py`, `tests/module/mcp/tool/watch/test_watch.py`
- **T9.62** (open): `docs/technical/parity.md`, `src/hscaffold/command/README.md`, `src/hscaffold/command/hscaffold.py`, `src/hscaffold/command/rule/git/__init__.py`, `src/hscaffold/command/rule/git/git.py`, `src/hscaffold/command/ticket/ticket.py`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/app.yaml`, `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/automerge.yml`, `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/pull.yml`, `src/hscaffold/conf/templates/adapter/git/github/pipeline/automerge.yml`, `src/hscaffold/conf/templates/adapter/git/github/pipeline/ci.yml`, `src/hscaffold/conf/templates/adapter/git/github/pipeline/pull.yml`, `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/automerge.yml`, `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/pull.yml`, `src/hscaffold/conf/templates/rule/hook/pre-commit.txt`, `src/hscaffold/conf/templates/rule/hook/pre-push.txt`, `src/hscaffold/extension/adapter/ai/claude/README.md`, `src/hscaffold/extension/adapter/ai/claude/claude.py`, `src/hscaffold/extension/pack/python/README.md`, `src/hscaffold/model/extension/adapter/ai/run/request/exception/__init__.py`, `src/hscaffold/model/extension/adapter/ai/run/request/exception/agent_request_exceptions.py`, `src/hscaffold/model/extension/adapter/ai/run/request/request.py`, `src/hscaffold/model/module/rule/README.md`, `src/hscaffold/model/module/rule/hook/owner/__init__.py`, `src/hscaffold/model/module/rule/hook/owner/exception/__init__.py`, `src/hscaffold/model/module/rule/hook/owner/exception/failure_owners_exceptions.py`, `src/hscaffold/model/module/rule/hook/owner/owner.py`, `src/hscaffold/module/rule/README.md`, `src/hscaffold/module/rule/hook/check/check.py`, `src/hscaffold/module/rule/hook/check/failure/__init__.py`, `src/hscaffold/module/rule/hook/check/failure/failure.py`, `src/hscaffold/module/rule/hook/check/failure/owner/__init__.py`, `src/hscaffold/module/rule/hook/check/failure/owner/owner.py`, `src/hscaffold/module/rule/hook/git/__init__.py`, `src/hscaffold/module/rule/hook/git/commit/__init__.py`, `src/hscaffold/module/rule/hook/git/commit/commit.py`, `src/hscaffold/module/rule/hook/git/flow/__init__.py`, `src/hscaffold/module/rule/hook/git/flow/flow.py`, `src/hscaffold/module/rule/hook/git/git.py`, `src/hscaffold/module/rule/hook/git/push/__init__.py`, `src/hscaffold/module/rule/hook/git/push/push.py`, `src/hscaffold/module/rule/hook/git/setup/__init__.py`, `src/hscaffold/module/rule/hook/git/setup/setup.py`, `src/hscaffold/module/rule/hook/guard/role/role.py`, `src/hscaffold/module/setup/README.md`, `src/hscaffold/module/setup/generation/pipeline/agent/__init__.py`, `src/hscaffold/module/setup/generation/pipeline/agent/agent.py`, `src/hscaffold/module/setup/generation/pipeline/automerge/__init__.py`, `src/hscaffold/module/setup/generation/pipeline/automerge/automerge.py`, `src/hscaffold/module/setup/generation/pipeline/render.py`, `tests/command/rule/git/test_git.py`, `tests/command/ticket/ticket/test_setup.py`, `tests/e2e/parity/git/test_flow.py`, `tests/e2e/parity/git/test_publish.py`, `tests/e2e/parity/start/test_group.py`, `tests/e2e/parity/team/test_role.py`, `tests/extension/adapter/ai/claude/claude/test_headless.py`, `tests/extension/adapter/git/pipeline/project/image/test_tag.py`, `tests/extension/adapter/git/pipeline/project/test_bare.py`, `tests/extension/adapter/git/pipeline/release/today/bitbucket.txt`, `tests/extension/adapter/git/pipeline/release/today/github.txt`, `tests/extension/adapter/git/pipeline/release/today/gitlab.txt`, `tests/extension/pack/python/hook/test_set.py`, `tests/model/extension/adapter/ai/run/request/test_request.py`, `tests/model/module/rule/hook/owner/exception/test_failure_owners_exceptions.py`, `tests/model/module/rule/hook/owner/test_owner.py`, `tests/module/rule/hook/check/failure/owner/test_owner.py`, `tests/module/rule/hook/check/failure/test_failure.py`, `tests/module/rule/hook/check/other/test_other.py`, `tests/module/rule/hook/git/commit/test_commit.py`, `tests/module/rule/hook/git/flow/test_flow.py`, `tests/module/rule/hook/git/push/test_push.py`, `tests/module/rule/hook/git/setup/test_setup.py`, `tests/module/rule/hook/git/test_git.py`, `tests/module/rule/hook/guard/role/test_role.py`, `tests/module/setup/generation/pipeline/agent/test_agent.py`, `tests/module/setup/generation/pipeline/automerge/test_automerge.py`, `tests/module/setup/generation/pipeline/test_release.py`

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `docs/technical/configuration.md` | T9.32 |
| `docs/technical/parity.md` | T9.62 |
| `packaging/README.md` | free |
| `pyproject.toml` | free |
| `src/hscaffold/README.md` | free |
| `src/hscaffold/command/README.md` | T9.62 |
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

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/command/lifecycle/company.py, src/hscaffold/core/config/file.py, src/hscaffold/engine/managed/override, src/hscaffold/extension/registry/source/source.py, src/hscaffold/model/core/config/harness, src/hscaffold/module/adoption/review, src/hscaffold/module/lifecycle/company, src/hscaffold/module/setup/wizard, tests/core/config, tests/module/lifecycle/company). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

| Folder | Python files | Open tickets adding files |
| --- | --- | --- |
| `tests/core/config` | 5 of 5 | none |

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T9.41

Commits on `origin/develop`: `b5780c2ba` T9.41: The pack index and pack licences.

- `hscaffold.extension.registry.registry`: class `Registry`
  - `VERSION_ATTRIBUTE: ClassVar[str]`
  - `def __init__(self, contracts: Optional[List[RegistryContract]]=None, paths: Optional[List[str]]=None, packs: Optional[PackSource]=None, logger: Optional[Logger]=None) -> None`
  - `def kinds(self) -> List[RegistryKind]`
  - `def scan(self, kind: RegistryKind) -> List[RegistryEntry]`
  - `def names(self, kind: RegistryKind) -> List[str]`
  - `def get(self, kind: RegistryKind, name: str) -> type`
  - `def verify(self, entry: RegistryEntry, implementation: type) -> str`
  - `def describe(self, kind: RegistryKind, name: str) -> RegistryEntry`
  - `def check(self, kind: RegistryKind, name: str) -> str`
  - `def reload(self) -> None`
  - `def pins(self) -> List[PackPin]`
  - `async def fetch(self, kind: PackKind, source: str, version: Optional[str]=None, indexes: Optional[Sequence[PackIndexConfig]]=None) -> PackPreview`
- `hscaffold.extension.registry.source.exception`: re-exports `SEPackSourceBaseError`, `SEPackSourceCredentialError`, `SEPackSourceEngineRangeError`, `SEPackSourceError`, `SEPackSourceIndexError`, `SEPackSourceIndexMissingError`, `SEPackSourceIndexNameError`, `SEPackSourceIndexUnsignedError`, `SEPackSourceLockError`, `SEPackSourceManifestError`, `SEPackSourceNotNeutralError`, `SEPackSourceReadError`, `SEPackSourceSignatureError`, `SEPackSourceUnreachableError`, `SEPackSourceUnsignedError`, `SEPackSourceWithdrawnError`, `SEPackSourceWriteError`
- `hscaffold.extension.registry.source.exception.pack_source_errors`: class `SEPackSourceError(SEError)`; class `SEPackSourceBaseError(SEPackSourceError)`; class `SEPackSourceCredentialError(SEPackSourceError)`; class `SEPackSourceEngineRangeError(SEPackSourceError)`; class `SEPackSourceIndexError(SEPackSourceError)`; class `SEPackSourceIndexMissingError(SEPackSourceError)`; class `SEPackSourceIndexNameError(SEPackSourceError)`; class `SEPackSourceIndexUnsignedError(SEPackSourceError)`; class `SEPackSourceLockError(SEPackSourceError)`; class `SEPackSourceManifestError(SEPackSourceError)`; class `SEPackSourceNotNeutralError(SEPackSourceError)`; class `SEPackSourceReadError(SEPackSourceError)`; class `SEPackSourceSignatureError(SEPackSourceError)`; class `SEPackSourceUnreachableError(SEPackSourceError)`; class `SEPackSourceUnsignedError(SEPackSourceError)`; class `SEPackSourceWithdrawnError(SEPackSourceError)`; class `SEPackSourceWriteError(SEPackSourceError)`
- `hscaffold.extension.registry.source.index.index`: class `PackIndexFile`
  - `TEMP_FOLDER: ClassVar[str]`
  - `TEMP_PREFIX: ClassVar[str]`
  - `def __init__(self, root: Path, repository: Optional[PackRepository]=None, logger: Optional[Logger]=None) -> None`
  - `def load(self, folder: Path) -> PackIndex`
  - `async def read(self, index: PackIndexConfig) -> PackIndex`
  - `async def resolve(self, kind: PackKind, name: str, indexes: Sequence[PackIndexConfig]) -> PackIndexMatch`
  - `async def withdrawn(self, pins: Sequence[PackPin], indexes: Sequence[PackIndexConfig]) -> List[PackIndexMatch]`
- `hscaffold.extension.registry.source.source`: class `PackSource`
  - `TEMP_FOLDER: ClassVar[str]`
  - `TEMP_PREFIX: ClassVar[str]`
  - `NAME_PATTERN: ClassVar[str]`
  - `def __init__(self, root: Path, engine_version: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def is_name(self, source: str) -> bool`
  - `def pinned(self) -> List[PackPin]`
  - `def install(self, preview: PackPreview, trusted_name: Optional[str]=None) -> PackPin`
  - `def discard(self, preview: PackPreview) -> None`
  - `def remove(self, kind: PackKind, name: str) -> PackPin`
  - `async def preview(self, kind: PackKind, source: str, version: Optional[str]=None, indexes: Optional[Sequence[PackIndexConfig]]=None) -> PackPreview`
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
  - `@property def language_ids(self) -> List[str]`
  - `def check_toolchains(self, toolchains: Sequence[PackToolchains]) -> None`
  - `def without_default_toolchains(self, toolchains: Sequence[PackToolchains]) -> HarnessConfig`
- `hscaffold.model.core.config.harness.pack.config`: class `PacksConfig(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `index: List[PackIndexConfig]`
- `hscaffold.model.core.config.harness.pack.exception`: re-exports `SEInvalidPacksConfigException`, `SEPacksConfigInvalidIndex`
- `hscaffold.model.core.config.harness.pack.exception.packs_config_exceptions`: class `SEInvalidPacksConfigException(SEInvalidModelException)`; class `SEPacksConfigInvalidIndex(SEInvalidPacksConfigException)`
- `hscaffold.model.core.config.harness.pack.index.exception`: re-exports `SEInvalidPackIndexConfigException`, `SEPackIndexConfigInvalidTag`, `SEPackIndexConfigInvalidUrl`
- `hscaffold.model.core.config.harness.pack.index.exception.pack_index_config_exceptions`: class `SEInvalidPackIndexConfigException(SEInvalidModelException)`; class `SEPackIndexConfigInvalidTag(SEInvalidPackIndexConfigException)`; class `SEPackIndexConfigInvalidUrl(SEInvalidPackIndexConfigException)`
- `hscaffold.model.core.config.harness.pack.index.index`: class `PackIndexConfig(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `CREDENTIAL_SCHEMES: ClassVar[Tuple[str, ...]]`
  - `url: str`
  - `tag: str`
  - `@property def reference(self) -> str`
- `hscaffold.model.extension.registry.source.index.entry.entry`: class `PackIndexEntry(BaseModel)`
  - `NAME_PATTERN: ClassVar[str]`
  - `CREDENTIAL_SCHEMES: ClassVar[Tuple[str, ...]]`
  - `name: str`
  - `kind: PackKind`
  - `source: str`
  - `owner: str`
  - `licence: Optional[str]`
  - `homepage: Optional[str]`
  - `withdrawn: Optional[str]`
  - `@property def is_withdrawn(self) -> bool`
- `hscaffold.model.extension.registry.source.index.entry.exception`: re-exports `SEInvalidPackIndexEntryException`, `SEPackIndexEntryInvalidHomepage`, `SEPackIndexEntryInvalidKind`, `SEPackIndexEntryInvalidLicence`, `SEPackIndexEntryInvalidName`, `SEPackIndexEntryInvalidOwner`, `SEPackIndexEntryInvalidSource`, `SEPackIndexEntryInvalidWithdrawn`
- `hscaffold.model.extension.registry.source.index.entry.exception.pack_index_entry_exceptions`: class `SEInvalidPackIndexEntryException(SEInvalidModelException)`; class `SEPackIndexEntryInvalidHomepage(SEInvalidPackIndexEntryException)`; class `SEPackIndexEntryInvalidKind(SEInvalidPackIndexEntryException)`; class `SEPackIndexEntryInvalidLicence(SEInvalidPackIndexEntryException)`; class `SEPackIndexEntryInvalidName(SEInvalidPackIndexEntryException)`; class `SEPackIndexEntryInvalidOwner(SEInvalidPackIndexEntryException)`; class `SEPackIndexEntryInvalidSource(SEInvalidPackIndexEntryException)`; class `SEPackIndexEntryInvalidWithdrawn(SEInvalidPackIndexEntryException)`
- `hscaffold.model.extension.registry.source.index.exception`: re-exports `SEInvalidPackIndexException`, `SEPackIndexDuplicateName`, `SEPackIndexInvalidPacks`
- `hscaffold.model.extension.registry.source.index.exception.pack_index_exceptions`: class `SEInvalidPackIndexException(SEInvalidModelException)`; class `SEPackIndexDuplicateName(SEInvalidPackIndexException)`; class `SEPackIndexInvalidPacks(SEInvalidPackIndexException)`
- `hscaffold.model.extension.registry.source.index.index`: class `PackIndex(BaseModel)`
  - `FILE_NAME: ClassVar[str]`
  - `packs: List[PackIndexEntry]`
  - `def find(self, name: str) -> Optional[PackIndexEntry]`
- `hscaffold.model.extension.registry.source.index.match.exception`: re-exports `SEInvalidPackIndexMatchException`, `SEPackIndexMatchInvalidEntry`, `SEPackIndexMatchInvalidIndex`
- `hscaffold.model.extension.registry.source.index.match.exception.pack_index_match_exceptions`: class `SEInvalidPackIndexMatchException(SEInvalidModelException)`; class `SEPackIndexMatchInvalidEntry(SEInvalidPackIndexMatchException)`; class `SEPackIndexMatchInvalidIndex(SEInvalidPackIndexMatchException)`
- `hscaffold.model.extension.registry.source.index.match.match`: class `PackIndexMatch(BaseModel)`
  - `entry: PackIndexEntry`
  - `index: str`
- `hscaffold.model.extension.registry.source.licence.exception`: re-exports `SEInvalidPackLicenceException`, `SEPackLicenceInvalidText`
- `hscaffold.model.extension.registry.source.licence.exception.pack_licence_exceptions`: class `SEInvalidPackLicenceException(SEInvalidModelException)`; class `SEPackLicenceInvalidText(SEInvalidPackLicenceException)`
- `hscaffold.model.extension.registry.source.licence.licence`: class `PackLicence(BaseModel)`
  - `PROPRIETARY: ClassVar[str]`
  - `NOT_STATED: ClassVar[str]`
  - `SPDX_PATTERN: ClassVar[str]`
  - `text: str`
  - `@property def terms(self) -> Optional[str]`
- `hscaffold.model.extension.registry.source.link.exception`: re-exports `SEInvalidPackLinkException`, `SEPackLinkInvalidUrl`
- `hscaffold.model.extension.registry.source.link.exception.pack_link_exceptions`: class `SEInvalidPackLinkException(SEInvalidModelException)`; class `SEPackLinkInvalidUrl(SEInvalidPackLinkException)`
- `hscaffold.model.extension.registry.source.link.link`: class `PackLink(BaseModel)`
  - `SCHEMES: ClassVar[Tuple[str, ...]]`
  - `url: str`
- `hscaffold.model.extension.registry.source.manifest.exception`: re-exports `SEInvalidPackManifestException`, `SEPackManifestInvalidEngine`, `SEPackManifestInvalidExtends`, `SEPackManifestInvalidHomepage`, `SEPackManifestInvalidKind`, `SEPackManifestInvalidLicence`, `SEPackManifestInvalidName`
- `hscaffold.model.extension.registry.source.manifest.exception.pack_manifest_exceptions`: class `SEInvalidPackManifestException(SEInvalidModelException)`; class `SEPackManifestInvalidEngine(SEInvalidPackManifestException)`; class `SEPackManifestInvalidExtends(SEInvalidPackManifestException)`; class `SEPackManifestInvalidHomepage(SEInvalidPackManifestException)`; class `SEPackManifestInvalidKind(SEInvalidPackManifestException)`; class `SEPackManifestInvalidLicence(SEInvalidPackManifestException)`; class `SEPackManifestInvalidName(SEInvalidPackManifestException)`
- `hscaffold.model.extension.registry.source.manifest.manifest`: class `PackManifest(BaseModel)`
  - `FILE_NAME: ClassVar[str]`
  - `NAME_PATTERN: ClassVar[str]`
  - `kind: PackKind`
  - `name: str`
  - `engine: str`
  - `licence: Optional[str]`
  - `homepage: Optional[str]`
  - `extends: Optional[str]`
  - `def base(self) -> Optional[PackBase]`
  - `def engine_range(self) -> EngineRange`
- `hscaffold.model.extension.registry.source.pin.exception`: re-exports `SEInvalidPackPinException`, `SEPackPinInvalidBase`, `SEPackPinInvalidEngine`, `SEPackPinInvalidHash`, `SEPackPinInvalidIndex`, `SEPackPinInvalidKind`, `SEPackPinInvalidLicence`, `SEPackPinInvalidName`, `SEPackPinInvalidPrevious`, `SEPackPinInvalidSignature`, `SEPackPinInvalidSource`, `SEPackPinInvalidVersion`
- `hscaffold.model.extension.registry.source.pin.exception.pack_pin_exceptions`: class `SEInvalidPackPinException(SEInvalidModelException)`; class `SEPackPinInvalidBase(SEInvalidPackPinException)`; class `SEPackPinInvalidEngine(SEInvalidPackPinException)`; class `SEPackPinInvalidHash(SEInvalidPackPinException)`; class `SEPackPinInvalidIndex(SEInvalidPackPinException)`; class `SEPackPinInvalidKind(SEInvalidPackPinException)`; class `SEPackPinInvalidLicence(SEInvalidPackPinException)`; class `SEPackPinInvalidName(SEInvalidPackPinException)`; class `SEPackPinInvalidPrevious(SEInvalidPackPinException)`; class `SEPackPinInvalidSignature(SEInvalidPackPinException)`; class `SEPackPinInvalidSource(SEInvalidPackPinException)`; class `SEPackPinInvalidVersion(SEInvalidPackPinException)`
- `hscaffold.model.extension.registry.source.pin.pin`: class `PackPin(BaseModel)`
  - `UNSIGNED: ClassVar[str]`
  - `NAME_PATTERN: ClassVar[str]`
  - `VERSION_PATTERN: ClassVar[str]`
  - `BASE_PATTERN: ClassVar[str]`
  - `SIGNATURE_PATTERN: ClassVar[str]`
  - `HASH_PATTERN: ClassVar[str]`
  - `CREDENTIAL_SCHEMES: ClassVar[Tuple[str, ...]]`
  - `VERSION_FIELD: ClassVar[str]`
  - `kind: PackKind`
  - `name: str`
  - `source: str`
  - `version: str`
  - `engine: str`
  - `signature: str`
  - `hash: str`
  - `previous: Optional[str]`
  - `licence: Optional[str]`
  - `index: Optional[str]`
  - `base: Optional[str]`
  - `@property def signed(self) -> bool`
- `hscaffold.model.extension.registry.source.preview.exception`: re-exports `SEInvalidPackPreviewException`, `SEPackPreviewInvalidCheckout`, `SEPackPreviewInvalidFiles`, `SEPackPreviewInvalidHomepage`, `SEPackPreviewInvalidLicenceChanged`, `SEPackPreviewInvalidPin`, `SEPackPreviewInvalidPreviousLicence`
- `hscaffold.model.extension.registry.source.preview.exception.pack_preview_exceptions`: class `SEInvalidPackPreviewException(SEInvalidModelException)`; class `SEPackPreviewInvalidCheckout(SEInvalidPackPreviewException)`; class `SEPackPreviewInvalidFiles(SEInvalidPackPreviewException)`; class `SEPackPreviewInvalidHomepage(SEInvalidPackPreviewException)`; class `SEPackPreviewInvalidLicenceChanged(SEInvalidPackPreviewException)`; class `SEPackPreviewInvalidPin(SEInvalidPackPreviewException)`; class `SEPackPreviewInvalidPreviousLicence(SEInvalidPackPreviewException)`
- `hscaffold.model.extension.registry.source.preview.preview`: class `PackPreview(BaseModel)`
  - `NOT_STATED: ClassVar[str]`
  - `pin: PackPin`
  - `files: List[str]`
  - `checkout: Path`
  - `homepage: Optional[str]`
- … 42 more line(s) left out: read the files above.

### T9.44

Commits on `origin/develop`: `6e227ce8b` T9.44: Neutral agent and skill packs rendered into every adapter.

- `hscaffold.core.agent.exception`: re-exports `SEAgentPackBodyMissing`, `SEAgentPackError`, `SEAgentPackFileInvalid`, `SEAgentPackFileUnreadable`, `SEAgentPackSectionInvalid`
- `hscaffold.core.agent.exception.agent_pack_errors`: class `SEAgentPackError(SEError)`; class `SEAgentPackBodyMissing(SEAgentPackError)`; class `SEAgentPackFileInvalid(SEAgentPackError)`; class `SEAgentPackFileUnreadable(SEAgentPackError)`; class `SEAgentPackSectionInvalid(SEAgentPackError)`
- `hscaffold.core.agent.pack.pack`: class `AgentPackFile`
  - `SECTION: ClassVar[str]`
  - `BODY_OWNER: ClassVar[Tuple[str, ...]]`
  - `PACK_FOLDER: ClassVar[str]`
  - `BODY_SUFFIX: ClassVar[str]`
  - `SECTION_KEYS: ClassVar[Tuple[str, ...]]`
  - `TEXT_KEYS: ClassVar[Tuple[str, ...]]`
  - `FRONT_MATTER_PATTERN: ClassVar[str]`
  - `def __init__(self, app_config: Optional[AppConfigFile]=None, logger: Optional[Logger]=None) -> None`
  - `def body_path(self, kind: AgentKind) -> Path`
  - `def read(self) -> AgentPack`
  - `def parse(self, kind: str, text: str) -> AgentDefinition`
  - `def read_folder(self, folder: Path) -> AgentPack`
- `hscaffold.core.skill.exception`: re-exports `SESkillCatalogInvalid`, `SESkillError`, `SESkillPackInvalid`, `SESkillPackUnreadable`
- `hscaffold.core.skill.exception.skill_errors`: class `SESkillError(SEError)`; class `SESkillCatalogInvalid(SESkillError)`; class `SESkillPackInvalid(SESkillError)`; class `SESkillPackUnreadable(SESkillError)`
- `hscaffold.core.skill.pack.pack`: class `SkillPackFile`
  - `OWNER: ClassVar[Tuple[str, ...]]`
  - `FILE_NAME: ClassVar[str]`
  - `BODY_KEY: ClassVar[str]`
  - `FRONT_MATTER_PATTERN: ClassVar[str]`
  - `def __init__(self, app_config: Optional[AppConfigFile]=None, logger: Optional[Logger]=None) -> None`
  - `def folder(self) -> Path`
  - `def names(self) -> List[str]`
  - `def path(self, name: str) -> Path`
  - `def parse(self, name: str, text: str) -> SkillDefinition`
  - `def read(self) -> List[SkillDefinition]`
- `hscaffold.engine.managed.agent.agent`: class `AgentPackResolver`
  - `TEAM_FOLDER_PARTS: ClassVar[Tuple[str, ...]]`
  - `SUFFIX: ClassVar[str]`
  - `def __init__(self, root: Path, packs: Optional[AgentPackFile]=None, source: Optional[PackSource]=None, store: Optional[PackStore]=None, engine_version: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def pinned(self) -> List[AgentPack]`
  - `def team_folder(self) -> Path`
  - `def team(self) -> List[PackExtension]`
  - `def resolve(self) -> AgentPack`
- `hscaffold.engine.managed.override.neutral.neutral`: class `NeutralOverride`
  - `AGENT_FOLDER: ClassVar[str]`
  - `SKILL_FOLDER: ClassVar[str]`
  - `SKILL_FILE: ClassVar[str]`
  - `def __init__(self, root: Path, overrides: Optional[OverrideFolder]=None, logger: Optional[Logger]=None) -> None`
  - `def agent_path(self, kind: AgentKind) -> str`
  - `def skill_path(self, name: str) -> str`
  - `def agent(self, definition: AgentDefinition) -> AgentDefinition`
  - `def skill(self, name: str, text: str) -> str`
  - `def applied(self) -> List[str]`
- `hscaffold.engine.managed.override.override`: class `OverrideFolder`
  - `DEFAULT_FOLDER: ClassVar[str]`
  - `HEADER_TEXT: ClassVar[str]`
  - `THREE_WAY_TEXT: ClassVar[str]`
  - `JSON_SUFFIXES: ClassVar[FrozenSet[str]]`
  - `YAML_SUFFIXES: ClassVar[FrozenSet[str]]`
  - `TOML_SUFFIXES: ClassVar[FrozenSet[str]]`
  - `STYLES_SECTION: ClassVar[str]`
  - `TEAM_OWNED_CAUSE: ClassVar[str]`
  - `TEAM_OWNED_ACTION: ClassVar[str]`
  - `NEUTRAL_FOLDERS: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, root: Path, folder: Optional[str]=None, comment_styles: Optional[Mapping[str, CommentStyle]]=None, app_config: Optional[AppConfigFile]=None, team_owned: Optional[Iterable[str]]=None, logger: Optional[Logger]=None) -> None`
  - `def target_format(self, path: str) -> OverrideFormat`
  - `def header(self, path: str) -> str`
  - `def three_way_header(self, path: str) -> str`
  - `def parse(self, path: str, text: str) -> Override`
  - `def merge_override(self, generated: str, override: Override) -> str`
  - `def is_neutral(self, target: str) -> bool`
  - `def targets(self) -> List[str]`
  - `def neutral_targets(self) -> List[str]`
  - `def read(self, target: str) -> Optional[Override]`
  - `def refused(self) -> List[str]`
  - `def orphans(self, generated: Iterable[str]) -> List[str]`
  - `def merge_all(self, rendered: Mapping[str, str]) -> OverrideReport`
- `hscaffold.engine.managed.render.render`: class `AdapterFileRender`
  - `def __init__(self, scope_root: Path, agents: Optional[AgentPackResolver]=None, neutral: Optional[NeutralOverride]=None, logger: Optional[Logger]=None) -> None`
  - `def pack(self) -> AgentPack`
  - `def render(self, adapter: AiToolAdapter, spec: FileSpec, templates: Sequence[Template], config: HarnessConfig) -> str`
- `hscaffold.extension.adapter.ai.antigravity.antigravity`: class `AntigravityAdapter(AiToolAdapter[AntigravityOutputReader])`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `EXECUTABLE: ClassVar[str]`
  - `CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]]`
  - `GLOBAL_ROOT: ClassVar[Optional[str]]`
  - `RULES_INDEX_NAME: ClassVar[str]`
  - `USER_SETTINGS_PATH: ClassVar[str]`
  - `PROJECT_KINDS: ClassVar[Tuple[FileKind, ...]]`
  - `GLOBAL_KINDS: ClassVar[Tuple[FileKind, ...]]`
  - `VERSION_TIMEOUT_S: ClassVar[int]`
  - `PROJECT_PREFIX: ClassVar[str]`
  - `INSTRUCTIONS_FILE: ClassVar[str]`
  - `PROMPT_OPTION: ClassVar[str]`
  - `MODEL_OPTION: ClassVar[str]`
  - `FORMAT_OPTIONS: ClassVar[Tuple[str, str]]`
  - `TEMPLATES: ClassVar[Tuple[Tuple[FileKind, str, str, bool], ...]]`
  - `TOOL_FOLDERS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]]`
  - `KEY_MANAGED_PATHS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]]`
  - `INSTRUCTION_PATHS: ClassVar[Tuple[str, ...]]`
  - `INSTRUCTION_GLOBS: ClassVar[Tuple[Tuple[str, str], ...]]`
  - `TIER_MODELS: ClassVar[Dict[AgentTier, str]]`
  - `TOOL_NAMES: ClassVar[Dict[AgentTool, Tuple[str, ...]]]`
  - `FORBIDDEN_ACTIONS: ClassVar[Tuple[str, ...]]`
  - `LACKS: ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]]`
  - `CI_LACKS: ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]]`
  - `def __init__(self, executable: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def render_agent(self, agent: AgentDefinition) -> str`
- `hscaffold.extension.adapter.ai.claude.claude`: class `ClaudeCodeAdapter(AiToolAdapter[ClaudeCodeOutputReader])`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `EXECUTABLE: ClassVar[str]`
  - `CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]]`
  - `CATALOG_PROVIDER: ClassVar[Optional[str]]`
  - `REASONING_ARGUMENTS: ClassVar[Tuple[str, ...]]`
  - `TURN_ARGUMENTS: ClassVar[Tuple[str, ...]]`
  - `INVOCATION_SETTING: ClassVar[Optional[Tuple[str, str]]]`
  - `SKILL_DESCRIPTION_MAX: ClassVar[Optional[int]]`
  - `QUESTION_SKILL_TEMPLATE: ClassVar[str]`
  - `QUESTION_TOOL_NOTE: ClassVar[str]`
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
  - `HOOK_EVENTS: ClassVar[Dict[str, str]]`
  - `HOOK_COMMAND_PREFIX: ClassVar[str]`
  - `TOOL_NAMES: ClassVar[Dict[AgentTool, Tuple[str, ...]]]`
  - `OUTPUT_FORMAT: ClassVar[str]`
  - `FORBIDDEN_ACTIONS: ClassVar[Tuple[str, ...]]`
  - `TOOL_FOLDERS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]]`
  - `FOLDER_EXCEPTIONS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]]`
  - `KEY_MANAGED_PATHS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]]`
  - `INSTRUCTION_PATHS: ClassVar[Tuple[str, ...]]`
  - `LACKS: ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]]`
  - `DESKTOP_LACKS: ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]]`
  - `def __init__(self, executable: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def rule_layout(self) -> Optional[RuleLayout]`
  - `def instruction_reader(self) -> Optional[InstructionReader]`
  - `def hook_mapping(self) -> Optional[HookMapping]`
  - `def desktop_profile(self) -> DesktopProfile`
  - `def templates(self) -> List[Template]`
  - `def settings_problems(self, settings: Dict[str, JsonValue]) -> List[str]`
  - `def finish_file(self, spec: FileSpec, text: str) -> str`
- … 307 more line(s) left out: read the files above.

### T9.45

Commits on `origin/develop`: `761fffd38` T9.45: Layered packs that extend another, with a three-way merge.

- `hscaffold.command.workflow`: class `WorkflowCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `UPDATE_HELP: ClassVar[str]`
  - `NEW_HELP: ClassVar[str]`
  - `CHECK_HELP: ClassVar[str]`
  - `EXPLAIN_HELP: ClassVar[str]`
  - `DRY_RUN_HELP: ClassVar[str]`
  - `YES_HELP: ClassVar[str]`
  - `ROLLBACK_HELP: ClassVar[str]`
  - `FROM_HELP: ClassVar[str]`
  - `NAME_HELP: ClassVar[str]`
  - `COPY_HELP: ClassVar[str]`
  - `PACK_HELP: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def register(self, app: typer.Typer) -> None`
  - `def update(self, ctx: typer.Context, dry_run: Annotated[bool, typer.Option('--dry-run', help=WorkflowCommand.DRY_RUN_HELP)]=False, yes: Annotated[bool, typer.Option('--yes', help=WorkflowCommand.YES_HELP)]=False, rollback: Annotated[Optional[str], typer.Option('--rollback', metavar='PACK', help=WorkflowCommand.ROLLBACK_HELP)]=None) -> None`
  - `def new(self, ctx: typer.Context, source: Annotated[str, typer.Option('--from', help=WorkflowCommand.FROM_HELP)]='default', name: Annotated[Optional[str], typer.Option('--name', help=WorkflowCommand.NAME_HELP)]=None, copy: Annotated[bool, typer.Option('--copy', help=WorkflowCommand.COPY_HELP)]=False, yes: Annotated[bool, typer.Option('--yes', help=WorkflowCommand.YES_HELP)]=False) -> None`
  - `def check(self, ctx: typer.Context, name: Annotated[str, typer.Argument(metavar='NAME', help=WorkflowCommand.PACK_HELP)]='default') -> None`
  - `def explain(self, ctx: typer.Context, name: Annotated[str, typer.Argument(metavar='NAME', help=WorkflowCommand.PACK_HELP)]='default') -> None`
- `hscaffold.engine.managed.agent.agent`: class `AgentPackResolver`
  - `TEAM_FOLDER_PARTS: ClassVar[Tuple[str, ...]]`
  - `SUFFIX: ClassVar[str]`
  - `def __init__(self, root: Path, packs: Optional[AgentPackFile]=None, source: Optional[PackSource]=None, store: Optional[PackStore]=None, engine_version: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def pinned(self) -> List[AgentPack]`
  - `def team_folder(self) -> Path`
  - `def team(self) -> List[PackExtension]`
  - `def resolve(self) -> AgentPack`
- `hscaffold.engine.managed.layer.agent.agent`: class `AgentPackLayering(PackLayering[AgentPack])`
  - `OPERATIONS: ClassVar[Tuple[LayerOperation, ...]]`
  - `SETTINGS: ClassVar[Tuple[str, ...]]`
  - `APPENDABLE: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def items(self, pack: AgentPack, origin: str) -> List[PackItem]`
  - `def policy(self, base: Sequence[PackItem]) -> LayerPolicy`
  - `def pack(self, extension: PackExtension, items: Sequence[PackItem]) -> AgentPack`
- `hscaffold.engine.managed.layer.application.application`: class `LayerApplication`
  - `APPEND_SEPARATOR: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def apply(self, base: Sequence[PackItem], extension: PackExtension, policy: LayerPolicy) -> List[PackItem]`
- `hscaffold.engine.managed.layer.base`: class `PackLayering(ABC, Generic[PackT])`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def items(self, pack: PackT, origin: str) -> List[PackItem]`
  - `def policy(self, base: Sequence[PackItem]) -> LayerPolicy`
  - `def pack(self, extension: PackExtension, items: Sequence[PackItem]) -> PackT`
  - `def layered(self, base: Sequence[PackItem], extensions: Sequence[PackExtension]) -> List[PackItem]`
  - `def apply(self, base: PackT, origin: str, extensions: Sequence[PackExtension]) -> PackT`
  - `def merge(self, ancestor: PackT, extension: PackExtension, offered: PackT, origin: str) -> PackMerge`
- `hscaffold.engine.managed.layer.chain.chain`: class `PackChain`
  - `DEPTH_MAX: ClassVar[int]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def order(self, name: str, bases: Mapping[str, Optional[str]]) -> List[str]`
- `hscaffold.engine.managed.layer.exception`: re-exports `SEPackLayerBaseMissingError`, `SEPackLayerBaseRangeError`, `SEPackLayerChangeError`, `SEPackLayerControlError`, `SEPackLayerError`, `SEPackLayerLoopError`, `SEPackLayerTooDeepError`, `SEPackLayerUnreadableError`
- `hscaffold.engine.managed.layer.exception.pack_layer_errors`: class `SEPackLayerError(SEError)`; class `SEPackLayerBaseMissingError(SEPackLayerError)`; class `SEPackLayerBaseRangeError(SEPackLayerError)`; class `SEPackLayerChangeError(SEPackLayerError)`; class `SEPackLayerControlError(SEPackLayerError)`; class `SEPackLayerLoopError(SEPackLayerError)`; class `SEPackLayerTooDeepError(SEPackLayerError)`; class `SEPackLayerUnreadableError(SEPackLayerError)`
- `hscaffold.engine.managed.layer.merge.merge`: class `ThreeWayPackMerge`
  - `def __init__(self, application: Optional[LayerApplication]=None, logger: Optional[Logger]=None) -> None`
  - `def merge(self, ancestor: Sequence[PackItem], extension: PackExtension, offered: Sequence[PackItem], policy: LayerPolicy) -> PackMerge`
  - `def settle(self, merge: PackMerge, extension: PackExtension, choices: Sequence[OverlapChoice], version: str) -> PackExtension`
- `hscaffold.engine.managed.layer.rule.rule`: class `RulePackLayering(PackLayering[List[RulePackRule]])`
  - `OPERATIONS: ClassVar[Tuple[LayerOperation, ...]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def items(self, pack: List[RulePackRule], origin: str) -> List[PackItem]`
  - `def policy(self, base: Sequence[PackItem]) -> LayerPolicy`
  - `def pack(self, extension: PackExtension, items: Sequence[PackItem]) -> List[RulePackRule]`
  - `def off(self, extensions: Sequence[PackExtension]) -> List[RuleOff]`
- `hscaffold.engine.managed.layer.workflow.workflow`: class `WorkflowPackLayering(PackLayering[WorkflowPack])`
  - `OPERATIONS: ClassVar[Tuple[LayerOperation, ...]]`
  - `SETTINGS: ClassVar[Tuple[str, ...]]`
  - `CONTROL_KINDS: ClassVar[Tuple[StepKind, ...]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def items(self, pack: WorkflowPack, origin: str) -> List[PackItem]`
  - `def policy(self, base: Sequence[PackItem]) -> LayerPolicy`
  - `def pack(self, extension: PackExtension, items: Sequence[PackItem]) -> WorkflowPack`
- `hscaffold.extension.registry.source.exception`: re-exports `SEPackSourceBaseError`, `SEPackSourceCredentialError`, `SEPackSourceEngineRangeError`, `SEPackSourceError`, `SEPackSourceIndexError`, `SEPackSourceIndexMissingError`, `SEPackSourceIndexNameError`, `SEPackSourceIndexUnsignedError`, `SEPackSourceLockError`, `SEPackSourceManifestError`, `SEPackSourceNotNeutralError`, `SEPackSourceReadError`, `SEPackSourceSignatureError`, `SEPackSourceUnreachableError`, `SEPackSourceUnsignedError`, `SEPackSourceWithdrawnError`, `SEPackSourceWriteError`
- `hscaffold.extension.registry.source.exception.pack_source_errors`: class `SEPackSourceError(SEError)`; class `SEPackSourceBaseError(SEPackSourceError)`; class `SEPackSourceCredentialError(SEPackSourceError)`; class `SEPackSourceEngineRangeError(SEPackSourceError)`; class `SEPackSourceIndexError(SEPackSourceError)`; class `SEPackSourceIndexMissingError(SEPackSourceError)`; class `SEPackSourceIndexNameError(SEPackSourceError)`; class `SEPackSourceIndexUnsignedError(SEPackSourceError)`; class `SEPackSourceLockError(SEPackSourceError)`; class `SEPackSourceManifestError(SEPackSourceError)`; class `SEPackSourceNotNeutralError(SEPackSourceError)`; class `SEPackSourceReadError(SEPackSourceError)`; class `SEPackSourceSignatureError(SEPackSourceError)`; class `SEPackSourceUnreachableError(SEPackSourceError)`; class `SEPackSourceUnsignedError(SEPackSourceError)`; class `SEPackSourceWithdrawnError(SEPackSourceError)`; class `SEPackSourceWriteError(SEPackSourceError)`
- `hscaffold.extension.registry.source.source`: class `PackSource`
  - `TEMP_FOLDER: ClassVar[str]`
  - `TEMP_PREFIX: ClassVar[str]`
  - `NAME_PATTERN: ClassVar[str]`
  - `def __init__(self, root: Path, engine_version: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def is_name(self, source: str) -> bool`
  - `def pinned(self) -> List[PackPin]`
  - `def install(self, preview: PackPreview, trusted_name: Optional[str]=None) -> PackPin`
  - `def discard(self, preview: PackPreview) -> None`
  - `def remove(self, kind: PackKind, name: str) -> PackPin`
  - `async def preview(self, kind: PackKind, source: str, version: Optional[str]=None, indexes: Optional[Sequence[PackIndexConfig]]=None) -> PackPreview`
- `hscaffold.model.engine.managed.layer.base.base`: class `PackBase(BaseModel)`
  - `SEPARATOR: ClassVar[str]`
  - `NAME_PATTERN: ClassVar[str]`
  - `name: str`
  - `range: str`
  - `@property def text(self) -> str`
  - `def contains(self, version: str) -> bool`
- `hscaffold.model.engine.managed.layer.base.exception`: re-exports `SEInvalidPackBaseException`, `SEPackBaseInvalidName`, `SEPackBaseInvalidRange`, `SEPackBaseInvalidText`
- `hscaffold.model.engine.managed.layer.base.exception.pack_base_exceptions`: class `SEInvalidPackBaseException(SEInvalidModelException)`; class `SEPackBaseInvalidName(SEInvalidPackBaseException)`; class `SEPackBaseInvalidRange(SEInvalidPackBaseException)`; class `SEPackBaseInvalidText(SEInvalidPackBaseException)`
- `hscaffold.model.engine.managed.layer.change.change`: class `LayerChange(BaseModel)`
  - `operation: LayerOperation`
  - `key: str`
  - `after: Optional[str]`
  - `fields: Dict[str, JsonValue]`
  - `reason: Optional[str]`
- `hscaffold.model.engine.managed.layer.change.exception`: re-exports `SEInvalidLayerChangeException`, `SELayerChangeInvalidAfter`, `SELayerChangeInvalidFields`, `SELayerChangeInvalidKey`, `SELayerChangeInvalidOperation`, `SELayerChangeInvalidReason`
- `hscaffold.model.engine.managed.layer.change.exception.layer_change_exceptions`: class `SEInvalidLayerChangeException(SEInvalidModelException)`; class `SELayerChangeInvalidAfter(SEInvalidLayerChangeException)`; class `SELayerChangeInvalidFields(SEInvalidLayerChangeException)`; class `SELayerChangeInvalidKey(SEInvalidLayerChangeException)`; class `SELayerChangeInvalidOperation(SEInvalidLayerChangeException)`; class `SELayerChangeInvalidReason(SEInvalidLayerChangeException)`
- `hscaffold.model.engine.managed.layer.enums`: class `LayerOperation(StrEnum)`; class `OverlapChoice(StrEnum)`
- `hscaffold.model.engine.managed.layer.extension.exception`: re-exports `SEInvalidPackExtensionException`, `SEPackExtensionDuplicateChange`, `SEPackExtensionInvalidBase`, `SEPackExtensionInvalidChanges`, `SEPackExtensionInvalidEngine`, `SEPackExtensionInvalidExtends`, `SEPackExtensionInvalidName`, `SEPackExtensionInvalidVersion`
- `hscaffold.model.engine.managed.layer.extension.exception.pack_extension_exceptions`: class `SEInvalidPackExtensionException(SEInvalidModelException)`; class `SEPackExtensionDuplicateChange(SEInvalidPackExtensionException)`; class `SEPackExtensionInvalidBase(SEInvalidPackExtensionException)`; class `SEPackExtensionInvalidChanges(SEInvalidPackExtensionException)`; class `SEPackExtensionInvalidEngine(SEInvalidPackExtensionException)`; class `SEPackExtensionInvalidExtends(SEInvalidPackExtensionException)`; class `SEPackExtensionInvalidName(SEInvalidPackExtensionException)`; class `SEPackExtensionInvalidVersion(SEInvalidPackExtensionException)`
- `hscaffold.model.engine.managed.layer.extension.extension`: class `PackExtension(BaseModel)`
  - `KEY: ClassVar[str]`
  - `NAME_PATTERN: ClassVar[str]`
  - `VERSION_PATTERN: ClassVar[str]`
  - `name: str`
  - `version: str`
  - `engine: str`
  - `extends: PackBase`
  - `base: Optional[str]`
  - `changes: List[LayerChange]`
  - `def serialise_extends(self, value: PackBase) -> str`
  - `def with_base(self, version: str) -> PackExtension`
  - `def without(self, key: str, setting: Optional[str]=None) -> PackExtension`
- `hscaffold.model.engine.managed.layer.item.exception`: re-exports `SEInvalidPackItemException`, `SEPackItemInvalidFields`, `SEPackItemInvalidKey`, `SEPackItemInvalidOrigin`
- `hscaffold.model.engine.managed.layer.item.exception.pack_item_exceptions`: class `SEInvalidPackItemException(SEInvalidModelException)`; class `SEPackItemInvalidFields(SEInvalidPackItemException)`; class `SEPackItemInvalidKey(SEInvalidPackItemException)`; class `SEPackItemInvalidOrigin(SEInvalidPackItemException)`
- `hscaffold.model.engine.managed.layer.item.item`: class `PackItem(BaseModel)`
  - `key: str`
  - `fields: Dict[str, JsonValue]`
  - `origin: str`
- `hscaffold.model.engine.managed.layer.merge.exception`: re-exports `SEInvalidPackMergeException`, `SEPackMergeDuplicateItem`, `SEPackMergeInvalidItems`, `SEPackMergeInvalidOverlaps`
- `hscaffold.model.engine.managed.layer.merge.exception.pack_merge_exceptions`: class `SEInvalidPackMergeException(SEInvalidModelException)`; class `SEPackMergeDuplicateItem(SEInvalidPackMergeException)`; class `SEPackMergeInvalidItems(SEInvalidPackMergeException)`; class `SEPackMergeInvalidOverlaps(SEInvalidPackMergeException)`
- `hscaffold.model.engine.managed.layer.merge.merge`: class `PackMerge(BaseModel)`
  - `items: List[PackItem]`
  - `overlaps: List[PackOverlap]`
  - `@property def clean(self) -> bool`
- `hscaffold.model.engine.managed.layer.overlap.exception`: re-exports `SEInvalidPackOverlapException`, `SEPackOverlapInvalidKey`, `SEPackOverlapInvalidSetting`
- `hscaffold.model.engine.managed.layer.overlap.exception.pack_overlap_exceptions`: class `SEInvalidPackOverlapException(SEInvalidModelException)`; class `SEPackOverlapInvalidKey(SEInvalidPackOverlapException)`; class `SEPackOverlapInvalidSetting(SEInvalidPackOverlapException)`
- `hscaffold.model.engine.managed.layer.overlap.overlap`: class `PackOverlap(BaseModel)`
  - `WHOLE: ClassVar[str]`
  - `key: str`
  - `setting: str`
  - `base: JsonValue`
  - `extension: JsonValue`
  - `offered: JsonValue`
- `hscaffold.model.engine.managed.layer.policy.exception`: re-exports `SEInvalidLayerPolicyException`, `SELayerPolicyInvalidAppendable`, `SELayerPolicyInvalidOperations`, `SELayerPolicyInvalidProtected`, `SELayerPolicyInvalidSettings`
- `hscaffold.model.engine.managed.layer.policy.exception.layer_policy_exceptions`: class `SEInvalidLayerPolicyException(SEInvalidModelException)`; class `SELayerPolicyInvalidAppendable(SEInvalidLayerPolicyException)`; class `SELayerPolicyInvalidOperations(SEInvalidLayerPolicyException)`; class `SELayerPolicyInvalidProtected(SEInvalidLayerPolicyException)`; class `SELayerPolicyInvalidSettings(SEInvalidLayerPolicyException)`
- `hscaffold.model.engine.managed.layer.policy.policy`: class `LayerPolicy(BaseModel)`
  - `operations: List[LayerOperation]`
  - `settings: List[str]`
  - `appendable: List[str]`
  - `protected: List[str]`
  - `def allows(self, operation: LayerOperation) -> bool`
- `hscaffold.model.extension.registry.source.manifest.exception`: re-exports `SEInvalidPackManifestException`, `SEPackManifestInvalidEngine`, `SEPackManifestInvalidExtends`, `SEPackManifestInvalidHomepage`, `SEPackManifestInvalidKind`, `SEPackManifestInvalidLicence`, `SEPackManifestInvalidName`
- … 112 more line(s) left out: read the files above.

### T9.46

Commits on `origin/develop`: `27165f713` T9.46: Each step records what shaped its agent.

- `hscaffold.engine.orchestrator.run.agent.request`: class `AgentRunRequestBuilder`
  - `SECTION: ClassVar[str]`
  - `READ_ONLY_TOOLS: ClassVar[Tuple[AgentTool, ...]]`
  - `EDITING_TOOLS: ClassVar[Tuple[AgentTool, ...]]`
  - `TURN_LIMIT_LINE: ClassVar[str]`
  - `TIME_LIMIT_LINE: ClassVar[str]`
  - `def __init__(self, config: Optional[AppConfigFile]=None, logger: Optional[Logger]=None) -> None`
  - `def kind_catalog(self) -> AgentKindCatalog`
  - `def tier_for(self, kind: AgentKind) -> AgentTier`
  - `def tools_for(self, kind: AgentKind) -> List[AgentTool]`
  - `def timeout_for(self, kind: AgentKind) -> int`
  - `def read_only_kinds(self) -> List[AgentKind]`
  - `def instruction(self, prompt: str, max_turns: Optional[int], timeout_s: Optional[int]=None) -> str`
  - `def turn_limit(self, adapter: AiToolAdapter, tier: AgentTier) -> Optional[int]`
  - `def build(self, task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int, max_turns: Optional[int]=None) -> AgentRequest`
- `hscaffold.engine.orchestrator.run.journal.journal`: class `JournalRecorder`
  - `FILE_NAME: ClassVar[str]`
  - `FOLDER_NAME: ClassVar[str]`
  - `TEMPORARY_PREFIX: ClassVar[str]`
  - `TEMPORARY_SUFFIX: ClassVar[str]`
  - `def __init__(self, git_dir: Path, ticket: str, clock: Optional[Callable[[], datetime]]=None, logger: Optional[Logger]=None) -> None`
  - `def location(self) -> Path`
  - `def exists(self) -> bool`
  - `def journal(self) -> Optional[RunJournal]`
  - `def parse(self, path: Path) -> RunJournal`
  - `def to_json(self, journal: RunJournal) -> str`
  - `def leftovers(self) -> List[Path]`
  - `def save(self, journal: RunJournal) -> Path`
  - `def begin(self, own_files: Sequence[str], tasks: Sequence[Dict[str, JsonValue]]) -> RunJournal`
  - `def adopt_plan(self, own_files: Sequence[str], tasks: Sequence[Dict[str, JsonValue]]) -> RunJournal`
  - `def events(self) -> List[JournalEvent]`
  - `def record_event(self, kind: JournalEventKind, by: str='engine', reason: Optional[str]=None, pid: Optional[int]=None) -> RunJournal`
  - `def task_started(self, task_id: str, tool: Optional[str]=None) -> RunJournal`
  - `def task_ended(self, task_id: str, state: JournalTaskState, handoff: Optional[str]=None, shaping: Optional[StepShaping]=None) -> RunJournal`
  - `def task_waiting(self, task_id: str, wait: Optional[CreditWait]) -> RunJournal`
  - `def task_integrated(self, task_id: str) -> RunJournal`
- `hscaffold.engine.orchestrator.run.journal.shaping.shaping`: class `StepShapingBuilder`
  - `PACK_KINDS: ClassVar[Dict[PackKind, ShapingInputKind]]`
  - `def __init__(self, root: Path, logger: Optional[Logger]=None) -> None`
  - `def pack_input(self, pin: PackPin) -> Optional[ShapingInput]`
  - `def file_input(self, kind: ShapingInputKind, path: Path) -> ShapingInput`
  - `def build(self, pins: Sequence[PackPin], overrides: Sequence[Path], variants: Sequence[Path], output: Optional[AgentOutput]=None, company_source: Optional[str]=None, company_version: Optional[str]=None) -> StepShaping`
- `hscaffold.extension.adapter.ai.output`: class `AgentOutputReader(ABC, Generic[PayloadT])`
  - `ADAPTER_ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `ACTION: ClassVar[str]`
  - `RATE_LIMIT_PATTERNS: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def tells_rate_limit(self) -> bool`
  - `def read(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput`
- `hscaffold.model.engine.orchestrator.run.journal.task.exception`: re-exports `SEInvalidJournalTaskException`, `SEJournalTaskEndedBeforeStarted`, `SEJournalTaskInvalidCreditWait`, `SEJournalTaskInvalidDefinition`, `SEJournalTaskInvalidDigest`, `SEJournalTaskInvalidEnded`, `SEJournalTaskInvalidHandoff`, `SEJournalTaskInvalidId`, `SEJournalTaskInvalidShaping`, `SEJournalTaskInvalidStarted`, `SEJournalTaskInvalidState`, `SEJournalTaskInvalidTool`, `SEJournalTaskMissingHandoff`, `SEJournalTaskMissingStarted`
- `hscaffold.model.engine.orchestrator.run.journal.task.exception.journal_task_exceptions`: class `SEInvalidJournalTaskException(SEInvalidModelException)`; class `SEJournalTaskEndedBeforeStarted(SEInvalidJournalTaskException)`; class `SEJournalTaskInvalidCreditWait(SEInvalidJournalTaskException)`; class `SEJournalTaskInvalidDefinition(SEInvalidJournalTaskException)`; class `SEJournalTaskInvalidDigest(SEInvalidJournalTaskException)`; class `SEJournalTaskInvalidEnded(SEInvalidJournalTaskException)`; class `SEJournalTaskInvalidHandoff(SEInvalidJournalTaskException)`; class `SEJournalTaskInvalidId(SEInvalidJournalTaskException)`; class `SEJournalTaskInvalidShaping(SEInvalidJournalTaskException)`; class `SEJournalTaskInvalidStarted(SEInvalidJournalTaskException)`; class `SEJournalTaskInvalidState(SEInvalidJournalTaskException)`; class `SEJournalTaskInvalidTool(SEInvalidJournalTaskException)`; class `SEJournalTaskMissingHandoff(SEInvalidJournalTaskException)`; class `SEJournalTaskMissingStarted(SEInvalidJournalTaskException)`
- `hscaffold.model.engine.orchestrator.run.journal.task.task`: class `JournalTask(BaseModel)`
  - `DIGEST_PREFIX: ClassVar[str]`
  - `DIGEST_HEX_LENGTH: ClassVar[int]`
  - `TOOL_PATTERN: ClassVar[str]`
  - `id: str`
  - `digest: str`
  - `state: JournalTaskState`
  - `started: Optional[datetime]`
  - `ended: Optional[datetime]`
  - `handoff: Optional[str]`
  - `tool: Optional[str]`
  - `definition: Optional[str]`
  - `shaping: Optional[StepShaping]`
  - `credit_wait: Optional[CreditWait]`
- `hscaffold.model.engine.orchestrator.run.shaping.enums`: class `ShapingInputKind(StrEnum)`
- `hscaffold.model.engine.orchestrator.run.shaping.exception`: re-exports `SEInvalidStepShapingException`, `SEStepShapingInvalidCompanySource`, `SEStepShapingInvalidCompanyVersion`, `SEStepShapingInvalidInputs`, `SEStepShapingInvalidRefusals`, `SEStepShapingInvalidToolCalls`
- `hscaffold.model.engine.orchestrator.run.shaping.exception.step_shaping_exceptions`: class `SEInvalidStepShapingException(SEInvalidModelException)`; class `SEStepShapingInvalidCompanySource(SEInvalidStepShapingException)`; class `SEStepShapingInvalidCompanyVersion(SEInvalidStepShapingException)`; class `SEStepShapingInvalidInputs(SEInvalidStepShapingException)`; class `SEStepShapingInvalidRefusals(SEInvalidStepShapingException)`; class `SEStepShapingInvalidToolCalls(SEInvalidStepShapingException)`
- `hscaffold.model.engine.orchestrator.run.shaping.input.exception`: re-exports `SEInvalidShapingInputException`, `SEShapingInputInvalidHash`, `SEShapingInputInvalidKind`, `SEShapingInputInvalidName`, `SEShapingInputInvalidPath`, `SEShapingInputInvalidVersion`, `SEShapingInputMissingName`
- `hscaffold.model.engine.orchestrator.run.shaping.input.exception.shaping_input_exceptions`: class `SEInvalidShapingInputException(SEInvalidModelException)`; class `SEShapingInputInvalidHash(SEInvalidShapingInputException)`; class `SEShapingInputInvalidKind(SEInvalidShapingInputException)`; class `SEShapingInputInvalidName(SEInvalidShapingInputException)`; class `SEShapingInputInvalidPath(SEInvalidShapingInputException)`; class `SEShapingInputInvalidVersion(SEInvalidShapingInputException)`; class `SEShapingInputMissingName(SEInvalidShapingInputException)`
- `hscaffold.model.engine.orchestrator.run.shaping.input.input`: class `ShapingInput(BaseModel)`
  - `NOT_KNOWN: ClassVar[str]`
  - `HASH_PATTERN: ClassVar[str]`
  - `PACK_KINDS: ClassVar[Tuple[ShapingInputKind, ...]]`
  - `kind: ShapingInputKind`
  - `name: Optional[str]`
  - `version: Optional[str]`
  - `hash: Optional[str]`
  - `path: Optional[str]`
  - `@property def key(self) -> str`
- `hscaffold.model.engine.orchestrator.run.shaping.shaping`: class `StepShaping(BaseModel)`
  - `inputs: List[ShapingInput]`
  - `company_source: Optional[str]`
  - `company_version: Optional[str]`
  - `tool_calls: Optional[Dict[str, int]]`
  - `refusals: Optional[List[HookRefusal]]`
  - `def inputs_of(self, kind: ShapingInputKind) -> List[ShapingInput]`
  - `def telemetry(self) -> StepShaping`
- `hscaffold.model.extension.adapter.ai.run.output.exception`: re-exports `SEAgentOutputInvalidCostUsd`, `SEAgentOutputInvalidRateLimited`, `SEAgentOutputInvalidRefusals`, `SEAgentOutputInvalidResult`, `SEAgentOutputInvalidText`, `SEAgentOutputInvalidTokens`, `SEAgentOutputInvalidToolCalls`, `SEInvalidAgentOutputException`
- `hscaffold.model.extension.adapter.ai.run.output.exception.agent_output_exceptions`: class `SEInvalidAgentOutputException(SEInvalidModelException)`; class `SEAgentOutputInvalidCostUsd(SEInvalidAgentOutputException)`; class `SEAgentOutputInvalidRateLimited(SEInvalidAgentOutputException)`; class `SEAgentOutputInvalidRefusals(SEInvalidAgentOutputException)`; class `SEAgentOutputInvalidResult(SEInvalidAgentOutputException)`; class `SEAgentOutputInvalidText(SEInvalidAgentOutputException)`; class `SEAgentOutputInvalidTokens(SEInvalidAgentOutputException)`; class `SEAgentOutputInvalidToolCalls(SEInvalidAgentOutputException)`
- `hscaffold.model.extension.adapter.ai.run.output.output`: class `AgentOutput(BaseModel)`
  - `COST_USD_MIN: ClassVar[float]`
  - `text: str`
  - `result: Optional[Dict[str, JsonValue]]`
  - `tokens: Optional[Dict[str, int]]`
  - `rate_limited: bool`
  - `cost_usd: Optional[float]`
  - `tool_calls: Optional[Dict[str, int]]`
  - `refusals: Optional[List[HookRefusal]]`
- `hscaffold.model.extension.adapter.ai.run.refusal.exception`: re-exports `SEHookRefusalInvalidHook`, `SEHookRefusalInvalidTool`, `SEInvalidHookRefusalException`
- `hscaffold.model.extension.adapter.ai.run.refusal.exception.hook_refusal_exceptions`: class `SEInvalidHookRefusalException(SEInvalidModelException)`; class `SEHookRefusalInvalidHook(SEInvalidHookRefusalException)`; class `SEHookRefusalInvalidTool(SEInvalidHookRefusalException)`
- `hscaffold.model.extension.adapter.ai.run.refusal.refusal`: class `HookRefusal(BaseModel)`
  - `hook: str`
  - `tool: AgentTool`
- `hscaffold.model.module.rule.efficiency.step.exception`: re-exports `SEInvalidStepFiguresException`, `SEStepFiguresInvalidCost`, `SEStepFiguresInvalidFindings`, `SEStepFiguresInvalidRework`, `SEStepFiguresInvalidShaping`, `SEStepFiguresInvalidTask`, `SEStepFiguresInvalidTicket`, `SEStepFiguresInvalidTimeS`, `SEStepFiguresInvalidTokens`
- `hscaffold.model.module.rule.efficiency.step.exception.step_figures_exceptions`: class `SEInvalidStepFiguresException(SEInvalidModelException)`; class `SEStepFiguresInvalidCost(SEInvalidStepFiguresException)`; class `SEStepFiguresInvalidFindings(SEInvalidStepFiguresException)`; class `SEStepFiguresInvalidRework(SEInvalidStepFiguresException)`; class `SEStepFiguresInvalidShaping(SEInvalidStepFiguresException)`; class `SEStepFiguresInvalidTask(SEInvalidStepFiguresException)`; class `SEStepFiguresInvalidTicket(SEInvalidStepFiguresException)`; class `SEStepFiguresInvalidTimeS(SEInvalidStepFiguresException)`; class `SEStepFiguresInvalidTokens(SEInvalidStepFiguresException)`
- `hscaffold.model.module.rule.efficiency.step.step`: class `StepFigures(BaseModel)`
  - `COUNT_EXCEPTIONS: ClassVar[Dict[str, Type[SEInvalidStepFiguresException]]]`
  - `ticket: str`
  - `task: str`
  - `shaping: Optional[StepShaping]`
  - `time_s: Optional[int]`
  - `tokens: Optional[int]`
  - `cost: Optional[float]`
  - `rework: Optional[int]`
  - `findings: Optional[int]`
- `hscaffold.model.module.rule.efficiency.variant.exception`: re-exports `SEInvalidVariantGroupException`, `SEVariantGroupInvalidContext`, `SEVariantGroupInvalidCost`, `SEVariantGroupInvalidFindings`, `SEVariantGroupInvalidKind`, `SEVariantGroupInvalidRework`, `SEVariantGroupInvalidSteps`, `SEVariantGroupInvalidTimeS`, `SEVariantGroupInvalidTokens`, `SEVariantGroupInvalidValue`
- `hscaffold.model.module.rule.efficiency.variant.exception.variant_group_exceptions`: class `SEInvalidVariantGroupException(SEInvalidModelException)`; class `SEVariantGroupInvalidContext(SEInvalidVariantGroupException)`; class `SEVariantGroupInvalidCost(SEInvalidVariantGroupException)`; class `SEVariantGroupInvalidFindings(SEInvalidVariantGroupException)`; class `SEVariantGroupInvalidKind(SEInvalidVariantGroupException)`; class `SEVariantGroupInvalidRework(SEInvalidVariantGroupException)`; class `SEVariantGroupInvalidSteps(SEInvalidVariantGroupException)`; class `SEVariantGroupInvalidTimeS(SEInvalidVariantGroupException)`; class `SEVariantGroupInvalidTokens(SEInvalidVariantGroupException)`; class `SEVariantGroupInvalidValue(SEInvalidVariantGroupException)`
- `hscaffold.model.module.rule.efficiency.variant.variant`: class `VariantGroup(BaseModel)`
  - `STEPS_MIN: ClassVar[int]`
  - `COUNT_EXCEPTIONS: ClassVar[Dict[str, Type[SEInvalidVariantGroupException]]]`
  - `kind: ShapingInputKind`
  - `value: str`
  - `context: str`
  - `steps: int`
  - `time_s: Optional[int]`
  - `tokens: Optional[int]`
  - `cost: Optional[float]`
  - `rework: Optional[int]`
  - `findings: Optional[int]`
- `hscaffold.module.rule.efficiency.report.variant.variant`: class `VariantComparison`
  - `NOT_KNOWN: ClassVar[str]`
  - `NONE: ClassVar[str]`
  - `HEADING: ClassVar[str]`
  - `HEADER: ClassVar[str]`
  - `SEPARATOR: ClassVar[str]`
  - `EMPTY: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def value_of(self, step: StepFigures, kind: ShapingInputKind) -> str`
  - `def context_of(self, step: StepFigures, kind: ShapingInputKind) -> str`
  - `def groups(self, steps: Sequence[StepFigures], kind: ShapingInputKind) -> List[VariantGroup]`
  - `def section(self, groups: Sequence[VariantGroup]) -> str`
