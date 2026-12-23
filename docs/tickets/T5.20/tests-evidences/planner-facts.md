# 🧭 Planner facts: T5.20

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

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/engine/orchestrator/routing, tests/engine/orchestrator/routing). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

- None: every such folder holds fewer than 4 Python files.

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T5.14

Commits on `origin/develop`: `0b831f10c` T5.14: One credit check shared by every session.

- `hscaffold.command.hscaffold`: class `HscaffoldCommand`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `VERSION_HELP: ClassVar[str]`
  - `def __init__(self, version: Optional[PackageVersion]=None, probe: Optional[ModeProbe]=None, telemetry: Optional[Telemetry]=None, logger: Optional[Logger]=None) -> None`
  - `def application(self) -> typer.Typer`
  - `def main() -> None`
- `hscaffold.command.rule.rule`: class `RuleCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `NEW_HELP: ClassVar[str]`
  - `ENFORCE_HELP: ClassVar[str]`
  - `BUDGET_HELP: ClassVar[str]`
  - `CHECK_HELP: ClassVar[str]`
  - `TITLE_HELP: ClassVar[str]`
  - `STATEMENT_HELP: ClassVar[str]`
  - `WHY_HELP: ClassVar[str]`
  - `CHECK_TEXT_HELP: ClassVar[str]`
  - `NON_INTERACTIVE_HELP: ClassVar[str]`
  - `ID_HELP: ClassVar[str]`
  - `KIND_HELP: ClassVar[str]`
  - `PATH_HELP: ClassVar[str]`
  - `WHAT_HELP: ClassVar[str]`
  - `REMOVE_HELP: ClassVar[str]`
  - `ONLY_HELP: ClassVar[str]`
  - `ADD_HELP: ClassVar[str]`
  - `DRAFT_HELP: ClassVar[str]`
  - `YES_HELP: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def register(self, app: typer.Typer) -> None`
  - `def new(self, ctx: typer.Context, title: Annotated[str, typer.Argument(help=RuleCommand.TITLE_HELP)], statement: Annotated[Optional[str], typer.Option('--statement', help=RuleCommand.STATEMENT_HELP)]=None, why: Annotated[Optional[str], typer.Option('--why', help=RuleCommand.WHY_HELP)]=None, check: Annotated[Optional[str], typer.Option('--check', help=RuleCommand.CHECK_TEXT_HELP)]=None, non_interactive: Annotated[bool, typer.Option('--non-interactive', help=RuleCommand.NON_INTERACTIVE_HELP)]=False) -> None`
  - `def enforce(self, ctx: typer.Context, rule_id: Annotated[str, typer.Argument(metavar='ID', help=RuleCommand.ID_HELP)], kind: Annotated[Optional[str], typer.Option('--kind', help=RuleCommand.KIND_HELP)]=None, path: Annotated[Optional[str], typer.Option('--path', help=RuleCommand.PATH_HELP)]=None, what: Annotated[Optional[str], typer.Option('--what', help=RuleCommand.WHAT_HELP)]=None, remove: Annotated[Optional[str], typer.Option('--remove', help=RuleCommand.REMOVE_HELP)]=None) -> None`
  - `def check(self, ctx: typer.Context, only: Annotated[Optional[str], typer.Option('--only', help=RuleCommand.ONLY_HELP)]=None) -> None`
  - `def budget(self, ctx: typer.Context) -> None`
  - `def add(self, ctx: typer.Context, draft: Annotated[Path, typer.Argument(metavar='DRAFT', help=RuleCommand.DRAFT_HELP)], yes: Annotated[bool, typer.Option('--yes', help=RuleCommand.YES_HELP)]=False) -> None`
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
- `hscaffold.module.lifecycle.exception`: re-exports `SELifecycleAccountMismatch`, `SELifecycleBackupFailed`, `SELifecycleConfigRefused`, `SELifecycleDogfoodingOff`, `SELifecycleError`, `SELifecycleManifestUnreadable`, `SELifecyclePathOutsideScope`, `SELifecyclePersonUnknown`, `SELifecycleScopeMissing`, `SELifecycleTeamMissing`
- `hscaffold.module.lifecycle.exception.lifecycle_errors`: class `SELifecycleError(SEError)`; class `SELifecycleAccountMismatch(SELifecycleError)`; class `SELifecycleBackupFailed(SELifecycleError)`; class `SELifecycleConfigRefused(SELifecycleError)`; class `SELifecycleDogfoodingOff(SELifecycleError)`; class `SELifecycleManifestUnreadable(SELifecycleError)`; class `SELifecyclePathOutsideScope(SELifecycleError)`; class `SELifecyclePersonUnknown(SELifecycleError)`; class `SELifecycleScopeMissing(SELifecycleError)`; class `SELifecycleTeamMissing(SELifecycleError)`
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
  - `MERGE_QUESTION: ClassVar[str]`
  - `OVERLAP_QUESTION: ClassVar[str]`
  - `OVERLAP_KEPT: ClassVar[str]`
  - `def __init__(self, roots: ScopeRoots, engine_version: str, scope: Optional[AiToolScope]=None, dry_run: bool=False, assume_yes: bool=False, lookup: Optional[AdapterLookup]=None, console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) -> None`
  - `def merges(self, root: Path, folder: OverrideFolder, raw: Mapping[str, str]) -> List[FileMerge]`
  - `def save_missing_bases(self, root: Path, folder: OverrideFolder, raw: Mapping[str, str]) -> List[str]`
  - `def upgrade(self) -> ExitCode`
- `hscaffold.module.rule.check.check`: class `RuleCheck(RulesFlow)`
  - `COMMAND: ClassVar[str]`
  - `EMPTY: ClassVar[str]`
  - `DONE: ClassVar[str]`
  - `FAILED: ClassVar[str]`
  - `DONE_BUDGET: ClassVar[str]`
  - `FAILED_BUDGET: ClassVar[str]`
  - `ASK: ClassVar[str]`
  - `QUESTION: ClassVar[str]`
  - `QUESTIONS: ClassVar[str]`
  - `INDEX_KINDS: ClassVar[Tuple[FindingKind, ...]]`
  - `PROOF_KINDS: ClassVar[Tuple[FindingKind, ...]]`
  - `PACK_KINDS: ClassVar[Tuple[FindingKind, ...]]`
  - `BACKLOG_LEFT: ClassVar[str]`
  - `BACKLOG_LEFT_ONE: ClassVar[str]`
  - `HEADERS: ClassVar[Tuple[str, str, str]]`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole]=None, index: Optional[RuleIndexFile]=None, pages: Optional[RulePageFile]=None, registry: Optional[EnforcementRegistryFile]=None, text: Optional[TextFile]=None, enforcer: Optional[RuleEnforcer]=None, budget: Optional[RuleBudget]=None, backlogs: Optional[RuleBacklogFile]=None, packs: Optional[RulePackCheck]=None, logger: Optional[Logger]=None) -> None`
  - `def inspect(self, settings: RulesConfig, only: Optional[str]=None) -> RuleReport`
  - `def show(self, report: RuleReport, project: str) -> None`
  - `async def check(self, only: Optional[str]=None) -> ExitCode`
