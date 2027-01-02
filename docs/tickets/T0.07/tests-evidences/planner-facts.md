# 🧭 Planner facts: T0.07

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `c961178` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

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
| `src/hscaffold/modules/README.md` | free |
| `src/hscaffold/packs/README.md` | free |
| `uv.lock` | free |

The other 1 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/registry, tests/registry). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

- None: every such folder holds fewer than 4 Python files.

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T0.01

Commits on `origin/develop`: `6d2a62082` T0.01: Repository layout, uv workspace and Apache-2.0 licence.

- No Python or TypeScript source module: nothing to pin.

### T0.02

Commits on `origin/develop`: `93836d6da` T0.02: Coding rules of the source project's AGENT.md and their convention tests.

- No Python or TypeScript source module: nothing to pin.

### T0.03

Commits on `origin/develop`: `58c32424a` T0.03: CI on Windows, macOS and Linux.

- No Python or TypeScript source module: nothing to pin.

### T0.04

Commits on `origin/develop`: `4eff5f0ee` T0.04: Bootstrap harness to build Harness-Scaffold.

- No Python or TypeScript source module: nothing to pin.
