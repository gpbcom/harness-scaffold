# 🧭 Planner facts: T6.10

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `e00925586` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T3.38** (open): `src/hscaffold/model/module/spec/README.md`, `src/hscaffold/model/module/spec/clarification/enums.py`, `src/hscaffold/model/module/spec/clarification/option/exception/__init__.py`, `src/hscaffold/model/module/spec/clarification/option/exception/clarification_option_exceptions.py`, `src/hscaffold/model/module/spec/clarification/option/option.py`, `src/hscaffold/model/module/spec/duplicate/__init__.py`, `src/hscaffold/model/module/spec/duplicate/enums.py`, `src/hscaffold/model/module/spec/duplicate/pair/__init__.py`, `src/hscaffold/model/module/spec/duplicate/pair/exception/__init__.py`, `src/hscaffold/model/module/spec/duplicate/pair/exception/duplicate_pair_exceptions.py`, `src/hscaffold/model/module/spec/duplicate/pair/pair.py`, `src/hscaffold/module/spec/README.md`, `src/hscaffold/module/spec/check/check.py`, `src/hscaffold/module/spec/clarification/clarification.py`, `src/hscaffold/module/spec/clarification/edit/edit.py`, `src/hscaffold/module/spec/duplicate/__init__.py`, `src/hscaffold/module/spec/duplicate/agent/__init__.py`, `src/hscaffold/module/spec/duplicate/agent/agent.py`, `src/hscaffold/module/spec/duplicate/candidate/__init__.py`, `src/hscaffold/module/spec/duplicate/candidate/candidate.py`, `src/hscaffold/module/spec/duplicate/duplicate.py`, `src/hscaffold/module/spec/duplicate/edit/__init__.py`, `src/hscaffold/module/spec/duplicate/edit/edit.py`, `src/hscaffold/module/spec/duplicate/exception/__init__.py`, `src/hscaffold/module/spec/duplicate/exception/duplicate_errors.py`, `src/hscaffold/module/spec/duplicate/field/__init__.py`, `src/hscaffold/module/spec/duplicate/field/field.py`, `src/hscaffold/module/spec/usage/__init__.py`, `src/hscaffold/module/spec/usage/graph/__init__.py`, `src/hscaffold/module/spec/usage/graph/graph.py`, `src/hscaffold/module/spec/usage/name/__init__.py`, `src/hscaffold/module/spec/usage/name/name.py`, `src/hscaffold/module/spec/usage/scope/__init__.py`, `src/hscaffold/module/spec/usage/scope/scope.py`, `src/hscaffold/module/spec/usage/usage.py`, `tests/model/module/spec/clarification/option/test_more.py`, `tests/model/module/spec/clarification/test_enums.py`, `tests/model/module/spec/duplicate/pair/test_pair.py`, `tests/model/module/spec/duplicate/test_enums.py`, `tests/module/spec/check/helpers.py`, `tests/module/spec/check/refusal/helpers.py`, `tests/module/spec/check/refusal/test_answered.py`, `tests/module/spec/check/refusal/test_duplicate.py`, `tests/module/spec/check/refusal/test_json.py`, `tests/module/spec/check/refusal/test_usage.py`, `tests/module/spec/clarification/clarification/merge/test_merge.py`, `tests/module/spec/clarification/edit/test_all.py`, `tests/module/spec/duplicate/agent/stand_in_tool.py`, `tests/module/spec/duplicate/agent/test_agent.py`, `tests/module/spec/duplicate/candidate/candidate/helpers.py`, `tests/module/spec/duplicate/candidate/candidate/test_alias.py`, `tests/module/spec/duplicate/candidate/candidate/test_fields.py`, `tests/module/spec/duplicate/candidate/candidate/test_name.py`, `tests/module/spec/duplicate/candidate/candidate/test_use_case.py`, `tests/module/spec/duplicate/candidate/test_speed.py`, `tests/module/spec/duplicate/duplicate/helpers.py`, `tests/module/spec/duplicate/duplicate/stand_in_tool.py`, `tests/module/spec/duplicate/duplicate/test_confirm.py`, `tests/module/spec/duplicate/duplicate/test_finding.py`, `tests/module/spec/duplicate/duplicate/test_questions.py`, `tests/module/spec/duplicate/edit/edit/helpers.py`, `tests/module/spec/duplicate/edit/edit/test_alias.py`, `tests/module/spec/duplicate/edit/edit/test_merge.py`, `tests/module/spec/duplicate/exception/test_duplicate_errors.py`, `tests/module/spec/duplicate/field/test_field.py`, `tests/module/spec/usage/graph/test_graph.py`, `tests/module/spec/usage/name/test_name.py`, `tests/module/spec/usage/scope/test_scope.py`, `tests/module/spec/usage/usage/helpers.py`, `tests/module/spec/usage/usage/test_finding.py`, `tests/module/spec/usage/usage/test_skip.py`, `tests/module/spec/usage/usage/test_unused.py`
- **T5.26** (open): `src/hscaffold/extension/adapter/ai/open/__init__.py`, `src/hscaffold/extension/adapter/ai/open/agent/README.md`, `src/hscaffold/extension/adapter/ai/open/agent/__init__.py`, `src/hscaffold/extension/adapter/ai/open/agent/agent.py`, `tests/extension/adapter/ai/open/agent/stand_in_tool.py`, `tests/extension/adapter/ai/open/agent/test_command.py`, `tests/extension/adapter/ai/open/agent/test_contract.py`, `tests/extension/adapter/ai/open/agent/test_provider.py`
- **T6.02** (open): `docs/technical/configuration.md`, `src/hscaffold/model/core/config/README.md`, `src/hscaffold/model/core/config/board/__init__.py`, `src/hscaffold/model/core/config/board/config.py`, `src/hscaffold/model/core/config/board/exception/__init__.py`, `src/hscaffold/model/core/config/board/exception/board_config_exceptions.py`, `src/hscaffold/model/core/config/harness/config/config.py`, `src/hscaffold/model/core/config/pm/column/__init__.py`, `src/hscaffold/model/core/config/pm/column/config.py`, `src/hscaffold/model/core/config/pm/column/exception/__init__.py`, `src/hscaffold/model/core/config/pm/column/exception/project_management_columns_config_exceptions.py`, `src/hscaffold/model/core/config/pm/config.py`, `src/hscaffold/model/module/board/README.md`, `src/hscaffold/model/module/board/cache/__init__.py`, `src/hscaffold/model/module/board/cache/cache.py`, `src/hscaffold/model/module/board/cache/entry/__init__.py`, `src/hscaffold/model/module/board/cache/entry/entry.py`, `src/hscaffold/model/module/board/cache/entry/exception/__init__.py`, `src/hscaffold/model/module/board/cache/entry/exception/cache_entry_exceptions.py`, `src/hscaffold/model/module/board/cache/exception/__init__.py`, `src/hscaffold/model/module/board/cache/exception/board_cache_exceptions.py`, `src/hscaffold/model/module/board/cache/pending/__init__.py`, `src/hscaffold/model/module/board/cache/pending/exception/__init__.py`, `src/hscaffold/model/module/board/cache/pending/exception/pending_move_exceptions.py`, `src/hscaffold/model/module/board/cache/pending/pending.py`, `src/hscaffold/model/module/board/move/__init__.py`, `src/hscaffold/model/module/board/move/enums.py`, `src/hscaffold/module/board/README.md`, `src/hscaffold/module/board/column/__init__.py`, `src/hscaffold/module/board/column/column.py`, `src/hscaffold/module/board/column/parent/__init__.py`, `src/hscaffold/module/board/column/parent/parent.py`, `src/hscaffold/module/board/move/__init__.py`, `src/hscaffold/module/board/move/cache/__init__.py`, `src/hscaffold/module/board/move/cache/cache.py`, `src/hscaffold/module/board/move/closing/__init__.py`, `src/hscaffold/module/board/move/closing/closing.py`, `src/hscaffold/module/board/move/exception/__init__.py`, `src/hscaffold/module/board/move/exception/board_move_errors.py`, `src/hscaffold/module/board/move/move.py`, `src/hscaffold/module/board/move/parent/__init__.py`, `src/hscaffold/module/board/move/parent/parent.py`, `src/hscaffold/module/board/move/replay/__init__.py`, `src/hscaffold/module/board/move/replay/replay.py`, `tests/model/core/config/board/test_config.py`, `tests/model/core/config/harness/config/test_config.py`, `tests/model/core/config/pm/column/test_config.py`, `tests/model/core/config/pm/test_config.py`, `tests/model/module/board/cache/entry/test_entry.py`, `tests/model/module/board/cache/pending/test_pending.py`, `tests/model/module/board/cache/test_cache.py`, `tests/model/module/board/move/test_enums.py`, `tests/module/board/column/parent/test_parent.py`, `tests/module/board/column/stand_in_tool.py`, `tests/module/board/column/test_column.py`, `tests/module/board/move/cache/test_cache.py`, `tests/module/board/move/closing/test_closing.py`, `tests/module/board/move/conftest.py`, `tests/module/board/move/exception/test_board_move_errors.py`, `tests/module/board/move/move/test_column.py`, `tests/module/board/move/move/test_no_tool.py`, `tests/module/board/move/move/test_order.py`, `tests/module/board/move/move/test_tracking.py`, `tests/module/board/move/move/test_unreachable.py`, `tests/module/board/move/parent/test_parent.py`, `tests/module/board/move/replay/test_replay.py`, `tests/module/board/move/stand_in_tool.py`
- **T6.16** (open): `docs/technical/README.md`, `docs/technical/adapters/github.md`, `docs/technical/adapters/gitlab.md`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/templates/adapter/git/github/pipeline/rebase.yml`, `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/rebase.yml`, `src/hscaffold/extension/adapter/git/bitbucket/README.md`, `src/hscaffold/extension/adapter/git/github/README.md`, `src/hscaffold/extension/adapter/git/gitlab/README.md`, `src/hscaffold/model/core/config/README.md`, `src/hscaffold/model/core/config/git/config.py`, `src/hscaffold/model/core/config/git/exception/__init__.py`, `src/hscaffold/model/core/config/git/exception/git_config_exceptions.py`, `src/hscaffold/module/setup/README.md`, `src/hscaffold/module/setup/generation/pipeline/render.py`, `tests/extension/adapter/git/rebase/helpers.py`, `tests/extension/adapter/git/rebase/run/stand_in_gh.py`, `tests/extension/adapter/git/rebase/run/stand_in_gitlab.py`, `tests/extension/adapter/git/rebase/run/test_github.py`, `tests/extension/adapter/git/rebase/run/test_gitlab.py`, `tests/extension/adapter/git/rebase/test_lack.py`, `tests/extension/adapter/git/rebase/test_manifest.py`, `tests/extension/adapter/git/rebase/test_render.py`, `tests/extension/adapter/git/rebase/test_syntax.py`, `tests/model/core/config/git/test_config.py`
- **T7.09** (open): `src/hscaffold/model/module/adoption/README.md`, `src/hscaffold/model/module/adoption/capture/__init__.py`, `src/hscaffold/model/module/adoption/capture/enums.py`, `src/hscaffold/model/module/adoption/capture/result/__init__.py`, `src/hscaffold/model/module/adoption/capture/result/exception/__init__.py`, `src/hscaffold/model/module/adoption/capture/result/exception/application_shot_result_exceptions.py`, `src/hscaffold/model/module/adoption/capture/result/result.py`, `src/hscaffold/model/module/adoption/capture/shot/__init__.py`, `src/hscaffold/model/module/adoption/capture/shot/exception/__init__.py`, `src/hscaffold/model/module/adoption/capture/shot/exception/application_shot_exceptions.py`, `src/hscaffold/model/module/adoption/capture/shot/shot.py`, `src/hscaffold/model/module/adoption/capture/target/__init__.py`, `src/hscaffold/model/module/adoption/capture/target/exception/__init__.py`, `src/hscaffold/model/module/adoption/capture/target/exception/application_target_exceptions.py`, `src/hscaffold/model/module/adoption/capture/target/target.py`, `src/hscaffold/model/module/adoption/step/enums.py`, `src/hscaffold/model/module/spec/README.md`, `src/hscaffold/model/module/spec/screenshot/manifest/entry/entry.py`, `src/hscaffold/model/module/spec/screenshot/manifest/entry/exception/__init__.py`, `src/hscaffold/model/module/spec/screenshot/manifest/entry/exception/screenshot_entry_exceptions.py`, `src/hscaffold/module/adoption/README.md`, `src/hscaffold/module/adoption/capture/__init__.py`, `src/hscaffold/module/adoption/capture/account/__init__.py`, `src/hscaffold/module/adoption/capture/account/account.py`, `src/hscaffold/module/adoption/capture/browser/__init__.py`, `src/hscaffold/module/adoption/capture/browser/browser.py`, `src/hscaffold/module/adoption/capture/browser/factory/__init__.py`, `src/hscaffold/module/adoption/capture/browser/factory/factory.py`, `src/hscaffold/module/adoption/capture/exception/__init__.py`, `src/hscaffold/module/adoption/capture/exception/adoption_capture_errors.py`, `src/hscaffold/module/adoption/capture/plan/__init__.py`, `src/hscaffold/module/adoption/capture/plan/plan.py`, `src/hscaffold/module/adoption/capture/report/__init__.py`, `src/hscaffold/module/adoption/capture/report/report.py`, `src/hscaffold/module/adoption/capture/request/__init__.py`, `src/hscaffold/module/adoption/capture/request/request.py`, `src/hscaffold/module/adoption/capture/run/__init__.py`, `src/hscaffold/module/adoption/capture/run/factory/__init__.py`, `src/hscaffold/module/adoption/capture/run/factory/factory.py`, `src/hscaffold/module/adoption/capture/run/run.py`, `src/hscaffold/module/adoption/capture/source/__init__.py`, `src/hscaffold/module/adoption/capture/source/source.py`, `src/hscaffold/module/adoption/capture/step/__init__.py`, `src/hscaffold/module/adoption/capture/step/step.py`, `tests/model/module/adoption/capture/result/test_result.py`, `tests/model/module/adoption/capture/shot/test_shot.py`, `tests/model/module/adoption/capture/target/test_target.py`, `tests/model/module/adoption/capture/test_enums.py`, `tests/model/module/adoption/step/test_enums.py`, `tests/model/module/spec/screenshot/manifest/entry/test_entry.py`, `tests/model/module/spec/screenshot/manifest/test_manifest.py`, `tests/module/adoption/capture/account/test_account.py`, `tests/module/adoption/capture/browser/conftest.py`, `tests/module/adoption/capture/browser/factory/test_factory.py`, `tests/module/adoption/capture/browser/stand_in_site.py`, `tests/module/adoption/capture/browser/test_browser.py`, `tests/module/adoption/capture/exception/test_adoption_capture_errors.py`, `tests/module/adoption/capture/plan/test_plan.py`, `tests/module/adoption/capture/report/test_report.py`, `tests/module/adoption/capture/request/test_request.py`, `tests/module/adoption/capture/run/factory/test_factory.py`, `tests/module/adoption/capture/run/run/conftest.py`, `tests/module/adoption/capture/run/run/helpers.py`, `tests/module/adoption/capture/run/run/test_cleanup.py`, `tests/module/adoption/capture/run/run/test_outcome.py`, `tests/module/adoption/capture/run/run/test_refusal.py`, `tests/module/adoption/capture/run/stand_in_capture.py`, `tests/module/adoption/capture/run/stand_in_factory.py`, `tests/module/adoption/capture/source/test_source.py`, `tests/module/adoption/capture/step/step/conftest.py`, `tests/module/adoption/capture/step/step/helpers.py`, `tests/module/adoption/capture/step/step/test_capture.py`, `tests/module/adoption/capture/step/step/test_cleanup.py`, `tests/module/adoption/capture/step/step/test_refusal.py`, `tests/module/adoption/capture/step/step/test_secret.py`, `tests/module/spec/screenshot/manifest/test_manifest.py`
- **T8.07** (committed on feature/tickets, not merged): `src/hscaffold/command/README.md`, `src/hscaffold/command/qa/README.md`, `src/hscaffold/command/qa/qa.py`, `src/hscaffold/command/qa/replay.py`, `src/hscaffold/model/module/qa/README.md`, `src/hscaffold/model/module/qa/bug/bug.py`, `src/hscaffold/model/module/qa/bug/exception/__init__.py`, `src/hscaffold/model/module/qa/bug/exception/bug_report_exceptions.py`, `src/hscaffold/model/module/qa/bug/replay/__init__.py`, `src/hscaffold/model/module/qa/bug/replay/enums.py`, `src/hscaffold/model/module/qa/bug/replay/exception/__init__.py`, `src/hscaffold/model/module/qa/bug/replay/exception/bug_replay_exceptions.py`, `src/hscaffold/model/module/qa/bug/replay/replay.py`, `src/hscaffold/module/qa/README.md`, `src/hscaffold/module/qa/contract/schema/bug-report.json`, `src/hscaffold/module/qa/replay/__init__.py`, `src/hscaffold/module/qa/replay/exception/__init__.py`, `src/hscaffold/module/qa/replay/exception/replay_errors.py`, `src/hscaffold/module/qa/replay/finding/__init__.py`, `src/hscaffold/module/qa/replay/finding/finding.py`, `src/hscaffold/module/qa/replay/item/__init__.py`, `src/hscaffold/module/qa/replay/item/item.py`, `src/hscaffold/module/qa/replay/replay.py`, `src/hscaffold/module/qa/replay/run/__init__.py`, `src/hscaffold/module/qa/replay/run/factory/__init__.py`, `src/hscaffold/module/qa/replay/run/factory/factory.py`, `src/hscaffold/module/qa/replay/run/run.py`, `src/hscaffold/module/qa/replay/script/__init__.py`, `src/hscaffold/module/qa/replay/script/run/__init__.py`, `src/hscaffold/module/qa/replay/script/run/factory/__init__.py`, `src/hscaffold/module/qa/replay/script/run/factory/factory.py`, `src/hscaffold/module/qa/replay/script/run/run.py`, `src/hscaffold/module/qa/replay/script/runner/__init__.py`, `src/hscaffold/module/qa/replay/script/runner/runner.py`, `src/hscaffold/module/qa/replay/text/__init__.py`, `src/hscaffold/module/qa/replay/text/text.py`, `tests/command/qa/test_qa.py`, `tests/command/qa/test_replay.py`, `tests/e2e/qa/replay/exception/test_replay_errors.py`, `tests/e2e/qa/replay/finding/test_finding.py`, `tests/e2e/qa/replay/item/stand_in_tool.py`, `tests/e2e/qa/replay/item/test_item.py`, `tests/e2e/qa/replay/replay/helpers.py`, `tests/e2e/qa/replay/replay/stand_in_tool.py`, `tests/e2e/qa/replay/replay/test_fingerprint.py`, `tests/e2e/qa/replay/replay/test_item.py`, `tests/e2e/qa/replay/replay/test_usage.py`, `tests/e2e/qa/replay/report/test_report.py`, `tests/e2e/qa/replay/run/factory/test_factory.py`, `tests/e2e/qa/replay/run/run/conftest.py`, `tests/e2e/qa/replay/run/run/helpers.py`, `tests/e2e/qa/replay/run/run/stand_in_runner.py`, `tests/e2e/qa/replay/run/run/test_label.py`, `tests/e2e/qa/replay/run/run/test_outcome.py`, `tests/e2e/qa/replay/run/run/test_refusal.py`, `tests/e2e/qa/replay/script/run/factory/test_factory.py`, `tests/e2e/qa/replay/script/run/helpers.py`, `tests/e2e/qa/replay/script/run/test_run.py`, `tests/e2e/qa/replay/script/runner/test_runner.py`, `tests/e2e/qa/replay/text/test_text.py`, `tests/model/module/qa/bug/replay/test_enums.py`, `tests/model/module/qa/bug/replay/test_replay.py`, `tests/model/module/qa/bug/test_bug.py`, `tests/model/module/qa/bug/test_replays.py`, `tests/module/qa/bug/ledger/test_ledger.py`
- **T9.07** (open): `.github/workflows/README.md`, `.github/workflows/package-binaries.yml`, `.github/workflows/package-homebrew.yml`, `.github/workflows/package-pypi.yml`, `.github/workflows/release.yml`, `packaging/README.md`, `packaging/release/assets.py`, `packaging/release/plan.py`, `packaging/release/push.sh`, `packaging/release/summary.py`, `tests/ci/workflows/test_package_workflows.py`, `tests/packaging/freeze/workflow/test_package_binaries.py`, `tests/packaging/homebrew/workflow/test_package_homebrew.py`, `tests/packaging/pypi/test_workflow.py`, `tests/packaging/release/test_assets.py`, `tests/packaging/release/test_plan.py`, `tests/packaging/release/test_push.py`, `tests/packaging/release/test_summary.py`, `tests/packaging/release/workflow/test_build.py`, `tests/packaging/release/workflow/test_publish.py`, `tests/packaging/release/workflow/test_summary.py`, `tests/packaging/release/workflow/test_trigger.py`, `tests/packaging/release/workflow/test_verify.py`

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `docs/technical/README.md` | T6.16 |
| `docs/technical/adapters/github.md` | T6.16 |
| `docs/technical/adapters/gitlab.md` | T6.16 |
| `docs/technical/configuration.md` | T6.02 |
| `packaging/README.md` | T9.07 |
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
| `src/hscaffold/model/module/spec/README.md` | T3.38, T7.09 |
| `src/hscaffold/module/README.md` | free |
| `src/hscaffold/module/spec/README.md` | T3.38 |
| `uv.lock` | free |

The other 12 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/module/ticket/start/rule, tests/module/ticket/start/rule). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

| Folder | Python files | Open tickets adding files |
| --- | --- | --- |
| `tests/module/ticket/start/rule/rule` | 5 of 5 | none |

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T5.23

Commits on `origin/develop`: `7b7fb26b5` T5.23: A verified assignee before a ticket is planned or run.

- `hscaffold.module.ticket.assignee.assignee`: class `TicketAssignee(TicketFlow)`
  - `CONFIRM_QUESTION: ClassVar[str]`
  - `LEAVE_QUESTION: ClassVar[str]`
  - `ASSIGNED_LINE: ClassVar[str]`
  - `LEFT_LINE: ClassVar[str]`
  - `ANSWER_FROM: ClassVar[str]`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole]=None, lookup: Optional[AdapterLookup]=None, home: Optional[Path]=None, settings: Optional[PersonalSettingsFile]=None, claims: Optional[ClaimFile]=None, clock: Optional[Callable[[], datetime]]=None, logger: Optional[Logger]=None) -> None`
  - `def active(self) -> bool`
  - `def ensure(self, ticket_ids: Sequence[str]) -> List[str]`
  - `def write_line(self, ticket_id: str) -> None`
  - `def require(self, ticket_id: str) -> None`
