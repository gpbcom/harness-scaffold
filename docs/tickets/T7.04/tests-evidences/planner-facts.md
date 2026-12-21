# 🧭 Planner facts: T7.04

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `ab235000` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T3.30** (open): `src/hscaffold/conf/.graphify/`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/templates/adapter/ai/claude/settings.json`, `src/hscaffold/conf/templates/adapter/ai/codex/hooks.json`, `src/hscaffold/conf/templates/adapter/ai/cursor/cursor/hooks.json`, `src/hscaffold/conf/templates/adapter/ai/cursor/grok/hooks/hscaffold.json`, `src/hscaffold/conf/templates/adapter/ai/gemini/settings.json`, `src/hscaffold/extension/adapter/ai/claude/.graphify/`, `src/hscaffold/extension/adapter/ai/claude/README.md`, `src/hscaffold/extension/adapter/ai/claude/claude.py`, `src/hscaffold/extension/adapter/ai/claude/hook/mapping.py`, `src/hscaffold/extension/adapter/ai/codex/.graphify/`, `src/hscaffold/extension/adapter/ai/codex/README.md`, `src/hscaffold/extension/adapter/ai/codex/hook/mapping.py`, `src/hscaffold/extension/adapter/ai/cursor/.graphify/`, `src/hscaffold/extension/adapter/ai/cursor/README.md`, `src/hscaffold/extension/adapter/ai/cursor/hook/mapping.py`, `src/hscaffold/extension/adapter/ai/gemini/.graphify/`, `src/hscaffold/extension/adapter/ai/gemini/README.md`, `src/hscaffold/extension/adapter/ai/gemini/hook/mapping.py`, `src/hscaffold/extension/adapter/ai/hook.py`, `src/hscaffold/model/module/lifecycle/.graphify/`, `src/hscaffold/model/module/lifecycle/README.md`, `src/hscaffold/model/module/lifecycle/approval/__init__.py`, `src/hscaffold/model/module/lifecycle/approval/change/__init__.py`, `src/hscaffold/model/module/lifecycle/approval/change/change.py`, `src/hscaffold/model/module/lifecycle/approval/change/enums.py`, `src/hscaffold/model/module/lifecycle/approval/change/exception/__init__.py`, `src/hscaffold/model/module/lifecycle/approval/change/exception/required_change_exceptions.py`, `src/hscaffold/model/module/lifecycle/approval/change/set/__init__.py`, `src/hscaffold/model/module/lifecycle/approval/change/set/exception/__init__.py`, `src/hscaffold/model/module/lifecycle/approval/change/set/exception/required_change_set_exceptions.py`, `src/hscaffold/model/module/lifecycle/approval/change/set/set.py`, `src/hscaffold/model/module/rule/.graphify/`, `src/hscaffold/model/module/rule/README.md`, `src/hscaffold/model/module/rule/hook/enums.py`, `src/hscaffold/model/module/rule/hook/event/event.py`, `src/hscaffold/module/lifecycle/.graphify/`, `src/hscaffold/module/lifecycle/README.md`, `src/hscaffold/module/lifecycle/approval/__init__.py`, `src/hscaffold/module/lifecycle/approval/approval.py`, `src/hscaffold/module/lifecycle/approval/change/__init__.py`, `src/hscaffold/module/lifecycle/approval/change/change.py`, `src/hscaffold/module/lifecycle/approval/repository/__init__.py`, `src/hscaffold/module/lifecycle/approval/repository/repository.py`, `src/hscaffold/module/lifecycle/exception/__init__.py`, `src/hscaffold/module/lifecycle/exception/lifecycle_errors.py`, `src/hscaffold/module/lifecycle/uninstall/uninstall.py`, `src/hscaffold/module/lifecycle/upgrade/upgrade.py`, `src/hscaffold/module/rule/.graphify/`, `src/hscaffold/module/rule/README.md`, `src/hscaffold/module/rule/hook/flow.py`, `src/hscaffold/module/rule/hook/guard/confirm/__init__.py`, `src/hscaffold/module/rule/hook/guard/confirm/confirm.py`, `tests/command/rule/test_hook.py`, `tests/contract/hook/contract.py`, `tests/contract/hook/recording/claude-code.json`, `tests/contract/hook/recording/codex.json`, `tests/contract/hook/recording/cursor.json`, `tests/contract/hook/recording/gemini.json`, `tests/extension/adapter/ai/claude/claude/settings/test_lifecycle.py`, `tests/extension/adapter/ai/claude/claude/settings/test_settings.py`, `tests/extension/adapter/ai/claude/claude/settings/test_surfaces.py`, `tests/extension/adapter/ai/claude/claude/test_files.py`, `tests/extension/adapter/ai/claude/claude/test_scopes.py`, `tests/extension/adapter/ai/codex/test_files.py`, `tests/extension/adapter/ai/cursor/templates/test_rendering.py`, `tests/extension/adapter/ai/gemini/templates/test_catalog.py`, `tests/extension/adapter/ai/hook/stand_in_mapping.py`, `tests/extension/adapter/ai/hook/test_mapping.py`, `tests/model/module/lifecycle/approval/change/set/test_set.py`, `tests/model/module/lifecycle/approval/change/test_change.py`, `tests/model/module/lifecycle/approval/change/test_enums.py`, `tests/model/module/rule/hook/event/test_event.py`, `tests/model/module/rule/hook/test_enums.py`, `tests/module/lifecycle/approval/change/helpers.py`, `tests/module/lifecycle/approval/change/test_pack.py`, `tests/module/lifecycle/approval/change/test_refusal.py`, `tests/module/lifecycle/approval/change/test_rule.py`, `tests/module/lifecycle/approval/repository/test_repository.py`, `tests/module/lifecycle/approval/test_approval.py`, `tests/module/lifecycle/exception/test_lifecycle_errors.py`, `tests/module/lifecycle/uninstall/test_dogfooding.py`, `tests/module/lifecycle/upgrade/test_dogfooding.py`, `tests/module/rule/hook/guard/confirm/test_confirm.py`, `tests/module/rule/hook/test_event.py`, `tests/module/rule/hook/test_flow.py`
- **T3.33** (open): `src/hscaffold/conf/.graphify/`, `src/hscaffold/conf/.graphify/graph.svg`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/app.yaml`, `src/hscaffold/model/module/spec/.graphify/`, `src/hscaffold/model/module/spec/.graphify/graph.svg`, `src/hscaffold/model/module/spec/README.md`, `src/hscaffold/model/module/spec/wording/.graphify/`, `src/hscaffold/model/module/spec/wording/.graphify/graph.svg`, `src/hscaffold/model/module/spec/wording/README.md`, `src/hscaffold/model/module/spec/wording/__init__.py`, `src/hscaffold/model/module/spec/wording/catalog/__init__.py`, `src/hscaffold/model/module/spec/wording/catalog/catalog.py`, `src/hscaffold/model/module/spec/wording/catalog/exception/__init__.py`, `src/hscaffold/model/module/spec/wording/catalog/exception/wording_catalog_exceptions.py`, `src/hscaffold/module/spec/.graphify/`, `src/hscaffold/module/spec/.graphify/graph.svg`, `src/hscaffold/module/spec/README.md`, `src/hscaffold/module/spec/wording/.graphify/`, `src/hscaffold/module/spec/wording/.graphify/graph.svg`, `src/hscaffold/module/spec/wording/README.md`, `src/hscaffold/module/spec/wording/__init__.py`, `src/hscaffold/module/spec/wording/catalog/__init__.py`, `src/hscaffold/module/spec/wording/catalog/catalog.py`, `src/hscaffold/module/spec/wording/exception/__init__.py`, `src/hscaffold/module/spec/wording/exception/wording_errors.py`, `src/hscaffold/module/spec/wording/measure/__init__.py`, `src/hscaffold/module/spec/wording/measure/measure.py`, `src/hscaffold/module/spec/wording/selection/__init__.py`, `src/hscaffold/module/spec/wording/selection/selection.py`, `src/hscaffold/module/spec/wording/statement/__init__.py`, `src/hscaffold/module/spec/wording/statement/statement.py`, `src/hscaffold/module/spec/wording/wording.py`, `tests/model/module/spec/wording/catalog/test_catalog.py`, `tests/module/spec/wording/catalog/test_catalog.py`, `tests/module/spec/wording/exception/test_wording_errors.py`, `tests/module/spec/wording/measure/test_measure.py`, `tests/module/spec/wording/selection/test_selection.py`, `tests/module/spec/wording/statement/test_statement.py`, `tests/module/spec/wording/test_behaviour.py`, `tests/module/spec/wording/test_wording.py`
- **T3.34** (open): `src/hscaffold/model/module/spec/.graphify/`, `src/hscaffold/model/module/spec/README.md`, `src/hscaffold/model/module/spec/glossary/__init__.py`, `src/hscaffold/model/module/spec/glossary/term/__init__.py`, `src/hscaffold/model/module/spec/glossary/term/exception/__init__.py`, `src/hscaffold/model/module/spec/glossary/term/exception/glossary_term_exceptions.py`, `src/hscaffold/model/module/spec/glossary/term/term.py`, `src/hscaffold/module/spec/.graphify/`, `src/hscaffold/module/spec/README.md`, `src/hscaffold/module/spec/check/semantic/semantic.py`, `src/hscaffold/module/spec/clarification/clarification.py`, `src/hscaffold/module/spec/glossary/__init__.py`, `src/hscaffold/module/spec/glossary/check/__init__.py`, `src/hscaffold/module/spec/glossary/check/check.py`, `src/hscaffold/module/spec/glossary/drift/__init__.py`, `src/hscaffold/module/spec/glossary/drift/drift.py`, `src/hscaffold/module/spec/glossary/exception/__init__.py`, `src/hscaffold/module/spec/glossary/exception/glossary_errors.py`, `src/hscaffold/module/spec/glossary/page/__init__.py`, `src/hscaffold/module/spec/glossary/page/page.py`, `src/hscaffold/module/spec/glossary/variant/__init__.py`, `src/hscaffold/module/spec/glossary/variant/variant.py`, `tests/model/module/spec/glossary/term/test_term.py`, `tests/module/spec/check/semantic/test_semantic.py`, `tests/module/spec/clarification/clarification/test_raise.py`, `tests/module/spec/glossary/check/test_check.py`, `tests/module/spec/glossary/drift/test_drift.py`, `tests/module/spec/glossary/exception/test_glossary_errors.py`, `tests/module/spec/glossary/page/test_page.py`, `tests/module/spec/glossary/test_flow.py`, `tests/module/spec/glossary/test_speed.py`, `tests/module/spec/glossary/variant/test_variant.py`
- **T3.37** (open): `src/hscaffold/command/.graphify/`, `src/hscaffold/command/README.md`, `src/hscaffold/command/spec/change.py`, `src/hscaffold/command/spec/spec.py`, `src/hscaffold/model/core/config/.graphify/`, `src/hscaffold/model/core/config/README.md`, `src/hscaffold/model/core/config/harness/config/config.py`, `src/hscaffold/model/core/config/spec/__init__.py`, `src/hscaffold/model/core/config/spec/config.py`, `src/hscaffold/model/core/config/spec/enums.py`, `src/hscaffold/model/core/config/spec/exception/__init__.py`, `src/hscaffold/model/core/config/spec/exception/specs_config_exceptions.py`, `src/hscaffold/model/module/spec/.graphify/`, `src/hscaffold/model/module/spec/README.md`, `src/hscaffold/model/module/spec/change/__init__.py`, `src/hscaffold/model/module/spec/change/contradiction/__init__.py`, `src/hscaffold/model/module/spec/change/contradiction/contradiction.py`, `src/hscaffold/model/module/spec/change/contradiction/exception/__init__.py`, `src/hscaffold/model/module/spec/change/contradiction/exception/spec_change_contradiction_exceptions.py`, `src/hscaffold/model/module/spec/change/enums.py`, `src/hscaffold/model/module/spec/change/item/__init__.py`, `src/hscaffold/model/module/spec/change/item/exception/__init__.py`, `src/hscaffold/model/module/spec/change/item/exception/spec_change_item_exceptions.py`, `src/hscaffold/model/module/spec/change/item/item.py`, `src/hscaffold/model/module/spec/change/proposal/__init__.py`, `src/hscaffold/model/module/spec/change/proposal/exception/__init__.py`, `src/hscaffold/model/module/spec/change/proposal/exception/spec_change_proposal_exceptions.py`, `src/hscaffold/model/module/spec/change/proposal/proposal.py`, `src/hscaffold/module/spec/.graphify/`, `src/hscaffold/module/spec/README.md`, `src/hscaffold/module/spec/change/__init__.py`, `src/hscaffold/module/spec/change/archive/__init__.py`, `src/hscaffold/module/spec/change/archive/archive.py`, `src/hscaffold/module/spec/change/check/__init__.py`, `src/hscaffold/module/spec/change/check/check.py`, `src/hscaffold/module/spec/change/contradiction/__init__.py`, `src/hscaffold/module/spec/change/contradiction/search.py`, `src/hscaffold/module/spec/change/creation/__init__.py`, `src/hscaffold/module/spec/change/creation/creation.py`, `src/hscaffold/module/spec/change/exception/__init__.py`, `src/hscaffold/module/spec/change/exception/spec_change_errors.py`, `src/hscaffold/module/spec/change/flow.py`, `src/hscaffold/module/spec/change/merge/__init__.py`, `src/hscaffold/module/spec/change/merge/merge.py`, `src/hscaffold/module/spec/change/merge/preview/__init__.py`, `src/hscaffold/module/spec/change/merge/preview/preview.py`, `src/hscaffold/module/spec/change/page/__init__.py`, `src/hscaffold/module/spec/change/page/page.py`, `src/hscaffold/module/spec/change/plan/__init__.py`, `src/hscaffold/module/spec/change/plan/plan.py`, `src/hscaffold/module/spec/change/proposal/__init__.py`, `src/hscaffold/module/spec/change/proposal/file.py`, `src/hscaffold/module/spec/change/readme/__init__.py`, `src/hscaffold/module/spec/change/readme/readme.py`, `src/hscaffold/module/spec/change/tree/__init__.py`, `src/hscaffold/module/spec/change/tree/tree.py`, `src/hscaffold/module/spec/check/structure/reference/link.py`, `src/hscaffold/module/spec/tree/document/document.py`, `tests/command/spec/change/test_change.py`, `tests/command/spec/test_change.py`, `tests/command/spec/test_spec.py`, `tests/model/core/config/harness/config/test_config.py`, `tests/model/core/config/spec/test_config.py`, `tests/model/core/config/spec/test_enums.py`, `tests/model/module/spec/change/contradiction/test_contradiction.py`, `tests/model/module/spec/change/item/test_item.py`, `tests/model/module/spec/change/proposal/test_proposal.py`, `tests/model/module/spec/change/test_enums.py`, `tests/module/spec/change/archive/test_archive.py`, `tests/module/spec/change/check/test_check.py`, `tests/module/spec/change/contradiction/test_search.py`, `tests/module/spec/change/creation/test_creation.py`, `tests/module/spec/change/exception/test_exit.py`, `tests/module/spec/change/helpers.py`, `tests/module/spec/change/merge/test_merge.py`, `tests/module/spec/change/merge/test_refusal.py`, `tests/module/spec/change/page/test_page.py`, `tests/module/spec/change/plan/test_plan.py`, `tests/module/spec/change/proposal/test_file.py`, `tests/module/spec/change/readme/test_readme.py`, `tests/module/spec/change/tree/test_link.py`, `tests/module/spec/change/tree/test_tree.py`
- **T4.17** (open): `src/hscaffold/conf/.graphify/`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/job.yml`, `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/project/image.yml`, `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/project/playwright.yml`, `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/project/scan.yml`, `src/hscaffold/conf/templates/adapter/git/github/pipeline/project/document.yml`, `src/hscaffold/conf/templates/adapter/git/github/pipeline/project/image.yml`, `src/hscaffold/conf/templates/adapter/git/github/pipeline/project/playwright.yml`, `src/hscaffold/conf/templates/adapter/git/github/pipeline/project/scan.yml`, `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/project/image.yml`, `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/project/playwright.yml`, `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/project/scan.yml`, `src/hscaffold/model/core/config/.graphify/`, `src/hscaffold/model/core/config/README.md`, `src/hscaffold/model/core/config/git/config.py`, `src/hscaffold/model/core/config/git/exception/__init__.py`, `src/hscaffold/model/core/config/git/exception/git_config_exceptions.py`, `src/hscaffold/model/core/config/git/pipeline/__init__.py`, `src/hscaffold/model/core/config/git/pipeline/config.py`, `src/hscaffold/model/core/config/git/pipeline/document/__init__.py`, `src/hscaffold/model/core/config/git/pipeline/document/document.py`, `src/hscaffold/model/core/config/git/pipeline/document/exception/__init__.py`, `src/hscaffold/model/core/config/git/pipeline/document/exception/api_document_exceptions.py`, `src/hscaffold/model/core/config/git/pipeline/exception/__init__.py`, `src/hscaffold/model/core/config/git/pipeline/exception/pipeline_config_exceptions.py`, `src/hscaffold/model/core/config/git/pipeline/image/__init__.py`, `src/hscaffold/model/core/config/git/pipeline/image/exception/__init__.py`, `src/hscaffold/model/core/config/git/pipeline/image/exception/pipeline_image_exceptions.py`, `src/hscaffold/model/core/config/git/pipeline/image/image.py`, `src/hscaffold/module/setup/.graphify/`, `src/hscaffold/module/setup/README.md`, `src/hscaffold/module/setup/generation/pipeline/project/__init__.py`, `src/hscaffold/module/setup/generation/pipeline/project/project.py`, `src/hscaffold/module/setup/generation/pipeline/render.py`, `tests/extension/adapter/git/pipeline/project/check/test_manifest.py`, `tests/extension/adapter/git/pipeline/project/check/test_syntax.py`, `tests/extension/adapter/git/pipeline/project/image/test_scan.py`, `tests/extension/adapter/git/pipeline/project/image/test_tag.py`, `tests/extension/adapter/git/pipeline/project/test_bare.py`, `tests/extension/adapter/git/pipeline/project/test_openapi.py`, `tests/extension/adapter/git/pipeline/project/test_playwright.py`, `tests/model/core/config/git/pipeline/document/test_document.py`, `tests/model/core/config/git/pipeline/image/test_image.py`, `tests/model/core/config/git/pipeline/test_config.py`, `tests/model/core/config/git/test_config.py`
- **T5.11** (open): `src/hscaffold/command/.graphify/`, `src/hscaffold/command/README.md`, `src/hscaffold/command/ticket/ticket.py`, `src/hscaffold/conf/.graphify/`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/app.yaml`, `src/hscaffold/extension/pack/pack.py`, `src/hscaffold/model/extension/pack/merge/__init__.py`, `src/hscaffold/model/extension/pack/merge/enums.py`, `src/hscaffold/model/extension/pack/merge/file/__init__.py`, `src/hscaffold/model/extension/pack/merge/file/exception/__init__.py`, `src/hscaffold/model/extension/pack/merge/file/exception/mergeable_file_exceptions.py`, `src/hscaffold/model/extension/pack/merge/file/file.py`, `src/hscaffold/model/module/ticket/.graphify/`, `src/hscaffold/model/module/ticket/README.md`, `src/hscaffold/model/module/ticket/start/__init__.py`, `src/hscaffold/model/module/ticket/start/enums.py`, `src/hscaffold/model/module/ticket/start/verdict/__init__.py`, `src/hscaffold/model/module/ticket/start/verdict/exception/__init__.py`, `src/hscaffold/model/module/ticket/start/verdict/exception/start_verdict_exceptions.py`, `src/hscaffold/model/module/ticket/start/verdict/verdict.py`, `src/hscaffold/module/ticket/.graphify/`, `src/hscaffold/module/ticket/README.md`, `src/hscaffold/module/ticket/group/__init__.py`, `src/hscaffold/module/ticket/group/approval/__init__.py`, `src/hscaffold/module/ticket/group/approval/approval.py`, `src/hscaffold/module/ticket/group/checkout/__init__.py`, `src/hscaffold/module/ticket/group/checkout/checkout.py`, `src/hscaffold/module/ticket/group/exception/__init__.py`, `src/hscaffold/module/ticket/group/exception/ticket_group_errors.py`, `src/hscaffold/module/ticket/group/group.py`, `src/hscaffold/module/ticket/group/merge/__init__.py`, `src/hscaffold/module/ticket/group/merge/merge.py`, `src/hscaffold/module/ticket/group/planning/__init__.py`, `src/hscaffold/module/ticket/group/planning/planning.py`, `src/hscaffold/module/ticket/group/run/__init__.py`, `src/hscaffold/module/ticket/group/run/factory/__init__.py`, `src/hscaffold/module/ticket/group/run/factory/factory.py`, `src/hscaffold/module/ticket/group/run/run.py`, `src/hscaffold/module/ticket/opening/roadmap/roadmap.py`, `src/hscaffold/module/ticket/plan/document/document.py`, `src/hscaffold/module/ticket/start/__init__.py`, `src/hscaffold/module/ticket/start/rule/__init__.py`, `src/hscaffold/module/ticket/start/rule/done/__init__.py`, `src/hscaffold/module/ticket/start/rule/done/done.py`, `src/hscaffold/module/ticket/start/rule/mergeable/__init__.py`, `src/hscaffold/module/ticket/start/rule/mergeable/set.py`, `src/hscaffold/module/ticket/start/rule/record/__init__.py`, `src/hscaffold/module/ticket/start/rule/record/record.py`, `src/hscaffold/module/ticket/start/rule/rule.py`, `tests/command/ticket/helpers.py`, `tests/command/ticket/test_group.py`, `tests/contract/language/pack/contract.py`, `tests/contract/language/pack/test_mergeable.py`, `tests/model/extension/pack/merge/file/test_file.py`, `tests/model/extension/pack/merge/test_enums.py`, `tests/model/module/ticket/start/test_enums.py`, `tests/model/module/ticket/start/verdict/test_verdict.py`, `tests/module/ticket/group/approval/test_approval.py`, `tests/module/ticket/group/checkout/test_checkout.py`, `tests/module/ticket/group/helpers.py`, `tests/module/ticket/group/merge/test_merge.py`, `tests/module/ticket/group/planning/helpers.py`, `tests/module/ticket/group/planning/test_planning.py`, `tests/module/ticket/group/run/factory/test_factory.py`, `tests/module/ticket/group/run/helpers.py`, `tests/module/ticket/group/run/test_run.py`, `tests/module/ticket/group/test_group.py`, `tests/module/ticket/opening/roadmap/test_rows.py`, `tests/module/ticket/plan/document/test_approve.py`, `tests/module/ticket/start/rule/done/test_done.py`, `tests/module/ticket/start/rule/mergeable/test_set.py`, `tests/module/ticket/start/rule/record/test_record.py`, `tests/module/ticket/start/rule/rule/conftest.py`, `tests/module/ticket/start/rule/rule/helpers.py`, `tests/module/ticket/start/rule/rule/test_lock.py`, `tests/module/ticket/start/rule/rule/test_mergeable.py`, `tests/module/ticket/start/rule/rule/test_prerequisite.py`, `tests/module/ticket/start/rule/rule/test_state.py`
- **T5.26** (open): `src/hscaffold/extension/adapter/ai/open/__init__.py`, `src/hscaffold/extension/adapter/ai/open/agent/.graphify/`, `src/hscaffold/extension/adapter/ai/open/agent/.graphify/graph.svg`, `src/hscaffold/extension/adapter/ai/open/agent/README.md`, `src/hscaffold/extension/adapter/ai/open/agent/__init__.py`, `src/hscaffold/extension/adapter/ai/open/agent/agent.py`, `tests/extension/adapter/ai/open/agent/stand_in_tool.py`, `tests/extension/adapter/ai/open/agent/test_command.py`, `tests/extension/adapter/ai/open/agent/test_contract.py`, `tests/extension/adapter/ai/open/agent/test_provider.py`
- **T8.02** (open): `src/hscaffold/command/.graphify/`, `src/hscaffold/command/README.md`, `src/hscaffold/command/hscaffold.py`, `src/hscaffold/command/qa/__init__.py`, `src/hscaffold/command/qa/personas.py`, `src/hscaffold/command/qa/qa.py`, `src/hscaffold/model/module/qa/.graphify/`, `src/hscaffold/model/module/qa/README.md`, `src/hscaffold/model/module/qa/persona/inventory/__init__.py`, `src/hscaffold/model/module/qa/persona/inventory/exception/__init__.py`, `src/hscaffold/model/module/qa/persona/inventory/exception/persona_inventory_exceptions.py`, `src/hscaffold/model/module/qa/persona/inventory/inventory.py`, `src/hscaffold/module/qa/.graphify/`, `src/hscaffold/module/qa/README.md`, `src/hscaffold/module/qa/persona/__init__.py`, `src/hscaffold/module/qa/persona/agent/__init__.py`, `src/hscaffold/module/qa/persona/agent/agent.py`, `src/hscaffold/module/qa/persona/bundle/__init__.py`, `src/hscaffold/module/qa/persona/bundle/bundle.py`, `src/hscaffold/module/qa/persona/exception/__init__.py`, `src/hscaffold/module/qa/persona/exception/persona_errors.py`, `src/hscaffold/module/qa/persona/flow.py`, `src/hscaffold/module/qa/persona/roster/__init__.py`, `src/hscaffold/module/qa/persona/roster/roster.py`, `src/hscaffold/module/qa/persona/store/__init__.py`, `src/hscaffold/module/qa/persona/store/store.py`, `src/hscaffold/module/qa/persona/table/__init__.py`, `src/hscaffold/module/qa/persona/table/table.py`, `tests/command/qa/test_personas.py`, `tests/command/qa/test_qa.py`, `tests/model/module/qa/persona/inventory/test_inventory.py`, `tests/module/qa/persona/agent/test_agent.py`, `tests/module/qa/persona/bundle/test_bundle.py`, `tests/module/qa/persona/exception/test_persona_errors.py`, `tests/module/qa/persona/fake/adapter.py`, `tests/module/qa/persona/flow/conftest.py`, `tests/module/qa/persona/flow/helpers.py`, `tests/module/qa/persona/flow/test_flow.py`, `tests/module/qa/persona/flow/test_refusal.py`, `tests/module/qa/persona/flow/test_rerun.py`, `tests/module/qa/persona/roster/test_roster.py`, `tests/module/qa/persona/store/test_store.py`, `tests/module/qa/persona/table/test_table.py`
- **T8.03** (open): `src/hscaffold/conf/.graphify/`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/templates/qa/scenario-compiler.md`, `src/hscaffold/model/module/qa/.graphify/`, `src/hscaffold/model/module/qa/README.md`, `src/hscaffold/model/module/qa/release/delta/__init__.py`, `src/hscaffold/model/module/qa/release/delta/delta.py`, `src/hscaffold/model/module/qa/release/delta/exception/__init__.py`, `src/hscaffold/model/module/qa/release/delta/exception/release_delta_exceptions.py`, `src/hscaffold/model/module/qa/scenario/answer/__init__.py`, `src/hscaffold/model/module/qa/scenario/answer/answer.py`, `src/hscaffold/model/module/qa/scenario/answer/exception/__init__.py`, `src/hscaffold/model/module/qa/scenario/answer/exception/scenario_answer_exceptions.py`, `src/hscaffold/model/module/qa/scenario/answer/rule/__init__.py`, `src/hscaffold/model/module/qa/scenario/answer/rule/exception/__init__.py`, `src/hscaffold/model/module/qa/scenario/answer/rule/exception/scenario_rule_answer_exceptions.py`, `src/hscaffold/model/module/qa/scenario/answer/rule/rule.py`, `src/hscaffold/model/module/qa/scenario/compilation/__init__.py`, `src/hscaffold/model/module/qa/scenario/compilation/compilation.py`, `src/hscaffold/model/module/qa/scenario/compilation/exception/__init__.py`, `src/hscaffold/model/module/qa/scenario/compilation/exception/scenario_compilation_exceptions.py`, `src/hscaffold/model/module/qa/scenario/finding/__init__.py`, `src/hscaffold/model/module/qa/scenario/finding/exception/__init__.py`, `src/hscaffold/model/module/qa/scenario/finding/exception/scenario_finding_exceptions.py`, `src/hscaffold/model/module/qa/scenario/finding/finding.py`, `src/hscaffold/module/qa/.graphify/`, `src/hscaffold/module/qa/README.md`, `src/hscaffold/module/qa/scenario/__init__.py`, `src/hscaffold/module/qa/scenario/agent/__init__.py`, `src/hscaffold/module/qa/scenario/agent/agent.py`, `src/hscaffold/module/qa/scenario/check/__init__.py`, `src/hscaffold/module/qa/scenario/check/check.py`, `src/hscaffold/module/qa/scenario/delta/__init__.py`, `src/hscaffold/module/qa/scenario/delta/delta.py`, `src/hscaffold/module/qa/scenario/exception/__init__.py`, `src/hscaffold/module/qa/scenario/exception/scenario_errors.py`, `src/hscaffold/module/qa/scenario/persona/__init__.py`, `src/hscaffold/module/qa/scenario/persona/persona.py`, `src/hscaffold/module/qa/scenario/run/__init__.py`, `src/hscaffold/module/qa/scenario/run/factory/__init__.py`, `src/hscaffold/module/qa/scenario/run/factory/factory.py`, `src/hscaffold/module/qa/scenario/run/run.py`, `src/hscaffold/module/qa/scenario/source/__init__.py`, `src/hscaffold/module/qa/scenario/source/source.py`, `src/hscaffold/module/qa/scenario/store/__init__.py`, `src/hscaffold/module/qa/scenario/store/store.py`, `tests/model/module/qa/release/delta/test_delta.py`, `tests/model/module/qa/scenario/answer/rule/test_rule.py`, `tests/model/module/qa/scenario/answer/test_answer.py`, `tests/model/module/qa/scenario/compilation/test_compilation.py`, `tests/model/module/qa/scenario/finding/test_finding.py`, `tests/module/qa/scenario/agent/stand_in_adapter.py`, `tests/module/qa/scenario/agent/test_agent.py`, `tests/module/qa/scenario/check/test_check.py`, `tests/module/qa/scenario/delta/test_delta.py`, `tests/module/qa/scenario/exception/test_scenario_errors.py`, `tests/module/qa/scenario/persona/test_persona.py`, `tests/module/qa/scenario/run/factory/test_factory.py`, `tests/module/qa/scenario/run/run/conftest.py`, `tests/module/qa/scenario/run/run/helpers.py`, `tests/module/qa/scenario/run/run/test_answer.py`, `tests/module/qa/scenario/run/run/test_coverage.py`, `tests/module/qa/scenario/run/run/test_determinism.py`, `tests/module/qa/scenario/run/run/test_refusal.py`, `tests/module/qa/scenario/run/stand_in_agent.py`, `tests/module/qa/scenario/source/test_source.py`, `tests/module/qa/scenario/store/test_store.py`
- **T9.02** (open): `.github/workflows/.graphify/`, `.github/workflows/README.md`, `.github/workflows/package-pypi.yml`, `packaging/.graphify/`, `packaging/README.md`, `packaging/pypi/environment.py`, `packaging/pypi/index.py`, `packaging/pypi/metadata.py`, `packaging/pypi/sample.py`, `pyproject.toml`, `tests/packaging/pypi/index/stand_in_index.py`, `tests/packaging/pypi/index/test_index.py`, `tests/packaging/pypi/test_build.py`, `tests/packaging/pypi/test_environment.py`, `tests/packaging/pypi/test_metadata.py`, `tests/packaging/pypi/test_sample.py`, `tests/packaging/pypi/test_workflow.py`, `uv.lock`
- **T9.09** (open): `docs/technical/.graphify/`, `docs/technical/README.md`, `docs/technical/adapters/github-projects.md`, `docs/technical/adapters/github.md`, `docs/technical/adapters/gitlab-issues.md`, `docs/technical/adapters/gitlab.md`, `docs/technical/architecture.md`, `docs/technical/coding-rules.md`, `docs/technical/configuration.md`, `docs/technical/guides/adapter.md`, `docs/technical/guides/pack.md`, `docs/technical/index.md`, `docs/technical/interfaces/ai-tool.md`, `docs/technical/interfaces/git-host.md`, `docs/technical/interfaces/language-pack.md`, `docs/technical/interfaces/pm-tool.md`, `docs/technical/layout.md`, `mkdocs.yml`, `tests/contract/.graphify/`, `tests/contract/.graphify/graph.svg`, `tests/contract/README.md`, `tests/contract/guide/conftest.py`, `tests/contract/guide/script.py`, `tests/contract/guide/test_adapter.py`, `tests/contract/guide/test_pack.py`, `tests/contract/guide/test_script.py`, `tests/layout/.graphify/`, `tests/layout/.graphify/graph.svg`, `tests/layout/README.md`, `tests/layout/documentation/technical/page/page.py`, `tests/layout/documentation/technical/page/test_page.py`, `tests/layout/documentation/technical/signature/signature.py`, `tests/layout/documentation/technical/signature/test_signature.py`, `tests/layout/documentation/technical/test_architecture.py`, `tests/layout/documentation/technical/test_interface.py`, `tests/layout/documentation/technical/test_link.py`, `tests/layout/documentation/test_site.py`

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `docs/technical/.graphify/` | T9.09 |
| `docs/technical/README.md` | T9.09 |
| `docs/technical/adapters/github-projects.md` | T9.09 |
| `docs/technical/adapters/github.md` | T9.09 |
| `docs/technical/adapters/gitlab-issues.md` | T9.09 |
| `docs/technical/adapters/gitlab.md` | T9.09 |
| `docs/technical/architecture.md` | T9.09 |
| `docs/technical/coding-rules.md` | T9.09 |
| `docs/technical/configuration.md` | T9.09 |
| `docs/technical/guides/adapter.md` | T9.09 |
| `docs/technical/guides/pack.md` | T9.09 |
| `docs/technical/index.md` | T9.09 |
| `docs/technical/interfaces/ai-tool.md` | T9.09 |
| `docs/technical/interfaces/git-host.md` | T9.09 |
| `docs/technical/interfaces/language-pack.md` | T9.09 |
| `docs/technical/interfaces/pm-tool.md` | T9.09 |
| `docs/technical/layout.md` | T9.09 |
| `mkdocs.yml` | T9.09 |
| `pyproject.toml` | T9.02 |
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
| `uv.lock` | T9.02 |

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/extension/adapter/git/bitbucket/protection, src/hscaffold/extension/adapter/git/github/protection, src/hscaffold/extension/adapter/git/gitlab/protection, src/hscaffold/module/adoption/pipeline, tests/module/adoption/pipeline). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

- None: every such folder holds fewer than 4 Python files.

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T3.01

Commits on `origin/develop`: `b2584ae0d` T3.01: Rule index, rule pages and enforcement registry.

- No Python or TypeScript source module: nothing to pin.

### T4.01

Commits on `origin/develop`: `b60e88fcf` T4.01: Credentials in the OS keyring, overridden by environment variables.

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

### T4.06

Commits on `origin/develop`: `b82b1ff17` T4.06: Plain Git adapter.

- No Python or TypeScript source module: nothing to pin.

### T7.01

Commits on `origin/develop`: `51a22aed4` T7.01: Scan of an existing project.

- `hscaffold.command.adoption.adopt`: class `AdoptCommand(LifecycleCommand)`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `SCAN_ONLY_HELP: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
  - `def callback(self) -> Callable[..., None]`
  - `def adopt(self, ctx: typer.Context, scan_only: Annotated[bool, typer.Option('--scan-only', help=AdoptCommand.SCAN_ONLY_HELP)]=False) -> None`
