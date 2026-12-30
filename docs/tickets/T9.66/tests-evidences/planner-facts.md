# 🧭 Planner facts: T9.66

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `017b7a0bd` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T9.24** (open): `.github/workflows/README.md`, `.github/workflows/package-pypi.yml`, `.github/workflows/release.yml`, `packaging/pypi/index.py`, `pyproject.toml`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/app.yaml`, `src/hscaffold/core/http/README.md`, `src/hscaffold/core/http/__init__.py`, `src/hscaffold/core/http/exception/__init__.py`, `src/hscaffold/core/http/exception/http_errors.py`, `src/hscaffold/core/http/exchange/__init__.py`, `src/hscaffold/core/http/exchange/exchange.py`, `src/hscaffold/core/http/exchange/factory/__init__.py`, `src/hscaffold/core/http/exchange/factory/factory.py`, `src/hscaffold/core/http/exchange/filter/__init__.py`, `src/hscaffold/core/http/exchange/filter/filter.py`, `src/hscaffold/extension/adapter/http/client.py`, `src/hscaffold/extension/adapter/http/guard.py`, `src/hscaffold/model/core/http/README.md`, `src/hscaffold/model/core/http/__init__.py`, `src/hscaffold/model/core/http/enums.py`, `src/hscaffold/model/core/http/request/__init__.py`, `src/hscaffold/model/core/http/request/exception/__init__.py`, `src/hscaffold/model/core/http/request/exception/http_request_exceptions.py`, `src/hscaffold/model/core/http/request/request.py`, `src/hscaffold/model/extension/adapter/git/exception/git_host_errors.py`, `src/hscaffold/model/extension/adapter/pm/README.md`, `src/hscaffold/model/extension/adapter/pm/exception/project_tool_errors.py`, `src/hscaffold/module/adoption/README.md`, `src/hscaffold/module/adoption/pipeline/step/step.py`, `src/hscaffold/module/adoption/screen/application/application.py`, `src/hscaffold/module/adoption/screen/link/link.py`, `src/hscaffold/module/adoption/screen/step/step.py`, `src/hscaffold/module/board/README.md`, `src/hscaffold/module/board/sync/sync.py`, `src/hscaffold/module/board/view/view.py`, `src/hscaffold/module/lifecycle/README.md`, `src/hscaffold/module/lifecycle/doctor/doctor.py`, `src/hscaffold/module/qa/README.md`, `src/hscaffold/module/qa/replay/replay.py`, `src/hscaffold/module/qa/report/run/run.py`, `src/hscaffold/module/ticket/README.md`, `src/hscaffold/module/ticket/group/planning/planning.py`, `src/hscaffold/module/ticket/group/run/run.py`, `src/hscaffold/module/ticket/plan/planning.py`, `src/hscaffold/module/ticket/start/rule/rule.py`, `src/hscaffold/module/ticket/start/rule/team/team.py`, `tests/core/call/policy/test_file.py`, `tests/core/http/exception/test_http_errors.py`, `tests/core/http/exchange/exchange/stand_in_server.py`, `tests/core/http/exchange/exchange/test_answer.py`, `tests/core/http/exchange/exchange/test_concurrency.py`, `tests/core/http/exchange/exchange/test_failure.py`, `tests/core/http/exchange/exchange/test_secret.py`, `tests/core/http/exchange/factory/test_factory.py`, `tests/extension/adapter/http/sample_client.py`, `tests/extension/adapter/http/scripted_server.py`, `tests/extension/adapter/http/test_client.py`, `tests/extension/adapter/http/test_guard.py`, `tests/model/core/http/request/test_request.py`, `tests/model/core/http/test_enums.py`, `tests/model/extension/adapter/git/exception/test_git_host_errors.py`, `tests/model/extension/adapter/pm/exception/test_project_tool_errors.py`, `tests/module/adoption/screen/application/helpers.py`, `tests/module/adoption/screen/application/test_application.py`, `tests/module/adoption/screen/link/stand_in_site.py`, `tests/module/adoption/screen/link/test_link.py`, `tests/packaging/pypi/index/stand_in_index.py`, `tests/packaging/pypi/index/test_index.py`, `tests/packaging/pypi/test_workflow.py`, `tests/packaging/release/workflow/test_publish.py`, `uv.lock`
- **T9.44** (open): `docs/technical/interfaces/ai-tool.md`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/app.yaml`, `src/hscaffold/conf/templates/adapter/ai/antigravity/agents/implementer.md`, `src/hscaffold/conf/templates/adapter/ai/antigravity/agents/planner.md`, `src/hscaffold/conf/templates/adapter/ai/antigravity/skills/hscaffold/SKILL.md`, `src/hscaffold/conf/templates/adapter/ai/antigravity/skills/rule-add/SKILL.md`, `src/hscaffold/conf/templates/adapter/ai/antigravity/skills/ticket-plan/SKILL.md`, `src/hscaffold/conf/templates/adapter/ai/antigravity/skills/ticket-run/SKILL.md`, `src/hscaffold/conf/templates/adapter/ai/claude/agents/doc-writer.md`, `src/hscaffold/conf/templates/adapter/ai/claude/agents/efficiency-analyst.md`, `src/hscaffold/conf/templates/adapter/ai/claude/agents/explainer.md`, `src/hscaffold/conf/templates/adapter/ai/claude/agents/frontend-implementer.md`, `src/hscaffold/conf/templates/adapter/ai/claude/agents/implementer.md`, `src/hscaffold/conf/templates/adapter/ai/claude/agents/integrator.md`, `src/hscaffold/conf/templates/adapter/ai/claude/agents/planner.md`, `src/hscaffold/conf/templates/adapter/ai/claude/agents/reviewer.md`, `src/hscaffold/conf/templates/adapter/ai/claude/agents/runner.md`, `src/hscaffold/conf/templates/adapter/ai/claude/agents/scribe.md`, `src/hscaffold/conf/templates/adapter/ai/claude/agents/test-writer.md`, `src/hscaffold/conf/templates/adapter/ai/claude/agents/ticket-writer.md`, `src/hscaffold/conf/templates/adapter/ai/claude/agents/verifier.md`, `src/hscaffold/conf/templates/adapter/ai/claude/skills/board.md`, `src/hscaffold/conf/templates/adapter/ai/claude/skills/interview.md`, `src/hscaffold/conf/templates/adapter/ai/claude/skills/release.md`, `src/hscaffold/conf/templates/adapter/ai/claude/skills/rule-add.md`, `src/hscaffold/conf/templates/adapter/ai/codex/agents/doc-writer.toml`, `src/hscaffold/conf/templates/adapter/ai/codex/agents/efficiency-analyst.toml`, `src/hscaffold/conf/templates/adapter/ai/codex/agents/explainer.toml`, `src/hscaffold/conf/templates/adapter/ai/codex/agents/frontend-implementer.toml`, `src/hscaffold/conf/templates/adapter/ai/codex/agents/implementer.toml`, `src/hscaffold/conf/templates/adapter/ai/codex/agents/integrator.toml`, `src/hscaffold/conf/templates/adapter/ai/codex/agents/planner.toml`, `src/hscaffold/conf/templates/adapter/ai/codex/agents/reviewer.toml`, `src/hscaffold/conf/templates/adapter/ai/codex/agents/runner.toml`, `src/hscaffold/conf/templates/adapter/ai/codex/agents/scribe.toml`, `src/hscaffold/conf/templates/adapter/ai/codex/agents/test-writer.toml`, `src/hscaffold/conf/templates/adapter/ai/codex/agents/ticket-writer.toml`, `src/hscaffold/conf/templates/adapter/ai/codex/agents/verifier.toml`, `src/hscaffold/conf/templates/adapter/ai/codex/policy.yaml`, `src/hscaffold/conf/templates/adapter/ai/codex/skills/board/SKILL.md`, `src/hscaffold/conf/templates/adapter/ai/codex/skills/interview/SKILL.md`, `src/hscaffold/conf/templates/adapter/ai/codex/skills/release/SKILL.md`, `src/hscaffold/conf/templates/adapter/ai/codex/skills/rule-add/SKILL.md`, `src/hscaffold/conf/templates/adapter/ai/command/board-branches.md`, `src/hscaffold/conf/templates/adapter/ai/command/board-create.md`, `src/hscaffold/conf/templates/adapter/ai/command/board-prune.md`, `src/hscaffold/conf/templates/adapter/ai/command/board-publish.md`, `src/hscaffold/conf/templates/adapter/ai/command/board-release.md`, `src/hscaffold/conf/templates/adapter/ai/command/board-show.md`, `src/hscaffold/conf/templates/adapter/ai/command/claim-handover.md`, `src/hscaffold/conf/templates/adapter/ai/command/claim-idle.md`, `src/hscaffold/conf/templates/adapter/ai/command/claim-release.md`, `src/hscaffold/conf/templates/adapter/ai/command/claim-take.md`, `src/hscaffold/conf/templates/adapter/ai/command/tickets-approve.md`, `src/hscaffold/conf/templates/adapter/ai/command/tickets-open.md`, `src/hscaffold/conf/templates/adapter/ai/command/tickets-plan.md`, `src/hscaffold/conf/templates/adapter/ai/command/tickets-run.md`, `src/hscaffold/conf/templates/adapter/ai/common/skills/board/SKILL.md`, `src/hscaffold/conf/templates/adapter/ai/common/skills/hscaffold/SKILL.md`, `src/hscaffold/conf/templates/adapter/ai/common/skills/interview/SKILL.md`, `src/hscaffold/conf/templates/adapter/ai/common/skills/release/SKILL.md`, `src/hscaffold/conf/templates/adapter/ai/common/skills/ticket-plan/SKILL.md`, `src/hscaffold/conf/templates/adapter/ai/common/skills/ticket-run/SKILL.md`, `src/hscaffold/conf/templates/adapter/ai/cursor/cursor/agents/implementer.md`, `src/hscaffold/conf/templates/adapter/ai/cursor/cursor/agents/planner.md`, `src/hscaffold/conf/templates/adapter/ai/cursor/cursor/skills/hscaffold/SKILL.md`, `src/hscaffold/conf/templates/adapter/ai/cursor/cursor/skills/interview/SKILL.md`, `src/hscaffold/conf/templates/adapter/ai/cursor/cursor/skills/rule-add/SKILL.md`, `src/hscaffold/conf/templates/adapter/ai/cursor/grok/skills/hscaffold/SKILL.md`, `src/hscaffold/conf/templates/adapter/ai/cursor/grok/skills/interview/SKILL.md`, `src/hscaffold/conf/templates/adapter/ai/cursor/grok/skills/rule-add/SKILL.md`, `src/hscaffold/conf/templates/adapter/ai/gemini/agents/implementer.md`, `src/hscaffold/conf/templates/adapter/ai/gemini/agents/planner.md`, `src/hscaffold/conf/templates/adapter/ai/gemini/skills/hscaffold/SKILL.md`, `src/hscaffold/conf/templates/adapter/ai/gemini/skills/interview/SKILL.md`, `src/hscaffold/conf/templates/adapter/ai/gemini/skills/rule-add/SKILL.md`, `src/hscaffold/conf/templates/adapter/ai/opencode/agent/implementer.md`, `src/hscaffold/conf/templates/adapter/ai/opencode/agent/planner.md`, `src/hscaffold/conf/templates/agent/doc-writer.md`, `src/hscaffold/conf/templates/agent/explainer.md`, `src/hscaffold/conf/templates/agent/frontend-implementer.md`, `src/hscaffold/conf/templates/agent/implementer.md`, `src/hscaffold/conf/templates/agent/planner.md`, `src/hscaffold/conf/templates/agent/reviewer.md`, `src/hscaffold/conf/templates/agent/test-writer.md`, `src/hscaffold/conf/templates/skill/board/SKILL.md`, `src/hscaffold/conf/templates/skill/hscaffold/SKILL.md`, `src/hscaffold/conf/templates/skill/interview/SKILL.md`, `src/hscaffold/conf/templates/skill/release/SKILL.md`, `src/hscaffold/conf/templates/skill/rule-add/SKILL.md`, `src/hscaffold/conf/templates/skill/ticket-plan/SKILL.md`, `src/hscaffold/conf/templates/skill/ticket-run/SKILL.md`, `src/hscaffold/core/agent/README.md`, `src/hscaffold/core/agent/__init__.py`, `src/hscaffold/core/agent/exception/__init__.py`, `src/hscaffold/core/agent/exception/agent_pack_errors.py`, `src/hscaffold/core/agent/pack/__init__.py`, `src/hscaffold/core/agent/pack/pack.py`, `src/hscaffold/core/skill/README.md`, `src/hscaffold/core/skill/exception/__init__.py`, `src/hscaffold/core/skill/exception/skill_errors.py`, `src/hscaffold/core/skill/pack/__init__.py`, `src/hscaffold/core/skill/pack/pack.py`, `src/hscaffold/engine/managed/README.md`, `src/hscaffold/engine/managed/agent/__init__.py`, `src/hscaffold/engine/managed/agent/agent.py`, `src/hscaffold/engine/managed/override/neutral/__init__.py`, `src/hscaffold/engine/managed/override/neutral/neutral.py`, `src/hscaffold/engine/managed/override/override.py`, `src/hscaffold/engine/managed/render/__init__.py`, `src/hscaffold/engine/managed/render/render.py`, `src/hscaffold/extension/adapter/ai/README.md`, `src/hscaffold/extension/adapter/ai/antigravity/README.md`, `src/hscaffold/extension/adapter/ai/antigravity/antigravity.py`, `src/hscaffold/extension/adapter/ai/claude/README.md`, `src/hscaffold/extension/adapter/ai/claude/claude.py`, `src/hscaffold/extension/adapter/ai/codex/README.md`, `src/hscaffold/extension/adapter/ai/codex/codex.py`, `src/hscaffold/extension/adapter/ai/common/README.md`, `src/hscaffold/extension/adapter/ai/common/md.py`, `src/hscaffold/extension/adapter/ai/cursor/README.md`, `src/hscaffold/extension/adapter/ai/cursor/cursor.py`, `src/hscaffold/extension/adapter/ai/gemini/README.md`, `src/hscaffold/extension/adapter/ai/gemini/gemini.py`, `src/hscaffold/extension/adapter/ai/opencode/README.md`, `src/hscaffold/extension/adapter/ai/opencode/opencode.py`, `src/hscaffold/extension/adapter/ai/tool.py`, `src/hscaffold/model/core/agent/README.md`, `src/hscaffold/model/core/agent/__init__.py`, `src/hscaffold/model/core/agent/definition/__init__.py`, `src/hscaffold/model/core/agent/definition/definition.py`, `src/hscaffold/model/core/agent/definition/exception/__init__.py`, `src/hscaffold/model/core/agent/definition/exception/agent_definition_exceptions.py`, `src/hscaffold/model/core/agent/pack/__init__.py`, `src/hscaffold/model/core/agent/pack/exception/__init__.py`, `src/hscaffold/model/core/agent/pack/exception/agent_pack_exceptions.py`, `src/hscaffold/model/core/agent/pack/pack.py`, `src/hscaffold/model/core/skill/README.md`, `src/hscaffold/model/core/skill/command/command.py`, `src/hscaffold/model/core/skill/command/exception/__init__.py`, `src/hscaffold/model/core/skill/command/exception/harness_command_exceptions.py`, `src/hscaffold/model/core/skill/definition/__init__.py`, `src/hscaffold/model/core/skill/definition/definition.py`, `src/hscaffold/model/core/skill/definition/exception/__init__.py`, `src/hscaffold/model/core/skill/definition/exception/skill_definition_exceptions.py`, `src/hscaffold/model/extension/adapter/ai/enums.py`, `src/hscaffold/module/lifecycle/README.md`, `src/hscaffold/module/lifecycle/upgrade/render/render.py`, `src/hscaffold/module/setup/README.md`, `src/hscaffold/module/setup/generation/step/file/file.py`, `tests/contract/ai/common/test_lack.py`, `tests/contract/ai/common/test_skill.py`, `tests/contract/ai/opencode/template/test_catalog.py`, `tests/contract/ai/opencode/test_lacks.py`, `tests/contract/ai/pack/neutral/test_agent.py`, `tests/contract/ai/pack/neutral/test_kind.py`, `tests/contract/ai/pack/neutral/test_override.py`, `tests/contract/ai/pack/neutral/test_pin.py`, `tests/contract/ai/pack/neutral/test_skill.py`, `tests/contract/ai/pack/test_rendering.py`, `tests/contract/ai/skill/test_template.py`, `tests/core/agent/exception/test_agent_pack_errors.py`, `tests/core/agent/pack/test_pack.py`, `tests/core/skill/exception/test_skill_errors.py`, `tests/core/skill/pack/test_pack.py`, `tests/engine/managed/agent/test_agent.py`, `tests/engine/managed/override/neutral/test_neutral.py`, `tests/engine/managed/override/override/neutral/test_target.py`, `tests/engine/managed/render/test_render.py`, `tests/extension/adapter/ai/antigravity/test_files.py`, `tests/extension/adapter/ai/antigravity/test_lacks.py`, `tests/extension/adapter/ai/codex/test_files.py`, `tests/extension/adapter/ai/codex/test_lacks.py`, `tests/extension/adapter/ai/cursor/test_files.py`, `tests/extension/adapter/ai/cursor/test_lacks.py`, `tests/extension/adapter/ai/gemini/test_files.py`, `tests/extension/adapter/ai/gemini/test_lacks.py`, `tests/extension/adapter/ai/test_tool.py`, `tests/extension/adapter/ai/tool/agent/pack_ai_tool.py`, `tests/extension/adapter/ai/tool/agent/test_agent.py`, `tests/extension/adapter/ai/tool/skill/test_skill.py`, `tests/model/core/agent/definition/exception/test_agent_definition_exceptions.py`, `tests/model/core/agent/definition/test_definition.py`, `tests/model/core/agent/pack/exception/test_agent_pack_exceptions.py`, `tests/model/core/agent/pack/test_pack.py`, `tests/model/core/skill/command/test_command.py`, `tests/model/core/skill/definition/exception/test_skill_definition_exceptions.py`, `tests/model/core/skill/definition/test_definition.py`, `tests/model/extension/adapter/ai/test_enums.py`, `tests/module/lifecycle/upgrade/render/test_neutral.py`, `tests/module/lifecycle/upgrade/render/test_scope_render.py`, `tests/module/setup/generation/step/file/neutral/test_neutral.py`
- **T9.54** (open): `docs/manual/f05-tickets.md`, `docs/specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md`, `docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md`, `docs/technical/parity.md`, `src/hscaffold/command/README.md`, `src/hscaffold/command/ticket/ticket.py`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/app.yaml`, `src/hscaffold/core/terminal/README.md`, `src/hscaffold/core/terminal/progress/report.py`, `src/hscaffold/engine/orchestrator/README.md`, `src/hscaffold/engine/orchestrator/limit/gate.py`, `src/hscaffold/engine/orchestrator/limit/machine/meter.py`, `src/hscaffold/engine/orchestrator/run/journal/journal.py`, `src/hscaffold/engine/orchestrator/run/progress/entry/__init__.py`, `src/hscaffold/engine/orchestrator/run/progress/entry/entry.py`, `src/hscaffold/engine/orchestrator/run/progress/exception/__init__.py`, `src/hscaffold/engine/orchestrator/run/progress/exception/progress_errors.py`, `src/hscaffold/engine/orchestrator/run/progress/pull/__init__.py`, `src/hscaffold/engine/orchestrator/run/progress/pull/pull.py`, `src/hscaffold/engine/orchestrator/run/progress/pull/source/__init__.py`, `src/hscaffold/engine/orchestrator/run/progress/pull/source/source.py`, `src/hscaffold/engine/orchestrator/run/progress/session/__init__.py`, `src/hscaffold/engine/orchestrator/run/progress/session/session.py`, `src/hscaffold/engine/orchestrator/run/progress/source/journal/__init__.py`, `src/hscaffold/engine/orchestrator/run/progress/source/journal/journal.py`, `src/hscaffold/engine/orchestrator/run/progress/timeline/__init__.py`, `src/hscaffold/engine/orchestrator/run/progress/timeline/timeline.py`, `src/hscaffold/engine/orchestrator/run/progress/watch/__init__.py`, `src/hscaffold/engine/orchestrator/run/progress/watch/factory/__init__.py`, `src/hscaffold/engine/orchestrator/run/progress/watch/factory/factory.py`, `src/hscaffold/engine/orchestrator/run/progress/watch/watch.py`, `src/hscaffold/model/core/config/README.md`, `src/hscaffold/model/core/config/orchestrator/config.py`, `src/hscaffold/model/core/config/orchestrator/exception/__init__.py`, `src/hscaffold/model/core/config/orchestrator/exception/orchestrator_config_exceptions.py`, `src/hscaffold/model/engine/orchestrator/README.md`, `src/hscaffold/model/engine/orchestrator/run/journal/README.md`, `src/hscaffold/model/engine/orchestrator/run/journal/event/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/journal/event/enums.py`, `src/hscaffold/model/engine/orchestrator/run/journal/event/event.py`, `src/hscaffold/model/engine/orchestrator/run/journal/event/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/journal/event/exception/journal_event_exceptions.py`, `src/hscaffold/model/engine/orchestrator/run/journal/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/journal/exception/run_journal_exceptions.py`, `src/hscaffold/model/engine/orchestrator/run/journal/journal.py`, `src/hscaffold/model/engine/orchestrator/run/progress/README.md`, `src/hscaffold/model/engine/orchestrator/run/progress/machine/reading/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/progress/machine/reading/exception/machine_reading_exceptions.py`, `src/hscaffold/model/engine/orchestrator/run/progress/machine/reading/reading.py`, `src/hscaffold/model/engine/orchestrator/run/progress/pull/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/progress/pull/line/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/progress/pull/line/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/progress/pull/line/exception/pull_request_line_exceptions.py`, `src/hscaffold/model/engine/orchestrator/run/progress/pull/line/line.py`, `src/hscaffold/model/engine/orchestrator/run/progress/run/status/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/progress/run/status/enums.py`, `src/hscaffold/model/engine/orchestrator/run/progress/run/status/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/progress/run/status/exception/run_status_exceptions.py`, `src/hscaffold/model/engine/orchestrator/run/progress/run/status/status.py`, `src/hscaffold/module/ticket/README.md`, `src/hscaffold/module/ticket/progress/exception/__init__.py`, `src/hscaffold/module/ticket/progress/exception/ticket_progress_errors.py`, `src/hscaffold/module/ticket/progress/progress.py`, `src/hscaffold/module/ticket/progress/status/__init__.py`, `src/hscaffold/module/ticket/progress/status/status.py`, `src/hscaffold/module/ticket/run/run.py`, `src/hscaffold/module/ticket/timing/exception/__init__.py`, `src/hscaffold/module/ticket/timing/exception/ticket_timing_errors.py`, `src/hscaffold/module/ticket/timing/review/__init__.py`, `src/hscaffold/module/ticket/timing/review/review.py`, `tests/command/ticket/ticket/test_review.py`, `tests/command/ticket/ticket/test_status.py`, `tests/core/terminal/progress/test_report.py`, `tests/e2e/parity/progress/test_report.py`, `tests/engine/orchestrator/limit/machine/test_meter.py`, `tests/engine/orchestrator/limit/test_gate.py`, `tests/engine/orchestrator/run/journal/event/test_event.py`, `tests/engine/orchestrator/run/journal/test_event.py`, `tests/engine/orchestrator/run/progress/entry/test_entry.py`, `tests/engine/orchestrator/run/progress/exception/test_progress_errors.py`, `tests/engine/orchestrator/run/progress/pull/host_stand_in.py`, `tests/engine/orchestrator/run/progress/pull/test_pull.py`, `tests/engine/orchestrator/run/progress/session/test_session.py`, `tests/engine/orchestrator/run/progress/source/journal/helpers.py`, `tests/engine/orchestrator/run/progress/source/journal/test_journal.py`, `tests/engine/orchestrator/run/progress/timeline/probe_stand_in.py`, `tests/engine/orchestrator/run/progress/timeline/test_timeline.py`, `tests/engine/orchestrator/run/progress/watch/factory/test_factory.py`, `tests/engine/orchestrator/run/progress/watch/helpers.py`, `tests/engine/orchestrator/run/progress/watch/pull_stand_in.py`, `tests/engine/orchestrator/run/progress/watch/scripted_source.py`, `tests/engine/orchestrator/run/progress/watch/test_watch.py`, `tests/model/core/config/orchestrator/test_config.py`, `tests/model/engine/orchestrator/run/journal/event/exception/test_journal_event_exceptions.py`, `tests/model/engine/orchestrator/run/journal/event/test_enums.py`, `tests/model/engine/orchestrator/run/journal/event/test_event.py`, `tests/model/engine/orchestrator/run/journal/test_journal.py`, `tests/model/engine/orchestrator/run/progress/machine/reading/test_reading.py`, `tests/model/engine/orchestrator/run/progress/pull/line/test_line.py`, `tests/model/engine/orchestrator/run/progress/run/status/test_enums.py`, `tests/model/engine/orchestrator/run/progress/run/status/test_status.py`, `tests/module/ticket/progress/exception/test_ticket_progress_errors.py`, `tests/module/ticket/progress/status/helpers.py`, `tests/module/ticket/progress/status/test_status.py`, `tests/module/ticket/progress/status/test_volume.py`, `tests/module/ticket/progress/test_moment.py`, `tests/module/ticket/run/run/volume/test_volume.py`, `tests/module/ticket/run/test_journal_event.py`, `tests/module/ticket/timing/exception/test_ticket_timing_errors.py`, `tests/module/ticket/timing/review/test_review.py`
- **T9.56** (open): `docs/technical/parity.md`, `src/hscaffold/engine/orchestrator/README.md`, `src/hscaffold/engine/orchestrator/fix/check/__init__.py`, `src/hscaffold/engine/orchestrator/fix/check/check.py`, `src/hscaffold/engine/orchestrator/fix/claim/__init__.py`, `src/hscaffold/engine/orchestrator/fix/claim/claim.py`, `src/hscaffold/engine/orchestrator/fix/drift/__init__.py`, `src/hscaffold/engine/orchestrator/fix/drift/drift.py`, `src/hscaffold/engine/orchestrator/fix/judge/__init__.py`, `src/hscaffold/engine/orchestrator/fix/judge/judge.py`, `src/hscaffold/engine/orchestrator/fix/proof/__init__.py`, `src/hscaffold/engine/orchestrator/fix/proof/proof.py`, `src/hscaffold/engine/orchestrator/fix/target/__init__.py`, `src/hscaffold/engine/orchestrator/fix/target/target.py`, `src/hscaffold/engine/orchestrator/worktree/handoff/handoff.py`, `src/hscaffold/model/engine/orchestrator/fix/check/__init__.py`, `src/hscaffold/model/engine/orchestrator/fix/check/check.py`, `src/hscaffold/model/engine/orchestrator/fix/check/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/fix/check/exception/claim_check_result_exceptions.py`, `src/hscaffold/model/engine/orchestrator/fix/claim/__init__.py`, `src/hscaffold/model/engine/orchestrator/fix/claim/claim.py`, `src/hscaffold/model/engine/orchestrator/fix/claim/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/fix/claim/exception/blocker_claim_exceptions.py`, `src/hscaffold/model/engine/orchestrator/fix/judgement/__init__.py`, `src/hscaffold/model/engine/orchestrator/fix/judgement/enums.py`, `src/hscaffold/model/engine/orchestrator/fix/judgement/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/fix/judgement/exception/claim_judgement_exceptions.py`, `src/hscaffold/model/engine/orchestrator/fix/judgement/judgement.py`, `src/hscaffold/model/engine/orchestrator/fix/proof/__init__.py`, `src/hscaffold/model/engine/orchestrator/fix/proof/enums.py`, `src/hscaffold/model/engine/orchestrator/fix/proof/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/fix/proof/exception/claim_proof_exceptions.py`, `src/hscaffold/model/engine/orchestrator/fix/proof/proof.py`, `src/hscaffold/model/engine/orchestrator/worktree/integration/forward/__init__.py`, `src/hscaffold/model/engine/orchestrator/worktree/integration/forward/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/worktree/integration/forward/exception/forwarded_change_exceptions.py`, `src/hscaffold/model/engine/orchestrator/worktree/integration/forward/forward.py`, `src/hscaffold/model/engine/orchestrator/worktree/integration/result/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/worktree/integration/result/exception/integration_result_exceptions.py`, `src/hscaffold/model/engine/orchestrator/worktree/integration/result/result.py`, `src/hscaffold/module/ticket/README.md`, `src/hscaffold/module/ticket/review/fix/fix.py`, `src/hscaffold/module/ticket/run/check/__init__.py`, `src/hscaffold/module/ticket/run/check/check.py`, `src/hscaffold/module/ticket/run/claim/__init__.py`, `src/hscaffold/module/ticket/run/claim/claim.py`, `src/hscaffold/module/ticket/run/exception/__init__.py`, `src/hscaffold/module/ticket/run/exception/ticket_run_errors.py`, `src/hscaffold/module/ticket/run/integration/integration.py`, `src/hscaffold/module/ticket/run/wave/wave.py`, `tests/e2e/parity/run/test_fix.py`, `tests/e2e/parity/run/test_worktree.py`, `tests/engine/orchestrator/fix/claim/test_claim.py`, `tests/engine/orchestrator/fix/drift/test_drift.py`, `tests/engine/orchestrator/fix/judge/test_judge.py`, `tests/engine/orchestrator/fix/proof/test_proof.py`, `tests/engine/orchestrator/fix/scripted_check.py`, `tests/engine/orchestrator/fix/target/test_target.py`, `tests/engine/orchestrator/worktree/handoff/test_forward.py`, `tests/model/engine/orchestrator/fix/check/test_check.py`, `tests/model/engine/orchestrator/fix/claim/test_claim.py`, `tests/model/engine/orchestrator/fix/judgement/test_enums.py`, `tests/model/engine/orchestrator/fix/judgement/test_judgement.py`, `tests/model/engine/orchestrator/fix/proof/test_enums.py`, `tests/model/engine/orchestrator/fix/proof/test_proof.py`, `tests/model/engine/orchestrator/worktree/integration/forward/test_forward.py`, `tests/model/engine/orchestrator/worktree/integration/result/test_result.py`, `tests/module/ticket/review/fix/test_claim.py`, `tests/module/ticket/run/check/test_check.py`, `tests/module/ticket/run/claim/scripted_check.py`, `tests/module/ticket/run/claim/test_claim.py`, `tests/module/ticket/run/exception/test_ticket_run_errors.py`, `tests/module/ticket/run/integration/test_forward.py`, `tests/module/ticket/run/integration/test_integration.py`, `tests/module/ticket/run/integration/test_reading.py`, `tests/module/ticket/run/wave/test_claim.py`

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `docs/technical/interfaces/ai-tool.md` | T9.44 |
| `docs/technical/parity.md` | T9.54, T9.56 |
| `packaging/README.md` | free |
| `pyproject.toml` | T9.24 |
| `src/hscaffold/README.md` | free |
| `src/hscaffold/command/README.md` | T9.54 |
| `src/hscaffold/core/README.md` | free |
| `src/hscaffold/engine/README.md` | free |
| `src/hscaffold/extension/README.md` | free |
| `src/hscaffold/extension/adapter/README.md` | free |
| `src/hscaffold/extension/adapter/ai/README.md` | T9.44 |
| `src/hscaffold/extension/adapter/git/README.md` | free |
| `src/hscaffold/extension/adapter/pm/README.md` | free |
| `src/hscaffold/extension/pack/README.md` | free |
| `src/hscaffold/model/README.md` | free |
| `src/hscaffold/model/engine/orchestrator/README.md` | T9.54 |
| `src/hscaffold/model/module/setup/README.md` | free |
| `src/hscaffold/model/module/spec/README.md` | free |
| `src/hscaffold/module/README.md` | free |
| `src/hscaffold/module/spec/README.md` | free |
| `uv.lock` | T9.24 |

The other 15 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/extension/adapter/git/bitbucket/release, src/hscaffold/extension/adapter/git/github/release, src/hscaffold/extension/adapter/git/gitlab/release, src/hscaffold/extension/adapter/git/plain/release, src/hscaffold/module/board/release/document, src/hscaffold/module/board/release/release.py, src/hscaffold/module/board/release/report, src/hscaffold/module/board/release/version, tests/module/board/release). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

| Folder | Python files | Open tickets adding files |
| --- | --- | --- |
| `tests/module/board/release/definition/check` | 5 of 5 | none |
| `tests/module/board/release/definition/listing` | 4 of 5 | none |
| `tests/module/board/release/release` | 5 of 5 | none |

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T9.64

Commits on `origin/develop`: `1a578559b` T9.64: Release definitions and their check.

- `hscaffold.command.board.release`: class `ReleaseCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `VERSION_HELP: ClassVar[str]`
  - `DRY_RUN_HELP: ClassVar[str]`
  - `LOCAL_HELP: ClassVar[str]`
  - `LIST_HELP: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def register(self, app: typer.Typer) -> None`
  - `def release(self, ctx: typer.Context, version: Annotated[Optional[str], typer.Argument(help=ReleaseCommand.VERSION_HELP)]=None, dry_run: Annotated[bool, typer.Option('--dry-run', help=ReleaseCommand.DRY_RUN_HELP)]=False, local: Annotated[bool, typer.Option('--local', help=ReleaseCommand.LOCAL_HELP, hidden=True)]=False, listing: Annotated[bool, typer.Option('--list', help=ReleaseCommand.LIST_HELP)]=False) -> None`