- `hscaffold.module.ticket.assignee.exception`: re-exports `SETicketAssigneeDeclined`, `SETicketAssigneeError`, `SETicketAssigneeHeld`, `SETicketAssigneePageMissing`, `SETicketAssigneeUnattended`, `SETicketAssigneeUnverified`
- `hscaffold.module.ticket.assignee.exception.ticket_assignee_errors`: class `SETicketAssigneeError(SETicketError)`; class `SETicketAssigneeDeclined(SETicketAssigneeError)`; class `SETicketAssigneeHeld(SETicketAssigneeError)`; class `SETicketAssigneePageMissing(SETicketAssigneeError)`; class `SETicketAssigneeUnattended(SETicketAssigneeError)`; class `SETicketAssigneeUnverified(SETicketAssigneeError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.module.ticket.assignee.page.page`: class `TicketAssigneePage`
  - `FILE_NAME: ClassVar[str]`
  - `PREFIX: ClassVar[str]`
  - `STATUS_PREFIX: ClassVar[str]`
  - `def __init__(self, folder: Path, logger: Optional[Logger]=None) -> None`
  - `def read(self) -> Optional[str]`
  - `def write(self, login: str) -> bool`
- `hscaffold.module.ticket.group.planning.planning`: class `TicketGroupPlanning(TicketFlow)`
  - `BEING_WRITTEN_LINE: ClassVar[str]`
  - `KEPT_LINE: ClassVar[str]`
  - `LEFT_OUT_LINE: ClassVar[str]`
  - `FAILED_LINE: ClassVar[str]`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole]=None, adapter: Optional[AiToolAdapter]=None, group: Optional[TicketGroup]=None, assignee: Optional[TicketAssignee]=None, logger: Optional[Logger]=None) -> None`
  - `async def plan(self, refs: Sequence[str]) -> ExitCode`
- `hscaffold.module.ticket.group.run.run`: class `TicketGroupRun(AsyncRunnable)`
  - `POLL_INTERVAL_S: ClassVar[float]`
  - `START_LINE: ClassVar[str]`
  - `HELD_LINE: ClassVar[str]`
  - `LEFT_OUT_LINE: ClassVar[str]`
  - `STOPPED_LINE: ClassVar[str]`
  - `def __init__(self, root: Path, refs: Sequence[str], console: Optional[TerminalConsole]=None, adapter: Optional[AiToolAdapter]=None, limit: Optional[LimitGate]=None, group: Optional[TicketGroup]=None, rule: Optional[StartRule]=None, host: Optional[GitHostAdapter]=None, assignee: Optional[TicketAssignee]=None, logger: Optional[Logger]=None) -> None`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`
