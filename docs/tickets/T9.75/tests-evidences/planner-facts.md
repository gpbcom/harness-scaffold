# 🧭 Planner facts: T9.75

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

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/engine/orchestrator/fix, src/hscaffold/engine/orchestrator/worktree/handoff, src/hscaffold/extension/pack, src/hscaffold/module/ticket/plan, src/hscaffold/module/ticket/run, tests/engine/orchestrator/fix, tests/module/ticket/plan). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

| Folder | Python files | Open tickets adding files |
| --- | --- | --- |
| `src/hscaffold/extension/pack/typescript/settings` | 4 of 5 | none |
| `tests/engine/orchestrator/fix/router` | 4 of 5 | T9.71 |
| `tests/module/ticket/plan/document` | 5 of 5 | none |
| `tests/module/ticket/plan/planning` | 5 of 5 | none |
| `tests/module/ticket/plan/question/review` | 4 of 5 | none |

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

### T9.55

Commits on `origin/develop`: `626ed57a4` T9.55: Re-runs and plan checks.

- `hscaffold.engine.orchestrator.run.graph.exception`: re-exports `SEGraphAgentUnknown`, `SEGraphCycle`, `SEGraphDependencyUnknown`, `SEGraphEmpty`, `SEGraphError`, `SEGraphFileShared`, `SEGraphInterfaceMissing`, `SEGraphTaskDuplicated`, `SEGraphTestsMissing`
- `hscaffold.engine.orchestrator.run.graph.exception.graph_errors`: class `SEGraphError(SEError)`; class `SEGraphAgentUnknown(SEGraphError)`; class `SEGraphCycle(SEGraphError)`; class `SEGraphDependencyUnknown(SEGraphError)`; class `SEGraphEmpty(SEGraphError)`; class `SEGraphFileShared(SEGraphError)`; class `SEGraphInterfaceMissing(SEGraphError)`; class `SEGraphTaskDuplicated(SEGraphError)`; class `SEGraphTestsMissing(SEGraphError)`
  - `EXIT_CODE: ClassVar[ExitCode]`
  - `def __init__(self, cause: str, action: str, task_ids: Optional[List[str]]=None, field: Optional[str]=None) -> None`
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
- `hscaffold.engine.orchestrator.run.journal.resume.resume`: class `JournalResumePlanner`
  - `ACTION: ClassVar[str]`
  - `IDS_ACTION: ClassVar[str]`
  - `PREFIX: ClassVar[str]`
  - `MATERIAL_FIELDS: ClassVar[Tuple[str, ...]]`
  - `CODE_KEY: ClassVar[str]`
  - `FENCE_PATTERN: ClassVar[str]`
  - `SPAN_PATTERN: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def canonical(self, value: JsonValue) -> str`
  - `def digest(self, value: JsonValue) -> str`
  - `def task_digests(self, tasks: Sequence[Dict[str, JsonValue]]) -> List[TaskDigest]`
  - `def plan_digest(self, tasks: Sequence[Dict[str, JsonValue]]) -> str`
  - `def changed_tasks(self, journal: RunJournal, tasks: Sequence[Dict[str, JsonValue]]) -> List[str]`
  - `def check_plan(self, journal: RunJournal, tasks: Sequence[Dict[str, JsonValue]]) -> None`
  - `def quoted_code(self, brief: str) -> List[str]`
  - `def definition(self, task: Dict[str, JsonValue]) -> str`
  - `def changed_definitions(self, journal: RunJournal, tasks: Sequence[Dict[str, JsonValue]]) -> List[str]`
  - `def undefined_ids(self, journal: RunJournal) -> List[str]`
  - `def remaining_waves(self, journal: RunJournal, waves: Sequence[Sequence[str]]) -> List[List[str]]`
  - `def first_wave_with_work(self, journal: RunJournal, waves: Sequence[Sequence[str]]) -> Optional[int]`
  - `def pending_handoffs(self, journal: RunJournal) -> List[JournalTask]`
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
- `hscaffold.module.ticket.opening.check.check`: class `TicketCheck`
  - `SECTIONS: ClassVar[Tuple[str, ...]]`
  - `FRONT_ENDS: ClassVar[Tuple[str, ...]]`
  - `SCREENS: ClassVar[str]`
  - `ROADMAP_FOLDER: ClassVar[str]`
  - `LINK: ClassVar[Pattern[str]]`
  - `ITEM: ClassVar[Pattern[str]]`
  - `NUMBER: ClassVar[Pattern[str]]`
  - `TEMPLATES_FOLDER: ClassVar[str]`
  - `NON_FUNCTIONAL_FOLDER: ClassVar[str]`
  - `def __init__(self, specs: Path, text_file: Optional[TextFile]=None, front_ends: Optional[Sequence[str]]=None, logger: Optional[Logger]=None) -> None`
  - `def cited(self, text: str) -> List[str]`
  - `def page(self, item: str) -> Optional[Path]`
  - `def missing(self, items: List[str]) -> List[str]`
  - `def problems(self, text: str, folder: Path, specs: bool=True) -> List[str]`
- `hscaffold.module.ticket.plan.arrangement.arrangement`: class `PlanArrangement`
  - `AGENT_ROLES: ClassVar[Dict[str, AgentRole]]`
  - `MODULE_SUFFIXES: ClassVar[Tuple[str, ...]]`
  - `TEST_FOLDERS: ClassVar[Tuple[str, ...]]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def module_files(self, task: PlanTask) -> List[str]`
  - `def unpinned(self, tasks: List[PlanTask]) -> List[str]`
  - `def waves(self, tasks: List[PlanTask]) -> List[List[PlanTask]]`
  - `def arrange(self, tasks: List[PlanTask]) -> Tuple[List[PlanTask], List[str]]`
- `hscaffold.module.ticket.run.document.document`: class `TicketDocumentGuard`
  - `DOCUMENTS: ClassVar[Tuple[str, ...]]`
  - `TICKETS_FOLDER: ClassVar[str]`
  - `def __init__(self, ticket_id: str, folder: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def documents(self) -> List[str]`
  - `def claimed(self, task: PlanTask, paths: Sequence[str]) -> List[str]`
  - `def check(self, task: PlanTask, paths: Sequence[str]) -> None`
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
- `hscaffold.module.ticket.run.gate.gate`: class `TicketRunGate(TicketFlow)`
  - `CODE_SPAN: ClassVar[Pattern[str]]`
  - `FILE_NAME: ClassVar[Pattern[str]]`
  - `NO_PATH: ClassVar[Pattern[str]]`
  - `LINK: ClassVar[Pattern[str]]`
  - `SCHEME: ClassVar[Pattern[str]]`
  - `def __init__(self, root: Path, console: Optional[TerminalConsole]=None, adapter: Optional[AiToolAdapter]=None, logger: Optional[Logger]=None) -> None`
  - `def cited_paths(self, brief: str) -> List[str]`
  - `def missing_paths(self, ticket_id: str, tasks: List[PlanTask]) -> List[str]`
  - `async def ignored(self, paths: List[str]) -> List[str]`
  - `async def check(self, ticket_id: str) -> AiToolAdapter`
- `hscaffold.module.ticket.run.integration.integration`: class `TicketIntegration`
  - `APPENDED_EVENT: ClassVar[str]`
  - `CONFLICT_EVENT: ClassVar[str]`
  - `FORWARD_EVENT: ClassVar[str]`
  - `GIVEN_EVENT: ClassVar[str]`
  - `GRAPH_EVENT: ClassVar[str]`
  - `TESTS_AGENT: ClassVar[str]`
  - `CONFIG_FILE: ClassVar[str]`
  - `def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], recorder: JournalRecorder, progress: TicketProgressFile, adapter: AiToolAdapter, config: Optional[HarnessConfig]=None, journal: Optional[CallJournal]=None, throttle: Optional[MachineThrottle]=None, credit: Optional[CreditCheck]=None, logger: Optional[Logger]=None) -> None`
  - `def give(self, task_id: str, path: str) -> None`
  - `def take_forwarded(self) -> List[ForwardedChange]`
  - `async def integrate(self, task_ids: List[str]) -> List[HandoffRefusal]`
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

### T9.56

Commits on `origin/develop`: `0998212f2` T9.56: Blocker claims proved before a file changes hands.

- `hscaffold.engine.orchestrator.fix.check.check`: class `ClaimCheck(ABC)`
  - `async def result(self, folder: Path, target: str) -> ClaimCheckResult`
- `hscaffold.engine.orchestrator.fix.claim.claim`: class `ClaimReader`
  - `TESTS_AGENT: ClassVar[str]`
  - `NODE_SEPARATOR: ClassVar[str]`
  - `OPENING: ClassVar[str]`
  - `CLOSING: ClassVar[str]`
  - `def __init__(self, tasks: Sequence[PlanTask], ownership: Optional[Mapping[str, Sequence[str]]]=None, logger: Optional[Logger]=None) -> None`
  - `def check_of(self, change: str) -> Optional[str]`
  - `def read(self, task_id: str, entries: Sequence[str]) -> List[BlockerClaim]`
  - `def needs_proof(self, claim: BlockerClaim) -> bool`
- `hscaffold.engine.orchestrator.fix.drift.drift`: class `DevelopmentDrift`
  - `REMOTE: ClassVar[str]`
  - `def __init__(self, root: Path, development_branch: str, logger: Optional[Logger]=None) -> None`
  - `async def reference(self) -> Optional[str]`
  - `async def changed(self, path: str) -> bool`
