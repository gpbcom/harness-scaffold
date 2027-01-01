# 🧭 Planner facts: T9.72

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `77bdc11c3` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T9.68** (committed on feature/tickets, not merged): `.github/workflows/README.md`, `.github/workflows/automerge.yml`, `.github/workflows/demo.yml`, `assets/README.md`, `assets/demo/hscaffold-demo.gif`, `assets/demo/hscaffold-demo.txt`, `docs/README.md`, `docs/demo/hscaffold-demo.vtt`, `docs/demo/index.md`, `docs/demo/poster.svg`, `mkdocs.yml`, `packaging/README.md`, `packaging/demo/README.md`, `packaging/demo/card/closing.svg`, `packaging/demo/card/opening.svg`, `packaging/demo/hscaffold-demo.tape`, `packaging/demo/hscaffold-demo.vtt`, `packaging/demo/render.sh`, `packaging/demo/storyboard.yaml`, `tests/ci/workflows/test_gitflow_workflows.py`, `tests/layout/README.md`, `tests/layout/documentation/demo/caption/caption.py`, `tests/layout/documentation/demo/caption/cue.py`, `tests/layout/documentation/demo/caption/test_caption.py`, `tests/layout/documentation/demo/card/card.py`, `tests/layout/documentation/demo/card/test_card.py`, `tests/layout/documentation/demo/check.py`, `tests/layout/documentation/demo/contrast/contrast.py`, `tests/layout/documentation/demo/contrast/test_contrast.py`, `tests/layout/documentation/demo/fixture/caption/docs/demo/index.md.txt`, `tests/layout/documentation/demo/fixture/caption/packaging/demo/storyboard.yaml.txt`, `tests/layout/documentation/demo/fixture/card/packaging/demo/card/closing.svg.txt`, `tests/layout/documentation/demo/fixture/clean/assets/demo/hscaffold-demo.txt.txt`, `tests/layout/documentation/demo/fixture/clean/assets/logo-mark.svg.txt`, `tests/layout/documentation/demo/fixture/clean/assets/logo.svg.txt`, `tests/layout/documentation/demo/fixture/clean/docs/demo/index.md.txt`, `tests/layout/documentation/demo/fixture/clean/docs/manual/f00-demo.md.txt`, `tests/layout/documentation/demo/fixture/clean/docs/manual/install.md.txt`, `tests/layout/documentation/demo/fixture/clean/mkdocs.yml.txt`, `tests/layout/documentation/demo/fixture/clean/packaging/demo/card/closing.svg.txt`, `tests/layout/documentation/demo/fixture/clean/packaging/demo/card/opening.svg.txt`, `tests/layout/documentation/demo/fixture/clean/packaging/demo/storyboard.yaml.txt`, `tests/layout/documentation/demo/fixture/command/assets/demo/hscaffold-demo.txt.txt`, `tests/layout/documentation/demo/fixture/command/packaging/demo/storyboard.yaml.txt`, `tests/layout/documentation/demo/fixture/contrast/packaging/demo/storyboard.yaml.txt`, `tests/layout/documentation/demo/fixture/hidden/tape-line.txt`, `tests/layout/documentation/demo/fixture/live/packaging/demo/storyboard.yaml.txt`, `tests/layout/documentation/demo/fixture/output/assets/demo/hscaffold-demo.txt.txt`, `tests/layout/documentation/demo/fixture/pacing/packaging/demo/storyboard.yaml.txt`, `tests/layout/documentation/demo/fixture/page/docs/demo/index.md.txt`, `tests/layout/documentation/demo/fixture/record/assets/demo/hscaffold-demo.txt.txt`, `tests/layout/documentation/demo/fixture/scan/assets/demo/hscaffold-demo.txt.txt`, `tests/layout/documentation/demo/fixture/scan/docs/manual/f00-demo.md.txt`, `tests/layout/documentation/demo/fixture/schema/packaging/demo/storyboard.yaml.txt`, `tests/layout/documentation/demo/fixture/stale/packaging/demo/hscaffold-demo.vtt.txt`, `tests/layout/documentation/demo/fixture/style/packaging/demo/storyboard.yaml.txt`, `tests/layout/documentation/demo/fixture/topic/packaging/demo/storyboard.yaml.txt`, `tests/layout/documentation/demo/page/page.py`, `tests/layout/documentation/demo/page/test_page.py`, `tests/layout/documentation/demo/probe/probe.py`, `tests/layout/documentation/demo/probe/test_probe.py`, `tests/layout/documentation/demo/probe/test_render.py`, `tests/layout/documentation/demo/record/entry.py`, `tests/layout/documentation/demo/record/record.py`, `tests/layout/documentation/demo/record/test_record.py`, `tests/layout/documentation/demo/scan/scan.py`, `tests/layout/documentation/demo/scan/test_scan.py`, `tests/layout/documentation/demo/storyboard/scene.py`, `tests/layout/documentation/demo/storyboard/storyboard.py`, `tests/layout/documentation/demo/storyboard/style.py`, `tests/layout/documentation/demo/storyboard/test_storyboard.py`, `tests/layout/documentation/demo/tape/tape.py`, `tests/layout/documentation/demo/tape/test_tape.py`, `tests/layout/documentation/demo/test_check.py`, `tests/layout/documentation/demo/test_demo.py`, `tests/layout/documentation/demo/workflow/test_workflow.py`, `tests/layout/documentation/test_site.py`
- **T9.71** (open): `AGENT.md`, `docs/technical/coding-rules.md`, `packaging/marketplaces/README.md`, `packaging/marketplaces/check.py`, `packaging/marketplaces/plugin.py`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/app.yaml`, `src/hscaffold/core/config/README.md`, `src/hscaffold/core/config/file.py`, `src/hscaffold/core/http/README.md`, `src/hscaffold/core/http/exchange/exchange.py`, `src/hscaffold/engine/brief/check/check.py`, `src/hscaffold/engine/brief/render/render.py`, `src/hscaffold/engine/brief/report/report.py`, `src/hscaffold/engine/managed/README.md`, `src/hscaffold/engine/managed/file/key/key.py`, `src/hscaffold/engine/managed/file/settings/settings.py`, `src/hscaffold/engine/managed/generation/scan/mcp/mcp.py`, `src/hscaffold/engine/managed/layer/agent/agent.py`, `src/hscaffold/engine/managed/layer/application/application.py`, `src/hscaffold/engine/managed/layer/merge/merge.py`, `src/hscaffold/engine/managed/layer/rule/rule.py`, `src/hscaffold/engine/managed/layer/workflow/workflow.py`, `src/hscaffold/engine/managed/override/company/company.py`, `src/hscaffold/engine/managed/override/override.py`, `src/hscaffold/engine/managed/pack/hook/hook.py`, `src/hscaffold/engine/managed/pack/server/server.py`, `src/hscaffold/engine/orchestrator/README.md`, `src/hscaffold/engine/orchestrator/fix/router/router.py`, `src/hscaffold/engine/orchestrator/limit/credit/check.py`, `src/hscaffold/engine/orchestrator/pack/check/check.py`, `src/hscaffold/engine/orchestrator/routing/routing.py`, `src/hscaffold/engine/orchestrator/run/agent/agent.py`, `src/hscaffold/engine/orchestrator/run/agent/call/call.py`, `src/hscaffold/engine/orchestrator/run/agent/call/usage/usage.py`, `src/hscaffold/engine/orchestrator/run/agent/request.py`, `src/hscaffold/engine/orchestrator/run/agent/retry/retry.py`, `src/hscaffold/engine/orchestrator/run/journal/shaping/shaping.py`, `src/hscaffold/engine/orchestrator/worktree/handoff/handoff.py`, `src/hscaffold/engine/orchestrator/worktree/ownership/ownership.py`, `src/hscaffold/extension/adapter/ai/README.md`, `src/hscaffold/extension/adapter/ai/antigravity/README.md`, `src/hscaffold/extension/adapter/ai/antigravity/antigravity.py`, `src/hscaffold/extension/adapter/ai/claude/README.md`, `src/hscaffold/extension/adapter/ai/claude/claude.py`, `src/hscaffold/extension/adapter/ai/codex/README.md`, `src/hscaffold/extension/adapter/ai/codex/codex.py`, `src/hscaffold/extension/adapter/ai/common/README.md`, `src/hscaffold/extension/adapter/ai/common/md.py`, `src/hscaffold/extension/adapter/ai/cursor/README.md`, `src/hscaffold/extension/adapter/ai/cursor/cursor.py`, `src/hscaffold/extension/adapter/ai/gemini/README.md`, `src/hscaffold/extension/adapter/ai/gemini/gemini.py`, `src/hscaffold/extension/adapter/ai/opencode/README.md`, `src/hscaffold/extension/adapter/ai/opencode/opencode.py`, `src/hscaffold/extension/adapter/ai/output.py`, `src/hscaffold/extension/adapter/ai/tool.py`, `src/hscaffold/extension/adapter/pm/README.md`, `src/hscaffold/extension/adapter/pm/notion/README.md`, `src/hscaffold/extension/adapter/pm/notion/client/client.py`, `src/hscaffold/extension/adapter/pm/notion/notion.py`, `src/hscaffold/extension/adapter/pm/notion/reader/reader.py`, `src/hscaffold/extension/catalog/README.md`, `src/hscaffold/extension/catalog/provider/provider.py`, `src/hscaffold/extension/pack/README.md`, `src/hscaffold/extension/pack/generic/README.md`, `src/hscaffold/extension/pack/generic/generic.py`, `src/hscaffold/extension/pack/pack.py`, `src/hscaffold/extension/pack/python/README.md`, `src/hscaffold/extension/pack/python/python.py`, `src/hscaffold/extension/pack/typescript/README.md`, `src/hscaffold/extension/pack/typescript/toolchain/toolchain.py`, `src/hscaffold/extension/pack/typescript/typescript.py`, `src/hscaffold/model/README.md`, `src/hscaffold/model/core/call/README.md`, `src/hscaffold/model/core/call/catalog/catalog.py`, `src/hscaffold/model/core/call/entry/__init__.py`, `src/hscaffold/model/core/call/entry/entry.py`, `src/hscaffold/model/core/call/entry/exception/__init__.py`, `src/hscaffold/model/core/call/entry/exception/retry_policy_entry_exceptions.py`, `src/hscaffold/model/core/config/README.md`, `src/hscaffold/model/core/config/company/company.py`, `src/hscaffold/model/core/config/language/command/set/__init__.py`, `src/hscaffold/model/core/config/language/command/set/exception/__init__.py`, `src/hscaffold/model/core/config/language/command/set/exception/language_command_set_exceptions.py`, `src/hscaffold/model/core/config/language/command/set/set.py`, `src/hscaffold/model/core/config/language/config.py`, `src/hscaffold/model/core/config/orchestrator/config.py`, `src/hscaffold/model/core/config/spec/config.py`, `src/hscaffold/model/core/entry/__init__.py`, `src/hscaffold/model/core/entry/count/__init__.py`, `src/hscaffold/model/core/entry/count/count.py`, `src/hscaffold/model/core/entry/count/exception/__init__.py`, `src/hscaffold/model/core/entry/count/exception/count_entry_exceptions.py`, `src/hscaffold/model/core/entry/group/__init__.py`, `src/hscaffold/model/core/entry/group/exception/__init__.py`, `src/hscaffold/model/core/entry/group/exception/count_group_exceptions.py`, `src/hscaffold/model/core/entry/group/group.py`, `src/hscaffold/model/core/entry/listing/__init__.py`, `src/hscaffold/model/core/entry/listing/exception/__init__.py`, `src/hscaffold/model/core/entry/listing/exception/list_entry_exceptions.py`, `src/hscaffold/model/core/entry/listing/listing.py`, `src/hscaffold/model/core/entry/text/__init__.py`, `src/hscaffold/model/core/entry/text/exception/__init__.py`, `src/hscaffold/model/core/entry/text/exception/text_entry_exceptions.py`, `src/hscaffold/model/core/entry/text/text.py`, `src/hscaffold/model/core/entry/value/__init__.py`, `src/hscaffold/model/core/entry/value/exception/__init__.py`, `src/hscaffold/model/core/entry/value/exception/json_entry_exceptions.py`, `src/hscaffold/model/core/entry/value/value.py`, `src/hscaffold/model/core/http/README.md`, `src/hscaffold/model/core/http/request/request.py`, `src/hscaffold/model/core/packaging/marketplace/agent/agent.py`, `src/hscaffold/model/core/packaging/marketplace/agent/extension/__init__.py`, `src/hscaffold/model/core/packaging/marketplace/agent/extension/exception/__init__.py`, `src/hscaffold/model/core/packaging/marketplace/agent/extension/exception/manifest_extension_exceptions.py`, `src/hscaffold/model/core/packaging/marketplace/agent/extension/extension.py`, `src/hscaffold/model/core/packaging/marketplace/catalogue/catalogue.py`, `src/hscaffold/model/core/packaging/marketplace/catalogue/owner/__init__.py`, `src/hscaffold/model/core/packaging/marketplace/catalogue/owner/exception/__init__.py`, `src/hscaffold/model/core/packaging/marketplace/catalogue/owner/exception/marketplace_owner_exceptions.py`, `src/hscaffold/model/core/packaging/marketplace/catalogue/owner/owner.py`, `src/hscaffold/model/core/packaging/marketplace/mcp/entry/__init__.py`, `src/hscaffold/model/core/packaging/marketplace/mcp/entry/entry.py`, `src/hscaffold/model/core/packaging/marketplace/mcp/entry/exception/__init__.py`, `src/hscaffold/model/core/packaging/marketplace/mcp/entry/exception/mcp_server_entry_exceptions.py`, `src/hscaffold/model/core/packaging/marketplace/mcp/mcp.py`, `src/hscaffold/model/engine/brief/untrusted/exception/__init__.py`, `src/hscaffold/model/engine/brief/untrusted/exception/untrusted_briefs_exceptions.py`, `src/hscaffold/model/engine/brief/untrusted/template/__init__.py`, `src/hscaffold/model/engine/brief/untrusted/template/template.py`, `src/hscaffold/model/engine/brief/untrusted/untrusted.py`, `src/hscaffold/model/engine/managed/README.md`, `src/hscaffold/model/engine/managed/layer/change/change.py`, `src/hscaffold/model/engine/managed/layer/extension/extension.py`, `src/hscaffold/model/engine/managed/layer/item/item.py`, `src/hscaffold/model/engine/managed/override/report.py`, `src/hscaffold/model/engine/managed/override/target/__init__.py`, `src/hscaffold/model/engine/managed/override/target/exception/__init__.py`, `src/hscaffold/model/engine/managed/override/target/exception/override_target_exceptions.py`, `src/hscaffold/model/engine/managed/override/target/target.py`, `src/hscaffold/model/engine/managed/safety/mcp/server/server.py`, `src/hscaffold/model/engine/managed/settings/part/part.py`, `src/hscaffold/model/engine/orchestrator/README.md`, `src/hscaffold/model/engine/orchestrator/fix/routing/route/__init__.py`, `src/hscaffold/model/engine/orchestrator/fix/routing/route/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/fix/routing/route/exception/fix_route_exceptions.py`, `src/hscaffold/model/engine/orchestrator/fix/routing/route/route.py`, `src/hscaffold/model/engine/orchestrator/fix/routing/routing.py`, `src/hscaffold/model/engine/orchestrator/limit/credit/README.md`, `src/hscaffold/model/engine/orchestrator/limit/credit/policy/policy.py`, `src/hscaffold/model/engine/orchestrator/limit/credit/policy/provider/__init__.py`, `src/hscaffold/model/engine/orchestrator/limit/credit/policy/provider/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/limit/credit/policy/provider/exception/provider_budget_exceptions.py`, `src/hscaffold/model/engine/orchestrator/limit/credit/policy/provider/provider.py`, `src/hscaffold/model/engine/orchestrator/run/agent/kind/catalog/catalog.py`, `src/hscaffold/model/engine/orchestrator/run/agent/kind/table/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/agent/kind/table/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/run/agent/kind/table/exception/agent_kind_table_exceptions.py`, `src/hscaffold/model/engine/orchestrator/run/agent/kind/table/table.py`, `src/hscaffold/model/engine/orchestrator/run/journal/README.md`, `src/hscaffold/model/engine/orchestrator/run/journal/call/call.py`, `src/hscaffold/model/engine/orchestrator/run/journal/call/usage/usage.py`, `src/hscaffold/model/engine/orchestrator/run/progress/README.md`, `src/hscaffold/model/engine/orchestrator/run/progress/report/report.py`, `src/hscaffold/model/engine/orchestrator/run/shaping/shaping.py`, `src/hscaffold/model/engine/orchestrator/worktree/integration/result/result.py`, `src/hscaffold/model/extension/adapter/ai/headless/command/command.py`, `src/hscaffold/model/extension/adapter/ai/headless/command/variable/__init__.py`, `src/hscaffold/model/extension/adapter/ai/headless/command/variable/exception/__init__.py`, `src/hscaffold/model/extension/adapter/ai/headless/command/variable/exception/environment_variable_exceptions.py`, `src/hscaffold/model/extension/adapter/ai/headless/command/variable/variable.py`, `src/hscaffold/model/extension/adapter/ai/run/output/output.py`, `src/hscaffold/model/extension/adapter/ai/run/result/result.py`, `src/hscaffold/model/extension/adapter/pm/README.md`, `src/hscaffold/model/extension/adapter/pm/notion/database/database.py`, `src/hscaffold/model/extension/adapter/pm/notion/page/page.py`, `src/hscaffold/model/extension/catalog/README.md`, `src/hscaffold/model/extension/catalog/provider/provider.py`, `src/hscaffold/model/extension/catalog/provider/reasoning/__init__.py`, `src/hscaffold/model/extension/catalog/provider/reasoning/exception/__init__.py`, `src/hscaffold/model/extension/catalog/provider/reasoning/exception/provider_reasoning_exceptions.py`, `src/hscaffold/model/extension/catalog/provider/reasoning/reasoning.py`, `src/hscaffold/model/extension/catalog/provider/tier/__init__.py`, `src/hscaffold/model/extension/catalog/provider/tier/exception/__init__.py`, `src/hscaffold/model/extension/catalog/provider/tier/exception/provider_tiers_exceptions.py`, `src/hscaffold/model/extension/catalog/provider/tier/tier.py`, `src/hscaffold/model/extension/pack/ci/step/step.py`, `src/hscaffold/model/extension/pack/description/description.py`, `src/hscaffold/model/extension/pack/description/style/__init__.py`, `src/hscaffold/model/extension/pack/description/style/exception/__init__.py`, `src/hscaffold/model/extension/pack/description/style/exception/extension_comment_style_exceptions.py`, `src/hscaffold/model/extension/pack/description/style/style.py`, `src/hscaffold/model/module/adoption/README.md`, `src/hscaffold/model/module/adoption/importer/map/map.py`, `src/hscaffold/model/module/adoption/install/rendering/rendering.py`, `src/hscaffold/model/module/adoption/report/count/count.py`, `src/hscaffold/model/module/adoption/report/report.py`, `src/hscaffold/model/module/board/README.md`, `src/hscaffold/model/module/board/issue/report/report.py`, `src/hscaffold/model/module/board/watch/catalog/catalog.py`, `src/hscaffold/model/module/board/watch/catalog/reason/__init__.py`, `src/hscaffold/model/module/board/watch/catalog/reason/exception/__init__.py`, `src/hscaffold/model/module/board/watch/catalog/reason/exception/watch_reason_texts_exceptions.py`, `src/hscaffold/model/module/board/watch/catalog/reason/reason.py`, `src/hscaffold/model/module/lifecycle/README.md`, `src/hscaffold/model/module/lifecycle/doctor/diagnostic/diagnostic.py`, `src/hscaffold/model/module/lifecycle/doctor/diagnostic/manifest/__init__.py`, `src/hscaffold/model/module/lifecycle/doctor/diagnostic/manifest/exception/__init__.py`, `src/hscaffold/model/module/lifecycle/doctor/diagnostic/manifest/exception/diagnostic_manifests_exceptions.py`, `src/hscaffold/model/module/lifecycle/doctor/diagnostic/manifest/manifest.py`, `src/hscaffold/model/module/lifecycle/workflow/resolved/resolved.py`, `src/hscaffold/model/module/mcp/README.md`, `src/hscaffold/model/module/mcp/answer/answer.py`, `src/hscaffold/model/module/mcp/catalog/catalog.py`, `src/hscaffold/model/module/mcp/catalog/entry/entry.py`, `src/hscaffold/model/module/mcp/description/description.py`, `src/hscaffold/model/module/mcp/schema/__init__.py`, `src/hscaffold/model/module/mcp/schema/exception/__init__.py`, `src/hscaffold/model/module/mcp/schema/exception/mcp_json_schema_exceptions.py`, `src/hscaffold/model/module/mcp/schema/schema.py`, `src/hscaffold/model/module/qa/README.md`, `src/hscaffold/model/module/qa/persona/answer/answer.py`, `src/hscaffold/model/module/qa/persona/answer/exception/__init__.py`, `src/hscaffold/model/module/qa/persona/answer/exception/persona_answer_exceptions.py`, `src/hscaffold/model/module/qa/persona/answer/record/__init__.py`, `src/hscaffold/model/module/qa/persona/answer/record/record.py`, `src/hscaffold/model/module/qa/release/manifest/manifest.py`, `src/hscaffold/model/module/qa/release/verdict/verdict.py`, `src/hscaffold/model/module/qa/runner/run/record/record.py`, `src/hscaffold/model/module/qa/scenario/answer/answer.py`, `src/hscaffold/model/module/qa/scenario/answer/rule/rule.py`, `src/hscaffold/model/module/qa/verdict/count/kind/__init__.py`, `src/hscaffold/model/module/qa/verdict/count/kind/exception/__init__.py`, `src/hscaffold/model/module/qa/verdict/count/kind/exception/finding_counts_exceptions.py`, `src/hscaffold/model/module/qa/verdict/count/kind/kind.py`, `src/hscaffold/model/module/qa/verdict/entry/__init__.py`, `src/hscaffold/model/module/qa/verdict/entry/entry.py`, `src/hscaffold/model/module/qa/verdict/entry/exception/__init__.py`, `src/hscaffold/model/module/qa/verdict/entry/exception/persona_verdict_entry_exceptions.py`, `src/hscaffold/model/module/qa/verdict/model.py`, `src/hscaffold/model/module/qa/verdict/verdict.py`, `src/hscaffold/model/module/rule/README.md`, `src/hscaffold/model/module/rule/efficiency/epic/epic.py`, `src/hscaffold/model/module/rule/efficiency/phase/phase.py`, `src/hscaffold/model/module/rule/efficiency/ticket/ticket.py`, `src/hscaffold/model/module/rule/registry/enforcement/__init__.py`, `src/hscaffold/model/module/rule/registry/enforcement/enforcement.py`, `src/hscaffold/model/module/rule/registry/enforcement/exception/__init__.py`, `src/hscaffold/model/module/rule/registry/enforcement/exception/rule_enforcement_exceptions.py`, `src/hscaffold/model/module/rule/registry/registry.py`, `src/hscaffold/model/module/rule/report/report.py`, `src/hscaffold/model/module/setup/README.md`, `src/hscaffold/model/module/setup/interview/README.md`, `src/hscaffold/model/module/setup/interview/fragment/fragment.py`, `src/hscaffold/model/module/setup/interview/fragment/topic/question/__init__.py`, `src/hscaffold/model/module/setup/interview/fragment/topic/question/exception/__init__.py`, `src/hscaffold/model/module/setup/interview/fragment/topic/question/exception/question_options_exceptions.py`, `src/hscaffold/model/module/setup/interview/fragment/topic/question/question.py`, `src/hscaffold/model/module/setup/interview/fragment/topic/topic.py`, `src/hscaffold/model/module/setup/interview/panel/brief/brief.py`, `src/hscaffold/model/module/setup/interview/panel/brief/role/__init__.py`, `src/hscaffold/model/module/setup/interview/panel/brief/role/exception/__init__.py`, `src/hscaffold/model/module/setup/interview/panel/brief/role/exception/panel_role_briefs_exceptions.py`, `src/hscaffold/model/module/setup/interview/panel/brief/role/role.py`, `src/hscaffold/model/module/setup/interview/panel/brief/technique/__init__.py`, `src/hscaffold/model/module/setup/interview/panel/brief/technique/exception/__init__.py`, `src/hscaffold/model/module/setup/interview/panel/brief/technique/exception/panel_technique_briefs_exceptions.py`, `src/hscaffold/model/module/setup/interview/panel/brief/technique/technique.py`, `src/hscaffold/model/module/setup/language/choice/choice.py`, `src/hscaffold/model/module/setup/summary/summary.py`, `src/hscaffold/model/module/spec/README.md`, `src/hscaffold/model/module/spec/change/proposal/proposal.py`, `src/hscaffold/model/module/spec/contradiction/vocabulary/vocabulary.py`, `src/hscaffold/model/module/ticket/README.md`, `src/hscaffold/model/module/ticket/run/refusal/refusal.py`, `src/hscaffold/model/module/ticket/run/sandbox/host/__init__.py`, `src/hscaffold/model/module/ticket/run/sandbox/host/exception/__init__.py`, `src/hscaffold/model/module/ticket/run/sandbox/host/exception/sandbox_git_hosts_exceptions.py`, `src/hscaffold/model/module/ticket/run/sandbox/host/host.py`, `src/hscaffold/model/module/ticket/run/sandbox/sandbox.py`, `src/hscaffold/model/module/ticket/schedule/calibration/calibration.py`, `src/hscaffold/model/module/ticket/schedule/entry/__init__.py`, `src/hscaffold/model/module/ticket/schedule/entry/hour/__init__.py`, `src/hscaffold/model/module/ticket/schedule/entry/hour/exception/__init__.py`, `src/hscaffold/model/module/ticket/schedule/entry/hour/exception/hour_entry_exceptions.py`, `src/hscaffold/model/module/ticket/schedule/entry/hour/hour.py`, `src/hscaffold/model/module/ticket/schedule/external/__init__.py`, `src/hscaffold/model/module/ticket/schedule/external/exception/__init__.py`, `src/hscaffold/model/module/ticket/schedule/external/exception/external_group_exceptions.py`, `src/hscaffold/model/module/ticket/schedule/external/external.py`, `src/hscaffold/model/module/ticket/schedule/graph/graph.py`, `src/hscaffold/model/module/ticket/schedule/hour/hour.py`, `src/hscaffold/model/module/ticket/schedule/node/exception/__init__.py`, `src/hscaffold/model/module/ticket/schedule/node/exception/graph_ticket_exceptions.py`, `src/hscaffold/model/module/ticket/schedule/node/node.py`, `src/hscaffold/model/module/ticket/schedule/plan/plan.py`, `src/hscaffold/model/module/ticket/schedule/size/exception/__init__.py`, `src/hscaffold/model/module/ticket/schedule/size/exception/size_calibration_exceptions.py`, `src/hscaffold/model/module/ticket/schedule/size/size.py`, `src/hscaffold/model/module/ticket/schedule/timeline/timeline.py`, `src/hscaffold/model/module/ticket/timing/call/call.py`, `src/hscaffold/model/module/ticket/timing/total/total.py`, `src/hscaffold/module/adoption/README.md`, `src/hscaffold/module/adoption/importer/importer.py`, `src/hscaffold/module/adoption/importer/map/map.py`, `src/hscaffold/module/adoption/importer/plan/plan.py`, `src/hscaffold/module/adoption/importer/view/view.py`, `src/hscaffold/module/adoption/inference/answer/answer.py`, `src/hscaffold/module/adoption/install/config/config.py`, `src/hscaffold/module/adoption/install/install.py`, `src/hscaffold/module/adoption/install/report/report.py`, `src/hscaffold/module/adoption/install/rule/rule.py`, `src/hscaffold/module/adoption/install/view/view.py`, `src/hscaffold/module/board/README.md`, `src/hscaffold/module/board/issue/form/form.py`, `src/hscaffold/module/lifecycle/README.md`, `src/hscaffold/module/lifecycle/doctor/doctor.py`, `src/hscaffold/module/lifecycle/override/figure/figure.py`, `src/hscaffold/module/lifecycle/upgrade/diff/diff.py`, `src/hscaffold/module/lifecycle/upgrade/render/render.py`, `src/hscaffold/module/lifecycle/upgrade/upgrade.py`, `src/hscaffold/module/lifecycle/workflow/custom/custom.py`, `src/hscaffold/module/lifecycle/workflow/difference/difference.py`, `src/hscaffold/module/lifecycle/workflow/extension/extension.py`, `src/hscaffold/module/mcp/README.md`, `src/hscaffold/module/mcp/answer/answer.py`, `src/hscaffold/module/mcp/dispatch/dispatch.py`, `src/hscaffold/module/mcp/server/server.py`, `src/hscaffold/module/mcp/tool/doctor/doctor.py`, `src/hscaffold/module/qa/README.md`, `src/hscaffold/module/qa/contract/contract.py`, `src/hscaffold/module/qa/persona/agent/agent.py`, `src/hscaffold/module/qa/persona/roster/roster.py`, `src/hscaffold/module/qa/report/run/run.py`, `src/hscaffold/module/qa/report/text/text.py`, `src/hscaffold/module/qa/scenario/delta/delta.py`, `src/hscaffold/module/qa/scenario/run/run.py`, `src/hscaffold/module/qa/verdict/rule/persona/persona.py`, `src/hscaffold/module/qa/verdict/rule/tally/tally.py`, `src/hscaffold/module/qa/verdict/run/run.py`, `src/hscaffold/module/qa/verdict/store/store.py`, `src/hscaffold/module/rule/README.md`, `src/hscaffold/module/rule/check/check.py`, `src/hscaffold/module/rule/check/gap/gap.py`, `src/hscaffold/module/rule/draft/addition.py`, `src/hscaffold/module/rule/efficiency/check/check.py`, `src/hscaffold/module/rule/efficiency/collect/collect.py`, `src/hscaffold/module/rule/efficiency/fact/fact.py`, `src/hscaffold/module/rule/enforcer/registry/file.py`, `src/hscaffold/module/rule/enforcer/registry/registry.py`, `src/hscaffold/module/rule/hook/guard/role/role.py`, `src/hscaffold/module/setup/README.md`, `src/hscaffold/module/setup/generation/pack/set.py`, `src/hscaffold/module/setup/generation/pipeline/render.py`, `src/hscaffold/module/setup/generation/step/file/file.py`, `src/hscaffold/module/setup/init/summary/summary.py`, `src/hscaffold/module/setup/interview/catalog/catalog.py`, `src/hscaffold/module/setup/interview/facilitation/agent/headless/headless.py`, `src/hscaffold/module/spec/README.md`, `src/hscaffold/module/spec/change/check/check.py`, `src/hscaffold/module/spec/change/flow.py`, `src/hscaffold/module/spec/change/merge/merge.py`, `src/hscaffold/module/spec/change/plan/plan.py`, `src/hscaffold/module/spec/change/proposal/file.py`, `src/hscaffold/module/spec/contradiction/value/value.py`, `src/hscaffold/module/spec/folder/folder.py`, `src/hscaffold/module/spec/inventory/inventory.py`, `src/hscaffold/module/spec/inventory/owner/owner.py`, `src/hscaffold/module/spec/page/template/template.py`, `src/hscaffold/module/ticket/README.md`, `src/hscaffold/module/ticket/agent/request/request.py`, `src/hscaffold/module/ticket/review/fix/fix.py`, `src/hscaffold/module/ticket/run/integration/integration.py`, `src/hscaffold/module/ticket/run/run.py`, `src/hscaffold/module/ticket/run/wave/wave.py`, `src/hscaffold/module/ticket/run/worker/worker.py`, `src/hscaffold/module/ticket/schedule/calibration/calibration.py`, `src/hscaffold/module/ticket/schedule/chart/chart.py`, `src/hscaffold/module/ticket/schedule/graph/graph.py`, `src/hscaffold/module/ticket/schedule/lane/lane.py`, `src/hscaffold/module/ticket/schedule/page/page.py`, `src/hscaffold/module/ticket/schedule/pilot/pilot.py`, `src/hscaffold/module/ticket/schedule/plan/plan.py`, `src/hscaffold/module/ticket/timing/step/step.py`, `src/hscaffold/module/ticket/timing/timing.py`, `tests/contract/ai/contract.py`, `tests/contract/ai/opencode/output/test_output.py`, `tests/contract/ai/opencode/template/test_catalog.py`, `tests/contract/ai/opencode/test_headless.py`, `tests/contract/language/pack/contract.py`, `tests/contract/mcp/catalog/test_catalog.py`, `tests/contract/mcp/server/test_untrusted.py`, `tests/convention/README.md`, `tests/convention/catalog/rule_catalog.py`, `tests/convention/fixtures/model-dict-field/src/hscaffold/model/order/order.py.txt`, `tests/convention/scanner/field/model_dict.py`, `tests/convention/scanner/field/test_model_dict.py`, `tests/core/config/company/test_company.py`, `tests/core/config/test_routing_tool.py`, `tests/core/http/exchange/factory/test_factory.py`, `tests/engine/brief/check/test_check.py`, `tests/engine/brief/render/test_render.py`, `tests/engine/managed/file/key/key/test_dispatch.py`, `tests/engine/managed/file/toml/toml/test_merge.py`, `tests/engine/managed/file/toml/toml/test_report.py`, `tests/engine/managed/generation/scan/mcp/mcp/test_servers.py`, `tests/engine/managed/layer/agent/test_agent.py`, `tests/engine/managed/layer/application/test_application.py`, `tests/engine/managed/layer/merge/test_merge.py`, `tests/engine/managed/layer/rule/test_rule.py`, `tests/engine/managed/layer/stand_in_layering.py`, `tests/engine/managed/layer/test_base.py`, `tests/engine/managed/layer/workflow/test_workflow.py`, `tests/engine/managed/override/company/test_company.py`, `tests/engine/managed/override/override/neutral/test_target.py`, `tests/engine/managed/override/override/test_generation.py`, `tests/engine/managed/override/override/test_team.py`, `tests/engine/managed/override/override/test_toml.py`, `tests/engine/orchestrator/fix/router/test_route.py`, `tests/engine/orchestrator/pack/check/test_check.py`, `tests/engine/orchestrator/routing/test_routing.py`, `tests/engine/orchestrator/run/agent/call/call/test_limit.py`, `tests/engine/orchestrator/run/agent/call/call/test_record.py`, `tests/engine/orchestrator/run/agent/call/usage/test_usage.py`, `tests/engine/orchestrator/run/agent/retry/test_retry.py`, `tests/engine/orchestrator/run/agent/test_request.py`, `tests/engine/orchestrator/run/journal/call/test_call.py`, `tests/engine/orchestrator/run/journal/shaping/test_shaping.py`, `tests/engine/orchestrator/worktree/handoff/test_forward.py`, `tests/engine/orchestrator/worktree/handoff/test_glob.py`, `tests/engine/orchestrator/worktree/handoff/test_integration.py`, `tests/engine/orchestrator/worktree/handoff/test_tests_first.py`, `tests/extension/adapter/ai/antigravity/output/test_output.py`, `tests/extension/adapter/ai/antigravity/test_headless.py`, `tests/extension/adapter/ai/claude/claude/test_headless.py`, `tests/extension/adapter/ai/claude/claude/test_tool.py`, `tests/extension/adapter/ai/codex/output/test_output.py`, `tests/extension/adapter/ai/codex/test_headless.py`, `tests/extension/adapter/ai/codex/test_lacks.py`, `tests/extension/adapter/ai/cursor/output/test_output.py`, `tests/extension/adapter/ai/cursor/test_headless.py`, `tests/extension/adapter/ai/cursor/test_lacks.py`, `tests/extension/adapter/ai/gemini/output/test_output.py`, `tests/extension/adapter/ai/gemini/test_headless.py`, `tests/extension/adapter/ai/output/stand_in_reader.py`, `tests/extension/adapter/ai/output/test_reader.py`, `tests/extension/adapter/http/test_client.py`, `tests/extension/adapter/pm/notion/client/test_client.py`, `tests/extension/catalog/provider/test_file.py`, `tests/extension/pack/generic/test_description.py`, `tests/extension/pack/python/test_description.py`, `tests/extension/pack/python/test_other_operations.py`, `tests/extension/pack/typescript/typescript/test_operations.py`, `tests/model/core/call/catalog/test_catalog.py`, `tests/model/core/call/entry/exception/test_retry_policy_entry_exceptions.py`, `tests/model/core/call/entry/test_entry.py`, `tests/model/core/config/company/test_company.py`, `tests/model/core/config/harness/config/test_config.py`, `tests/model/core/config/language/command/set/test_set.py`, `tests/model/core/config/language/test_commands.py`, `tests/model/core/config/language/test_config.py`, `tests/model/core/config/orchestrator/test_config.py`, `tests/model/core/config/spec/test_config.py`, `tests/model/core/entry/count/test_count.py`, `tests/model/core/entry/group/test_group.py`, `tests/model/core/entry/listing/test_listing.py`, `tests/model/core/entry/text/test_text.py`, `tests/model/core/entry/value/test_value.py`, `tests/model/core/http/request/test_request.py`, `tests/model/core/packaging/marketplace/agent/test_agent.py`, `tests/model/core/packaging/marketplace/catalogue/owner/test_owner.py`, `tests/model/core/packaging/marketplace/catalogue/test_catalogue.py`, `tests/model/core/packaging/marketplace/mcp/test_mcp.py`, `tests/model/engine/brief/untrusted/template/test_template.py`, `tests/model/engine/brief/untrusted/test_untrusted.py`, `tests/model/engine/managed/layer/change/test_change.py`, `tests/model/engine/managed/layer/extension/test_extension.py`, `tests/model/engine/managed/layer/item/test_item.py`, `tests/model/engine/managed/override/target/exception/test_override_target_exceptions.py`, `tests/model/engine/managed/override/target/test_target.py`, `tests/model/engine/managed/override/test_report.py`, `tests/model/engine/managed/safety/mcp/server/test_server.py`, `tests/model/engine/managed/settings/part/test_part.py`, `tests/model/engine/orchestrator/fix/routing/route/test_route.py`, `tests/model/engine/orchestrator/fix/routing/test_routing.py`, `tests/model/engine/orchestrator/limit/credit/policy/provider/test_provider.py`, `tests/model/engine/orchestrator/limit/credit/policy/test_policy.py`, `tests/model/engine/orchestrator/run/agent/kind/catalog/test_catalog.py`, `tests/model/engine/orchestrator/run/agent/kind/table/exception/test_agent_kind_table_exceptions.py`, `tests/model/engine/orchestrator/run/agent/kind/table/test_table.py`, `tests/model/engine/orchestrator/run/journal/call/test_call.py`, `tests/model/engine/orchestrator/run/journal/call/usage/test_usage.py`, `tests/model/engine/orchestrator/run/journal/task/test_shaping.py`, `tests/model/engine/orchestrator/run/shaping/test_shaping.py`, `tests/model/engine/orchestrator/worktree/integration/result/test_result.py`, `tests/model/extension/adapter/ai/headless/command/test_command.py`, `tests/model/extension/adapter/ai/headless/command/variable/test_variable.py`, `tests/model/extension/adapter/ai/run/output/test_output.py`, `tests/model/extension/adapter/ai/run/output/test_shaping.py`, `tests/model/extension/adapter/pm/notion/database/test_database.py`, `tests/model/extension/adapter/pm/notion/page/test_page.py`, `tests/model/extension/catalog/provider/reasoning/test_reasoning.py`, `tests/model/extension/catalog/provider/test_provider.py`, `tests/model/extension/catalog/provider/tier/test_tier.py`, `tests/model/extension/pack/ci/step/test_step.py`, `tests/model/extension/pack/description/style/test_style.py`, `tests/model/extension/pack/description/test_description.py`, `tests/model/module/adoption/importer/map/test_map.py`, `tests/model/module/adoption/install/rendering/test_rendering.py`, `tests/model/module/adoption/report/count/test_count.py`, `tests/model/module/board/issue/report/test_report.py`, `tests/model/module/board/watch/catalog/reason/exception/test_watch_reason_texts_exceptions.py`, `tests/model/module/board/watch/catalog/reason/test_reason.py`, `tests/model/module/board/watch/catalog/test_catalog.py`, `tests/model/module/lifecycle/doctor/diagnostic/manifest/test_manifest.py`, `tests/model/module/lifecycle/doctor/diagnostic/test_diagnostic.py`, `tests/model/module/lifecycle/workflow/resolved/test_resolved.py`, `tests/model/module/mcp/answer/test_answer.py`, `tests/model/module/mcp/catalog/entry/test_entry.py`, `tests/model/module/mcp/description/test_description.py`, `tests/model/module/mcp/schema/test_schema.py`, `tests/model/module/qa/persona/answer/record/test_record.py`, `tests/model/module/qa/persona/answer/test_answer.py`, `tests/model/module/qa/release/manifest/test_manifest.py`, `tests/model/module/qa/release/verdict/test_verdict.py`, `tests/model/module/qa/scenario/answer/rule/test_rule.py`, `tests/model/module/qa/verdict/count/kind/test_kind.py`, `tests/model/module/qa/verdict/entry/test_entry.py`, `tests/model/module/qa/verdict/test_model.py`, `tests/model/module/qa/verdict/test_verdict.py`, `tests/model/module/rule/efficiency/ticket/test_ticket.py`, `tests/model/module/rule/registry/enforcement/test_enforcement.py`, `tests/model/module/rule/registry/test_registry.py`, `tests/model/module/rule/registry/test_without.py`, `tests/model/module/setup/interview/fragment/topic/question/test_question.py`, `tests/model/module/setup/interview/fragment/topic/test_topic.py`, `tests/model/module/setup/interview/panel/brief/role/test_role.py`, `tests/model/module/setup/interview/panel/brief/technique/test_technique.py`, `tests/model/module/setup/interview/panel/brief/test_brief.py`, `tests/model/module/setup/summary/test_summary.py`, `tests/model/module/spec/change/proposal/test_proposal.py`, `tests/model/module/spec/contradiction/vocabulary/test_vocabulary.py`, `tests/model/module/ticket/run/sandbox/host/test_host.py`, `tests/model/module/ticket/run/sandbox/test_sandbox.py`, `tests/model/module/ticket/schedule/calibration/test_calibration.py`, `tests/model/module/ticket/schedule/entry/hour/test_hour.py`, `tests/model/module/ticket/schedule/external/test_external.py`, `tests/model/module/ticket/schedule/graph/test_graph.py`, `tests/model/module/ticket/schedule/hour/test_hour.py`, `tests/model/module/ticket/schedule/node/test_node.py`, `tests/model/module/ticket/schedule/plan/test_plan.py`, `tests/model/module/ticket/schedule/size/test_size.py`, `tests/model/module/ticket/schedule/timeline/test_timeline.py`, `tests/model/module/ticket/timing/call/test_call.py`, `tests/model/module/ticket/timing/total/test_total.py`, `tests/module/adoption/importer/importer/helpers.py`, `tests/module/adoption/importer/importer/test_create.py`, `tests/module/adoption/install/install/test_confirmation.py`, `tests/module/adoption/install/rule/test_rule.py`, `tests/module/board/issue/form/form/test_github.py`, `tests/module/board/watch/classifier/test_classifier.py`, `tests/module/lifecycle/doctor/test_health.py`, `tests/module/lifecycle/doctor/test_problems.py`, `tests/module/lifecycle/doctor/test_scopes.py`, `tests/module/lifecycle/workflow/extension/extension/test_merges.py`, `tests/module/lifecycle/workflow/extension/extension/test_resolve.py`, `tests/module/mcp/answer/test_answer.py`, `tests/module/mcp/catalog/test_catalog.py`, `tests/module/mcp/dispatch/test_dispatch.py`, `tests/module/mcp/tool/doctor/test_doctor.py`, `tests/module/qa/persona/agent/test_agent.py`, `tests/module/qa/persona/roster/test_roster.py`, `tests/module/qa/report/text/conftest.py`, `tests/module/qa/scenario/run/stand_in_agent.py`, `tests/module/qa/verdict/rule/tally/test_tally.py`, `tests/module/qa/verdict/run/run/test_abort.py`, `tests/module/qa/verdict/run/run/test_judging.py`, `tests/module/rule/efficiency/epic/fact/test_fact.py`, `tests/module/rule/efficiency/fact/test_fact.py`, `tests/module/rule/efficiency/fact/test_journal.py`, `tests/module/rule/efficiency/report/variant/test_run.py`, `tests/module/rule/enforcer/registry/test_file.py`, `tests/module/rule/pack/file/helpers.py`, `tests/module/setup/init/summary/summary/test_build.py`, `tests/module/setup/interview/facilitation/agent/headless/test_headless.py`, `tests/module/spec/change/proposal/test_file.py`, `tests/module/ticket/agent/request/test_request.py`, `tests/module/ticket/done/check/stand_in_pack.py`, `tests/module/ticket/run/wave/credit/test_credit.py`, `tests/module/ticket/run/worker/test_worker.py`, `tests/module/ticket/schedule/calibration/test_calibration.py`, `tests/module/ticket/schedule/chart/test_chart.py`, `tests/module/ticket/schedule/day/test_day.py`, `tests/module/ticket/schedule/graph/test_graph.py`, `tests/module/ticket/schedule/lane/test_lane.py`, `tests/module/ticket/schedule/page/test_page.py`, `tests/module/ticket/schedule/plan/test_plan.py`, `tests/module/ticket/timing/test_timing.py`, `tests/module/ticket/verdict/verdict/test_route.py`, `tests/packaging/marketplace/test_check.py`, `tests/packaging/marketplace/test_plugin.py`

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `AGENT.md` | T9.71 |
| `docs/technical/coding-rules.md` | T9.71 |
| `mkdocs.yml` | T9.68 |
| `packaging/README.md` | T9.68 |
| `pyproject.toml` | free |
| `src/hscaffold/README.md` | free |
| `src/hscaffold/command/README.md` | free |
| `src/hscaffold/core/README.md` | free |
| `src/hscaffold/engine/README.md` | free |
| `src/hscaffold/extension/README.md` | free |
| `src/hscaffold/extension/adapter/README.md` | free |
| `src/hscaffold/extension/adapter/ai/README.md` | T9.71 |
| `src/hscaffold/extension/adapter/capture/README.md` | free |
| `src/hscaffold/extension/adapter/git/README.md` | free |
| `src/hscaffold/extension/adapter/pm/README.md` | T9.71 |
| `src/hscaffold/extension/pack/README.md` | T9.71 |
| `src/hscaffold/model/README.md` | T9.71 |
| `src/hscaffold/model/engine/orchestrator/README.md` | T9.71 |
| `src/hscaffold/model/module/setup/README.md` | T9.71 |
| `src/hscaffold/model/module/spec/README.md` | T9.71 |
| `src/hscaffold/module/README.md` | free |
| `src/hscaffold/module/spec/README.md` | T9.71 |
| `uv.lock` | free |

The other 17 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/model/module/ticket/verdict, src/hscaffold/module/ticket/done, src/hscaffold/module/ticket/finish, src/hscaffold/module/ticket/push, src/hscaffold/module/ticket/verdict, tests/module/ticket/done, tests/module/ticket/finish, tests/module/ticket/verdict). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

| Folder | Python files | Open tickets adding files |
| --- | --- | --- |
| `tests/module/ticket/done/check` | 5 of 5 | T9.71 |
| `tests/module/ticket/done/check/gate` | 4 of 5 | none |
| `tests/module/ticket/finish/finish` | 5 of 5 | none |
| `tests/module/ticket/finish/fixup/fixup` | 4 of 5 | none |
| `tests/module/ticket/verdict/verdict` | 5 of 5 | T9.71 |

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T9.28

Commits on `origin/develop`: `020d4d960` T9.28: keep what every session loads under its budget; `ea9ecb375` T9.28: The rules of the agent calls and the runnables.

- `hscaffold.core.file.lock.lock`: class `FileLock`
  - `WINDOWS_NAME: ClassVar[str]`
  - `POSIX_MODULE: ClassVar[str]`
  - `WINDOWS_MODULE: ClassVar[str]`
  - `def __init__(self, path: Path, logger: Optional[Logger]=None) -> None`
  - `@property def held(self) -> bool`
  - `def try_acquire(self) -> bool`
  - `def acquire(self, timeout_s: float, poll_interval_s: float=0.05) -> None`
  - `def release(self) -> None`
  - `async def wait(self, timeout_s: float, poll_interval_s: float=0.05) -> None`
- `hscaffold.core.packaging.download.download`: class `PackageDownload(AsyncRunnable)`
  - `def __init__(self, url: str, path: Path, timeout_s: float, chunk_size_bytes: int, logger: Optional[Logger]=None) -> None`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`
