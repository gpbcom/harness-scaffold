# 🧭 Planner facts: T8.02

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

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/command/qa/personas.py, src/hscaffold/module/qa/persona, tests/module/qa/persona). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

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
  - `def __init__(self, roots: ScopeRoots, engine_version: str, folder: Optional[str]=None, assume_yes: bool=False, template: Optional[SpecPageTemplate]=None, console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) -> None`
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

### T5.02

Commits on `origin/develop`: `a268f84c7` T5.02: Agent runs through each AI coding tool's headless mode.

- No Python or TypeScript source module: nothing to pin.

### T8.01

Commits on `origin/develop`: `10f65e854` T8.01: Fleet contracts.

- `hscaffold.model.module.qa.bug.bug`: class `BugReport(QaModel)`
  - `FINGERPRINT_PATTERN: ClassVar[str]`
  - `QUOTE_WORDS_MAX: ClassVar[int]`
  - `EVERY_PERSONA: ClassVar[str]`
  - `PREFIXES: ClassVar[Dict[FindingKind, Tuple[str, ...]]]`
  - `CREDENTIAL_PATTERNS: ClassVar[Tuple[str, ...]]`
  - `fingerprint: str`
  - `kind: FindingKind`
  - `severity: Optional[Severity]`
  - `impact: Optional[Impact]`
  - `persona: str`
  - `spec_refs: List[str]`
  - `quote: Optional[str]`
  - `expected: str`
  - `actual: str`
  - `steps: List[str]`
  - `script: Optional[str]`
  - `scenario: str`
  - `rule_refs: List[str]`
  - `evidence: List[str]`
  - `intermittent: bool`
  - `occurrences: List[BugOccurrence]`
  - `remote: Optional[str]`
  - `replay: str`
  - `state: BugState`
- `hscaffold.model.module.qa.bug.enums`: class `BugState(StrEnum)`
- `hscaffold.model.module.qa.bug.exception`: re-exports `SEBugReportCredential`, `SEBugReportFingerprintMismatch`, `SEBugReportInvalidActual`, `SEBugReportInvalidEvidence`, `SEBugReportInvalidExpected`, `SEBugReportInvalidFingerprint`, `SEBugReportInvalidImpact`, `SEBugReportInvalidIntermittent`, `SEBugReportInvalidKind`, `SEBugReportInvalidOccurrences`, `SEBugReportInvalidPersona`, `SEBugReportInvalidQuote`, `SEBugReportInvalidRemote`, `SEBugReportInvalidReplay`, `SEBugReportInvalidRuleRefs`, `SEBugReportInvalidScenario`, `SEBugReportInvalidScript`, `SEBugReportInvalidSeverity`, `SEBugReportInvalidSpecRefs`, `SEBugReportInvalidState`, `SEBugReportInvalidSteps`, `SEBugReportNoImpact`, `SEBugReportNoQuote`, `SEBugReportNoScript`, `SEBugReportNoSeverity`, `SEBugReportNoSpecRefs`, `SEBugReportReplayMismatch`, `SEBugReportUnknownSpecRef`, `SEInvalidBugReportException`
- `hscaffold.model.module.qa.bug.exception.bug_report_exceptions`: class `SEInvalidBugReportException(SEInvalidModelException)`; class `SEBugReportCredential(SEInvalidBugReportException)`; class `SEBugReportFingerprintMismatch(SEInvalidBugReportException)`; class `SEBugReportInvalidActual(SEInvalidBugReportException)`; class `SEBugReportInvalidEvidence(SEInvalidBugReportException)`; class `SEBugReportInvalidExpected(SEInvalidBugReportException)`; class `SEBugReportInvalidFingerprint(SEInvalidBugReportException)`; class `SEBugReportInvalidImpact(SEInvalidBugReportException)`; class `SEBugReportInvalidIntermittent(SEInvalidBugReportException)`; class `SEBugReportInvalidKind(SEInvalidBugReportException)`; class `SEBugReportInvalidOccurrences(SEInvalidBugReportException)`; class `SEBugReportInvalidPersona(SEInvalidBugReportException)`; class `SEBugReportInvalidQuote(SEInvalidBugReportException)`; class `SEBugReportInvalidRemote(SEInvalidBugReportException)`; class `SEBugReportInvalidReplay(SEInvalidBugReportException)`; class `SEBugReportInvalidRuleRefs(SEInvalidBugReportException)`; class `SEBugReportInvalidScenario(SEInvalidBugReportException)`; class `SEBugReportInvalidScript(SEInvalidBugReportException)`; class `SEBugReportInvalidSeverity(SEInvalidBugReportException)`; class `SEBugReportInvalidSpecRefs(SEInvalidBugReportException)`; class `SEBugReportInvalidState(SEInvalidBugReportException)`; class `SEBugReportInvalidSteps(SEInvalidBugReportException)`; class `SEBugReportNoImpact(SEInvalidBugReportException)`; class `SEBugReportNoQuote(SEInvalidBugReportException)`; class `SEBugReportNoScript(SEInvalidBugReportException)`; class `SEBugReportNoSeverity(SEInvalidBugReportException)`; class `SEBugReportNoSpecRefs(SEInvalidBugReportException)`; class `SEBugReportReplayMismatch(SEInvalidBugReportException)`; class `SEBugReportUnknownSpecRef(SEInvalidBugReportException)`
- `hscaffold.model.module.qa.bug.occurrence.exception`: re-exports `SEBugOccurrenceInvalidBuild`, `SEBugOccurrenceInvalidDate`, `SEBugOccurrenceInvalidRun`, `SEInvalidBugOccurrenceException`
- `hscaffold.model.module.qa.bug.occurrence.exception.bug_occurrence_exceptions`: class `SEInvalidBugOccurrenceException(SEInvalidModelException)`; class `SEBugOccurrenceInvalidBuild(SEInvalidBugOccurrenceException)`; class `SEBugOccurrenceInvalidDate(SEInvalidBugOccurrenceException)`; class `SEBugOccurrenceInvalidRun(SEInvalidBugOccurrenceException)`
- `hscaffold.model.module.qa.bug.occurrence.occurrence`: class `BugOccurrence(QaModel)`
  - `DATE_PATTERN: ClassVar[str]`
  - `run: str`
  - `build: str`
  - `date: datetime.date`