- `hscaffold.command.hscaffold`: class `HscaffoldCommand`
  - `NAME: ClassVar[str]`
  - `HELP: ClassVar[str]`
  - `VERSION_HELP: ClassVar[str]`
  - `def __init__(self, version: Optional[PackageVersion]=None, probe: Optional[ModeProbe]=None, telemetry: Optional[Telemetry]=None, logger: Optional[Logger]=None) -> None`
  - `def application(self) -> typer.Typer`
  - `def main() -> None`
- `hscaffold.extension.adapter.git.bitbucket.bitbucket`: class `BitbucketAdapter(GitHostAdapter)`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `REMOTE_HOSTS: ClassVar[Tuple[str, ...]]`
  - `CI_PATHS: ClassVar[Tuple[str, ...]]`
  - `PIPELINE_PATH: ClassVar[str]`
  - `PIPELINE_TEMPLATE: ClassVar[str]`
  - `CAPABILITIES: ClassVar[FrozenSet[GitHostCapability]]`
  - `REASONS: ClassVar[Dict[str, str]]`
  - `INSTEAD: ClassVar[Dict[str, str]]`
  - `def __init__(self, config: GitConfig, caller: GitCaller=GitCaller.AGENT, api: Optional[BitbucketApi]=None, logger: Optional[Logger]=None) -> None`
  - `def check_access(self) -> Union[GitAccess, Degradation]`
  - `def current_account(self) -> Union[GitAccount, Degradation]`
  - `def find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]`
  - `def list_branches(self) -> Union[List[GitBranch], Degradation]`
  - `def find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]`
  - `def open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool=False) -> Union[PullRequest, Degradation]`
  - `def get_pull_request(self, number: int) -> Union[PullRequest, Degradation]`
  - `def list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]`
  - `def ensure_label(self, name: str, colour: str) -> Optional[Degradation]`
  - `def label_pull_request(self, number: int, label: str) -> Optional[Degradation]`
  - `def enable_automerge(self, number: int) -> Optional[Degradation]`
  - `def check_status(self, ref: str) -> Union[List[CheckRun], Degradation]`
  - `def read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]`
  - `def approvals(self, number: int) -> Union[List[Approval], Degradation]`
  - `def milestones(self) -> Union[List[str], Degradation]`
  - `def close_milestone(self, name: str) -> Optional[Degradation]`
  - `def create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]`
  - `def issue_form_files(self) -> Union[List[PipelineFile], Degradation]`
  - `def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]`
  - `def follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]`