- `hscaffold.core.packaging.download.factory.factory`: class `PackageDownloadFactory(RunnableFactory[PackageDownload])`
  - `def __init__(self, url: str, path: Path, timeout_s: float, chunk_size_bytes: int, logger: Optional[Logger]=None) -> None`
  - `def create(self) -> PackageDownload`
- `hscaffold.core.packaging.listing.listing`: class `RegistryListing(PackagingProcess)`
  - `def __init__(self, interpreter: Path, script: Path, logger: Optional[Logger]=None) -> None`
- `hscaffold.core.packaging.process.factory.factory`: class `PackagingProcessFactory(RunnableFactory[PackagingProcess])`
  - `def __init__(self, arguments: List[str], logger: Optional[Logger]=None) -> None`
  - `def create(self) -> PackagingProcess`
- `hscaffold.core.packaging.process.process`: class `PackagingProcess(AsyncRunnable)`
  - `def __init__(self, arguments: List[str], logger: Optional[Logger]=None) -> None`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`
- `hscaffold.engine.orchestrator.notify.sink.webhook.webhook`: class `WebhookSink(NotifySink)`
  - `ALLOWED_SCHEMES: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, config: NotifySinkConfig, store: Optional[CredentialStore]=None, timeout_s: float=OrchestratorNotifyConfig.TIMEOUT_S, logger: Optional[Logger]=None) -> None`
  - `async def deliver(self, notification: Notification) -> None`
- `hscaffold.engine.orchestrator.worktree.scratch.empty.empty`: class `EmptyFolder(ScratchSpace)`
  - `def __init__(self, project: Path, folder: Optional[Path]=None, logger: Optional[Logger]=None) -> None`
  - `async def prepare(self) -> ScratchArea`
  - `async def verify(self) -> None`
  - `async def dispose(self) -> None`
- `hscaffold.engine.orchestrator.worktree.scratch.unisolated.unisolated`: class `UnisolatedFolder(ScratchSpace)`
  - `def __init__(self, project: Path, folder: Optional[Path]=None, logger: Optional[Logger]=None) -> None`
  - `async def prepare(self) -> ScratchArea`
  - `async def verify(self) -> None`
  - `async def dispose(self) -> None`
- `hscaffold.module.board.release.publish.index.folder.folder`: class `FolderIndex(ArtefactIndex)`
  - `FILE_SCHEME: ClassVar[str]`
  - `LOCAL_HOST: ClassVar[str]`
  - `HANDLED_SCHEMES: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, root: Path, logger: Optional[Logger]=None) -> None`
  - `def handles(self, publish_to: str) -> bool`
  - `async def sha256(self, record: ReleaseArtefactRecord, version: str) -> Optional[str]`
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
  - `DEFINITION_LINE: ClassVar[str]`
  - `PUBLISH_LINE: ClassVar[str]`
  - `def __init__(self, root: Path, version: Optional[str]=None, dry_run: bool=False, local: bool=False, host: Optional[GitHostAdapter]=None, packs: Optional[PackSet]=None, console: Optional[TerminalConsole]=None, guard: Optional[ApprovalGuard]=None, listing: bool=False, logger: Optional[Logger]=None) -> None`
  - `async def release(self) -> int`
- `hscaffold.module.ticket.assignee.assignee`: class `TicketAssignee(TicketFlow)`
  - `CONFIRM_QUESTION: ClassVar[str]`
  - `LEAVE_QUESTION: ClassVar[str]`
  - `ASSIGNED_LINE: ClassVar[str]`
  - `LEFT_LINE: ClassVar[str]`
  - `ANSWER_FROM: ClassVar[str]`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole]=None, lookup: Optional[AdapterLookup]=None, home: Optional[Path]=None, settings: Optional[PersonalSettingsFile]=None, claims: Optional[ClaimFile]=None, clock: Optional[Callable[[], datetime]]=None, logger: Optional[Logger]=None) -> None`
  - `def active(self) -> bool`
  - `def write_line(self, ticket_id: str) -> None`
  - `async def ensure(self, ticket_ids: Sequence[str]) -> List[str]`
  - `async def require(self, ticket_id: str) -> None`