- `hscaffold.model.module.qa.enums`: class `ContractName(StrEnum)`; class `FindingKind(StrEnum)`; class `Impact(StrEnum)`; class `PersonaVerdict(StrEnum)`; class `ReleaseStatus(StrEnum)`; class `Severity(StrEnum)`; class `Surface(StrEnum)`
- `hscaffold.model.module.qa.model`: class `QaModel(BaseModel)`
  - `SPEC_ID_PATTERN: ClassVar[str]`
  - `SLUG_PATTERN: ClassVar[str]`
  - `NAME_PATTERN: ClassVar[str]`
  - `DRIVE_PATTERN: ClassVar[str]`
  - `URL_PATTERN: ClassVar[str]`
  - `PATH_SEPARATOR: ClassVar[str]`
  - `KNOWN_IDS: ClassVar[str]`
- `hscaffold.model.module.qa.persona.device.device`: class `PersonaDevice(QaModel)`
  - `DIMENSION_MIN: ClassVar[int]`
  - `DIMENSION_COUNT: ClassVar[int]`
  - `viewport: Optional[Tuple[int, int]]`
  - `terminal: Optional[Tuple[int, int]]`
- `hscaffold.model.module.qa.persona.device.exception`: re-exports `SEInvalidPersonaDeviceException`, `SEPersonaDeviceInvalidTerminal`, `SEPersonaDeviceInvalidViewport`, `SEPersonaDeviceNoSize`
- `hscaffold.model.module.qa.persona.device.exception.persona_device_exceptions`: class `SEInvalidPersonaDeviceException(SEInvalidModelException)`; class `SEPersonaDeviceInvalidTerminal(SEInvalidPersonaDeviceException)`; class `SEPersonaDeviceInvalidViewport(SEInvalidPersonaDeviceException)`; class `SEPersonaDeviceNoSize(SEInvalidPersonaDeviceException)`
- `hscaffold.model.module.qa.persona.enums`: class `PersonaKind(StrEnum)`; class `PersonaPriority(StrEnum)`; class `PersonaSkill(StrEnum)`; class `PersonaStatus(StrEnum)`
- `hscaffold.model.module.qa.persona.exception`: re-exports `SEInvalidQaPersonaException`, `SEQaPersonaInvalidDevice`, `SEQaPersonaInvalidHabits`, `SEQaPersonaInvalidId`, `SEQaPersonaInvalidKind`, `SEQaPersonaInvalidLanguage`, `SEQaPersonaInvalidNeverDoes`, `SEQaPersonaInvalidPriority`, `SEQaPersonaInvalidSkill`, `SEQaPersonaInvalidSpecName`, `SEQaPersonaInvalidSpecRefs`, `SEQaPersonaInvalidStatus`, `SEQaPersonaInvalidSurfaces`, `SEQaPersonaInvalidVocabulary`, `SEQaPersonaUnknownSpecRef`
- `hscaffold.model.module.qa.persona.exception.qa_persona_exceptions`: class `SEInvalidQaPersonaException(SEInvalidModelException)`; class `SEQaPersonaInvalidDevice(SEInvalidQaPersonaException)`; class `SEQaPersonaInvalidHabits(SEInvalidQaPersonaException)`; class `SEQaPersonaInvalidId(SEInvalidQaPersonaException)`; class `SEQaPersonaInvalidKind(SEInvalidQaPersonaException)`; class `SEQaPersonaInvalidLanguage(SEInvalidQaPersonaException)`; class `SEQaPersonaInvalidNeverDoes(SEInvalidQaPersonaException)`; class `SEQaPersonaInvalidPriority(SEInvalidQaPersonaException)`; class `SEQaPersonaInvalidSkill(SEInvalidQaPersonaException)`; class `SEQaPersonaInvalidSpecName(SEInvalidQaPersonaException)`; class `SEQaPersonaInvalidSpecRefs(SEInvalidQaPersonaException)`; class `SEQaPersonaInvalidStatus(SEInvalidQaPersonaException)`; class `SEQaPersonaInvalidSurfaces(SEInvalidQaPersonaException)`; class `SEQaPersonaInvalidVocabulary(SEInvalidQaPersonaException)`; class `SEQaPersonaUnknownSpecRef(SEInvalidQaPersonaException)`
- `hscaffold.model.module.qa.persona.persona`: class `QaPersona(QaModel)`
  - `LANGUAGE_PATTERN: ClassVar[str]`
  - `id: str`
  - `spec_name: str`
  - `spec_refs: List[str]`
  - `kind: PersonaKind`
  - `surfaces: List[Surface]`
  - `skill: PersonaSkill`
  - `language: Optional[str]`
  - `device: Optional[PersonaDevice]`
  - `vocabulary: List[str]`
  - `never_does: List[str]`
  - `habits: List[str]`
  - `priority: Optional[PersonaPriority]`
  - `status: PersonaStatus`
