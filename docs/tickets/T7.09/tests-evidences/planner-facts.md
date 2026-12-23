# 🧭 Planner facts: T7.09

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `c724cc193` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T3.12** (committed on feature/tickets, not merged): `src/hscaffold/command/README.md`, `src/hscaffold/command/spec/gui/check.py`, `src/hscaffold/command/spec/mockups.py`, `src/hscaffold/model/module/spec/README.md`, `src/hscaffold/model/module/spec/freshness/__init__.py`, `src/hscaffold/model/module/spec/freshness/enums.py`, `src/hscaffold/model/module/spec/freshness/finding/__init__.py`, `src/hscaffold/model/module/spec/freshness/finding/exception/__init__.py`, `src/hscaffold/model/module/spec/freshness/finding/exception/freshness_finding_exceptions.py`, `src/hscaffold/model/module/spec/freshness/finding/finding.py`, `src/hscaffold/module/spec/README.md`, `src/hscaffold/module/spec/freshness/__init__.py`, `src/hscaffold/module/spec/freshness/exception/__init__.py`, `src/hscaffold/module/spec/freshness/exception/spec_freshness_errors.py`, `src/hscaffold/module/spec/freshness/freshness.py`, `src/hscaffold/module/spec/freshness/mockup/__init__.py`, `src/hscaffold/module/spec/freshness/mockup/mockup.py`, `src/hscaffold/module/spec/freshness/orphan/__init__.py`, `src/hscaffold/module/spec/freshness/orphan/orphan.py`, `src/hscaffold/module/spec/freshness/report/__init__.py`, `src/hscaffold/module/spec/freshness/report/report.py`, `src/hscaffold/module/spec/freshness/scope/__init__.py`, `src/hscaffold/module/spec/freshness/scope/scope.py`, `src/hscaffold/module/spec/freshness/screenshot/__init__.py`, `src/hscaffold/module/spec/freshness/screenshot/screenshot.py`, `tests/command/spec/gui/test_check.py`, `tests/model/module/spec/freshness/finding/test_finding.py`, `tests/model/module/spec/freshness/test_enums.py`, `tests/module/spec/freshness/exception/test_spec_freshness_errors.py`, `tests/module/spec/freshness/freshness/conftest.py`, `tests/module/spec/freshness/freshness/helpers.py`, `tests/module/spec/freshness/freshness/test_clean.py`, `tests/module/spec/freshness/freshness/test_missing.py`, `tests/module/spec/freshness/freshness/test_partial.py`, `tests/module/spec/freshness/freshness/test_stale.py`, `tests/module/spec/freshness/mockup/test_mockup.py`, `tests/module/spec/freshness/orphan/test_orphan.py`, `tests/module/spec/freshness/report/test_report.py`, `tests/module/spec/freshness/scope/test_scope.py`, `tests/module/spec/freshness/screenshot/test_screenshot.py`
- **T5.15** (open): `docs/technical/configuration.md`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/app.yaml`, `src/hscaffold/engine/orchestrator/README.md`, `src/hscaffold/engine/orchestrator/pack/__init__.py`, `src/hscaffold/engine/orchestrator/pack/choice/__init__.py`, `src/hscaffold/engine/orchestrator/pack/choice/choice.py`, `src/hscaffold/engine/orchestrator/pack/exception/__init__.py`, `src/hscaffold/engine/orchestrator/pack/exception/workflow_pack_errors.py`, `src/hscaffold/engine/orchestrator/pack/file/__init__.py`, `src/hscaffold/engine/orchestrator/pack/file/file.py`, `src/hscaffold/engine/orchestrator/pack/kind/__init__.py`, `src/hscaffold/engine/orchestrator/pack/kind/performer.py`, `src/hscaffold/engine/orchestrator/pack/kind/registry.py`, `src/hscaffold/engine/orchestrator/pack/run/__init__.py`, `src/hscaffold/engine/orchestrator/pack/run/factory/__init__.py`, `src/hscaffold/engine/orchestrator/pack/run/factory/factory.py`, `src/hscaffold/engine/orchestrator/pack/run/run.py`, `src/hscaffold/model/core/config/README.md`, `src/hscaffold/model/core/config/orchestrator/config.py`, `src/hscaffold/model/core/config/orchestrator/exception/__init__.py`, `src/hscaffold/model/core/config/orchestrator/exception/orchestrator_config_exceptions.py`, `src/hscaffold/model/engine/orchestrator/pack/README.md`, `src/hscaffold/model/engine/orchestrator/pack/__init__.py`, `src/hscaffold/model/engine/orchestrator/pack/enums.py`, `src/hscaffold/model/engine/orchestrator/pack/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/pack/exception/workflow_pack_exceptions.py`, `src/hscaffold/model/engine/orchestrator/pack/pack.py`, `src/hscaffold/model/engine/orchestrator/pack/step/__init__.py`, `src/hscaffold/model/engine/orchestrator/pack/step/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/pack/step/exception/workflow_step_exceptions.py`, `src/hscaffold/model/engine/orchestrator/pack/step/step.py`, `tests/engine/orchestrator/pack/choice/test_choice.py`, `tests/engine/orchestrator/pack/default/stand_in_recorder.py`, `tests/engine/orchestrator/pack/default/test_flow.py`, `tests/engine/orchestrator/pack/default/test_neutral.py`, `tests/engine/orchestrator/pack/default/test_parity.py`, `tests/engine/orchestrator/pack/exception/test_workflow_pack_errors.py`, `tests/engine/orchestrator/pack/file/helpers.py`, `tests/engine/orchestrator/pack/file/test_file.py`, `tests/engine/orchestrator/pack/kind/test_registry.py`, `tests/engine/orchestrator/pack/run/factory/test_factory.py`, `tests/engine/orchestrator/pack/run/stand_in_performer.py`, `tests/engine/orchestrator/pack/run/test_run.py`, `tests/model/core/config/orchestrator/test_config.py`, `tests/model/engine/orchestrator/pack/pack/helpers.py`, `tests/model/engine/orchestrator/pack/pack/test_control.py`, `tests/model/engine/orchestrator/pack/pack/test_pack.py`, `tests/model/engine/orchestrator/pack/step/test_step.py`, `tests/model/engine/orchestrator/pack/test_enums.py`
- **T5.23** (open): `src/hscaffold/module/ticket/README.md`, `src/hscaffold/module/ticket/assignee/__init__.py`, `src/hscaffold/module/ticket/assignee/assignee.py`, `src/hscaffold/module/ticket/assignee/exception/__init__.py`, `src/hscaffold/module/ticket/assignee/exception/ticket_assignee_errors.py`, `src/hscaffold/module/ticket/assignee/page/__init__.py`, `src/hscaffold/module/ticket/assignee/page/page.py`, `src/hscaffold/module/ticket/group/planning/planning.py`, `src/hscaffold/module/ticket/group/run/run.py`, `src/hscaffold/module/ticket/plan/planning.py`, `src/hscaffold/module/ticket/start/rule/assignee/__init__.py`, `src/hscaffold/module/ticket/start/rule/assignee/assignee.py`, `src/hscaffold/module/ticket/start/rule/rule.py`, `tests/module/ticket/assignee/assignee/conftest.py`, `tests/module/ticket/assignee/assignee/group/test_group.py`, `tests/module/ticket/assignee/assignee/test_claim.py`, `tests/module/ticket/assignee/assignee/test_other.py`, `tests/module/ticket/assignee/assignee/test_plain.py`, `tests/module/ticket/assignee/assignee/test_unattended.py`, `tests/module/ticket/assignee/assignee/test_unverified.py`, `tests/module/ticket/assignee/exception/test_ticket_assignee_errors.py`, `tests/module/ticket/assignee/flow/stand_in_assignee.py`, `tests/module/ticket/assignee/helpers.py`, `tests/module/ticket/assignee/host/stand_in_host.py`, `tests/module/ticket/assignee/lookup/stand_in_lookup.py`, `tests/module/ticket/assignee/page/test_page.py`, `tests/module/ticket/assignee/stand_in_assignee.py`, `tests/module/ticket/assignee/stand_in_host.py`, `tests/module/ticket/assignee/stand_in_lookup.py`, `tests/module/ticket/assignee/stand_in_tool.py`, `tests/module/ticket/assignee/tool/stand_in_tool.py`, `tests/module/ticket/group/planning/test_assignee.py`, `tests/module/ticket/group/run/test_assignee.py`, `tests/module/ticket/plan/planning/test_assignee.py`, `tests/module/ticket/start/rule/assignee/test_assignee.py`, `tests/module/ticket/start/rule/rule/assignee/test_assignee.py`, `tests/module/ticket/start/rule/rule/assignee/test_force.py`
- **T5.25** (committed on feature/tickets, not merged): `src/hscaffold/core/terminal/README.md`, `src/hscaffold/core/terminal/progress/report.py`, `src/hscaffold/engine/orchestrator/README.md`, `src/hscaffold/engine/orchestrator/run/agent/request.py`, `src/hscaffold/engine/orchestrator/run/progress/deadlock/__init__.py`, `src/hscaffold/engine/orchestrator/run/progress/deadlock/deadlock.py`, `src/hscaffold/engine/orchestrator/run/progress/progress.py`, `src/hscaffold/engine/orchestrator/run/progress/source/source.py`, `src/hscaffold/engine/orchestrator/run/progress/state/__init__.py`, `src/hscaffold/engine/orchestrator/run/progress/state/state.py`, `src/hscaffold/model/engine/orchestrator/run/progress/README.md`, `src/hscaffold/model/engine/orchestrator/run/progress/agent/evidence/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/progress/agent/evidence/evidence.py`, `src/hscaffold/model/engine/orchestrator/run/progress/agent/evidence/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/progress/agent/evidence/exception/agent_evidence_exceptions.py`, `src/hscaffold/model/engine/orchestrator/run/progress/agent/line/enums.py`, `src/hscaffold/model/engine/orchestrator/run/progress/run/evidence/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/progress/run/evidence/evidence.py`, `src/hscaffold/model/engine/orchestrator/run/progress/run/evidence/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/progress/run/evidence/exception/run_evidence_exceptions.py`, `src/hscaffold/model/engine/orchestrator/run/progress/run/snapshot/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/progress/run/snapshot/exception/run_snapshot_exceptions.py`, `src/hscaffold/model/engine/orchestrator/run/progress/run/snapshot/snapshot.py`, `src/hscaffold/model/module/ticket/README.md`, `src/hscaffold/model/module/ticket/timing/step/__init__.py`, `src/hscaffold/model/module/ticket/timing/step/exception/__init__.py`, `src/hscaffold/model/module/ticket/timing/step/exception/agent_step_exceptions.py`, `src/hscaffold/model/module/ticket/timing/step/step.py`, `src/hscaffold/module/ticket/README.md`, `src/hscaffold/module/ticket/run/worker/worker.py`, `src/hscaffold/module/ticket/timing/step/__init__.py`, `src/hscaffold/module/ticket/timing/step/step.py`, `tests/core/terminal/progress/test_report.py`, `tests/engine/orchestrator/run/agent/stand_in_catalog_tool.py`, `tests/engine/orchestrator/run/agent/test_request.py`, `tests/engine/orchestrator/run/progress/deadlock/test_deadlock.py`, `tests/engine/orchestrator/run/progress/evidence_stand_in.py`, `tests/engine/orchestrator/run/progress/state/test_state.py`, `tests/engine/orchestrator/run/progress/test_reporter.py`, `tests/model/engine/orchestrator/run/progress/agent/evidence/test_evidence.py`, `tests/model/engine/orchestrator/run/progress/agent/line/test_enums.py`, `tests/model/engine/orchestrator/run/progress/run/evidence/test_evidence.py`, `tests/model/engine/orchestrator/run/progress/run/snapshot/test_snapshot.py`, `tests/model/module/ticket/timing/step/test_step.py`, `tests/module/ticket/run/worker/test_worker.py`, `tests/module/ticket/timing/step/test_step.py`
- **T5.26** (open): `src/hscaffold/extension/adapter/ai/open/__init__.py`, `src/hscaffold/extension/adapter/ai/open/agent/README.md`, `src/hscaffold/extension/adapter/ai/open/agent/__init__.py`, `src/hscaffold/extension/adapter/ai/open/agent/agent.py`, `tests/extension/adapter/ai/open/agent/stand_in_tool.py`, `tests/extension/adapter/ai/open/agent/test_command.py`, `tests/extension/adapter/ai/open/agent/test_contract.py`, `tests/extension/adapter/ai/open/agent/test_provider.py`
- **T7.08** (committed on feature/tickets, not merged): `src/hscaffold/extension/pack/python/README.md`, `src/hscaffold/extension/pack/python/code/item/scanner.py`, `src/hscaffold/extension/pack/python/route/__init__.py`, `src/hscaffold/extension/pack/python/route/route.py`, `src/hscaffold/extension/pack/typescript/README.md`, `src/hscaffold/extension/pack/typescript/code/scanner.py`, `src/hscaffold/extension/pack/typescript/route/__init__.py`, `src/hscaffold/extension/pack/typescript/route/route.py`, `src/hscaffold/model/core/config/README.md`, `src/hscaffold/model/core/config/interface/adopt/__init__.py`, `src/hscaffold/model/core/config/interface/adopt/account/__init__.py`, `src/hscaffold/model/core/config/interface/adopt/account/config.py`, `src/hscaffold/model/core/config/interface/adopt/account/enums.py`, `src/hscaffold/model/core/config/interface/adopt/account/exception/__init__.py`, `src/hscaffold/model/core/config/interface/adopt/account/exception/account_config_exceptions.py`, `src/hscaffold/model/core/config/interface/adopt/config.py`, `src/hscaffold/model/core/config/interface/adopt/exception/__init__.py`, `src/hscaffold/model/core/config/interface/adopt/exception/adopt_config_exceptions.py`, `src/hscaffold/model/core/config/interface/gui/config.py`, `src/hscaffold/model/module/adoption/README.md`, `src/hscaffold/model/module/adoption/screen/__init__.py`, `src/hscaffold/model/module/adoption/screen/enums.py`, `src/hscaffold/model/module/adoption/screen/found/__init__.py`, `src/hscaffold/model/module/adoption/screen/found/exception/__init__.py`, `src/hscaffold/model/module/adoption/screen/found/exception/found_screen_exceptions.py`, `src/hscaffold/model/module/adoption/screen/found/found.py`, `src/hscaffold/model/module/adoption/screen/inventory/__init__.py`, `src/hscaffold/model/module/adoption/screen/inventory/exception/__init__.py`, `src/hscaffold/model/module/adoption/screen/inventory/exception/screen_inventory_exceptions.py`, `src/hscaffold/model/module/adoption/screen/inventory/inventory.py`, `src/hscaffold/model/module/adoption/screen/miss/__init__.py`, `src/hscaffold/model/module/adoption/screen/miss/exception/__init__.py`, `src/hscaffold/model/module/adoption/screen/miss/exception/screen_miss_exceptions.py`, `src/hscaffold/model/module/adoption/screen/miss/miss.py`, `src/hscaffold/model/module/adoption/step/enums.py`, `src/hscaffold/module/adoption/README.md`, `src/hscaffold/module/adoption/screen/__init__.py`, `src/hscaffold/module/adoption/screen/account/__init__.py`, `src/hscaffold/module/adoption/screen/account/account.py`, `src/hscaffold/module/adoption/screen/application/__init__.py`, `src/hscaffold/module/adoption/screen/application/application.py`, `src/hscaffold/module/adoption/screen/application/factory/__init__.py`, `src/hscaffold/module/adoption/screen/application/factory/factory.py`, `src/hscaffold/module/adoption/screen/coverage/__init__.py`, `src/hscaffold/module/adoption/screen/coverage/coverage.py`, `src/hscaffold/module/adoption/screen/drive/__init__.py`, `src/hscaffold/module/adoption/screen/drive/drive.py`, `src/hscaffold/module/adoption/screen/exception/__init__.py`, `src/hscaffold/module/adoption/screen/exception/screen_errors.py`, `src/hscaffold/module/adoption/screen/inventory/__init__.py`, `src/hscaffold/module/adoption/screen/inventory/inventory.py`, `src/hscaffold/module/adoption/screen/link/__init__.py`, `src/hscaffold/module/adoption/screen/link/anchor/__init__.py`, `src/hscaffold/module/adoption/screen/link/anchor/anchor.py`, `src/hscaffold/module/adoption/screen/link/link.py`, `src/hscaffold/module/adoption/screen/route/__init__.py`, `src/hscaffold/module/adoption/screen/route/route.py`, `src/hscaffold/module/adoption/screen/step/__init__.py`, `src/hscaffold/module/adoption/screen/step/step.py`, `src/hscaffold/module/adoption/screen/view/__init__.py`, `src/hscaffold/module/adoption/screen/view/view.py`, `tests/extension/pack/python/code/item/test_scanner.py`, `tests/extension/pack/python/route/test_pack.py`, `tests/extension/pack/python/route/test_route.py`, `tests/extension/pack/python/test_other_operations.py`, `tests/extension/pack/typescript/route/test_pack.py`, `tests/extension/pack/typescript/route/test_route.py`, `tests/model/core/config/harness/config/test_config.py`, `tests/model/core/config/interface/adopt/account/test_config.py`, `tests/model/core/config/interface/adopt/account/test_enums.py`, `tests/model/core/config/interface/adopt/test_config.py`, `tests/model/core/config/interface/gui/test_adopt.py`, `tests/model/core/config/interface/gui/test_config.py`, `tests/model/module/adoption/screen/found/test_found.py`, `tests/model/module/adoption/screen/inventory/test_inventory.py`, `tests/model/module/adoption/screen/miss/test_miss.py`, `tests/model/module/adoption/screen/test_enums.py`, `tests/model/module/adoption/step/test_enums.py`, `tests/module/adoption/screen/account/test_account.py`, `tests/module/adoption/screen/application/factory/test_factory.py`, `tests/module/adoption/screen/application/helpers.py`, `tests/module/adoption/screen/application/test_application.py`, `tests/module/adoption/screen/coverage/test_coverage.py`, `tests/module/adoption/screen/drive/test_drive.py`, `tests/module/adoption/screen/exception/test_screen_errors.py`, `tests/module/adoption/screen/inventory/test_inventory.py`, `tests/module/adoption/screen/link/stand_in_site.py`, `tests/module/adoption/screen/link/test_link.py`, `tests/module/adoption/screen/route/stand_in_pack.py`, `tests/module/adoption/screen/route/test_route.py`, `tests/module/adoption/screen/stand_in_capture.py`, `tests/module/adoption/screen/step/conftest.py`, `tests/module/adoption/screen/step/helpers.py`, `tests/module/adoption/screen/step/test_cleanup.py`, `tests/module/adoption/screen/step/test_failure.py`, `tests/module/adoption/screen/step/test_found.py`, `tests/module/adoption/screen/step/test_refusal.py`, `tests/module/adoption/screen/view/test_view.py`, `tests/module/spec/inventory/test_inventory.py`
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
| `src/hscaffold/model/module/spec/README.md` | T3.12 |
| `src/hscaffold/module/README.md` | free |
| `src/hscaffold/module/spec/README.md` | T3.12 |
| `uv.lock` | free |

The other 15 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/module/adoption/capture, tests/module/adoption/capture). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

- None: every such folder holds fewer than 4 Python files.

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T3.11

Commits on `origin/develop`: `e08c5fb42` T3.11: Screenshots of the mock-ups per device and theme.

- `hscaffold.command.spec.gui.screenshots`: class `SpecScreenshotsCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `SCREEN_HELP: ClassVar[str]`
  - `DEVICE_HELP: ClassVar[str]`
  - `THEME_HELP: ClassVar[str]`
  - `FORCE_HELP: ClassVar[str]`
  - `FORMAT_HELP: ClassVar[str]`
  - `FOLDER_HELP: ClassVar[str]`
  - `def __init__(self, version: Optional[PackageVersion]=None, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def register(self, app: typer.Typer) -> None`
  - `def screenshots(self, ctx: typer.Context, screen: Annotated[Optional[str], typer.Option('--screen', help=SpecScreenshotsCommand.SCREEN_HELP)]=None, device: Annotated[Optional[str], typer.Option('--device', help=SpecScreenshotsCommand.DEVICE_HELP)]=None, theme: Annotated[Optional[str], typer.Option('--theme', help=SpecScreenshotsCommand.THEME_HELP)]=None, force: Annotated[bool, typer.Option('--force', help=SpecScreenshotsCommand.FORCE_HELP)]=False, report_format: Annotated[ScreenshotReportFormat, typer.Option('--format', help=SpecScreenshotsCommand.FORMAT_HELP)]=ScreenshotReportFormat.TEXT, folder: Annotated[Optional[str], typer.Option('--folder', help=SpecScreenshotsCommand.FOLDER_HELP)]=None) -> None`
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
- `hscaffold.model.core.config.interface.capture.config`: class `CaptureConfig(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `CLOCK_PATTERN: ClassVar[str]`
  - `LOCALE_PATTERN: ClassVar[str]`
  - `TIMEZONE_PATTERN: ClassVar[str]`
  - `TIMEOUT_S_MIN: ClassVar[int]`
  - `clock: str`
  - `locale: str`
  - `timezone: str`
  - `timeout_s: int`
- `hscaffold.model.core.config.interface.capture.exception`: re-exports `SECaptureConfigInvalidClock`, `SECaptureConfigInvalidLocale`, `SECaptureConfigInvalidTimeoutS`, `SECaptureConfigInvalidTimezone`, `SEInvalidCaptureConfigException`
- `hscaffold.model.core.config.interface.capture.exception.capture_config_exceptions`: class `SEInvalidCaptureConfigException(SEInvalidHarnessConfigException)`; class `SECaptureConfigInvalidClock(SEInvalidCaptureConfigException)`; class `SECaptureConfigInvalidLocale(SEInvalidCaptureConfigException)`; class `SECaptureConfigInvalidTimeoutS(SEInvalidCaptureConfigException)`; class `SECaptureConfigInvalidTimezone(SEInvalidCaptureConfigException)`
- `hscaffold.model.core.config.interface.config`: class `InterfaceConfig(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `NAME_PATTERN: ClassVar[str]`
  - `OWNER_PATTERN: ClassVar[str]`
  - `UNSAFE_PATH: ClassVar[re.Pattern[str]]`
  - `name: str`
  - `kind: InterfaceKind`
  - `devices: List[DeviceConfig]`
  - `themes: List[str]`
  - `design_tokens: Optional[str]`
  - `screens_owner: Optional[str]`
  - `engine: Optional[InterfaceEngine]`
- `hscaffold.model.core.config.interface.enums`: class `InterfaceEngine(StrEnum)`; class `InterfaceKind(StrEnum)`
- `hscaffold.model.core.config.interface.exception`: re-exports `SEInterfaceConfigInvalidDesignTokens`, `SEInterfaceConfigInvalidDevices`, `SEInterfaceConfigInvalidEngine`, `SEInterfaceConfigInvalidKind`, `SEInterfaceConfigInvalidName`, `SEInterfaceConfigInvalidScreensOwner`, `SEInterfaceConfigInvalidThemes`, `SEInvalidInterfaceConfigException`
- `hscaffold.model.core.config.interface.exception.interface_config_exceptions`: class `SEInvalidInterfaceConfigException(SEInvalidHarnessConfigException)`; class `SEInterfaceConfigInvalidDesignTokens(SEInvalidInterfaceConfigException)`; class `SEInterfaceConfigInvalidDevices(SEInvalidInterfaceConfigException)`; class `SEInterfaceConfigInvalidEngine(SEInvalidInterfaceConfigException)`; class `SEInterfaceConfigInvalidKind(SEInvalidInterfaceConfigException)`; class `SEInterfaceConfigInvalidName(SEInvalidInterfaceConfigException)`; class `SEInterfaceConfigInvalidScreensOwner(SEInvalidInterfaceConfigException)`; class `SEInterfaceConfigInvalidThemes(SEInvalidInterfaceConfigException)`
- `hscaffold.model.core.config.interface.gui.config`: class `GuiConfig(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `STATE_PATTERN: ClassVar[str]`
  - `LANGUAGE_PATTERN: ClassVar[str]`
  - `DEFAULT_STATES: ClassVar[List[str]]`
  - `interfaces: List[InterfaceConfig]`
  - `states: List[str]`
  - `default_language: str`
  - `capture: Optional[CaptureConfig]`
  - `mockups: Optional[MockupConfig]`
  - `screenshots: Optional[ScreenshotConfig]`
  - `@property def is_declared(self) -> bool`
- `hscaffold.model.module.spec.capture.capability.capability`: class `CaptureCapabilities(BaseModel)`
  - `VERSION_MAJOR_MIN: ClassVar[int]`
  - `VERSION_MINOR_MIN: ClassVar[int]`
  - `version_major: int`
  - `version_minor: int`
  - `kinds: List[InterfaceKind]`
  - `engines: List[InterfaceEngine]`
  - `origins: List[CaptureOrigin]`
  - `features: List[CaptureFeature]`
  - `def fits(self, kind: InterfaceKind, engine: InterfaceEngine, origin: CaptureOrigin) -> bool`
- `hscaffold.model.module.spec.capture.capability.exception`: re-exports `SECaptureCapabilitiesInvalidEngines`, `SECaptureCapabilitiesInvalidFeatures`, `SECaptureCapabilitiesInvalidKinds`, `SECaptureCapabilitiesInvalidOrigins`, `SECaptureCapabilitiesInvalidVersionMajor`, `SECaptureCapabilitiesInvalidVersionMinor`, `SEInvalidCaptureCapabilitiesException`
- `hscaffold.model.module.spec.capture.capability.exception.capture_capabilities_exceptions`: class `SEInvalidCaptureCapabilitiesException(SEInvalidModelException)`; class `SECaptureCapabilitiesInvalidEngines(SEInvalidCaptureCapabilitiesException)`; class `SECaptureCapabilitiesInvalidFeatures(SEInvalidCaptureCapabilitiesException)`; class `SECaptureCapabilitiesInvalidKinds(SEInvalidCaptureCapabilitiesException)`; class `SECaptureCapabilitiesInvalidOrigins(SEInvalidCaptureCapabilitiesException)`; class `SECaptureCapabilitiesInvalidVersionMajor(SEInvalidCaptureCapabilitiesException)`; class `SECaptureCapabilitiesInvalidVersionMinor(SEInvalidCaptureCapabilitiesException)`
- `hscaffold.model.module.spec.capture.enums`: class `CaptureFeature(StrEnum)`; class `CaptureOrigin(StrEnum)`
- `hscaffold.model.module.spec.capture.request.exception`: re-exports `SECaptureRequestInvalidClock`, `SECaptureRequestInvalidDevice`, `SECaptureRequestInvalidEngine`, `SECaptureRequestInvalidInterface`, `SECaptureRequestInvalidKind`, `SECaptureRequestInvalidLocale`, `SECaptureRequestInvalidOrigin`, `SECaptureRequestInvalidOutput`, `SECaptureRequestInvalidScreen`, `SECaptureRequestInvalidState`, `SECaptureRequestInvalidTarget`, `SECaptureRequestInvalidTheme`, `SECaptureRequestInvalidTimeoutS`, `SECaptureRequestInvalidTimezone`, `SEInvalidCaptureRequestException`
- `hscaffold.model.module.spec.capture.request.exception.capture_request_exceptions`: class `SEInvalidCaptureRequestException(SEInvalidModelException)`; class `SECaptureRequestInvalidClock(SEInvalidCaptureRequestException)`; class `SECaptureRequestInvalidDevice(SEInvalidCaptureRequestException)`; class `SECaptureRequestInvalidEngine(SEInvalidCaptureRequestException)`; class `SECaptureRequestInvalidInterface(SEInvalidCaptureRequestException)`; class `SECaptureRequestInvalidKind(SEInvalidCaptureRequestException)`; class `SECaptureRequestInvalidLocale(SEInvalidCaptureRequestException)`; class `SECaptureRequestInvalidOrigin(SEInvalidCaptureRequestException)`; class `SECaptureRequestInvalidOutput(SEInvalidCaptureRequestException)`; class `SECaptureRequestInvalidScreen(SEInvalidCaptureRequestException)`; class `SECaptureRequestInvalidState(SEInvalidCaptureRequestException)`; class `SECaptureRequestInvalidTarget(SEInvalidCaptureRequestException)`; class `SECaptureRequestInvalidTheme(SEInvalidCaptureRequestException)`; class `SECaptureRequestInvalidTimeoutS(SEInvalidCaptureRequestException)`; class `SECaptureRequestInvalidTimezone(SEInvalidCaptureRequestException)`
- `hscaffold.model.module.spec.capture.request.request`: class `CaptureRequest(BaseModel)`
  - `TIMEOUT_S_MIN: ClassVar[int]`
  - `interface: str`
  - `kind: InterfaceKind`
  - `engine: InterfaceEngine`
  - `origin: CaptureOrigin`
  - `target: str`
  - `screen: str`
  - `state: str`
  - `device: DeviceConfig`
  - `theme: str`
  - `locale: str`
  - `timezone: str`
  - `clock: str`
  - `output: str`
  - `timeout_s: int`
- `hscaffold.model.module.spec.capture.result.exception`: re-exports `SECaptureResultInvalidBlockedRequests`, `SECaptureResultInvalidBrowser`, `SECaptureResultInvalidDigest`, `SECaptureResultInvalidDurationMs`, `SECaptureResultInvalidHeightPx`, `SECaptureResultInvalidOutput`, `SECaptureResultInvalidSystem`, `SECaptureResultInvalidWarnings`, `SECaptureResultInvalidWidthPx`, `SEInvalidCaptureResultException`
- `hscaffold.model.module.spec.capture.result.exception.capture_result_exceptions`: class `SEInvalidCaptureResultException(SEInvalidModelException)`; class `SECaptureResultInvalidBlockedRequests(SEInvalidCaptureResultException)`; class `SECaptureResultInvalidBrowser(SEInvalidCaptureResultException)`; class `SECaptureResultInvalidDigest(SEInvalidCaptureResultException)`; class `SECaptureResultInvalidDurationMs(SEInvalidCaptureResultException)`; class `SECaptureResultInvalidHeightPx(SEInvalidCaptureResultException)`; class `SECaptureResultInvalidOutput(SEInvalidCaptureResultException)`; class `SECaptureResultInvalidSystem(SEInvalidCaptureResultException)`; class `SECaptureResultInvalidWarnings(SEInvalidCaptureResultException)`; class `SECaptureResultInvalidWidthPx(SEInvalidCaptureResultException)`
- `hscaffold.model.module.spec.capture.result.result`: class `CaptureResult(BaseModel)`
  - `WIDTH_PX_MIN: ClassVar[int]`
  - `HEIGHT_PX_MIN: ClassVar[int]`
  - `DURATION_MS_MIN: ClassVar[int]`
  - `DIGEST_PATTERN: ClassVar[str]`
  - `output: str`
  - `width_px: int`
  - `height_px: int`
  - `digest: str`
  - `browser: str`
  - `system: str`
  - `duration_ms: int`
  - `blocked_requests: List[str]`
  - `warnings: List[str]`
- `hscaffold.model.module.spec.screenshot.enums`: class `ScreenshotOutcome(StrEnum)`; class `ScreenshotReportFormat(StrEnum)`
- `hscaffold.model.module.spec.screenshot.exception`: re-exports `SEInvalidScreenshotException`, `SEScreenshotInvalidDevice`, `SEScreenshotInvalidInterface`, `SEScreenshotInvalidMockup`, `SEScreenshotInvalidOrigin`, `SEScreenshotInvalidPath`, `SEScreenshotInvalidPersona`, `SEScreenshotInvalidScreen`, `SEScreenshotInvalidSources`, `SEScreenshotInvalidState`, `SEScreenshotInvalidTheme`
- `hscaffold.model.module.spec.screenshot.exception.screenshot_exceptions`: class `SEInvalidScreenshotException(SEInvalidModelException)`; class `SEScreenshotInvalidDevice(SEInvalidScreenshotException)`; class `SEScreenshotInvalidInterface(SEInvalidScreenshotException)`; class `SEScreenshotInvalidMockup(SEInvalidScreenshotException)`; class `SEScreenshotInvalidOrigin(SEInvalidScreenshotException)`; class `SEScreenshotInvalidPath(SEInvalidScreenshotException)`; class `SEScreenshotInvalidPersona(SEInvalidScreenshotException)`; class `SEScreenshotInvalidScreen(SEInvalidScreenshotException)`; class `SEScreenshotInvalidSources(SEInvalidScreenshotException)`; class `SEScreenshotInvalidState(SEInvalidScreenshotException)`; class `SEScreenshotInvalidTheme(SEInvalidScreenshotException)`
- `hscaffold.model.module.spec.screenshot.manifest.entry.entry`: class `ScreenshotEntry(BaseModel)`
  - `SOURCES_PATTERN: ClassVar[str]`
  - `DIGEST_PATTERN: ClassVar[str]`
  - `WIDTH_PX_MIN: ClassVar[int]`
  - `HEIGHT_PX_MIN: ClassVar[int]`
  - `path: str`
  - `screen: str`
  - `state: str`
  - `persona: Optional[str]`
  - `device: str`
  - `theme: str`
  - `sources: str`
  - `width_px: int`
  - `height_px: int`
  - `digest: str`
  - `browser: str`
  - `system: str`
- `hscaffold.model.module.spec.screenshot.manifest.entry.exception`: re-exports `SEInvalidScreenshotEntryException`, `SEScreenshotEntryInvalidBrowser`, `SEScreenshotEntryInvalidDevice`, `SEScreenshotEntryInvalidDigest`, `SEScreenshotEntryInvalidHeightPx`, `SEScreenshotEntryInvalidPath`, `SEScreenshotEntryInvalidPersona`, `SEScreenshotEntryInvalidScreen`, `SEScreenshotEntryInvalidSources`, `SEScreenshotEntryInvalidState`, `SEScreenshotEntryInvalidSystem`, `SEScreenshotEntryInvalidTheme`, `SEScreenshotEntryInvalidWidthPx`
- `hscaffold.model.module.spec.screenshot.manifest.entry.exception.screenshot_entry_exceptions`: class `SEInvalidScreenshotEntryException(SEInvalidModelException)`; class `SEScreenshotEntryInvalidBrowser(SEInvalidScreenshotEntryException)`; class `SEScreenshotEntryInvalidDevice(SEInvalidScreenshotEntryException)`; class `SEScreenshotEntryInvalidDigest(SEInvalidScreenshotEntryException)`; class `SEScreenshotEntryInvalidHeightPx(SEInvalidScreenshotEntryException)`; class `SEScreenshotEntryInvalidPath(SEInvalidScreenshotEntryException)`; class `SEScreenshotEntryInvalidPersona(SEInvalidScreenshotEntryException)`; class `SEScreenshotEntryInvalidScreen(SEInvalidScreenshotEntryException)`; class `SEScreenshotEntryInvalidSources(SEInvalidScreenshotEntryException)`; class `SEScreenshotEntryInvalidState(SEInvalidScreenshotEntryException)`; class `SEScreenshotEntryInvalidSystem(SEInvalidScreenshotEntryException)`; class `SEScreenshotEntryInvalidTheme(SEInvalidScreenshotEntryException)`; class `SEScreenshotEntryInvalidWidthPx(SEInvalidScreenshotEntryException)`
- `hscaffold.model.module.spec.screenshot.manifest.exception`: re-exports `SEInvalidScreenshotManifestException`, `SEScreenshotManifestInvalidEntries`, `SEScreenshotManifestInvalidVersion`
- `hscaffold.model.module.spec.screenshot.manifest.exception.screenshot_manifest_exceptions`: class `SEInvalidScreenshotManifestException(SEInvalidModelException)`; class `SEScreenshotManifestInvalidEntries(SEInvalidScreenshotManifestException)`; class `SEScreenshotManifestInvalidVersion(SEInvalidScreenshotManifestException)`
- `hscaffold.model.module.spec.screenshot.manifest.manifest`: class `ScreenshotManifest(BaseModel)`
  - `VERSION_MIN: ClassVar[int]`
  - `version: int`
  - `entries: List[ScreenshotEntry]`
  - `def entry(self, path: str) -> Optional[ScreenshotEntry]`
  - `def with_entries(self, entries: Sequence[ScreenshotEntry]) -> ScreenshotManifest`
- `hscaffold.model.module.spec.screenshot.result.exception`: re-exports `SEInvalidScreenshotResultException`, `SEScreenshotResultInvalidDevice`, `SEScreenshotResultInvalidMessage`, `SEScreenshotResultInvalidOutcome`, `SEScreenshotResultInvalidPath`, `SEScreenshotResultInvalidPersona`, `SEScreenshotResultInvalidScreen`, `SEScreenshotResultInvalidState`, `SEScreenshotResultInvalidTheme`
- `hscaffold.model.module.spec.screenshot.result.exception.screenshot_result_exceptions`: class `SEInvalidScreenshotResultException(SEInvalidModelException)`; class `SEScreenshotResultInvalidDevice(SEInvalidScreenshotResultException)`; class `SEScreenshotResultInvalidMessage(SEInvalidScreenshotResultException)`; class `SEScreenshotResultInvalidOutcome(SEInvalidScreenshotResultException)`; class `SEScreenshotResultInvalidPath(SEInvalidScreenshotResultException)`; class `SEScreenshotResultInvalidPersona(SEInvalidScreenshotResultException)`; class `SEScreenshotResultInvalidScreen(SEInvalidScreenshotResultException)`; class `SEScreenshotResultInvalidState(SEInvalidScreenshotResultException)`; class `SEScreenshotResultInvalidTheme(SEInvalidScreenshotResultException)`
- `hscaffold.model.module.spec.screenshot.result.result`: class `ScreenshotResult(BaseModel)`
  - `path: str`
  - `screen: str`
  - `state: str`
- … 87 more line(s) left out: read the files above.

### T3.12

Commits on `feature/tickets`: `c724cc193` T3.12: Mock-up and screenshot checks.

- `hscaffold.command.spec.gui.check`: class `SpecGuiCheckCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `SCREEN_HELP: ClassVar[str]`
  - `CHANGED_HELP: ClassVar[str]`
  - `BASE_HELP: ClassVar[str]`
  - `FORMAT_HELP: ClassVar[str]`
  - `FOLDER_HELP: ClassVar[str]`
  - `def __init__(self, version: Optional[PackageVersion]=None, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def register(self, app: typer.Typer) -> None`
  - `def check(self, ctx: typer.Context, screen: Annotated[Optional[str], typer.Option('--screen', help=SpecGuiCheckCommand.SCREEN_HELP)]=None, changed: Annotated[bool, typer.Option('--changed', help=SpecGuiCheckCommand.CHANGED_HELP)]=False, base: Annotated[Optional[str], typer.Option('--base', help=SpecGuiCheckCommand.BASE_HELP)]=None, report_format: Annotated[FreshnessReportFormat, typer.Option('--format', help=SpecGuiCheckCommand.FORMAT_HELP)]=FreshnessReportFormat.TEXT, folder: Annotated[Optional[str], typer.Option('--folder', help=SpecGuiCheckCommand.FOLDER_HELP)]=None) -> None`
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
- `hscaffold.model.module.spec.freshness.enums`: class `FreshnessCheck(StrEnum)`; class `FreshnessProblem(StrEnum)`; class `FreshnessReportFormat(StrEnum)`; class `FreshnessStatus(StrEnum)`
- `hscaffold.model.module.spec.freshness.finding.exception`: re-exports `SEFreshnessFindingInvalidCheck`, `SEFreshnessFindingInvalidDevice`, `SEFreshnessFindingInvalidHint`, `SEFreshnessFindingInvalidMessage`, `SEFreshnessFindingInvalidPath`, `SEFreshnessFindingInvalidPersona`, `SEFreshnessFindingInvalidProblem`, `SEFreshnessFindingInvalidScreen`, `SEFreshnessFindingInvalidState`, `SEFreshnessFindingInvalidStatus`, `SEFreshnessFindingInvalidTheme`, `SEInvalidFreshnessFindingException`
- `hscaffold.model.module.spec.freshness.finding.exception.freshness_finding_exceptions`: class `SEInvalidFreshnessFindingException(SEInvalidModelException)`; class `SEFreshnessFindingInvalidCheck(SEInvalidFreshnessFindingException)`; class `SEFreshnessFindingInvalidDevice(SEInvalidFreshnessFindingException)`; class `SEFreshnessFindingInvalidHint(SEInvalidFreshnessFindingException)`; class `SEFreshnessFindingInvalidMessage(SEInvalidFreshnessFindingException)`; class `SEFreshnessFindingInvalidPath(SEInvalidFreshnessFindingException)`; class `SEFreshnessFindingInvalidPersona(SEInvalidFreshnessFindingException)`; class `SEFreshnessFindingInvalidProblem(SEInvalidFreshnessFindingException)`; class `SEFreshnessFindingInvalidScreen(SEInvalidFreshnessFindingException)`; class `SEFreshnessFindingInvalidState(SEInvalidFreshnessFindingException)`; class `SEFreshnessFindingInvalidStatus(SEInvalidFreshnessFindingException)`; class `SEFreshnessFindingInvalidTheme(SEInvalidFreshnessFindingException)`
- `hscaffold.model.module.spec.freshness.finding.finding`: class `FreshnessFinding(BaseModel)`
  - `SCREEN_PATTERN: ClassVar[str]`
  - `WORD_PATTERN: ClassVar[str]`
  - `PERSONA_PATTERN: ClassVar[str]`
  - `DRIVE_PATTERN: ClassVar[str]`
  - `status: FreshnessStatus`
  - `check: FreshnessCheck`
  - `problem: FreshnessProblem`
  - `message: str`
  - `screen: Optional[str]`
  - `state: Optional[str]`
  - `persona: Optional[str]`
  - `device: Optional[str]`
  - `theme: Optional[str]`
  - `path: Optional[str]`
  - `hint: Optional[str]`
- `hscaffold.module.spec.freshness.exception`: re-exports `SESpecFreshnessError`, `SESpecFreshnessOptionsInvalid`
- `hscaffold.module.spec.freshness.exception.spec_freshness_errors`: class `SESpecFreshnessError(SESpecError)`; class `SESpecFreshnessOptionsInvalid(SESpecFreshnessError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.module.spec.freshness.freshness`: class `SpecFreshness(SpecFlow)`
  - `COMMAND: ClassVar[str]`
  - `def __init__(self, roots: ScopeRoots, engine_version: str, folder: Optional[str]=None, screen: Optional[str]=None, changed: bool=False, base: Optional[str]=None, report_format: FreshnessReportFormat=FreshnessReportFormat.TEXT, git: Optional[GitProcess]=None, console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) -> None`
  - `def check(self) -> ExitCode`
- `hscaffold.module.spec.freshness.mockup.mockup`: class `MockupFreshness`
  - `HINT: ClassVar[str]`
  - `def __init__(self, root: Path, logger: Optional[Logger]=None) -> None`
  - `def judge(self, items: Sequence[Tuple[Mockup, ScreenState]], interfaces: Sequence[InterfaceConfig]) -> List[FreshnessFinding]`
- `hscaffold.module.spec.freshness.orphan.orphan`: class `OrphanFinder`
  - `def __init__(self, root: Path, logger: Optional[Logger]=None) -> None`
  - `def find(self, mockups: str, screenshots: str, expected: Sequence[str]) -> List[FreshnessFinding]`
- `hscaffold.module.spec.freshness.report.report`: class `FreshnessReport`
  - `OFF_MESSAGE: ClassVar[str]`
  - `CHECK_RANKS: ClassVar[Dict[FreshnessCheck, int]]`
  - `def __init__(self, console: TerminalConsole, logger: Optional[Logger]=None) -> None`
  - `def ordered(self, findings: Sequence[FreshnessFinding]) -> List[FreshnessFinding]`
  - `def line(self, finding: FreshnessFinding) -> str`
  - `def write_off(self, report_format: FreshnessReportFormat) -> None`
  - `def write_findings(self, findings: Sequence[FreshnessFinding], report_format: FreshnessReportFormat, screens: int, states: int) -> None`
- `hscaffold.module.spec.freshness.scope.scope`: class `FreshnessScope`
  - `def __init__(self, root: Path, screen: Optional[str]=None, changed: bool=False, base: Optional[str]=None, git: Optional[GitProcess]=None, logger: Optional[Logger]=None) -> None`
  - `def validate(self) -> None`
  - `def is_partial(self) -> bool`
  - `def pages(self, states: Sequence[ScreenState], items: Sequence[Tuple[Mockup, ScreenState]], shots: Sequence[Screenshot], interfaces: Sequence[InterfaceConfig], problems: Sequence[str], changed: Optional[Sequence[str]]) -> Optional[Set[str]]`
  - `async def changed_files(self) -> Optional[List[str]]`
- `hscaffold.module.spec.freshness.screenshot.screenshot`: class `ScreenshotFreshness`
  - `PNG_SIGNATURE: ClassVar[bytes]`
  - `NATIVE_MESSAGE: ClassVar[str]`
  - `HINT: ClassVar[str]`
  - `MANIFEST_HINT: ClassVar[str]`
  - `def __init__(self, root: Path, logger: Optional[Logger]=None) -> None`
  - `def is_native(self, interface: InterfaceConfig) -> bool`
  - `def size(self, path: Path) -> Optional[Tuple[int, int]]`
  - `def missing(self, mockup: Mockup, interface: InterfaceConfig) -> List[FreshnessFinding]`
  - `def judge(self, targets: Sequence[Tuple[Screenshot, InterfaceConfig, DeviceConfig]], manifest: Path, stale: Sequence[str]) -> List[FreshnessFinding]`

### T7.08

- Not committed on `origin/develop` or `feature/tickets` yet: its interface is not known.