- `hscaffold.module.ticket.finish.finish`: class `TicketFinish(AsyncRunnable)`
  - `BRANCH: ClassVar[str]`
  - `MESSAGE: ClassVar[str]`
  - `TICKET_FILE: ClassVar[str]`
  - `COMMIT_EVENT: ClassVar[str]`
  - `PULL_REQUEST_EVENT: ClassVar[str]`
  - `NO_PULL_REQUEST_EVENT: ClassVar[str]`
  - `FOREIGN_LINE: ClassVar[str]`
  - `COMMIT_LINE: ClassVar[str]`
  - `PULL_REQUEST_LINE: ClassVar[str]`
  - `NO_PULL_REQUEST_LINE: ClassVar[str]`
  - `FINISH_LOCK: ClassVar[str]`
  - `LOCK_TIMEOUT_S: ClassVar[float]`
  - `def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole]=None, host: Optional[GitHostAdapter]=None, mergeable: Optional[MergeableFileSet]=None, git: Optional[GitProcess]=None, packs: Optional[PackSet]=None, logger: Optional[Logger]=None) -> None`
  - `def title(self) -> str`
  - `def message(self) -> str`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`
- `hscaffold.module.ticket.finish.fixup.fixup`: class `TicketFixup(AsyncRunnable)`
  - `EVENT: ClassVar[str]`
  - `PUSHED_LINE: ClassVar[str]`
  - `PULL_REQUEST_LINE: ClassVar[str]`
  - `NOTHING_LINE: ClassVar[str]`
  - `DRY_RUN_LINE: ClassVar[str]`
  - `def __init__(self, root: Path, ticket_id: str, subject: str, paths: Sequence[str], dry_run: bool=False, console: Optional[TerminalConsole]=None, host: Optional[GitHostAdapter]=None, mergeable: Optional[MergeableFileSet]=None, packs: Optional[PackSet]=None, git: Optional[GitProcess]=None, logger: Optional[Logger]=None) -> None`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`