- `hscaffold.model.module.qa.release.event.event`: class `ReleaseEvent(QaModel)`
  - `release: str`
  - `build: str`
  - `manifest: str`
  - `target: Optional[str]`
- `hscaffold.model.module.qa.release.event.exception`: re-exports `SEInvalidReleaseEventException`, `SEReleaseEventInvalidBuild`, `SEReleaseEventInvalidManifest`, `SEReleaseEventInvalidRelease`, `SEReleaseEventInvalidTarget`
- `hscaffold.model.module.qa.release.event.exception.release_event_exceptions`: class `SEInvalidReleaseEventException(SEInvalidModelException)`; class `SEReleaseEventInvalidBuild(SEInvalidReleaseEventException)`; class `SEReleaseEventInvalidManifest(SEInvalidReleaseEventException)`; class `SEReleaseEventInvalidRelease(SEInvalidReleaseEventException)`; class `SEReleaseEventInvalidTarget(SEInvalidReleaseEventException)`
- `hscaffold.model.module.qa.release.manifest.exception`: re-exports `SEInvalidReleaseManifestException`, `SEReleaseManifestInvalidBuild`, `SEReleaseManifestInvalidDelivers`, `SEReleaseManifestInvalidLater`, `SEReleaseManifestInvalidRelease`, `SEReleaseManifestInvalidSpecChecksum`, `SEReleaseManifestOverlap`, `SEReleaseManifestUnknownSpecId`
- `hscaffold.model.module.qa.release.manifest.exception.release_manifest_exceptions`: class `SEInvalidReleaseManifestException(SEInvalidModelException)`; class `SEReleaseManifestInvalidBuild(SEInvalidReleaseManifestException)`; class `SEReleaseManifestInvalidDelivers(SEInvalidReleaseManifestException)`; class `SEReleaseManifestInvalidLater(SEInvalidReleaseManifestException)`; class `SEReleaseManifestInvalidRelease(SEInvalidReleaseManifestException)`; class `SEReleaseManifestInvalidSpecChecksum(SEInvalidReleaseManifestException)`; class `SEReleaseManifestOverlap(SEInvalidReleaseManifestException)`; class `SEReleaseManifestUnknownSpecId(SEInvalidReleaseManifestException)`
- `hscaffold.model.module.qa.release.manifest.manifest`: class `ReleaseManifest(QaModel)`
  - `CHECKSUM_PATTERN: ClassVar[str]`
  - `release: str`
  - `build: str`
  - `spec_checksum: str`
  - `delivers: List[str]`
  - `later: Dict[str, str]`
