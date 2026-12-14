# 🧭 Planner facts: T3.29

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `123f4be7` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

- None: no other ticket is open or waiting to be merged.

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `pyproject.toml` | free |
| `src/hscaffold/README.md` | free |
| `src/hscaffold/adapter/README.md` | free |
| `src/hscaffold/adapter/ai/README.md` | free |
| `src/hscaffold/adapter/git/README.md` | free |
| `src/hscaffold/adapter/pm/README.md` | free |
| `src/hscaffold/model/README.md` | free |
| `src/hscaffold/module/README.md` | free |
| `src/hscaffold/pack/README.md` | free |
| `uv.lock` | free |

The other 2 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/managed/merge, src/hscaffold/module/lifecycle/preview, src/hscaffold/module/lifecycle/upgrade, tests/lifecycle/preview, tests/lifecycle/upgrade, tests/managed/merge). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

| Folder | Python files | Open tickets adding files |
| --- | --- | --- |
| `tests/lifecycle/upgrade/upgrade` | 4 of 5 | none |

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T1.03

Commits on `origin/develop`: `8ba4e410b` T1.03: Overrides folder merged at generation.

- No Python or TypeScript source module: nothing to pin.

### T1.04

Commits on `origin/develop`: `9caac2dff` T1.04: Drift check of hand-edited files.

- No Python or TypeScript source module: nothing to pin.

### T1.10

Commits on `origin/develop`: `c02f637e5` T1.10: `upgrade`, `uninstall` and `doctor`.

- No Python or TypeScript source module: nothing to pin.