- `hscaffold.module.ticket.progress.status.status`: class `TicketStatus(TicketFlow)`
  - `STOPPED_EVENT: ClassVar[str]`
  - `NO_REASON: ClassVar[str]`
  - `NO_RUN_TEXT: ClassVar[str]`
  - `USAGE_TEXT: ClassVar[str]`
  - `TICKET_FILE: ClassVar[str]`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole]=None, meter: Optional[MachineMeter]=None, pulls: Optional[PullRequestSource]=None, sleep: Optional[Callable[[float], Awaitable[None]]]=None, clock: Optional[Callable[[], datetime]]=None, logger: Optional[Logger]=None) -> None`
  - `async def record_stop(self, ticket_id: str, reason: Optional[str]) -> None`
  - `async def sources(self, refs: Optional[List[str]]) -> List[JournalProgressSource]`
  - `async def status(self, refs: Optional[List[str]]=None, watch: bool=False, stopped: bool=False, run: Optional[str]=None, reason: Optional[str]=None) -> ExitCode`

### T9.47

Commits on `origin/develop`: `c15163b5d` T9.47: Pack kinds for skills, hooks and MCP servers.

- `hscaffold.command.hscaffold`: class `HscaffoldCommand`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `VERSION_HELP: ClassVar[str]`
  - `def __init__(self, version: Optional[PackageVersion]=None, probe: Optional[ModeProbe]=None, telemetry: Optional[Telemetry]=None, logger: Optional[Logger]=None) -> None`
  - `def application(self) -> typer.Typer`
  - `def main() -> None`
- `hscaffold.command.pack`: class `PackCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `ADD_HELP: ClassVar[str]`
  - `UPDATE_HELP: ClassVar[str]`
  - `REMOVE_HELP: ClassVar[str]`
  - `KIND_HELP: ClassVar[str]`
  - `SOURCE_HELP: ClassVar[str]`
  - `PACK_NAME_HELP: ClassVar[str]`
  - `VERSION_HELP: ClassVar[str]`
  - `YES_HELP: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def register(self, app: typer.Typer) -> None`
  - `def add(self, ctx: typer.Context, kind: Annotated[PackKind, typer.Argument(metavar='KIND', help=PackCommand.KIND_HELP)], source: Annotated[str, typer.Argument(metavar='SOURCE', help=PackCommand.SOURCE_HELP)], version: Annotated[Optional[str], typer.Option('--version', help=PackCommand.VERSION_HELP)]=None, yes: Annotated[bool, typer.Option('--yes', help=PackCommand.YES_HELP)]=False) -> None`
  - `def update(self, ctx: typer.Context, kind: Annotated[PackKind, typer.Argument(metavar='KIND', help=PackCommand.KIND_HELP)], name: Annotated[str, typer.Argument(metavar='NAME', help=PackCommand.PACK_NAME_HELP)], version: Annotated[Optional[str], typer.Option('--version', help=PackCommand.VERSION_HELP)]=None, yes: Annotated[bool, typer.Option('--yes', help=PackCommand.YES_HELP)]=False) -> None`
  - `def remove(self, ctx: typer.Context, kind: Annotated[PackKind, typer.Argument(metavar='KIND', help=PackCommand.KIND_HELP)], name: Annotated[str, typer.Argument(metavar='NAME', help=PackCommand.PACK_NAME_HELP)], yes: Annotated[bool, typer.Option('--yes', help=PackCommand.YES_HELP)]=False) -> None`
- `hscaffold.engine.managed.generation.scan.pack.pack`: class `PackScan`
  - `HOOK_FILE: ClassVar[str]`
  - `SERVER_FILE: ClassVar[str]`
  - `QUESTION: ClassVar[str]`
  - `ANSWER_FROM: ClassVar[str]`
  - `def __init__(self, console: Optional[TerminalConsole]=None, scan: Optional[SafetyScan]=None, mcp_check: Optional[McpServerCheck]=None, logger: Optional[Logger]=None) -> None`
  - `def findings(self, content: PackContent) -> List[SafetyScanFinding]`
  - `def server_findings(self, content: PackContent) -> List[McpFinding]`
  - `def review(self, content: PackContent) -> bool`
- `hscaffold.engine.managed.pack.hook.hook`: class `PackHookRender`
  - `EVENT_HOOKS: ClassVar[Dict[PackHookEvent, HookName]]`
  - `SURFACES: ClassVar[Dict[str, Tuple[str, PackHookShape, Optional[str], int]]]`
  - `MATCHER_SEPARATOR: ClassVar[str]`
  - `EVERY_TOOL: ClassVar[str]`
  - `def __init__(self, packs: PinnedPacks, logger: Optional[Logger]=None) -> None`
  - `def surface(self, adapter: AiToolAdapter) -> Optional[str]`
  - `def apply(self, adapter: AiToolAdapter, path: str, text: str) -> str`
  - `def lacks(self, adapter: AiToolAdapter) -> List[Lack]`
- `hscaffold.engine.managed.pack.pack`: class `PinnedPacks`
  - `def __init__(self, root: Path, source: Optional[PackSource]=None, content: Optional[PackContentFile]=None, logger: Optional[Logger]=None) -> None`
  - `def contents(self) -> List[PackContent]`
  - `def skills(self) -> List[Tuple[PackPin, SkillDefinition]]`
  - `def hooks(self) -> List[Tuple[PackPin, PackHookEntry]]`
  - `def servers(self) -> List[Tuple[PackPin, PackServerEntry]]`
- `hscaffold.engine.managed.pack.server.server`: class `PackServerRender`
  - `TEMPLATE_PREFIX: ClassVar[str]`
  - `SURFACES: ClassVar[Dict[str, Tuple[PackServerShape, str, str]]]`
  - `def __init__(self, packs: PinnedPacks, key_files: Optional[KeyManagedFile]=None, logger: Optional[Logger]=None) -> None`
  - `def paths(self, adapter: AiToolAdapter, scope: AiToolScope) -> List[str]`
  - `def apply(self, adapter: AiToolAdapter, path: str, text: str) -> str`
- `hscaffold.engine.managed.pack.skill.skill`: class `PackSkillRender`
  - `TEMPLATE_PREFIX: ClassVar[str]`
  - `def __init__(self, packs: PinnedPacks, logger: Optional[Logger]=None) -> None`
  - `def files(self, adapter: AiToolAdapter, scope: AiToolScope) -> List[FileSpec]`
  - `def text(self, spec: FileSpec) -> Optional[str]`
- `hscaffold.engine.managed.render.render`: class `AdapterFileRender`
  - `def __init__(self, scope_root: Path, agents: Optional[AgentPackResolver]=None, neutral: Optional[NeutralOverride]=None, packs: Optional[PinnedPacks]=None, logger: Optional[Logger]=None) -> None`
  - `def pack(self) -> AgentPack`
  - `def files(self, adapter: AiToolAdapter, config: HarnessConfig, scope: AiToolScope) -> List[FileSpec]`
  - `def lacks(self, adapter: AiToolAdapter) -> List[Lack]`
  - `def render(self, adapter: AiToolAdapter, spec: FileSpec, templates: Sequence[Template], config: HarnessConfig) -> str`
- `hscaffold.extension.registry.source.clash.clash`: class `PackClash`
  - `RESERVED_PREFIX: ClassVar[str]`
  - `ENGINE_EXECUTABLE: ClassVar[str]`
  - `def __init__(self, skills: Optional[SkillPackFile]=None, logger: Optional[Logger]=None) -> None`
  - `def reserved(self) -> List[str]`
  - `def check_skills(self, skills: Sequence[SkillDefinition]) -> None`
  - `def check_hooks(self, hooks: PackHooks) -> None`
  - `def check_servers(self, servers: PackServers) -> None`
- `hscaffold.extension.registry.source.content.content`: class `PackContentFile`
  - `KINDS: ClassVar[Tuple[PackKind, ...]]`
  - `def __init__(self, layout: Optional[PackLayout]=None, manifests: Optional[PackManifestFile]=None, skills: Optional[PackSkillFile]=None, hooks: Optional[PackHookFile]=None, servers: Optional[PackServerFile]=None, clash: Optional[PackClash]=None, logger: Optional[Logger]=None) -> None`
  - `def read(self, pin: PackPin, folder: Path, names: Sequence[str]) -> PackContent`
- `hscaffold.extension.registry.source.content.document.document`: class `PackDocumentFile`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def load(self, folder: Path, model: Type[DocumentT]) -> DocumentT`
- `hscaffold.extension.registry.source.exception`: re-exports `SEPackSourceBaseError`, `SEPackSourceClashError`, `SEPackSourceContentError`, `SEPackSourceCredentialError`, `SEPackSourceEngineRangeError`, `SEPackSourceError`, `SEPackSourceIndexError`, `SEPackSourceIndexMissingError`, `SEPackSourceIndexNameError`, `SEPackSourceIndexUnsignedError`, `SEPackSourceLayoutError`, `SEPackSourceLockError`, `SEPackSourceManifestError`, `SEPackSourceNotNeutralError`, `SEPackSourceReadError`, `SEPackSourceSignatureError`, `SEPackSourceUnreachableError`, `SEPackSourceUnsignedError`, `SEPackSourceWithdrawnError`, `SEPackSourceWriteError`
- `hscaffold.extension.registry.source.exception.pack_source_errors`: class `SEPackSourceError(SEError)`; class `SEPackSourceBaseError(SEPackSourceError)`; class `SEPackSourceClashError(SEPackSourceError)`; class `SEPackSourceContentError(SEPackSourceError)`; class `SEPackSourceCredentialError(SEPackSourceError)`; class `SEPackSourceEngineRangeError(SEPackSourceError)`; class `SEPackSourceIndexError(SEPackSourceError)`; class `SEPackSourceIndexMissingError(SEPackSourceError)`; class `SEPackSourceIndexNameError(SEPackSourceError)`; class `SEPackSourceIndexUnsignedError(SEPackSourceError)`; class `SEPackSourceLayoutError(SEPackSourceError)`; class `SEPackSourceLockError(SEPackSourceError)`; class `SEPackSourceManifestError(SEPackSourceError)`; class `SEPackSourceNotNeutralError(SEPackSourceError)`; class `SEPackSourceReadError(SEPackSourceError)`; class `SEPackSourceSignatureError(SEPackSourceError)`; class `SEPackSourceUnreachableError(SEPackSourceError)`; class `SEPackSourceUnsignedError(SEPackSourceError)`; class `SEPackSourceWithdrawnError(SEPackSourceError)`; class `SEPackSourceWriteError(SEPackSourceError)`
- `hscaffold.extension.registry.source.hook.hook`: class `PackHookFile`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def read(self, folder: Path) -> PackHooks`
- `hscaffold.extension.registry.source.layout.layout`: class `PackLayout`
  - `COMMON: ClassVar[Tuple[str, ...]]`
  - `SKILL_FOLDER: ClassVar[str]`
  - `SKILL_FILE: ClassVar[str]`
  - `MARKDOWN_SUFFIX: ClassVar[str]`
  - `SCRIPT_MARK: ClassVar[bytes]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def allowed(self, kind: PackKind, name: str) -> bool`
  - `def check(self, kind: PackKind, folder: Path, names: Sequence[str]) -> None`
