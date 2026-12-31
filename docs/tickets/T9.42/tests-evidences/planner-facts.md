# 🧭 Planner facts: T9.42

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `063fe4468` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

- None: no other ticket is open or waiting to be merged.

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `packaging/README.md` | free |
| `pyproject.toml` | free |
| `src/hscaffold/README.md` | free |
| `src/hscaffold/command/README.md` | free |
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
| `src/hscaffold/model/module/spec/README.md` | free |
| `src/hscaffold/module/README.md` | free |
| `src/hscaffold/module/spec/README.md` | free |
| `uv.lock` | free |

The other 17 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/conf/templates/adapter/ai/antigravity/AGENTS.md, src/hscaffold/conf/templates/adapter/ai/antigravity/hooks.json, src/hscaffold/conf/templates/adapter/ai/claude/instructions.md, src/hscaffold/conf/templates/adapter/ai/claude/settings.json, src/hscaffold/conf/templates/adapter/ai/codex/AGENTS.md, src/hscaffold/conf/templates/adapter/ai/codex/hooks.json, src/hscaffold/conf/templates/adapter/ai/common/AGENTS.md, src/hscaffold/conf/templates/adapter/ai/cursor/AGENTS.md, src/hscaffold/conf/templates/adapter/ai/gemini/GEMINI.md, src/hscaffold/conf/templates/adapter/ai/gemini/settings.json, src/hscaffold/conf/templates/adapter/ai/opencode/AGENTS.md, src/hscaffold/extension/adapter/ai/antigravity/rule, src/hscaffold/extension/adapter/ai/claude/rule, src/hscaffold/extension/adapter/ai/codex/rule, src/hscaffold/extension/adapter/ai/common/rule, src/hscaffold/extension/adapter/ai/cursor/rule, src/hscaffold/extension/adapter/ai/gemini/rule, src/hscaffold/model/core/config/rule/budget, src/hscaffold/module/rule/budget, tests/contract/hook, tests/module/rule/budget). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

| Folder | Python files | Open tickets adding files |
| --- | --- | --- |
| `tests/contract/hook` | 4 of 5 | none |
| `tests/module/rule/budget` | 5 of 5 | none |

## 🔌 Interfaces of the prerequisites

- None: the ticket graph names no prerequisite.
