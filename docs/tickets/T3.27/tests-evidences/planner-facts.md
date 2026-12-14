# 🧭 Planner facts: T3.27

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

The limit is 5 Python files a folder, `__init__.py` and `conftest.py` left out, counted in the folders of the ticket's areas (src/hscaffold/model/registry/source, src/hscaffold/registry/source, tests/registry/source). A task that adds a file to a folder at the limit plans a sub-folder and moves the files by entity type.

- None: every such folder holds fewer than 4 Python files.

## 🔌 Interfaces of the prerequisites

What each prerequisite delivered, read on `origin/develop`, or on `feature/tickets` for a prerequisite committed there and not merged yet. Pin the tests and the code of this ticket on these names and signatures, and never redefine them. Validators and private helpers are left out.

### T0.06

Commits on `origin/develop`: `9106b3ade` T0.06: `harness.yaml` model and its validation.

- No Python or TypeScript source module: nothing to pin.

### T0.07

Commits on `origin/develop`: `1135c8b90` T0.07: Registry of language packs and adapters.

- `hscaffold.registry.registry`: class `Registry`
  - `def __init__(self, contracts: Optional[List[RegistryContract]]=None, scanner: Optional[EntryPointScanner]=None, verifier: Optional[ContractVerifier]=None, logger: Optional[Logger]=None) -> None`
  - `def kinds(self) -> List[RegistryKind]`
  - `def names(self, kind: RegistryKind) -> List[str]`
  - `def get(self, kind: RegistryKind, name: str) -> type`
  - `def describe(self, kind: RegistryKind, name: str) -> RegistryEntry`
  - `def check(self, kind: RegistryKind, name: str) -> str`
  - `def reload(self) -> None`

### T1.02

Commits on `origin/develop`: `5de9d2e83` T1.02: Manifest of managed files.

- No Python or TypeScript source module: nothing to pin.
