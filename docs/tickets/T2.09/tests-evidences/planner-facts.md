# 🧭 Planner facts: T2.09

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `17d4d9a` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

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

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/modules/setup, tests/setup). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

- None: every such folder holds fewer than 4 Python files.

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T2.01

- Not committed on `origin/develop` yet: its interface is not known.

### T2.02

- Not committed on `origin/develop` yet: its interface is not known.

### T2.03

- Not committed on `origin/develop` yet: its interface is not known.

### T2.04

- Not committed on `origin/develop` yet: its interface is not known.

### T2.10

- Not committed on `origin/develop` yet: its interface is not known.

### T2.11

- Not committed on `origin/develop` yet: its interface is not known.
