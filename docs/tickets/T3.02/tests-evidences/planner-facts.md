# 🧭 Planner facts: T3.02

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

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/adapter/ai/claude, src/hscaffold/adapter/ai/codex, src/hscaffold/adapter/ai/cursor, src/hscaffold/adapter/ai/gemini, src/hscaffold/module/rule/render, src/hscaffold/pack/python/rule, src/hscaffold/pack/typescript/rule, tests/contract/ai/rule, tests/module/rule/render). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

- None: every such folder holds fewer than 4 Python files.

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T1.06

Commits on `origin/develop`: `72180a202` T1.06: entry-point groups in snake case, as the packaging standard requires; `6695581c0` T1.06: Claude Code adapter.

- No Python or TypeScript source module: nothing to pin.

### T1.07

Commits on `origin/develop`: `3dfee3456` T1.07: the version tests run their stand-in tool on Windows too; `e553e75b6` T1.07: Codex adapter.

- No Python or TypeScript source module: nothing to pin.

### T1.08

Commits on `origin/develop`: `1a0b62d7b` T1.08: Gemini CLI adapter.

- No Python or TypeScript source module: nothing to pin.

### T1.09

Commits on `origin/develop`: `8d9d0bbbc` T1.09: Cursor adapter.

- No Python or TypeScript source module: nothing to pin.

### T2.02

Commits on `origin/develop`: `62ed46545` T2.02: Python pack: uv, ruff, mypy, pytest.

- No Python or TypeScript source module: nothing to pin.

### T2.03

Commits on `origin/develop`: `d53fd4947` T2.03: TypeScript pack: pnpm, Vite, ESLint, Prettier, Vitest, Playwright.

- No Python or TypeScript source module: nothing to pin.

### T3.01

Commits on `origin/develop`: `b2584ae0d` T3.01: Rule index, rule pages and enforcement registry.

- No Python or TypeScript source module: nothing to pin.
