# 🧭 Planner facts: T9.31

Written by `.claude/scripts/tickets/planning/planner_facts.py` on `c66efa3ca` before the planner ran (LV-P0-06, TKT-3). The planner uses them as they are and does not search for them again.

## 🔒 Open tickets and the files they hold (file lock, TKT-16)

A task of this plan that changes one of these files, or a file under one of these folders, makes the ticket wait for its holder: plan around them.

- **T9.18** (open): `src/hscaffold/engine/orchestrator/README.md`, `src/hscaffold/engine/orchestrator/worktree/scratch/__init__.py`, `src/hscaffold/engine/orchestrator/worktree/scratch/choice/__init__.py`, `src/hscaffold/engine/orchestrator/worktree/scratch/choice/choice.py`, `src/hscaffold/engine/orchestrator/worktree/scratch/digest/__init__.py`, `src/hscaffold/engine/orchestrator/worktree/scratch/digest/digest.py`, `src/hscaffold/engine/orchestrator/worktree/scratch/empty/__init__.py`, `src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py`, `src/hscaffold/engine/orchestrator/worktree/scratch/exception/__init__.py`, `src/hscaffold/engine/orchestrator/worktree/scratch/exception/scratch_errors.py`, `src/hscaffold/engine/orchestrator/worktree/scratch/home/__init__.py`, `src/hscaffold/engine/orchestrator/worktree/scratch/home/home.py`, `src/hscaffold/engine/orchestrator/worktree/scratch/scratch.py`, `src/hscaffold/engine/orchestrator/worktree/scratch/tree/__init__.py`, `src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py`, `src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/__init__.py`, `src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py`, `src/hscaffold/model/engine/orchestrator/worktree/scratch/__init__.py`, `src/hscaffold/model/engine/orchestrator/worktree/scratch/enums.py`, `src/hscaffold/model/engine/orchestrator/worktree/scratch/exception/__init__.py`, `src/hscaffold/model/engine/orchestrator/worktree/scratch/exception/scratch_area_exceptions.py`, `src/hscaffold/model/engine/orchestrator/worktree/scratch/scratch.py`, `src/hscaffold/module/adoption/README.md`, `src/hscaffold/module/adoption/inference/digest/__init__.py`, `src/hscaffold/module/adoption/inference/digest/digest.py`, `src/hscaffold/module/adoption/inference/inference/inference.py`, `tests/engine/orchestrator/worktree/scratch/choice/test_choice.py`, `tests/engine/orchestrator/worktree/scratch/digest/test_digest.py`, `tests/engine/orchestrator/worktree/scratch/empty/test_empty.py`, `tests/engine/orchestrator/worktree/scratch/exception/test_scratch_errors.py`, `tests/engine/orchestrator/worktree/scratch/home/test_home.py`, `tests/engine/orchestrator/worktree/scratch/tree/test_tree.py`, `tests/engine/orchestrator/worktree/scratch/unisolated/test_unisolated.py`, `tests/model/engine/orchestrator/worktree/scratch/test_enums.py`, `tests/model/engine/orchestrator/worktree/scratch/test_scratch.py`, `tests/module/adoption/inference/digest/test_digest.py`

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

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/extension/adapter/git, src/hscaffold/model/extension/adapter/git, tests/contract/git, tests/extension/adapter/git). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

| Folder | Python files | Open tickets adding files |
| --- | --- | --- |
| `tests/contract/git/host` | 4 of 5 | none |
| `tests/contract/git/host/plain` | 5 of 5 | none |
| `tests/extension/adapter/git` | 4 of 5 | none |
| `tests/extension/adapter/git/account` | 4 of 5 | none |
| `tests/extension/adapter/git/github/client` | 5 of 5 | none |
| `tests/extension/adapter/git/github/github/pull` | 4 of 5 | none |
| `tests/extension/adapter/git/github/github/repository` | 5 of 5 | none |
| `tests/extension/adapter/git/gitlab/gitlab` | 5 of 5 | none |
| `tests/extension/adapter/git/gitlab/reader` | 4 of 5 | none |
| `tests/extension/adapter/git/pipeline` | 4 of 5 | none |
| `tests/extension/adapter/git/rebase` | 5 of 5 | none |
| `tests/extension/adapter/git/rebase/run` | 4 of 5 | none |

## 🔌 Interfaces of the prerequisites

- None: the ticket graph names no prerequisite.