- `hscaffold.extension.adapter.git.github.github`: class `GitHubAdapter(GitHostAdapter)`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `REMOTE_HOSTS: ClassVar[Tuple[str, ...]]`
  - `CI_PATHS: ClassVar[Tuple[str, ...]]`
  - `CAPABILITIES: ClassVar[FrozenSet[GitHostCapability]]`
  - `NEEDED_SCOPES: ClassVar[Tuple[str, ...]]`
  - `AUTOMERGE_LABEL: ClassVar[str]`
  - `PERSON_LABEL: ClassVar[str]`
  - `LABEL_COLOUR: ClassVar[str]`
  - `PERSON_LABEL_COLOUR: ClassVar[str]`
  - `CI_FOLDER: ClassVar[str]`
  - `PIPELINE_PATH: ClassVar[str]`
  - `PIPELINE_TEMPLATE: ClassVar[str]`
  - `ISSUE_FORMS: ClassVar[Tuple[str, ...]]`
  - `ISSUE_FOLDER: ClassVar[str]`
  - `MERGE_MUTATION: ClassVar[str]`
  - `def __init__(self, config: GitConfig, caller: GitCaller=GitCaller.AGENT, store: Optional[CredentialStore]=None, folder: Optional[Path]=None, logger: Optional[Logger]=None) -> None`
  - `def automerge_label(self) -> str`
  - `def check_access(self) -> Union[GitAccess, Degradation]`
  - `def current_account(self) -> Union[GitAccount, Degradation]`
  - `def find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]`
  - `def list_branches(self) -> Union[List[GitBranch], Degradation]`
  - `def find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]`
  - `def open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool=False) -> Union[PullRequest, Degradation]`
  - `def get_pull_request(self, number: int) -> Union[PullRequest, Degradation]`
  - `def list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]`
  - `def ensure_label(self, name: str, colour: str) -> Optional[Degradation]`
  - `def label_pull_request(self, number: int, label: str) -> Optional[Degradation]`
  - `def enable_automerge(self, number: int) -> Optional[Degradation]`
  - `def check_status(self, ref: str) -> Union[List[CheckRun], Degradation]`
  - `def read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]`
  - `def approvals(self, number: int) -> Union[List[Approval], Degradation]`
  - `def milestones(self) -> Union[List[str], Degradation]`
  - `def close_milestone(self, name: str) -> Optional[Degradation]`
  - `def create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]`
  - `def issue_form_files(self) -> Union[List[PipelineFile], Degradation]`
  - `def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]`
  - `def follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]`