- `hscaffold.engine.orchestrator.fix.judge.judge`: class `ClaimJudge`
  - `TESTS_AGENT: ClassVar[str]`
  - `REBUILD_REASON: ClassVar[str]`
  - `PLAN_REASON: ClassVar[str]`
  - `UNOWNED_REASON: ClassVar[str]`
  - `RETURN_REASON: ClassVar[str]`
  - `def __init__(self, tasks: Sequence[PlanTask], ownership: Mapping[str, Sequence[str]], prover: ClaimProver, drift: DevelopmentDrift, logger: Optional[Logger]=None) -> None`
  - `def owner_of(self, path: str) -> Optional[str]`
  - `def is_source(self, path: str) -> bool`
  - `def coding_task(self, test_writer: str) -> Optional[str]`
  - `async def judge(self, claim: BlockerClaim, patch: Optional[Path], round_number: int) -> ClaimJudgement`
- `hscaffold.engine.orchestrator.fix.proof.proof`: class `ClaimProver`
  - `WORKTREE_SUFFIX: ClassVar[str]`
  - `def __init__(self, root: Path, ticket_id: str, check: ClaimCheck, target: ClaimTarget, logger: Optional[Logger]=None) -> None`
  - `def key(self, claim: BlockerClaim, round_number: int) -> str`
  - `def recorded_proof(self, claim: BlockerClaim, round_number: int) -> Optional[ClaimProof]`
  - `async def prove(self, claim: BlockerClaim, patch: Optional[Path], round_number: int) -> ClaimProof`
- `hscaffold.engine.orchestrator.fix.target.target`: class `ClaimTarget`
  - `TESTS_AGENT: ClassVar[str]`
  - `def __init__(self, tasks: Sequence[PlanTask], ownership: Optional[Mapping[str, Sequence[str]]]=None, logger: Optional[Logger]=None) -> None`
  - `def is_test(self, path: str) -> bool`
  - `def target(self, claim: BlockerClaim) -> Optional[str]`
- `hscaffold.engine.orchestrator.worktree.handoff.handoff`: class `HandoffFile`
  - `ENGINE_FOLDER: ClassVar[str]`
  - `PENDING_FOLDER: ClassVar[str]`
  - `COMMITTED_ACTION: ClassVar[str]`
  - `MISSING_ACTION: ClassVar[str]`
  - `UNREADABLE_ACTION: ClassVar[str]`
  - `DELETE_PREFIX: ClassVar[str]`
  - `RENAME_PREFIX: ClassVar[str]`
  - `def __init__(self, checkout: Path, ticket: str, logger: Optional[Logger]=None) -> None`
  - `async def folder(self) -> Path`
  - `async def patch_path(self, task: str) -> Path`
  - `async def record_path(self, task: str) -> Path`
  - `async def save(self, worktree: Worktree, status: HandoffStatus, blocked_by: Optional[List[str]]=None, assumptions: Optional[List[str]]=None) -> Handoff`
  - `async def load(self, task: str) -> Handoff`
  - `async def remove(self, task: str) -> None`
  - `async def integrate(self, tasks: List[str], ownership: Dict[str, List[str]], protected: Optional[Sequence[str]]=None) -> IntegrationResult`
- `hscaffold.model.engine.orchestrator.fix.check.check`: class `ClaimCheckResult(BaseModel)`
  - `passed: Optional[bool]`
  - `output: str`
  - `@property def ran(self) -> bool`
- `hscaffold.model.engine.orchestrator.fix.check.exception`: re-exports `SEClaimCheckResultInvalidOutput`, `SEClaimCheckResultInvalidPassed`, `SEInvalidClaimCheckResultException`
- `hscaffold.model.engine.orchestrator.fix.check.exception.claim_check_result_exceptions`: class `SEInvalidClaimCheckResultException(SEInvalidModelException)`; class `SEClaimCheckResultInvalidOutput(SEInvalidClaimCheckResultException)`; class `SEClaimCheckResultInvalidPassed(SEInvalidClaimCheckResultException)`
- `hscaffold.model.engine.orchestrator.fix.claim.claim`: class `BlockerClaim(BaseModel)`
  - `TASK_PATTERN: ClassVar[str]`
  - `PATH_PATTERN: ClassVar[str]`
  - `task: str`
  - `file: str`
  - `change: str`
  - `check: Optional[str]`
- `hscaffold.model.engine.orchestrator.fix.claim.exception`: re-exports `SEBlockerClaimInvalidChange`, `SEBlockerClaimInvalidCheck`, `SEBlockerClaimInvalidFile`, `SEBlockerClaimInvalidTask`, `SEInvalidBlockerClaimException`
- `hscaffold.model.engine.orchestrator.fix.claim.exception.blocker_claim_exceptions`: class `SEInvalidBlockerClaimException(SEInvalidModelException)`; class `SEBlockerClaimInvalidChange(SEInvalidBlockerClaimException)`; class `SEBlockerClaimInvalidCheck(SEInvalidBlockerClaimException)`; class `SEBlockerClaimInvalidFile(SEInvalidBlockerClaimException)`; class `SEBlockerClaimInvalidTask(SEInvalidBlockerClaimException)`
- `hscaffold.model.engine.orchestrator.fix.judgement.enums`: class `ClaimDecision(StrEnum)`
- `hscaffold.model.engine.orchestrator.fix.judgement.exception`: re-exports `SEClaimJudgementInvalidDecision`, `SEClaimJudgementInvalidOwner`, `SEClaimJudgementInvalidProof`, `SEClaimJudgementInvalidReason`, `SEClaimJudgementOwnerMismatch`, `SEInvalidClaimJudgementException`
- `hscaffold.model.engine.orchestrator.fix.judgement.exception.claim_judgement_exceptions`: class `SEInvalidClaimJudgementException(SEInvalidModelException)`; class `SEClaimJudgementInvalidDecision(SEInvalidClaimJudgementException)`; class `SEClaimJudgementInvalidOwner(SEInvalidClaimJudgementException)`; class `SEClaimJudgementInvalidProof(SEInvalidClaimJudgementException)`; class `SEClaimJudgementInvalidReason(SEInvalidClaimJudgementException)`; class `SEClaimJudgementOwnerMismatch(SEInvalidClaimJudgementException)`
- `hscaffold.model.engine.orchestrator.fix.judgement.judgement`: class `ClaimJudgement(BaseModel)`
  - `TASK_PATTERN: ClassVar[str]`
  - `OWNED: ClassVar[Tuple[ClaimDecision, ...]]`
  - `proof: ClaimProof`
  - `decision: ClaimDecision`
  - `owner: Optional[str]`
  - `reason: str`
  - `@property def stops(self) -> bool`
- `hscaffold.model.engine.orchestrator.fix.proof.enums`: class `ClaimOutcome(StrEnum)`
- `hscaffold.model.engine.orchestrator.fix.proof.exception`: re-exports `SEClaimProofInvalidClaim`, `SEClaimProofInvalidOutcome`, `SEClaimProofInvalidOutput`, `SEClaimProofInvalidTarget`, `SEInvalidClaimProofException`
- `hscaffold.model.engine.orchestrator.fix.proof.exception.claim_proof_exceptions`: class `SEInvalidClaimProofException(SEInvalidModelException)`; class `SEClaimProofInvalidClaim(SEInvalidClaimProofException)`; class `SEClaimProofInvalidOutcome(SEInvalidClaimProofException)`; class `SEClaimProofInvalidOutput(SEInvalidClaimProofException)`; class `SEClaimProofInvalidTarget(SEInvalidClaimProofException)`
- `hscaffold.model.engine.orchestrator.fix.proof.proof`: class `ClaimProof(BaseModel)`
  - `PATH_PATTERN: ClassVar[str]`
  - `claim: BlockerClaim`
  - `outcome: ClaimOutcome`
  - `target: Optional[str]`
  - `output: str`
  - `@property def proved(self) -> bool`
- `hscaffold.model.engine.orchestrator.worktree.integration.forward.exception`: re-exports `SEForwardedChangeInvalidDiff`, `SEForwardedChangeInvalidFile`, `SEForwardedChangeInvalidOwner`, `SEForwardedChangeInvalidTask`, `SEForwardedChangeOwnTask`, `SEInvalidForwardedChangeException`
- `hscaffold.model.engine.orchestrator.worktree.integration.forward.exception.forwarded_change_exceptions`: class `SEInvalidForwardedChangeException(SEInvalidModelException)`; class `SEForwardedChangeInvalidDiff(SEInvalidForwardedChangeException)`; class `SEForwardedChangeInvalidFile(SEInvalidForwardedChangeException)`; class `SEForwardedChangeInvalidOwner(SEInvalidForwardedChangeException)`; class `SEForwardedChangeInvalidTask(SEInvalidForwardedChangeException)`; class `SEForwardedChangeOwnTask(SEInvalidForwardedChangeException)`
- `hscaffold.model.engine.orchestrator.worktree.integration.forward.forward`: class `ForwardedChange(BaseModel)`
  - `TASK_PATTERN: ClassVar[str]`
  - `PATH_PATTERN: ClassVar[str]`
  - `task: str`
  - `owner: str`
  - `file: str`
  - `diff: str`