- `hscaffold.module.ticket.plan.planning`: class `TicketPlanning(TicketFlow)`
  - `PROMPT_FILE: ClassVar[str]`
  - `ANSWERS_MAX: ClassVar[int]`
  - `WRITTEN_EVENT: ClassVar[str]`
  - `TICKET_FILE: ClassVar[str]`
  - `PLAN_FILE: ClassVar[str]`
  - `NO_PROBLEM: ClassVar[str]`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole]=None, adapter: Optional[AiToolAdapter]=None, assignee: Optional[TicketAssignee]=None, logger: Optional[Logger]=None) -> None`
  - `async def plan(self, ticket_id: str) -> ExitCode`
- `hscaffold.module.ticket.start.rule.assignee.assignee`: class `StartAssignee`
  - `REASON: ClassVar[str]`
  - `def __init__(self, own: Sequence[str], active: bool=True, logger: Optional[Logger]=None) -> None`
  - `def reason(self, ticket_id: str) -> Optional[str]`
  - `def is_reason(self, reason: str) -> bool`
- `hscaffold.module.ticket.start.rule.rule`: class `StartRule`
  - `PLAN_REASON: ClassVar[str]`
  - `STARTED_REASON: ClassVar[str]`
  - `PREREQUISITE_REASON: ClassVar[str]`
  - `UNMERGED_REASON: ClassVar[str]`
  - `FILE_REASON: ClassVar[str]`
  - `LIMIT_REASON: ClassVar[str]`
  - `TICKETS_FOLDER: ClassVar[str]`
  - `def __init__(self, root: Path, config: HarnessConfig, limit: Optional[LimitGate]=None, done: Optional[DoneTickets]=None, mergeable: Optional[MergeableFileSet]=None, record: Optional[TicketRunRecord]=None, assignee: Optional[StartAssignee]=None, logger: Optional[Logger]=None) -> None`
  - `def shared(self, own: Sequence[str], held: Sequence[str]) -> List[Tuple[str, str]]`
  - `def unforceable(self, verdict: StartVerdict) -> List[str]`
  - `async def judge(self, row: RoadmapTicketRow, group: Sequence[str], running: Set[str]) -> StartVerdict`
