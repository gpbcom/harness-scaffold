# 🧭 Planner facts: T2.13

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `a5ef86b` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T2.03** (open): `.github/workflows/.graphify/GRAPH_REPORT.md`, `.github/workflows/.graphify/graph.svg`, `.github/workflows/README.md`, `.github/workflows/ci.yml`, `pyproject.toml`, `src/hscaffold/packs/typescript/.graphify/GRAPH_REPORT.md`, `src/hscaffold/packs/typescript/.graphify/graph.svg`, `src/hscaffold/packs/typescript/README.md`, `src/hscaffold/packs/typescript/code_items/__init__.py`, `src/hscaffold/packs/typescript/code_items/code_item_scanner.py`, `src/hscaffold/packs/typescript/settings/__init__.py`, `src/hscaffold/packs/typescript/settings/setting_eslint.py`, `src/hscaffold/packs/typescript/settings/setting_prettier.py`, `src/hscaffold/packs/typescript/settings/setting_reader.py`, `src/hscaffold/packs/typescript/settings/setting_tsconfig.py`, `src/hscaffold/packs/typescript/skeletons/__init__.py`, `src/hscaffold/packs/typescript/skeletons/skeleton.py`, `src/hscaffold/packs/typescript/templates/common/e2e/app.spec.ts.tpl`, `src/hscaffold/packs/typescript/templates/common/eslint.config.js.tpl`, `src/hscaffold/packs/typescript/templates/common/gitignore.tpl`, `src/hscaffold/packs/typescript/templates/common/index.html.tpl`, `src/hscaffold/packs/typescript/templates/common/playwright.config.ts.tpl`, `src/hscaffold/packs/typescript/templates/common/prettierignore.tpl`, `src/hscaffold/packs/typescript/templates/common/prettierrc.json.tpl`, `src/hscaffold/packs/typescript/templates/common/src/greeting.ts.tpl`, `src/hscaffold/packs/typescript/templates/common/src/main.ts.tpl`, `src/hscaffold/packs/typescript/templates/common/tsconfig.json.tpl`, `src/hscaffold/packs/typescript/templates/common/vite.config.ts.tpl`, `src/hscaffold/packs/typescript/templates/jest/jest.config.cjs.tpl`, `src/hscaffold/packs/typescript/templates/jest/package.json.tpl`, `src/hscaffold/packs/typescript/templates/jest/src/greeting.test.ts.tpl`, `src/hscaffold/packs/typescript/templates/vitest/package.json.tpl`, `src/hscaffold/packs/typescript/templates/vitest/src/greeting.test.ts.tpl`, `src/hscaffold/packs/typescript/templates/vitest/vitest.config.ts.tpl`, `src/hscaffold/packs/typescript/toolchains/__init__.py`, `src/hscaffold/packs/typescript/toolchains/toolchain.py`, `src/hscaffold/packs/typescript/typescript_pack.py`, `tests/packs/typescript/code_items/test_code_item_scanner.py`, `tests/packs/typescript/generated_projects/generated_project.py`, `tests/packs/typescript/generated_projects/test_generated_project.py`, `tests/packs/typescript/settings/test_setting_eslint.py`, `tests/packs/typescript/settings/test_setting_prettier.py`, `tests/packs/typescript/settings/test_setting_tsconfig.py`, `tests/packs/typescript/skeletons/test_skeleton.py`, `tests/packs/typescript/toolchains/test_toolchain.py`, `tests/packs/typescript/typescript_pack/test_typescript_pack_contract.py`, `tests/packs/typescript/typescript_pack/test_typescript_pack_description.py`, `tests/packs/typescript/typescript_pack/test_typescript_pack_operations.py`, `tests/packs/typescript/typescript_pack/test_typescript_pack_recognition.py`, `uv.lock`
- **T2.11** (open): `src/hscaffold/adapters/ai/claude_code/.graphify/`, `src/hscaffold/adapters/ai/claude_code/README.md`, `src/hscaffold/adapters/ai/claude_code/templates/skills/interview.md`, `src/hscaffold/adapters/ai/codex/.graphify/`, `src/hscaffold/adapters/ai/codex/README.md`, `src/hscaffold/adapters/ai/codex/templates/skills/interview/SKILL.md`, `src/hscaffold/adapters/ai/cursor/.graphify/`, `src/hscaffold/adapters/ai/cursor/README.md`, `src/hscaffold/adapters/ai/cursor/cursor.py`, `src/hscaffold/adapters/ai/cursor/templates/cursor/skills/interview/SKILL.md`, `src/hscaffold/adapters/ai/cursor/templates/grok/skills/interview/SKILL.md`, `src/hscaffold/adapters/ai/cursor/templates/templates.yaml`, `src/hscaffold/adapters/ai/gemini/.graphify/`, `src/hscaffold/adapters/ai/gemini/README.md`, `src/hscaffold/adapters/ai/gemini/gemini.py`, `src/hscaffold/adapters/ai/gemini/templates/skills/interview/SKILL.md`, `src/hscaffold/adapters/ai/gemini/templates/templates.yaml`, `src/hscaffold/commands/.graphify/`, `src/hscaffold/commands/README.md`, `src/hscaffold/commands/hscaffold.py`, `src/hscaffold/commands/interviews/__init__.py`, `src/hscaffold/commands/interviews/interview.py`, `src/hscaffold/models/interviews/.graphify/`, `src/hscaffold/models/interviews/README.md`, `src/hscaffold/models/interviews/__init__.py`, `src/hscaffold/models/interviews/answers/__init__.py`, `src/hscaffold/models/interviews/answers/answer.py`, `src/hscaffold/models/interviews/answers/enums.py`, `src/hscaffold/models/interviews/answers/exceptions/__init__.py`, `src/hscaffold/models/interviews/answers/exceptions/interview_answer_exceptions.py`, `src/hscaffold/models/interviews/findings/__init__.py`, `src/hscaffold/models/interviews/findings/exceptions/__init__.py`, `src/hscaffold/models/interviews/findings/exceptions/scan_finding_exceptions.py`, `src/hscaffold/models/interviews/findings/finding.py`, `src/hscaffold/models/interviews/markers/__init__.py`, `src/hscaffold/models/interviews/markers/exceptions/__init__.py`, `src/hscaffold/models/interviews/markers/exceptions/scan_marker_exceptions.py`, `src/hscaffold/models/interviews/markers/marker.py`, `src/hscaffold/models/interviews/questions/__init__.py`, `src/hscaffold/models/interviews/questions/exceptions/__init__.py`, `src/hscaffold/models/interviews/questions/exceptions/interview_question_exceptions.py`, `src/hscaffold/models/interviews/questions/options/__init__.py`, `src/hscaffold/models/interviews/questions/options/exceptions/__init__.py`, `src/hscaffold/models/interviews/questions/options/exceptions/question_option_exceptions.py`, `src/hscaffold/models/interviews/questions/options/option.py`, `src/hscaffold/models/interviews/questions/question.py`, `src/hscaffold/models/interviews/records/__init__.py`, `src/hscaffold/models/interviews/records/enums.py`, `src/hscaffold/models/interviews/records/exceptions/__init__.py`, `src/hscaffold/models/interviews/records/exceptions/interview_record_exceptions.py`, `src/hscaffold/models/interviews/records/record.py`, `src/hscaffold/models/interviews/topics/__init__.py`, `src/hscaffold/models/interviews/topics/enums.py`, `src/hscaffold/models/interviews/topics/exceptions/__init__.py`, `src/hscaffold/models/interviews/topics/exceptions/interview_topic_exceptions.py`, `src/hscaffold/models/interviews/topics/topic.py`, `src/hscaffold/modules/setup/.graphify/`, `src/hscaffold/modules/setup/README.md`, `src/hscaffold/modules/setup/interviews/__init__.py`, `src/hscaffold/modules/setup/interviews/answers/__init__.py`, `src/hscaffold/modules/setup/interviews/answers/answer_recorder.py`, `src/hscaffold/modules/setup/interviews/exceptions/__init__.py`, `src/hscaffold/modules/setup/interviews/exceptions/interview_errors.py`, `src/hscaffold/modules/setup/interviews/interview.py`, `src/hscaffold/modules/setup/interviews/proposals/__init__.py`, `src/hscaffold/modules/setup/interviews/proposals/proposal-markers.yaml`, `src/hscaffold/modules/setup/interviews/proposals/proposal_scan.py`, `src/hscaffold/modules/setup/interviews/questions/__init__.py`, `src/hscaffold/modules/setup/interviews/questions/question_screen.py`, `src/hscaffold/modules/setup/interviews/records/__init__.py`, `src/hscaffold/modules/setup/interviews/records/record_file.py`, `src/hscaffold/modules/setup/interviews/skills/__init__.py`, `src/hscaffold/modules/setup/interviews/skills/skill_install.py`, `src/hscaffold/modules/setup/interviews/sources/__init__.py`, `src/hscaffold/modules/setup/interviews/sources/source.py`, `tests/adapters/ai/cursor/cursor/test_cursor_files.py`, `tests/adapters/ai/cursor/templates/test_templates_catalog.py`, `tests/adapters/ai/cursor/templates/test_templates_rendering.py`, `tests/adapters/ai/gemini/gemini/test_gemini_files.py`, `tests/adapters/ai/gemini/templates/test_template_catalog.py`, `tests/commands/test_hscaffold.py`, `tests/contracts/.graphify/`, `tests/contracts/README.md`, `tests/contracts/interview_skills/conftest.py`, `tests/contracts/interview_skills/test_interview_skill.py`, `tests/models/interviews/answers/test_answer.py`, `tests/models/interviews/answers/test_enums.py`, `tests/models/interviews/findings/test_finding.py`, `tests/models/interviews/markers/test_marker.py`, `tests/models/interviews/questions/options/test_option.py`, `tests/models/interviews/questions/test_question.py`, `tests/models/interviews/records/test_enums.py`, `tests/models/interviews/records/test_record.py`, `tests/models/interviews/topics/test_enums.py`, `tests/models/interviews/topics/test_topic.py`, `tests/setup/commands/test_interview.py`, `tests/setup/interviews/answers/test_answer_recorder.py`, `tests/setup/interviews/exceptions/test_interview_errors.py`, `tests/setup/interviews/interview/conftest.py`, `tests/setup/interviews/interview/test_interview_existing_project.py`, `tests/setup/interviews/interview/test_interview_start.py`, `tests/setup/interviews/proposals/test_proposal_scan.py`, `tests/setup/interviews/questions/test_question_screen.py`, `tests/setup/interviews/records/test_record_file.py`, `tests/setup/interviews/sample_source.py`, `tests/setup/interviews/skills/test_skill_install.py`

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `pyproject.toml` | T2.03 |
| `src/hscaffold/README.md` | free |
| `src/hscaffold/adapters/README.md` | free |
| `src/hscaffold/adapters/ai/README.md` | free |
| `src/hscaffold/adapters/git/README.md` | free |
| `src/hscaffold/adapters/pm/README.md` | free |
| `src/hscaffold/models/README.md` | free |
| `src/hscaffold/modules/README.md` | free |
| `src/hscaffold/packs/README.md` | free |
| `uv.lock` | T2.03 |

The other 2 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/commands, src/hscaffold/modules/setup, tests/e2e). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

| Folder | Python files | Open tickets adding files |
| --- | --- | --- |
| `src/hscaffold/commands` | 5 of 5 | none |

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T2.05

- Not committed on `origin/develop` or `feature/tickets` yet: its interface is not known.

### T2.06

- Not committed on `origin/develop` or `feature/tickets` yet: its interface is not known.

### T2.07

- Not committed on `origin/develop` or `feature/tickets` yet: its interface is not known.

### T2.09

- Not committed on `origin/develop` or `feature/tickets` yet: its interface is not known.

### T2.12

- Not committed on `origin/develop` or `feature/tickets` yet: its interface is not known.
