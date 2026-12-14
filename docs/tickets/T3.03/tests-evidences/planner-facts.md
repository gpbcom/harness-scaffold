# 🧭 Planner facts: T3.03

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `f1f03f30` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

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

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/command/hook.py, src/hscaffold/module/rule/hook/format, src/hscaffold/pack/python/hook, src/hscaffold/pack/typescript/hook, tests/module/rule/hook/format, tests/pack/python/hook, tests/pack/typescript/hook). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

- None: every such folder holds fewer than 4 Python files.

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T0.05

Commits on `origin/develop`: `c8fbd9f02` T0.05: help tests read plain text on GitHub Actions too; `aca7b4d6c` T0.05: Package, entry point and `hscaffold --version`.

- `hscaffold.terminal.version_flag`: class `VersionFlag`
  - `def __init__(self, name: str, version: str, logger: Optional[Logger]=None) -> None`
  - `def show(self, given: bool, stop: Callable[[], NoReturn]) -> None`

### T2.02

Commits on `origin/develop`: `62ed46545` T2.02: Python pack: uv, ruff, mypy, pytest.

- No Python or TypeScript source module: nothing to pin.

### T2.03

Commits on `origin/develop`: `d53fd4947` T2.03: TypeScript pack: pnpm, Vite, ESLint, Prettier, Vitest, Playwright.

- No Python or TypeScript source module: nothing to pin.
