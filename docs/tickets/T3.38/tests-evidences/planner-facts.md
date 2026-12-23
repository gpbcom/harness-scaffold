# 🧭 Planner facts: T3.38

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `acc2df3dc` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T5.15** (committed on feature/tickets, not merged): `docs/technical/configuration.md`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/app.yaml`, `src/hscaffold/engine/orchestrator/README.md`, `src/hscaffold/engine/orchestrator/pack/__init__.py`, `src/hscaffold/engine/orchestrator/pack/choice/__init__.py`, `src/hscaffold/engine/orchestrator/pack/choice/choice.py`, `src/hscaffold/engine/orchestrator/pack/exception/__init__.py`, `src/hscaffold/engine/orchestrator/pack/exception/workflow_pack_errors.py`, `src/hscaffold/engine/orchestrator/pack/file/__init__.py`, `src/hscaffold/engine/orchestrator/pack/file/file.py`, `src/hscaffold/engine/orchestrator/pack/kind/__init__.py`, `src/hscaffold/engine/orchestrator/pack/kind/performer.py`, `src/hscaffold/engine/orchestrator/pack/kind/registry.py`, `src/hscaffold/engine/orchestrator/pack/run/__init__.py`, `src/hscaffold/engine/orchestrator/pack/run/factory/__init__.py`, `src/hscaffold/engine/orchestrator/pack/run/factory/factory.py`, `src/hscaffold/engine/orchestrator/pack/run/run.py`, `src/hscaffold/model/core/config/README.md`, `src/hscaffold/model/core/config/orchestrator/config.py`, `src/hscaffold/model/core/config/orchestrator/exception/__init__.py`, `src/hscaffold/model/core/config/orchestrator/exception/orchestrator_config_exceptions.py`, `src/hscaffold/model/engine/orchestrator/pack/README.md`, `src/hscaffold/model/engine/orchestrator/pack/__init__.py`, `src/hscaffold/model/engine/orchestrator/pack/enums.py`, `src/hscaffold/model/engine/orchestrator/pack/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/pack/exception/workflow_pack_exceptions.py`, `src/hscaffold/model/engine/orchestrator/pack/pack.py`, `src/hscaffold/model/engine/orchestrator/pack/step/__init__.py`, `src/hscaffold/model/engine/orchestrator/pack/step/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/pack/step/exception/workflow_step_exceptions.py`, `src/hscaffold/model/engine/orchestrator/pack/step/step.py`, `tests/engine/orchestrator/pack/choice/test_choice.py`, `tests/engine/orchestrator/pack/default/stand_in_recorder.py`, `tests/engine/orchestrator/pack/default/test_flow.py`, `tests/engine/orchestrator/pack/default/test_neutral.py`, `tests/engine/orchestrator/pack/default/test_parity.py`, `tests/engine/orchestrator/pack/exception/test_workflow_pack_errors.py`, `tests/engine/orchestrator/pack/file/helpers.py`, `tests/engine/orchestrator/pack/file/test_file.py`, `tests/engine/orchestrator/pack/kind/test_registry.py`, `tests/engine/orchestrator/pack/run/factory/test_factory.py`, `tests/engine/orchestrator/pack/run/stand_in_performer.py`, `tests/engine/orchestrator/pack/run/test_run.py`, `tests/model/core/config/orchestrator/test_config.py`, `tests/model/engine/orchestrator/pack/pack/helpers.py`, `tests/model/engine/orchestrator/pack/pack/test_control.py`, `tests/model/engine/orchestrator/pack/pack/test_pack.py`, `tests/model/engine/orchestrator/pack/step/test_step.py`, `tests/model/engine/orchestrator/pack/test_enums.py`
- **T5.23** (open): `src/hscaffold/module/ticket/README.md`, `src/hscaffold/module/ticket/assignee/__init__.py`, `src/hscaffold/module/ticket/assignee/assignee.py`, `src/hscaffold/module/ticket/assignee/exception/__init__.py`, `src/hscaffold/module/ticket/assignee/exception/ticket_assignee_errors.py`, `src/hscaffold/module/ticket/assignee/page/__init__.py`, `src/hscaffold/module/ticket/assignee/page/page.py`, `src/hscaffold/module/ticket/group/planning/planning.py`, `src/hscaffold/module/ticket/group/run/run.py`, `src/hscaffold/module/ticket/plan/planning.py`, `src/hscaffold/module/ticket/start/rule/assignee/__init__.py`, `src/hscaffold/module/ticket/start/rule/assignee/assignee.py`, `src/hscaffold/module/ticket/start/rule/rule.py`, `tests/module/ticket/assignee/assignee/conftest.py`, `tests/module/ticket/assignee/assignee/group/test_group.py`, `tests/module/ticket/assignee/assignee/test_claim.py`, `tests/module/ticket/assignee/assignee/test_other.py`, `tests/module/ticket/assignee/assignee/test_plain.py`, `tests/module/ticket/assignee/assignee/test_unattended.py`, `tests/module/ticket/assignee/assignee/test_unverified.py`, `tests/module/ticket/assignee/exception/test_ticket_assignee_errors.py`, `tests/module/ticket/assignee/flow/stand_in_assignee.py`, `tests/module/ticket/assignee/helpers.py`, `tests/module/ticket/assignee/host/stand_in_host.py`, `tests/module/ticket/assignee/lookup/stand_in_lookup.py`, `tests/module/ticket/assignee/page/test_page.py`, `tests/module/ticket/assignee/stand_in_assignee.py`, `tests/module/ticket/assignee/stand_in_host.py`, `tests/module/ticket/assignee/stand_in_lookup.py`, `tests/module/ticket/assignee/stand_in_tool.py`, `tests/module/ticket/assignee/tool/stand_in_tool.py`, `tests/module/ticket/group/planning/test_assignee.py`, `tests/module/ticket/group/run/test_assignee.py`, `tests/module/ticket/plan/planning/test_assignee.py`, `tests/module/ticket/start/rule/assignee/test_assignee.py`, `tests/module/ticket/start/rule/rule/assignee/test_assignee.py`, `tests/module/ticket/start/rule/rule/assignee/test_force.py`
- **T5.26** (open): `src/hscaffold/extension/adapter/ai/open/__init__.py`, `src/hscaffold/extension/adapter/ai/open/agent/README.md`, `src/hscaffold/extension/adapter/ai/open/agent/__init__.py`, `src/hscaffold/extension/adapter/ai/open/agent/agent.py`, `tests/extension/adapter/ai/open/agent/stand_in_tool.py`, `tests/extension/adapter/ai/open/agent/test_command.py`, `tests/extension/adapter/ai/open/agent/test_contract.py`, `tests/extension/adapter/ai/open/agent/test_provider.py`
- **T7.09** (open): `src/hscaffold/model/module/adoption/README.md`, `src/hscaffold/model/module/adoption/capture/__init__.py`, `src/hscaffold/model/module/adoption/capture/enums.py`, `src/hscaffold/model/module/adoption/capture/result/__init__.py`, `src/hscaffold/model/module/adoption/capture/result/exception/__init__.py`, `src/hscaffold/model/module/adoption/capture/result/exception/application_shot_result_exceptions.py`, `src/hscaffold/model/module/adoption/capture/result/result.py`, `src/hscaffold/model/module/adoption/capture/shot/__init__.py`, `src/hscaffold/model/module/adoption/capture/shot/exception/__init__.py`, `src/hscaffold/model/module/adoption/capture/shot/exception/application_shot_exceptions.py`, `src/hscaffold/model/module/adoption/capture/shot/shot.py`, `src/hscaffold/model/module/adoption/capture/target/__init__.py`, `src/hscaffold/model/module/adoption/capture/target/exception/__init__.py`, `src/hscaffold/model/module/adoption/capture/target/exception/application_target_exceptions.py`, `src/hscaffold/model/module/adoption/capture/target/target.py`, `src/hscaffold/model/module/adoption/step/enums.py`, `src/hscaffold/model/module/spec/README.md`, `src/hscaffold/model/module/spec/screenshot/manifest/entry/entry.py`, `src/hscaffold/model/module/spec/screenshot/manifest/entry/exception/__init__.py`, `src/hscaffold/model/module/spec/screenshot/manifest/entry/exception/screenshot_entry_exceptions.py`, `src/hscaffold/module/adoption/README.md`, `src/hscaffold/module/adoption/capture/__init__.py`, `src/hscaffold/module/adoption/capture/account/__init__.py`, `src/hscaffold/module/adoption/capture/account/account.py`, `src/hscaffold/module/adoption/capture/browser/__init__.py`, `src/hscaffold/module/adoption/capture/browser/browser.py`, `src/hscaffold/module/adoption/capture/browser/factory/__init__.py`, `src/hscaffold/module/adoption/capture/browser/factory/factory.py`, `src/hscaffold/module/adoption/capture/exception/__init__.py`, `src/hscaffold/module/adoption/capture/exception/adoption_capture_errors.py`, `src/hscaffold/module/adoption/capture/plan/__init__.py`, `src/hscaffold/module/adoption/capture/plan/plan.py`, `src/hscaffold/module/adoption/capture/report/__init__.py`, `src/hscaffold/module/adoption/capture/report/report.py`, `src/hscaffold/module/adoption/capture/request/__init__.py`, `src/hscaffold/module/adoption/capture/request/request.py`, `src/hscaffold/module/adoption/capture/run/__init__.py`, `src/hscaffold/module/adoption/capture/run/factory/__init__.py`, `src/hscaffold/module/adoption/capture/run/factory/factory.py`, `src/hscaffold/module/adoption/capture/run/run.py`, `src/hscaffold/module/adoption/capture/source/__init__.py`, `src/hscaffold/module/adoption/capture/source/source.py`, `src/hscaffold/module/adoption/capture/step/__init__.py`, `src/hscaffold/module/adoption/capture/step/step.py`, `tests/model/module/adoption/capture/result/test_result.py`, `tests/model/module/adoption/capture/shot/test_shot.py`, `tests/model/module/adoption/capture/target/test_target.py`, `tests/model/module/adoption/capture/test_enums.py`, `tests/model/module/adoption/step/test_enums.py`, `tests/model/module/spec/screenshot/manifest/entry/test_entry.py`, `tests/model/module/spec/screenshot/manifest/test_manifest.py`, `tests/module/adoption/capture/account/test_account.py`, `tests/module/adoption/capture/browser/conftest.py`, `tests/module/adoption/capture/browser/factory/test_factory.py`, `tests/module/adoption/capture/browser/stand_in_site.py`, `tests/module/adoption/capture/browser/test_browser.py`, `tests/module/adoption/capture/exception/test_adoption_capture_errors.py`, `tests/module/adoption/capture/plan/test_plan.py`, `tests/module/adoption/capture/report/test_report.py`, `tests/module/adoption/capture/request/test_request.py`, `tests/module/adoption/capture/run/factory/test_factory.py`, `tests/module/adoption/capture/run/run/conftest.py`, `tests/module/adoption/capture/run/run/helpers.py`, `tests/module/adoption/capture/run/run/test_cleanup.py`, `tests/module/adoption/capture/run/run/test_outcome.py`, `tests/module/adoption/capture/run/run/test_refusal.py`, `tests/module/adoption/capture/run/stand_in_capture.py`, `tests/module/adoption/capture/source/test_source.py`, `tests/module/adoption/capture/step/step/conftest.py`, `tests/module/adoption/capture/step/step/helpers.py`, `tests/module/adoption/capture/step/step/test_capture.py`, `tests/module/adoption/capture/step/step/test_cleanup.py`, `tests/module/adoption/capture/step/step/test_refusal.py`, `tests/module/adoption/capture/step/step/test_secret.py`, `tests/module/spec/screenshot/manifest/test_manifest.py`
- **T8.07** (open): `src/hscaffold/command/README.md`, `src/hscaffold/command/qa/README.md`, `src/hscaffold/command/qa/qa.py`, `src/hscaffold/command/qa/replay.py`, `src/hscaffold/model/module/qa/README.md`, `src/hscaffold/model/module/qa/bug/bug.py`, `src/hscaffold/model/module/qa/bug/exception/__init__.py`, `src/hscaffold/model/module/qa/bug/exception/bug_report_exceptions.py`, `src/hscaffold/model/module/qa/bug/replay/__init__.py`, `src/hscaffold/model/module/qa/bug/replay/enums.py`, `src/hscaffold/model/module/qa/bug/replay/exception/__init__.py`, `src/hscaffold/model/module/qa/bug/replay/exception/bug_replay_exceptions.py`, `src/hscaffold/model/module/qa/bug/replay/replay.py`, `src/hscaffold/module/qa/README.md`, `src/hscaffold/module/qa/contract/schema/bug-report.json`, `src/hscaffold/module/qa/replay/__init__.py`, `src/hscaffold/module/qa/replay/exception/__init__.py`, `src/hscaffold/module/qa/replay/exception/replay_errors.py`, `src/hscaffold/module/qa/replay/finding/__init__.py`, `src/hscaffold/module/qa/replay/finding/finding.py`, `src/hscaffold/module/qa/replay/item/__init__.py`, `src/hscaffold/module/qa/replay/item/item.py`, `src/hscaffold/module/qa/replay/replay.py`, `src/hscaffold/module/qa/replay/run/__init__.py`, `src/hscaffold/module/qa/replay/run/factory/__init__.py`, `src/hscaffold/module/qa/replay/run/factory/factory.py`, `src/hscaffold/module/qa/replay/run/run.py`, `src/hscaffold/module/qa/replay/script/__init__.py`, `src/hscaffold/module/qa/replay/script/run/__init__.py`, `src/hscaffold/module/qa/replay/script/run/factory/__init__.py`, `src/hscaffold/module/qa/replay/script/run/factory/factory.py`, `src/hscaffold/module/qa/replay/script/run/run.py`, `src/hscaffold/module/qa/replay/script/runner/__init__.py`, `src/hscaffold/module/qa/replay/script/runner/runner.py`, `src/hscaffold/module/qa/replay/text/__init__.py`, `src/hscaffold/module/qa/replay/text/text.py`, `tests/command/qa/test_qa.py`, `tests/command/qa/test_replay.py`, `tests/e2e/qa/replay/exception/test_replay_errors.py`, `tests/e2e/qa/replay/finding/test_finding.py`, `tests/e2e/qa/replay/item/stand_in_tool.py`, `tests/e2e/qa/replay/item/test_item.py`, `tests/e2e/qa/replay/replay/helpers.py`, `tests/e2e/qa/replay/replay/stand_in_tool.py`, `tests/e2e/qa/replay/replay/test_fingerprint.py`, `tests/e2e/qa/replay/replay/test_item.py`, `tests/e2e/qa/replay/replay/test_usage.py`, `tests/e2e/qa/replay/report/test_report.py`, `tests/e2e/qa/replay/run/factory/test_factory.py`, `tests/e2e/qa/replay/run/run/conftest.py`, `tests/e2e/qa/replay/run/run/helpers.py`, `tests/e2e/qa/replay/run/run/stand_in_runner.py`, `tests/e2e/qa/replay/run/run/test_label.py`, `tests/e2e/qa/replay/run/run/test_outcome.py`, `tests/e2e/qa/replay/run/run/test_refusal.py`, `tests/e2e/qa/replay/script/run/factory/test_factory.py`, `tests/e2e/qa/replay/script/run/helpers.py`, `tests/e2e/qa/replay/script/run/test_run.py`, `tests/e2e/qa/replay/script/runner/test_runner.py`, `tests/e2e/qa/replay/text/test_text.py`, `tests/model/module/qa/bug/replay/test_enums.py`, `tests/model/module/qa/bug/replay/test_replay.py`, `tests/model/module/qa/bug/test_bug.py`, `tests/model/module/qa/bug/test_replays.py`, `tests/module/qa/bug/ledger/test_ledger.py`

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `docs/technical/configuration.md` | T5.15 |
| `packaging/README.md` | free |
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
| `src/hscaffold/model/module/spec/README.md` | T7.09 |
| `src/hscaffold/module/README.md` | free |
| `src/hscaffold/module/spec/README.md` | free |
| `uv.lock` | free |

The other 15 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/module/spec/duplicate, src/hscaffold/module/spec/usage, tests/module/spec/duplicate, tests/module/spec/usage). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

- None: every such folder holds fewer than 4 Python files.

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T3.32

Commits on `origin/develop`: `544f8dfd5` T3.32: Clarification questions in place of refusals.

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
- `hscaffold.model.module.spec.check.enums`: class `SpecCheckName(StrEnum)`; class `SpecReportFormat(StrEnum)`
- `hscaffold.model.module.spec.clarification.edit.edit`: class `ClarificationEdit(BaseModel)`
  - `LINE_MIN: ClassVar[int]`
  - `PATH_SEPARATOR: ClassVar[str]`
  - `DRIVE_PATTERN: ClassVar[str]`
  - `page: str`
  - `line: int`
  - `before: str`
  - `after: str`
- `hscaffold.model.module.spec.clarification.edit.exception`: re-exports `SEClarificationEditInvalidAfter`, `SEClarificationEditInvalidBefore`, `SEClarificationEditInvalidLine`, `SEClarificationEditInvalidPage`, `SEClarificationEditUnchanged`, `SEInvalidClarificationEditException`
- `hscaffold.model.module.spec.clarification.edit.exception.clarification_edit_exceptions`: class `SEInvalidClarificationEditException(SEInvalidModelException)`; class `SEClarificationEditInvalidAfter(SEInvalidClarificationEditException)`; class `SEClarificationEditInvalidBefore(SEInvalidClarificationEditException)`; class `SEClarificationEditInvalidLine(SEInvalidClarificationEditException)`; class `SEClarificationEditInvalidPage(SEInvalidClarificationEditException)`; class `SEClarificationEditUnchanged(SEInvalidClarificationEditException)`
- `hscaffold.model.module.spec.clarification.enums`: class `ClarificationAnswer(StrEnum)`; class `ClarificationCheck(StrEnum)`; class `ClarificationMode(StrEnum)`
- `hscaffold.model.module.spec.clarification.finding.exception`: re-exports `SEClarificationFindingInvalidCheck`, `SEClarificationFindingInvalidFinding`, `SEClarificationFindingInvalidLine`, `SEClarificationFindingInvalidOptions`, `SEClarificationFindingInvalidPage`, `SEClarificationFindingInvalidRecommended`, `SEInvalidClarificationFindingException`
- `hscaffold.model.module.spec.clarification.finding.exception.clarification_finding_exceptions`: class `SEInvalidClarificationFindingException(SEInvalidModelException)`; class `SEClarificationFindingInvalidCheck(SEInvalidClarificationFindingException)`; class `SEClarificationFindingInvalidFinding(SEInvalidClarificationFindingException)`; class `SEClarificationFindingInvalidLine(SEInvalidClarificationFindingException)`; class `SEClarificationFindingInvalidOptions(SEInvalidClarificationFindingException)`; class `SEClarificationFindingInvalidPage(SEInvalidClarificationFindingException)`; class `SEClarificationFindingInvalidRecommended(SEInvalidClarificationFindingException)`
- `hscaffold.model.module.spec.clarification.finding.finding`: class `ClarificationFinding(BaseModel)`
  - `LINE_MIN: ClassVar[int]`
  - `OPTIONS_MIN: ClassVar[int]`
  - `RECOMMENDED: ClassVar[int]`
  - `PATH_SEPARATOR: ClassVar[str]`
  - `DRIVE_PATTERN: ClassVar[str]`
  - `check: ClarificationCheck`
  - `page: str`
  - `line: int`
  - `finding: str`
  - `options: List[ClarificationOption]`
  - `recommended: int`
- `hscaffold.model.module.spec.clarification.option.exception`: re-exports `SEClarificationOptionFreeWithEdit`, `SEClarificationOptionInvalidEdit`, `SEClarificationOptionInvalidFree`, `SEClarificationOptionInvalidLabel`, `SEClarificationOptionInvalidReason`, `SEInvalidClarificationOptionException`
- `hscaffold.model.module.spec.clarification.option.exception.clarification_option_exceptions`: class `SEInvalidClarificationOptionException(SEInvalidModelException)`; class `SEClarificationOptionFreeWithEdit(SEInvalidClarificationOptionException)`; class `SEClarificationOptionInvalidEdit(SEInvalidClarificationOptionException)`; class `SEClarificationOptionInvalidFree(SEInvalidClarificationOptionException)`; class `SEClarificationOptionInvalidLabel(SEInvalidClarificationOptionException)`; class `SEClarificationOptionInvalidReason(SEInvalidClarificationOptionException)`
- `hscaffold.model.module.spec.clarification.option.option`: class `ClarificationOption(BaseModel)`
  - `label: str`
  - `reason: Optional[str]`
  - `edit: Optional[ClarificationEdit]`
  - `free: bool`
- `hscaffold.model.module.spec.clarification.question.exception`: re-exports `SEClarificationQuestionAnswerIncomplete`, `SEClarificationQuestionInvalidAnswer`, `SEClarificationQuestionInvalidAnsweredAt`, `SEClarificationQuestionInvalidApplied`, `SEClarificationQuestionInvalidId`, `SEClarificationQuestionInvalidMode`, `SEClarificationQuestionInvalidTextDigest`, `SEInvalidClarificationQuestionException`
- `hscaffold.model.module.spec.clarification.question.exception.clarification_question_exceptions`: class `SEInvalidClarificationQuestionException(SEInvalidModelException)`; class `SEClarificationQuestionAnswerIncomplete(SEInvalidClarificationQuestionException)`; class `SEClarificationQuestionInvalidAnswer(SEInvalidClarificationQuestionException)`; class `SEClarificationQuestionInvalidAnsweredAt(SEInvalidClarificationQuestionException)`; class `SEClarificationQuestionInvalidApplied(SEInvalidClarificationQuestionException)`; class `SEClarificationQuestionInvalidId(SEInvalidClarificationQuestionException)`; class `SEClarificationQuestionInvalidMode(SEInvalidClarificationQuestionException)`; class `SEClarificationQuestionInvalidTextDigest(SEInvalidClarificationQuestionException)`
- `hscaffold.model.module.spec.clarification.question.question`: class `ClarificationQuestion(ClarificationFinding)`
  - `ID_PATTERN: ClassVar[str]`
  - `DIGEST_PATTERN: ClassVar[str]`
  - `id: str`
  - `mode: ClarificationMode`
  - `text_digest: str`
  - `answer: Optional[Union[int, ClarificationAnswer]]`
  - `answered_at: Optional[datetime]`
  - `applied: bool`
  - `@property def is_closed(self) -> bool`
  - `@property def key(self) -> Tuple[str, str, str, str]`
  - `def answered(self, answer: Union[int, ClarificationAnswer], answered_at: datetime, applied: bool=False) -> ClarificationQuestion`
  - `def warned(self) -> ClarificationQuestion`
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
- `hscaffold.module.spec.check.semantic.semantic`: class `SemanticCheck(ABC)`
  - `NAME: ClassVar[ClarificationCheck]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]`
- `hscaffold.module.spec.clarification.clarification`: class `SpecClarification`
  - `FREE_LABEL: ClassVar[str]`
  - `CHOICE_QUESTION: ClassVar[str]`
  - `FREE_QUESTION: ClassVar[str]`
  - `WRITE_QUESTION: ClassVar[str]`
  - `SKIP_KEY: ClassVar[str]`
  - `KEEP_KEY: ClassVar[str]`
  - `ANSWER_FROM: ClassVar[str]`
  - `def __init__(self, root: Path, tree: SpecTree, console: Optional[TerminalConsole]=None, record: Optional[ClarificationRecord]=None, logger: Optional[Logger]=None) -> None`
  - `def can_ask(self) -> bool`
  - `def raise_all(self, checks: Sequence[SemanticCheck], config: HarnessConfig, asking: bool=True) -> List[ClarificationQuestion]`
  - `def settle(self, questions: Sequence[ClarificationQuestion], failure_count: int, code: ExitCode) -> List[ClarificationQuestion]`
- `hscaffold.module.spec.clarification.edit.edit`: class `SpecPageEdit`
  - `ENCODING: ClassVar[str]`
  - `LINE_FEED: ClassVar[str]`
  - `CARRIAGE_RETURN: ClassVar[str]`
  - `REMOVED_MARK: ClassVar[str]`
  - `ADDED_MARK: ClassVar[str]`
  - `def __init__(self, folder: Path, logger: Optional[Logger]=None) -> None`
  - `def lines(self, edit: ClarificationEdit) -> List[str]`
  - `def apply(self, edit: ClarificationEdit) -> None`
- `hscaffold.module.spec.clarification.exception`: re-exports `SEClarificationEditRefused`, `SEClarificationError`
- `hscaffold.module.spec.clarification.exception.clarification_errors`: class `SEClarificationError(SEError)`; class `SEClarificationEditRefused(SEClarificationError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.module.spec.clarification.record.record`: class `ClarificationRecord`
  - `FOLDER: ClassVar[str]`
  - `RUN_FORMAT: ClassVar[str]`
  - `SUFFIX: ClassVar[str]`
  - `def __init__(self, root: Path, run: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `@property def path(self) -> Path`
  - `def closed(self) -> Set[Tuple[str, str, str, str]]`
  - `def write(self, questions: Sequence[ClarificationQuestion]) -> None`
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

### T3.34

Commits on `origin/develop`: `f3c4105b3` T3.34: Glossary and terminology drift.

- `hscaffold.model.module.spec.glossary.term.exception`: re-exports `SEGlossaryTermInvalidAliases`, `SEGlossaryTermInvalidDefinition`, `SEGlossaryTermInvalidPages`, `SEGlossaryTermInvalidTerm`, `SEInvalidGlossaryTermException`
- `hscaffold.model.module.spec.glossary.term.exception.glossary_term_exceptions`: class `SEInvalidGlossaryTermException(SEInvalidModelException)`; class `SEGlossaryTermInvalidAliases(SEInvalidGlossaryTermException)`; class `SEGlossaryTermInvalidDefinition(SEInvalidGlossaryTermException)`; class `SEGlossaryTermInvalidPages(SEInvalidGlossaryTermException)`; class `SEGlossaryTermInvalidTerm(SEInvalidGlossaryTermException)`
- `hscaffold.model.module.spec.glossary.term.term`: class `GlossaryTerm(BaseModel)`
  - `term: str`
  - `definition: str`
  - `aliases: List[str]`
  - `pages: List[str]`
- `hscaffold.module.spec.check.semantic.semantic`: class `SemanticCheck(ABC)`
  - `NAME: ClassVar[ClarificationCheck]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]`
- `hscaffold.module.spec.clarification.clarification`: class `SpecClarification`
  - `FREE_LABEL: ClassVar[str]`
  - `CHOICE_QUESTION: ClassVar[str]`
  - `FREE_QUESTION: ClassVar[str]`
  - `WRITE_QUESTION: ClassVar[str]`
  - `SKIP_KEY: ClassVar[str]`
  - `KEEP_KEY: ClassVar[str]`
  - `ANSWER_FROM: ClassVar[str]`
  - `def __init__(self, root: Path, tree: SpecTree, console: Optional[TerminalConsole]=None, record: Optional[ClarificationRecord]=None, logger: Optional[Logger]=None) -> None`
  - `def can_ask(self) -> bool`
  - `def raise_all(self, checks: Sequence[SemanticCheck], config: HarnessConfig, asking: bool=True) -> List[ClarificationQuestion]`
  - `def settle(self, questions: Sequence[ClarificationQuestion], failure_count: int, code: ExitCode) -> List[ClarificationQuestion]`
- `hscaffold.module.spec.glossary.check.check`: class `GlossaryCheck(SemanticCheck)`
  - `NAME: ClassVar[ClarificationCheck]`
  - `CANDIDATE: ClassVar[str]`
  - `CANDIDATE_WORDS_MAX: ClassVar[int]`
  - `NEAREST_CUTOFF: ClassVar[float]`
  - `UNREADABLE: ClassVar[str]`
  - `ENDINGS: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, page: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]`
- `hscaffold.module.spec.glossary.drift.drift`: class `DriftCheck(SemanticCheck)`
  - `NAME: ClassVar[ClarificationCheck]`
  - `DEFINITION: ClassVar[str]`
  - `WORD: ClassVar[str]`
  - `GAP: ClassVar[str]`
  - `def __init__(self, page: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]`
- `hscaffold.module.spec.glossary.exception`: re-exports `SEGlossaryError`, `SEGlossaryUnreadable`
- `hscaffold.module.spec.glossary.exception.glossary_errors`: class `SEGlossaryError(SEError)`; class `SEGlossaryUnreadable(SEGlossaryError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.module.spec.glossary.page.page`: class `GlossaryPage`
  - `DEFAULT_PAGE: ClassVar[str]`
  - `TERM_COLUMN: ClassVar[str]`
  - `DEFINITION_COLUMN: ClassVar[str]`
  - `ALIAS_COLUMN: ClassVar[str]`
  - `ALIAS_SEPARATOR: ClassVar[str]`
  - `EXCEPTIONS_HEADING: ClassVar[str]`
  - `SEPARATOR_ROW: ClassVar[str]`
  - `LEADING: ClassVar[str]`
  - `BULLET_MARKERS: ClassVar[List[str]]`
  - `def __init__(self, tree: SpecTree, page: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def exists(self) -> bool`
  - `def document(self) -> SpecDocument`
  - `def rows(self) -> List[Tuple[int, GlossaryTerm]]`
  - `def exceptions(self) -> List[str]`
- `hscaffold.module.spec.glossary.variant.variant`: class `GlossaryVariant`
  - `STEM_LETTERS: ClassVar[int]`
  - `SEPARATOR: ClassVar[str]`
  - `PLURAL: ClassVar[str]`
  - `BEFORE: ClassVar[str]`
  - `AFTER: ClassVar[str]`
  - `ES_AFTER: ClassVar[List[str]]`
  - `S_KEPT: ClassVar[List[str]]`
  - `ES_STEMS: ClassVar[List[str]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def normalised(self, text: str) -> str`
  - `def key(self, text: str) -> str`
  - `def exact(self, text: str) -> str`
  - `def pattern(self, text: str) -> str`

### T3.36

Commits on `origin/develop`: `79158aa84` T3.36: Contradictions across the specifications.

- `hscaffold.model.module.spec.contradiction.candidate.candidate`: class `ContradictionCandidate(BaseModel)`
  - `SHARED_IDS_MIN: ClassVar[int]`
  - `first: ContradictionStatement`
  - `second: ContradictionStatement`
  - `shared_ids: List[str]`
  - `status: ContradictionStatus`
  - `def with_status(self, status: ContradictionStatus) -> ContradictionCandidate`
- `hscaffold.model.module.spec.contradiction.candidate.exception`: re-exports `SEContradictionCandidateInvalidFirst`, `SEContradictionCandidateInvalidSecond`, `SEContradictionCandidateInvalidSharedIds`, `SEContradictionCandidateInvalidStatus`, `SEContradictionCandidateSamePage`, `SEInvalidContradictionCandidateException`
- `hscaffold.model.module.spec.contradiction.candidate.exception.contradiction_candidate_exceptions`: class `SEInvalidContradictionCandidateException(SEInvalidModelException)`; class `SEContradictionCandidateInvalidFirst(SEInvalidContradictionCandidateException)`; class `SEContradictionCandidateInvalidSecond(SEInvalidContradictionCandidateException)`; class `SEContradictionCandidateInvalidSharedIds(SEInvalidContradictionCandidateException)`; class `SEContradictionCandidateInvalidStatus(SEInvalidContradictionCandidateException)`; class `SEContradictionCandidateSamePage(SEInvalidContradictionCandidateException)`
- `hscaffold.model.module.spec.contradiction.enums`: class `ContradictionStatus(StrEnum)`; class `ContradictionValueKind(StrEnum)`
- `hscaffold.model.module.spec.contradiction.statement.exception`: re-exports `SEContradictionStatementInvalidIds`, `SEContradictionStatementInvalidLine`, `SEContradictionStatementInvalidPage`, `SEContradictionStatementInvalidText`, `SEContradictionStatementInvalidValues`, `SEInvalidContradictionStatementException`
- `hscaffold.model.module.spec.contradiction.statement.exception.contradiction_statement_exceptions`: class `SEInvalidContradictionStatementException(SEInvalidModelException)`; class `SEContradictionStatementInvalidIds(SEInvalidContradictionStatementException)`; class `SEContradictionStatementInvalidLine(SEInvalidContradictionStatementException)`; class `SEContradictionStatementInvalidPage(SEInvalidContradictionStatementException)`; class `SEContradictionStatementInvalidText(SEInvalidContradictionStatementException)`; class `SEContradictionStatementInvalidValues(SEInvalidContradictionStatementException)`
- `hscaffold.model.module.spec.contradiction.statement.statement`: class `ContradictionStatement(BaseModel)`
  - `LINE_MIN: ClassVar[int]`
  - `PATH_SEPARATOR: ClassVar[str]`
  - `DRIVE_PATTERN: ClassVar[str]`
  - `page: str`
  - `line: int`
  - `text: str`
  - `ids: List[str]`
  - `values: List[StatementValue]`
- `hscaffold.model.module.spec.contradiction.value.exception`: re-exports `SEInvalidStatementValueException`, `SEStatementValueInvalidKind`, `SEStatementValueInvalidSpan`, `SEStatementValueInvalidUnit`, `SEStatementValueInvalidValue`
- `hscaffold.model.module.spec.contradiction.value.exception.statement_value_exceptions`: class `SEInvalidStatementValueException(SEInvalidModelException)`; class `SEStatementValueInvalidKind(SEInvalidStatementValueException)`; class `SEStatementValueInvalidSpan(SEInvalidStatementValueException)`; class `SEStatementValueInvalidUnit(SEInvalidStatementValueException)`; class `SEStatementValueInvalidValue(SEInvalidStatementValueException)`
- `hscaffold.model.module.spec.contradiction.value.value`: class `StatementValue(BaseModel)`
  - `KEBAB_PATTERN: ClassVar[str]`
  - `kind: ContradictionValueKind`
  - `unit: Optional[str]`
  - `value: str`
  - `span: str`
  - `@property def key(self) -> Tuple[str, str]`
- `hscaffold.model.module.spec.contradiction.vocabulary.exception`: re-exports `SEContradictionVocabularyInvalidLimits`, `SEContradictionVocabularyInvalidModals`, `SEContradictionVocabularyInvalidUnits`, `SEInvalidContradictionVocabularyException`
- `hscaffold.model.module.spec.contradiction.vocabulary.exception.contradiction_vocabulary_exceptions`: class `SEInvalidContradictionVocabularyException(SEInvalidModelException)`; class `SEContradictionVocabularyInvalidLimits(SEInvalidContradictionVocabularyException)`; class `SEContradictionVocabularyInvalidModals(SEInvalidContradictionVocabularyException)`; class `SEContradictionVocabularyInvalidUnits(SEInvalidContradictionVocabularyException)`
- `hscaffold.model.module.spec.contradiction.vocabulary.vocabulary`: class `ContradictionVocabulary(BaseModel)`
  - `KEBAB_PATTERN: ClassVar[str]`
  - `ERRORS: ClassVar[Dict[str, Type[SEInvalidModelException]]]`
  - `units: Dict[str, List[str]]`
  - `limits: Dict[str, List[str]]`
  - `modals: Dict[str, List[str]]`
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
- `hscaffold.module.spec.clarification.clarification`: class `SpecClarification`
  - `FREE_LABEL: ClassVar[str]`
  - `CHOICE_QUESTION: ClassVar[str]`
  - `FREE_QUESTION: ClassVar[str]`
  - `WRITE_QUESTION: ClassVar[str]`
  - `SKIP_KEY: ClassVar[str]`
  - `KEEP_KEY: ClassVar[str]`
  - `ANSWER_FROM: ClassVar[str]`
  - `def __init__(self, root: Path, tree: SpecTree, console: Optional[TerminalConsole]=None, record: Optional[ClarificationRecord]=None, logger: Optional[Logger]=None) -> None`
  - `def can_ask(self) -> bool`
  - `def raise_all(self, checks: Sequence[SemanticCheck], config: HarnessConfig, asking: bool=True) -> List[ClarificationQuestion]`
  - `def settle(self, questions: Sequence[ClarificationQuestion], failure_count: int, code: ExitCode) -> List[ClarificationQuestion]`
- `hscaffold.module.spec.contradiction.agent.agent`: class `ContradictionAgent`
  - `TASK_ID: ClassVar[str]`
  - `TIER: ClassVar[AgentTier]`
  - `TIMEOUT_S: ClassVar[int]`
  - `ANSWER_KEY: ClassVar[str]`
  - `PROMPT: ClassVar[str]`
  - `def __init__(self, adapter: AiToolAdapter, worktree: Path, logger: Optional[Logger]=None) -> None`
  - `def request(self, candidate: ContradictionCandidate, number: int) -> AgentRequest`
  - `async def review(self, candidate: ContradictionCandidate, number: int) -> ContradictionCandidate`
- `hscaffold.module.spec.contradiction.contradiction`: class `ContradictionCheck(SemanticCheck)`
  - `NAME: ClassVar[ClarificationCheck]`
  - `FINDING: ClassVar[str]`
  - `FIRST_LABEL: ClassVar[str]`
  - `SECOND_LABEL: ClassVar[str]`
  - `BOTH_LABEL: ClassVar[str]`
  - `NEITHER_LABEL: ClassVar[str]`
  - `SKIPPED_NOTICE: ClassVar[str]`
  - `UNCONFIRMED_NOTICE: ClassVar[str]`
  - `def __init__(self, adapter: Optional[AiToolAdapter]=None, lookup: Optional[AdapterLookup]=None, values: Optional[StatementValues]=None, logger: Optional[Logger]=None) -> None`
  - `def candidates(self, tree: SpecTree) -> List[ContradictionCandidate]`
  - `def adapter_for(self, config: HarnessConfig) -> Optional[AiToolAdapter]`
  - `def confirm(self, tree: SpecTree, config: HarnessConfig, candidates: Sequence[ContradictionCandidate]) -> List[ContradictionCandidate]`
  - `def finding(self, tree: SpecTree, candidate: ContradictionCandidate) -> ClarificationFinding`
  - `def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]`
- `hscaffold.module.spec.contradiction.exception`: re-exports `SEContradictionAgentFailed`, `SEContradictionError`
- `hscaffold.module.spec.contradiction.exception.contradiction_errors`: class `SEContradictionError(SEError)`; class `SEContradictionAgentFailed(SEContradictionError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.module.spec.contradiction.pair.pair`: class `CitingPairs`
  - `SHARED_IDS_MIN: ClassVar[int]`
  - `def __init__(self, tree: SpecTree, values: Optional[StatementValues]=None, logger: Optional[Logger]=None) -> None`
  - `def citations(self, document: SpecDocument) -> Dict[int, List[str]]`
  - `def pairs(self, documents: Sequence[SpecDocument]) -> List[Tuple[SpecDocument, SpecDocument, List[str]]]`
  - `def candidates(self, documents: Sequence[SpecDocument]) -> List[ContradictionCandidate]`
- `hscaffold.module.spec.contradiction.search.search`: class `ContradictionSearch(SpecFlow)`
  - `COMMAND: ClassVar[str]`
  - `MISSING_ACTION: ClassVar[str]`
  - `def __init__(self, roots: ScopeRoots, folder: Optional[str]=None, console: Optional[TerminalConsole]=None, report_format: SpecReportFormat=SpecReportFormat.TEXT, check: Optional[ContradictionCheck]=None, logger: Optional[Logger]=None) -> None`
  - `def read(self) -> SpecTree`
  - `def write_json(self, questions: Sequence[ClarificationQuestion]) -> None`
  - `def search(self) -> ExitCode`
- `hscaffold.module.spec.contradiction.value.value`: class `StatementValues`
  - `SECTION: ClassVar[str]`
  - `NUMBER: ClassVar[str]`
  - `ENUM: ClassVar[str]`
  - `WORD_BEFORE: ClassVar[str]`
  - `WORD_AFTER: ClassVar[str]`
  - `def __init__(self, vocabulary: Optional[ContradictionVocabulary]=None, logger: Optional[Logger]=None) -> None`
  - `def of_line(self, text: str) -> List[StatementValue]`
  - `def differences(self, first: Sequence[StatementValue], second: Sequence[StatementValue]) -> List[Tuple[StatementValue, StatementValue]]`
