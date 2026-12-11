# 🧭 Planner facts: T3.20

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `86d8cf6` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

- None: no other ticket is open or waiting to be merged.

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `pyproject.toml` | free |
| `src/hscaffold/README.md` | free |
| `src/hscaffold/adapters/README.md` | free |
| `src/hscaffold/adapters/ai/README.md` | free |
| `src/hscaffold/adapters/git/README.md` | free |
| `src/hscaffold/adapters/pm/README.md` | free |
| `src/hscaffold/models/README.md` | free |
| `src/hscaffold/modules/README.md` | free |
| `src/hscaffold/packs/README.md` | free |
| `uv.lock` | free |

The other 2 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (.claude, tests/harness). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

| Folder | Python files | Open tickets adding files |
| --- | --- | --- |
| `tests/harness/board` | 5 of 5 | none |
| `tests/harness/check_plan` | 5 of 5 | none |
| `tests/harness/check_ticket` | 4 of 5 | none |
| `tests/harness/check_touched` | 4 of 5 | none |
| `tests/harness/check_touched/runs` | 4 of 5 | none |
| `tests/harness/checks` | 5 of 5 | none |
| `tests/harness/checks/failures` | 4 of 5 | none |
| `tests/harness/docs` | 4 of 5 | none |
| `tests/harness/efficiency` | 5 of 5 | none |
| `tests/harness/gitflow` | 5 of 5 | none |
| `tests/harness/guard_role` | 4 of 5 | none |
| `tests/harness/layout` | 4 of 5 | none |
| `tests/harness/lessons` | 5 of 5 | none |
| `tests/harness/plan_paths` | 4 of 5 | none |
| `tests/harness/progress/records` | 4 of 5 | none |
| `tests/harness/progress/report` | 5 of 5 | none |
| `tests/harness/roadmap_gantt` | 5 of 5 | none |
| `tests/harness/team_integration` | 4 of 5 | none |
| `tests/harness/throttle` | 4 of 5 | none |
| `tests/harness/ticket_tree` | 5 of 5 | none |
| `tests/harness/ticket_tree/fixer_files` | 4 of 5 | none |
| `tests/harness/tickets` | 5 of 5 | none |
| `tests/harness/tickets/file_lock` | 4 of 5 | none |
| `tests/harness/wiring` | 5 of 5 | none |
| `tests/harness/work_contract/check` | 4 of 5 | none |
| `tests/harness/work_contract/cli` | 4 of 5 | none |
| `tests/harness/work_contract/lifecycle` | 5 of 5 | none |
| `tests/harness/workflows` | 5 of 5 | none |
| `tests/harness/workflows/blockers` | 5 of 5 | none |

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T0.04

Commits on `origin/develop`: `4eff5f0ee` T0.04: Bootstrap harness to build Harness-Scaffold.

- No Python or TypeScript source module: nothing to pin.

### T3.14

- Not committed on `origin/develop` or `feature/tickets` yet: its interface is not known.