- `hscaffold.module.rule.exception`: re-exports `SERuleConfigRefusedError`, `SERuleDefinitionUnreadableError`, `SERuleEnforcerKindUnknownError`, `SERuleEnforcerPathMissingError`, `SERuleEnforcerRunError`, `SERuleError`, `SERuleIndexMalformedError`, `SERuleInputMissingError`, `SERuleModuleOffError`, `SERulePageExistsError`, `SERuleRegistryOrphanError`, `SERuleRegistryUnreadableError`, `SERuleStatementTooLongError`, `SERuleUnknownError`
- `hscaffold.module.rule.exception.rule_errors`: class `SERuleError(SEError)`; class `SERuleConfigRefusedError(SERuleError)`; class `SERuleDefinitionUnreadableError(SERuleError)`; class `SERuleEnforcerKindUnknownError(SERuleError)`; class `SERuleEnforcerPathMissingError(SERuleError)`; class `SERuleEnforcerRunError(SERuleError)`; class `SERuleIndexMalformedError(SERuleError)`; class `SERuleInputMissingError(SERuleError)`; class `SERuleModuleOffError(SERuleError)`; class `SERulePageExistsError(SERuleError)`; class `SERuleRegistryOrphanError(SERuleError)`; class `SERuleRegistryUnreadableError(SERuleError)`; class `SERuleStatementTooLongError(SERuleError)`; class `SERuleUnknownError(SERuleError)`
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
- `hscaffold.module.rule.flow`: class `RulesFlow`
  - `CONFIG_FILE: ClassVar[str]`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) -> None`
  - `def harness(self) -> HarnessConfig`
  - `def settings(self, config: HarnessConfig) -> RulesConfig`
  - `def project_path(self, relative: str) -> Path`
- `hscaffold.module.setup.check.verification.exception`: re-exports `SESetupVerificationError`, `SESetupVerificationProblems`
- `hscaffold.module.setup.check.verification.exception.setup_verification_errors`: class `SESetupVerificationError(SEError)`; class `SESetupVerificationProblems(SESetupVerificationError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.module.setup.check.verification.verification`: class `SetupVerification`
  - `def __init__(self, roots: ScopeRoots, engine_version: str, lookup: Optional[AdapterLookup]=None, logger: Optional[Logger]=None) -> None`
- … 294 more line(s) left out: read the files above.

### T5.15

Commits on `origin/develop`: `b47a9b82e` T5.15: Workflow packs: step kinds, the pack schema and the `default` pack.

- `hscaffold.engine.orchestrator.pack.choice.choice`: class `WorkflowPackChoice`
  - `DEFAULT: ClassVar[str]`
  - `def __init__(self, packs: Optional[WorkflowPackFile]=None, logger: Optional[Logger]=None) -> None`
  - `def name_for(self, config: Optional[OrchestratorConfig]) -> str`
  - `def choose(self, config: Optional[OrchestratorConfig]) -> WorkflowPack`
- `hscaffold.engine.orchestrator.pack.exception`: re-exports `SEWorkflowPackEngineExcluded`, `SEWorkflowPackError`, `SEWorkflowPackInvalid`, `SEWorkflowPackMissing`, `SEWorkflowPackStepKindUnknown`, `SEWorkflowPackStepUnperformed`, `SEWorkflowPackUnreadable`
- `hscaffold.engine.orchestrator.pack.exception.workflow_pack_errors`: class `SEWorkflowPackError(SEError)`; class `SEWorkflowPackEngineExcluded(SEWorkflowPackError)`; class `SEWorkflowPackInvalid(SEWorkflowPackError)`; class `SEWorkflowPackMissing(SEWorkflowPackError)`; class `SEWorkflowPackStepKindUnknown(SEWorkflowPackError)`; class `SEWorkflowPackStepUnperformed(SEWorkflowPackError)`; class `SEWorkflowPackUnreadable(SEWorkflowPackError)`
- `hscaffold.engine.orchestrator.pack.file.file`: class `WorkflowPackFile`
  - `SECTION: ClassVar[str]`
  - `SUFFIX: ClassVar[str]`
  - `def __init__(self, folder: Optional[Path]=None, version: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def path(self, name: str) -> Path`
  - `def names(self) -> List[str]`
  - `def read(self, name: str) -> WorkflowPack`
- `hscaffold.engine.orchestrator.pack.kind.performer`: class `StepPerformer(ABC)`
  - `async def perform(self, step: WorkflowStep) -> None`
- `hscaffold.engine.orchestrator.pack.kind.registry`: class `StepKindRegistry`
  - `KINDS: ClassVar[Tuple[StepKind, ...]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def step_kinds(self) -> List[StepKind]`
  - `def require(self, name: str) -> StepKind`
- `hscaffold.engine.orchestrator.pack.run.factory.factory`: class `WorkflowPackRunFactory(RunnableFactory[WorkflowPackRun])`
  - `def __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], logger: Optional[Logger]=None) -> None`
  - `def create(self) -> WorkflowPackRun`
- `hscaffold.engine.orchestrator.pack.run.run`: class `WorkflowPackRun(AsyncRunnable)`
  - `def __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], logger: Optional[Logger]=None) -> None`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`