- `hscaffold.model.core.config.release.artefact.config`: class `ReleaseArtefactConfig(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `NAME_PATTERN: ClassVar[str]`
  - `PATH_PATTERN: ClassVar[str]`
  - `RESERVED_NAMES: ClassVar[Tuple[str, ...]]`
  - `SHELL_OPERATORS: ClassVar[Tuple[str, ...]]`
  - `name: str`
  - `kind: ArtefactKind`
  - `pack: Optional[str]`
  - `folder: str`
  - `publish_to: Optional[str]`
  - `credential_key: Optional[str]`
  - `dockerfile: Optional[str]`
  - `context: Optional[str]`
  - `image: Optional[str]`
  - `registry: Optional[str]`
  - `command: Optional[str]`
  - `outputs: List[str]`
  - `paths: List[str]`
  - `@property def command_arguments(self) -> List[str]`
- `hscaffold.model.core.config.release.config`: class `ReleaseConfig(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `DEFINITIONS_FILE_DEFAULT: ClassVar[str]`
  - `artefacts: List[ReleaseArtefactConfig]`
  - `artefacts_dir: str`
  - `definitions_file: str`
  - `def artefact_names(self) -> List[str]`
- `hscaffold.model.core.config.release.exception`: re-exports `SEInvalidReleaseConfigException`, `SEReleaseConfigInvalidArtefacts`, `SEReleaseConfigInvalidArtefactsDir`, `SEReleaseConfigInvalidDefinitionsFile`
- `hscaffold.model.core.config.release.exception.release_config_exceptions`: class `SEInvalidReleaseConfigException(SEInvalidModelException)`; class `SEReleaseConfigInvalidArtefacts(SEInvalidReleaseConfigException)`; class `SEReleaseConfigInvalidArtefactsDir(SEInvalidReleaseConfigException)`; class `SEReleaseConfigInvalidDefinitionsFile(SEInvalidReleaseConfigException)`
- `hscaffold.model.module.board.release.definition.definition`: class `ReleaseDefinition(BaseModel)`
  - `VERSION_PATTERN: ClassVar[str]`
  - `ID_PATTERN: ClassVar[str]`
  - `LINE_MIN: ClassVar[int]`
  - `ALL: ClassVar[str]`
  - `NONE: ClassVar[str]`
  - `REQUIRED: ClassVar[List[str]]`
  - `STEP_PREFIXES: ClassVar[Dict[ReleaseStepKind, str]]`
  - `version: str`
  - `name: str`
  - `step_kind: ReleaseStepKind`
  - `step: List[str]`
  - `artefacts: List[str]`
  - `line: int`
  - `@property def tag(self) -> str`
- `hscaffold.model.module.board.release.definition.enums`: class `ReleaseDefinitionState(StrEnum)`; class `ReleaseStepKind(StrEnum)`
- `hscaffold.model.module.board.release.definition.exception`: re-exports `SEInvalidReleaseDefinitionException`, `SEReleaseDefinitionInvalidArtefacts`, `SEReleaseDefinitionInvalidLine`, `SEReleaseDefinitionInvalidName`, `SEReleaseDefinitionInvalidStep`, `SEReleaseDefinitionInvalidStepKind`, `SEReleaseDefinitionInvalidVersion`, `SEReleaseDefinitionMixedStep`
- `hscaffold.model.module.board.release.definition.exception.release_definition_exceptions`: class `SEInvalidReleaseDefinitionException(SEInvalidModelException)`; class `SEReleaseDefinitionInvalidArtefacts(SEInvalidReleaseDefinitionException)`; class `SEReleaseDefinitionInvalidLine(SEInvalidReleaseDefinitionException)`; class `SEReleaseDefinitionInvalidName(SEInvalidReleaseDefinitionException)`; class `SEReleaseDefinitionInvalidStep(SEInvalidReleaseDefinitionException)`; class `SEReleaseDefinitionInvalidStepKind(SEInvalidReleaseDefinitionException)`; class `SEReleaseDefinitionInvalidVersion(SEInvalidReleaseDefinitionException)`; class `SEReleaseDefinitionMixedStep(SEInvalidReleaseDefinitionException)`
- `hscaffold.model.module.board.release.definition.row.exception`: re-exports `SEInvalidReleaseRowException`, `SEReleaseRowInvalidArtefacts`, `SEReleaseRowInvalidLine`, `SEReleaseRowInvalidName`, `SEReleaseRowInvalidReachedWhen`, `SEReleaseRowInvalidVersion`
- `hscaffold.model.module.board.release.definition.row.exception.release_row_exceptions`: class `SEInvalidReleaseRowException(SEInvalidModelException)`; class `SEReleaseRowInvalidArtefacts(SEInvalidReleaseRowException)`; class `SEReleaseRowInvalidLine(SEInvalidReleaseRowException)`; class `SEReleaseRowInvalidName(SEInvalidReleaseRowException)`; class `SEReleaseRowInvalidReachedWhen(SEInvalidReleaseRowException)`; class `SEReleaseRowInvalidVersion(SEInvalidReleaseRowException)`
- `hscaffold.model.module.board.release.definition.row.row`: class `ReleaseRow(BaseModel)`
  - `LINE_MIN: ClassVar[int]`
  - `line: int`
  - `version: str`
  - `name: str`
  - `reached_when: str`
  - `artefacts: str`
- `hscaffold.model.module.board.release.definition.status.exception`: re-exports `SEInvalidReleaseStatusException`, `SEReleaseStatusInvalidDefinition`, `SEReleaseStatusInvalidLeft`, `SEReleaseStatusInvalidState`, `SEReleaseStatusLeftMismatch`
- `hscaffold.model.module.board.release.definition.status.exception.release_status_exceptions`: class `SEInvalidReleaseStatusException(SEInvalidModelException)`; class `SEReleaseStatusInvalidDefinition(SEInvalidReleaseStatusException)`; class `SEReleaseStatusInvalidLeft(SEInvalidReleaseStatusException)`; class `SEReleaseStatusInvalidState(SEInvalidReleaseStatusException)`; class `SEReleaseStatusLeftMismatch(SEInvalidReleaseStatusException)`
- `hscaffold.model.module.board.release.definition.status.status`: class `ReleaseStatus(BaseModel)`
  - `TICKET_ID_PATTERN: ClassVar[str]`
  - `REQUIRED: ClassVar[List[str]]`
  - `definition: ReleaseDefinition`
  - `state: ReleaseDefinitionState`
  - `left: List[str]`
- `hscaffold.model.module.spec.check.enums`: class `SpecCheckName(StrEnum)`; class `SpecReportFormat(StrEnum)`
- `hscaffold.module.board.release.definition.check.check`: class `ReleaseDefinitionCheck`
  - `UNTIL_FIXED: ClassVar[str]`
  - `NO_TABLE: ClassVar[str]`
  - `BAD_VERSION: ClassVar[str]`
  - `TWICE: ClassVar[str]`
  - `OUT_OF_ORDER: ClassVar[str]`
  - `NO_NAME: ClassVar[str]`
  - `NO_STEP: ClassVar[str]`
  - `UNKNOWN_ID: ClassVar[str]`
  - `CLOSEST: ClassVar[str]`
  - `MIXED: ClassVar[str]`
  - `SAME_STEP: ClassVar[str]`
  - `UNDECLARED: ClassVar[str]`
  - `TAG: ClassVar[str]`
  - `def __init__(self, steps: ReleaseSteps, artefacts: Sequence[str], tags: Sequence[str], logger: Optional[Logger]=None) -> None`
  - `def findings(self, page: str, rows: Optional[Sequence[ReleaseRow]]) -> List[SpecFinding]`
  - `def definitions(self, rows: Sequence[ReleaseRow]) -> List[ReleaseDefinition]`
- `hscaffold.module.board.release.definition.exception`: re-exports `SEReleaseDefinitionError`, `SEReleaseDefinitionPageUnreadable`
- `hscaffold.module.board.release.definition.exception.release_definition_errors`: class `SEReleaseDefinitionError(SEError)`; class `SEReleaseDefinitionPageUnreadable(SEReleaseDefinitionError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.module.board.release.definition.listing.listing`: class `ReleaseListing`
  - `NONE_DEFINED: ClassVar[str]`
  - `LINE: ClassVar[str]`
  - `LEFT: ClassVar[str]`
  - `FAIL_LINE: ClassVar[str]`
  - `REFUSED: ClassVar[str]`
  - `def __init__(self, root: Path, config: HarnessConfig, console: TerminalConsole, logger: Optional[Logger]=None) -> None`
  - `async def show(self) -> ExitCode`
- `hscaffold.module.board.release.definition.page.page`: class `ReleasePageFile`
  - `HEADERS: ClassVar[Tuple[str, ...]]`
  - `SEPARATOR_CELL: ClassVar[str]`
  - `def __init__(self, root: Path, config: HarnessConfig, logger: Optional[Logger]=None) -> None`
  - `def path(self) -> Path`
  - `def relative(self) -> str`
  - `def exists(self) -> bool`
  - `def rows(self) -> Optional[List[ReleaseRow]]`
- `hscaffold.module.board.release.definition.state.state`: class `ReleaseStateReader`
  - `def __init__(self, steps: ReleaseSteps, tags: Sequence[str], merged: Set[str], closed: Set[str], logger: Optional[Logger]=None) -> None`
  - `def states(self, definitions: Sequence[ReleaseDefinition]) -> List[ReleaseStatus]`
- `hscaffold.module.board.release.definition.step.step`: class `ReleaseSteps`
  - `LINK_PATTERN: ClassVar[str]`
  - `SEPARATOR: ClassVar[str]`
  - `CLOSEST_MAX: ClassVar[int]`
  - `CLOSEST_CUTOFF_MIN: ClassVar[float]`
  - `def __init__(self, records: Sequence[BoardRecord], logger: Optional[Logger]=None) -> None`
  - `def known(self) -> List[str]`
  - `def parse(self, text: str) -> List[str]`
  - `def kind(self, ids: Sequence[str]) -> Optional[ReleaseStepKind]`
  - `def unknown(self, ids: Sequence[str]) -> List[str]`
  - `def closest(self, roadmap_id: str) -> List[str]`
  - `def tickets(self, kind: ReleaseStepKind, ids: Sequence[str]) -> List[str]`
- `hscaffold.module.board.release.release`: class `ReleaseFlow(BoardFlow)`
  - `AGENT_VARIABLE: ClassVar[str]`
  - `CONFIRM_QUESTION: ClassVar[str]`
  - `DECLINED: ClassVar[str]`
  - `FOLLOW_INTERVAL_S: ClassVar[float]`
  - `FOLLOW_TIMEOUT_S: ClassVar[float]`
  - `INPUT: ClassVar[str]`
  - `NOT_DONE: ClassVar[Tuple[str, ...]]`
  - `UPGRADE: ClassVar[str]`
  - `PLAN: ClassVar[str]`
  - `NO_TAG: ClassVar[str]`
  - `WRITTEN: ClassVar[str]`
  - `NOT_DONE_LINE: ClassVar[str]`
  - `COMMANDS_TITLE: ClassVar[str]`
  - `COMMANDS: ClassVar[Tuple[str, ...]]`
  - `STATE_LINE: ClassVar[str]`
  - `TIMED_OUT: ClassVar[str]`
  - `KEEP_APPROVAL: ClassVar[str]`
  - `def __init__(self, root: Path, version: Optional[str]=None, dry_run: bool=False, local: bool=False, host: Optional[GitHostAdapter]=None, packs: Optional[PackSet]=None, console: Optional[TerminalConsole]=None, guard: Optional[ApprovalGuard]=None, listing: bool=False, logger: Optional[Logger]=None) -> None`
  - `async def release(self) -> int`
- `hscaffold.module.spec.check.check`: class `SpecCheck(SpecFlow)`
  - `COMMAND: ClassVar[str]`
- … 24 more line(s) left out: read the files above.

### T9.65

Commits on `origin/develop`: `9e0249b4c` T9.65: A release's artefacts, built by the language packs.

- `hscaffold.extension.pack.generic.generic`: class `GenericPack(LanguagePack)`
  - `ID: ClassVar[str]`
  - `NAME: ClassVar[str]`
  - `TAKES_COMMANDS: ClassVar[bool]`
  - `TOOLCHAIN: ClassVar[str]`
  - `EXTENSIONS: ClassVar[Tuple[str, ...]]`
  - `HASH_EXTENSIONS: ClassVar[Tuple[str, ...]]`
  - `HEAVY_COMMANDS: ClassVar[Tuple[str, ...]]`
  - `CHECK_NAMES: ClassVar[Tuple[str, ...]]`
  - `STEP_NAMES: ClassVar[Tuple[str, ...]]`
  - `REPLACEMENTS: ClassVar[Dict[str, str]]`
  - `RELEASE_VERSION_STEP: ClassVar[str]`
  - `def __init__(self, declared: Optional[LanguageConfig]=None, logger: Optional[Logger]=None) -> None`
  - `def describe(self) -> PackDescription`
  - `def configured(self, config: HarnessConfig) -> LanguagePack`
  - `def lacks(self) -> List[PackLack]`
  - `def propose_commands(self, folder: Path) -> List[CommandProposal]`
  - `def recognise(self, folder: Path) -> Optional[PackRecognition]`
  - `def entry(self, confirmed: Sequence[CommandProposal]) -> LanguageConfig`
  - `def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]`
  - `def commands(self, toolchain: str) -> List[ToolchainCommand]`
  - `def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]`
  - `def hook_commands(self, path: str) -> List[ToolchainCommand]`
  - `def ci_steps(self, config: HarnessConfig) -> List[CiStep]`
  - `def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]`
  - `def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]`
  - `def config_files(self) -> List[str]`
  - `def read_settings(self, file: Path) -> List[PackSetting]`
  - `def rules(self) -> List[PackRule]`
  - `def agent_instructions(self, kind: str) -> List[str]`
  - `def scan(self, path: str, source: str) -> List[CodeItem]`
- `hscaffold.extension.pack.pack`: class `LanguagePack(ABC)`
  - `INTERFACE_VERSION: ClassVar[str]`
  - `OPERATIONS: ClassVar[Tuple[str, ...]]`
  - `TAKES_COMMANDS: ClassVar[bool]`
  - `COMMAND_NAMES: ClassVar[Tuple[str, ...]]`
  - `CONTRACT: ClassVar[RegistryContract]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def scanned_kinds(self) -> List[CodeItemKind]`
  - `def tree_languages(self) -> List[TreeLanguage]`
  - `def code_models(self, path: str, source: str) -> List[CodeModel]`
  - `def mergeable_files(self) -> List[MergeableFile]`
  - `def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]`
  - `def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]`
  - `def configured(self, config: HarnessConfig) -> LanguagePack`
  - `def lacks(self) -> List[PackLack]`
  - `def propose_commands(self, folder: Path) -> List[CommandProposal]`
  - `def describe(self) -> PackDescription`
  - `def recognise(self, folder: Path) -> Optional[PackRecognition]`
  - `def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]`
  - `def commands(self, toolchain: str) -> List[ToolchainCommand]`
  - `def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]`
  - `def hook_commands(self, path: str) -> List[ToolchainCommand]`
  - `def ci_steps(self, config: HarnessConfig) -> List[CiStep]`
  - `def config_files(self) -> List[str]`
  - `def read_settings(self, file: Path) -> List[PackSetting]`
  - `def rules(self) -> List[PackRule]`
  - `def agent_instructions(self, kind: str) -> List[str]`
  - `def scan(self, path: str, source: str) -> List[CodeItem]`
- `hscaffold.extension.pack.python.python`: class `PythonPack(LanguagePack)`
  - `ID: ClassVar[str]`
  - `NAME: ClassVar[str]`
  - `EXTENSIONS: ClassVar[Tuple[str, ...]]`
  - `COMMENT_STYLES: ClassVar[Dict[str, CommentStyle]]`
  - `DEFAULT_TOOLCHAIN: ClassVar[str]`
  - `TOOLCHAINS: ClassVar[Dict[str, Dict[str, Tuple[str, ...]]]]`
  - `RELEASE_VERSION_COMMAND: ClassVar[Tuple[str, ...]]`
  - `RELEASE_BUILD_COMMAND: ClassVar[Tuple[str, ...]]`
  - `RELEASE_FILES: ClassVar[Tuple[str, ...]]`
  - `RELEASE_PUBLISH_COMMAND: ClassVar[Tuple[str, ...]]`
  - `TOOL_VERSIONS: ClassVar[Dict[str, Dict[str, str]]]`
  - `CI_COMMAND_NAMES: ClassVar[Tuple[str, ...]]`
  - `HEAVY_COMMANDS: ClassVar[Tuple[str, ...]]`
  - `PYPROJECT_TEMPLATES: ClassVar[Dict[str, str]]`
  - `PACKAGE_TEMPLATE: ClassVar[str]`
  - `TEST_TEMPLATE: ClassVar[str]`
  - `TEST_FILE: ClassVar[str]`
  - `PACKAGE_FALLBACK: ClassVar[str]`
  - `TREE_LANGUAGES: ClassVar[Tuple[TreeLanguage, ...]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def describe(self) -> PackDescription`
  - `def tree_languages(self) -> List[TreeLanguage]`
  - `def code_models(self, path: str, source: str) -> List[CodeModel]`
  - `def recognise(self, folder: Path) -> Optional[PackRecognition]`
  - `def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]`
  - `def toolchain_skeleton(self, config: HarnessConfig, folders: Sequence[str], toolchain: str) -> List[SkeletonFile]`
  - `def commands(self, toolchain: str) -> List[ToolchainCommand]`
  - `def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]`
  - `def hook_commands(self, path: str) -> List[ToolchainCommand]`
  - `def ci_steps(self, config: HarnessConfig) -> List[CiStep]`
  - `def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]`
  - `def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]`
  - `def config_files(self) -> List[str]`
  - `def read_settings(self, file: Path) -> List[PackSetting]`
  - `def rules(self) -> List[PackRule]`
  - `def agent_instructions(self, kind: str) -> List[str]`
  - `def scan(self, path: str, source: str) -> List[CodeItem]`
  - `def package_name(self, config: HarnessConfig) -> str`
  - `def template_path(self, template: str) -> Path`
- `hscaffold.extension.pack.typescript.typescript`: class `TypeScriptPack(LanguagePack)`
  - `ID: ClassVar[str]`
  - `NAME: ClassVar[str]`
  - `MARKER: ClassVar[str]`
  - `DEFAULT_TOOLCHAIN: ClassVar[str]`
  - `SKIPPED_FOLDER: ClassVar[str]`
  - `LOCK_FILES: ClassVar[Tuple[Tuple[str, str], ...]]`
  - `TREE_LANGUAGES: ClassVar[Tuple[TreeLanguage, ...]]`
  - `CONFIG_PATTERNS: ClassVar[Tuple[str, ...]]`
  - `INSTRUCTIONS: ClassVar[Dict[str, Tuple[str, ...]]]`
  - `RELEASE_VERSION_COMMAND: ClassVar[Tuple[str, ...]]`
  - `RELEASE_VERSION_FLAGS: ClassVar[Tuple[str, ...]]`
  - `RELEASE_BUILD_COMMAND: ClassVar[Tuple[str, ...]]`
  - `RELEASE_FILES: ClassVar[Tuple[str, ...]]`
  - `RELEASE_PUBLISH_COMMAND: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def describe(self) -> PackDescription`
  - `def tree_languages(self) -> List[TreeLanguage]`
  - `def recognise(self, folder: Path) -> Optional[PackRecognition]`
  - `def skeleton(self, config: HarnessConfig, folders: Sequence[str]) -> List[SkeletonFile]`
  - `def toolchain_skeleton(self, config: HarnessConfig, folders: Sequence[str], toolchain: str) -> List[SkeletonFile]`
  - `def templates_folder(self) -> Path`
  - `def commands(self, toolchain: str) -> List[ToolchainCommand]`
  - `def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]`
  - `def hook_commands(self, path: str) -> List[ToolchainCommand]`
  - `def ci_steps(self, config: HarnessConfig) -> List[CiStep]`
  - `def release_version(self, version: str, folders: Sequence[str]) -> List[CiStep]`
  - `def release_artefacts(self, config: HarnessConfig) -> List[ReleaseArtefact]`
  - `def config_files(self) -> List[str]`
  - `def read_settings(self, file: Path) -> List[PackSetting]`
  - `def rules(self) -> List[PackRule]`
  - `def agent_instructions(self, kind: str) -> List[str]`
  - `def scan(self, path: str, source: str) -> List[CodeItem]`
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
- … 122 more line(s) left out: read the files above.

### T9.61

Commits on `origin/develop`: `2fee3e21b` T9.61: keep what every session loads under its 63,000-byte budget; `7be5724ea` T9.61: Git calls, the branch sync and the board refresh.

- `hscaffold.command.board.create`: class `CreateCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `DRY_RUN_HELP: ClassVar[str]`
  - `REFRESH_NAME: ClassVar[str]`
  - `REFRESH_HELP: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def register(self, app: typer.Typer) -> None`
  - `def create(self, ctx: typer.Context, dry_run: Annotated[bool, typer.Option('--dry-run', help=CreateCommand.DRY_RUN_HELP)]=False) -> None`
  - `def refresh(self, ctx: typer.Context, dry_run: Annotated[bool, typer.Option('--dry-run', help=CreateCommand.DRY_RUN_HELP)]=False) -> None`
- `hscaffold.core.git.process.process`: class `GitProcess`
  - `GIT_TIMEOUT_S: ClassVar[int]`
  - `ACTION: ClassVar[str]`
  - `ERROR_PREFIXES: ClassVar[Tuple[str, ...]]`
  - `CREDENTIAL_MARKERS: ClassVar[Tuple[str, ...]]`
  - `CREDENTIAL_ACTION: ClassVar[str]`
  - `def __init__(self, executable: str='git', logger: Optional[Logger]=None) -> None`
  - `async def call(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]]=None) -> str`
  - `async def call_bytes(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]]=None) -> bytes`
  - `async def probe(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]]=None) -> Tuple[int, str]`
- `hscaffold.model.module.board.register.register`: class `BoardRegister(BaseModel)`
  - `url: Optional[str]`
  - `items: List[BoardRecord]`
  - `def find(self, roadmap_id: str) -> Optional[BoardRecord]`
  - `def added(self, record: BoardRecord) -> BoardRegister`
  - `def replaced(self, record: BoardRecord) -> BoardRegister`
  - `def located(self, url: Optional[str]) -> BoardRegister`
- `hscaffold.module.board.board.creation.creation`: class `BoardCreation(BoardFlow)`
  - `NO_TOOL_LINE: ClassVar[str]`
  - `DRY_RUN_LINE: ClassVar[str]`
  - `CREATED_LINE: ClassVar[str]`
  - `UPDATED_LINE: ClassVar[str]`
  - `DRY_RUN_UPDATE_LINE: ClassVar[str]`
  - `BOARD_LINE: ClassVar[str]`
  - `CREDENTIALS_ACTION: ClassVar[str]`
  - `PLURALS: ClassVar[Dict[BoardItemKind, str]]`
  - `def __init__(self, root: Path, dry_run: bool=False, console: Optional[TerminalConsole]=None, adapter: Optional[ProjectToolAdapter]=None, outline: Optional[BoardOutline]=None, board_file: Optional[BoardFile]=None, logger: Optional[Logger]=None) -> None`
  - `def create(self) -> ExitCode`
- `hscaffold.module.board.branch.forward.forward`: class `BranchForward`
  - `FORWARDED: ClassVar[str]`
  - `CURRENT: ClassVar[str]`
  - `OWN_COMMITS: ClassVar[str]`
  - `REFUSED: ClassVar[str]`
  - `SETTINGS: ClassVar[List[str]]`
  - `def __init__(self, repository: BranchRepository, console: TerminalConsole, logger: Optional[Logger]=None) -> None`
  - `async def forward(self, protected: List[str], base: str, base_reference: str) -> bool`
- `hscaffold.module.board.branch.prune.prune`: class `BranchPrune(BoardFlow)`
  - `NOTHING: ClassVar[str]`
  - `DRY_RUN: ClassVar[str]`
  - `WOULD_DELETE: ClassVar[str]`
  - `WOULD_REBASE: ClassVar[str]`
  - `DELETED: ClassVar[str]`
  - `KEPT: ClassVar[str]`
  - `BUNDLE: ClassVar[str]`
  - `RESTORE: ClassVar[str]`
  - `FORCE_REFUSED: ClassVar[str]`
  - `def __init__(self, root: Path, dry_run: bool=False, rebase_live: bool=False, force: bool=False, host: Optional[GitHostAdapter]=None, console: Optional[TerminalConsole]=None, logger: Optional[Logger]=None) -> None`
  - `async def prune(self) -> ExitCode`
- `hscaffold.module.rule.hook.guard.branch.branch`: class `SyncBranchesHook(Hook)`
  - `NAME: ClassVar[HookName]`
  - `MODULE: ClassVar[str]`
  - `TIME_LIMIT_S: ClassVar[Optional[float]]`
  - `COMMAND: ClassVar[Tuple[str, ...]]`
  - `NO_COMMAND_MESSAGE: ClassVar[str]`
  - `FAILED_MESSAGE: ClassVar[str]`
  - `def __init__(self, command: Optional[Sequence[str]]=None, logger: Optional[Logger]=None) -> None`
  - `async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision`
- `hscaffold.module.rule.pack.backlog.backlog`: class `RuleBacklogFile`
  - `FOLDER: ClassVar[str]`
  - `LEFT_OUT: ClassVar[Tuple[str, ...]]`
  - `GIT_LISTING: ClassVar[List[str]]`
  - `def __init__(self, root: Path, enforcer: Optional[RuleEnforcer]=None, text: Optional[TextFile]=None, packs: Optional[PackSet]=None, git: Optional[GitProcess]=None, logger: Optional[Logger]=None) -> None`
  - `def path(self, settings: RulesConfig, rule_id: str) -> Path`
  - `def read(self, settings: RulesConfig, rule_id: str) -> Optional[RuleBacklog]`
  - `def render(self, backlog: RuleBacklog) -> str`
  - `def in_scope(self, config: HarnessConfig, scope: RuleScope, files: Sequence[str]) -> List[str]`
  - `async def project_files(self, config: HarnessConfig) -> List[str]`
  - `async def breaking(self, definition: RuleDefinition, files: Sequence[str]) -> List[str]`
  - `async def review(self, config: HarnessConfig, report: RuleReport) -> RuleReport`
- `hscaffold.module.setup.check.machine.machine`: class `MachineCheck`
  - `GIT_EXECUTABLE: ClassVar[str]`
  - `VERSION_TIMEOUT_S: ClassVar[int]`
  - `def __init__(self, folder: Path, probe: ModeProbe, environment: Optional[Mapping[str, str]]=None, logger: Optional[Logger]=None) -> None`
  - `def require(self, results: Sequence[CheckResult]) -> None`
  - `async def check(self) -> List[CheckResult]`
- `hscaffold.module.setup.generation.repository.init`: class `RepositoryInit(AsyncRunnable)`
  - `GIT_FOLDER: ClassVar[str]`
  - `ALREADY_REPOSITORY: ClassVar[str]`
  - `GIT_TIMEOUT_S: ClassVar[int]`
  - `ACTION: ClassVar[str]`
  - `def __init__(self, project_root: Path, executable: str='git', logger: Optional[Logger]=None) -> None`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`
