# 🧭 Planner facts: T9.10

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `5f552a724` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T5.27** (open): `docs/technical/README.md`, `docs/technical/index.md`, `docs/technical/parity.md`, `mkdocs.yml`, `tests/e2e/README.md`, `tests/e2e/parity/check/check.py`, `tests/e2e/parity/check/conftest.py`, `tests/e2e/parity/check/test_check.py`, `tests/e2e/parity/check/test_hold.py`, `tests/e2e/parity/check/test_repository.py`, `tests/e2e/parity/check/verdict.py`, `tests/e2e/parity/checklist/checklist.py`, `tests/e2e/parity/checklist/row.py`, `tests/e2e/parity/checklist/test_checklist.py`, `tests/e2e/parity/doc/conftest.py`, `tests/e2e/parity/doc/test_icon.py`, `tests/e2e/parity/doc/test_readme.py`, `tests/e2e/parity/git/conftest.py`, `tests/e2e/parity/git/test_board.py`, `tests/e2e/parity/git/test_branch.py`, `tests/e2e/parity/git/test_flow.py`, `tests/e2e/parity/git/test_publish.py`, `tests/e2e/parity/git/test_release.py`, `tests/e2e/parity/hook/conftest.py`, `tests/e2e/parity/hook/test_convention.py`, `tests/e2e/parity/hook/test_enforcer.py`, `tests/e2e/parity/hook/test_hook.py`, `tests/e2e/parity/hook/test_skill.py`, `tests/e2e/parity/inventory/inventory.py`, `tests/e2e/parity/inventory/item.py`, `tests/e2e/parity/inventory/test_inventory.py`, `tests/e2e/parity/plan/conftest.py`, `tests/e2e/parity/plan/test_approval.py`, `tests/e2e/parity/plan/test_graph.py`, `tests/e2e/parity/plan/test_opening.py`, `tests/e2e/parity/progress/conftest.py`, `tests/e2e/parity/progress/test_efficiency.py`, `tests/e2e/parity/progress/test_report.py`, `tests/e2e/parity/progress/test_throttle.py`, `tests/e2e/parity/progress/test_timing.py`, `tests/e2e/parity/review/conftest.py`, `tests/e2e/parity/review/test_done.py`, `tests/e2e/parity/review/test_push.py`, `tests/e2e/parity/review/test_review.py`, `tests/e2e/parity/run/conftest.py`, `tests/e2e/parity/run/test_fix.py`, `tests/e2e/parity/run/test_wave.py`, `tests/e2e/parity/run/test_worktree.py`, `tests/e2e/parity/start/conftest.py`, `tests/e2e/parity/start/test_assignee.py`, `tests/e2e/parity/start/test_group.py`, `tests/e2e/parity/start/test_rule.py`, `tests/e2e/parity/team/conftest.py`, `tests/e2e/parity/team/test_repair.py`, `tests/e2e/parity/team/test_role.py`, `tests/e2e/parity/team/test_screen.py`, `tests/e2e/parity/team/test_worker.py`, `tests/layout/documentation/test_site.py`

## 🧩 Shared files

Files no area lock covers, that several tickets tend to change. Give each to one task only, and only when the ticket must change it.

| File | Held by |
| --- | --- |
| `docs/technical/README.md` | T5.27 |
| `docs/technical/index.md` | T5.27 |
| `docs/technical/parity.md` | T5.27 |
| `mkdocs.yml` | T5.27 |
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

The other 14 page(s) of `docs/technical/` are free.

## 📁 Folders at or near the folder limit (AGENT.md, File shape)

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (.github, docs). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

- None: every such folder holds fewer than 4 Python files.

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T9.07

Commits on `origin/develop`: `72316549b` T9.07: One release pipeline for every channel.

- No Python or TypeScript source module: nothing to pin.

### T9.08

- Not committed on `origin/develop` or `feature/tickets` yet: its interface is not known.

### T9.09

Commits on `origin/develop`: `f60e18c00` T9.09: list claims_remote and ci_files on the git host page; `c1f06a2aa` T9.09: format the code blocks of the four interface pages; `12ca37208` T9.09: Technical documentation and guides to write a pack or an adapter.

- No Python or TypeScript source module: nothing to pin.
