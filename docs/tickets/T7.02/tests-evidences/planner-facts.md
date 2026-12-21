# 🧭 Planner facts: T7.02

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `514b52845` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T3.10** (open): `.github/workflows/ci.yml`, `pyproject.toml`, `src/hscaffold/command/.graphify/`, `src/hscaffold/command/README.md`, `src/hscaffold/command/spec/mockups.py`, `src/hscaffold/command/spec/spec.py`, `src/hscaffold/conf/.graphify/`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/app.yaml`, `src/hscaffold/conf/templates/spec/mockup/brief.md`, `src/hscaffold/conf/templates/spec/mockup/skeleton.html`, `src/hscaffold/model/module/spec/.graphify/`, `src/hscaffold/model/module/spec/README.md`, `src/hscaffold/model/module/spec/mockup/__init__.py`, `src/hscaffold/model/module/spec/mockup/enums.py`, `src/hscaffold/model/module/spec/mockup/exception/__init__.py`, `src/hscaffold/model/module/spec/mockup/exception/mockup_exceptions.py`, `src/hscaffold/model/module/spec/mockup/mockup.py`, `src/hscaffold/model/module/spec/mockup/privacy/__init__.py`, `src/hscaffold/model/module/spec/mockup/privacy/enums.py`, `src/hscaffold/model/module/spec/mockup/privacy/exception/__init__.py`, `src/hscaffold/model/module/spec/mockup/privacy/exception/mockup_privacy_exceptions.py`, `src/hscaffold/model/module/spec/mockup/privacy/finding/__init__.py`, `src/hscaffold/model/module/spec/mockup/privacy/finding/exception/__init__.py`, `src/hscaffold/model/module/spec/mockup/privacy/finding/exception/privacy_finding_exceptions.py`, `src/hscaffold/model/module/spec/mockup/privacy/finding/finding.py`, `src/hscaffold/model/module/spec/mockup/privacy/privacy.py`, `src/hscaffold/model/module/spec/mockup/render/__init__.py`, `src/hscaffold/model/module/spec/mockup/render/exception/__init__.py`, `src/hscaffold/model/module/spec/mockup/render/exception/mockup_render_exceptions.py`, `src/hscaffold/model/module/spec/mockup/render/render.py`, `src/hscaffold/model/module/spec/mockup/result/__init__.py`, `src/hscaffold/model/module/spec/mockup/result/exception/__init__.py`, `src/hscaffold/model/module/spec/mockup/result/exception/mockup_result_exceptions.py`, `src/hscaffold/model/module/spec/mockup/result/result.py`, `src/hscaffold/model/module/spec/mockup/state/__init__.py`, `src/hscaffold/model/module/spec/mockup/state/exception/__init__.py`, `src/hscaffold/model/module/spec/mockup/state/exception/screen_state_exceptions.py`, `src/hscaffold/model/module/spec/mockup/state/state.py`, `src/hscaffold/module/spec/.graphify/`, `src/hscaffold/module/spec/README.md`, `src/hscaffold/module/spec/mockup/__init__.py`, `src/hscaffold/module/spec/mockup/browser/__init__.py`, `src/hscaffold/module/spec/mockup/browser/browser.py`, `src/hscaffold/module/spec/mockup/browser/factory/__init__.py`, `src/hscaffold/module/spec/mockup/browser/factory/factory.py`, `src/hscaffold/module/spec/mockup/exception/__init__.py`, `src/hscaffold/module/spec/mockup/exception/mockup_errors.py`, `src/hscaffold/module/spec/mockup/exception/spec_mockup_errors.py`, `src/hscaffold/module/spec/mockup/file/__init__.py`, `src/hscaffold/module/spec/mockup/file/file.py`, `src/hscaffold/module/spec/mockup/generation/__init__.py`, `src/hscaffold/module/spec/mockup/generation/generation.py`, `src/hscaffold/module/spec/mockup/mockup.py`, `src/hscaffold/module/spec/mockup/privacy/__init__.py`, `src/hscaffold/module/spec/mockup/privacy/privacy.py`, `src/hscaffold/module/spec/mockup/report/__init__.py`, `src/hscaffold/module/spec/mockup/report/report.py`, `src/hscaffold/module/spec/mockup/skeleton/__init__.py`, `src/hscaffold/module/spec/mockup/skeleton/skeleton.py`, `src/hscaffold/module/spec/mockup/source/__init__.py`, `src/hscaffold/module/spec/mockup/source/source.py`, `src/hscaffold/module/spec/mockup/state/__init__.py`, `src/hscaffold/module/spec/mockup/state/state.py`, `tests/command/spec/mockup/test_command.py`, `tests/command/spec/test_spec.py`, `tests/model/module/spec/mockup/privacy/finding/test_finding.py`, `tests/model/module/spec/mockup/privacy/test_enums.py`, `tests/model/module/spec/mockup/privacy/test_privacy.py`, `tests/model/module/spec/mockup/render/test_render.py`, `tests/model/module/spec/mockup/result/test_result.py`, `tests/model/module/spec/mockup/state/test_state.py`, `tests/model/module/spec/mockup/test_enums.py`, `tests/model/module/spec/mockup/test_mockup.py`, `tests/module/spec/mockup/browser/conftest.py`, `tests/module/spec/mockup/browser/factory/test_factory.py`, `tests/module/spec/mockup/browser/test_browser.py`, `tests/module/spec/mockup/conftest.py`, `tests/module/spec/mockup/exception/test_mockup_errors.py`, `tests/module/spec/mockup/file/test_file.py`, `tests/module/spec/mockup/generation/stand_in_agent.py`, `tests/module/spec/mockup/generation/stand_in_tool.py`, `tests/module/spec/mockup/generation/test_generation.py`, `tests/module/spec/mockup/helpers.py`, `tests/module/spec/mockup/privacy/test_privacy.py`, `tests/module/spec/mockup/report/test_report.py`, `tests/module/spec/mockup/skeleton/test_skeleton.py`, `tests/module/spec/mockup/source/test_source.py`, `tests/module/spec/mockup/state/test_state.py`, `tests/module/spec/mockup/test_mockup.py`, `uv.lock`
- **T3.33** (open): `src/hscaffold/conf/.graphify/`, `src/hscaffold/conf/.graphify/graph.svg`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/app.yaml`, `src/hscaffold/model/module/spec/.graphify/`, `src/hscaffold/model/module/spec/.graphify/graph.svg`, `src/hscaffold/model/module/spec/README.md`, `src/hscaffold/model/module/spec/wording/.graphify/`, `src/hscaffold/model/module/spec/wording/.graphify/graph.svg`, `src/hscaffold/model/module/spec/wording/README.md`, `src/hscaffold/model/module/spec/wording/__init__.py`, `src/hscaffold/model/module/spec/wording/catalog/__init__.py`, `src/hscaffold/model/module/spec/wording/catalog/catalog.py`, `src/hscaffold/model/module/spec/wording/catalog/exception/__init__.py`, `src/hscaffold/model/module/spec/wording/catalog/exception/wording_catalog_exceptions.py`, `src/hscaffold/module/spec/.graphify/`, `src/hscaffold/module/spec/.graphify/graph.svg`, `src/hscaffold/module/spec/README.md`, `src/hscaffold/module/spec/wording/.graphify/`, `src/hscaffold/module/spec/wording/.graphify/graph.svg`, `src/hscaffold/module/spec/wording/README.md`, `src/hscaffold/module/spec/wording/__init__.py`, `src/hscaffold/module/spec/wording/catalog/__init__.py`, `src/hscaffold/module/spec/wording/catalog/catalog.py`, `src/hscaffold/module/spec/wording/exception/__init__.py`, `src/hscaffold/module/spec/wording/exception/wording_errors.py`, `src/hscaffold/module/spec/wording/measure/__init__.py`, `src/hscaffold/module/spec/wording/measure/measure.py`, `src/hscaffold/module/spec/wording/selection/__init__.py`, `src/hscaffold/module/spec/wording/selection/selection.py`, `src/hscaffold/module/spec/wording/statement/__init__.py`, `src/hscaffold/module/spec/wording/statement/statement.py`, `src/hscaffold/module/spec/wording/wording.py`, `tests/model/module/spec/wording/catalog/test_catalog.py`, `tests/module/spec/wording/catalog/test_catalog.py`, `tests/module/spec/wording/exception/test_wording_errors.py`, `tests/module/spec/wording/measure/test_measure.py`, `tests/module/spec/wording/selection/test_selection.py`, `tests/module/spec/wording/statement/test_statement.py`, `tests/module/spec/wording/test_behaviour.py`, `tests/module/spec/wording/test_wording.py`
- **T3.34** (open): `src/hscaffold/model/module/spec/.graphify/`, `src/hscaffold/model/module/spec/README.md`, `src/hscaffold/model/module/spec/glossary/__init__.py`, `src/hscaffold/model/module/spec/glossary/term/__init__.py`, `src/hscaffold/model/module/spec/glossary/term/exception/__init__.py`, `src/hscaffold/model/module/spec/glossary/term/exception/glossary_term_exceptions.py`, `src/hscaffold/model/module/spec/glossary/term/term.py`, `src/hscaffold/module/spec/.graphify/`, `src/hscaffold/module/spec/README.md`, `src/hscaffold/module/spec/check/semantic/semantic.py`, `src/hscaffold/module/spec/clarification/clarification.py`, `src/hscaffold/module/spec/glossary/__init__.py`, `src/hscaffold/module/spec/glossary/check/__init__.py`, `src/hscaffold/module/spec/glossary/check/check.py`, `src/hscaffold/module/spec/glossary/drift/__init__.py`, `src/hscaffold/module/spec/glossary/drift/drift.py`, `src/hscaffold/module/spec/glossary/exception/__init__.py`, `src/hscaffold/module/spec/glossary/exception/glossary_errors.py`, `src/hscaffold/module/spec/glossary/page/__init__.py`, `src/hscaffold/module/spec/glossary/page/page.py`, `src/hscaffold/module/spec/glossary/variant/__init__.py`, `src/hscaffold/module/spec/glossary/variant/variant.py`, `tests/model/module/spec/glossary/term/test_term.py`, `tests/module/spec/check/semantic/test_semantic.py`, `tests/module/spec/clarification/clarification/test_raise.py`, `tests/module/spec/glossary/check/test_check.py`, `tests/module/spec/glossary/drift/test_drift.py`, `tests/module/spec/glossary/exception/test_glossary_errors.py`, `tests/module/spec/glossary/page/test_page.py`, `tests/module/spec/glossary/test_flow.py`, `tests/module/spec/glossary/test_speed.py`, `tests/module/spec/glossary/variant/test_variant.py`
- **T4.17** (open): `src/hscaffold/conf/.graphify/`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/job.yml`, `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/project/document.yml`, `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/project/image.yml`, `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/project/playwright.yml`, `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/project/scan.yml`, `src/hscaffold/conf/templates/adapter/git/github/pipeline/project/document.yml`, `src/hscaffold/conf/templates/adapter/git/github/pipeline/project/image.yml`, `src/hscaffold/conf/templates/adapter/git/github/pipeline/project/playwright.yml`, `src/hscaffold/conf/templates/adapter/git/github/pipeline/project/scan.yml`, `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/project/document.yml`, `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/project/image.yml`, `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/project/playwright.yml`, `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/project/scan.yml`, `src/hscaffold/model/core/config/.graphify/`, `src/hscaffold/model/core/config/README.md`, `src/hscaffold/model/core/config/git/config.py`, `src/hscaffold/model/core/config/git/exception/__init__.py`, `src/hscaffold/model/core/config/git/exception/git_config_exceptions.py`, `src/hscaffold/model/core/config/git/pipeline/__init__.py`, `src/hscaffold/model/core/config/git/pipeline/config.py`, `src/hscaffold/model/core/config/git/pipeline/document/__init__.py`, `src/hscaffold/model/core/config/git/pipeline/document/document.py`, `src/hscaffold/model/core/config/git/pipeline/document/exception/__init__.py`, `src/hscaffold/model/core/config/git/pipeline/document/exception/api_document_exceptions.py`, `src/hscaffold/model/core/config/git/pipeline/exception/__init__.py`, `src/hscaffold/model/core/config/git/pipeline/exception/pipeline_config_exceptions.py`, `src/hscaffold/model/core/config/git/pipeline/image/__init__.py`, `src/hscaffold/model/core/config/git/pipeline/image/exception/__init__.py`, `src/hscaffold/model/core/config/git/pipeline/image/exception/pipeline_image_exceptions.py`, `src/hscaffold/model/core/config/git/pipeline/image/image.py`, `src/hscaffold/module/setup/.graphify/`, `src/hscaffold/module/setup/README.md`, `src/hscaffold/module/setup/generation/pipeline/project/__init__.py`, `src/hscaffold/module/setup/generation/pipeline/project/project.py`, `src/hscaffold/module/setup/generation/pipeline/render.py`, `tests/extension/adapter/git/pipeline/project/check/test_manifest.py`, `tests/extension/adapter/git/pipeline/project/check/test_syntax.py`, `tests/extension/adapter/git/pipeline/project/image/test_scan.py`, `tests/extension/adapter/git/pipeline/project/image/test_tag.py`, `tests/extension/adapter/git/pipeline/project/test_bare.py`, `tests/extension/adapter/git/pipeline/project/test_openapi.py`, `tests/extension/adapter/git/pipeline/project/test_playwright.py`, `tests/model/core/config/git/pipeline/document/test_document.py`, `tests/model/core/config/git/pipeline/image/test_image.py`, `tests/model/core/config/git/pipeline/test_config.py`, `tests/model/core/config/git/test_config.py`
- **T5.11** (open): `src/hscaffold/command/.graphify/`, `src/hscaffold/command/README.md`, `src/hscaffold/command/ticket/ticket.py`, `src/hscaffold/conf/.graphify/`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/app.yaml`, `src/hscaffold/extension/pack/pack.py`, `src/hscaffold/model/extension/pack/merge/__init__.py`, `src/hscaffold/model/extension/pack/merge/enums.py`, `src/hscaffold/model/extension/pack/merge/file/__init__.py`, `src/hscaffold/model/extension/pack/merge/file/exception/__init__.py`, `src/hscaffold/model/extension/pack/merge/file/exception/mergeable_file_exceptions.py`, `src/hscaffold/model/extension/pack/merge/file/file.py`, `src/hscaffold/model/module/ticket/.graphify/`, `src/hscaffold/model/module/ticket/README.md`, `src/hscaffold/model/module/ticket/start/__init__.py`, `src/hscaffold/model/module/ticket/start/enums.py`, `src/hscaffold/model/module/ticket/start/verdict/__init__.py`, `src/hscaffold/model/module/ticket/start/verdict/exception/__init__.py`, `src/hscaffold/model/module/ticket/start/verdict/exception/start_verdict_exceptions.py`, `src/hscaffold/model/module/ticket/start/verdict/verdict.py`, `src/hscaffold/module/ticket/.graphify/`, `src/hscaffold/module/ticket/README.md`, `src/hscaffold/module/ticket/group/__init__.py`, `src/hscaffold/module/ticket/group/approval/__init__.py`, `src/hscaffold/module/ticket/group/approval/approval.py`, `src/hscaffold/module/ticket/group/checkout/__init__.py`, `src/hscaffold/module/ticket/group/checkout/checkout.py`, `src/hscaffold/module/ticket/group/exception/__init__.py`, `src/hscaffold/module/ticket/group/exception/ticket_group_errors.py`, `src/hscaffold/module/ticket/group/group.py`, `src/hscaffold/module/ticket/group/merge/__init__.py`, `src/hscaffold/module/ticket/group/merge/merge.py`, `src/hscaffold/module/ticket/group/planning/__init__.py`, `src/hscaffold/module/ticket/group/planning/planning.py`, `src/hscaffold/module/ticket/group/run/__init__.py`, `src/hscaffold/module/ticket/group/run/factory/__init__.py`, `src/hscaffold/module/ticket/group/run/factory/factory.py`, `src/hscaffold/module/ticket/group/run/run.py`, `src/hscaffold/module/ticket/opening/roadmap/roadmap.py`, `src/hscaffold/module/ticket/plan/document/document.py`, `src/hscaffold/module/ticket/start/__init__.py`, `src/hscaffold/module/ticket/start/rule/__init__.py`, `src/hscaffold/module/ticket/start/rule/done/__init__.py`, `src/hscaffold/module/ticket/start/rule/done/done.py`, `src/hscaffold/module/ticket/start/rule/mergeable/__init__.py`, `src/hscaffold/module/ticket/start/rule/mergeable/set.py`, `src/hscaffold/module/ticket/start/rule/record/__init__.py`, `src/hscaffold/module/ticket/start/rule/record/record.py`, `src/hscaffold/module/ticket/start/rule/rule.py`, `tests/command/ticket/helpers.py`, `tests/command/ticket/test_group.py`, `tests/contract/language/pack/contract.py`, `tests/contract/language/pack/test_mergeable.py`, `tests/model/extension/pack/merge/file/test_file.py`, `tests/model/extension/pack/merge/test_enums.py`, `tests/model/module/ticket/start/test_enums.py`, `tests/model/module/ticket/start/verdict/test_verdict.py`, `tests/module/ticket/group/approval/test_approval.py`, `tests/module/ticket/group/checkout/test_checkout.py`, `tests/module/ticket/group/helpers.py`, `tests/module/ticket/group/merge/test_merge.py`, `tests/module/ticket/group/planning/helpers.py`, `tests/module/ticket/group/planning/test_planning.py`, `tests/module/ticket/group/run/factory/test_factory.py`, `tests/module/ticket/group/run/helpers.py`, `tests/module/ticket/group/run/test_run.py`, `tests/module/ticket/group/test_group.py`, `tests/module/ticket/opening/roadmap/test_rows.py`, `tests/module/ticket/plan/document/test_approve.py`, `tests/module/ticket/start/rule/done/test_done.py`, `tests/module/ticket/start/rule/mergeable/test_set.py`, `tests/module/ticket/start/rule/record/test_record.py`, `tests/module/ticket/start/rule/rule/conftest.py`, `tests/module/ticket/start/rule/rule/helpers.py`, `tests/module/ticket/start/rule/rule/test_lock.py`, `tests/module/ticket/start/rule/rule/test_mergeable.py`, `tests/module/ticket/start/rule/rule/test_prerequisite.py`, `tests/module/ticket/start/rule/rule/test_state.py`
- **T5.26** (open): `src/hscaffold/extension/adapter/ai/open/__init__.py`, `src/hscaffold/extension/adapter/ai/open/agent/.graphify/`, `src/hscaffold/extension/adapter/ai/open/agent/.graphify/graph.svg`, `src/hscaffold/extension/adapter/ai/open/agent/README.md`, `src/hscaffold/extension/adapter/ai/open/agent/__init__.py`, `src/hscaffold/extension/adapter/ai/open/agent/agent.py`, `tests/extension/adapter/ai/open/agent/stand_in_tool.py`, `tests/extension/adapter/ai/open/agent/test_command.py`, `tests/extension/adapter/ai/open/agent/test_contract.py`, `tests/extension/adapter/ai/open/agent/test_provider.py`
- **T7.03** (open): `src/hscaffold/extension/pack/python/.graphify/`, `src/hscaffold/extension/pack/python/README.md`, `src/hscaffold/extension/pack/python/linter/__init__.py`, `src/hscaffold/extension/pack/python/linter/editorconfig/__init__.py`, `src/hscaffold/extension/pack/python/linter/editorconfig/editorconfig.py`, `src/hscaffold/extension/pack/python/linter/linter.py`, `src/hscaffold/extension/pack/python/linter/mypy/__init__.py`, `src/hscaffold/extension/pack/python/linter/mypy/mypy.py`, `src/hscaffold/extension/pack/python/linter/reader.py`, `src/hscaffold/extension/pack/python/linter/ruff/__init__.py`, `src/hscaffold/extension/pack/python/linter/ruff/ruff.py`, `src/hscaffold/extension/pack/python/linter/source/__init__.py`, `src/hscaffold/extension/pack/python/linter/source/source.py`, `src/hscaffold/extension/pack/python/python.py`, `src/hscaffold/extension/pack/typescript/.graphify/`, `src/hscaffold/extension/pack/typescript/README.md`, `src/hscaffold/extension/pack/typescript/linter/__init__.py`, `src/hscaffold/extension/pack/typescript/linter/linter.py`, `src/hscaffold/extension/pack/typescript/settings/eslint.py`, `src/hscaffold/extension/pack/typescript/settings/prettier.py`, `src/hscaffold/extension/pack/typescript/settings/reader.py`, `src/hscaffold/extension/pack/typescript/settings/tsconfig.py`, `src/hscaffold/extension/pack/typescript/typescript.py`, `src/hscaffold/model/extension/pack/exception/__init__.py`, `src/hscaffold/model/extension/pack/exception/language_pack_errors.py`, `src/hscaffold/model/extension/pack/settings/exception/__init__.py`, `src/hscaffold/model/extension/pack/settings/exception/pack_setting_exceptions.py`, `src/hscaffold/model/extension/pack/settings/setting.py`, `src/hscaffold/model/module/adoption/.graphify/`, `src/hscaffold/model/module/adoption/README.md`, `src/hscaffold/model/module/adoption/linter/__init__.py`, `src/hscaffold/model/module/adoption/linter/file/__init__.py`, `src/hscaffold/model/module/adoption/linter/file/enums.py`, `src/hscaffold/model/module/adoption/linter/file/exception/__init__.py`, `src/hscaffold/model/module/adoption/linter/file/exception/unread_file_exceptions.py`, `src/hscaffold/model/module/adoption/linter/file/file.py`, `src/hscaffold/model/module/adoption/linter/outcome/__init__.py`, `src/hscaffold/model/module/adoption/linter/outcome/exception/__init__.py`, `src/hscaffold/model/module/adoption/linter/outcome/exception/linter_outcome_exceptions.py`, `src/hscaffold/model/module/adoption/linter/outcome/outcome.py`, `src/hscaffold/module/adoption/.graphify/`, `src/hscaffold/module/adoption/README.md`, `src/hscaffold/module/adoption/linter/__init__.py`, `src/hscaffold/module/adoption/linter/extraction/__init__.py`, `src/hscaffold/module/adoption/linter/extraction/extraction.py`, `src/hscaffold/module/adoption/linter/merge/__init__.py`, `src/hscaffold/module/adoption/linter/merge/merge.py`, `src/hscaffold/module/adoption/linter/rule/__init__.py`, `src/hscaffold/module/adoption/linter/rule/rule.py`, `src/hscaffold/module/adoption/linter/step/__init__.py`, `src/hscaffold/module/adoption/linter/step/step.py`, `src/hscaffold/module/adoption/linter/view/__init__.py`, `src/hscaffold/module/adoption/linter/view/view.py`, `tests/extension/pack/python/linter/editorconfig/test_editorconfig.py`, `tests/extension/pack/python/linter/mypy/test_mypy.py`, `tests/extension/pack/python/linter/ruff/test_ruff.py`, `tests/extension/pack/python/linter/source/test_source.py`, `tests/extension/pack/python/linter/test_linter.py`, `tests/extension/pack/python/test_other_operations.py`, `tests/extension/pack/typescript/linter/test_linter.py`, `tests/extension/pack/typescript/settings/test_eslint.py`, `tests/extension/pack/typescript/settings/test_prettier.py`, `tests/extension/pack/typescript/settings/test_tsconfig.py`, `tests/extension/pack/typescript/typescript/test_description.py`, `tests/extension/pack/typescript/typescript/test_operations.py`, `tests/model/extension/pack/exception/test_language_pack_errors.py`, `tests/model/extension/pack/settings/test_setting.py`, `tests/model/module/adoption/linter/file/test_enums.py`, `tests/model/module/adoption/linter/file/test_file.py`, `tests/model/module/adoption/linter/outcome/test_outcome.py`, `tests/module/adoption/linter/extraction/stand_in_pack.py`, `tests/module/adoption/linter/extraction/test_extraction.py`, `tests/module/adoption/linter/extraction/test_secret.py`, `tests/module/adoption/linter/merge/test_merge.py`, `tests/module/adoption/linter/rule/test_rule.py`, `tests/module/adoption/linter/step/test_acceptance.py`, `tests/module/adoption/linter/step/test_step.py`, `tests/module/adoption/linter/view/test_view.py`
- **T7.04** (open): `src/hscaffold/extension/adapter/git/bitbucket/.graphify/`, `src/hscaffold/extension/adapter/git/bitbucket/README.md`, `src/hscaffold/extension/adapter/git/bitbucket/protection/__init__.py`, `src/hscaffold/extension/adapter/git/bitbucket/protection/protection.py`, `src/hscaffold/extension/adapter/git/github/.graphify/`, `src/hscaffold/extension/adapter/git/github/README.md`, `src/hscaffold/extension/adapter/git/github/protection/__init__.py`, `src/hscaffold/extension/adapter/git/github/protection/protection.py`, `src/hscaffold/extension/adapter/git/gitlab/.graphify/`, `src/hscaffold/extension/adapter/git/gitlab/README.md`, `src/hscaffold/extension/adapter/git/gitlab/protection/__init__.py`, `src/hscaffold/extension/adapter/git/gitlab/protection/protection.py`, `src/hscaffold/extension/adapter/git/protection.py`, `src/hscaffold/model/extension/adapter/git/exception/__init__.py`, `src/hscaffold/model/extension/adapter/git/exception/pipeline_read_errors.py`, `src/hscaffold/model/extension/adapter/git/pipeline/job/__init__.py`, `src/hscaffold/model/extension/adapter/git/pipeline/job/exception/__init__.py`, `src/hscaffold/model/extension/adapter/git/pipeline/job/exception/pipeline_job_exceptions.py`, `src/hscaffold/model/extension/adapter/git/pipeline/job/job.py`, `src/hscaffold/model/module/adoption/.graphify/`, `src/hscaffold/model/module/adoption/README.md`, `src/hscaffold/model/module/adoption/state/exception/__init__.py`, `src/hscaffold/model/module/adoption/state/exception/adopt_state_exceptions.py`, `src/hscaffold/model/module/adoption/state/state.py`, `src/hscaffold/module/adoption/.graphify/`, `src/hscaffold/module/adoption/README.md`, `src/hscaffold/module/adoption/pipeline/__init__.py`, `src/hscaffold/module/adoption/pipeline/check/__init__.py`, `src/hscaffold/module/adoption/pipeline/check/check.py`, `src/hscaffold/module/adoption/pipeline/ci/__init__.py`, `src/hscaffold/module/adoption/pipeline/ci/ci.py`, `src/hscaffold/module/adoption/pipeline/hook/__init__.py`, `src/hscaffold/module/adoption/pipeline/hook/hook.py`, `src/hscaffold/module/adoption/pipeline/join/__init__.py`, `src/hscaffold/module/adoption/pipeline/join/join.py`, `src/hscaffold/module/adoption/pipeline/number/__init__.py`, `src/hscaffold/module/adoption/pipeline/number/number.py`, `src/hscaffold/module/adoption/pipeline/owner/__init__.py`, `src/hscaffold/module/adoption/pipeline/owner/owner.py`, `src/hscaffold/module/adoption/pipeline/protection/__init__.py`, `src/hscaffold/module/adoption/pipeline/protection/protection.py`, `src/hscaffold/module/adoption/pipeline/step/__init__.py`, `src/hscaffold/module/adoption/pipeline/step/step.py`, `tests/extension/adapter/git/bitbucket/protection/test_protection.py`, `tests/extension/adapter/git/github/protection/test_protection.py`, `tests/extension/adapter/git/gitlab/protection/test_protection.py`, `tests/extension/adapter/git/protection/stand_in_adapter.py`, `tests/extension/adapter/git/protection/stand_in_reader.py`, `tests/extension/adapter/git/protection/test_protection.py`, `tests/model/extension/adapter/git/exception/test_pipeline_read_errors.py`, `tests/model/extension/adapter/git/pipeline/job/test_job.py`, `tests/model/module/adoption/state/test_state.py`, `tests/module/adoption/pipeline/check/test_check.py`, `tests/module/adoption/pipeline/ci/stand_in_reader.py`, `tests/module/adoption/pipeline/ci/test_ci.py`, `tests/module/adoption/pipeline/hook/test_hook.py`, `tests/module/adoption/pipeline/join/test_join.py`, `tests/module/adoption/pipeline/number/test_number.py`, `tests/module/adoption/pipeline/owner/test_owner.py`, `tests/module/adoption/pipeline/protection/stand_in_adapter.py`, `tests/module/adoption/pipeline/protection/test_protection.py`, `tests/module/adoption/pipeline/step/helpers.py`, `tests/module/adoption/pipeline/step/test_step.py`
- **T7.06** (open): `src/hscaffold/model/module/adoption/.graphify/`, `src/hscaffold/model/module/adoption/README.md`, `src/hscaffold/model/module/adoption/review/__init__.py`, `src/hscaffold/model/module/adoption/review/decision/__init__.py`, `src/hscaffold/model/module/adoption/review/decision/decision.py`, `src/hscaffold/model/module/adoption/review/decision/enums.py`, `src/hscaffold/model/module/adoption/review/decision/exception/__init__.py`, `src/hscaffold/model/module/adoption/review/decision/exception/review_decision_exceptions.py`, `src/hscaffold/model/module/adoption/review/enums.py`, `src/hscaffold/model/module/adoption/review/outcome/__init__.py`, `src/hscaffold/model/module/adoption/review/outcome/exception/__init__.py`, `src/hscaffold/model/module/adoption/review/outcome/exception/review_outcome_exceptions.py`, `src/hscaffold/model/module/adoption/review/outcome/outcome.py`, `src/hscaffold/module/adoption/.graphify/`, `src/hscaffold/module/adoption/README.md`, `src/hscaffold/module/adoption/merge/__init__.py`, `src/hscaffold/module/adoption/merge/step/__init__.py`, `src/hscaffold/module/adoption/merge/step/step.py`, `src/hscaffold/module/adoption/review/__init__.py`, `src/hscaffold/module/adoption/review/exception/__init__.py`, `src/hscaffold/module/adoption/review/exception/review_errors.py`, `src/hscaffold/module/adoption/review/file/__init__.py`, `src/hscaffold/module/adoption/review/file/file.py`, `src/hscaffold/module/adoption/review/interaction/__init__.py`, `src/hscaffold/module/adoption/review/interaction/interaction.py`, `src/hscaffold/module/adoption/review/interaction/statement.py`, `src/hscaffold/module/adoption/review/ledger/__init__.py`, `src/hscaffold/module/adoption/review/ledger/ledger.py`, `src/hscaffold/module/adoption/review/merge/__init__.py`, `src/hscaffold/module/adoption/review/merge/merge.py`, `src/hscaffold/module/adoption/review/review.py`, `src/hscaffold/module/adoption/review/step/__init__.py`, `src/hscaffold/module/adoption/review/step/step.py`, `src/hscaffold/module/adoption/review/view/__init__.py`, `src/hscaffold/module/adoption/review/view/view.py`, `tests/model/module/adoption/review/decision/test_decision.py`, `tests/model/module/adoption/review/decision/test_enums.py`, `tests/model/module/adoption/review/outcome/test_outcome.py`, `tests/model/module/adoption/review/test_enums.py`, `tests/module/adoption/merge/step/test_step.py`, `tests/module/adoption/review/exception/test_review_errors.py`, `tests/module/adoption/review/file/test_file.py`, `tests/module/adoption/review/interaction/test_interaction.py`, `tests/module/adoption/review/interaction/test_statement.py`, `tests/module/adoption/review/ledger/test_ledger.py`, `tests/module/adoption/review/merge/test_merge.py`, `tests/module/adoption/review/review/helpers.py`, `tests/module/adoption/review/review/test_interactive.py`, `tests/module/adoption/review/review/test_resume.py`, `tests/module/adoption/review/review/test_unattended.py`, `tests/module/adoption/review/step/test_step.py`, `tests/module/adoption/review/view/test_view.py`
- **T8.02** (open): `src/hscaffold/command/.graphify/`, `src/hscaffold/command/README.md`, `src/hscaffold/command/hscaffold.py`, `src/hscaffold/command/qa/__init__.py`, `src/hscaffold/command/qa/personas.py`, `src/hscaffold/command/qa/qa.py`, `src/hscaffold/model/module/qa/.graphify/`, `src/hscaffold/model/module/qa/README.md`, `src/hscaffold/model/module/qa/persona/inventory/__init__.py`, `src/hscaffold/model/module/qa/persona/inventory/exception/__init__.py`, `src/hscaffold/model/module/qa/persona/inventory/exception/persona_inventory_exceptions.py`, `src/hscaffold/model/module/qa/persona/inventory/inventory.py`, `src/hscaffold/module/qa/.graphify/`, `src/hscaffold/module/qa/README.md`, `src/hscaffold/module/qa/persona/__init__.py`, `src/hscaffold/module/qa/persona/agent/__init__.py`, `src/hscaffold/module/qa/persona/agent/agent.py`, `src/hscaffold/module/qa/persona/bundle/__init__.py`, `src/hscaffold/module/qa/persona/bundle/bundle.py`, `src/hscaffold/module/qa/persona/exception/__init__.py`, `src/hscaffold/module/qa/persona/exception/persona_errors.py`, `src/hscaffold/module/qa/persona/flow.py`, `src/hscaffold/module/qa/persona/roster/__init__.py`, `src/hscaffold/module/qa/persona/roster/roster.py`, `src/hscaffold/module/qa/persona/store/__init__.py`, `src/hscaffold/module/qa/persona/store/store.py`, `src/hscaffold/module/qa/persona/table/__init__.py`, `src/hscaffold/module/qa/persona/table/table.py`, `tests/command/qa/test_personas.py`, `tests/command/qa/test_qa.py`, `tests/model/module/qa/persona/inventory/test_inventory.py`, `tests/module/qa/persona/agent/test_agent.py`, `tests/module/qa/persona/bundle/test_bundle.py`, `tests/module/qa/persona/exception/test_persona_errors.py`, `tests/module/qa/persona/fake/adapter.py`, `tests/module/qa/persona/flow/conftest.py`, `tests/module/qa/persona/flow/helpers.py`, `tests/module/qa/persona/flow/test_flow.py`, `tests/module/qa/persona/flow/test_refusal.py`, `tests/module/qa/persona/flow/test_rerun.py`, `tests/module/qa/persona/roster/test_roster.py`, `tests/module/qa/persona/store/test_store.py`, `tests/module/qa/persona/table/test_table.py`
- **T8.03** (open): `src/hscaffold/conf/.graphify/`, `src/hscaffold/conf/README.md`, `src/hscaffold/conf/templates/qa/scenario-compiler.md`, `src/hscaffold/model/module/qa/.graphify/`, `src/hscaffold/model/module/qa/README.md`, `src/hscaffold/model/module/qa/release/delta/__init__.py`, `src/hscaffold/model/module/qa/release/delta/delta.py`, `src/hscaffold/model/module/qa/release/delta/exception/__init__.py`, `src/hscaffold/model/module/qa/release/delta/exception/release_delta_exceptions.py`, `src/hscaffold/model/module/qa/scenario/answer/__init__.py`, `src/hscaffold/model/module/qa/scenario/answer/answer.py`, `src/hscaffold/model/module/qa/scenario/answer/exception/__init__.py`, `src/hscaffold/model/module/qa/scenario/answer/exception/scenario_answer_exceptions.py`, `src/hscaffold/model/module/qa/scenario/answer/rule/__init__.py`, `src/hscaffold/model/module/qa/scenario/answer/rule/exception/__init__.py`, `src/hscaffold/model/module/qa/scenario/answer/rule/exception/scenario_rule_answer_exceptions.py`, `src/hscaffold/model/module/qa/scenario/answer/rule/rule.py`, `src/hscaffold/model/module/qa/scenario/compilation/__init__.py`, `src/hscaffold/model/module/qa/scenario/compilation/compilation.py`, `src/hscaffold/model/module/qa/scenario/compilation/exception/__init__.py`, `src/hscaffold/model/module/qa/scenario/compilation/exception/scenario_compilation_exceptions.py`, `src/hscaffold/model/module/qa/scenario/finding/__init__.py`, `src/hscaffold/model/module/qa/scenario/finding/exception/__init__.py`, `src/hscaffold/model/module/qa/scenario/finding/exception/scenario_finding_exceptions.py`, `src/hscaffold/model/module/qa/scenario/finding/finding.py`, `src/hscaffold/module/qa/.graphify/`, `src/hscaffold/module/qa/README.md`, `src/hscaffold/module/qa/scenario/__init__.py`, `src/hscaffold/module/qa/scenario/agent/__init__.py`, `src/hscaffold/module/qa/scenario/agent/agent.py`, `src/hscaffold/module/qa/scenario/check/__init__.py`, `src/hscaffold/module/qa/scenario/check/check.py`, `src/hscaffold/module/qa/scenario/delta/__init__.py`, `src/hscaffold/module/qa/scenario/delta/delta.py`, `src/hscaffold/module/qa/scenario/exception/__init__.py`, `src/hscaffold/module/qa/scenario/exception/scenario_errors.py`, `src/hscaffold/module/qa/scenario/persona/__init__.py`, `src/hscaffold/module/qa/scenario/persona/persona.py`, `src/hscaffold/module/qa/scenario/run/__init__.py`, `src/hscaffold/module/qa/scenario/run/factory/__init__.py`, `src/hscaffold/module/qa/scenario/run/factory/factory.py`, `src/hscaffold/module/qa/scenario/run/run.py`, `src/hscaffold/module/qa/scenario/source/__init__.py`, `src/hscaffold/module/qa/scenario/source/source.py`, `src/hscaffold/module/qa/scenario/store/__init__.py`, `src/hscaffold/module/qa/scenario/store/store.py`, `tests/model/module/qa/release/delta/test_delta.py`, `tests/model/module/qa/scenario/answer/rule/test_rule.py`, `tests/model/module/qa/scenario/answer/test_answer.py`, `tests/model/module/qa/scenario/compilation/test_compilation.py`, `tests/model/module/qa/scenario/finding/test_finding.py`, `tests/module/qa/scenario/agent/stand_in_adapter.py`, `tests/module/qa/scenario/agent/test_agent.py`, `tests/module/qa/scenario/check/test_check.py`, `tests/module/qa/scenario/delta/test_delta.py`, `tests/module/qa/scenario/exception/test_scenario_errors.py`, `tests/module/qa/scenario/persona/test_persona.py`, `tests/module/qa/scenario/run/factory/test_factory.py`, `tests/module/qa/scenario/run/run/conftest.py`, `tests/module/qa/scenario/run/run/helpers.py`, `tests/module/qa/scenario/run/run/test_answer.py`, `tests/module/qa/scenario/run/run/test_coverage.py`, `tests/module/qa/scenario/run/run/test_determinism.py`, `tests/module/qa/scenario/run/run/test_refusal.py`, `tests/module/qa/scenario/run/stand_in_agent.py`, `tests/module/qa/scenario/source/test_source.py`, `tests/module/qa/scenario/store/test_store.py`
- **T9.02** (open): `.github/workflows/.graphify/`, `.github/workflows/README.md`, `.github/workflows/package-pypi.yml`, `packaging/.graphify/`, `packaging/README.md`, `packaging/pypi/environment.py`, `packaging/pypi/index.py`, `packaging/pypi/metadata.py`, `packaging/pypi/sample.py`, `pyproject.toml`, `tests/packaging/pypi/index/stand_in_index.py`, `tests/packaging/pypi/index/test_index.py`, `tests/packaging/pypi/test_build.py`, `tests/packaging/pypi/test_environment.py`, `tests/packaging/pypi/test_metadata.py`, `tests/packaging/pypi/test_sample.py`, `tests/packaging/pypi/test_workflow.py`, `uv.lock`

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `pyproject.toml` | T3.10, T9.02 |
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
| `uv.lock` | T3.10, T9.02 |