- `hscaffold.model.core.config.orchestrator.config`: class `OrchestratorConfig(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `AGENTS_MIN: ClassVar[int]`
  - `PERCENT_MIN: ClassVar[int]`
  - `PERCENT_MAX: ClassVar[int]`
  - `REPORT_INTERVAL_S_MIN: ClassVar[int]`
  - `ROLE_PATTERN: ClassVar[str]`
  - `TOOL_PATTERN: ClassVar[str]`
  - `NAME_PATTERN: ClassVar[str]`
  - `max_agents: int`
  - `max_cpu_percent: int`
  - `max_memory_percent: int`
  - `report_interval_s: int`
  - `ci_roles: Optional[Dict[str, List[str]]]`
  - `workflow: Optional[str]`
  - `routing: Optional[Dict[str, str]]`
  - `def serialize_section(self, handler: SerializerFunctionWrapHandler) -> Dict[str, JsonValue]`
- `hscaffold.model.core.config.orchestrator.exception`: re-exports `SEInvalidOrchestratorConfigException`, `SEOrchestratorConfigInvalidCiRoles`, `SEOrchestratorConfigInvalidMaxAgents`, `SEOrchestratorConfigInvalidMaxCpuPercent`, `SEOrchestratorConfigInvalidMaxMemoryPercent`, `SEOrchestratorConfigInvalidReportInterval`, `SEOrchestratorConfigInvalidRouting`, `SEOrchestratorConfigInvalidWorkflow`
- `hscaffold.model.core.config.orchestrator.exception.orchestrator_config_exceptions`: class `SEInvalidOrchestratorConfigException(SEInvalidHarnessConfigException)`; class `SEOrchestratorConfigInvalidCiRoles(SEInvalidOrchestratorConfigException)`; class `SEOrchestratorConfigInvalidMaxAgents(SEInvalidOrchestratorConfigException)`; class `SEOrchestratorConfigInvalidMaxCpuPercent(SEInvalidOrchestratorConfigException)`; class `SEOrchestratorConfigInvalidMaxMemoryPercent(SEInvalidOrchestratorConfigException)`; class `SEOrchestratorConfigInvalidReportInterval(SEInvalidOrchestratorConfigException)`; class `SEOrchestratorConfigInvalidRouting(SEInvalidOrchestratorConfigException)`; class `SEOrchestratorConfigInvalidWorkflow(SEInvalidOrchestratorConfigException)`
- `hscaffold.model.engine.orchestrator.pack.enums`: class `StepKind(StrEnum)`
- `hscaffold.model.engine.orchestrator.pack.exception`: re-exports `SEInvalidWorkflowPackException`, `SEWorkflowPackDuplicateStep`, `SEWorkflowPackInvalidEngine`, `SEWorkflowPackInvalidName`, `SEWorkflowPackInvalidSteps`, `SEWorkflowPackInvalidVersion`, `SEWorkflowPackRemovesControl`
- `hscaffold.model.engine.orchestrator.pack.exception.workflow_pack_exceptions`: class `SEInvalidWorkflowPackException(SEInvalidModelException)`; class `SEWorkflowPackDuplicateStep(SEInvalidWorkflowPackException)`; class `SEWorkflowPackInvalidEngine(SEInvalidWorkflowPackException)`; class `SEWorkflowPackInvalidName(SEInvalidWorkflowPackException)`; class `SEWorkflowPackInvalidSteps(SEInvalidWorkflowPackException)`; class `SEWorkflowPackInvalidVersion(SEInvalidWorkflowPackException)`; class `SEWorkflowPackRemovesControl(SEInvalidWorkflowPackException)`
- `hscaffold.model.engine.orchestrator.pack.pack`: class `WorkflowPack(BaseModel)`
  - `NAME_PATTERN: ClassVar[str]`
  - `VERSION_PATTERN: ClassVar[str]`
  - `UNGATED_KINDS: ClassVar[Tuple[AgentKind, ...]]`
  - `WRITE_TOOLS: ClassVar[Tuple[AgentTool, ...]]`
  - `READ_ONLY_CONTROLS: ClassVar[Dict[AgentKind, str]]`
  - `name: str`
  - `version: str`
  - `engine: str`
  - `steps: List[WorkflowStep]`
  - `def engine_range(self) -> EngineRange`
  - `def kinds(self) -> List[StepKind]`
- `hscaffold.model.engine.orchestrator.pack.step.exception`: re-exports `SEInvalidWorkflowStepException`, `SEWorkflowStepFieldMisplaced`, `SEWorkflowStepInvalidAgentKind`, `SEWorkflowStepInvalidCapabilities`, `SEWorkflowStepInvalidKind`, `SEWorkflowStepInvalidMaxAgents`, `SEWorkflowStepInvalidMaxTurns`, `SEWorkflowStepInvalidName`, `SEWorkflowStepInvalidReasoning`, `SEWorkflowStepInvalidRounds`, `SEWorkflowStepInvalidTestsFirst`, `SEWorkflowStepInvalidTier`, `SEWorkflowStepInvalidTimeout`, `SEWorkflowStepInvalidTools`
- `hscaffold.model.engine.orchestrator.pack.step.exception.workflow_step_exceptions`: class `SEInvalidWorkflowStepException(SEInvalidModelException)`; class `SEWorkflowStepFieldMisplaced(SEInvalidWorkflowStepException)`; class `SEWorkflowStepInvalidAgentKind(SEInvalidWorkflowStepException)`; class `SEWorkflowStepInvalidCapabilities(SEInvalidWorkflowStepException)`; class `SEWorkflowStepInvalidKind(SEInvalidWorkflowStepException)`; class `SEWorkflowStepInvalidMaxAgents(SEInvalidWorkflowStepException)`; class `SEWorkflowStepInvalidMaxTurns(SEInvalidWorkflowStepException)`; class `SEWorkflowStepInvalidName(SEInvalidWorkflowStepException)`; class `SEWorkflowStepInvalidReasoning(SEInvalidWorkflowStepException)`; class `SEWorkflowStepInvalidRounds(SEInvalidWorkflowStepException)`; class `SEWorkflowStepInvalidTestsFirst(SEInvalidWorkflowStepException)`; class `SEWorkflowStepInvalidTier(SEInvalidWorkflowStepException)`; class `SEWorkflowStepInvalidTimeout(SEInvalidWorkflowStepException)`; class `SEWorkflowStepInvalidTools(SEInvalidWorkflowStepException)`
- `hscaffold.model.engine.orchestrator.pack.step.step`: class `WorkflowStep(BaseModel)`
  - `NAME_PATTERN: ClassVar[str]`
  - `TURNS_MIN: ClassVar[int]`
  - `AGENTS_MIN: ClassVar[int]`
  - `ROUNDS_MIN: ClassVar[int]`
  - `TIMEOUT_S_MIN: ClassVar[int]`
  - `AGENT_FIELDS: ClassVar[Tuple[str, ...]]`
  - `name: str`
  - `kind: StepKind`
  - `agent_kind: Optional[AgentKind]`
  - `tier: Optional[AgentTier]`
  - `reasoning: Optional[ReasoningLevel]`
  - `max_turns: Optional[int]`
  - `max_agents: Optional[int]`
  - `rounds: Optional[int]`
  - `timeout_s: Optional[int]`
  - `tests_first: bool`
  - `tools: List[AgentTool]`
  - `capabilities: List[AdapterCapability]`

### T5.16

Commits on `origin/develop`: `0875f684c` T5.16: One model catalogue per provider, and generic reasoning levels.

- No Python or TypeScript source module: nothing to pin.
