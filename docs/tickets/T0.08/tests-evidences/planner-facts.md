# 🧭 Planner facts: T0.08

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `aca7b4d` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T0.05** (committed on feature/tickets, not merged): `pyproject.toml`, `src/hscaffold/README.md`, `src/hscaffold/commands/.graphify/`, `src/hscaffold/commands/README.md`, `src/hscaffold/commands/hscaffold_command.py`, `src/hscaffold/commands/package_version.py`, `src/hscaffold/terminal/README.md`, `src/hscaffold/terminal/version_flag.py`, `tests/commands/test_console_script.py`, `tests/commands/test_hscaffold_command.py`, `tests/commands/test_package_version.py`, `tests/commands/test_second_run.py`, `tests/terminal/test_version_flag.py`, `uv.lock`

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `pyproject.toml` | T0.05 |
| `src/hscaffold/README.md` | T0.05 |
| `src/hscaffold/adapters/README.md` | free |
| `src/hscaffold/adapters/ai/README.md` | free |
| `src/hscaffold/adapters/git/README.md` | free |
| `src/hscaffold/adapters/pm/README.md` | free |
| `src/hscaffold/modules/README.md` | free |
| `src/hscaffold/packs/README.md` | free |
| `uv.lock` | T0.05 |

The other 1 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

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