The other 16 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/extension/adapter/ai/claude/instruction, src/hscaffold/extension/adapter/ai/codex/instruction, src/hscaffold/extension/adapter/ai/cursor/instruction, src/hscaffold/extension/adapter/ai/gemini/instruction, src/hscaffold/module/adoption/instruction, tests/module/adoption/instruction). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

- None: every such folder holds fewer than 4 Python files.

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T3.01

Commits on `origin/develop`: `b2584ae0d` T3.01: Rule index, rule pages and enforcement registry.

- No Python or TypeScript source module: nothing to pin.

### T3.02

Commits on `origin/develop`: `0390d58b7` T3.02: Rules rendered for each AI coding tool.

- `hscaffold.module.rule.render.render`: class `RuleRender`
  - `TEMPLATE_ID: ClassVar[str]`
  - `HEADING: ClassVar[str]`
  - `EMPTY_LINE: ClassVar[str]`
  - `def __init__(self, packs: Optional[PackSet]=None, layouts: Optional[Sequence[RuleLayout]]=None, logger: Optional[Logger]=None) -> None`
  - `def lines(self, config: HarnessConfig, project_root: Path) -> List[Tuple[str, str]]`
  - `def layout(self, tool_id: str, offered: Sequence[RuleLayout]=()) -> Optional[RuleLayout]`
  - `def rendering(self, layout: RuleLayout, lines: Sequence[Tuple[str, str]], existing: Optional[str]) -> RuleRendering`
  - `def renderings(self, config: HarnessConfig, tool_id: str, scope: AiToolScope, project_root: Path, texts: Mapping[str, str], offered: Sequence[RuleLayout]=()) -> List[RuleRendering]`