- `hscaffold.extension.adapter.git.gitlab.gitlab`: class `GitLabAdapter(GitHostAdapter)`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `REMOTE_HOSTS: ClassVar[Tuple[str, ...]]`
  - `CI_PATHS: ClassVar[Tuple[str, ...]]`
  - `CAPABILITIES: ClassVar[FrozenSet[GitHostCapability]]`
  - `NEEDED_SCOPES: ClassVar[Tuple[str, ...]]`
  - `ISSUE_TEMPLATES: ClassVar[Tuple[str, ...]]`
  - `DEGRADED_OPERATIONS: ClassVar[Tuple[str, ...]]`
  - `ISSUE_FOLDER: ClassVar[str]`
  - `PIPELINE_PATH: ClassVar[str]`
  - `PIPELINE_TEMPLATE: ClassVar[str]`
  - `def __init__(self, config: GitConfig, caller: GitCaller=GitCaller.AGENT, logger: Optional[Logger]=None) -> None`
  - `def degradations(self) -> List[Degradation]`
  - `def check_access(self) -> Union[GitAccess, Degradation]`
  - `def current_account(self) -> Union[GitAccount, Degradation]`
  - `def find_account(self, handle: str) -> Optional[Union[GitAccount, Degradation]]`
  - `def list_branches(self) -> Union[List[GitBranch], Degradation]`
  - `def find_pull_request(self, branch: str) -> Optional[Union[PullRequest, Degradation]]`
  - `def open_pull_request(self, branch: str, base: str, title: str, body: str, draft: bool=False) -> Union[PullRequest, Degradation]`
  - `def get_pull_request(self, number: int) -> Union[PullRequest, Degradation]`
  - `def list_pull_requests(self, state: PullRequestState) -> Union[List[PullRequest], Degradation]`
  - `def ensure_label(self, name: str, colour: str) -> Optional[Degradation]`
  - `def label_pull_request(self, number: int, label: str) -> Optional[Degradation]`
  - `def enable_automerge(self, number: int) -> Optional[Degradation]`
  - `def check_status(self, ref: str) -> Union[List[CheckRun], Degradation]`
  - `def read_branch_protection(self, branch: str) -> Union[BranchProtection, Degradation]`
  - `def approvals(self, number: int) -> Union[List[Approval], Degradation]`
  - `def milestones(self) -> Union[List[str], Degradation]`
  - `def close_milestone(self, name: str) -> Optional[Degradation]`
  - `def create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]`
  - `def issue_form_files(self) -> Union[List[PipelineFile], Degradation]`
  - `def pipeline_files(self, config: HarnessConfig) -> Union[List[PipelineFile], Degradation]`
  - `def follow_run(self, run: WorkflowRun) -> Union[WorkflowRun, Degradation]`
