# 🧭 Planner facts: T9.47

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `79e1d9516` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T9.21** (open): `src/hscaffold/model/module/adoption/README.md`, `src/hscaffold/model/module/adoption/inference/answer/__init__.py`, `src/hscaffold/model/module/adoption/inference/answer/answer.py`, `src/hscaffold/model/module/adoption/inference/answer/exception/__init__.py`, `src/hscaffold/model/module/adoption/inference/answer/exception/inference_answer_exceptions.py`, `src/hscaffold/model/module/adoption/screen/answer/__init__.py`, `src/hscaffold/model/module/adoption/screen/answer/answer.py`, `src/hscaffold/model/module/adoption/screen/answer/exception/__init__.py`, `src/hscaffold/model/module/adoption/screen/answer/exception/drawing_answer_exceptions.py`, `src/hscaffold/model/module/qa/README.md`, `src/hscaffold/model/module/qa/persona/answer/__init__.py`, `src/hscaffold/model/module/qa/persona/answer/answer.py`, `src/hscaffold/model/module/qa/persona/answer/exception/__init__.py`, `src/hscaffold/model/module/qa/persona/answer/exception/persona_answer_exceptions.py`, `src/hscaffold/module/adoption/README.md`, `src/hscaffold/module/adoption/inference/answer/answer.py`, `src/hscaffold/module/adoption/inference/exception/__init__.py`, `src/hscaffold/module/adoption/inference/exception/inference_errors.py`, `src/hscaffold/module/adoption/inference/inference/inference.py`, `src/hscaffold/module/adoption/inference/request/__init__.py`, `src/hscaffold/module/adoption/inference/request/request.py`, `src/hscaffold/module/adoption/inference/step/step.py`, `src/hscaffold/module/adoption/screen/spec/agent/agent.py`, `src/hscaffold/module/adoption/screen/spec/drawing/drawing.py`, `src/hscaffold/module/qa/README.md`, `src/hscaffold/module/qa/persona/agent/agent.py`, `src/hscaffold/module/qa/persona/flow.py`, `src/hscaffold/module/qa/scenario/agent/agent.py`, `src/hscaffold/module/qa/verdict/triage/agent/agent.py`, `tests/model/module/adoption/inference/answer/test_answer.py`, `tests/model/module/adoption/screen/answer/test_answer.py`, `tests/model/module/qa/persona/answer/test_answer.py`, `tests/module/adoption/inference/answer/test_answer.py`, `tests/module/adoption/inference/exception/test_inference_errors.py`, `tests/module/adoption/inference/fake/tool.py`, `tests/module/adoption/inference/inference/conftest.py`, `tests/module/adoption/inference/inference/helpers.py`, `tests/module/adoption/inference/inference/test_merge.py`, `tests/module/adoption/inference/inference/test_proposal.py`, `tests/module/adoption/inference/inference/test_refusal.py`, `tests/module/adoption/inference/inference/test_retry.py`, `tests/module/adoption/inference/request/test_request.py`, `tests/module/adoption/screen/spec/agent/stand_in_tool.py`, `tests/module/adoption/screen/spec/agent/test_agent.py`, `tests/module/adoption/screen/spec/drawing/drawing/conftest.py`, `tests/module/adoption/screen/spec/drawing/drawing/helpers.py`, `tests/module/adoption/screen/spec/drawing/drawing/test_refusal.py`, `tests/module/adoption/screen/spec/drawing/stand_in_tool.py`, `tests/module/qa/persona/agent/test_agent.py`, `tests/module/qa/persona/fake/adapter.py`, `tests/module/qa/persona/flow/conftest.py`, `tests/module/qa/persona/flow/helpers.py`, `tests/module/qa/persona/flow/test_flow.py`, `tests/module/qa/persona/flow/test_refusal.py`, `tests/module/qa/persona/flow/test_rerun.py`, `tests/module/qa/scenario/agent/stand_in_adapter.py`, `tests/module/qa/scenario/agent/test_agent.py`, `tests/module/qa/scenario/run/run/test_answer.py`, `tests/module/qa/verdict/run/stand_in_agent.py`, `tests/module/qa/verdict/triage/agent/stand_in_adapter.py`, `tests/module/qa/verdict/triage/agent/test_agent.py`, `tests/module/qa/verdict/triage/test_triage.py`
- **T9.22** (open): `src/hscaffold/model/module/setup/README.md`, `src/hscaffold/model/module/setup/interview/README.md`, `src/hscaffold/model/module/setup/interview/panel/answer/__init__.py`, `src/hscaffold/model/module/setup/interview/panel/answer/answer.py`, `src/hscaffold/model/module/setup/interview/panel/answer/exception/__init__.py`, `src/hscaffold/model/module/setup/interview/panel/answer/exception/panel_answer_exceptions.py`, `src/hscaffold/model/module/setup/interview/panel/question/__init__.py`, `src/hscaffold/model/module/setup/interview/panel/question/exception/__init__.py`, `src/hscaffold/model/module/setup/interview/panel/question/exception/panel_question_exceptions.py`, `src/hscaffold/model/module/setup/interview/panel/question/question.py`, `src/hscaffold/model/module/spec/README.md`, `src/hscaffold/model/module/spec/contradiction/judgement/__init__.py`, `src/hscaffold/model/module/spec/contradiction/judgement/exception/__init__.py`, `src/hscaffold/model/module/spec/contradiction/judgement/exception/contradiction_judgement_exceptions.py`, `src/hscaffold/model/module/spec/contradiction/judgement/judgement.py`, `src/hscaffold/model/module/spec/duplicate/judgement/__init__.py`, `src/hscaffold/model/module/spec/duplicate/judgement/exception/__init__.py`, `src/hscaffold/model/module/spec/duplicate/judgement/exception/duplicate_judgement_exceptions.py`, `src/hscaffold/model/module/spec/duplicate/judgement/judgement.py`, `src/hscaffold/model/module/spec/generation/handback/__init__.py`, `src/hscaffold/model/module/spec/generation/handback/exception/__init__.py`, `src/hscaffold/model/module/spec/generation/handback/exception/generation_handback_exceptions.py`, `src/hscaffold/model/module/spec/generation/handback/handback.py`, `src/hscaffold/model/module/spec/generation/review/__init__.py`, `src/hscaffold/model/module/spec/generation/review/exception/__init__.py`, `src/hscaffold/model/module/spec/generation/review/exception/generation_review_exceptions.py`, `src/hscaffold/model/module/spec/generation/review/review.py`, `src/hscaffold/model/module/spec/mockup/drawing/__init__.py`, `src/hscaffold/model/module/spec/mockup/drawing/drawing.py`, `src/hscaffold/model/module/spec/mockup/drawing/exception/__init__.py`, `src/hscaffold/model/module/spec/mockup/drawing/exception/mockup_drawing_exceptions.py`, `src/hscaffold/module/setup/README.md`, `src/hscaffold/module/setup/interview/facilitation/agent/headless/headless.py`, `src/hscaffold/module/spec/README.md`, `src/hscaffold/module/spec/contradiction/agent/agent.py`, `src/hscaffold/module/spec/contradiction/contradiction.py`, `src/hscaffold/module/spec/data/model/README.md`, `src/hscaffold/module/spec/data/model/agent/headless/headless.py`, `src/hscaffold/module/spec/duplicate/agent/agent.py`, `src/hscaffold/module/spec/duplicate/duplicate.py`, `src/hscaffold/module/spec/generation/agent/agent.py`, `src/hscaffold/module/spec/generation/generation.py`, `src/hscaffold/module/spec/mockup/generation/generation.py`, `src/hscaffold/module/spec/mockup/mockup.py`, `tests/extension/registry/capture/caller/test_mockup.py`, `tests/model/module/setup/interview/panel/answer/test_answer.py`, `tests/model/module/setup/interview/panel/question/test_question.py`, `tests/model/module/spec/contradiction/judgement/test_judgement.py`, `tests/model/module/spec/duplicate/judgement/test_judgement.py`, `tests/model/module/spec/generation/handback/test_handback.py`, `tests/model/module/spec/generation/review/test_review.py`, `tests/model/module/spec/mockup/drawing/test_drawing.py`, `tests/module/setup/interview/facilitation/agent/headless/conftest.py`, `tests/module/setup/interview/facilitation/agent/headless/test_headless.py`, `tests/module/spec/contradiction/agent/test_agent.py`, `tests/module/spec/contradiction/conftest.py`, `tests/module/spec/contradiction/contradiction/helpers.py`, `tests/module/spec/contradiction/contradiction/test_confirmation.py`, `tests/module/spec/contradiction/contradiction/test_question.py`, `tests/module/spec/contradiction/contradiction/test_record.py`, `tests/module/spec/contradiction/contradiction/test_skip.py`, `tests/module/spec/data/model/agent/headless/conftest.py`, `tests/module/spec/data/model/agent/headless/test_headless.py`, `tests/module/spec/duplicate/agent/test_agent.py`, `tests/module/spec/duplicate/conftest.py`, `tests/module/spec/duplicate/duplicate/helpers.py`, `tests/module/spec/duplicate/duplicate/stand_in_tool.py`, `tests/module/spec/duplicate/duplicate/test_confirm.py`, `tests/module/spec/duplicate/duplicate/test_finding.py`, `tests/module/spec/duplicate/duplicate/test_questions.py`, `tests/module/spec/generation/agent/conftest.py`, `tests/module/spec/generation/agent/stand_in_agent.py`, `tests/module/spec/generation/agent/stand_in_tool.py`, `tests/module/spec/generation/agent/test_agent.py`, `tests/module/spec/generation/conftest.py`, `tests/module/spec/generation/helpers.py`, `tests/module/spec/generation/test_generation.py`, `tests/module/spec/mockup/conftest.py`, `tests/module/spec/mockup/generation/stand_in_agent.py`, `tests/module/spec/mockup/generation/stand_in_tool.py`, `tests/module/spec/mockup/generation/test_generation.py`, `tests/module/spec/mockup/helpers.py`, `tests/module/spec/mockup/test_mockup.py`
- **T9.23** (open): `src/hscaffold/model/module/rule/README.md`, `src/hscaffold/model/module/rule/efficiency/analyst/__init__.py`, `src/hscaffold/model/module/rule/efficiency/analyst/analyst.py`, `src/hscaffold/model/module/rule/efficiency/analyst/exception/__init__.py`, `src/hscaffold/model/module/rule/efficiency/analyst/exception/efficiency_analyst_answer_exceptions.py`, `src/hscaffold/model/module/rule/efficiency/ticket/exception/__init__.py`, `src/hscaffold/model/module/rule/efficiency/ticket/exception/ticket_facts_exceptions.py`, `src/hscaffold/model/module/rule/efficiency/ticket/ticket.py`, `src/hscaffold/model/module/ticket/README.md`, `src/hscaffold/model/module/ticket/run/integrator/__init__.py`, `src/hscaffold/model/module/ticket/run/integrator/exception/__init__.py`, `src/hscaffold/model/module/ticket/run/integrator/exception/integrator_answer_exceptions.py`, `src/hscaffold/model/module/ticket/run/integrator/integrator.py`, `src/hscaffold/module/rule/README.md`, `src/hscaffold/module/rule/efficiency/fact/fact.py`, `src/hscaffold/module/rule/efficiency/writing/writing.py`, `src/hscaffold/module/ticket/README.md`, `src/hscaffold/module/ticket/agent/agent.py`, `src/hscaffold/module/ticket/agent/request/__init__.py`, `src/hscaffold/module/ticket/agent/request/request.py`, `src/hscaffold/module/ticket/review/agent/agent.py`, `src/hscaffold/module/ticket/run/integration/integration.py`, `tests/model/module/rule/efficiency/analyst/test_analyst.py`, `tests/model/module/rule/efficiency/ticket/test_ticket.py`, `tests/model/module/ticket/run/integrator/test_integrator.py`, `tests/module/rule/efficiency/epic/writing/helpers.py`, `tests/module/rule/efficiency/epic/writing/test_writing.py`, `tests/module/rule/efficiency/fact/helpers.py`, `tests/module/rule/efficiency/fact/test_journal.py`, `tests/module/rule/efficiency/writing/helpers.py`, `tests/module/rule/efficiency/writing/stand_in_analyst.py`, `tests/module/rule/efficiency/writing/test_writing.py`, `tests/module/ticket/agent/conftest.py`, `tests/module/ticket/agent/request/test_request.py`, `tests/module/ticket/agent/test_agent.py`, `tests/module/ticket/agent/test_untrusted.py`, `tests/module/ticket/review/agent/stand_in_reviewer.py`, `tests/module/ticket/review/agent/test_agent.py`, `tests/module/ticket/review/agent/test_lens.py`, `tests/module/ticket/run/integration/test_document.py`, `tests/module/ticket/run/integration/test_forward.py`, `tests/module/ticket/run/integration/test_integration.py`, `tests/module/ticket/run/integration/test_reading.py`, `tests/module/ticket/run/integration/test_tests_first.py`
- **T9.29** (open): `src/hscaffold/engine/orchestrator/README.md`, `src/hscaffold/engine/orchestrator/run/journal/journal.py`, `src/hscaffold/engine/orchestrator/run/progress/source/journal/journal.py`, `src/hscaffold/model/engine/orchestrator/run/journal/README.md`, `src/hscaffold/model/engine/orchestrator/run/journal/task/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/journal/task/exception/journal_task_exceptions.py`, `src/hscaffold/model/engine/orchestrator/run/journal/task/task.py`, `src/hscaffold/module/ticket/README.md`, `src/hscaffold/module/ticket/run/wave/credit/__init__.py`, `src/hscaffold/module/ticket/run/wave/credit/credit.py`, `src/hscaffold/module/ticket/run/wave/wave.py`, `tests/engine/orchestrator/run/journal/journal/test_credit.py`, `tests/engine/orchestrator/run/progress/source/journal/test_credit.py`, `tests/model/engine/orchestrator/run/journal/task/test_credit.py`, `tests/module/ticket/run/wave/credit/share/limited_tool.py`, `tests/module/ticket/run/wave/credit/share/test_limit.py`, `tests/module/ticket/run/wave/credit/share/test_session.py`, `tests/module/ticket/run/wave/credit/share/test_share.py`, `tests/module/ticket/run/wave/credit/test_credit.py`
- **T9.30** (committed on feature/tickets, not merged): `docs/manual/f07-rules-and-enforcement.md`, `docs/technical/interfaces/ai-tool.md`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/templates/adapter/ai/claude/settings.json`, `src/hscaffold/core/credential/README.md`, `src/hscaffold/core/credential/store.py`, `src/hscaffold/core/terminal/README.md`, `src/hscaffold/core/terminal/progress/report.py`, `src/hscaffold/engine/orchestrator/README.md`, `src/hscaffold/engine/orchestrator/notify/__init__.py`, `src/hscaffold/engine/orchestrator/notify/exception/__init__.py`, `src/hscaffold/engine/orchestrator/notify/exception/notify_errors.py`, `src/hscaffold/engine/orchestrator/notify/ledger/__init__.py`, `src/hscaffold/engine/orchestrator/notify/ledger/ledger.py`, `src/hscaffold/engine/orchestrator/notify/notification/__init__.py`, `src/hscaffold/engine/orchestrator/notify/notification/notification.py`, `src/hscaffold/engine/orchestrator/notify/notify.py`, `src/hscaffold/engine/orchestrator/notify/sink/__init__.py`, `src/hscaffold/engine/orchestrator/notify/sink/command/__init__.py`, `src/hscaffold/engine/orchestrator/notify/sink/command/command.py`, `src/hscaffold/engine/orchestrator/notify/sink/command/run/__init__.py`, `src/hscaffold/engine/orchestrator/notify/sink/command/run/factory/__init__.py`, `src/hscaffold/engine/orchestrator/notify/sink/command/run/factory/factory.py`, `src/hscaffold/engine/orchestrator/notify/sink/command/run/run.py`, `src/hscaffold/engine/orchestrator/notify/sink/sink.py`, `src/hscaffold/engine/orchestrator/notify/sink/webhook/__init__.py`, `src/hscaffold/engine/orchestrator/notify/sink/webhook/webhook.py`, `src/hscaffold/engine/orchestrator/reach/__init__.py`, `src/hscaffold/engine/orchestrator/reach/reach.py`, `src/hscaffold/engine/orchestrator/run/progress/progress.py`, `src/hscaffold/extension/adapter/ai/README.md`, `src/hscaffold/extension/adapter/ai/claude/README.md`, `src/hscaffold/extension/adapter/ai/claude/claude.py`, `src/hscaffold/extension/adapter/ai/claude/hook/mapping.py`, `src/hscaffold/extension/adapter/ai/codex/README.md`, `src/hscaffold/extension/adapter/ai/codex/codex.py`, `src/hscaffold/extension/adapter/ai/gemini/README.md`, `src/hscaffold/extension/adapter/ai/gemini/gemini.py`, `src/hscaffold/extension/adapter/ai/hook.py`, `src/hscaffold/extension/adapter/ai/tool.py`, `src/hscaffold/model/core/config/README.md`, `src/hscaffold/model/core/config/orchestrator/config.py`, `src/hscaffold/model/core/config/orchestrator/notify/__init__.py`, `src/hscaffold/model/core/config/orchestrator/notify/config.py`, `src/hscaffold/model/core/config/orchestrator/notify/enums.py`, `src/hscaffold/model/core/config/orchestrator/notify/exception/__init__.py`, `src/hscaffold/model/core/config/orchestrator/notify/exception/orchestrator_notify_config_exceptions.py`, `src/hscaffold/model/core/config/orchestrator/notify/sink/__init__.py`, `src/hscaffold/model/core/config/orchestrator/notify/sink/config.py`, `src/hscaffold/model/core/config/orchestrator/notify/sink/exception/__init__.py`, `src/hscaffold/model/core/config/orchestrator/notify/sink/exception/notify_sink_config_exceptions.py`, `src/hscaffold/model/engine/orchestrator/README.md`, `src/hscaffold/model/engine/orchestrator/notify/__init__.py`, `src/hscaffold/model/engine/orchestrator/notify/ledger/__init__.py`, `src/hscaffold/model/engine/orchestrator/notify/ledger/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/notify/ledger/exception/notify_ledger_exceptions.py`, `src/hscaffold/model/engine/orchestrator/notify/ledger/ledger.py`, `src/hscaffold/model/engine/orchestrator/notify/notification/__init__.py`, `src/hscaffold/model/engine/orchestrator/notify/notification/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/notify/notification/exception/notification_exceptions.py`, `src/hscaffold/model/engine/orchestrator/notify/notification/notification.py`, `src/hscaffold/model/engine/orchestrator/reach/__init__.py`, `src/hscaffold/model/engine/orchestrator/reach/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/reach/exception/ticket_reach_exceptions.py`, `src/hscaffold/model/engine/orchestrator/reach/reach.py`, `src/hscaffold/model/engine/orchestrator/run/progress/README.md`, `src/hscaffold/model/engine/orchestrator/run/progress/report/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/progress/report/exception/progress_report_exceptions.py`, `src/hscaffold/model/engine/orchestrator/run/progress/report/report.py`, `src/hscaffold/model/extension/adapter/ai/desktop/__init__.py`, `src/hscaffold/model/extension/adapter/ai/desktop/desktop.py`, `src/hscaffold/model/extension/adapter/ai/desktop/exception/__init__.py`, `src/hscaffold/model/extension/adapter/ai/desktop/exception/desktop_profile_exceptions.py`, `src/hscaffold/model/extension/adapter/ai/enums.py`, `src/hscaffold/model/module/rule/README.md`, `src/hscaffold/model/module/rule/hook/enums.py`, `src/hscaffold/model/module/rule/hook/event/event.py`, `src/hscaffold/module/rule/README.md`, `src/hscaffold/module/rule/hook/flow.py`, `src/hscaffold/module/rule/hook/notify/__init__.py`, `src/hscaffold/module/rule/hook/notify/notify.py`, `src/hscaffold/module/ticket/README.md`, `src/hscaffold/module/ticket/notify/__init__.py`, `src/hscaffold/module/ticket/notify/notify.py`, `src/hscaffold/module/ticket/plan/planning.py`, `src/hscaffold/module/ticket/run/run.py`, `tests/contract/ai/catalog/test_lack.py`, `tests/contract/ai/common/test_lack.py`, `tests/contract/ai/desktop/gap_tool.py`, `tests/contract/ai/desktop/helpers.py`, `tests/contract/ai/desktop/test_desktop.py`, `tests/contract/ai/fake/tool.py`, `tests/contract/ai/opencode/test_lacks.py`, `tests/contract/ai/pack/test_lack.py`, `tests/contract/ai/skill/test_lack.py`, `tests/contract/hook/contract.py`, `tests/contract/hook/recording/claude-code.json`, `tests/core/credential/store/test_entry.py`, `tests/core/terminal/progress/report/test_reach.py`, `tests/engine/orchestrator/notify/failing_sink.py`, `tests/engine/orchestrator/notify/ledger/test_ledger.py`, `tests/engine/orchestrator/notify/notification/test_notification.py`, `tests/engine/orchestrator/notify/recording_sink.py`, `tests/engine/orchestrator/notify/sink/command/run/factory/test_factory.py`, `tests/engine/orchestrator/notify/sink/command/run/test_run.py`, `tests/engine/orchestrator/notify/sink/command/test_command.py`, `tests/engine/orchestrator/notify/sink/stand_in_program.py`, `tests/engine/orchestrator/notify/sink/stand_in_server.py`, `tests/engine/orchestrator/notify/sink/test_sink.py`, `tests/engine/orchestrator/notify/sink/webhook/test_webhook.py`, `tests/engine/orchestrator/notify/test_notify.py`, `tests/engine/orchestrator/reach/test_reach.py`, `tests/engine/orchestrator/run/progress/source/journal/test_journal.py`, `tests/engine/orchestrator/run/progress/test_reach.py`, `tests/extension/adapter/ai/antigravity/test_lacks.py`, `tests/extension/adapter/ai/claude/claude/desktop/test_desktop.py`, `tests/extension/adapter/ai/claude/claude/test_tool.py`, `tests/extension/adapter/ai/claude/hook/test_notify.py`, `tests/extension/adapter/ai/codex/desktop/test_desktop.py`, `tests/extension/adapter/ai/codex/test_lacks.py`, `tests/extension/adapter/ai/cursor/test_headless.py`, `tests/extension/adapter/ai/cursor/test_lacks.py`, `tests/extension/adapter/ai/gemini/test_lacks.py`, `tests/extension/adapter/ai/gemini/test_scopes.py`, `tests/extension/adapter/ai/hook/test_mapping.py`, `tests/extension/adapter/ai/hook/test_notify.py`, `tests/extension/adapter/ai/tool/desktop/test_desktop.py`, `tests/extension/adapter/ai/tool/test_lack.py`, `tests/model/core/config/orchestrator/config/test_notify.py`, `tests/model/core/config/orchestrator/notify/sink/test_config.py`, `tests/model/core/config/orchestrator/notify/test_config.py`, `tests/model/core/config/orchestrator/notify/test_enums.py`, `tests/model/engine/orchestrator/notify/ledger/test_ledger.py`, `tests/model/engine/orchestrator/notify/notification/test_notification.py`, `tests/model/engine/orchestrator/reach/test_reach.py`, `tests/model/engine/orchestrator/run/progress/report/test_report.py`, `tests/model/extension/adapter/ai/desktop/test_desktop.py`, `tests/model/extension/adapter/ai/test_enums.py`, `tests/model/module/rule/hook/event/test_event.py`, `tests/model/module/rule/hook/test_enums.py`, `tests/module/lifecycle/doctor/desktop/test_desktop.py`, `tests/module/lifecycle/doctor/layer/test_layer.py`, `tests/module/rule/hook/notify/stand_in_program.py`, `tests/module/rule/hook/notify/test_notify.py`, `tests/module/rule/hook/test_flow.py`, `tests/module/ticket/notify/stand_in_program.py`, `tests/module/ticket/notify/test_notify.py`, `tests/module/ticket/plan/planning/notify/test_notify.py`, `tests/module/ticket/plan/planning/test_notify.py`, `tests/module/ticket/run/run/notify/test_notify.py`

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `docs/technical/interfaces/ai-tool.md` | T9.30 |
| `packaging/README.md` | free |
| `pyproject.toml` | free |
| `src/hscaffold/README.md` | free |
| `src/hscaffold/command/README.md` | free |
| `src/hscaffold/core/README.md` | free |
| `src/hscaffold/engine/README.md` | free |
| `src/hscaffold/extension/README.md` | free |
| `src/hscaffold/extension/adapter/README.md` | free |
| `src/hscaffold/extension/adapter/ai/README.md` | T9.30 |
| `src/hscaffold/extension/adapter/capture/README.md` | free |
| `src/hscaffold/extension/adapter/git/README.md` | free |
| `src/hscaffold/extension/adapter/pm/README.md` | free |
| `src/hscaffold/extension/pack/README.md` | free |
| `src/hscaffold/model/README.md` | free |
| `src/hscaffold/model/engine/orchestrator/README.md` | T9.30 |
| `src/hscaffold/model/module/setup/README.md` | T9.22 |
| `src/hscaffold/model/module/spec/README.md` | T9.22 |
| `src/hscaffold/module/README.md` | free |
| `src/hscaffold/module/spec/README.md` | T9.22 |
| `uv.lock` | free |

The other 17 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/engine/managed/generation/scan, src/hscaffold/extension/adapter/ai/antigravity/antigravity.py, src/hscaffold/extension/adapter/ai/claude/claude.py, src/hscaffold/extension/adapter/ai/codex/codex.py, src/hscaffold/extension/adapter/ai/cursor/cursor.py, src/hscaffold/extension/adapter/ai/gemini/gemini.py, src/hscaffold/extension/adapter/ai/opencode/opencode.py, src/hscaffold/extension/registry/source/manifest, src/hscaffold/model/extension/registry/source/enums.py, tests/extension/registry/source/manifest). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

- None: every such folder holds fewer than 4 Python files.

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T9.39

Commits on `origin/develop`: `9b01d92d6` T9.39: MCP and settings files merged key by key, TOML included, and MCP servers checked.

- `hscaffold.engine.managed.drift.drift`: class `DriftCheck(TerminalView[DriftReport])`
  - `NO_DRIFT: ClassVar[str]`
  - `REASONS: ClassVar[Dict[DriftState, str]]`
  - `FIXES: ClassVar[Dict[DriftState, str]]`
  - `def __init__(self, root: Path, expected: Mapping[str, str], console: Optional[TerminalConsole]=None, text_file: Optional[TextFile]=None, keys: Optional[Mapping[str, Sequence[ManagedKey]]]=None, key_files: Optional[KeyManagedFile]=None, logger: Optional[Logger]=None) -> None`
  - `def check(self) -> DriftReport`
  - `def display(self, report: DriftReport) -> None`
- `hscaffold.engine.managed.exception`: re-exports `SEGenerationError`, `SEGenerationFileUnwritable`, `SEGenerationPackClash`, `SEGenerationPackFolderClash`, `SEGenerationPackOutsideFolders`, `SEManifestFileError`, `SEManifestFileMissing`, `SEManifestFileUnparsable`, `SEManifestFileUnreadable`, `SEManifestFileUnwritable`, `SESettingsFileError`, `SESettingsFileUnparsable`, `SESettingsFileUnreadable`, `SESettingsFileUnsupported`, `SESettingsFileUnwritable`, `SESettingsSpecUnreadable`, `SETemplateError`, `SETemplateNotFound`, `SETemplateVariableInvalid`, `SETemplateVariableMissing`
- `hscaffold.engine.managed.exception.settings_file_errors`: class `SESettingsFileError(SEError)`; class `SESettingsFileUnparsable(SESettingsFileError)`; class `SESettingsFileUnreadable(SESettingsFileError)`; class `SESettingsFileUnwritable(SESettingsFileError)`; class `SESettingsFileUnsupported(SESettingsFileError)`; class `SESettingsSpecUnreadable(SESettingsFileError)`
- `hscaffold.engine.managed.file.key.key`: class `KeyManagedFile`
  - `SECTION: ClassVar[str]`
  - `def __init__(self, json_file: Optional[SettingsFile]=None, toml_file: Optional[TomlSettingsFile]=None, app_config: Optional[AppConfigFile]=None, logger: Optional[Logger]=None) -> None`
  - `def specs(self) -> List[SettingsSpec]`
  - `def spec(self, path: str) -> Optional[SettingsSpec]`
  - `def handler(self, path: str) -> SettingsFile`
  - `def part(self, path: str, content: bytes) -> SettingsPart`
  - `def keys(self, part: SettingsPart) -> List[ManagedKey]`
  - `def digest(self, part: SettingsPart) -> str`
  - `def write(self, root: Path, part: SettingsPart) -> bool`
  - `def drift(self, root: Path, path: str, keys: Sequence[ManagedKey]) -> DriftReport`
  - `def uninstall(self, root: Path, path: str, keys: Sequence[ManagedKey]) -> bool`
- `hscaffold.engine.managed.file.settings.settings`: class `SettingsFile`
  - `INDENT: ClassVar[int]`
  - `def __init__(self, text_file: Optional[TextFile]=None, logger: Optional[Logger]=None) -> None`
  - `def differences(self, current: Dict[str, JsonValue], harness: Dict[str, JsonValue]) -> List[str]`
  - `def to_text(self, data: Dict[str, JsonValue]) -> str`
  - `def digest(self, harness: Dict[str, JsonValue]) -> str`
  - `def upgrade(self, path: Path, harness: Dict[str, JsonValue]) -> bool`
  - `def uninstall(self, path: Path, harness: Dict[str, JsonValue]) -> bool`
  - `def key_report(self, root: Path, path: str, harness: Dict[str, JsonValue]) -> DriftReport`
  - `def parse(self, path: str, text: str) -> SettingsPart`
  - `def managed_keys(self, harness: Dict[str, JsonValue]) -> List[ManagedKey]`
  - `def changed_keys(self, current: Dict[str, JsonValue], keys: Sequence[ManagedKey]) -> List[str]`
  - `def key_drift(self, root: Path, path: str, keys: Sequence[ManagedKey]) -> DriftReport`
  - `def remove_keys(self, path: Path, keys: Sequence[ManagedKey]) -> bool`
- `hscaffold.engine.managed.file.toml.toml`: class `TomlSettingsFile(SettingsFile)`
  - `def __init__(self, text_file: Optional[TextFile]=None, logger: Optional[Logger]=None) -> None`
  - `def to_text(self, data: Dict[str, JsonValue]) -> str`
- `hscaffold.engine.managed.generation.generation`: class `Generation`
  - `ROOT: ClassVar[str]`
  - `def __init__(self, scope_root: Path, scope: AiToolScope, engine_version: str, scan: Optional[SafetyScan]=None, key_files: Optional[KeyManagedFile]=None, mcp_check: Optional[McpServerCheck]=None, logger: Optional[Logger]=None) -> None`
  - `def generate(self, files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`
- `hscaffold.engine.managed.generation.scan.mcp.answer.answer`: class `McpAnswerFile`
  - `FOLDER_NAME: ClassVar[str]`
  - `FILE_NAME: ClassVar[str]`
  - `KEY: ClassVar[str]`
  - `def __init__(self, text_file: Optional[TextFile]=None, logger: Optional[Logger]=None) -> None`
  - `def location(self, root: Path) -> Path`
  - `def read(self, root: Path) -> List[McpAnswerRecord]`
  - `def save(self, root: Path, records: Sequence[McpAnswerRecord]) -> None`
  - `def answered(self, records: Sequence[McpAnswerRecord], digest: str, finding: McpFinding) -> Optional[McpAnswer]`
- `hscaffold.engine.managed.generation.scan.mcp.exception`: re-exports `SEMcpAnswerFileUnreadable`, `SEMcpAnswerFileUnwritable`, `SEMcpServerCredentialRefused`, `SEMcpServerError`, `SEMcpServerFileUnparsable`
- `hscaffold.engine.managed.generation.scan.mcp.exception.mcp_server_errors`: class `SEMcpServerError(SEError)`; class `SEMcpAnswerFileUnreadable(SEMcpServerError)`; class `SEMcpAnswerFileUnwritable(SEMcpServerError)`; class `SEMcpServerCredentialRefused(SEMcpServerError)`; class `SEMcpServerFileUnparsable(SEMcpServerError)`
- `hscaffold.engine.managed.generation.scan.mcp.mcp`: class `McpServerCheck(TerminalView[McpServer])`
  - `SECTION: ClassVar[str]`
  - `ANSWER_FROM: ClassVar[str]`
  - `QUESTION: ClassVar[str]`
  - `CONFIRM: ClassVar[str]`
  - `LABELS: ClassVar[Dict[McpAnswer, str]]`
  - `BOOLEAN_OPTIONS: ClassVar[Tuple[str, ...]]`
  - `PACKAGE_OPTIONS: ClassVar[Tuple[str, ...]]`
  - `EXACT_VERSION: ClassVar[str]`
  - `VERSION_SUFFIX: ClassVar[str]`
  - `def __init__(self, console: Optional[TerminalConsole]=None, scan: Optional[SafetyScan]=None, key_files: Optional[KeyManagedFile]=None, answers: Optional[McpAnswerFile]=None, app_config: Optional[AppConfigFile]=None, logger: Optional[Logger]=None) -> None`
  - `def servers(self, path: str, text: str, owner: McpServerOwner) -> List[McpServer]`
  - `def check(self, server: McpServer) -> List[McpFinding]`
  - `def digest(self, server: McpServer) -> str`
  - `def tool_list(self, server: McpServer) -> McpToolList`
  - `def display(self, server: McpServer) -> None`
  - `def review(self, root: Path, files: Sequence[Tuple[ManagedFile, bytes]]) -> List[Tuple[ManagedFile, bytes]]`
  - `def review_team(self, root: Path, paths: Sequence[str]) -> List[McpFinding]`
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
  - `KEY_MANAGED_PATHS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]]`
  - `INSTRUCTION_PATHS: ClassVar[Tuple[str, ...]]`
  - `POLICY_TEMPLATE: ClassVar[str]`
  - `POLICY_TEMPLATE_FILE: ClassVar[str]`
  - `POLICY_PATH: ClassVar[str]`
  - `FORBIDDEN_ACTIONS: ClassVar[Tuple[str, ...]]`
  - `EXEC_COMMAND: ClassVar[str]`
  - `MODEL_OPTION: ClassVar[str]`
  - `SANDBOX_OPTION: ClassVar[str]`
- … 253 more line(s) left out: read the files above.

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
- `hscaffold.extension.registry.source.exception`: re-exports `SEPackSourceCredentialError`, `SEPackSourceEngineRangeError`, `SEPackSourceError`, `SEPackSourceIndexError`, `SEPackSourceIndexMissingError`, `SEPackSourceIndexNameError`, `SEPackSourceIndexUnsignedError`, `SEPackSourceLockError`, `SEPackSourceManifestError`, `SEPackSourceNotNeutralError`, `SEPackSourceReadError`, `SEPackSourceSignatureError`, `SEPackSourceUnreachableError`, `SEPackSourceUnsignedError`, `SEPackSourceWithdrawnError`, `SEPackSourceWriteError`
- `hscaffold.extension.registry.source.exception.pack_source_errors`: class `SEPackSourceError(SEError)`; class `SEPackSourceCredentialError(SEPackSourceError)`; class `SEPackSourceEngineRangeError(SEPackSourceError)`; class `SEPackSourceIndexError(SEPackSourceError)`; class `SEPackSourceIndexMissingError(SEPackSourceError)`; class `SEPackSourceIndexNameError(SEPackSourceError)`; class `SEPackSourceIndexUnsignedError(SEPackSourceError)`; class `SEPackSourceLockError(SEPackSourceError)`; class `SEPackSourceManifestError(SEPackSourceError)`; class `SEPackSourceNotNeutralError(SEPackSourceError)`; class `SEPackSourceReadError(SEPackSourceError)`; class `SEPackSourceSignatureError(SEPackSourceError)`; class `SEPackSourceUnreachableError(SEPackSourceError)`; class `SEPackSourceUnsignedError(SEPackSourceError)`; class `SEPackSourceWithdrawnError(SEPackSourceError)`; class `SEPackSourceWriteError(SEPackSourceError)`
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
- `hscaffold.model.extension.registry.source.manifest.exception`: re-exports `SEInvalidPackManifestException`, `SEPackManifestInvalidEngine`, `SEPackManifestInvalidHomepage`, `SEPackManifestInvalidKind`, `SEPackManifestInvalidLicence`, `SEPackManifestInvalidName`
- `hscaffold.model.extension.registry.source.manifest.exception.pack_manifest_exceptions`: class `SEInvalidPackManifestException(SEInvalidModelException)`; class `SEPackManifestInvalidEngine(SEInvalidPackManifestException)`; class `SEPackManifestInvalidHomepage(SEInvalidPackManifestException)`; class `SEPackManifestInvalidKind(SEInvalidPackManifestException)`; class `SEPackManifestInvalidLicence(SEInvalidPackManifestException)`; class `SEPackManifestInvalidName(SEInvalidPackManifestException)`
- `hscaffold.model.extension.registry.source.manifest.manifest`: class `PackManifest(BaseModel)`
  - `FILE_NAME: ClassVar[str]`
  - `NAME_PATTERN: ClassVar[str]`
  - `kind: PackKind`
  - `name: str`
  - `engine: str`
  - `licence: Optional[str]`
  - `homepage: Optional[str]`
  - `def engine_range(self) -> EngineRange`
- `hscaffold.model.extension.registry.source.pin.exception`: re-exports `SEInvalidPackPinException`, `SEPackPinInvalidEngine`, `SEPackPinInvalidHash`, `SEPackPinInvalidIndex`, `SEPackPinInvalidKind`, `SEPackPinInvalidLicence`, `SEPackPinInvalidName`, `SEPackPinInvalidPrevious`, `SEPackPinInvalidSignature`, `SEPackPinInvalidSource`, `SEPackPinInvalidVersion`
- `hscaffold.model.extension.registry.source.pin.exception.pack_pin_exceptions`: class `SEInvalidPackPinException(SEInvalidModelException)`; class `SEPackPinInvalidEngine(SEInvalidPackPinException)`; class `SEPackPinInvalidHash(SEInvalidPackPinException)`; class `SEPackPinInvalidIndex(SEInvalidPackPinException)`; class `SEPackPinInvalidKind(SEInvalidPackPinException)`; class `SEPackPinInvalidLicence(SEInvalidPackPinException)`; class `SEPackPinInvalidName(SEInvalidPackPinException)`; class `SEPackPinInvalidPrevious(SEInvalidPackPinException)`; class `SEPackPinInvalidSignature(SEInvalidPackPinException)`; class `SEPackPinInvalidSource(SEInvalidPackPinException)`; class `SEPackPinInvalidVersion(SEInvalidPackPinException)`
- `hscaffold.model.extension.registry.source.pin.pin`: class `PackPin(BaseModel)`
  - `UNSIGNED: ClassVar[str]`
  - `NAME_PATTERN: ClassVar[str]`
  - `VERSION_PATTERN: ClassVar[str]`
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
  - `@property def signed(self) -> bool`
- `hscaffold.model.extension.registry.source.preview.exception`: re-exports `SEInvalidPackPreviewException`, `SEPackPreviewInvalidCheckout`, `SEPackPreviewInvalidFiles`, `SEPackPreviewInvalidHomepage`, `SEPackPreviewInvalidLicenceChanged`, `SEPackPreviewInvalidPin`, `SEPackPreviewInvalidPreviousLicence`
- `hscaffold.model.extension.registry.source.preview.exception.pack_preview_exceptions`: class `SEInvalidPackPreviewException(SEInvalidModelException)`; class `SEPackPreviewInvalidCheckout(SEInvalidPackPreviewException)`; class `SEPackPreviewInvalidFiles(SEInvalidPackPreviewException)`; class `SEPackPreviewInvalidHomepage(SEInvalidPackPreviewException)`; class `SEPackPreviewInvalidLicenceChanged(SEInvalidPackPreviewException)`; class `SEPackPreviewInvalidPin(SEInvalidPackPreviewException)`; class `SEPackPreviewInvalidPreviousLicence(SEInvalidPackPreviewException)`
- `hscaffold.model.extension.registry.source.preview.preview`: class `PackPreview(BaseModel)`
  - `NOT_STATED: ClassVar[str]`
  - `pin: PackPin`
  - `files: List[str]`
  - `checkout: Path`
  - `homepage: Optional[str]`
  - `previous_licence: Optional[str]`
  - `licence_changed: bool`
  - `def terms(self) -> List[str]`
- `hscaffold.module.lifecycle.doctor.doctor`: class `Doctor(LifecycleFlow)`
- … 36 more line(s) left out: read the files above.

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
  - `def __init__(self, root: Path, packs: Optional[AgentPackFile]=None, source: Optional[PackSource]=None, store: Optional[PackStore]=None, logger: Optional[Logger]=None) -> None`
  - `def pinned(self) -> List[AgentPack]`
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
  - `def __init__(self, executable: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def rule_layout(self) -> Optional[RuleLayout]`
  - `def instruction_reader(self) -> Optional[InstructionReader]`
  - `def hook_mapping(self) -> Optional[HookMapping]`
  - `def templates(self) -> List[Template]`
  - `def settings_problems(self, settings: Dict[str, JsonValue]) -> List[str]`
  - `def finish_file(self, spec: FileSpec, text: str) -> str`
  - `def scope_folder(self, scope: AiToolScope, project_root: Path, home_root: Path) -> Path`
  - `def file_in_force(self, kind: FileKind, name: str, project_root: Path, home_root: Path) -> Optional[Path]`
- `hscaffold.extension.adapter.ai.codex.codex`: class `CodexAdapter(AiToolAdapter[CodexOutputReader])`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `EXECUTABLE: ClassVar[str]`
  - `CATALOG_PROVIDER: ClassVar[Optional[str]]`
- … 294 more line(s) left out: read the files above.