- `hscaffold.model.engine.orchestrator.worktree.integration.result.exception`: re-exports `SEIntegrationResultConflictWithoutTask`, `SEIntegrationResultInvalidAppended`, `SEIntegrationResultInvalidConflictOwners`, `SEIntegrationResultInvalidConflictTask`, `SEIntegrationResultInvalidForwarded`, `SEIntegrationResultInvalidIntegrated`, `SEIntegrationResultInvalidPending`, `SEIntegrationResultInvalidRefused`, `SEInvalidIntegrationResultException`
- `hscaffold.model.engine.orchestrator.worktree.integration.result.exception.integration_result_exceptions`: class `SEInvalidIntegrationResultException(SEInvalidModelException)`; class `SEIntegrationResultConflictWithoutTask(SEInvalidIntegrationResultException)`; class `SEIntegrationResultInvalidAppended(SEInvalidIntegrationResultException)`; class `SEIntegrationResultInvalidConflictOwners(SEInvalidIntegrationResultException)`; class `SEIntegrationResultInvalidConflictTask(SEInvalidIntegrationResultException)`; class `SEIntegrationResultInvalidForwarded(SEInvalidIntegrationResultException)`; class `SEIntegrationResultInvalidIntegrated(SEInvalidIntegrationResultException)`; class `SEIntegrationResultInvalidPending(SEInvalidIntegrationResultException)`; class `SEIntegrationResultInvalidRefused(SEInvalidIntegrationResultException)`
- `hscaffold.model.engine.orchestrator.worktree.integration.result.result`: class `IntegrationResult(BaseModel)`
  - `TASK_PATTERN: ClassVar[str]`
  - `PATH_PATTERN: ClassVar[str]`
  - `integrated: List[str]`
  - `refused: Dict[str, List[str]]`
  - `appended: Dict[str, List[str]]`
  - `conflict_task: Optional[str]`
  - `conflict_owners: Dict[str, str]`
  - `pending: List[str]`
  - `forwarded: List[ForwardedChange]`
  - `@property def stopped(self) -> bool`
- `hscaffold.module.ticket.review.fix.fix`: class `ReviewFixRound`
  - `INSTRUCTION: ClassVar[str]`
  - `ACTION: ClassVar[str]`
  - `def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], adapter: AiToolAdapter, load: TicketTestLoad, integration: TicketIntegration, done: Optional[DoneCheck]=None, routing: Optional[AgentRouting]=None, claims: Optional[TicketClaims]=None, logger: Optional[Logger]=None) -> None`
  - `def owners(self, findings: List[ReviewFinding]) -> List[TaskFindings]`
  - `async def fix(self, findings: List[ReviewFinding]) -> List[str]`
- `hscaffold.module.ticket.run.check.check`: class `PackClaimCheck(ClaimCheck)`
  - `TEST_COMMAND: ClassVar[str]`
  - `TAIL_LINES: ClassVar[int]`
  - `def __init__(self, config: HarnessConfig, packs: Optional[PackSet]=None, logger: Optional[Logger]=None) -> None`
  - `async def result(self, folder: Path, target: str) -> ClaimCheckResult`
- `hscaffold.module.ticket.run.claim.claim`: class `TicketClaims`
  - `CLAIM_EVENT: ClassVar[str]`
  - `def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], integration: TicketIntegration, load: TicketTestLoad, check: Optional[ClaimCheck]=None, logger: Optional[Logger]=None) -> None`
  - `def next_round(self) -> int`
  - `def give(self, judgement: ClaimJudgement) -> None`
  - `async def judge(self, task_id: str, blocked_by: Sequence[str]) -> List[ClaimJudgement]`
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
- `hscaffold.module.ticket.run.integration.integration`: class `TicketIntegration`
  - `APPENDED_EVENT: ClassVar[str]`
  - `CONFLICT_EVENT: ClassVar[str]`
  - `FORWARD_EVENT: ClassVar[str]`
  - `GIVEN_EVENT: ClassVar[str]`
  - `GRAPH_EVENT: ClassVar[str]`
  - `TESTS_AGENT: ClassVar[str]`
  - `CONFIG_FILE: ClassVar[str]`
  - `def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], recorder: JournalRecorder, progress: TicketProgressFile, adapter: AiToolAdapter, config: Optional[HarnessConfig]=None, journal: Optional[CallJournal]=None, throttle: Optional[MachineThrottle]=None, credit: Optional[CreditCheck]=None, logger: Optional[Logger]=None) -> None`
  - `def give(self, task_id: str, path: str) -> None`
  - `def take_forwarded(self) -> List[ForwardedChange]`
- … 17 more line(s) left out: read the files above.

### T9.69

- Not committed on `origin/develop` or `feature/tickets` yet: its interface is not known.

### T9.71

- Not committed on `origin/develop` or `feature/tickets` yet: its interface is not known.

## 📥 Importers of the public names of the ticket's areas

A task that renames, moves, removes or changes the signature of one of these names lists it in `changes`, and every file below it has an owner task: `check_plan.py` refuses the plan otherwise (TKT-3, TKT-4).