### T3.31

Commits on `origin/develop`: `7405a7f00` T3.31: The common layer for any AI coding tool: `AGENTS.md` and Agent Skills.

- `hscaffold.extension.adapter.ai.common.md`: class `AgentsMdAdapter(AiToolAdapter[AgentsMdOutputReader])`
  - `ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `EXECUTABLE: ClassVar[str]`
  - `CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]]`
  - `TEMPLATE_PREFIX: ClassVar[str]`
  - `GLOBAL_ROOT: ClassVar[Optional[str]]`
  - `PROJECT_KINDS: ClassVar[Tuple[FileKind, ...]]`
  - `TOOL_FOLDERS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]]`
  - `INSTRUCTIONS_FILE: ClassVar[str]`
  - `SKILLS_FOLDER: ClassVar[str]`
  - `SKILL_NAMES: ClassVar[Tuple[str, ...]]`
  - `INSTRUCTION_PATHS: ClassVar[Tuple[str, ...]]`
  - `INSTRUCTION_GLOBS: ClassVar[Tuple[Tuple[str, str], ...]]`
  - `FORBIDDEN_ACTIONS: ClassVar[Tuple[str, ...]]`
  - `LACKS: ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]]`
  - `def __init__(self, executable: Optional[str]=None, logger: Optional[Logger]=None) -> None`
  - `def leave(self, paths: Iterable[str]) -> None`
  - `def rule_layout(self) -> Optional[RuleLayout]`
  - `def templates(self) -> List[Template]`
- `hscaffold.extension.adapter.ai.common.output.output`: class `AgentsMdOutputReader(AgentOutputReader[str])`
  - `ADAPTER_ID: ClassVar[str]`
  - `DISPLAY_NAME: ClassVar[str]`
  - `def __init__(self, logger: Optional[Logger]=None) -> None`
- `hscaffold.extension.adapter.ai.common.rule.layout`: class `AgentsMdRuleLayout(RuleLayout)`
  - `TOOL_ID: ClassVar[str]`
  - `PATH: ClassVar[str]`
  - `BYTES_MAX: ClassVar[Optional[int]]`
- `hscaffold.extension.adapter.lookup.lookup`: class `AdapterLookup`
  - `def __init__(self, registry: Optional[Registry]=None, logger: Optional[Logger]=None) -> None`
  - `def scopes(self, config: HarnessConfig, chosen: Optional[AiToolScope]) -> List[AiToolScope]`
  - `def ai_tools(self, config: HarnessConfig, scope: AiToolScope, chosen: Optional[AiToolScope]) -> List[AiToolAdapter]`
  - `def templates_folder(self, adapter: AiToolAdapter) -> Path`
  - `def git_host_class(self, config: HarnessConfig) -> Type[GitHostAdapter]`
  - `def git_host(self, config: HarnessConfig, caller: GitCaller=GitCaller.AGENT) -> GitHostAdapter`
  - `def project_tool(self, config: HarnessConfig, mapping: Optional[ColumnMapping]=None) -> ProjectToolAdapter`
- `hscaffold.model.core.config.ai.tool.config`: class `AiToolConfig(HarnessSection)`
  - `SECTION: ClassVar[str]`
  - `id: AiToolId`
  - `scope: AiToolScope`
- `hscaffold.model.core.config.ai.tool.enums`: class `AiToolId(StrEnum)`; class `AiToolScope(StrEnum)`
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
- … 243 more line(s) left out: read the files above.