- `hscaffold.extension.registry.source.server.server`: class `PackServerFile`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def read(self, folder: Path) -> PackServers`
- `hscaffold.extension.registry.source.skill.skill`: class `PackSkillFile`
  - `def __init__(self, skills: Optional[SkillPackFile]=None, logger: Optional[Logger]=None) -> None`
  - `def names(self, folder: Path) -> List[str]`
  - `def read(self, folder: Path) -> List[SkillDefinition]`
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
- `hscaffold.model.extension.registry.source.content.content`: class `PackContent(BaseModel)`
  - `FIELDS: ClassVar[Dict[PackKind, str]]`
  - `pin: PackPin`
  - `skills: List[SkillDefinition]`
  - `hooks: List[PackHookEntry]`
  - `servers: List[PackServerEntry]`
- `hscaffold.model.extension.registry.source.content.exception`: re-exports `SEInvalidPackContentException`, `SEPackContentInvalidHooks`, `SEPackContentInvalidPin`, `SEPackContentInvalidServers`, `SEPackContentInvalidSkills`, `SEPackContentMixedKinds`
- `hscaffold.model.extension.registry.source.content.exception.pack_content_exceptions`: class `SEInvalidPackContentException(SEInvalidModelException)`; class `SEPackContentInvalidHooks(SEInvalidPackContentException)`; class `SEPackContentInvalidPin(SEInvalidPackContentException)`; class `SEPackContentInvalidServers(SEInvalidPackContentException)`; class `SEPackContentInvalidSkills(SEInvalidPackContentException)`; class `SEPackContentMixedKinds(SEInvalidPackContentException)`
- `hscaffold.model.extension.registry.source.enums`: class `PackKind(StrEnum)`
- `hscaffold.model.extension.registry.source.hook.entry.entry`: class `PackHookEntry(BaseModel)`
  - `NAME_PATTERN: ClassVar[str]`
  - `TIMEOUT_S_MIN: ClassVar[int]`
  - `TIMEOUT_S_MAX: ClassVar[int]`
  - `name: str`
  - `event: PackHookEvent`
  - `matcher: List[AgentTool]`
  - `command: str`
  - `timeout_s: int`
  - `@property def executable(self) -> str`
- `hscaffold.model.extension.registry.source.hook.entry.exception`: re-exports `SEInvalidPackHookEntryException`, `SEPackHookEntryInvalidCommand`, `SEPackHookEntryInvalidEvent`, `SEPackHookEntryInvalidMatcher`, `SEPackHookEntryInvalidName`, `SEPackHookEntryInvalidTimeout`
- `hscaffold.model.extension.registry.source.hook.entry.exception.pack_hook_entry_exceptions`: class `SEInvalidPackHookEntryException(SEInvalidModelException)`; class `SEPackHookEntryInvalidCommand(SEInvalidPackHookEntryException)`; class `SEPackHookEntryInvalidEvent(SEInvalidPackHookEntryException)`; class `SEPackHookEntryInvalidMatcher(SEInvalidPackHookEntryException)`; class `SEPackHookEntryInvalidName(SEInvalidPackHookEntryException)`; class `SEPackHookEntryInvalidTimeout(SEInvalidPackHookEntryException)`
- `hscaffold.model.extension.registry.source.hook.enums`: class `PackHookEvent(StrEnum)`; class `PackHookShape(StrEnum)`
- `hscaffold.model.extension.registry.source.hook.exception`: re-exports `SEInvalidPackHooksException`, `SEPackHooksDuplicateName`, `SEPackHooksInvalidHooks`
- `hscaffold.model.extension.registry.source.hook.exception.pack_hooks_exceptions`: class `SEInvalidPackHooksException(SEInvalidModelException)`; class `SEPackHooksDuplicateName(SEInvalidPackHooksException)`; class `SEPackHooksInvalidHooks(SEInvalidPackHooksException)`
- `hscaffold.model.extension.registry.source.hook.hook`: class `PackHooks(BaseModel)`
  - `FILE_NAME: ClassVar[str]`
  - `hooks: List[PackHookEntry]`
  - `def find(self, name: str) -> Optional[PackHookEntry]`
- `hscaffold.model.extension.registry.source.server.entry.entry`: class `PackServerEntry(BaseModel)`
  - `NAME_PATTERN: ClassVar[str]`
  - `ENV_PATTERN: ClassVar[str]`
  - `SCHEMES: ClassVar[Tuple[str, ...]]`
  - `name: str`
  - `command: Optional[str]`
  - `args: List[str]`
  - `url: Optional[str]`
  - `env: List[str]`
  - `tools: List[str]`
- … 39 more line(s) left out: read the files above.

### T9.59

Commits on `origin/develop`: `256f58e49` T9.59: Review and verdicts.

- `hscaffold.model.module.ticket.done.report.exception`: re-exports `SEDoneReportInvalidBase`, `SEDoneReportInvalidChanged`, `SEDoneReportInvalidReused`, `SEDoneReportInvalidTicket`, `SEDoneReportInvalidVerdicts`, `SEInvalidDoneReportException`
- `hscaffold.model.module.ticket.done.report.exception.done_report_exceptions`: class `SEInvalidDoneReportException(SEInvalidModelException)`; class `SEDoneReportInvalidBase(SEInvalidDoneReportException)`; class `SEDoneReportInvalidChanged(SEInvalidDoneReportException)`; class `SEDoneReportInvalidReused(SEInvalidDoneReportException)`; class `SEDoneReportInvalidTicket(SEInvalidDoneReportException)`; class `SEDoneReportInvalidVerdicts(SEInvalidDoneReportException)`
- `hscaffold.model.module.ticket.done.report.report`: class `DoneReport(BaseModel)`
  - `ticket: str`
  - `base: Optional[str]`
  - `changed: List[str]`
  - `verdicts: List[DoneVerdict]`
  - `reused: bool`
  - `@property def passed(self) -> bool`
  - `@property def failed(self) -> List[DoneVerdict]`
- `hscaffold.model.module.ticket.explanation.answer.answer`: class `ExplanationAnswer(BaseModel)`
  - `explain: str`
  - `implementation: str`
- `hscaffold.model.module.ticket.explanation.answer.exception`: re-exports `SEExplanationAnswerInvalidExplain`, `SEExplanationAnswerInvalidImplementation`, `SEInvalidExplanationAnswerException`
- `hscaffold.model.module.ticket.explanation.answer.exception.explanation_answer_exceptions`: class `SEInvalidExplanationAnswerException(SEInvalidModelException)`; class `SEExplanationAnswerInvalidExplain(SEInvalidExplanationAnswerException)`; class `SEExplanationAnswerInvalidImplementation(SEInvalidExplanationAnswerException)`
- `hscaffold.model.module.ticket.verdict.record.exception`: re-exports `SEInvalidVerdictRecordException`, `SEVerdictRecordInvalidBaseCommit`, `SEVerdictRecordInvalidChecks`, `SEVerdictRecordInvalidCode`, `SEVerdictRecordInvalidFiles`, `SEVerdictRecordInvalidPassed`, `SEVerdictRecordInvalidTicket`, `SEVerdictRecordPassedMismatch`
- `hscaffold.model.module.ticket.verdict.record.exception.verdict_record_exceptions`: class `SEInvalidVerdictRecordException(SEInvalidModelException)`; class `SEVerdictRecordInvalidBaseCommit(SEInvalidVerdictRecordException)`; class `SEVerdictRecordInvalidChecks(SEInvalidVerdictRecordException)`; class `SEVerdictRecordInvalidCode(SEInvalidVerdictRecordException)`; class `SEVerdictRecordInvalidFiles(SEInvalidVerdictRecordException)`; class `SEVerdictRecordInvalidPassed(SEInvalidVerdictRecordException)`; class `SEVerdictRecordInvalidTicket(SEInvalidVerdictRecordException)`; class `SEVerdictRecordPassedMismatch(SEInvalidVerdictRecordException)`
- `hscaffold.model.module.ticket.verdict.record.record`: class `VerdictRecord(BaseModel)`
  - `TICKET_PATTERN: ClassVar[str]`
  - `CODE_PATTERN: ClassVar[str]`
  - `COMMIT_PATTERN: ClassVar[str]`
  - `ticket: str`
  - `passed: bool`
  - `checks: List[VerdictCheck]`
  - `code: Optional[str]`
  - `files: List[str]`
  - `base_commit: Optional[str]`
  - `@property def failing(self) -> List[VerdictCheck]`
- `hscaffold.module.ticket.done.check.check`: class `DoneCheck(TicketFlow)`
  - `EVIDENCE_FOLDER: ClassVar[str]`
  - `MERGE_CHECK: ClassVar[str]`
  - `EVENT: ClassVar[str]`
  - `REUSED_EVENT: ClassVar[str]`
  - `SLOT_FOLDER: ClassVar[str]`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole]=None, packs: Optional[PackSet]=None, logger: Optional[Logger]=None) -> None`
  - `def own_files(self, ticket_id: str) -> List[str]`
  - `def code_files(self, ticket_id: str, own_files: Sequence[str]) -> List[str]`
  - `def show(self, report: DoneReport) -> None`
  - `async def check(self, ticket_id: str, own_files: Optional[Sequence[str]]=None) -> DoneReport`
- `hscaffold.module.ticket.done.check.link.link`: class `DocumentLinkCheck`
  - `NAME: ClassVar[str]`
  - `DOCUMENTS: ClassVar[Tuple[str, ...]]`
  - `CODE: ClassVar[str]`
  - `LINK: ClassVar[str]`
  - `SCHEME: ClassVar[str]`
  - `LINES: ClassVar[str]`
  - `NOT_BREAK: ClassVar[str]`
  - `def __init__(self, root: Path, logger: Optional[Logger]=None) -> None`
  - `def broken(self, text: str, document: Path) -> List[DoneFailure]`
  - `def verdict(self, folder: Path) -> Optional[DoneVerdict]`
- `hscaffold.module.ticket.explanation.exception`: re-exports `SETicketExplanationError`, `SETicketExplanationLinkBroken`, `SETicketExplanationNoAnswer`
- `hscaffold.module.ticket.explanation.exception.ticket_explanation_errors`: class `SETicketExplanationError(SETicketError)`; class `SETicketExplanationLinkBroken(SETicketExplanationError)`; class `SETicketExplanationNoAnswer(SETicketExplanationError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.module.ticket.explanation.explanation`: class `TicketExplanation(TicketFlow)`
  - `TEMPLATE_OWNER: ClassVar[Tuple[str, ...]]`
  - `TEMPLATE_FILE: ClassVar[str]`
  - `EXPLAIN_FILE: ClassVar[str]`
  - `IMPLEMENTATION_FILE: ClassVar[str]`
  - `ATTEMPTS_MAX: ClassVar[int]`
  - `NONE: ClassVar[str]`
  - `EVENT: ClassVar[str]`
  - `def __init__(self, root: Path, ticket_id: str, own_files: List[str], console: Optional[TerminalConsole]=None, agent: Optional[TicketAgent]=None, diff: Optional[ReviewDiff]=None, links: Optional[DocumentLinkCheck]=None, logger: Optional[Logger]=None) -> None`
  - `async def explain(self) -> List[Path]`
- `hscaffold.module.ticket.review.diff.diff`: class `ReviewDiff`
  - `NO_CHANGE: ClassVar[str]`
  - `INDEX_FOLDER: ClassVar[str]`
  - `INDEX_PREFIX: ClassVar[str]`
  - `def __init__(self, root: Path, git: Optional[GitProcess]=None, logger: Optional[Logger]=None) -> None`
  - `def fingerprint(self, text: str) -> str`
  - `async def text(self, own_files: Sequence[str]) -> str`
  - `async def snapshot(self, own_files: Sequence[str]) -> str`
  - `async def since(self, tree: str, own_files: Sequence[str]) -> str`
- `hscaffold.module.ticket.review.review`: class `TicketReview(TicketFlow)`
  - `FIX_ROUNDS_MAX: ClassVar[int]`
  - `FULL_EVENT: ClassVar[str]`
  - `CONFIRM_EVENT: ClassVar[str]`
  - `APPROVED_EVENT: ClassVar[str]`
  - `STOPPED_EVENT: ClassVar[str]`
  - `def __init__(self, root: Path, ticket_id: str, own_files: List[str], fixer: Callable[[List[ReviewFinding]], Awaitable[List[str]]], console: Optional[TerminalConsole]=None, agent: Optional[ReviewAgent]=None, diff: Optional[ReviewDiff]=None, lenses: Optional[ReviewLensChoice]=None, logger: Optional[Logger]=None) -> None`
  - `async def review(self) -> ReviewRecord`
- `hscaffold.module.ticket.run.exception`: re-exports `SETicketRunConflictUnresolved`, `SETicketRunDocumentClaimed`, `SETicketRunDoneFailed`, `SETicketRunError`, `SETicketRunPathMissing`, `SETicketRunPlanChangeNeeded`, `SETicketRunRebuildNeeded`, `SETicketRunTaskFailed`
- `hscaffold.module.ticket.run.exception.ticket_run_errors`: class `SETicketRunError(SETicketError)`; class `SETicketRunConflictUnresolved(SETicketRunError)`; class `SETicketRunDocumentClaimed(SETicketRunError)`; class `SETicketRunDoneFailed(SETicketRunError)`; class `SETicketRunPathMissing(SETicketRunError)`; class `SETicketRunPlanChangeNeeded(SETicketRunError)`; class `SETicketRunRebuildNeeded(SETicketRunError)`; class `SETicketRunTaskFailed(SETicketRunError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `EXIT_CODE: ClassVar[ExitCode]`
- `hscaffold.module.ticket.run.run`: class `TicketRun(AsyncRunnable)`
  - `RESUMED_EVENT: ClassVar[str]`
  - `WAVE_EVENT: ClassVar[str]`
  - `RERUN_CHANGED_EVENT: ClassVar[str]`
  - `RERUN_UNDEFINED_EVENT: ClassVar[str]`
  - `DONE_LINE: ClassVar[str]`
  - `START_LINE: ClassVar[str]`
  - `def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole]=None, adapter: Optional[AiToolAdapter]=None, load: Optional[TicketTestLoad]=None, limit: Optional[LimitGate]=None, routing: Optional[AgentRouting]=None, logger: Optional[Logger]=None) -> None`
  - `async def initialize(self) -> None`
  - `async def run(self) -> None`
  - `async def close(self) -> None`
- `hscaffold.module.ticket.verdict.fingerprint.fingerprint`: class `CodeFingerprint`
  - `ABSENT: ClassVar[str]`
  - `def __init__(self, root: Path, logger: Optional[Logger]=None) -> None`
  - `def files(self, paths: Sequence[str]) -> List[str]`
  - `def digest(self, paths: Sequence[str]) -> str`
- `hscaffold.module.ticket.verdict.record.record`: class `VerdictRecordBuilder`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def status_of(self, verdict: DoneVerdict) -> CheckStatus`
  - `def check(self, verdict: DoneVerdict, command: Sequence[str], output: Optional[str]) -> VerdictCheck`
  - `def verdict(self, check: VerdictCheck) -> DoneVerdict`
  - `def build(self, report: DoneReport, commands: Mapping[str, Sequence[str]], outputs: Mapping[str, str], code: Optional[str]=None, files: Optional[Sequence[str]]=None, base_commit: Optional[str]=None) -> VerdictRecord`
- `hscaffold.module.ticket.verdict.verdict`: class `VerdictFile`
  - `FILE_NAME: ClassVar[str]`
  - `FOLDER: ClassVar[str]`
  - `PAGE_SIZE_ITEMS: ClassVar[int]`
  - `TEMPORARY_PREFIX: ClassVar[str]`
  - `TEMPORARY_SUFFIX: ClassVar[str]`
  - `def __init__(self, git_dir: Path, ticket: str, root: Optional[Path]=None, logger: Optional[Logger]=None) -> None`
  - `@property def path(self) -> Path`
  - `def exists(self) -> bool`
  - `def write(self, record: VerdictRecord) -> Path`
  - `def changed(self, record: VerdictRecord) -> bool`
  - `def read(self) -> VerdictRecord`
  - `def page(self, offset: int=0, size_items: Optional[int]=None) -> VerdictPage`
  - `def pages(self, size_items: Optional[int]=None) -> List[VerdictPage]`
  - `def blockers(self, size_items: Optional[int]=None) -> List[FixBlocker]`

### T9.69

- Not committed on `origin/develop` or `feature/tickets` yet: its interface is not known.

### T9.71

- Not committed on `origin/develop` or `feature/tickets` yet: its interface is not known.

## 📥 Importers of the public names of the ticket's areas

A task that renames, moves, removes or changes the signature of one of these names lists it in `changes`, and every file below it has an owner task: `check_plan.py` refuses the plan otherwise (TKT-3, TKT-4).