- `hscaffold.engine.orchestrator.fix.check.check.ClaimCheck` (`src/hscaffold/engine/orchestrator/fix/check/check.py`): `src/hscaffold/engine/orchestrator/fix/proof/proof.py`, `src/hscaffold/module/ticket/run/check/check.py`, `src/hscaffold/module/ticket/run/claim/claim.py`, `tests/engine/orchestrator/fix/scripted_check.py`, `tests/module/ticket/run/check/test_check.py`, `tests/module/ticket/run/claim/scripted_check.py`
- `hscaffold.engine.orchestrator.fix.claim.claim.ClaimReader` (`src/hscaffold/engine/orchestrator/fix/claim/claim.py`): `src/hscaffold/engine/orchestrator/fix/judge/judge.py`, `src/hscaffold/module/ticket/run/claim/claim.py`, `tests/engine/orchestrator/fix/claim/test_claim.py`
- `hscaffold.engine.orchestrator.fix.drift.drift.DevelopmentDrift` (`src/hscaffold/engine/orchestrator/fix/drift/drift.py`): `src/hscaffold/engine/orchestrator/fix/judge/judge.py`, `src/hscaffold/module/ticket/run/claim/claim.py`, `tests/engine/orchestrator/fix/drift/test_drift.py`, `tests/engine/orchestrator/fix/judge/test_judge.py`
- `hscaffold.engine.orchestrator.fix.judge.judge.ClaimJudge` (`src/hscaffold/engine/orchestrator/fix/judge/judge.py`): `src/hscaffold/module/ticket/run/claim/claim.py`, `tests/engine/orchestrator/fix/judge/test_judge.py`
- `hscaffold.engine.orchestrator.fix.proof.proof.ClaimProver` (`src/hscaffold/engine/orchestrator/fix/proof/proof.py`): `src/hscaffold/engine/orchestrator/fix/judge/judge.py`, `src/hscaffold/module/ticket/run/claim/claim.py`, `tests/engine/orchestrator/fix/judge/test_judge.py`, `tests/engine/orchestrator/fix/proof/test_proof.py`
- `hscaffold.engine.orchestrator.fix.router.router.FixRouter` (`src/hscaffold/engine/orchestrator/fix/router/router.py`): `src/hscaffold/engine/orchestrator/fix/claim/claim.py`, `src/hscaffold/module/ticket/run/worker/worker.py`, `tests/e2e/parity/run/test_fix.py`, `tests/engine/orchestrator/fix/claim/test_claim.py`, `tests/engine/orchestrator/fix/router/test_files_named.py`, `tests/engine/orchestrator/fix/router/test_only_own.py`, `tests/engine/orchestrator/fix/router/test_route.py`, `tests/module/ticket/verdict/verdict/test_route.py`
- `hscaffold.engine.orchestrator.fix.target.target.ClaimTarget` (`src/hscaffold/engine/orchestrator/fix/target/target.py`): `src/hscaffold/engine/orchestrator/fix/proof/proof.py`, `src/hscaffold/module/ticket/run/claim/claim.py`, `tests/engine/orchestrator/fix/judge/test_judge.py`, `tests/engine/orchestrator/fix/proof/test_proof.py`, `tests/engine/orchestrator/fix/target/test_target.py`
- `hscaffold.engine.orchestrator.worktree.handoff.exception.handoff_errors.SEHandoffCommittedError` (`src/hscaffold/engine/orchestrator/worktree/handoff/exception/handoff_errors.py`): `src/hscaffold/engine/orchestrator/worktree/handoff/exception/__init__.py`, `src/hscaffold/engine/orchestrator/worktree/handoff/handoff.py`, `src/hscaffold/module/spec/generation/agent/agent.py`, `src/hscaffold/module/ticket/run/worker/worker.py`, `tests/e2e/parity/run/test_worktree.py`, `tests/engine/orchestrator/worktree/handoff/test_handoff.py`
- `hscaffold.engine.orchestrator.worktree.handoff.exception.handoff_errors.SEHandoffError` (`src/hscaffold/engine/orchestrator/worktree/handoff/exception/handoff_errors.py`): `src/hscaffold/engine/orchestrator/worktree/handoff/exception/__init__.py`
- `hscaffold.engine.orchestrator.worktree.handoff.exception.handoff_errors.SEHandoffMissingError` (`src/hscaffold/engine/orchestrator/worktree/handoff/exception/handoff_errors.py`): `src/hscaffold/engine/orchestrator/worktree/handoff/exception/__init__.py`, `src/hscaffold/engine/orchestrator/worktree/handoff/handoff.py`, `src/hscaffold/module/ticket/run/integration/integration.py`, `src/hscaffold/module/ticket/run/wave/wave.py`, `tests/engine/orchestrator/worktree/handoff/test_handoff.py`, `tests/engine/orchestrator/worktree/handoff/test_integration.py`, `tests/module/ticket/run/integration/test_integration.py`, `tests/module/ticket/run/worker/test_worker.py`
- `hscaffold.engine.orchestrator.worktree.handoff.exception.handoff_errors.SEHandoffUnreadableError` (`src/hscaffold/engine/orchestrator/worktree/handoff/exception/handoff_errors.py`): `src/hscaffold/engine/orchestrator/worktree/handoff/exception/__init__.py`, `src/hscaffold/engine/orchestrator/worktree/handoff/handoff.py`, `src/hscaffold/module/ticket/run/wave/wave.py`, `tests/engine/orchestrator/worktree/handoff/test_handoff.py`
- `hscaffold.engine.orchestrator.worktree.handoff.handoff.HandoffFile` (`src/hscaffold/engine/orchestrator/worktree/handoff/handoff.py`): `src/hscaffold/module/board/view/state/record/record.py`, `src/hscaffold/module/spec/generation/agent/agent.py`, `src/hscaffold/module/ticket/run/claim/claim.py`, `src/hscaffold/module/ticket/run/integration/integration.py`, `src/hscaffold/module/ticket/run/run.py`, `src/hscaffold/module/ticket/run/wave/wave.py`, `src/hscaffold/module/ticket/run/worker/worker.py`, `src/hscaffold/module/ticket/start/rule/record/record.py`, `tests/e2e/parity/doc/conftest.py`, `tests/e2e/parity/run/test_worktree.py` and 18 more
- `hscaffold.extension.pack.catalog.PackRuleCatalog` (`src/hscaffold/extension/pack/catalog.py`): `src/hscaffold/extension/pack/python/python.py`, `src/hscaffold/extension/pack/typescript/typescript.py`
- `hscaffold.extension.pack.generic.generic.GenericPack` (`src/hscaffold/extension/pack/generic/generic.py`): `tests/contract/language/pack/fake/stand_in_project_pack.py`, `tests/extension/pack/generic/proposal/test_proposal.py`, `tests/extension/pack/generic/release/test_release.py`, `tests/extension/pack/generic/test_commands.py`, `tests/extension/pack/generic/test_description.py`, `tests/extension/pack/generic/test_operations.py`, `tests/extension/pack/generic/test_unchanged.py`, `tests/extension/pack/pack/test_index.py`, `tests/extension/pack/test_optional_operation.py`, `tests/module/adoption/linter/extraction/stand_in_pack.py` and 3 more
- `hscaffold.extension.pack.generic.proposal.marker.marker.MarkerProposalSource` (`src/hscaffold/extension/pack/generic/proposal/marker/marker.py`): `src/hscaffold/extension/pack/generic/generic.py`, `src/hscaffold/extension/pack/generic/proposal/proposal.py`, `tests/extension/pack/generic/proposal/marker/test_marker.py`
- `hscaffold.extension.pack.generic.proposal.proposal.CommandProposer` (`src/hscaffold/extension/pack/generic/proposal/proposal.py`): `src/hscaffold/extension/pack/generic/generic.py`, `tests/extension/pack/generic/proposal/test_proposal.py`
- `hscaffold.extension.pack.generic.proposal.script.script.ScriptProposalSource` (`src/hscaffold/extension/pack/generic/proposal/script/script.py`): `src/hscaffold/extension/pack/generic/proposal/proposal.py`, `tests/extension/pack/generic/proposal/script/test_script.py`
- `hscaffold.extension.pack.generic.proposal.source.ProposalSource` (`src/hscaffold/extension/pack/generic/proposal/source.py`): `src/hscaffold/extension/pack/generic/proposal/marker/marker.py`, `src/hscaffold/extension/pack/generic/proposal/proposal.py`, `src/hscaffold/extension/pack/generic/proposal/script/script.py`, `src/hscaffold/extension/pack/generic/proposal/step/step.py`
- `hscaffold.extension.pack.generic.proposal.step.step.StepProposalSource` (`src/hscaffold/extension/pack/generic/proposal/step/step.py`): `src/hscaffold/extension/pack/generic/proposal/proposal.py`, `tests/extension/pack/generic/proposal/step/test_step.py`
- `hscaffold.extension.pack.pack.LanguagePack` (`src/hscaffold/extension/pack/pack.py`): `src/hscaffold/extension/pack/generic/generic.py`, `src/hscaffold/extension/pack/python/python.py`, `src/hscaffold/extension/pack/typescript/typescript.py`, `src/hscaffold/module/adoption/flow/flow.py`, `src/hscaffold/module/adoption/linter/extraction/extraction.py`, `src/hscaffold/module/adoption/linter/step/step.py`, `src/hscaffold/module/adoption/scan/language/language.py`, `src/hscaffold/module/adoption/scan/scan.py`, `src/hscaffold/module/adoption/screen/route/route.py`, `src/hscaffold/module/adoption/screen/step/step.py` and 63 more
- `hscaffold.extension.pack.python.code.item.scanner.PythonCodeItemScanner` (`src/hscaffold/extension/pack/python/code/item/scanner.py`): `src/hscaffold/extension/pack/python/python.py`, `tests/extension/pack/python/code/item/test_scanner.py`
- `hscaffold.extension.pack.python.code.migration.migration.PythonMigrationReader` (`src/hscaffold/extension/pack/python/code/migration/migration.py`): `src/hscaffold/extension/pack/python/python.py`, `tests/extension/pack/python/code/migration/test_migration.py`
- `hscaffold.extension.pack.python.code.model.model.PythonModelReader` (`src/hscaffold/extension/pack/python/code/model/model.py`): `src/hscaffold/extension/pack/python/python.py`, `tests/extension/pack/python/code/model/test_model.py`
- `hscaffold.extension.pack.python.linter.editorconfig.editorconfig.EditorConfigSettingReader` (`src/hscaffold/extension/pack/python/linter/editorconfig/editorconfig.py`): `src/hscaffold/extension/pack/python/linter/linter.py`, `tests/extension/pack/python/linter/editorconfig/test_editorconfig.py`
- `hscaffold.extension.pack.python.linter.linter.PythonLinter` (`src/hscaffold/extension/pack/python/linter/linter.py`): `src/hscaffold/extension/pack/python/python.py`, `tests/extension/pack/python/linter/test_linter.py`, `tests/extension/pack/python/test_other_operations.py`
- `hscaffold.extension.pack.python.linter.mypy.mypy.MypySettingReader` (`src/hscaffold/extension/pack/python/linter/mypy/mypy.py`): `src/hscaffold/extension/pack/python/linter/linter.py`, `tests/extension/pack/python/linter/mypy/test_mypy.py`
- `hscaffold.extension.pack.python.linter.reader.PythonSettingReader` (`src/hscaffold/extension/pack/python/linter/reader.py`): `src/hscaffold/extension/pack/python/linter/editorconfig/editorconfig.py`, `src/hscaffold/extension/pack/python/linter/linter.py`, `src/hscaffold/extension/pack/python/linter/mypy/mypy.py`, `src/hscaffold/extension/pack/python/linter/ruff/ruff.py`
- `hscaffold.extension.pack.python.linter.ruff.ruff.RuffSettingReader` (`src/hscaffold/extension/pack/python/linter/ruff/ruff.py`): `src/hscaffold/extension/pack/python/linter/linter.py`, `tests/extension/pack/python/linter/ruff/test_ruff.py`
- `hscaffold.extension.pack.python.linter.source.source.KeyLines` (`src/hscaffold/extension/pack/python/linter/source/source.py`): `src/hscaffold/extension/pack/python/linter/mypy/mypy.py`, `src/hscaffold/extension/pack/python/linter/ruff/ruff.py`, `tests/extension/pack/python/linter/source/test_source.py`
- `hscaffold.extension.pack.python.python.PythonPack` (`src/hscaffold/extension/pack/python/python.py`): `src/hscaffold/module/ticket/run/load/load.py`, `tests/core/config/app/test_template_folder.py`, `tests/e2e/generation/test_toolchains.py`, `tests/e2e/parity/hook/test_convention.py`, `tests/e2e/replay/test_outcomes.py`, `tests/extension/pack/generic/test_unchanged.py`, `tests/extension/pack/pack/test_index.py`, `tests/extension/pack/python/code/test_models.py`, `tests/extension/pack/python/hook/test_set.py`, `tests/extension/pack/python/release/test_release.py` and 28 more
- `hscaffold.extension.pack.python.recognition.recogniser.PythonRecogniser` (`src/hscaffold/extension/pack/python/recognition/recogniser.py`): `src/hscaffold/extension/pack/python/python.py`, `tests/extension/pack/python/recognition/test_recogniser.py`
- `hscaffold.extension.pack.python.route.route.PythonRouteScanner` (`src/hscaffold/extension/pack/python/route/route.py`): `src/hscaffold/extension/pack/python/code/item/scanner.py`, `tests/extension/pack/python/route/test_route.py`
- `hscaffold.extension.pack.scanner.CodeItemScanner` (`src/hscaffold/extension/pack/scanner.py`): `src/hscaffold/extension/pack/pack.py`, `src/hscaffold/extension/pack/python/code/item/scanner.py`, `src/hscaffold/extension/pack/python/route/route.py`, `src/hscaffold/extension/pack/typescript/code/scanner.py`, `src/hscaffold/extension/pack/typescript/route/route.py`, `tests/extension/pack/python/code/item/test_scanner.py`, `tests/extension/pack/python/route/test_route.py`, `tests/extension/pack/test_pack.py`, `tests/extension/pack/test_scanner.py`
- `hscaffold.extension.pack.typescript.code.scanner.TypeScriptCodeItemScanner` (`src/hscaffold/extension/pack/typescript/code/scanner.py`): `src/hscaffold/extension/pack/typescript/typescript.py`, `tests/extension/pack/typescript/code/test_scanner.py`
- `hscaffold.extension.pack.typescript.linter.linter.TypeScriptLinter` (`src/hscaffold/extension/pack/typescript/linter/linter.py`): `src/hscaffold/extension/pack/typescript/typescript.py`, `tests/extension/pack/typescript/linter/test_linter.py`
- `hscaffold.extension.pack.typescript.route.route.TypeScriptRouteScanner` (`src/hscaffold/extension/pack/typescript/route/route.py`): `src/hscaffold/extension/pack/typescript/code/scanner.py`, `tests/extension/pack/typescript/route/test_route.py`
- `hscaffold.extension.pack.typescript.settings.eslint.EslintSettingReader` (`src/hscaffold/extension/pack/typescript/settings/eslint.py`): `src/hscaffold/extension/pack/typescript/linter/linter.py`, `tests/extension/pack/typescript/settings/test_eslint.py`
- `hscaffold.extension.pack.typescript.settings.prettier.PrettierSettingReader` (`src/hscaffold/extension/pack/typescript/settings/prettier.py`): `src/hscaffold/extension/pack/typescript/linter/linter.py`, `tests/extension/pack/typescript/settings/test_prettier.py`
- `hscaffold.extension.pack.typescript.settings.reader.SettingReader` (`src/hscaffold/extension/pack/typescript/settings/reader.py`): `src/hscaffold/extension/pack/typescript/linter/linter.py`, `src/hscaffold/extension/pack/typescript/settings/eslint.py`, `src/hscaffold/extension/pack/typescript/settings/prettier.py`, `src/hscaffold/extension/pack/typescript/settings/tsconfig.py`
- `hscaffold.extension.pack.typescript.settings.tsconfig.TsconfigSettingReader` (`src/hscaffold/extension/pack/typescript/settings/tsconfig.py`): `src/hscaffold/extension/pack/typescript/linter/linter.py`, `tests/extension/pack/typescript/settings/test_tsconfig.py`
- `hscaffold.extension.pack.typescript.skeleton.skeleton.TypeScriptSkeleton` (`src/hscaffold/extension/pack/typescript/skeleton/skeleton.py`): `src/hscaffold/extension/pack/typescript/typescript.py`, `tests/extension/pack/typescript/skeleton/test_skeleton.py`
- `hscaffold.extension.pack.typescript.toolchain.toolchain.TypeScriptToolchain` (`src/hscaffold/extension/pack/typescript/toolchain/toolchain.py`): `src/hscaffold/extension/pack/typescript/typescript.py`, `tests/extension/pack/typescript/toolchain/test_toolchain.py`
- `hscaffold.extension.pack.typescript.typescript.TypeScriptPack` (`src/hscaffold/extension/pack/typescript/typescript.py`): `src/hscaffold/module/ticket/run/load/load.py`, `tests/extension/pack/generic/test_unchanged.py`, `tests/extension/pack/pack/test_index.py`, `tests/extension/pack/python/rule/test_suite.py`, `tests/extension/pack/several/pack/test_mixed_project.py`, `tests/extension/pack/test_optional_operation.py`, `tests/extension/pack/test_release.py`, `tests/extension/pack/typescript/code/test_scanner.py`, `tests/extension/pack/typescript/generated/project/project.py`, `tests/extension/pack/typescript/hook/test_set.py` and 16 more
- `hscaffold.module.ticket.plan.approval.gate.PlanApprovalGate` (`src/hscaffold/module/ticket/plan/approval/gate.py`): `src/hscaffold/module/board/babysit/gate/gate.py`, `src/hscaffold/module/ticket/group/approval/approval.py`, `src/hscaffold/module/ticket/run/gate/gate.py`, `tests/e2e/parity/plan/test_approval.py`, `tests/e2e/parity/run/test_wave.py`, `tests/module/ticket/approval/plan/test_gate.py`, `tests/module/ticket/plan/approval/test_gate.py`, `tests/module/ticket/plan/approval/test_variant.py`, `tests/module/ticket/plan/variant/scenario/helpers.py`, `tests/module/ticket/run/run/test_push.py` and 1 more
- `hscaffold.module.ticket.plan.arrangement.arrangement.PlanArrangement` (`src/hscaffold/module/ticket/plan/arrangement/arrangement.py`): `src/hscaffold/module/board/babysit/plan/writer/writer.py`, `src/hscaffold/module/ticket/plan/document/document.py`, `src/hscaffold/module/ticket/plan/planning.py`, `src/hscaffold/module/ticket/plan/question/detection/detection.py`, `src/hscaffold/module/ticket/plan/question/review/review.py`, `src/hscaffold/module/ticket/plan/question/task/task.py`, `tests/contract/ai/pack/neutral/test_kind.py`, `tests/e2e/parity/plan/test_graph.py`, `tests/module/board/babysit/plan/test_plan.py`, `tests/module/board/babysit/plan/writer/test_writer.py` and 4 more
- `hscaffold.module.ticket.plan.document.document.TicketPlanFile` (`src/hscaffold/module/ticket/plan/document/document.py`): `src/hscaffold/module/board/activity/approval/approval.py`, `src/hscaffold/module/board/babysit/gate/gate.py`, `src/hscaffold/module/board/babysit/plan/writer/writer.py`, `src/hscaffold/module/board/sync/state/state.py`, `src/hscaffold/module/board/view/state/state.py`, `src/hscaffold/module/rule/hook/check/failure/owner/owner.py`, `src/hscaffold/module/rule/hook/guard/ownership/ownership.py`, `src/hscaffold/module/spec/impact/plan/plan.py`, `src/hscaffold/module/spec/impact/project/project.py`, `src/hscaffold/module/ticket/done/check/check.py` and 87 more
- `hscaffold.module.ticket.plan.fact.fact.PlannerFacts` (`src/hscaffold/module/ticket/plan/fact/fact.py`): `src/hscaffold/module/rule/hook/check/failure/owner/owner.py`, `src/hscaffold/module/ticket/finish/fixup/fixup.py`, `src/hscaffold/module/ticket/plan/planning.py`, `src/hscaffold/module/ticket/start/rule/area/area.py`, `src/hscaffold/module/ticket/start/rule/rule.py`, `tests/e2e/parity/plan/test_approval.py`, `tests/module/ticket/plan/fact/test_facts.py`, `tests/module/ticket/plan/fact/test_holding.py`
- `hscaffold.module.ticket.plan.planning.TicketPlanning` (`src/hscaffold/module/ticket/plan/planning.py`): `src/hscaffold/module/ticket/group/planning/planning.py`, `tests/e2e/parity/plan/conftest.py`, `tests/module/ticket/plan/planning/helpers.py`, `tests/module/ticket/plan/planning/test_assignee.py`, `tests/module/ticket/plan/planning/test_plan.py`, `tests/module/ticket/plan/planning/test_workflow.py`, `tests/module/ticket/plan/planning/variant/test_variant.py`, `tests/module/ticket/plan/question/test_planning.py`, `tests/module/ticket/plan/variant/scenario/helpers.py`
- `hscaffold.module.ticket.plan.question.detection.detection.PlanQuestionDetection` (`src/hscaffold/module/ticket/plan/question/detection/detection.py`): `src/hscaffold/module/ticket/plan/question/review/review.py`, `tests/module/ticket/plan/question/detection/test_catalog.py`, `tests/module/ticket/plan/question/detection/test_detection.py`, `tests/module/ticket/plan/question/detection/test_words.py`, `tests/module/ticket/plan/question/review/helpers.py`
- `hscaffold.module.ticket.plan.question.review.review.PlanQuestionReview` (`src/hscaffold/module/ticket/plan/question/review/review.py`): `src/hscaffold/module/ticket/plan/planning.py`, `tests/module/ticket/plan/question/review/helpers.py`, `tests/module/ticket/plan/question/review/test_answer.py`, `tests/module/ticket/plan/question/review/test_workflow.py`
- `hscaffold.module.ticket.plan.question.task.task.PlanTaskPrompt` (`src/hscaffold/module/ticket/plan/question/task/task.py`): `src/hscaffold/module/ticket/plan/question/review/review.py`, `tests/module/ticket/plan/question/task/test_task.py`
- `hscaffold.module.ticket.plan.question.view.view.PlanQuestionView` (`src/hscaffold/module/ticket/plan/question/view/view.py`): `src/hscaffold/module/ticket/plan/question/review/review.py`, `tests/module/ticket/plan/question/view/test_view.py`
- `hscaffold.module.ticket.plan.variant.eligibility.eligibility.PersonalVariantEligibility` (`src/hscaffold/module/ticket/plan/variant/eligibility/eligibility.py`): `src/hscaffold/module/ticket/plan/variant/variant.py`, `tests/module/ticket/plan/approval/test_variant.py`, `tests/module/ticket/plan/planning/variant/test_variant.py`, `tests/module/ticket/plan/variant/eligibility/test_eligibility.py`, `tests/module/ticket/plan/variant/scenario/helpers.py`, `tests/module/ticket/plan/variant/test_variant.py`
- `hscaffold.module.ticket.plan.variant.exception.personal_variant_errors.SEPersonalVariantError` (`src/hscaffold/module/ticket/plan/variant/exception/personal_variant_errors.py`): `src/hscaffold/module/ticket/plan/variant/exception/__init__.py`
- `hscaffold.module.ticket.plan.variant.exception.personal_variant_errors.SEPersonalVariantInsideRepository` (`src/hscaffold/module/ticket/plan/variant/exception/personal_variant_errors.py`): `src/hscaffold/module/ticket/plan/variant/exception/__init__.py`, `src/hscaffold/module/ticket/plan/variant/guard/guard.py`, `tests/module/ticket/plan/variant/guard/test_guard.py`, `tests/module/ticket/plan/variant/test_variant.py`
- `hscaffold.module.ticket.plan.variant.exception.personal_variant_errors.SEPersonalVariantRefused` (`src/hscaffold/module/ticket/plan/variant/exception/personal_variant_errors.py`): `src/hscaffold/module/ticket/plan/variant/exception/__init__.py`, `src/hscaffold/module/ticket/plan/variant/guard/guard.py`, `src/hscaffold/module/ticket/plan/variant/variant.py`, `tests/module/ticket/plan/planning/variant/test_variant.py`, `tests/module/ticket/plan/variant/guard/test_guard.py`, `tests/module/ticket/plan/variant/scenario/test_people.py`, `tests/module/ticket/plan/variant/test_variant.py`
- `hscaffold.module.ticket.plan.variant.exception.personal_variant_errors.SEPersonalVariantUnreadable` (`src/hscaffold/module/ticket/plan/variant/exception/personal_variant_errors.py`): `src/hscaffold/module/ticket/plan/variant/exception/__init__.py`, `src/hscaffold/module/ticket/plan/variant/variant.py`, `tests/module/ticket/plan/variant/test_variant.py`
- `hscaffold.module.ticket.plan.variant.guard.guard.PersonalVariantGuard` (`src/hscaffold/module/ticket/plan/variant/guard/guard.py`): `src/hscaffold/module/ticket/plan/variant/variant.py`, `tests/module/ticket/plan/variant/guard/test_guard.py`
- `hscaffold.module.ticket.plan.variant.section.section.PlanVariantSection` (`src/hscaffold/module/ticket/plan/variant/section/section.py`): `src/hscaffold/module/ticket/plan/document/document.py`, `tests/module/ticket/plan/approval/test_variant.py`, `tests/module/ticket/plan/document/variant/test_variant.py`, `tests/module/ticket/plan/variant/scenario/test_people.py`, `tests/module/ticket/plan/variant/section/test_section.py`
- `hscaffold.module.ticket.plan.variant.variant.PersonalVariantResolver` (`src/hscaffold/module/ticket/plan/variant/variant.py`): `src/hscaffold/module/ticket/pack/selection/selection.py`, `src/hscaffold/module/ticket/plan/approval/gate.py`, `src/hscaffold/module/ticket/plan/planning.py`, `tests/module/ticket/plan/approval/test_variant.py`, `tests/module/ticket/plan/planning/variant/test_variant.py`, `tests/module/ticket/plan/variant/scenario/helpers.py`, `tests/module/ticket/plan/variant/test_variant.py`
- `hscaffold.module.ticket.run.check.check.PackClaimCheck` (`src/hscaffold/module/ticket/run/check/check.py`): `src/hscaffold/module/ticket/run/claim/claim.py`, `tests/module/ticket/run/check/test_check.py`, `tests/module/ticket/run/claim/test_claim.py`
- `hscaffold.module.ticket.run.claim.claim.TicketClaims` (`src/hscaffold/module/ticket/run/claim/claim.py`): `src/hscaffold/module/ticket/review/fix/fix.py`, `src/hscaffold/module/ticket/run/wave/wave.py`, `tests/module/ticket/review/fix/test_claim.py`, `tests/module/ticket/run/claim/test_claim.py`, `tests/module/ticket/run/wave/test_claim.py`
- `hscaffold.module.ticket.run.document.document.TicketDocumentGuard` (`src/hscaffold/module/ticket/run/document/document.py`): `src/hscaffold/module/ticket/run/gate/gate.py`, `src/hscaffold/module/ticket/run/integration/integration.py`, `tests/module/ticket/run/document/test_document.py`
- `hscaffold.module.ticket.run.exception.ticket_run_errors.SETicketRunConflictUnresolved` (`src/hscaffold/module/ticket/run/exception/ticket_run_errors.py`): `src/hscaffold/module/ticket/run/exception/__init__.py`, `src/hscaffold/module/ticket/run/integration/integration.py`, `tests/module/ticket/run/exception/test_ticket_run_errors.py`, `tests/module/ticket/run/integration/test_forward.py`, `tests/module/ticket/run/integration/test_integration.py`
- `hscaffold.module.ticket.run.exception.ticket_run_errors.SETicketRunDocumentClaimed` (`src/hscaffold/module/ticket/run/exception/ticket_run_errors.py`): `src/hscaffold/module/ticket/run/document/document.py`, `src/hscaffold/module/ticket/run/exception/__init__.py`, `tests/module/ticket/run/document/test_document.py`, `tests/module/ticket/run/exception/test_ticket_run_errors.py`, `tests/module/ticket/run/integration/test_document.py`, `tests/module/ticket/run/integration/test_forward.py`
- `hscaffold.module.ticket.run.exception.ticket_run_errors.SETicketRunDoneFailed` (`src/hscaffold/module/ticket/run/exception/ticket_run_errors.py`): `src/hscaffold/module/ticket/run/exception/__init__.py`, `src/hscaffold/module/ticket/run/run.py`, `tests/module/ticket/run/exception/test_ticket_run_errors.py`, `tests/module/ticket/run/run/explanation/test_explanation.py`
- `hscaffold.module.ticket.run.exception.ticket_run_errors.SETicketRunError` (`src/hscaffold/module/ticket/run/exception/ticket_run_errors.py`): `src/hscaffold/module/ticket/run/exception/__init__.py`, `tests/module/ticket/run/exception/test_ticket_run_errors.py`
- `hscaffold.module.ticket.run.exception.ticket_run_errors.SETicketRunPathMissing` (`src/hscaffold/module/ticket/run/exception/ticket_run_errors.py`): `src/hscaffold/module/ticket/run/exception/__init__.py`, `src/hscaffold/module/ticket/run/gate/gate.py`, `tests/module/ticket/run/exception/test_ticket_run_errors.py`, `tests/module/ticket/run/gate/test_cited.py`, `tests/module/ticket/run/gate/test_gate.py`, `tests/module/ticket/run/run/test_refusal.py`
- `hscaffold.module.ticket.run.exception.ticket_run_errors.SETicketRunPlanChangeNeeded` (`src/hscaffold/module/ticket/run/exception/ticket_run_errors.py`): `src/hscaffold/module/ticket/run/exception/__init__.py`, `src/hscaffold/module/ticket/run/wave/wave.py`, `tests/module/ticket/run/wave/test_claim.py`
- `hscaffold.module.ticket.run.exception.ticket_run_errors.SETicketRunRebuildNeeded` (`src/hscaffold/module/ticket/run/exception/ticket_run_errors.py`): `src/hscaffold/module/ticket/run/exception/__init__.py`, `src/hscaffold/module/ticket/run/wave/wave.py`, `tests/module/ticket/run/wave/test_claim.py`
- `hscaffold.module.ticket.run.exception.ticket_run_errors.SETicketRunTaskFailed` (`src/hscaffold/module/ticket/run/exception/ticket_run_errors.py`): `src/hscaffold/module/ticket/run/exception/__init__.py`, `src/hscaffold/module/ticket/run/wave/wave.py`, `tests/e2e/parity/run/test_fix.py`, `tests/e2e/parity/run/test_wave.py`, `tests/e2e/parity/run/test_worktree.py`, `tests/module/ticket/run/exception/test_ticket_run_errors.py`, `tests/module/ticket/run/run/test_refusal.py`, `tests/module/ticket/run/run/test_resume.py`, `tests/module/ticket/run/test_journal_event.py`, `tests/module/ticket/run/wave/credit/share/test_share.py` and 3 more
- `hscaffold.module.ticket.run.factory.factory.TicketRunFactory` (`src/hscaffold/module/ticket/run/factory/factory.py`): `src/hscaffold/module/board/babysit/build/build.py`, `src/hscaffold/module/ticket/group/run/run.py`, `tests/module/ticket/run/factory/test_factory.py`, `tests/module/ticket/run/factory/test_routing.py`, `tests/module/ticket/run/run/test_refusal.py`, `tests/module/ticket/run/run/test_resume.py`, `tests/module/ticket/run/test_journal_event.py`
- `hscaffold.module.ticket.run.gate.gate.TicketRunGate` (`src/hscaffold/module/ticket/run/gate/gate.py`): `src/hscaffold/module/ticket/group/approval/approval.py`, `src/hscaffold/module/ticket/run/run.py`, `tests/e2e/parity/plan/test_graph.py`, `tests/module/ticket/run/gate/test_cited.py`, `tests/module/ticket/run/gate/test_document.py`, `tests/module/ticket/run/gate/test_gate.py`
- `hscaffold.module.ticket.run.integration.integration.TicketIntegration` (`src/hscaffold/module/ticket/run/integration/integration.py`): `src/hscaffold/module/ticket/review/fix/fix.py`, `src/hscaffold/module/ticket/run/claim/claim.py`, `src/hscaffold/module/ticket/run/run.py`, `src/hscaffold/module/ticket/run/wave/wave.py`, `tests/e2e/parity/doc/conftest.py`, `tests/e2e/parity/doc/test_readme.py`, `tests/e2e/parity/run/test_wave.py`, `tests/module/ticket/review/fix/test_claim.py`, `tests/module/ticket/review/fix/test_fix.py`, `tests/module/ticket/review/fix/test_routing.py` and 14 more
- `hscaffold.module.ticket.run.load.load.TicketTestLoad` (`src/hscaffold/module/ticket/run/load/load.py`): `src/hscaffold/module/ticket/review/fix/fix.py`, `src/hscaffold/module/ticket/run/claim/claim.py`, `src/hscaffold/module/ticket/run/factory/factory.py`, `src/hscaffold/module/ticket/run/run.py`, `src/hscaffold/module/ticket/run/wave/wave.py`, `src/hscaffold/module/ticket/run/worker/factory/factory.py`, `src/hscaffold/module/ticket/run/worker/worker.py`, `tests/e2e/parity/run/test_wave.py`, `tests/module/ticket/run/claim/test_claim.py`, `tests/module/ticket/run/load/test_load.py` and 15 more
- `hscaffold.module.ticket.run.prompt.prompt.WorkerPrompt` (`src/hscaffold/module/ticket/run/prompt/prompt.py`): `src/hscaffold/module/ticket/run/integration/integration.py`, `src/hscaffold/module/ticket/run/worker/worker.py`, `tests/module/ticket/run/prompt/test_prompt.py`, `tests/module/ticket/run/prompt/test_untrusted.py`, `tests/module/ticket/run/worker/test_worker.py`
- `hscaffold.module.ticket.run.run.TicketRun` (`src/hscaffold/module/ticket/run/run.py`): `src/hscaffold/module/ticket/group/run/run.py`, `src/hscaffold/module/ticket/run/factory/factory.py`, `tests/e2e/parity/run/test_wave.py`, `tests/module/ticket/review/fix/test_claim.py`, `tests/module/ticket/review/fix/test_fix.py`, `tests/module/ticket/review/fix/test_routing.py`, `tests/module/ticket/run/factory/test_factory.py`, `tests/module/ticket/run/helpers.py`, `tests/module/ticket/run/run/explanation/test_explanation.py`, `tests/module/ticket/run/run/test_refusal.py` and 5 more
- `hscaffold.module.ticket.run.sandbox.exception.sandbox_errors.SESandboxCatalogUnreadable` (`src/hscaffold/module/ticket/run/sandbox/exception/sandbox_errors.py`): `src/hscaffold/module/ticket/run/sandbox/exception/__init__.py`, `src/hscaffold/module/ticket/run/sandbox/sandbox.py`, `tests/module/ticket/run/sandbox/test_sandbox.py`
- `hscaffold.module.ticket.run.sandbox.exception.sandbox_errors.SESandboxConfigUnreadable` (`src/hscaffold/module/ticket/run/sandbox/exception/sandbox_errors.py`): `src/hscaffold/module/ticket/run/sandbox/exception/__init__.py`, `src/hscaffold/module/ticket/run/sandbox/sandbox.py`, `tests/module/ticket/run/sandbox/test_sandbox.py`
- `hscaffold.module.ticket.run.sandbox.exception.sandbox_errors.SESandboxError` (`src/hscaffold/module/ticket/run/sandbox/exception/sandbox_errors.py`): `src/hscaffold/module/ticket/run/sandbox/exception/__init__.py`, `src/hscaffold/module/ticket/run/worker/worker.py`
- `hscaffold.module.ticket.run.sandbox.sandbox.SandboxPolicyReader` (`src/hscaffold/module/ticket/run/sandbox/sandbox.py`): `src/hscaffold/module/ticket/run/worker/worker.py`, `tests/module/ticket/run/sandbox/test_sandbox.py`, `tests/module/ticket/run/worker/sandbox/test_policy.py`
- `hscaffold.module.ticket.run.wave.credit.credit.WaveCredit` (`src/hscaffold/module/ticket/run/wave/credit/credit.py`): `src/hscaffold/module/ticket/run/wave/wave.py`, `tests/module/ticket/run/wave/credit/test_credit.py`
- `hscaffold.module.ticket.run.wave.wave.TicketWave` (`src/hscaffold/module/ticket/run/wave/wave.py`): `src/hscaffold/module/ticket/review/fix/fix.py`, `src/hscaffold/module/ticket/run/run.py`, `tests/e2e/parity/run/test_wave.py`, `tests/module/ticket/run/wave/credit/share/test_limit.py`, `tests/module/ticket/run/wave/credit/share/test_session.py`, `tests/module/ticket/run/wave/credit/share/test_share.py`, `tests/module/ticket/run/wave/test_claim.py`, `tests/module/ticket/run/wave/test_final.py`, `tests/module/ticket/run/wave/test_retry.py`, `tests/module/ticket/run/wave/test_routing.py` and 1 more
- `hscaffold.module.ticket.run.worker.factory.factory.TaskWorkerFactory` (`src/hscaffold/module/ticket/run/worker/factory/factory.py`): `src/hscaffold/module/ticket/review/fix/fix.py`, `src/hscaffold/module/ticket/run/wave/wave.py`, `tests/module/ticket/run/wave/test_wave.py`, `tests/module/ticket/run/worker/factory/test_factory.py`
- `hscaffold.module.ticket.run.worker.worker.TaskWorker` (`src/hscaffold/module/ticket/run/worker/worker.py`): `src/hscaffold/module/ticket/review/fix/fix.py`, `src/hscaffold/module/ticket/run/wave/wave.py`, `src/hscaffold/module/ticket/run/worker/factory/factory.py`, `tests/module/ticket/run/worker/factory/test_factory.py`, `tests/module/ticket/run/worker/report/test_report.py`, `tests/module/ticket/run/worker/sandbox/test_policy.py`, `tests/module/ticket/run/worker/test_fixer.py`, `tests/module/ticket/run/worker/test_keep.py`, `tests/module/ticket/run/worker/test_retry.py`, `tests/module/ticket/run/worker/test_worker.py`
- `tests.engine.orchestrator.fix.router.stand_in_review.StandInReview` (`tests/engine/orchestrator/fix/router/stand_in_review.py`): `tests/engine/orchestrator/fix/router/test_files_named.py`, `tests/engine/orchestrator/fix/router/test_only_own.py`, `tests/engine/orchestrator/fix/router/test_route.py`
- `tests.engine.orchestrator.fix.scripted_check.ScriptedClaimCheck` (`tests/engine/orchestrator/fix/scripted_check.py`): `tests/engine/orchestrator/fix/judge/test_judge.py`, `tests/engine/orchestrator/fix/proof/test_proof.py`
- `tests.module.ticket.plan.helpers.a_plan` (`tests/module/ticket/plan/helpers.py`): `tests/module/ticket/pack/selection/selection/personal/test_personal.py`, `tests/module/ticket/pack/selection/selection/test_recorded.py`, `tests/module/ticket/plan/arrangement/test_arrangement.py`, `tests/module/ticket/plan/document/test_file.py`, `tests/module/ticket/plan/document/test_icon.py`, `tests/module/ticket/plan/document/test_view.py`, `tests/module/ticket/plan/document/variant/test_variant.py`, `tests/module/ticket/plan/document/workflow/test_record.py`, `tests/module/ticket/plan/document/workflow/test_show.py`, `tests/module/ticket/plan/question/task/test_task.py`
- `tests.module.ticket.plan.helpers.a_task` (`tests/module/ticket/plan/helpers.py`): `tests/command/ticket/helpers.py`, `tests/command/ticket/test_run.py`, `tests/e2e/parity/hook/test_hook.py`, `tests/module/board/babysit/plan/test_plan.py`, `tests/module/board/babysit/plan/writer/test_writer.py`, `tests/module/board/babysit/round/round/helpers.py`, `tests/module/rule/hook/check/failure/owner/test_owner.py`, `tests/module/rule/hook/guard/ownership/helpers.py`, `tests/module/rule/hook/guard/ownership/test_glob.py`, `tests/module/ticket/done/check/helpers.py` and 12 more
- `tests.module.ticket.plan.planning.helpers.a_task` (`tests/module/ticket/plan/planning/helpers.py`): `tests/module/ticket/plan/planning/test_plan.py`, `tests/module/ticket/plan/planning/test_refusal.py`, `tests/module/ticket/plan/question/test_planning.py`
- `tests.module.ticket.plan.planning.helpers.adapter` (`tests/module/ticket/plan/planning/helpers.py`): `tests/e2e/parity/start/test_assignee.py`, `tests/e2e/parity/start/test_group.py`, `tests/e2e/parity/start/test_rule.py`, `tests/module/ticket/group/planning/test_assignee.py`, `tests/module/ticket/group/planning/test_planning.py`, `tests/module/ticket/group/planning/test_workflow.py`, `tests/module/ticket/plan/planning/notify/test_notify.py`, `tests/module/ticket/plan/planning/test_assignee.py`, `tests/module/ticket/plan/planning/test_plan.py`, `tests/module/ticket/plan/planning/test_refusal.py` and 4 more
- `tests.module.ticket.plan.planning.helpers.an_answer` (`tests/module/ticket/plan/planning/helpers.py`): `tests/e2e/parity/start/test_assignee.py`, `tests/e2e/parity/start/test_group.py`, `tests/e2e/parity/start/test_rule.py`, `tests/module/ticket/group/planning/test_assignee.py`, `tests/module/ticket/group/planning/test_planning.py`, `tests/module/ticket/group/planning/test_workflow.py`, `tests/module/ticket/plan/planning/notify/test_notify.py`, `tests/module/ticket/plan/planning/test_assignee.py`, `tests/module/ticket/plan/planning/test_plan.py`, `tests/module/ticket/plan/planning/test_refusal.py` and 4 more
- `tests.module.ticket.plan.planning.helpers.cyclic_tasks` (`tests/module/ticket/plan/planning/helpers.py`): `tests/module/ticket/plan/planning/test_refusal.py`
- `tests.module.ticket.plan.planning.helpers.log_folder` (`tests/module/ticket/plan/planning/helpers.py`): `tests/module/ticket/plan/planning/test_plan.py`
- `tests.module.ticket.plan.planning.helpers.plan` (`tests/module/ticket/plan/planning/helpers.py`): `tests/module/ticket/plan/planning/test_plan.py`, `tests/module/ticket/plan/planning/test_refusal.py`
- `tests.module.ticket.plan.planning.helpers.planning` (`tests/module/ticket/plan/planning/helpers.py`): `tests/module/ticket/plan/planning/notify/test_notify.py`, `tests/module/ticket/plan/planning/test_assignee.py`, `tests/module/ticket/plan/planning/test_plan.py`, `tests/module/ticket/plan/planning/test_refusal.py`, `tests/module/ticket/plan/planning/test_workflow.py`, `tests/module/ticket/plan/question/test_planning.py`
- `tests.module.ticket.plan.planning.helpers.project` (`tests/module/ticket/plan/planning/helpers.py`): `tests/module/ticket/plan/planning/notify/test_notify.py`, `tests/module/ticket/plan/planning/test_assignee.py`, `tests/module/ticket/plan/planning/test_plan.py`, `tests/module/ticket/plan/planning/test_refusal.py`, `tests/module/ticket/plan/planning/test_workflow.py`, `tests/module/ticket/plan/planning/variant/test_variant.py`, `tests/module/ticket/plan/question/test_planning.py`, `tests/module/ticket/plan/variant/scenario/helpers.py`
- `tests.module.ticket.plan.planning.helpers.prompts` (`tests/module/ticket/plan/planning/helpers.py`): `tests/e2e/parity/start/test_assignee.py`, `tests/e2e/parity/start/test_rule.py`, `tests/module/ticket/group/planning/test_assignee.py`, `tests/module/ticket/plan/planning/test_assignee.py`, `tests/module/ticket/plan/planning/test_plan.py`, `tests/module/ticket/plan/planning/test_refusal.py`, `tests/module/ticket/plan/planning/test_workflow.py`, `tests/module/ticket/plan/planning/variant/test_variant.py`, `tests/module/ticket/plan/question/test_planning.py`, `tests/module/ticket/plan/variant/scenario/test_people.py`
- `tests.module.ticket.plan.planning.helpers.valid_tasks` (`tests/module/ticket/plan/planning/helpers.py`): `tests/e2e/parity/start/test_assignee.py`, `tests/e2e/parity/start/test_group.py`, `tests/e2e/parity/start/test_rule.py`, `tests/module/ticket/group/planning/test_assignee.py`, `tests/module/ticket/group/planning/test_planning.py`, `tests/module/ticket/group/planning/test_workflow.py`, `tests/module/ticket/plan/planning/notify/test_notify.py`, `tests/module/ticket/plan/planning/test_assignee.py`, `tests/module/ticket/plan/planning/test_plan.py`, `tests/module/ticket/plan/planning/test_refusal.py` and 4 more
- `tests.module.ticket.plan.question.conftest.terminal` (`tests/module/ticket/plan/question/conftest.py`): `tests/module/ticket/plan/planning/test_plan.py`, `tests/module/ticket/plan/question/review/helpers.py`, `tests/module/ticket/plan/question/task/test_task.py`, `tests/module/ticket/plan/question/test_planning.py`, `tests/module/ticket/plan/question/view/test_view.py`
- `tests.module.ticket.plan.question.review.helpers.a_project` (`tests/module/ticket/plan/question/review/helpers.py`): `tests/module/ticket/plan/question/review/test_answer.py`, `tests/module/ticket/plan/question/review/test_unattended.py`, `tests/module/ticket/plan/question/review/test_workflow.py`
- `tests.module.ticket.plan.question.review.helpers.approve` (`tests/module/ticket/plan/question/review/helpers.py`): `tests/module/ticket/plan/question/review/test_unattended.py`
- `tests.module.ticket.plan.question.review.helpers.covering_tasks` (`tests/module/ticket/plan/question/review/helpers.py`): `tests/module/ticket/plan/question/review/test_workflow.py`
- `tests.module.ticket.plan.question.review.helpers.run_review` (`tests/module/ticket/plan/question/review/helpers.py`): `tests/module/ticket/plan/question/review/test_answer.py`, `tests/module/ticket/plan/question/review/test_unattended.py`, `tests/module/ticket/plan/question/review/test_workflow.py`
- `tests.module.ticket.plan.question.review.helpers.storage_tasks` (`tests/module/ticket/plan/question/review/helpers.py`): `tests/module/ticket/plan/question/review/test_answer.py`, `tests/module/ticket/plan/question/review/test_unattended.py`
- `tests.module.ticket.plan.question.review.helpers.unread` (`tests/module/ticket/plan/question/review/helpers.py`): `tests/module/ticket/plan/question/review/test_unattended.py`
- `tests.module.ticket.plan.variant.helpers.a_brief` (`tests/module/ticket/plan/variant/helpers.py`): `tests/module/ticket/plan/variant/test_variant.py`
- `tests.module.ticket.plan.variant.helpers.a_claim` (`tests/module/ticket/plan/variant/helpers.py`): `tests/module/ticket/plan/variant/test_variant.py`
- `tests.module.ticket.plan.variant.helpers.a_file` (`tests/module/ticket/plan/variant/helpers.py`): `tests/module/ticket/plan/variant/test_variant.py`
- `tests.module.ticket.plan.variant.helpers.a_hash` (`tests/module/ticket/plan/variant/helpers.py`): `tests/module/ticket/plan/variant/test_variant.py`
- `tests.module.ticket.plan.variant.helpers.a_method` (`tests/module/ticket/plan/variant/helpers.py`): `tests/module/ticket/plan/variant/test_variant.py`
- `tests.module.ticket.plan.variant.helpers.a_pack` (`tests/module/ticket/plan/variant/helpers.py`): `tests/module/ticket/plan/variant/test_variant.py`
- `tests.module.ticket.plan.variant.helpers.a_project` (`tests/module/ticket/plan/variant/helpers.py`): `tests/module/ticket/plan/variant/test_variant.py`
- `tests.module.ticket.plan.variant.helpers.a_rule` (`tests/module/ticket/plan/variant/helpers.py`): `tests/module/ticket/plan/variant/test_variant.py`
- `tests.module.ticket.plan.variant.helpers.the_settings` (`tests/module/ticket/plan/variant/helpers.py`): `tests/module/ticket/plan/variant/test_variant.py`
- `tests.module.ticket.plan.variant.helpers.the_tree` (`tests/module/ticket/plan/variant/helpers.py`): `tests/module/ticket/plan/variant/test_variant.py`
- `tests.module.ticket.plan.variant.scenario.helpers.a_gate` (`tests/module/ticket/plan/variant/scenario/helpers.py`): `tests/module/ticket/plan/variant/scenario/test_people.py`
- `tests.module.ticket.plan.variant.scenario.helpers.a_home` (`tests/module/ticket/plan/variant/scenario/helpers.py`): `tests/module/ticket/plan/variant/scenario/test_people.py`
- `tests.module.ticket.plan.variant.scenario.helpers.a_planning` (`tests/module/ticket/plan/variant/scenario/helpers.py`): `tests/module/ticket/plan/variant/scenario/test_people.py`
- `tests.module.ticket.plan.variant.scenario.helpers.a_project` (`tests/module/ticket/plan/variant/scenario/helpers.py`): `tests/module/ticket/plan/variant/scenario/test_people.py`
- Truncated: 3 more names are imported and not listed.
