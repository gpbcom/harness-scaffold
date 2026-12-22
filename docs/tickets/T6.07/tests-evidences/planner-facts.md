# 🧭 Planner facts: T6.07

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `183168a89` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T3.11** (open): `src/hscaffold/command/README.md`, `src/hscaffold/command/spec/mockups.py`, `src/hscaffold/command/spec/screenshots.py`, `src/hscaffold/model/core/config/README.md`, `src/hscaffold/model/core/config/interface/capture/__init__.py`, `src/hscaffold/model/core/config/interface/capture/config.py`, `src/hscaffold/model/core/config/interface/capture/exception/__init__.py`, `src/hscaffold/model/core/config/interface/capture/exception/capture_config_exceptions.py`, `src/hscaffold/model/core/config/interface/config.py`, `src/hscaffold/model/core/config/interface/enums.py`, `src/hscaffold/model/core/config/interface/exception/__init__.py`, `src/hscaffold/model/core/config/interface/exception/interface_config_exceptions.py`, `src/hscaffold/model/core/config/interface/gui/config.py`, `src/hscaffold/model/module/spec/README.md`, `src/hscaffold/model/module/spec/capture/__init__.py`, `src/hscaffold/model/module/spec/capture/capability/__init__.py`, `src/hscaffold/model/module/spec/capture/capability/capability.py`, `src/hscaffold/model/module/spec/capture/capability/exception/__init__.py`, `src/hscaffold/model/module/spec/capture/capability/exception/capture_capabilities_exceptions.py`, `src/hscaffold/model/module/spec/capture/enums.py`, `src/hscaffold/model/module/spec/capture/request/__init__.py`, `src/hscaffold/model/module/spec/capture/request/exception/__init__.py`, `src/hscaffold/model/module/spec/capture/request/exception/capture_request_exceptions.py`, `src/hscaffold/model/module/spec/capture/request/request.py`, `src/hscaffold/model/module/spec/capture/result/__init__.py`, `src/hscaffold/model/module/spec/capture/result/exception/__init__.py`, `src/hscaffold/model/module/spec/capture/result/exception/capture_result_exceptions.py`, `src/hscaffold/model/module/spec/capture/result/result.py`, `src/hscaffold/model/module/spec/screenshot/__init__.py`, `src/hscaffold/model/module/spec/screenshot/enums.py`, `src/hscaffold/model/module/spec/screenshot/exception/__init__.py`, `src/hscaffold/model/module/spec/screenshot/exception/screenshot_exceptions.py`, `src/hscaffold/model/module/spec/screenshot/manifest/__init__.py`, `src/hscaffold/model/module/spec/screenshot/manifest/entry/__init__.py`, `src/hscaffold/model/module/spec/screenshot/manifest/entry/entry.py`, `src/hscaffold/model/module/spec/screenshot/manifest/entry/exception/__init__.py`, `src/hscaffold/model/module/spec/screenshot/manifest/entry/exception/screenshot_entry_exceptions.py`, `src/hscaffold/model/module/spec/screenshot/manifest/exception/__init__.py`, `src/hscaffold/model/module/spec/screenshot/manifest/exception/screenshot_manifest_exceptions.py`, `src/hscaffold/model/module/spec/screenshot/manifest/manifest.py`, `src/hscaffold/model/module/spec/screenshot/result/__init__.py`, `src/hscaffold/model/module/spec/screenshot/result/exception/__init__.py`, `src/hscaffold/model/module/spec/screenshot/result/exception/screenshot_result_exceptions.py`, `src/hscaffold/model/module/spec/screenshot/result/result.py`, `src/hscaffold/model/module/spec/screenshot/screenshot.py`, `src/hscaffold/module/spec/README.md`, `src/hscaffold/module/spec/capture/__init__.py`, `src/hscaffold/module/spec/capture/browser/__init__.py`, `src/hscaffold/module/spec/capture/browser/browser.py`, `src/hscaffold/module/spec/capture/browser/factory/__init__.py`, `src/hscaffold/module/spec/capture/browser/factory/factory.py`, `src/hscaffold/module/spec/capture/capture.py`, `src/hscaffold/module/spec/capture/exception/__init__.py`, `src/hscaffold/module/spec/capture/exception/capture_errors.py`, `src/hscaffold/module/spec/screenshot/__init__.py`, `src/hscaffold/module/spec/screenshot/exception/__init__.py`, `src/hscaffold/module/spec/screenshot/exception/spec_screenshot_errors.py`, `src/hscaffold/module/spec/screenshot/file/__init__.py`, `src/hscaffold/module/spec/screenshot/file/file.py`, `src/hscaffold/module/spec/screenshot/manifest/__init__.py`, `src/hscaffold/module/spec/screenshot/manifest/manifest.py`, `src/hscaffold/module/spec/screenshot/report/__init__.py`, `src/hscaffold/module/spec/screenshot/report/report.py`, `src/hscaffold/module/spec/screenshot/screenshot.py`, `src/hscaffold/module/spec/screenshot/source/__init__.py`, `src/hscaffold/module/spec/screenshot/source/source.py`, `tests/command/spec/screenshot/test_command.py`, `tests/model/core/config/interface/capture/test_config.py`, `tests/model/core/config/interface/gui/test_config.py`, `tests/model/core/config/interface/test_config.py`, `tests/model/core/config/interface/test_enums.py`, `tests/model/module/spec/capture/capability/test_capability.py`, `tests/model/module/spec/capture/request/test_request.py`, `tests/model/module/spec/capture/result/test_result.py`, `tests/model/module/spec/capture/test_enums.py`, `tests/model/module/spec/screenshot/manifest/entry/test_entry.py`, `tests/model/module/spec/screenshot/manifest/test_manifest.py`, `tests/model/module/spec/screenshot/result/test_result.py`, `tests/model/module/spec/screenshot/test_enums.py`, `tests/model/module/spec/screenshot/test_screenshot.py`, `tests/module/spec/capture/browser/conftest.py`, `tests/module/spec/capture/browser/factory/test_factory.py`, `tests/module/spec/capture/browser/test_browser.py`, `tests/module/spec/capture/exception/test_capture_errors.py`, `tests/module/spec/capture/stand_in_capture.py`, `tests/module/spec/capture/test_capture.py`, `tests/module/spec/screenshot/conftest.py`, `tests/module/spec/screenshot/exception/test_spec_screenshot_errors.py`, `tests/module/spec/screenshot/file/test_file.py`, `tests/module/spec/screenshot/helpers.py`, `tests/module/spec/screenshot/manifest/test_manifest.py`, `tests/module/spec/screenshot/report/test_report.py`, `tests/module/spec/screenshot/source/test_source.py`, `tests/module/spec/screenshot/test_screenshot.py`
- **T5.09** (open): `src/hscaffold/conf/README.md`, `src/hscaffold/conf/templates/ticket/review/confirm.md`, `src/hscaffold/conf/templates/ticket/review/full.md`, `src/hscaffold/conf/templates/ticket/review/note.md`, `src/hscaffold/model/module/adoption/review/decision/decision.py`, `src/hscaffold/model/module/ticket/README.md`, `src/hscaffold/model/module/ticket/review/__init__.py`, `src/hscaffold/model/module/ticket/review/answer/__init__.py`, `src/hscaffold/model/module/ticket/review/answer/answer.py`, `src/hscaffold/model/module/ticket/review/answer/exception/__init__.py`, `src/hscaffold/model/module/ticket/review/answer/exception/review_answer_exceptions.py`, `src/hscaffold/model/module/ticket/review/enums.py`, `src/hscaffold/model/module/ticket/review/finding/__init__.py`, `src/hscaffold/model/module/ticket/review/finding/exception/__init__.py`, `src/hscaffold/model/module/ticket/review/finding/exception/review_finding_exceptions.py`, `src/hscaffold/model/module/ticket/review/finding/finding.py`, `src/hscaffold/model/module/ticket/review/record/__init__.py`, `src/hscaffold/model/module/ticket/review/record/exception/__init__.py`, `src/hscaffold/model/module/ticket/review/record/exception/review_record_exceptions.py`, `src/hscaffold/model/module/ticket/review/record/record.py`, `src/hscaffold/module/ticket/README.md`, `src/hscaffold/module/ticket/plan/document/document.py`, `src/hscaffold/module/ticket/progress/progress.py`, `src/hscaffold/module/ticket/push/__init__.py`, `src/hscaffold/module/ticket/push/approval/__init__.py`, `src/hscaffold/module/ticket/push/approval/exception/__init__.py`, `src/hscaffold/module/ticket/push/approval/exception/ticket_push_errors.py`, `src/hscaffold/module/ticket/push/approval/gate.py`, `src/hscaffold/module/ticket/review/__init__.py`, `src/hscaffold/module/ticket/review/agent/__init__.py`, `src/hscaffold/module/ticket/review/agent/agent.py`, `src/hscaffold/module/ticket/review/diff/__init__.py`, `src/hscaffold/module/ticket/review/diff/diff.py`, `src/hscaffold/module/ticket/review/exception/__init__.py`, `src/hscaffold/module/ticket/review/exception/ticket_review_errors.py`, `src/hscaffold/module/ticket/review/fix/__init__.py`, `src/hscaffold/module/ticket/review/fix/fix.py`, `src/hscaffold/module/ticket/review/note/__init__.py`, `src/hscaffold/module/ticket/review/note/note.py`, `src/hscaffold/module/ticket/review/record/__init__.py`, `src/hscaffold/module/ticket/review/record/record.py`, `src/hscaffold/module/ticket/review/review.py`, `src/hscaffold/module/ticket/run/run.py`, `tests/model/module/ticket/review/answer/test_answer.py`, `tests/model/module/ticket/review/finding/test_finding.py`, `tests/model/module/ticket/review/record/test_record.py`, `tests/model/module/ticket/review/test_enums.py`, `tests/module/ticket/plan/document/test_approve.py`, `tests/module/ticket/progress/test_follow_up.py`, `tests/module/ticket/push/approval/exception/test_ticket_push_errors.py`, `tests/module/ticket/push/approval/gate/helpers.py`, `tests/module/ticket/push/approval/gate/test_await.py`, `tests/module/ticket/push/approval/gate/test_check.py`, `tests/module/ticket/review/agent/stand_in_reviewer.py`, `tests/module/ticket/review/agent/test_agent.py`, `tests/module/ticket/review/diff/test_diff.py`, `tests/module/ticket/review/exception/test_ticket_review_errors.py`, `tests/module/ticket/review/fix/test_fix.py`, `tests/module/ticket/review/note/test_note.py`, `tests/module/ticket/review/record/test_record.py`, `tests/module/ticket/review/review/helpers.py`, `tests/module/ticket/review/review/stand_in_agent.py`, `tests/module/ticket/review/review/test_confirm.py`, `tests/module/ticket/review/review/test_round.py`, `tests/module/ticket/review/review/test_stop.py`, `tests/module/ticket/run/helpers.py`, `tests/module/ticket/run/run/test_push.py`, `tests/module/ticket/run/run/test_resume.py`, `tests/module/ticket/run/run/test_waves.py`, `tests/module/ticket/run/stand_in_worker.py`
- **T5.12** (open): `src/hscaffold/conf/README.md`, `src/hscaffold/conf/templates/rule/efficiency-report.md`, `src/hscaffold/model/module/rule/README.md`, `src/hscaffold/model/module/rule/efficiency/__init__.py`, `src/hscaffold/model/module/rule/efficiency/enums.py`, `src/hscaffold/model/module/rule/efficiency/finding/__init__.py`, `src/hscaffold/model/module/rule/efficiency/finding/exception/__init__.py`, `src/hscaffold/model/module/rule/efficiency/finding/exception/efficiency_finding_exceptions.py`, `src/hscaffold/model/module/rule/efficiency/finding/finding.py`, `src/hscaffold/model/module/rule/efficiency/phase/__init__.py`, `src/hscaffold/model/module/rule/efficiency/phase/exception/__init__.py`, `src/hscaffold/model/module/rule/efficiency/phase/exception/phase_facts_exceptions.py`, `src/hscaffold/model/module/rule/efficiency/phase/phase.py`, `src/hscaffold/model/module/rule/efficiency/ticket/__init__.py`, `src/hscaffold/model/module/rule/efficiency/ticket/exception/__init__.py`, `src/hscaffold/model/module/rule/efficiency/ticket/exception/ticket_facts_exceptions.py`, `src/hscaffold/model/module/rule/efficiency/ticket/ticket.py`, `src/hscaffold/model/module/ticket/README.md`, `src/hscaffold/model/module/ticket/timing/__init__.py`, `src/hscaffold/model/module/ticket/timing/call/__init__.py`, `src/hscaffold/model/module/ticket/timing/call/call.py`, `src/hscaffold/model/module/ticket/timing/call/exception/__init__.py`, `src/hscaffold/model/module/ticket/timing/call/exception/agent_call_exceptions.py`, `src/hscaffold/module/rule/README.md`, `src/hscaffold/module/rule/efficiency/__init__.py`, `src/hscaffold/module/rule/efficiency/check/__init__.py`, `src/hscaffold/module/rule/efficiency/check/check.py`, `src/hscaffold/module/rule/efficiency/collect/__init__.py`, `src/hscaffold/module/rule/efficiency/collect/collect.py`, `src/hscaffold/module/rule/efficiency/exception/__init__.py`, `src/hscaffold/module/rule/efficiency/exception/efficiency_errors.py`, `src/hscaffold/module/rule/efficiency/fact/__init__.py`, `src/hscaffold/module/rule/efficiency/fact/fact.py`, `src/hscaffold/module/rule/efficiency/report/__init__.py`, `src/hscaffold/module/rule/efficiency/report/report.py`, `src/hscaffold/module/rule/efficiency/writing/__init__.py`, `src/hscaffold/module/rule/efficiency/writing/writing.py`, `src/hscaffold/module/ticket/README.md`, `src/hscaffold/module/ticket/phase/__init__.py`, `src/hscaffold/module/ticket/phase/drawing/__init__.py`, `src/hscaffold/module/ticket/phase/drawing/drawing.py`, `src/hscaffold/module/ticket/phase/drawing/factory/__init__.py`, `src/hscaffold/module/ticket/phase/drawing/factory/factory.py`, `src/hscaffold/module/ticket/phase/end/__init__.py`, `src/hscaffold/module/ticket/phase/end/end.py`, `src/hscaffold/module/ticket/phase/exception/__init__.py`, `src/hscaffold/module/ticket/phase/exception/ticket_phase_errors.py`, `src/hscaffold/module/ticket/phase/graph/__init__.py`, `src/hscaffold/module/ticket/phase/graph/graph.py`, `src/hscaffold/module/ticket/run/integration/integration.py`, `src/hscaffold/module/ticket/run/worker/worker.py`, `src/hscaffold/module/ticket/timing/__init__.py`, `src/hscaffold/module/ticket/timing/exception/__init__.py`, `src/hscaffold/module/ticket/timing/exception/ticket_timing_errors.py`, `src/hscaffold/module/ticket/timing/timing.py`, `tests/model/module/rule/efficiency/finding/test_finding.py`, `tests/model/module/rule/efficiency/phase/test_phase.py`, `tests/model/module/rule/efficiency/test_enums.py`, `tests/model/module/rule/efficiency/ticket/test_ticket.py`, `tests/model/module/ticket/timing/call/test_call.py`, `tests/module/rule/efficiency/check/helpers.py`, `tests/module/rule/efficiency/check/test_check.py`, `tests/module/rule/efficiency/collect/helpers.py`, `tests/module/rule/efficiency/collect/test_collect.py`, `tests/module/rule/efficiency/exception/test_efficiency_errors.py`, `tests/module/rule/efficiency/fact/helpers.py`, `tests/module/rule/efficiency/fact/test_fact.py`, `tests/module/rule/efficiency/report/test_report.py`, `tests/module/rule/efficiency/writing/helpers.py`, `tests/module/rule/efficiency/writing/stand_in_analyst.py`, `tests/module/rule/efficiency/writing/test_writing.py`, `tests/module/ticket/phase/drawing/factory/test_factory.py`, `tests/module/ticket/phase/drawing/helpers.py`, `tests/module/ticket/phase/drawing/stand_in_draw.py`, `tests/module/ticket/phase/drawing/test_drawing.py`, `tests/module/ticket/phase/end/helpers.py`, `tests/module/ticket/phase/end/test_end.py`, `tests/module/ticket/phase/exception/test_ticket_phase_errors.py`, `tests/module/ticket/phase/graph/test_graph.py`, `tests/module/ticket/run/integration/test_integration.py`, `tests/module/ticket/run/worker/test_worker.py`, `tests/module/ticket/timing/exception/test_ticket_timing_errors.py`, `tests/module/ticket/timing/test_timing.py`
- **T5.13** (open): `src/hscaffold/command/README.md`, `src/hscaffold/command/spec/generation/__init__.py`, `src/hscaffold/command/spec/generation/generate.py`, `src/hscaffold/command/spec/spec.py`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/templates/spec/generation/reviewer.md`, `src/hscaffold/conf/templates/spec/generation/writer.md`, `src/hscaffold/model/module/spec/generation/__init__.py`, `src/hscaffold/model/module/spec/generation/item/__init__.py`, `src/hscaffold/model/module/spec/generation/item/enums.py`, `src/hscaffold/model/module/spec/generation/item/exception/__init__.py`, `src/hscaffold/model/module/spec/generation/item/exception/generation_item_exceptions.py`, `src/hscaffold/model/module/spec/generation/item/item.py`, `src/hscaffold/model/module/spec/generation/ledger/__init__.py`, `src/hscaffold/model/module/spec/generation/ledger/entry/__init__.py`, `src/hscaffold/model/module/spec/generation/ledger/entry/entry.py`, `src/hscaffold/model/module/spec/generation/ledger/entry/exception/__init__.py`, `src/hscaffold/model/module/spec/generation/ledger/entry/exception/generation_entry_exceptions.py`, `src/hscaffold/model/module/spec/generation/ledger/exception/__init__.py`, `src/hscaffold/model/module/spec/generation/ledger/exception/generation_ledger_exceptions.py`, `src/hscaffold/model/module/spec/generation/ledger/ledger.py`, `src/hscaffold/model/module/spec/generation/verdict/__init__.py`, `src/hscaffold/model/module/spec/generation/verdict/exception/__init__.py`, `src/hscaffold/model/module/spec/generation/verdict/exception/generation_verdict_exceptions.py`, `src/hscaffold/model/module/spec/generation/verdict/verdict.py`, `src/hscaffold/module/spec/generation/__init__.py`, `src/hscaffold/module/spec/generation/agent/__init__.py`, `src/hscaffold/module/spec/generation/agent/agent.py`, `src/hscaffold/module/spec/generation/exception/__init__.py`, `src/hscaffold/module/spec/generation/exception/spec_generation_errors.py`, `src/hscaffold/module/spec/generation/generation.py`, `src/hscaffold/module/spec/generation/item/__init__.py`, `src/hscaffold/module/spec/generation/item/item.py`, `src/hscaffold/module/spec/generation/ledger/__init__.py`, `src/hscaffold/module/spec/generation/ledger/ledger.py`, `src/hscaffold/module/spec/generation/report/__init__.py`, `src/hscaffold/module/spec/generation/report/report.py`, `src/hscaffold/module/spec/generation/source/__init__.py`, `src/hscaffold/module/spec/generation/source/source.py`, `tests/command/spec/generation/test_generate.py`, `tests/command/spec/test_spec.py`, `tests/model/module/spec/generation/item/test_enums.py`, `tests/model/module/spec/generation/item/test_item.py`, `tests/model/module/spec/generation/ledger/entry/test_entry.py`, `tests/model/module/spec/generation/ledger/test_ledger.py`, `tests/model/module/spec/generation/verdict/test_verdict.py`, `tests/module/document/template/test_icon.py`, `tests/module/spec/generation/agent/conftest.py`, `tests/module/spec/generation/agent/stand_in_agent.py`, `tests/module/spec/generation/agent/stand_in_tool.py`, `tests/module/spec/generation/agent/test_agent.py`, `tests/module/spec/generation/conftest.py`, `tests/module/spec/generation/exception/test_spec_generation_errors.py`, `tests/module/spec/generation/helpers.py`, `tests/module/spec/generation/item/test_item.py`, `tests/module/spec/generation/ledger/test_ledger.py`, `tests/module/spec/generation/source/test_source.py`, `tests/module/spec/generation/test_generation.py`
- **T5.26** (open): `src/hscaffold/extension/adapter/ai/open/__init__.py`, `src/hscaffold/extension/adapter/ai/open/agent/README.md`, `src/hscaffold/extension/adapter/ai/open/agent/__init__.py`, `src/hscaffold/extension/adapter/ai/open/agent/agent.py`, `tests/extension/adapter/ai/open/agent/stand_in_tool.py`, `tests/extension/adapter/ai/open/agent/test_command.py`, `tests/extension/adapter/ai/open/agent/test_contract.py`, `tests/extension/adapter/ai/open/agent/test_provider.py`
- **T5.31** (open): `.claude/agents/explainer.md`, `.claude/agents/ticket-writer.md`, `.claude/scripts/bootstrap_harness/markdown/markdown_heading_words.py`, `.claude/scripts/bootstrap_harness/plans/commands/plan_command.py`, `.claude/scripts/bootstrap_harness/plans/rendering/plan_page.py`, `.claude/scripts/bootstrap_harness/plans/rendering/plan_view.py`, `.claude/scripts/bootstrap_harness/plans/rendering/plan_writer.py`, `.claude/scripts/bootstrap_harness/reports/efficiency/parsing/document_reader.py`, `.claude/scripts/bootstrap_harness/reports/efficiency/parsing/event_reader.py`, `.claude/scripts/bootstrap_harness/reports/efficiency/parsing/progress_text.py`, `.claude/scripts/bootstrap_harness/reports/progress/events/events_log.py`, `.claude/scripts/bootstrap_harness/reports/progress/timings/timings_writer.py`, `.claude/scripts/bootstrap_harness/tickets/icons/__init__.py`, `.claude/scripts/bootstrap_harness/tickets/icons/commands/__init__.py`, `.claude/scripts/bootstrap_harness/tickets/icons/commands/icons_command.py`, `.claude/scripts/bootstrap_harness/tickets/icons/icon_check.py`, `.claude/scripts/bootstrap_harness/tickets/icons/icon_list.py`, `.claude/scripts/bootstrap_harness/tickets/icons/models/__init__.py`, `.claude/scripts/bootstrap_harness/tickets/icons/models/exceptions/__init__.py`, `.claude/scripts/bootstrap_harness/tickets/icons/models/exceptions/icon_errors.py`, `.claude/scripts/bootstrap_harness/tickets/icons/models/icon_entry.py`, `.claude/scripts/bootstrap_harness/tickets/icons/page_restyler.py`, `.claude/scripts/bootstrap_harness/tickets/icons/repository_pages.py`, `.claude/scripts/bootstrap_harness/tickets/ticket_checker.py`, `.claude/scripts/docs/icons.py`, `.claude/skills/ticket/templates/EXPLAIN.md`, `.claude/skills/ticket/templates/IMPLEMENTATION.md`, `.claude/skills/ticket/templates/REVIEW.md`, `.claude/skills/ticket/templates/TICKET.md`, `.claude/skills/ticket/templates/document-icons.json`, `docs/specs/**/*.md`, `docs/tickets/T0.*/*.md`, `docs/tickets/T1.*/*.md`, `docs/tickets/T2.*/*.md`, `docs/tickets/T3.0*/*.md`, `docs/tickets/T3.10/*.md`, `docs/tickets/T3.13/*.md`, `docs/tickets/T3.14/*.md`, `docs/tickets/T3.15/*.md`, `docs/tickets/T3.16/*.md`, `docs/tickets/T3.17/*.md`, `docs/tickets/T3.18/*.md`, `docs/tickets/T3.19/*.md`, `docs/tickets/T3.2*/*.md`, `docs/tickets/T3.3*/*.md`, `docs/tickets/T4.*/*.md`, `docs/tickets/T5.01/*.md`, `docs/tickets/T5.02/*.md`, `docs/tickets/T5.03/*.md`, `docs/tickets/T5.04/*.md`, `docs/tickets/T5.05/*.md`, `docs/tickets/T5.06/*.md`, `docs/tickets/T5.07/*.md`, `docs/tickets/T5.08/*.md`, `docs/tickets/T5.11/*.md`, `docs/tickets/T5.14/*.md`, `docs/tickets/T5.16/*.md`, `docs/tickets/T5.22/*.md`, `docs/tickets/T5.28/*.md`, `docs/tickets/T5.30/*.md`, `docs/tickets/T6.05/*.md`, `docs/tickets/T6.06/*.md`, `docs/tickets/T7.01/*.md`, `docs/tickets/T7.02/*.md`, `docs/tickets/T7.03/*.md`, `docs/tickets/T7.04/*.md`, `docs/tickets/T7.06/*.md`, `docs/tickets/T8.01/*.md`, `docs/tickets/T8.02/*.md`, `docs/tickets/T8.03/*.md`, `docs/tickets/T8.04/*.md`, `docs/tickets/T9.01/*.md`, `docs/tickets/T9.02/*.md`, `docs/tickets/T9.09/*.md`, `docs/tickets/T9.14/*.md`, `tests/README.md`, `tests/harness/check_plan/pages/test_page_writer.py`, `tests/harness/check_ticket/helpers.py`, `tests/harness/check_ticket/test_check_ticket.py`, `tests/harness/check_ticket/test_check_ticket_icons.py`, `tests/harness/efficiency/parsing/test_icon_sections.py`, `tests/harness/icons/page/helpers.py`, `tests/harness/icons/page/test_icon_check.py`, `tests/harness/icons/page/test_icons_command.py`, `tests/harness/icons/page/test_repository_pages.py`, `tests/harness/icons/test_icon_check.py`, `tests/harness/icons/test_icon_list.py`, `tests/harness/icons/test_icons_command.py`, `tests/harness/icons/test_page_restyler.py`, `tests/harness/icons/test_repository_pages.py`, `tests/harness/icons/test_ticket_templates.py`, `tests/harness/markdown/test_heading_words.py`, `tests/harness/plan/test_plan_icons.py`, `tests/harness/plan/test_plan_page.py`, `tests/harness/progress/records/test_progress_events.py`, `tests/harness/progress/records/test_progress_timings_file.py`
- **T6.08** (committed on feature/tickets, not merged): `docs/technical/adapters/github.md`, `docs/technical/interfaces/git-host.md`, `src/hscaffold/command/README.md`, `src/hscaffold/command/hscaffold.py`, `src/hscaffold/command/whoami.py`, `src/hscaffold/core/config/README.md`, `src/hscaffold/core/config/file.py`, `src/hscaffold/core/config/people/__init__.py`, `src/hscaffold/core/config/people/account/__init__.py`, `src/hscaffold/core/config/people/account/account.py`, `src/hscaffold/core/config/people/exception/__init__.py`, `src/hscaffold/core/config/people/exception/people_errors.py`, `src/hscaffold/core/config/people/line/__init__.py`, `src/hscaffold/core/config/people/line/line.py`, `src/hscaffold/core/config/people/settings/__init__.py`, `src/hscaffold/core/config/people/settings/exception/__init__.py`, `src/hscaffold/core/config/people/settings/exception/personal_settings_errors.py`, `src/hscaffold/core/config/people/settings/settings.py`, `src/hscaffold/extension/adapter/git/bitbucket/README.md`, `src/hscaffold/extension/adapter/git/bitbucket/bitbucket.py`, `src/hscaffold/extension/adapter/git/github/README.md`, `src/hscaffold/extension/adapter/git/github/github.py`, `src/hscaffold/extension/adapter/git/gitlab/README.md`, `src/hscaffold/extension/adapter/git/gitlab/gitlab.py`, `src/hscaffold/extension/adapter/git/host.py`, `src/hscaffold/extension/adapter/git/plain/README.md`, `src/hscaffold/extension/adapter/git/plain/account/__init__.py`, `src/hscaffold/extension/adapter/git/plain/account/account.py`, `src/hscaffold/extension/adapter/git/plain/plain.py`, `src/hscaffold/model/core/config/README.md`, `src/hscaffold/model/core/config/harness/config/config.py`, `src/hscaffold/model/core/config/personal/__init__.py`, `src/hscaffold/model/core/config/personal/exception/__init__.py`, `src/hscaffold/model/core/config/personal/exception/personal_settings_exceptions.py`, `src/hscaffold/model/core/config/personal/settings.py`, `src/hscaffold/model/core/config/personal/team/__init__.py`, `src/hscaffold/model/core/config/personal/team/exception/__init__.py`, `src/hscaffold/model/core/config/personal/team/exception/personal_team_exceptions.py`, `src/hscaffold/model/core/config/personal/team/team.py`, `src/hscaffold/model/core/config/team/__init__.py`, `src/hscaffold/model/core/config/team/approver/__init__.py`, `src/hscaffold/model/core/config/team/approver/approver.py`, `src/hscaffold/model/core/config/team/approver/exception/__init__.py`, `src/hscaffold/model/core/config/team/approver/exception/team_approvers_exceptions.py`, `src/hscaffold/model/core/config/team/config.py`, `src/hscaffold/model/core/config/team/exception/__init__.py`, `src/hscaffold/model/core/config/team/exception/team_config_exceptions.py`, `src/hscaffold/model/core/config/team/person/__init__.py`, `src/hscaffold/model/core/config/team/person/exception/__init__.py`, `src/hscaffold/model/core/config/team/person/exception/team_person_exceptions.py`, `src/hscaffold/model/core/config/team/person/person.py`, `src/hscaffold/model/core/config/team/role/__init__.py`, `src/hscaffold/model/core/config/team/role/exception/__init__.py`, `src/hscaffold/model/core/config/team/role/exception/team_role_exceptions.py`, `src/hscaffold/model/core/config/team/role/role.py`, `src/hscaffold/model/module/lifecycle/README.md`, `src/hscaffold/model/module/lifecycle/doctor/check/enums.py`, `src/hscaffold/module/lifecycle/README.md`, `src/hscaffold/module/lifecycle/doctor/doctor.py`, `src/hscaffold/module/lifecycle/doctor/team/__init__.py`, `src/hscaffold/module/lifecycle/doctor/team/team.py`, `src/hscaffold/module/lifecycle/exception/__init__.py`, `src/hscaffold/module/lifecycle/exception/lifecycle_errors.py`, `src/hscaffold/module/lifecycle/identity/__init__.py`, `src/hscaffold/module/lifecycle/identity/identity.py`, `src/hscaffold/module/lifecycle/whoami/__init__.py`, `src/hscaffold/module/lifecycle/whoami/whoami.py`, `tests/command/test_whoami.py`, `tests/core/config/people/account/test_account.py`, `tests/core/config/people/exception/test_people_errors.py`, `tests/core/config/people/line/test_line.py`, `tests/core/config/people/settings/exception/test_personal_settings_errors.py`, `tests/core/config/people/settings/test_settings.py`, `tests/core/config/people/test_load.py`, `tests/extension/adapter/git/account/cassette/bitbucket-actor.yaml`, `tests/extension/adapter/git/account/cassette/gitlab-actor.yaml`, `tests/extension/adapter/git/account/ci_host.py`, `tests/extension/adapter/git/account/conftest.py`, `tests/extension/adapter/git/account/test_actor.py`, `tests/extension/adapter/git/account/test_host.py`, `tests/extension/adapter/git/account/test_plain.py`, `tests/model/core/config/harness/config/test_config.py`, `tests/model/core/config/personal/team/test_team.py`, `tests/model/core/config/personal/test_settings.py`, `tests/model/core/config/team/approver/test_approver.py`, `tests/model/core/config/team/person/test_person.py`, `tests/model/core/config/team/role/test_role.py`, `tests/model/core/config/team/test_config.py`, `tests/model/module/lifecycle/doctor/check/test_enums.py`, `tests/module/lifecycle/doctor/team/conftest.py`, `tests/module/lifecycle/doctor/team/helpers.py`, `tests/module/lifecycle/doctor/team/people_host.py`, `tests/module/lifecycle/doctor/team/test_people.py`, `tests/module/lifecycle/doctor/team/test_section.py`, `tests/module/lifecycle/doctor/team/test_user.py`, `tests/module/lifecycle/doctor/team/user/test_record.py`, `tests/module/lifecycle/doctor/team/user/test_user.py`, `tests/module/lifecycle/doctor/test_report.py`, `tests/module/lifecycle/exception/test_lifecycle_errors.py`, `tests/module/lifecycle/identity/team_host.py`, `tests/module/lifecycle/identity/test_identity.py`, `tests/module/lifecycle/whoami/conftest.py`, `tests/module/lifecycle/whoami/helpers.py`, `tests/module/lifecycle/whoami/test_question.py`, `tests/module/lifecycle/whoami/test_statement.py`
- **T7.11** (open): `src/hscaffold/command/README.md`, `src/hscaffold/command/adoption/adopt.py`, `src/hscaffold/model/module/adoption/README.md`, `src/hscaffold/model/module/adoption/importer/__init__.py`, `src/hscaffold/model/module/adoption/importer/change/__init__.py`, `src/hscaffold/model/module/adoption/importer/change/change.py`, `src/hscaffold/model/module/adoption/importer/change/exception/__init__.py`, `src/hscaffold/model/module/adoption/importer/change/exception/imported_change_exceptions.py`, `src/hscaffold/model/module/adoption/importer/enums.py`, `src/hscaffold/model/module/adoption/importer/item/__init__.py`, `src/hscaffold/model/module/adoption/importer/item/exception/__init__.py`, `src/hscaffold/model/module/adoption/importer/item/exception/import_item_exceptions.py`, `src/hscaffold/model/module/adoption/importer/item/item.py`, `src/hscaffold/model/module/adoption/importer/map/__init__.py`, `src/hscaffold/model/module/adoption/importer/map/exception/__init__.py`, `src/hscaffold/model/module/adoption/importer/map/exception/import_map_exceptions.py`, `src/hscaffold/model/module/adoption/importer/map/map.py`, `src/hscaffold/model/module/adoption/importer/plan/__init__.py`, `src/hscaffold/model/module/adoption/importer/plan/exception/__init__.py`, `src/hscaffold/model/module/adoption/importer/plan/exception/import_plan_exceptions.py`, `src/hscaffold/model/module/adoption/importer/plan/plan.py`, `src/hscaffold/model/module/adoption/importer/reading/__init__.py`, `src/hscaffold/model/module/adoption/importer/reading/exception/__init__.py`, `src/hscaffold/model/module/adoption/importer/reading/exception/import_reading_exceptions.py`, `src/hscaffold/model/module/adoption/importer/reading/reading.py`, `src/hscaffold/model/module/adoption/state/exception/__init__.py`, `src/hscaffold/model/module/adoption/state/exception/adopt_state_exceptions.py`, `src/hscaffold/model/module/adoption/state/state.py`, `src/hscaffold/model/module/adoption/step/enums.py`, `src/hscaffold/module/adoption/README.md`, `src/hscaffold/module/adoption/flow/flow.py`, `src/hscaffold/module/adoption/importer/__init__.py`, `src/hscaffold/module/adoption/importer/exception/__init__.py`, `src/hscaffold/module/adoption/importer/exception/importer_errors.py`, `src/hscaffold/module/adoption/importer/importer.py`, `src/hscaffold/module/adoption/importer/map/__init__.py`, `src/hscaffold/module/adoption/importer/map/map.py`, `src/hscaffold/module/adoption/importer/page/__init__.py`, `src/hscaffold/module/adoption/importer/page/page.py`, `src/hscaffold/module/adoption/importer/plan/__init__.py`, `src/hscaffold/module/adoption/importer/plan/plan.py`, `src/hscaffold/module/adoption/importer/source/__init__.py`, `src/hscaffold/module/adoption/importer/source/bmad/__init__.py`, `src/hscaffold/module/adoption/importer/source/bmad/bmad.py`, `src/hscaffold/module/adoption/importer/source/openspec/__init__.py`, `src/hscaffold/module/adoption/importer/source/openspec/openspec.py`, `src/hscaffold/module/adoption/importer/source/source.py`, `src/hscaffold/module/adoption/importer/step/__init__.py`, `src/hscaffold/module/adoption/importer/step/step.py`, `src/hscaffold/module/adoption/importer/view/__init__.py`, `src/hscaffold/module/adoption/importer/view/view.py`, `tests/command/adoption/test_adopt.py`, `tests/model/module/adoption/importer/change/test_change.py`, `tests/model/module/adoption/importer/item/test_item.py`, `tests/model/module/adoption/importer/map/test_map.py`, `tests/model/module/adoption/importer/plan/test_plan.py`, `tests/model/module/adoption/importer/reading/test_reading.py`, `tests/model/module/adoption/importer/test_enums.py`, `tests/model/module/adoption/state/test_state.py`, `tests/model/module/adoption/step/test_enums.py`, `tests/module/adoption/flow/importing_step.py`, `tests/module/adoption/flow/test_flow.py`, `tests/module/adoption/importer/exception/test_importer_errors.py`, `tests/module/adoption/importer/importer/helpers.py`, `tests/module/adoption/importer/importer/test_change.py`, `tests/module/adoption/importer/importer/test_create.py`, `tests/module/adoption/importer/importer/test_replace.py`, `tests/module/adoption/importer/importer/test_rerun.py`, `tests/module/adoption/importer/map/test_map.py`, `tests/module/adoption/importer/page/test_page.py`, `tests/module/adoption/importer/plan/helpers.py`, `tests/module/adoption/importer/plan/test_plan.py`, `tests/module/adoption/importer/source/bmad/test_bmad.py`, `tests/module/adoption/importer/source/helpers.py`, `tests/module/adoption/importer/source/openspec/test_openspec.py`, `tests/module/adoption/importer/source/test_source.py`, `tests/module/adoption/importer/step/test_step.py`, `tests/module/adoption/importer/view/test_view.py`
- **T8.05** (open): `.github/workflows/README.md`, `packaging/README.md`, `src/hscaffold/command/README.md`, `src/hscaffold/model/module/qa/README.md`, `src/hscaffold/model/module/qa/judge/__init__.py`, `src/hscaffold/model/module/qa/judge/answer/__init__.py`, `src/hscaffold/model/module/qa/judge/answer/answer.py`, `src/hscaffold/model/module/qa/judge/answer/exception/__init__.py`, `src/hscaffold/model/module/qa/judge/answer/exception/triage_answer_exceptions.py`, `src/hscaffold/model/module/qa/judge/attempt/__init__.py`, `src/hscaffold/model/module/qa/judge/attempt/attempt.py`, `src/hscaffold/model/module/qa/judge/attempt/exception/__init__.py`, `src/hscaffold/model/module/qa/judge/attempt/exception/script_attempt_exceptions.py`, `src/hscaffold/model/module/qa/judge/candidate/__init__.py`, `src/hscaffold/model/module/qa/judge/candidate/candidate.py`, `src/hscaffold/model/module/qa/judge/candidate/exception/__init__.py`, `src/hscaffold/model/module/qa/judge/candidate/exception/triage_candidate_exceptions.py`, `src/hscaffold/model/module/qa/judge/enums.py`, `src/hscaffold/model/module/qa/judge/outcome/__init__.py`, `src/hscaffold/model/module/qa/judge/outcome/exception/__init__.py`, `src/hscaffold/model/module/qa/judge/outcome/exception/triage_outcome_exceptions.py`, `src/hscaffold/model/module/qa/judge/outcome/outcome.py`, `src/hscaffold/model/module/qa/judge/rerun/__init__.py`, `src/hscaffold/model/module/qa/judge/rerun/exception/__init__.py`, `src/hscaffold/model/module/qa/judge/rerun/exception/script_rerun_exceptions.py`, `src/hscaffold/model/module/qa/judge/rerun/rerun.py`, `src/hscaffold/module/qa/README.md`, `src/hscaffold/module/qa/verdict/__init__.py`, `src/hscaffold/module/qa/verdict/exception/__init__.py`, `src/hscaffold/module/qa/verdict/exception/verdict_errors.py`, `src/hscaffold/module/qa/verdict/quarantine/__init__.py`, `src/hscaffold/module/qa/verdict/quarantine/quarantine.py`, `src/hscaffold/module/qa/verdict/rerun/__init__.py`, `src/hscaffold/module/qa/verdict/rerun/rerun.py`, `src/hscaffold/module/qa/verdict/rule/__init__.py`, `src/hscaffold/module/qa/verdict/rule/persona/__init__.py`, `src/hscaffold/module/qa/verdict/rule/persona/persona.py`, `src/hscaffold/module/qa/verdict/rule/release/__init__.py`, `src/hscaffold/module/qa/verdict/rule/release/release.py`, `src/hscaffold/module/qa/verdict/rule/tally/__init__.py`, `src/hscaffold/module/qa/verdict/rule/tally/tally.py`, `src/hscaffold/module/qa/verdict/run/__init__.py`, `src/hscaffold/module/qa/verdict/run/factory/__init__.py`, `src/hscaffold/module/qa/verdict/run/factory/factory.py`, `src/hscaffold/module/qa/verdict/run/run.py`, `src/hscaffold/module/qa/verdict/runner/__init__.py`, `src/hscaffold/module/qa/verdict/runner/runner.py`, `src/hscaffold/module/qa/verdict/store/__init__.py`, `src/hscaffold/module/qa/verdict/store/store.py`, `src/hscaffold/module/qa/verdict/triage/__init__.py`, `src/hscaffold/module/qa/verdict/triage/agent/__init__.py`, `src/hscaffold/module/qa/verdict/triage/agent/agent.py`, `src/hscaffold/module/qa/verdict/triage/tree/__init__.py`, `src/hscaffold/module/qa/verdict/triage/tree/tree.py`, `src/hscaffold/module/qa/verdict/triage/triage.py`, `tests/model/module/qa/judge/answer/test_answer.py`, `tests/model/module/qa/judge/attempt/test_attempt.py`, `tests/model/module/qa/judge/candidate/test_candidate.py`, `tests/model/module/qa/judge/outcome/test_outcome.py`, `tests/model/module/qa/judge/rerun/test_rerun.py`, `tests/model/module/qa/judge/test_enums.py`, `tests/module/qa/verdict/exception/test_verdict_errors.py`, `tests/module/qa/verdict/quarantine/test_quarantine.py`, `tests/module/qa/verdict/rerun/test_rerun.py`, `tests/module/qa/verdict/rule/persona/test_persona.py`, `tests/module/qa/verdict/rule/release/test_release.py`, `tests/module/qa/verdict/rule/tally/test_tally.py`, `tests/module/qa/verdict/run/factory/test_factory.py`, `tests/module/qa/verdict/run/run/conftest.py`, `tests/module/qa/verdict/run/run/helpers.py`, `tests/module/qa/verdict/run/run/test_abort.py`, `tests/module/qa/verdict/run/run/test_determinism.py`, `tests/module/qa/verdict/run/run/test_judging.py`, `tests/module/qa/verdict/run/stand_in_agent.py`, `tests/module/qa/verdict/stand_in_runner.py`, `tests/module/qa/verdict/store/test_store.py`, `tests/module/qa/verdict/triage/agent/stand_in_adapter.py`, `tests/module/qa/verdict/triage/agent/test_agent.py`, `tests/module/qa/verdict/triage/test_triage.py`, `tests/module/qa/verdict/triage/tree/test_tree.py`
- **T9.04** (committed on feature/tickets, not merged): `.github/workflows/README.md`, `.github/workflows/package-winget-scoop.yml`, `packaging/README.md`, `packaging/scoop/manifest.py`, `packaging/winget/manifest.py`, `tests/packaging/scoop/test_manifest.py`, `tests/packaging/winget/helpers.py`, `tests/packaging/winget/test_manifest.py`, `tests/packaging/winget/workflow/test_package_winget_scoop.py`
- **T9.06** (committed on feature/tickets, not merged): `.github/workflows/README.md`, `.github/workflows/package-checksums.yml`, `packaging/README.md`, `packaging/checksums/scan.py`, `packaging/checksums/sums.py`, `packaging/checksums/verify.ps1`, `tests/packaging/checksum/conftest.py`, `tests/packaging/checksum/scan/conftest.py`, `tests/packaging/checksum/scan/test_scan.py`, `tests/packaging/checksum/test_sums.py`, `tests/packaging/checksum/test_workflow.py`, `tests/packaging/checksum/verify/test_powershell.py`, `tests/packaging/checksum/verify/test_sha256sum.py`, `tests/packaging/checksum/verify/test_shasum.py`

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `docs/technical/adapters/github.md` | T6.08 |
| `docs/technical/interfaces/git-host.md` | T6.08 |
| `packaging/README.md` | T8.05, T9.04, T9.06 |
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
| `src/hscaffold/model/module/spec/README.md` | T3.11 |
| `src/hscaffold/module/README.md` | free |
| `src/hscaffold/module/spec/README.md` | T3.11 |
| `uv.lock` | free |

The other 14 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/extension/adapter/git/bitbucket/templates/issue_forms, src/hscaffold/extension/adapter/git/github/templates/issue_forms, src/hscaffold/extension/adapter/git/gitlab/templates/issue_forms, src/hscaffold/module/board/issue, tests/module/board/issue). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

- None: every such folder holds fewer than 4 Python files.

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T3.13

Commits on `origin/develop`: `65d382b8c` T3.13: Hook catalogue: Git and ownership guards, session sync, CI role guard and status line.

- `hscaffold.command.hscaffold`: class `HscaffoldCommand`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `VERSION_HELP: ClassVar[str]`
  - `def __init__(self, version: Optional[PackageVersion]=None, probe: Optional[ModeProbe]=None, telemetry: Optional[Telemetry]=None, logger: Optional[Logger]=None) -> None`
  - `def application(self) -> typer.Typer`
  - `def main() -> None`
- `hscaffold.command.rule.hook`: class `HookCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `NAME_HELP: ClassVar[str]`
  - `LIST_HELP: ClassVar[str]`
  - `TOOL_HELP: ClassVar[str]`
  - `MODE_HELP: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def hook(self, ctx: typer.Context, name: Annotated[Optional[HookName], typer.Argument(help=HookCommand.NAME_HELP)]=None, show_list: Annotated[bool, typer.Option('--list', help=HookCommand.LIST_HELP)]=False, tool: Annotated[str, typer.Option('--tool', help=HookCommand.TOOL_HELP)]='claude-code', mode: Annotated[HookMode, typer.Option('--mode', help=HookCommand.MODE_HELP)]=HookMode.LOCAL) -> None`
- `hscaffold.command.rule.status`: class `StatusLineCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def status_line(self, ctx: typer.Context) -> None`
- `hscaffold.extension.adapter.ai.claude.claude`: class `ClaudeCodeAdapter(AiToolAdapter[ClaudeCodeOutputReader])`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `EXECUTABLE: ClassVar[str]`
  - `CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]]`
  - `CATALOG_PROVIDER: ClassVar[Optional[str]]`
  - `REASONING_ARGUMENTS: ClassVar[Tuple[str, ...]]`
  - `TURN_ARGUMENTS: ClassVar[Tuple[str, ...]]`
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
  - `AGENT_NAMES: ClassVar[Tuple[str, ...]]`
  - `SKILL_NAMES: ClassVar[Tuple[str, ...]]`
  - `HOOK_EVENTS: ClassVar[Dict[str, str]]`
  - `HOOK_COMMAND_PREFIX: ClassVar[str]`
  - `TOOL_NAMES: ClassVar[Dict[AgentTool, Tuple[str, ...]]]`
  - `OUTPUT_FORMAT: ClassVar[str]`
  - `FORBIDDEN_ACTIONS: ClassVar[Tuple[str, ...]]`
  - `TOOL_FOLDERS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]]`
  - `FOLDER_EXCEPTIONS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]]`
  - `KEY_MANAGED_PATHS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]]`
  - `INSTRUCTION_PATHS: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, executable: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def rule_layout(self) -> Optional[RuleLayout]`
  - `def instruction_reader(self) -> Optional[InstructionReader]`
  - `def hook_mapping(self) -> Optional[HookMapping]`
  - `def templates(self) -> List[Template]`
  - `def settings_problems(self, settings: Dict[str, JsonValue]) -> List[str]`
  - `def scope_folder(self, scope: AiToolScope, project_root: Path, home_root: Path) -> Path`
  - `def file_in_force(self, kind: FileKind, name: str, project_root: Path, home_root: Path) -> Optional[Path]`
- `hscaffold.extension.adapter.ai.claude.hook.mapping`: class `ClaudeCodeHookMapping(HookMapping)`
  - `TOOL_ID: ClassVar[str]`
  - `WIRINGS: ClassVar[Dict[HookName, Tuple[str, Optional[str]]]]`
- `hscaffold.extension.adapter.ai.codex.codex`: class `CodexAdapter(AiToolAdapter[CodexOutputReader])`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `EXECUTABLE: ClassVar[str]`
  - `CATALOG_PROVIDER: ClassVar[Optional[str]]`
  - `REASONING_ARGUMENTS: ClassVar[Tuple[str, ...]]`
  - `TURN_ARGUMENTS: ClassVar[Tuple[str, ...]]`
  - `CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]]`
  - `TEMPLATE_PREFIX: ClassVar[str]`
  - `PROJECT_KINDS: ClassVar[Tuple[FileKind, ...]]`
  - `INSTRUCTIONS_FILE: ClassVar[str]`
  - `CONFIG_FILE: ClassVar[str]`
  - `HOOKS_FILE: ClassVar[str]`
  - `AGENTS_FOLDER: ClassVar[str]`
  - `SKILLS_FOLDER: ClassVar[str]`
  - `RULES_FOLDER: ClassVar[str]`
  - `RULES_NAME: ClassVar[str]`
  - `TOOL_FOLDERS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]]`
  - `INSTRUCTION_PATHS: ClassVar[Tuple[str, ...]]`
  - `AGENT_TIERS: ClassVar[Dict[str, AgentTier]]`
  - `SKILL_NAMES: ClassVar[Tuple[str, ...]]`
  - `FORBIDDEN_ACTIONS: ClassVar[Tuple[str, ...]]`
  - `EXEC_COMMAND: ClassVar[str]`
  - `MODEL_OPTION: ClassVar[str]`
  - `SANDBOX_OPTION: ClassVar[str]`
  - `JSON_OPTION: ClassVar[str]`
  - `STDIN_PROMPT: ClassVar[str]`
  - `READ_ONLY_SANDBOX: ClassVar[str]`
  - `WRITE_SANDBOX: ClassVar[str]`
  - `WRITING_TOOLS: ClassVar[FrozenSet[AgentTool]]`
  - `VERSION_TIMEOUT_S: ClassVar[int]`
  - `LACKS: ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]]`
  - `def __init__(self, executable: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def rule_layout(self) -> Optional[RuleLayout]`
  - `def instruction_reader(self) -> Optional[InstructionReader]`
  - `def hook_mapping(self) -> Optional[HookMapping]`
  - `def templates(self) -> List[Template]`
- `hscaffold.extension.adapter.ai.codex.hook.mapping`: class `CodexHookMapping(HookMapping)`
  - `TOOL_ID: ClassVar[str]`
  - `SHELL_EVENTS_ONLY: ClassVar[bool]`
  - `WIRINGS: ClassVar[Dict[HookName, Tuple[str, Optional[str]]]]`
  - `LACKS: ClassVar[Dict[HookName, Tuple[str, str]]]`
  - `STATUS_LINE_LACK: ClassVar[Optional[Tuple[str, str]]]`
- `hscaffold.extension.adapter.ai.cursor.cursor`: class `CursorAdapter(AiToolAdapter[CursorOutputReader])`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `EXECUTABLE: ClassVar[str]`
  - `PROMPT_OPTION: ClassVar[str]`
  - `CATALOG_PROVIDER: ClassVar[Optional[str]]`
  - `CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]]`
  - `INSTRUCTIONS_FILE: ClassVar[str]`
  - `EDITOR_FOLDER: ClassVar[str]`
  - `COMMAND_LINE_FOLDER: ClassVar[str]`
  - `PROJECT_KINDS: ClassVar[Tuple[FileKind, ...]]`
  - `TEMPLATES: ClassVar[Tuple[Tuple[FileKind, str, str, bool], ...]]`
  - `PATHS: ClassVar[Dict[Tuple[FileKind, str], str]]`
  - `TOOL_FOLDERS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]]`
  - `INSTRUCTION_PATHS: ClassVar[Tuple[str, ...]]`
  - `INSTRUCTION_GLOBS: ClassVar[Tuple[Tuple[str, str], ...]]`
  - `DEFAULT_MODEL: ClassVar[str]`
  - `FORBIDDEN_ACTIONS: ClassVar[Tuple[str, ...]]`
  - `LACKS: ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]]`
  - `def __init__(self, executable: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def rule_layout(self) -> Optional[RuleLayout]`
  - `def instruction_reader(self) -> Optional[InstructionReader]`
  - `def hook_mapping(self) -> Optional[HookMapping]`
- `hscaffold.extension.adapter.ai.cursor.hook.mapping`: class `CursorHookMapping(HookMapping)`
  - `TOOL_ID: ClassVar[str]`
  - `WIRINGS: ClassVar[Dict[HookName, Tuple[str, Optional[str]]]]`
  - `LACKS: ClassVar[Dict[HookName, Tuple[str, str]]]`
  - `STATUS_LINE_LACK: ClassVar[Optional[Tuple[str, str]]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
- `hscaffold.extension.adapter.ai.gemini.gemini`: class `GeminiAdapter(AiToolAdapter[GeminiOutputReader])`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `EXECUTABLE: ClassVar[str]`
  - `CATALOG_PROVIDER: ClassVar[Optional[str]]`
  - `CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]]`
  - `GLOBAL_ROOT: ClassVar[Optional[str]]`
  - `TOOL_FOLDER: ClassVar[str]`
- … 263 more line(s) left out: read the files above.

### T4.02

Commits on `origin/develop`: `f02d76882` T4.02: Git host adapter interface.

- No Python or TypeScript source module: nothing to pin.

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

### T6.01

Commits on `origin/develop`: `bd4867745` T6.01: Board created from the roadmap.

- `hscaffold.command.board.board`: class `BoardCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def register(self, app: typer.Typer) -> None`
- `hscaffold.command.board.create`: class `CreateCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `DRY_RUN_HELP: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def register(self, app: typer.Typer) -> None`
  - `def create(self, ctx: typer.Context, dry_run: Annotated[bool, typer.Option('--dry-run', help=CreateCommand.DRY_RUN_HELP)]=False) -> None`
- `hscaffold.model.module.board.record.exception`: re-exports `SEBoardRecordBlockedByMismatch`, `SEBoardRecordInvalidBlockedBy`, `SEBoardRecordInvalidKind`, `SEBoardRecordInvalidMilestone`, `SEBoardRecordInvalidParent`, `SEBoardRecordInvalidRoadmapId`, `SEBoardRecordInvalidTitle`, `SEBoardRecordInvalidToolId`, `SEBoardRecordInvalidUrl`, `SEBoardRecordKindMismatch`, `SEBoardRecordParentMismatch`, `SEInvalidBoardRecordException`
- `hscaffold.model.module.board.record.exception.board_record_exceptions`: class `SEInvalidBoardRecordException(SEInvalidModelException)`; class `SEBoardRecordBlockedByMismatch(SEInvalidBoardRecordException)`; class `SEBoardRecordInvalidBlockedBy(SEInvalidBoardRecordException)`; class `SEBoardRecordInvalidKind(SEInvalidBoardRecordException)`; class `SEBoardRecordInvalidMilestone(SEInvalidBoardRecordException)`; class `SEBoardRecordInvalidParent(SEInvalidBoardRecordException)`; class `SEBoardRecordInvalidRoadmapId(SEInvalidBoardRecordException)`; class `SEBoardRecordInvalidTitle(SEInvalidBoardRecordException)`; class `SEBoardRecordInvalidToolId(SEInvalidBoardRecordException)`; class `SEBoardRecordInvalidUrl(SEInvalidBoardRecordException)`; class `SEBoardRecordKindMismatch(SEInvalidBoardRecordException)`; class `SEBoardRecordParentMismatch(SEInvalidBoardRecordException)`
- `hscaffold.model.module.board.record.record`: class `BoardRecord(BaseModel)`
  - `ROADMAP_ID_PATTERN: ClassVar[str]`
  - `TICKET_ID_PATTERN: ClassVar[str]`
  - `REQUIRED: ClassVar[Dict[str, str]]`
  - `KIND_PREFIXES: ClassVar[Dict[str, BoardItemKind]]`
  - `PARENT_PREFIXES: ClassVar[Dict[BoardItemKind, str]]`
  - `roadmap_id: str`
  - `kind: BoardItemKind`
  - `title: str`
  - `tool_id: Optional[str]`
  - `url: Optional[str]`
  - `parent: Optional[str]`
  - `blocked_by: List[str]`
  - `milestone: Optional[str]`
- `hscaffold.model.module.board.register.exception`: re-exports `SEBoardRegisterDuplicateItem`, `SEBoardRegisterInvalidItems`, `SEBoardRegisterInvalidUrl`, `SEBoardRegisterItemWithoutToolId`, `SEInvalidBoardRegisterException`
- `hscaffold.model.module.board.register.exception.board_register_exceptions`: class `SEInvalidBoardRegisterException(SEInvalidModelException)`; class `SEBoardRegisterDuplicateItem(SEInvalidBoardRegisterException)`; class `SEBoardRegisterInvalidItems(SEInvalidBoardRegisterException)`; class `SEBoardRegisterInvalidUrl(SEInvalidBoardRegisterException)`; class `SEBoardRegisterItemWithoutToolId(SEInvalidBoardRegisterException)`
- `hscaffold.model.module.board.register.register`: class `BoardRegister(BaseModel)`
  - `url: Optional[str]`
  - `items: List[BoardRecord]`
  - `def find(self, roadmap_id: str) -> Optional[BoardRecord]`
  - `def added(self, record: BoardRecord) -> BoardRegister`
  - `def located(self, url: Optional[str]) -> BoardRegister`
- `hscaffold.module.board.board.creation.creation`: class `BoardCreation(BoardFlow)`
  - `NO_TOOL_LINE: ClassVar[str]`
  - `DRY_RUN_LINE: ClassVar[str]`
  - `CREATED_LINE: ClassVar[str]`
  - `BOARD_LINE: ClassVar[str]`
  - `CREDENTIALS_ACTION: ClassVar[str]`
  - `PLURALS: ClassVar[Dict[BoardItemKind, str]]`
  - `def __init__(self, root: Path, dry_run: bool=False, console: Optional[TerminalConsole]=None, adapter: Optional[ProjectToolAdapter]=None, outline: Optional[BoardOutline]=None, board_file: Optional[BoardFile]=None, logger: Optional[Logger]=None) -> None`
  - `def create(self) -> ExitCode`
- `hscaffold.module.board.board.exception`: re-exports `SEBoardCreationError`, `SEBoardCreationFileInvalid`, `SEBoardCreationFileUnwritable`, `SEBoardCreationRoadmapMalformed`, `SEBoardCreationRoadmapMissing`, `SEBoardCreationToolFailed`, `SEBoardCreationToolRefused`
- `hscaffold.module.board.board.exception.board_creation_errors`: class `SEBoardCreationError(SEBoardError)`; class `SEBoardCreationFileInvalid(SEBoardCreationError)`; class `SEBoardCreationFileUnwritable(SEBoardCreationError)`; class `SEBoardCreationRoadmapMalformed(SEBoardCreationError)`; class `SEBoardCreationRoadmapMissing(SEBoardCreationError)`; class `SEBoardCreationToolFailed(SEBoardCreationError)`; class `SEBoardCreationToolRefused(SEBoardCreationError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.module.board.board.file.file`: class `BoardFile`
  - `PATH: ClassVar[str]`
  - `def __init__(self, root: Path, logger: Optional[Logger]=None) -> None`
  - `def path(self) -> Path`
  - `def read(self) -> BoardRegister`
  - `def write(self, register: BoardRegister) -> None`
- `hscaffold.module.board.board.outline.outline`: class `BoardOutline`
  - `PHASE_PREFIX: ClassVar[Pattern[str]]`
  - `TICKET_PARTS: ClassVar[Pattern[str]]`
  - `EPIC_PARTS: ClassVar[Pattern[str]]`
  - `def __init__(self, root: Path, roadmap: Optional[Roadmap]=None, logger: Optional[Logger]=None) -> None`
  - `def records(self) -> List[BoardRecord]`