- `hscaffold.model.module.qa.release.verdict.exception`: re-exports `SEInvalidReleaseVerdictException`, `SEReleaseVerdictInvalidReport`
- `hscaffold.model.module.qa.release.verdict.exception.release_verdict_exceptions`: class `SEInvalidReleaseVerdictException(SEInvalidModelException)`; class `SEReleaseVerdictInvalidReport(SEInvalidReleaseVerdictException)`
- `hscaffold.model.module.qa.release.verdict.verdict`: class `ReleaseVerdict(VerdictModel)`
  - `report: str`
- `hscaffold.model.module.qa.scenario.ambiguity.ambiguity`: class `ScenarioAmbiguity(QaModel)`
  - `question: str`
  - `spec_refs: List[str]`
  - `options: List[str]`
- `hscaffold.model.module.qa.scenario.ambiguity.exception`: re-exports `SEInvalidScenarioAmbiguityException`, `SEScenarioAmbiguityInvalidOptions`, `SEScenarioAmbiguityInvalidQuestion`, `SEScenarioAmbiguityInvalidSpecRefs`
- `hscaffold.model.module.qa.scenario.ambiguity.exception.scenario_ambiguity_exceptions`: class `SEInvalidScenarioAmbiguityException(SEInvalidModelException)`; class `SEScenarioAmbiguityInvalidOptions(SEInvalidScenarioAmbiguityException)`; class `SEScenarioAmbiguityInvalidQuestion(SEInvalidScenarioAmbiguityException)`; class `SEScenarioAmbiguityInvalidSpecRefs(SEInvalidScenarioAmbiguityException)`
- `hscaffold.model.module.qa.scenario.enums`: class `ScenarioKind(StrEnum)`; class `ScenarioOracle(StrEnum)`; class `ScenarioStatus(StrEnum)`
- `hscaffold.model.module.qa.scenario.exception`: re-exports `SEInvalidQaScenarioException`, `SEQaScenarioInvalidAmbiguity`, `SEQaScenarioInvalidClock`, `SEQaScenarioInvalidFixtures`, `SEQaScenarioInvalidGiven`, `SEQaScenarioInvalidId`, `SEQaScenarioInvalidKind`, `SEQaScenarioInvalidOracle`, `SEQaScenarioInvalidPersona`, `SEQaScenarioInvalidRelease`, `SEQaScenarioInvalidRuleRefs`, `SEQaScenarioInvalidScript`, `SEQaScenarioInvalidSeverityIfFailed`, `SEQaScenarioInvalidSpecRefs`, `SEQaScenarioInvalidStatus`, `SEQaScenarioInvalidSurface`, `SEQaScenarioInvalidThen`, `SEQaScenarioInvalidTitle`, `SEQaScenarioInvalidWhen`, `SEQaScenarioJudgeOutsideUx`, `SEQaScenarioNoCitation`, `SEQaScenarioNoScript`, `SEQaScenarioUnknownSpecRef`
- `hscaffold.model.module.qa.scenario.exception.qa_scenario_exceptions`: class `SEInvalidQaScenarioException(SEInvalidModelException)`; class `SEQaScenarioInvalidAmbiguity(SEInvalidQaScenarioException)`; class `SEQaScenarioInvalidClock(SEInvalidQaScenarioException)`; class `SEQaScenarioInvalidFixtures(SEInvalidQaScenarioException)`; class `SEQaScenarioInvalidGiven(SEInvalidQaScenarioException)`; class `SEQaScenarioInvalidId(SEInvalidQaScenarioException)`; class `SEQaScenarioInvalidKind(SEInvalidQaScenarioException)`; class `SEQaScenarioInvalidOracle(SEInvalidQaScenarioException)`; class `SEQaScenarioInvalidPersona(SEInvalidQaScenarioException)`; class `SEQaScenarioInvalidRelease(SEInvalidQaScenarioException)`; class `SEQaScenarioInvalidRuleRefs(SEInvalidQaScenarioException)`; class `SEQaScenarioInvalidScript(SEInvalidQaScenarioException)`; class `SEQaScenarioInvalidSeverityIfFailed(SEInvalidQaScenarioException)`; class `SEQaScenarioInvalidSpecRefs(SEInvalidQaScenarioException)`; class `SEQaScenarioInvalidStatus(SEInvalidQaScenarioException)`; class `SEQaScenarioInvalidSurface(SEInvalidQaScenarioException)`; class `SEQaScenarioInvalidThen(SEInvalidQaScenarioException)`; class `SEQaScenarioInvalidTitle(SEInvalidQaScenarioException)`; class `SEQaScenarioInvalidWhen(SEInvalidQaScenarioException)`; class `SEQaScenarioJudgeOutsideUx(SEInvalidQaScenarioException)`; class `SEQaScenarioNoCitation(SEInvalidQaScenarioException)`; class `SEQaScenarioNoScript(SEInvalidQaScenarioException)`; class `SEQaScenarioUnknownSpecRef(SEInvalidQaScenarioException)`
- `hscaffold.model.module.qa.scenario.scenario`: class `QaScenario(QaModel)`
  - `CITATION_PATTERN: ClassVar[str]`
  - `CITATION_SEPARATOR: ClassVar[str]`
  - `id: str`
  - `title: str`
  - `kind: ScenarioKind`
  - `persona: str`
  - `release: str`
  - `spec_refs: List[str]`
  - `rule_refs: List[str]`
  - `fixtures: List[str]`
  - `clock: Optional[datetime]`
  - `surface: Surface`
  - `given: List[str]`
  - `when: List[str]`
  - `then: List[str]`
  - `oracle: ScenarioOracle`
  - `severity_if_failed: Severity`
  - `ambiguity: Optional[ScenarioAmbiguity]`
  - `script: Optional[str]`
  - `status: ScenarioStatus`