- `hscaffold.extension.adapter.git.host`: class `GitHostAdapter(ABC)`
  - `INTERFACE_VERSION: ClassVar[str]`
  - `ID: ClassVar[str]`
  - `CAPABILITIES: ClassVar[FrozenSet[GitHostCapability]]`
  - `OPERATIONS: ClassVar[Tuple[str, ...]]`
  - `RESERVED_OPERATIONS: ClassVar[Tuple[str, ...]]`
  - `LONG_LIVED_OPERATIONS: ClassVar[Tuple[str, ...]]`
  - `CAPABILITY_OPERATIONS: ClassVar[Dict[GitHostCapability, Tuple[str, ...]]]`
  - `CONTRACT: ClassVar[RegistryContract]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `REMOTE_HOSTS: ClassVar[Tuple[str, ...]]`
  - `CI_PATHS: ClassVar[Tuple[str, ...]]`
  - `GIT_REMOTE: ClassVar[str]`
  - `GIT_EXECUTABLE: ClassVar[str]`
  - `GIT_TIMEOUT_S: ClassVar[int]`
  - `def __init__(self, config: GitConfig, caller: GitCaller=GitCaller.AGENT, logger: Optional[Logger]=None) -> None`
  - `def describe(self) -> GitHostDescription`
  - `def claims_remote(self, host: str) -> bool`
  - `def ci_files(self, root: Path) -> List[Path]`
  - `def reserved_operations(self) -> List[str]`
  - `def agent_operations(self) -> List[str]`
  - `def long_lived_branches(self) -> List[str]`
  - `def check_caller(self, operation: str) -> None`
  - `def check_branch(self, operation: str, branch: str) -> None`
  - `def degrade(self, operation: str, reason: str, instead: str, off: bool=False) -> Degradation`
  - `def push_branch(self, branch: str) -> Union[GitBranch, Degradation]`
  - `def delete_branch(self, name: str) -> Optional[Degradation]`
  - `def merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]`
  - `def set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]`
  - `def start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]`
  - `def create_release(self, tag: str, notes: str) -> Optional[Degradation]`
  - `def check_access(self) -> Union[GitAccess, Degradation]`
- … 242 more line(s) left out: read the files above.