- `hscaffold.model.module.ticket.verdict.check.check.VerdictCheck` (`src/hscaffold/model/module/ticket/verdict/check/check.py`): `src/hscaffold/model/module/ticket/verdict/page/page.py`, `src/hscaffold/model/module/ticket/verdict/record/record.py`, `src/hscaffold/module/ticket/verdict/record/record.py`, `src/hscaffold/module/ticket/verdict/verdict.py`, `tests/e2e/replay/run/run.py`, `tests/model/module/ticket/verdict/check/test_check.py`, `tests/model/module/ticket/verdict/page/test_page.py`, `tests/model/module/ticket/verdict/record/test_record.py`, `tests/module/ticket/done/check/verdict/test_verdict.py`, `tests/module/ticket/verdict/record/test_record.py` and 1 more
- `hscaffold.model.module.ticket.verdict.check.exception.verdict_check_exceptions.SEInvalidVerdictCheckException` (`src/hscaffold/model/module/ticket/verdict/check/exception/verdict_check_exceptions.py`): `src/hscaffold/model/module/ticket/verdict/check/exception/__init__.py`, `tests/model/module/ticket/verdict/check/test_check.py`
- `hscaffold.model.module.ticket.verdict.check.exception.verdict_check_exceptions.SEVerdictCheckInvalidCommand` (`src/hscaffold/model/module/ticket/verdict/check/exception/verdict_check_exceptions.py`): `src/hscaffold/model/module/ticket/verdict/check/check.py`, `src/hscaffold/model/module/ticket/verdict/check/exception/__init__.py`, `tests/model/module/ticket/verdict/check/test_check.py`
- `hscaffold.model.module.ticket.verdict.check.exception.verdict_check_exceptions.SEVerdictCheckInvalidExitCode` (`src/hscaffold/model/module/ticket/verdict/check/exception/verdict_check_exceptions.py`): `src/hscaffold/model/module/ticket/verdict/check/check.py`, `src/hscaffold/model/module/ticket/verdict/check/exception/__init__.py`, `tests/model/module/ticket/verdict/check/test_check.py`
- `hscaffold.model.module.ticket.verdict.check.exception.verdict_check_exceptions.SEVerdictCheckInvalidFailures` (`src/hscaffold/model/module/ticket/verdict/check/exception/verdict_check_exceptions.py`): `src/hscaffold/model/module/ticket/verdict/check/check.py`, `src/hscaffold/model/module/ticket/verdict/check/exception/__init__.py`, `tests/model/module/ticket/verdict/check/test_check.py`
- `hscaffold.model.module.ticket.verdict.check.exception.verdict_check_exceptions.SEVerdictCheckInvalidName` (`src/hscaffold/model/module/ticket/verdict/check/exception/verdict_check_exceptions.py`): `src/hscaffold/model/module/ticket/verdict/check/check.py`, `src/hscaffold/model/module/ticket/verdict/check/exception/__init__.py`, `tests/model/module/ticket/verdict/check/test_check.py`
- `hscaffold.model.module.ticket.verdict.check.exception.verdict_check_exceptions.SEVerdictCheckInvalidOutput` (`src/hscaffold/model/module/ticket/verdict/check/exception/verdict_check_exceptions.py`): `src/hscaffold/model/module/ticket/verdict/check/check.py`, `src/hscaffold/model/module/ticket/verdict/check/exception/__init__.py`, `tests/model/module/ticket/verdict/check/test_check.py`
- `hscaffold.model.module.ticket.verdict.check.exception.verdict_check_exceptions.SEVerdictCheckInvalidReason` (`src/hscaffold/model/module/ticket/verdict/check/exception/verdict_check_exceptions.py`): `src/hscaffold/model/module/ticket/verdict/check/check.py`, `src/hscaffold/model/module/ticket/verdict/check/exception/__init__.py`, `tests/model/module/ticket/verdict/check/test_check.py`
- `hscaffold.model.module.ticket.verdict.check.exception.verdict_check_exceptions.SEVerdictCheckInvalidStatus` (`src/hscaffold/model/module/ticket/verdict/check/exception/verdict_check_exceptions.py`): `src/hscaffold/model/module/ticket/verdict/check/check.py`, `src/hscaffold/model/module/ticket/verdict/check/exception/__init__.py`, `tests/model/module/ticket/verdict/check/test_check.py`
- `hscaffold.model.module.ticket.verdict.check.exception.verdict_check_exceptions.SEVerdictCheckStatusMismatch` (`src/hscaffold/model/module/ticket/verdict/check/exception/verdict_check_exceptions.py`): `src/hscaffold/model/module/ticket/verdict/check/check.py`, `src/hscaffold/model/module/ticket/verdict/check/exception/__init__.py`, `tests/model/module/ticket/verdict/check/test_check.py`
- `hscaffold.model.module.ticket.verdict.enums.CheckStatus` (`src/hscaffold/model/module/ticket/verdict/enums.py`): `src/hscaffold/model/module/ticket/verdict/check/check.py`, `src/hscaffold/module/ticket/verdict/record/record.py`, `src/hscaffold/module/ticket/verdict/verdict.py`, `tests/e2e/replay/run/run.py`, `tests/e2e/replay/run/test_run.py`, `tests/model/module/ticket/verdict/check/test_check.py`, `tests/model/module/ticket/verdict/test_enums.py`, `tests/module/ticket/done/check/verdict/test_verdict.py`, `tests/module/ticket/verdict/record/test_record.py`, `tests/module/ticket/verdict/verdict/test_write.py` and 1 more
- `hscaffold.model.module.ticket.verdict.page.exception.verdict_page_exceptions.SEInvalidVerdictPageException` (`src/hscaffold/model/module/ticket/verdict/page/exception/verdict_page_exceptions.py`): `src/hscaffold/model/module/ticket/verdict/page/exception/__init__.py`, `tests/model/module/ticket/verdict/page/test_page.py`
- `hscaffold.model.module.ticket.verdict.page.exception.verdict_page_exceptions.SEVerdictPageCountMismatch` (`src/hscaffold/model/module/ticket/verdict/page/exception/verdict_page_exceptions.py`): `src/hscaffold/model/module/ticket/verdict/page/exception/__init__.py`, `src/hscaffold/model/module/ticket/verdict/page/page.py`, `tests/model/module/ticket/verdict/page/test_page.py`
- `hscaffold.model.module.ticket.verdict.page.exception.verdict_page_exceptions.SEVerdictPageInvalidChecks` (`src/hscaffold/model/module/ticket/verdict/page/exception/verdict_page_exceptions.py`): `src/hscaffold/model/module/ticket/verdict/page/exception/__init__.py`, `src/hscaffold/model/module/ticket/verdict/page/page.py`, `tests/model/module/ticket/verdict/page/test_page.py`
- `hscaffold.model.module.ticket.verdict.page.exception.verdict_page_exceptions.SEVerdictPageInvalidOffset` (`src/hscaffold/model/module/ticket/verdict/page/exception/verdict_page_exceptions.py`): `src/hscaffold/model/module/ticket/verdict/page/exception/__init__.py`, `src/hscaffold/model/module/ticket/verdict/page/page.py`, `tests/model/module/ticket/verdict/page/test_page.py`
- `hscaffold.model.module.ticket.verdict.page.exception.verdict_page_exceptions.SEVerdictPageInvalidSize` (`src/hscaffold/model/module/ticket/verdict/page/exception/verdict_page_exceptions.py`): `src/hscaffold/model/module/ticket/verdict/page/exception/__init__.py`, `src/hscaffold/model/module/ticket/verdict/page/page.py`, `tests/model/module/ticket/verdict/page/test_page.py`
- `hscaffold.model.module.ticket.verdict.page.exception.verdict_page_exceptions.SEVerdictPageInvalidTotal` (`src/hscaffold/model/module/ticket/verdict/page/exception/verdict_page_exceptions.py`): `src/hscaffold/model/module/ticket/verdict/page/exception/__init__.py`, `src/hscaffold/model/module/ticket/verdict/page/page.py`, `tests/model/module/ticket/verdict/page/test_page.py`
- `hscaffold.model.module.ticket.verdict.page.page.VerdictPage` (`src/hscaffold/model/module/ticket/verdict/page/page.py`): `src/hscaffold/module/ticket/verdict/verdict.py`, `tests/model/module/ticket/verdict/page/test_page.py`, `tests/module/ticket/verdict/verdict/test_page.py`
- `hscaffold.model.module.ticket.verdict.record.exception.verdict_record_exceptions.SEInvalidVerdictRecordException` (`src/hscaffold/model/module/ticket/verdict/record/exception/verdict_record_exceptions.py`): `src/hscaffold/model/module/ticket/verdict/record/exception/__init__.py`, `tests/model/module/ticket/verdict/record/test_record.py`
- `hscaffold.model.module.ticket.verdict.record.exception.verdict_record_exceptions.SEVerdictRecordInvalidBaseCommit` (`src/hscaffold/model/module/ticket/verdict/record/exception/verdict_record_exceptions.py`): `src/hscaffold/model/module/ticket/verdict/record/exception/__init__.py`, `src/hscaffold/model/module/ticket/verdict/record/record.py`, `tests/model/module/ticket/verdict/record/test_record.py`
- `hscaffold.model.module.ticket.verdict.record.exception.verdict_record_exceptions.SEVerdictRecordInvalidChecks` (`src/hscaffold/model/module/ticket/verdict/record/exception/verdict_record_exceptions.py`): `src/hscaffold/model/module/ticket/verdict/record/exception/__init__.py`, `src/hscaffold/model/module/ticket/verdict/record/record.py`, `tests/model/module/ticket/verdict/record/test_record.py`
- `hscaffold.model.module.ticket.verdict.record.exception.verdict_record_exceptions.SEVerdictRecordInvalidCode` (`src/hscaffold/model/module/ticket/verdict/record/exception/verdict_record_exceptions.py`): `src/hscaffold/model/module/ticket/verdict/record/exception/__init__.py`, `src/hscaffold/model/module/ticket/verdict/record/record.py`, `tests/model/module/ticket/verdict/record/test_record.py`
- `hscaffold.model.module.ticket.verdict.record.exception.verdict_record_exceptions.SEVerdictRecordInvalidFiles` (`src/hscaffold/model/module/ticket/verdict/record/exception/verdict_record_exceptions.py`): `src/hscaffold/model/module/ticket/verdict/record/exception/__init__.py`, `src/hscaffold/model/module/ticket/verdict/record/record.py`, `tests/model/module/ticket/verdict/record/test_record.py`
- `hscaffold.model.module.ticket.verdict.record.exception.verdict_record_exceptions.SEVerdictRecordInvalidPassed` (`src/hscaffold/model/module/ticket/verdict/record/exception/verdict_record_exceptions.py`): `src/hscaffold/model/module/ticket/verdict/record/exception/__init__.py`, `src/hscaffold/model/module/ticket/verdict/record/record.py`, `tests/model/module/ticket/verdict/record/test_record.py`
- `hscaffold.model.module.ticket.verdict.record.exception.verdict_record_exceptions.SEVerdictRecordInvalidTicket` (`src/hscaffold/model/module/ticket/verdict/record/exception/verdict_record_exceptions.py`): `src/hscaffold/model/module/ticket/verdict/record/exception/__init__.py`, `src/hscaffold/model/module/ticket/verdict/record/record.py`, `tests/model/module/ticket/verdict/record/test_record.py`
- `hscaffold.model.module.ticket.verdict.record.exception.verdict_record_exceptions.SEVerdictRecordPassedMismatch` (`src/hscaffold/model/module/ticket/verdict/record/exception/verdict_record_exceptions.py`): `src/hscaffold/model/module/ticket/verdict/record/exception/__init__.py`, `src/hscaffold/model/module/ticket/verdict/record/record.py`, `tests/model/module/ticket/verdict/record/test_record.py`
- `hscaffold.model.module.ticket.verdict.record.record.VerdictRecord` (`src/hscaffold/model/module/ticket/verdict/record/record.py`): `src/hscaffold/module/ticket/done/check/check.py`, `src/hscaffold/module/ticket/verdict/record/record.py`, `src/hscaffold/module/ticket/verdict/verdict.py`, `tests/e2e/replay/run/run.py`, `tests/model/module/ticket/verdict/record/test_record.py`, `tests/module/ticket/verdict/verdict/helpers.py`, `tests/module/ticket/verdict/verdict/void/test_void.py`
- `hscaffold.module.ticket.done.check.check.DoneCheck` (`src/hscaffold/module/ticket/done/check/check.py`): `src/hscaffold/module/ticket/finish/finish.py`, `src/hscaffold/module/ticket/finish/fixup/fixup.py`, `src/hscaffold/module/ticket/push/diff/diff.py`, `src/hscaffold/module/ticket/review/fix/fix.py`, `src/hscaffold/module/ticket/run/run.py`, `tests/e2e/parity/review/test_done.py`, `tests/e2e/parity/run/test_worktree.py`, `tests/module/ticket/done/check/helpers.py`, `tests/module/ticket/done/check/project/test_python.py`, `tests/module/ticket/done/check/project/test_typescript.py` and 4 more
- `hscaffold.module.ticket.done.check.evidence.evidence.EvidenceFile` (`src/hscaffold/module/ticket/done/check/evidence/evidence.py`): `src/hscaffold/module/ticket/done/check/check.py`, `src/hscaffold/module/ticket/done/check/gate/factory/factory.py`, `src/hscaffold/module/ticket/done/check/gate/gate.py`, `tests/module/ticket/done/check/evidence/test_evidence.py`, `tests/module/ticket/done/check/gate/factory/test_factory.py`, `tests/module/ticket/done/check/gate/helpers.py`, `tests/module/ticket/done/check/gate/test_end.py`, `tests/module/ticket/done/check/gate/test_gate.py`, `tests/module/ticket/done/check/gate/test_temporary.py`
- `hscaffold.module.ticket.done.check.gate.factory.factory.DoneGateFactory` (`src/hscaffold/module/ticket/done/check/gate/factory/factory.py`): `src/hscaffold/module/ticket/done/check/check.py`, `tests/module/ticket/done/check/gate/factory/test_factory.py`
- `hscaffold.module.ticket.done.check.gate.gate.DoneGate` (`src/hscaffold/module/ticket/done/check/gate/gate.py`): `src/hscaffold/module/ticket/done/check/gate/factory/factory.py`, `tests/module/ticket/done/check/gate/factory/test_factory.py`, `tests/module/ticket/done/check/gate/helpers.py`, `tests/module/ticket/done/check/gate/test_end.py`, `tests/module/ticket/done/check/gate/test_gate.py`, `tests/module/ticket/done/check/gate/test_temporary.py`
- `hscaffold.module.ticket.done.check.link.link.DocumentLinkCheck` (`src/hscaffold/module/ticket/done/check/link/link.py`): `src/hscaffold/module/ticket/done/check/check.py`, `src/hscaffold/module/ticket/explanation/explanation.py`, `tests/module/ticket/done/check/link/test_link.py`
- `hscaffold.module.ticket.done.check.lock.lock.EndToEndLock` (`src/hscaffold/module/ticket/done/check/lock/lock.py`): `src/hscaffold/module/ticket/done/check/gate/factory/factory.py`, `src/hscaffold/module/ticket/done/check/gate/gate.py`, `tests/module/ticket/done/check/gate/factory/test_factory.py`, `tests/module/ticket/done/check/gate/test_end.py`, `tests/module/ticket/done/check/lock/test_lock.py`
- `hscaffold.module.ticket.done.check.output.output.ToolOutput` (`src/hscaffold/module/ticket/done/check/output/output.py`): `src/hscaffold/module/ticket/done/check/gate/gate.py`, `tests/module/ticket/done/check/output/test_output.py`
- `hscaffold.module.ticket.done.check.selection.selection.DoneSelection` (`src/hscaffold/module/ticket/done/check/selection/selection.py`): `src/hscaffold/module/ticket/done/check/check.py`, `tests/module/ticket/done/check/selection/test_selection.py`
- `hscaffold.module.ticket.done.check.slot.slot.HeavySlot` (`src/hscaffold/module/ticket/done/check/slot/slot.py`): `src/hscaffold/module/rule/hook/check/check.py`, `src/hscaffold/module/ticket/done/check/check.py`, `src/hscaffold/module/ticket/done/check/gate/factory/factory.py`, `src/hscaffold/module/ticket/done/check/gate/gate.py`, `src/hscaffold/module/ticket/done/check/lock/lock.py`, `tests/module/rule/hook/check/test_slot.py`, `tests/module/ticket/done/check/gate/factory/test_factory.py`, `tests/module/ticket/done/check/gate/helpers.py`, `tests/module/ticket/done/check/gate/test_end.py`, `tests/module/ticket/done/check/gate/test_temporary.py` and 3 more
- `hscaffold.module.ticket.done.check.tree.tree.DoneTree` (`src/hscaffold/module/ticket/done/check/tree/tree.py`): `src/hscaffold/module/ticket/done/check/check.py`, `tests/module/ticket/done/check/tree/test_scratch.py`, `tests/module/ticket/done/check/tree/test_tree.py`
- `hscaffold.module.ticket.finish.exception.ticket_finish_errors.SETicketFinishBranchRefused` (`src/hscaffold/module/ticket/finish/exception/ticket_finish_errors.py`): `src/hscaffold/module/ticket/finish/exception/__init__.py`, `src/hscaffold/module/ticket/finish/finish.py`, `src/hscaffold/module/ticket/finish/fixup/fixup.py`, `tests/module/ticket/finish/exception/test_ticket_finish_errors.py`, `tests/module/ticket/finish/finish/test_refusal.py`
- `hscaffold.module.ticket.finish.exception.ticket_finish_errors.SETicketFinishCheckFailed` (`src/hscaffold/module/ticket/finish/exception/ticket_finish_errors.py`): `src/hscaffold/module/ticket/finish/exception/__init__.py`, `src/hscaffold/module/ticket/finish/finish.py`, `tests/module/ticket/finish/exception/test_ticket_finish_errors.py`, `tests/module/ticket/finish/finish/check/test_check.py`
- `hscaffold.module.ticket.finish.exception.ticket_finish_errors.SETicketFinishConflict` (`src/hscaffold/module/ticket/finish/exception/ticket_finish_errors.py`): `src/hscaffold/module/ticket/finish/exception/__init__.py`, `src/hscaffold/module/ticket/finish/rebuild/rebuild.py`, `tests/module/ticket/finish/exception/test_ticket_finish_errors.py`, `tests/module/ticket/finish/rebuild/test_rebuild.py`
- `hscaffold.module.ticket.finish.exception.ticket_finish_errors.SETicketFinishError` (`src/hscaffold/module/ticket/finish/exception/ticket_finish_errors.py`): `src/hscaffold/module/ticket/finish/exception/__init__.py`, `src/hscaffold/module/ticket/finish/fixup/exception/ticket_fixup_errors.py`, `tests/module/ticket/finish/exception/test_ticket_finish_errors.py`, `tests/module/ticket/finish/fixup/exception/test_ticket_fixup_errors.py`
- `hscaffold.module.ticket.finish.exception.ticket_finish_errors.SETicketFinishNoChange` (`src/hscaffold/module/ticket/finish/exception/ticket_finish_errors.py`): `src/hscaffold/module/ticket/finish/exception/__init__.py`, `src/hscaffold/module/ticket/finish/rebuild/rebuild.py`, `tests/module/ticket/finish/exception/test_ticket_finish_errors.py`, `tests/module/ticket/finish/finish/test_refusal.py`, `tests/module/ticket/finish/rebuild/test_rebuild.py`
- `hscaffold.module.ticket.finish.exception.ticket_finish_errors.SETicketFinishPullRequestFailed` (`src/hscaffold/module/ticket/finish/exception/ticket_finish_errors.py`): `src/hscaffold/module/ticket/finish/exception/__init__.py`, `src/hscaffold/module/ticket/finish/publish/publish.py`, `tests/module/ticket/finish/exception/test_ticket_finish_errors.py`, `tests/module/ticket/finish/publish/test_publish.py`
- `hscaffold.module.ticket.finish.exception.ticket_finish_errors.SETicketFinishPushFailed` (`src/hscaffold/module/ticket/finish/exception/ticket_finish_errors.py`): `src/hscaffold/module/ticket/finish/exception/__init__.py`, `src/hscaffold/module/ticket/finish/publish/publish.py`, `tests/module/ticket/finish/exception/test_ticket_finish_errors.py`, `tests/module/ticket/finish/finish/test_repeat.py`, `tests/module/ticket/finish/fixup/checkout/test_checkout.py`, `tests/module/ticket/finish/fixup/fixup/test_repeat.py`, `tests/module/ticket/finish/publish/test_publish.py`
- `hscaffold.module.ticket.finish.exception.ticket_finish_errors.SETicketFinishRegenerationFailed` (`src/hscaffold/module/ticket/finish/exception/ticket_finish_errors.py`): `src/hscaffold/module/ticket/finish/exception/__init__.py`, `src/hscaffold/module/ticket/finish/rebuild/rebuild.py`, `tests/module/ticket/finish/exception/test_ticket_finish_errors.py`, `tests/module/ticket/finish/rebuild/test_rebuild.py`
- `hscaffold.module.ticket.finish.factory.factory.TicketFinishFactory` (`src/hscaffold/module/ticket/finish/factory/factory.py`): `src/hscaffold/module/ticket/group/run/run.py`, `tests/module/ticket/finish/factory/test_factory.py`
- `hscaffold.module.ticket.finish.finish.TicketFinish` (`src/hscaffold/module/ticket/finish/finish.py`): `src/hscaffold/module/ticket/finish/factory/factory.py`, `src/hscaffold/module/ticket/finish/fixup/fixup.py`, `tests/module/ticket/finish/factory/test_factory.py`, `tests/module/ticket/finish/finish/check/test_check.py`, `tests/module/ticket/finish/finish/helpers.py`, `tests/module/ticket/finish/fixup/checkout/test_checkout.py`, `tests/module/ticket/finish/fixup/commit/commit/helpers.py`, `tests/module/ticket/finish/fixup/fixup/helpers.py`, `tests/module/ticket/finish/fixup/fixup/test_repeat.py`
- `hscaffold.module.ticket.finish.fixup.checkout.checkout.FixupCheckout` (`src/hscaffold/module/ticket/finish/fixup/checkout/checkout.py`): `src/hscaffold/module/ticket/finish/fixup/fixup.py`, `tests/module/ticket/finish/fixup/checkout/test_checkout.py`
- `hscaffold.module.ticket.finish.fixup.commit.commit.FixupCommit` (`src/hscaffold/module/ticket/finish/fixup/commit/commit.py`): `src/hscaffold/module/ticket/finish/fixup/fixup.py`, `tests/module/ticket/finish/fixup/commit/commit/helpers.py`, `tests/module/ticket/finish/fixup/commit/commit/test_commit.py`
- `hscaffold.module.ticket.finish.fixup.exception.ticket_fixup_errors.SETicketFixupCheckFailed` (`src/hscaffold/module/ticket/finish/fixup/exception/ticket_fixup_errors.py`): `src/hscaffold/module/ticket/finish/fixup/exception/__init__.py`, `src/hscaffold/module/ticket/finish/fixup/fixup.py`, `tests/module/ticket/finish/fixup/exception/test_ticket_fixup_errors.py`, `tests/module/ticket/finish/fixup/fixup/test_refusal.py`
- `hscaffold.module.ticket.finish.fixup.exception.ticket_fixup_errors.SETicketFixupConflict` (`src/hscaffold/module/ticket/finish/fixup/exception/ticket_fixup_errors.py`): `src/hscaffold/module/ticket/finish/fixup/commit/commit.py`, `src/hscaffold/module/ticket/finish/fixup/exception/__init__.py`, `tests/module/ticket/finish/fixup/commit/commit/test_merge.py`, `tests/module/ticket/finish/fixup/exception/test_ticket_fixup_errors.py`
- `hscaffold.module.ticket.finish.fixup.exception.ticket_fixup_errors.SETicketFixupError` (`src/hscaffold/module/ticket/finish/fixup/exception/ticket_fixup_errors.py`): `src/hscaffold/module/ticket/finish/fixup/exception/__init__.py`, `tests/module/ticket/finish/fixup/exception/test_ticket_fixup_errors.py`
- `hscaffold.module.ticket.finish.fixup.exception.ticket_fixup_errors.SETicketFixupNotFinished` (`src/hscaffold/module/ticket/finish/fixup/exception/ticket_fixup_errors.py`): `src/hscaffold/module/ticket/finish/fixup/checkout/checkout.py`, `src/hscaffold/module/ticket/finish/fixup/exception/__init__.py`, `tests/command/ticket/ticket/test_fixup.py`, `tests/module/ticket/finish/fixup/checkout/test_checkout.py`, `tests/module/ticket/finish/fixup/exception/test_ticket_fixup_errors.py`, `tests/module/ticket/finish/fixup/fixup/test_refusal.py`
- `hscaffold.module.ticket.finish.fixup.exception.ticket_fixup_errors.SETicketFixupPathHeld` (`src/hscaffold/module/ticket/finish/fixup/exception/ticket_fixup_errors.py`): `src/hscaffold/module/ticket/finish/fixup/exception/__init__.py`, `src/hscaffold/module/ticket/finish/fixup/fixup.py`, `tests/module/ticket/finish/fixup/exception/test_ticket_fixup_errors.py`, `tests/module/ticket/finish/fixup/fixup/test_refusal.py`
- `hscaffold.module.ticket.finish.fixup.exception.ticket_fixup_errors.SETicketFixupPathUnchanged` (`src/hscaffold/module/ticket/finish/fixup/exception/ticket_fixup_errors.py`): `src/hscaffold/module/ticket/finish/fixup/exception/__init__.py`, `src/hscaffold/module/ticket/finish/fixup/fixup.py`, `tests/module/ticket/finish/fixup/exception/test_ticket_fixup_errors.py`, `tests/module/ticket/finish/fixup/fixup/test_refusal.py`
- `hscaffold.module.ticket.finish.fixup.exception.ticket_fixup_errors.SETicketFixupRefused` (`src/hscaffold/module/ticket/finish/fixup/exception/ticket_fixup_errors.py`): `src/hscaffold/module/ticket/finish/fixup/exception/__init__.py`, `src/hscaffold/module/ticket/finish/fixup/fixup.py`, `tests/command/ticket/ticket/test_fixup.py`, `tests/module/ticket/finish/fixup/exception/test_ticket_fixup_errors.py`, `tests/module/ticket/finish/fixup/fixup/test_refusal.py`
- `hscaffold.module.ticket.finish.fixup.exception.ticket_fixup_errors.SETicketFixupRemoteMoved` (`src/hscaffold/module/ticket/finish/fixup/exception/ticket_fixup_errors.py`): `src/hscaffold/module/ticket/finish/fixup/checkout/checkout.py`, `src/hscaffold/module/ticket/finish/fixup/exception/__init__.py`, `tests/module/ticket/finish/fixup/checkout/test_checkout.py`, `tests/module/ticket/finish/fixup/exception/test_ticket_fixup_errors.py`, `tests/module/ticket/finish/fixup/fixup/test_refusal.py`
- `hscaffold.module.ticket.finish.fixup.exception.ticket_fixup_errors.SETicketFixupSubjectEmpty` (`src/hscaffold/module/ticket/finish/fixup/exception/ticket_fixup_errors.py`): `src/hscaffold/module/ticket/finish/fixup/exception/__init__.py`, `src/hscaffold/module/ticket/finish/fixup/fixup.py`, `tests/module/ticket/finish/fixup/exception/test_ticket_fixup_errors.py`, `tests/module/ticket/finish/fixup/fixup/test_refusal.py`
- `hscaffold.module.ticket.finish.fixup.factory.factory.TicketFixupFactory` (`src/hscaffold/module/ticket/finish/fixup/factory/factory.py`): `src/hscaffold/command/ticket/ticket.py`, `src/hscaffold/module/board/babysit/push/push.py`, `tests/module/ticket/finish/fixup/factory/test_factory.py`
- `hscaffold.module.ticket.finish.fixup.fixup.TicketFixup` (`src/hscaffold/module/ticket/finish/fixup/fixup.py`): `src/hscaffold/module/ticket/finish/fixup/factory/factory.py`, `tests/module/ticket/finish/fixup/factory/test_factory.py`, `tests/module/ticket/finish/fixup/fixup/helpers.py`, `tests/module/ticket/finish/fixup/fixup/test_fixup.py`, `tests/module/ticket/finish/fixup/fixup/test_repeat.py`
- `hscaffold.module.ticket.finish.publish.publish.FinishPublish` (`src/hscaffold/module/ticket/finish/publish/publish.py`): `src/hscaffold/module/ticket/finish/finish.py`, `src/hscaffold/module/ticket/finish/fixup/fixup.py`, `tests/module/ticket/finish/publish/test_publish.py`
- `hscaffold.module.ticket.finish.rebuild.rebuild.FinishRebuild` (`src/hscaffold/module/ticket/finish/rebuild/rebuild.py`): `src/hscaffold/module/ticket/finish/finish.py`, `tests/module/ticket/finish/rebuild/test_rebuild.py`
- `hscaffold.module.ticket.finish.selection.selection.FinishSelection` (`src/hscaffold/module/ticket/finish/selection/selection.py`): `src/hscaffold/module/ticket/finish/finish.py`, `tests/module/ticket/finish/selection/test_selection.py`
- `hscaffold.module.ticket.push.approval.exception.ticket_push_errors.SETicketPushAwaiting` (`src/hscaffold/module/ticket/push/approval/exception/ticket_push_errors.py`): `src/hscaffold/module/board/babysit/gate/gate.py`, `src/hscaffold/module/ticket/finish/finish.py`, `src/hscaffold/module/ticket/push/approval/exception/__init__.py`, `src/hscaffold/module/ticket/push/approval/gate.py`, `tests/e2e/parity/review/test_push.py`, `tests/module/ticket/finish/finish/test_refusal.py`, `tests/module/ticket/group/run/test_run.py`, `tests/module/ticket/push/approval/exception/test_ticket_push_errors.py`, `tests/module/ticket/push/approval/gate/test_check.py`, `tests/module/ticket/run/run/notify/test_notify.py` and 2 more
- `hscaffold.module.ticket.push.approval.exception.ticket_push_errors.SETicketPushError` (`src/hscaffold/module/ticket/push/approval/exception/ticket_push_errors.py`): `src/hscaffold/module/ticket/push/approval/exception/__init__.py`, `tests/module/ticket/push/approval/exception/test_ticket_push_errors.py`
- `hscaffold.module.ticket.push.approval.exception.ticket_push_errors.SETicketPushRefused` (`src/hscaffold/module/ticket/push/approval/exception/ticket_push_errors.py`): `src/hscaffold/module/ticket/push/approval/exception/__init__.py`, `src/hscaffold/module/ticket/push/approval/gate.py`, `tests/e2e/parity/review/test_push.py`, `tests/module/board/babysit/gate/test_gate.py`, `tests/module/ticket/approval/push/test_gate.py`, `tests/module/ticket/finish/finish/test_refusal.py`, `tests/module/ticket/push/approval/exception/test_ticket_push_errors.py`, `tests/module/ticket/push/approval/gate/test_check.py`, `tests/module/ticket/run/run/test_push.py`
- `hscaffold.module.ticket.push.approval.gate.PushApprovalGate` (`src/hscaffold/module/ticket/push/approval/gate.py`): `src/hscaffold/module/board/babysit/approval/approval.py`, `src/hscaffold/module/board/babysit/gate/gate.py`, `src/hscaffold/module/ticket/finish/finish.py`, `src/hscaffold/module/ticket/finish/fixup/fixup.py`, `src/hscaffold/module/ticket/run/run.py`, `tests/e2e/parity/review/test_push.py`, `tests/module/board/babysit/approval/test_approval.py`, `tests/module/board/babysit/gate/test_gate.py`, `tests/module/ticket/approval/push/test_gate.py`, `tests/module/ticket/finish/finish/helpers.py` and 6 more
- `hscaffold.module.ticket.push.diff.diff.TicketDiff` (`src/hscaffold/module/ticket/push/diff/diff.py`): `src/hscaffold/command/ticket/ticket.py`, `tests/module/ticket/push/diff/test_diff.py`
- `hscaffold.module.ticket.verdict.exception.verdict_errors.SEVerdictError` (`src/hscaffold/module/ticket/verdict/exception/verdict_errors.py`): `src/hscaffold/module/ticket/verdict/exception/__init__.py`, `tests/module/ticket/verdict/exception/test_verdict_errors.py`
- `hscaffold.module.ticket.verdict.exception.verdict_errors.SEVerdictFileMissing` (`src/hscaffold/module/ticket/verdict/exception/verdict_errors.py`): `src/hscaffold/module/ticket/verdict/exception/__init__.py`, `src/hscaffold/module/ticket/verdict/verdict.py`, `tests/module/ticket/verdict/exception/test_verdict_errors.py`, `tests/module/ticket/verdict/verdict/test_blockers.py`, `tests/module/ticket/verdict/verdict/test_page.py`, `tests/module/ticket/verdict/verdict/test_write.py`
- `hscaffold.module.ticket.verdict.exception.verdict_errors.SEVerdictFileUnreadable` (`src/hscaffold/module/ticket/verdict/exception/verdict_errors.py`): `src/hscaffold/module/ticket/done/check/check.py`, `src/hscaffold/module/ticket/verdict/exception/__init__.py`, `src/hscaffold/module/ticket/verdict/verdict.py`, `tests/module/ticket/verdict/exception/test_verdict_errors.py`, `tests/module/ticket/verdict/verdict/test_write.py`
- `hscaffold.module.ticket.verdict.exception.verdict_errors.SEVerdictPageInvalid` (`src/hscaffold/module/ticket/verdict/exception/verdict_errors.py`): `src/hscaffold/module/ticket/verdict/exception/__init__.py`, `src/hscaffold/module/ticket/verdict/verdict.py`, `tests/module/ticket/verdict/exception/test_verdict_errors.py`, `tests/module/ticket/verdict/verdict/test_blockers.py`, `tests/module/ticket/verdict/verdict/test_page.py`
- `hscaffold.module.ticket.verdict.fingerprint.fingerprint.CodeFingerprint` (`src/hscaffold/module/ticket/verdict/fingerprint/fingerprint.py`): `src/hscaffold/module/ticket/done/check/check.py`, `src/hscaffold/module/ticket/verdict/verdict.py`, `tests/module/ticket/verdict/fingerprint/test_fingerprint.py`, `tests/module/ticket/verdict/verdict/void/test_void.py`
- `hscaffold.module.ticket.verdict.record.record.VerdictRecordBuilder` (`src/hscaffold/module/ticket/verdict/record/record.py`): `src/hscaffold/module/ticket/done/check/check.py`, `tests/module/ticket/verdict/record/test_record.py`, `tests/module/ticket/verdict/verdict/helpers.py`
- `hscaffold.module.ticket.verdict.verdict.VerdictFile` (`src/hscaffold/module/ticket/verdict/verdict.py`): `src/hscaffold/module/ticket/done/check/check.py`, `tests/e2e/parity/review/test_done.py`, `tests/e2e/parity/review/test_push.py`, `tests/e2e/replay/run/run.py`, `tests/module/ticket/done/check/reuse/helpers.py`, `tests/module/ticket/done/check/verdict/test_verdict.py`, `tests/module/ticket/finish/finish/check/test_check.py`, `tests/module/ticket/verdict/verdict/helpers.py`, `tests/module/ticket/verdict/verdict/test_page.py`, `tests/module/ticket/verdict/verdict/test_write.py` and 1 more
- `tests.module.ticket.done.check.fixed_pack_set.FixedPackSet` (`tests/module/ticket/done/check/fixed_pack_set.py`): `tests/module/ticket/done/check/helpers.py`, `tests/module/ticket/finish/finish/check/test_check.py`, `tests/module/ticket/finish/fixup/fixup/helpers.py`, `tests/module/ticket/finish/fixup/fixup/test_refusal.py`
- `tests.module.ticket.done.check.gate.helpers.a_gate` (`tests/module/ticket/done/check/gate/helpers.py`): `tests/module/ticket/done/check/gate/test_end.py`, `tests/module/ticket/done/check/gate/test_gate.py`
- `tests.module.ticket.done.check.gate.helpers.a_missing_step` (`tests/module/ticket/done/check/gate/helpers.py`): `tests/module/ticket/done/check/gate/test_gate.py`
- `tests.module.ticket.done.check.gate.helpers.a_slot` (`tests/module/ticket/done/check/gate/helpers.py`): `tests/module/ticket/done/check/gate/factory/test_factory.py`, `tests/module/ticket/done/check/gate/test_gate.py`
- `tests.module.ticket.done.check.gate.helpers.a_step` (`tests/module/ticket/done/check/gate/helpers.py`): `tests/module/ticket/done/check/gate/factory/test_factory.py`, `tests/module/ticket/done/check/gate/test_end.py`, `tests/module/ticket/done/check/gate/test_gate.py`, `tests/module/ticket/done/check/gate/test_temporary.py`
- `tests.module.ticket.done.check.gate.helpers.a_tree` (`tests/module/ticket/done/check/gate/helpers.py`): `tests/module/ticket/done/check/gate/factory/test_factory.py`, `tests/module/ticket/done/check/gate/test_end.py`, `tests/module/ticket/done/check/gate/test_gate.py`, `tests/module/ticket/done/check/gate/test_temporary.py`
- `tests.module.ticket.done.check.gate.helpers.names_of` (`tests/module/ticket/done/check/gate/helpers.py`): `tests/module/ticket/done/check/gate/test_gate.py`
- `tests.module.ticket.done.check.helpers.a_done_check` (`tests/module/ticket/done/check/helpers.py`): `tests/e2e/parity/review/test_done.py`, `tests/module/ticket/done/check/reuse/test_reuse.py`, `tests/module/ticket/done/check/test_check.py`, `tests/module/ticket/done/check/test_refusal.py`, `tests/module/ticket/done/check/verdict/test_verdict.py`, `tests/module/ticket/review/fix/test_claim.py`, `tests/module/ticket/review/fix/test_fix.py`, `tests/module/ticket/review/fix/test_routing.py`
- `tests.module.ticket.done.check.helpers.a_project` (`tests/module/ticket/done/check/helpers.py`): `tests/e2e/parity/review/conftest.py`, `tests/module/ticket/done/check/reuse/helpers.py`, `tests/module/ticket/done/check/test_check.py`, `tests/module/ticket/done/check/test_refusal.py`, `tests/module/ticket/done/check/verdict/test_verdict.py`, `tests/module/ticket/review/fix/test_claim.py`, `tests/module/ticket/review/fix/test_fix.py`, `tests/module/ticket/review/fix/test_routing.py`
- `tests.module.ticket.done.check.helpers.git` (`tests/module/ticket/done/check/helpers.py`): `tests/e2e/parity/review/test_done.py`, `tests/module/ticket/done/check/reuse/test_reuse.py`, `tests/module/ticket/review/fix/test_fix.py`
- `tests.module.ticket.done.check.helpers.push_to_origin` (`tests/module/ticket/done/check/helpers.py`): `tests/e2e/parity/review/test_done.py`, `tests/module/ticket/done/check/test_check.py`, `tests/module/ticket/done/check/verdict/test_verdict.py`
- `tests.module.ticket.done.check.helpers.run_check` (`tests/module/ticket/done/check/helpers.py`): `tests/e2e/parity/review/test_done.py`, `tests/module/ticket/done/check/reuse/test_reuse.py`, `tests/module/ticket/done/check/test_check.py`, `tests/module/ticket/done/check/test_refusal.py`, `tests/module/ticket/done/check/verdict/test_verdict.py`
- `tests.module.ticket.done.check.helpers.state` (`tests/module/ticket/done/check/helpers.py`): `tests/e2e/parity/review/test_done.py`, `tests/module/ticket/done/check/reuse/test_reuse.py`, `tests/module/ticket/done/check/test_check.py`, `tests/module/ticket/done/check/test_refusal.py`
- `tests.module.ticket.done.check.helpers.worktrees` (`tests/module/ticket/done/check/helpers.py`): `tests/module/ticket/done/check/reuse/test_reuse.py`, `tests/module/ticket/done/check/test_check.py`, `tests/module/ticket/done/check/test_refusal.py`
- `tests.module.ticket.done.check.helpers.write` (`tests/module/ticket/done/check/helpers.py`): `tests/e2e/parity/review/test_done.py`, `tests/module/ticket/done/check/reuse/helpers.py`, `tests/module/ticket/done/check/reuse/test_reuse.py`, `tests/module/ticket/done/check/test_check.py`, `tests/module/ticket/done/check/test_refusal.py`, `tests/module/ticket/done/check/verdict/test_verdict.py`
- `tests.module.ticket.done.check.project.helpers.a_done_project` (`tests/module/ticket/done/check/project/helpers.py`): `tests/module/ticket/done/check/project/test_python.py`, `tests/module/ticket/done/check/project/test_typescript.py`
- `tests.module.ticket.done.check.project.helpers.isolate` (`tests/module/ticket/done/check/project/helpers.py`): `tests/module/ticket/done/check/project/test_python.py`, `tests/module/ticket/done/check/project/test_typescript.py`
- `tests.module.ticket.done.check.project.helpers.plant_error` (`tests/module/ticket/done/check/project/helpers.py`): `tests/module/ticket/done/check/project/test_python.py`, `tests/module/ticket/done/check/project/test_typescript.py`
- `tests.module.ticket.done.check.project.helpers.require_python_tools` (`tests/module/ticket/done/check/project/helpers.py`): `tests/module/ticket/done/check/project/test_python.py`
- `tests.module.ticket.done.check.project.helpers.require_typescript_tools` (`tests/module/ticket/done/check/project/helpers.py`): `tests/module/ticket/done/check/project/test_typescript.py`
- `tests.module.ticket.done.check.project.helpers.verdict_named` (`tests/module/ticket/done/check/project/helpers.py`): `tests/module/ticket/done/check/project/test_python.py`, `tests/module/ticket/done/check/project/test_typescript.py`
- `tests.module.ticket.done.check.reuse.helpers.a_clean_project` (`tests/module/ticket/done/check/reuse/helpers.py`): `tests/module/ticket/done/check/reuse/test_reuse.py`
- `tests.module.ticket.done.check.reuse.helpers.evidence_folder` (`tests/module/ticket/done/check/reuse/helpers.py`): `tests/module/ticket/done/check/reuse/test_reuse.py`
- `tests.module.ticket.done.check.reuse.helpers.mark_evidence` (`tests/module/ticket/done/check/reuse/helpers.py`): `tests/module/ticket/done/check/reuse/test_reuse.py`
- `tests.module.ticket.done.check.reuse.helpers.rewritten` (`tests/module/ticket/done/check/reuse/helpers.py`): `tests/module/ticket/done/check/reuse/test_reuse.py`
- `tests.module.ticket.done.check.reuse.helpers.verdict_file` (`tests/module/ticket/done/check/reuse/helpers.py`): `tests/module/ticket/done/check/reuse/test_reuse.py`
- `tests.module.ticket.done.check.stand_in_pack.StandInPack` (`tests/module/ticket/done/check/stand_in_pack.py`): `tests/module/ticket/done/check/helpers.py`, `tests/module/ticket/finish/finish/check/test_check.py`, `tests/module/ticket/finish/fixup/fixup/test_refusal.py`
- `tests.module.ticket.finish.finish.helpers.a_finish` (`tests/module/ticket/finish/finish/helpers.py`): `tests/e2e/parity/review/test_push.py`, `tests/e2e/parity/review/test_review.py`, `tests/e2e/parity/run/test_worktree.py`, `tests/module/ticket/finish/finish/test_commit.py`, `tests/module/ticket/finish/finish/test_plain.py`, `tests/module/ticket/finish/finish/test_refusal.py`, `tests/module/ticket/finish/finish/test_repeat.py`
- `tests.module.ticket.finish.finish.helpers.a_project` (`tests/module/ticket/finish/finish/helpers.py`): `tests/e2e/parity/review/conftest.py`, `tests/e2e/parity/run/test_worktree.py`, `tests/module/ticket/finish/finish/check/test_check.py`, `tests/module/ticket/finish/finish/test_commit.py`, `tests/module/ticket/finish/finish/test_plain.py`, `tests/module/ticket/finish/finish/test_refusal.py`, `tests/module/ticket/finish/finish/test_repeat.py`, `tests/module/ticket/finish/fixup/checkout/test_checkout.py`, `tests/module/ticket/finish/fixup/commit/commit/helpers.py`, `tests/module/ticket/finish/fixup/fixup/helpers.py` and 1 more
- `tests.module.ticket.finish.finish.helpers.a_stand_in` (`tests/module/ticket/finish/finish/helpers.py`): `tests/e2e/parity/review/test_push.py`, `tests/e2e/parity/review/test_review.py`, `tests/e2e/parity/run/test_worktree.py`, `tests/module/ticket/finish/finish/check/test_check.py`, `tests/module/ticket/finish/finish/test_commit.py`, `tests/module/ticket/finish/finish/test_refusal.py`, `tests/module/ticket/finish/finish/test_repeat.py`, `tests/module/ticket/finish/fixup/checkout/test_checkout.py`, `tests/module/ticket/finish/fixup/fixup/helpers.py`
- `tests.module.ticket.finish.finish.helpers.committed_files` (`tests/module/ticket/finish/finish/helpers.py`): `tests/e2e/parity/review/test_push.py`, `tests/e2e/parity/run/test_worktree.py`, `tests/module/ticket/finish/finish/check/test_check.py`, `tests/module/ticket/finish/finish/test_commit.py`, `tests/module/ticket/finish/fixup/commit/commit/test_commit.py`, `tests/module/ticket/finish/fixup/fixup/test_fixup.py`, `tests/module/ticket/finish/fixup/fixup/test_repeat.py`
- `tests.module.ticket.finish.finish.helpers.events` (`tests/module/ticket/finish/finish/helpers.py`): `tests/module/ticket/finish/finish/check/test_check.py`, `tests/module/ticket/finish/finish/test_commit.py`, `tests/module/ticket/finish/finish/test_repeat.py`, `tests/module/ticket/finish/fixup/fixup/test_fixup.py`, `tests/module/ticket/finish/fixup/fixup/test_repeat.py`
- `tests.module.ticket.finish.finish.helpers.origin_of` (`tests/module/ticket/finish/finish/helpers.py`): `tests/e2e/parity/review/test_push.py`, `tests/module/ticket/finish/finish/test_commit.py`, `tests/module/ticket/finish/finish/test_plain.py`, `tests/module/ticket/finish/finish/test_repeat.py`, `tests/module/ticket/finish/fixup/checkout/test_checkout.py`, `tests/module/ticket/finish/fixup/commit/commit/helpers.py`, `tests/module/ticket/finish/fixup/commit/commit/test_commit.py`, `tests/module/ticket/finish/fixup/commit/commit/test_merge.py`, `tests/module/ticket/finish/fixup/fixup/helpers.py`
- `tests.module.ticket.finish.fixup.commit.commit.helpers.a_finished_ticket` (`tests/module/ticket/finish/fixup/commit/commit/helpers.py`): `tests/module/ticket/finish/fixup/commit/commit/test_commit.py`, `tests/module/ticket/finish/fixup/commit/commit/test_merge.py`
- `tests.module.ticket.finish.fixup.commit.commit.helpers.a_fixup` (`tests/module/ticket/finish/fixup/commit/commit/helpers.py`): `tests/module/ticket/finish/fixup/commit/commit/test_commit.py`, `tests/module/ticket/finish/fixup/commit/commit/test_merge.py`
- `tests.module.ticket.finish.fixup.commit.commit.helpers.a_ticket_worktree` (`tests/module/ticket/finish/fixup/commit/commit/helpers.py`): `tests/module/ticket/finish/fixup/commit/commit/test_commit.py`, `tests/module/ticket/finish/fixup/commit/commit/test_merge.py`
- `tests.module.ticket.finish.fixup.commit.commit.helpers.bytes_of` (`tests/module/ticket/finish/fixup/commit/commit/helpers.py`): `tests/module/ticket/finish/fixup/commit/commit/test_commit.py`, `tests/module/ticket/finish/fixup/commit/commit/test_merge.py`
- `tests.module.ticket.finish.fixup.commit.commit.helpers.parents_of` (`tests/module/ticket/finish/fixup/commit/commit/helpers.py`): `tests/module/ticket/finish/fixup/commit/commit/test_commit.py`, `tests/module/ticket/finish/fixup/commit/commit/test_merge.py`
- `tests.module.ticket.finish.fixup.commit.commit.helpers.push_on_develop` (`tests/module/ticket/finish/fixup/commit/commit/helpers.py`): `tests/module/ticket/finish/fixup/commit/commit/test_merge.py`
- `tests.module.ticket.finish.fixup.commit.commit.helpers.sha_of` (`tests/module/ticket/finish/fixup/commit/commit/helpers.py`): `tests/module/ticket/finish/fixup/commit/commit/test_commit.py`, `tests/module/ticket/finish/fixup/commit/commit/test_merge.py`
- `tests.module.ticket.finish.fixup.commit.commit.helpers.state_of` (`tests/module/ticket/finish/fixup/commit/commit/helpers.py`): `tests/module/ticket/finish/fixup/commit/commit/test_commit.py`, `tests/module/ticket/finish/fixup/commit/commit/test_merge.py`
- `tests.module.ticket.finish.fixup.fixup.helpers.a_finished` (`tests/module/ticket/finish/fixup/fixup/helpers.py`): `tests/module/ticket/finish/fixup/fixup/test_fixup.py`, `tests/module/ticket/finish/fixup/fixup/test_refusal.py`, `tests/module/ticket/finish/fixup/fixup/test_repeat.py`
- `tests.module.ticket.finish.fixup.fixup.helpers.a_fixup` (`tests/module/ticket/finish/fixup/fixup/helpers.py`): `tests/module/ticket/finish/fixup/fixup/test_fixup.py`, `tests/module/ticket/finish/fixup/fixup/test_refusal.py`, `tests/module/ticket/finish/fixup/fixup/test_repeat.py`
- `tests.module.ticket.finish.fixup.fixup.helpers.close_the_pull_request` (`tests/module/ticket/finish/fixup/fixup/helpers.py`): `tests/module/ticket/finish/fixup/fixup/test_refusal.py`
- `tests.module.ticket.finish.fixup.fixup.helpers.delete_the_remote_branch` (`tests/module/ticket/finish/fixup/fixup/helpers.py`): `tests/module/ticket/finish/fixup/fixup/test_refusal.py`
- Truncated: 15 more names are imported and not listed.