- `hscaffold.model.module.qa.verdict.coverage.coverage`: class `VerdictCoverage(QaModel)`
  - `covered: int`
  - `delivered: int`
  - `def check_covered(self) -> VerdictCoverage`
  - `@property def ratio(self) -> float`
- `hscaffold.model.module.qa.verdict.coverage.exception`: re-exports `SEInvalidVerdictCoverageException`, `SEVerdictCoverageExceeded`, `SEVerdictCoverageInvalidCovered`, `SEVerdictCoverageInvalidDelivered`
- `hscaffold.model.module.qa.verdict.coverage.exception.verdict_coverage_exceptions`: class `SEInvalidVerdictCoverageException(SEInvalidModelException)`; class `SEVerdictCoverageExceeded(SEInvalidVerdictCoverageException)`; class `SEVerdictCoverageInvalidCovered(SEInvalidVerdictCoverageException)`; class `SEVerdictCoverageInvalidDelivered(SEInvalidVerdictCoverageException)`
- `hscaffold.model.module.qa.verdict.enums`: class `ScriptStatus(StrEnum)`
- `hscaffold.model.module.qa.verdict.exception`: re-exports `SEInvalidRunVerdictException`, `SEInvalidVerdictException`, `SERunVerdictDegradedPass`, `SERunVerdictInvalidCost`, `SERunVerdictInvalidCoverage`, `SERunVerdictInvalidDegraded`, `SERunVerdictInvalidProvisional`, `SERunVerdictInvalidRunKey`, `SERunVerdictInvalidScriptResults`, `SERunVerdictNoFinding`, `SERunVerdictRunKeyMismatch`, `SEVerdictInvalidCounts`, `SEVerdictInvalidPersonaVerdicts`, `SEVerdictInvalidReleaseStatus`, `SEVerdictInvalidRunId`, `SEVerdictStatusMismatch`
- `hscaffold.model.module.qa.verdict.exception.run_verdict_exceptions`: class `SEInvalidRunVerdictException(SEInvalidModelException)`; class `SERunVerdictDegradedPass(SEInvalidRunVerdictException)`; class `SERunVerdictInvalidCost(SEInvalidRunVerdictException)`; class `SERunVerdictInvalidCoverage(SEInvalidRunVerdictException)`; class `SERunVerdictInvalidDegraded(SEInvalidRunVerdictException)`; class `SERunVerdictInvalidProvisional(SEInvalidRunVerdictException)`; class `SERunVerdictInvalidRunKey(SEInvalidRunVerdictException)`; class `SERunVerdictInvalidScriptResults(SEInvalidRunVerdictException)`; class `SERunVerdictNoFinding(SEInvalidRunVerdictException)`; class `SERunVerdictRunKeyMismatch(SEInvalidRunVerdictException)`
- `hscaffold.model.module.qa.verdict.exception.verdict_exceptions`: class `SEInvalidVerdictException(SEInvalidModelException)`; class `SEVerdictInvalidCounts(SEInvalidVerdictException)`; class `SEVerdictInvalidPersonaVerdicts(SEInvalidVerdictException)`; class `SEVerdictInvalidReleaseStatus(SEInvalidVerdictException)`; class `SEVerdictInvalidRunId(SEInvalidVerdictException)`; class `SEVerdictStatusMismatch(SEInvalidVerdictException)`
- `hscaffold.model.module.qa.verdict.model`: class `VerdictModel(QaModel)`
  - `RUN_ID_PATTERN: ClassVar[str]`
  - `UNRATED: ClassVar[str]`
  - `run_id: str`
  - `persona_verdicts: Dict[str, PersonaVerdict]`
  - `release_status: ReleaseStatus`
  - `counts: Dict[FindingKind, Dict[str, int]]`
  - `def check_status(self) -> VerdictModel`
- `hscaffold.model.module.qa.verdict.result.exception`: re-exports `SEInvalidScriptResultException`, `SEScriptResultFailedThenMismatch`, `SEScriptResultInvalidAttempts`, `SEScriptResultInvalidEvidence`, `SEScriptResultInvalidFailedThen`, `SEScriptResultInvalidId`, `SEScriptResultInvalidStatus`
- `hscaffold.model.module.qa.verdict.result.exception.script_result_exceptions`: class `SEInvalidScriptResultException(SEInvalidModelException)`; class `SEScriptResultFailedThenMismatch(SEInvalidScriptResultException)`; class `SEScriptResultInvalidAttempts(SEInvalidScriptResultException)`; class `SEScriptResultInvalidEvidence(SEInvalidScriptResultException)`; class `SEScriptResultInvalidFailedThen(SEInvalidScriptResultException)`; class `SEScriptResultInvalidId(SEInvalidScriptResultException)`; class `SEScriptResultInvalidStatus(SEInvalidScriptResultException)`
- `hscaffold.model.module.qa.verdict.result.result`: class `ScriptResult(QaModel)`
  - `id: str`
  - `status: ScriptStatus`
  - `attempts: int`
  - `failed_then: Optional[int]`
  - `evidence: List[str]`
  - `def check_failed_then(self) -> ScriptResult`
- `hscaffold.model.module.qa.verdict.verdict`: class `RunVerdict(VerdictModel)`
  - `RUN_KEY_PATTERN: ClassVar[str]`
  - `run_key: str`
- … 22 more line(s) left out: read the files above.
