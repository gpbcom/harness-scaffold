# 🎫 T9.18: A throwaway worktree for read-only calls

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T06-23](../../specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md)
- [📜 D59: One path for every one-off agent call](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)
- [📌 REQ-T06-04: Worktrees and hand-offs](../../specs/03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md)
- [📌 REQ-T06-21: One agent kind per role, with its tier, tools and routing](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md)
- [📏 BR-F2-06: The inference agent only reads the code](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md)
- [📝 UC-F2-05: Infer the code conventions with an agent](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md)
- [🔌 I-T06-01: Agent run contract](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)
- [Architecture](../../technical/architecture.md)
- [Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T9.18 builds the throwaway area that a read-only one-off agent call runs in (REQ-T06-23 criteria 1 to 6 and 9, D59, I-T06-01). It goes in a new entity folder `src/hscaffold/engine/orchestrator/worktree/scratch/`, with its model in `src/hscaffold/model/engine/orchestrator/worktree/scratch/`.

Every area subclasses one abstract base, `ScratchSpace`, with three async methods: `prepare() -> ScratchArea`, `verify()` and `dispose()`. There are three kinds of area:
- `ThrowawayWorktree`: a worktree made through the existing `WorktreeFolder` under the reserved ticket name `scratch`, beside the main checkout, with the checkout's uncommitted work copied in. The caller's folder is mapped into the worktree. `verify()` stages everything and diffs against the base tree, ignored files included.
- `EmptyFolder`: an empty folder beside the main checkout, for a kind with no tools.
- `UnisolatedFolder`: for a folder outside Git, a `FolderDigest` check before and after the run, with a `WARNING` that the run is not isolated.

Any change raises the new `SEAgentWriteRefused`, which carries every changed path and names the first one and the count. `ScratchHome` keeps one OS file lock per area for the whole call, and its `sweep()` removes the areas whose lock is free or missing, so leftovers of a killed command are removed. `ScratchChoice` picks the area for a read-only call or for a kind with no tools.

`FolderDigest` moves from `module/adoption/inference/digest/` into the engine. Its test moves with it, and `ConventionInference` changes only its import.

The plan has 17 tasks. Wave 1 is 8 test-writers, then the model, the move, the error family with the base class, the home, the three areas and the choice, in dependency order. A doc-writer comes last and updates the READMEs of `engine/orchestrator` and `module/adoption`, the only README folders above the changed files that are not containers. No front end is changed, and no `.graphify/` folder or `importers.yaml` is touched. The workflow relayed no user request for this planner to act on.

## 🧐 Assumptions

- REQ-T06-23 is "proposed, waiting for the owner's confirmation of its (Proposed) items": the name `SEAgentWriteRefused`, the empty folder for a kind with no tools and the digest check outside Git are taken as written there.
- T9.19, which builds the one-off call, is a later ticket: T9.18 builds and tests the worktree, its check and its removal on their own with a stand-in agent, ready for that call.
- "Moved into the engine" is read as moving `FolderDigest` under the engine's `worktree/scratch/`. `ConventionInference` uses it and is outside the ticket's areas: the plan changes only its import and keeps its behaviour, and T9.21 removes the use.
- The digest's model `FileDigest` sits in `model/module/adoption/inference/digest/`, which the ticket's areas do not list: the most conservative option is to move it beside the engine's scratch models only if the layer rules require it.
- The specifications do not say how a call tells a leftover worktree of a killed command from one in use by a running call: the plan removes only those whose owning process no longer runs, as BR-F5-04 does for the waves ("the next run removes the worktrees of the dead process").
- `FileDigest` stays in `src/hscaffold/model/module/adoption/inference/digest/`. The `layer-imports` scanner forbids only the imports of a layer above, so the engine may import any `model` package, and TICKET.md moves the model only if the layer rules require it.
- The throwaway areas live in the waves' folder `.<checkout name>-hscaffold/` beside the main checkout, or beside the project folder outside Git, named `scratch-<pid>-<8 hex>`. They are made through the existing `WorktreeFolder` under the reserved ticket name `scratch`, so the worktree code of REQ-T06-04 is reused unchanged.
- A leftover of a killed command is told from an area in use by an OS file lock (`FileLock`, which the system drops when its holder dies) held for the whole call. A lock that can be taken, or is missing, means the call has ended. This is the conservative reading of TICKET.md's 'remove only those whose owning process no longer runs', and it does not depend on PIDs, which can be reused.
- The tools enum of the agent kinds belongs to T9.17, which is not a prerequisite. `ScratchChoice` therefore takes no tools value: it offers `for_no_tools` and `for_read_only`, and T9.19 maps a kind's tools to one of them. The kind `editing` gets no area (REQ-T06-23 criterion 7, out of scope).
- Files ignored by Git that are found in the throwaway worktree after the run count as changes, since the ignored files of the checkout are not copied in.
- A folder named for the agent that is absent from the worktree, such as an ignored folder, refuses the call with `SEScratchUnavailableError` rather than running somewhere else.
- `SEAgentWriteRefused` heads no family of its own. It sits in a new family `SEScratchError` in `engine/orchestrator/worktree/scratch/exception/scratch_errors.py`, with `SEScratchFolderOutsideError` and `SEScratchUnavailableError`, because the `SEAgentRunError` file lies outside the ticket's areas. That the call is not retried on it is T9.19's.
- The public methods are named `prepare`, `verify` and `dispose`, so that they share no name with `WorktreeFolder.create`, `remove` or `check`-like methods of the same layer.
- The areas are no runnables: like `WorktreeFolder`, they run Git through `GitProcess`, whose `GitCommand` is the runnable. T9.19's `OneShotAgent` is the `AsyncRunnable` that uses them.
- The test of `FolderDigest` moves with it, from `tests/module/adoption/inference/digest/` to `tests/engine/orchestrator/worktree/scratch/digest/`. `ConventionInference` changes only its import (T9.21 removes the use).
- Each wave-1 test file builds its own sample repository, with no shared conftest, so that no two test-writers share a file.
- No README is owned for `src/hscaffold/model/engine/orchestrator/worktree/scratch/`: the README folders above it (`src/hscaffold/model/engine/orchestrator/`, `src/hscaffold/model/` and `src/hscaffold/`) are containers, left to the run. The same holds for `src/hscaffold/engine/` and `src/hscaffold/module/`.
- No dependency is added: `pyproject.toml` and `uv.lock` are not changed.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | 8 of 8 |
| 2 | [K09](#k09), [K11](#k11) | 2 of 2 |
| 3 | [K10](#k10) | 1 of 1 |
| 4 | [K12](#k12), [K15](#k15) | 2 of 2 |
| 5 | [K13](#k13), [K14](#k14) | 2 of 2 |
| 6 | [K16](#k16) | 1 of 1 |
| 7 | [K17](#k17) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the ScratchArea model and the ScratchKind enum | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K02](#k02) Tests of the scratch error family and SEAgentWriteRefused | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K03](#k03) Move the FolderDigest tests into the engine | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K04](#k04) Tests of ScratchHome: the locks, the folder beside the checkout and the sweep of leftovers | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K05](#k05) Tests of ThrowawayWorktree: a read-only call in a worktree beside the checkout | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K06](#k06) Tests of EmptyFolder: a kind with no tools runs in an empty throwaway folder | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K07](#k07) Tests of UnisolatedFolder: the digest check of a folder outside Git | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K08](#k08) Tests of ScratchChoice: which area a call gets | 🧪 test-writer | none | [K16](#k16) |
| 2 | [K09](#k09) The ScratchArea model, the ScratchKind enum and their exceptions | 🐍 implementer | [K01](#k01) | [K10](#k10) |
| 2 | [K11](#k11) Move FolderDigest into the engine and repoint ConventionInference | 🐍 implementer | [K03](#k03) | [K15](#k15), [K17](#k17) |
| 3 | [K10](#k10) The scratch error family and the ScratchSpace base | 🐍 implementer | [K02](#k02), [K09](#k09) | [K12](#k12), [K15](#k15), [K13](#k13), [K14](#k14) |
| 4 | [K12](#k12) ScratchHome: the locks, the folder beside the checkout and the sweep of leftovers | 🐍 implementer | [K04](#k04), [K10](#k10) | [K13](#k13), [K14](#k14) |
| 4 | [K15](#k15) UnisolatedFolder: the digest check of a read-only call outside Git | 🐍 implementer | [K07](#k07), [K10](#k10), [K11](#k11) | [K16](#k16) |
| 5 | [K13](#k13) ThrowawayWorktree: the read-only call's worktree, its diff check and its removal | 🐍 implementer | [K05](#k05), [K10](#k10), [K12](#k12) | [K16](#k16) |
| 5 | [K14](#k14) EmptyFolder: the empty throwaway folder of a kind with no tools | 🐍 implementer | [K06](#k06), [K10](#k10), [K12](#k12) | [K16](#k16) |
| 6 | [K16](#k16) ScratchChoice: the area a one-off call gets | 🐍 implementer | [K08](#k08), [K13](#k13), [K14](#k14), [K15](#k15) | [K17](#k17) |
| 7 | [K17](#k17) Update the READMEs of the orchestrator and of the adoption module | 📝 doc-writer | [K11](#k11), [K16](#k16) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the ScratchArea model and the ScratchKind enum"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the scratch error family and SEAgentWriteRefused"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Move the FolderDigest tests into the engine"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of ScratchHome: the locks, the folder beside the checkout and the sweep of leftovers"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of ThrowawayWorktree: a read-only call in a worktree beside the checkout"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of EmptyFolder: a kind with no tools runs in an empty throwaway folder"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of UnisolatedFolder: the digest check of a folder outside Git"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of ScratchChoice: which area a call gets"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K09["K09 · 🐍 implementer<br/>The ScratchArea model, the ScratchKind enum and their exceptions"]:::implementer
    K11["K11 · 🐍 implementer<br/>Move FolderDigest into the engine and repoint ConventionInference"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K10["K10 · 🐍 implementer<br/>The scratch error family and the ScratchSpace base"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K12["K12 · 🐍 implementer<br/>ScratchHome: the locks, the folder beside the checkout and the sweep of leftovers"]:::implementer
    K15["K15 · 🐍 implementer<br/>UnisolatedFolder: the digest check of a read-only call outside Git"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K13["K13 · 🐍 implementer<br/>ThrowawayWorktree: the read-only call's worktree, its diff check and its removal"]:::implementer
    K14["K14 · 🐍 implementer<br/>EmptyFolder: the empty throwaway folder of a kind with no tools"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K16["K16 · 🐍 implementer<br/>ScratchChoice: the area a one-off call gets"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K17["K17 · 📝 doc-writer<br/>Update the READMEs of the orchestrator and of the adoption module"]:::doc_writer
  end
  K01 --> K09
  K03 --> K11
  K02 --> K10
  K09 --> K10
  K04 --> K12
  K10 --> K12
  K07 --> K15
  K10 --> K15
  K11 --> K15
  K05 --> K13
  K10 --> K13
  K12 --> K13
  K06 --> K14
  K10 --> K14
  K12 --> K14
  K08 --> K16
  K13 --> K16
  K14 --> K16
  K15 --> K16
  K11 --> K17
  K16 --> K17
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the ScratchArea model and the ScratchKind enum

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/model/engine/orchestrator/worktree/scratch/test_scratch.py`
- `tests/model/engine/orchestrator/worktree/scratch/test_enums.py`

**Done when:** Both files hold one `Test<Subject>` class each, `uv run ruff check tests/model/engine/orchestrator/worktree/scratch` passes, and once K09 is integrated `uv run pytest tests/model/engine/orchestrator/worktree/scratch -n 2` passes.

**Brief:**

Write the tests of the model that describes one throwaway area of a read-only agent call, before the code exists, against the interface pinned below.

Specifications: REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), criteria 1, 5 and 6: an area is a throwaway worktree, an empty throwaway folder, or the project folder itself checked by digests. I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md): the `worktree` an agent works in. Layout: docs/specs/03-technical/repository-layout.md.

What to write:
- `tests/model/engine/orchestrator/worktree/scratch/test_scratch.py`: one class `TestScratchArea` with the six model tests of AGENT.md (Tests): `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. Add sentence-named tests, using `pytest.mark.parametrize` where they apply, for these cases:
  - a relative root or workdir is refused;
  - a workdir outside the root is `SEScratchAreaWorkdirOutsideRoot`;
  - a `worktree` kind with no `base_tree`, and an `empty` or `in-place` kind with one, are each `SEScratchAreaBaseTreeMismatch`;
  - a bad object id is `SEScratchAreaInvalidBaseTree`;
  - an upper-case id is lower-cased;
  - the keys are kebab-case (`base-tree`) both when read and when written;
  - a path with spaces and non-ASCII letters is kept.
  Assert the specific exception every time.
- `tests/model/engine/orchestrator/worktree/scratch/test_enums.py`: one class `TestEnums`. It checks the three members and their kebab-case values, and that the values are unique.

Read `tests/model/engine/orchestrator/worktree/` (the tests of the `Worktree` model) for the style. There are no `__init__.py`, docstrings or banners in the tests.

Interface (the tests and the code meet on it): Module `hscaffold.model.engine.orchestrator.worktree.scratch.enums` (src/hscaffold/model/engine/orchestrator/worktree/scratch/enums.py):
- `@unique class ScratchKind(StrEnum)`, with these members:
  - `EMPTY = "empty"`: an empty throwaway folder, for a kind with no tools.
  - `IN_PLACE = "in-place"`: the project folder itself, outside Git, checked by digests.
  - `WORKTREE = "worktree"`: a throwaway worktree beside the main checkout.

Module `hscaffold.model.engine.orchestrator.worktree.scratch.scratch` (src/hscaffold/model/engine/orchestrator/worktree/scratch/scratch.py):
- `class ScratchArea(BaseModel)`, the one throwaway area of a read-only agent call.
  - `model_config = ConfigDict(extra="forbid", frozen=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`
  - `OBJECT_ID_PATTERN: ClassVar[str] = r"[0-9a-f]{40}|[0-9a-f]{64}"`
  - Fields:
    - `kind: ScratchKind`: required, key `kind`.
    - `root: Path`: required, absolute, key `root`. The throwaway worktree, the empty folder, or the project folder in place.
    - `workdir: Path`: required, absolute, key `workdir`. The folder the agent works in, the root or a folder below it.
    - `base_tree: Optional[str] = None`: key `base-tree`. The Git tree the worktree was made with.
  - Validators, all `@field_validator(..., mode="before")` with no `@classmethod`:
    - `validate_kind(cls, value: Union[ScratchKind, JsonValue]) -> ScratchKind`: accepts a `ScratchKind` or its value, stripped. Anything else raises `SEScratchAreaInvalidKind`.
    - `validate_root(cls, value: Union[Path, JsonValue]) -> str`: accepts a non-empty str or Path that is absolute once stripped and returns it as a str. Anything else raises `SEScratchAreaInvalidRoot`.
    - `validate_workdir(cls, value: Union[Path, JsonValue]) -> str`: the same rule, raising `SEScratchAreaInvalidWorkdir`.
    - `validate_base_tree(cls, value: Optional[JsonValue]) -> Optional[str]`: `None` gives `None`. A str that matches `OBJECT_ID_PATTERN` once stripped and lower-cased is returned lower-cased. Anything else, the empty string included, raises `SEScratchAreaInvalidBaseTree`.
  - `@model_validator(mode="after") validate_area(self) -> ScratchArea`:
    - A workdir that is neither the root nor below it (`Path.is_relative_to`) raises `SEScratchAreaWorkdirOutsideRoot`.
    - A `base_tree` that is set while the kind is not `WORKTREE`, or missing while it is, raises `SEScratchAreaBaseTreeMismatch`.

Package `hscaffold.model.engine.orchestrator.worktree.scratch.exception`:
- Its `__init__.py` re-exports every exception in a sorted `__all__`.
- They are defined in `scratch_area_exceptions.py`. `SEInvalidScratchAreaException(SEInvalidModelException)` comes first, imported from `hscaffold.core.exception`, then, each subclassing it and built with `(cause: str, action: str)`: `SEScratchAreaBaseTreeMismatch`, `SEScratchAreaInvalidBaseTree`, `SEScratchAreaInvalidKind`, `SEScratchAreaInvalidRoot`, `SEScratchAreaInvalidWorkdir` and `SEScratchAreaWorkdirOutsideRoot`.

### <a id="k02"></a>K02: Tests of the scratch error family and SEAgentWriteRefused

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/worktree/scratch/exception/test_scratch_errors.py`

**Done when:** The file holds one `TestScratchErrors` class, `uv run ruff check tests/engine/orchestrator/worktree/scratch/exception` passes, and once K10 is integrated `uv run pytest tests/engine/orchestrator/worktree/scratch/exception -n 2` passes.

**Brief:**

Write the tests of the error family that a throwaway area raises, before the code exists, against the interface pinned below.

Specifications: REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), criterion 3: the refusal names the first path and the number of paths. I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md): `SEAgentWriteRefused` is raised when "a read-only agent changed its throwaway worktree", is not retried, and nothing reaches the project. D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md.

What to write: `tests/engine/orchestrator/worktree/scratch/exception/test_scratch_errors.py`, with one class `TestScratchErrors`. It checks that:
- every error subclasses `SEScratchError`, which subclasses `SEError`, and has `EXIT_CODE == ExitCode.FAILURE`;
- `SEAgentWriteRefused(paths, cause, action)` keeps `paths` as a new list, in the order given, and keeps its `cause` and `action` stripped;
- the package's `__all__` is sorted and holds the four names;
- every error is imported from the package `hscaffold.engine.orchestrator.worktree.scratch.exception`.

The abstract base `ScratchSpace` is pinned below too, because its implementer (K10) writes both. It is tested through its subclasses in K05, K06 and K07, so write no test class for it here: one class per test file. Read `tests/engine/orchestrator/worktree/` and an existing errors test such as `tests/module/adoption/inference/exception/test_inference_errors.py` for the style.

Interface (the tests and the code meet on it): Package `hscaffold.engine.orchestrator.worktree.scratch.exception` (src/hscaffold/engine/orchestrator/worktree/scratch/exception/__init__.py):
- It re-exports a sorted `__all__ = ["SEAgentWriteRefused", "SEScratchError", "SEScratchFolderOutsideError", "SEScratchUnavailableError"]`.
- They are defined in `scratch_errors.py`, the base first:
  - `class SEScratchError(SEError)`, with `SEError` from `hscaffold.core.exception`. `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE`, with `ExitCode` from `hscaffold.core.exception.enums`. The base of every error raised while a one-off call prepares, verifies or disposes of its throwaway area.
  - `class SEAgentWriteRefused(SEScratchError)`, with `EXIT_CODE = ExitCode.FAILURE`. Raised when a read-only agent changed its throwaway area.
    - `def __init__(self, paths: Sequence[str], cause: str, action: str) -> None` calls `super().__init__(cause, action)` and sets `self.paths: List[str] = list(paths)`, the relative POSIX paths that changed, in sorted order.
  - `class SEScratchFolderOutsideError(SEScratchError)`, with `EXIT_CODE = ExitCode.FAILURE`, built with `(cause: str, action: str)`. Raised when the folder named for the agent is not inside the project.
  - `class SEScratchUnavailableError(SEScratchError)`, with `EXIT_CODE = ExitCode.FAILURE`, built with `(cause: str, action: str)`. Raised when the throwaway area cannot be made, or is verified before it is prepared.

Module `hscaffold.engine.orchestrator.worktree.scratch.scratch` (src/hscaffold/engine/orchestrator/worktree/scratch/scratch.py):
- `class ScratchSpace(ABC)`, the throwaway area one read-only agent call works in.
  - `def __init__(self, project: Path, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None` sets these attributes:
    - `project: Path`: `project.resolve()`.
    - `folder: Optional[Path]`: as given, relative to the project or absolute inside it. `None` means the project itself.
    - `area: Optional[ScratchArea] = None`: set by `prepare()`. `ScratchArea` is from `hscaffold.model.engine.orchestrator.worktree.scratch.scratch`.
    - `logger`: `logger if logger else getLogger(__name__)`.
  - Internal helpers, sync:
    - `_folder_part(self) -> Path`: the folder relative to the project, `Path(".")` when `folder` is `None`. It raises `SEScratchFolderOutsideError` when an absolute folder is not below the project, or when a relative one leaves it with `..`.
    - `_refuse(self, paths: Sequence[str]) -> None`: logs at ERROR and always raises `SEAgentWriteRefused(paths, cause, action)`.
      - The cause holds the number of paths and the first path, for example `A read-only agent changed 2 paths of its throwaway area, the first 'notes.txt'.`.
      - The action says that nothing was copied to the project and to check the agent's tools.
  - Publicly exposed, all abstract and async:
    - `async def prepare(self) -> ScratchArea`: makes the area, sets `area` and returns it.
    - `async def verify(self) -> None`: refuses any change since `prepare()` through `_refuse`. It raises `SEScratchUnavailableError` when called before `prepare()`.
    - `async def dispose(self) -> None`: removes what `prepare()` made. It is safe after a failed or partial `prepare()` and safe to call twice.

### <a id="k03"></a>K03: Move the FolderDigest tests into the engine

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/worktree/scratch/digest/test_digest.py`
- `tests/module/adoption/inference/digest/test_digest.py`

**Done when:** `tests/module/adoption/inference/digest/test_digest.py` is deleted, the new file holds one test class importing `hscaffold.engine.orchestrator.worktree.scratch.digest.digest`, `uv run ruff check tests/engine/orchestrator/worktree/scratch/digest` passes, and once K11 is integrated `uv run pytest tests/engine/orchestrator/worktree/scratch/digest -n 2` passes.

**Brief:**

`FolderDigest` moves from `hscaffold.module.adoption.inference.digest.digest` into the engine, at `hscaffold.engine.orchestrator.worktree.scratch.digest.digest`, unchanged (REQ-T06-23 criterion 6: a folder outside Git keeps today's check, a record of every file's digest before and after the run; BR-F2-06: the folder is checked unchanged after its run).

Specifications:
- REQ-T06-23: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md
- BR-F2-06: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md
- UC-F2-05: docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md

What to do:
- Move `tests/module/adoption/inference/digest/test_digest.py` to `tests/engine/orchestrator/worktree/scratch/digest/test_digest.py`, keeping its tests and its one `Test<Subject>` class, and change its import to the new module path.
- Delete the old file, so that `tests/module/adoption/inference/digest/` no longer exists.
- Add one test that a path with spaces and non-ASCII letters is digested, then reported when it changes (REQ-T06-23 criterion 9).

The tests keep their names and stay platform-neutral (Windows, macOS, Linux: docs/specs/05-non-functional/platforms.md).

Interface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.worktree.scratch.digest.digest` (src/hscaffold/engine/orchestrator/worktree/scratch/digest/digest.py), moved unchanged from `hscaffold.module.adoption.inference.digest.digest`, which no longer exists:
- `class FolderDigest`, the digests of every file of one folder, taken before and after a run.
  - `def __init__(self, root: Path, logger: Optional[Logger] = None) -> None` sets the attributes `root: Path` and `logger: Logger`.
  - `def snapshot(self) -> List[FileDigest]`: the sha256 of every file under `root`, `.git` included, sorted by the path relative to `root` with `/`.
    - A symlink is never followed: its target text is digested.
    - A pipe or a socket is never opened: its file type is digested.
    - It raises `OSError` when a folder cannot be listed or a file cannot be read, and `SEFileDigestInvalidPath` when a file name holds a backslash.
  - `def changed(self, before: Sequence[FileDigest], after: Sequence[FileDigest]) -> List[str]`: the sorted paths added, removed or with another digest. It logs at WARNING when there are any, and at DEBUG otherwise.
- `FileDigest` stays in `hscaffold.model.module.adoption.inference.digest.digest`, unchanged: fields `path: str` and `sha256: str`, frozen. Its exceptions, among them `SEFileDigestInvalidPath`, are in `hscaffold.model.module.adoption.inference.digest.exception`.
- `ConventionInference` (`hscaffold.module.adoption.inference.inference.inference`) imports `FolderDigest` from the new path, and its behaviour does not change.

### <a id="k04"></a>K04: Tests of ScratchHome: the locks, the folder beside the checkout and the sweep of leftovers

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/worktree/scratch/home/test_home.py`

**Done when:** The file holds one `TestScratchHome` class with every case above, `uv run ruff check tests/engine/orchestrator/worktree/scratch/home` passes, and once K12 is integrated `uv run pytest tests/engine/orchestrator/worktree/scratch/home -n 2` passes.

**Brief:**

Write the tests of `ScratchHome`, the folder beside the main checkout that holds the throwaway areas, against the interface pinned below. The class holds their locks and removes the leftovers of a killed command.

Specifications:
- REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), criterion 4: "a worktree left by a killed command is removed by the next call, so that `git worktree list` shows none of them afterwards". Criterion 9: paths with spaces and non-ASCII letters.
- REQ-T06-04 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md): beside the main checkout, never in a temporary folder of the system.
- NFR-REL-08 (docs/specs/05-non-functional/reliability-and-repeatability.md): a later run removes what a killed one left.
- Platforms: docs/specs/05-non-functional/platforms.md.

What to write: `tests/engine/orchestrator/worktree/scratch/home/test_home.py`, with one class `TestScratchHome`. It builds its own sample Git repository in `tmp_path`, in a folder whose name holds a space and a non-ASCII letter (for example `my project é`): `git init`, a local user name and email, one commit. Do it in private helper methods of the class or in fixtures of the same file, never in a shared conftest. Run every coroutine through `asyncio.run`, never as an async test. Cases:
- `path` is `<parent>/.<checkout name>-hscaffold` and is not below `tempfile.gettempdir()` relative to the checkout: it sits in the checkout's parent.
- `new_task()` matches `[A-Za-z0-9][A-Za-z0-9._-]*`, starts with the PID, and differs between two calls.
- `entry_path` and `lock_path` are named `scratch-<task>` and `scratch-<task>.lock` in `path`.
- `hold` then `free` leaves no lock file, and `free` twice is safe.
- `sweep` keeps an entry whose lock this test holds through another `ScratchHome`, and returns 0.
- A worktree made with `home.worktrees.create(task)` and no lock file at all is removed by `sweep`. Afterwards `git worktree list --porcelain` names nothing under `path`.
- A killed command: start a child process with `subprocess.Popen([sys.executable, "-c", code])`. Its code builds a `ScratchHome` on the checkout, holds a task's lock, creates the worktree through `asyncio.run(home.worktrees.create(task))`, prints `ready` and sleeps. Kill it with `.kill()` once it printed `ready`, then wait for it. The next `sweep()` removes its worktree and lock file and returns 1. `git worktree list` then shows none, and a second `sweep()` returns 0.
- `sweep` never removes a worktree of a ticket, for example one made with `WorktreeFolder(checkout, "T1.01").create("K01")`.
- `sweep` on a plain folder outside Git removes an orphan `scratch-<task>` folder and raises nothing.
Read `tests/engine/orchestrator/worktree/test_worktree.py` for how the existing worktree tests set up Git.

Interface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.worktree.scratch.home.home` (src/hscaffold/engine/orchestrator/worktree/scratch/home/home.py):
- `class ScratchHome`, the folder beside the main checkout that holds the throwaway areas of one-off calls, with their locks.
  - `TICKET: ClassVar[str] = "scratch"`: the reserved ticket name given to `WorktreeFolder`.
  - `LOCK_SUFFIX: ClassVar[str] = ".lock"`
  - `def __init__(self, root: Path, logger: Optional[Logger] = None) -> None` sets these attributes:
    - `root: Path`: `root.resolve()`, the main checkout, or the project folder outside Git.
    - `worktrees: WorktreeFolder`: `WorktreeFolder(root, TICKET)`, from `hscaffold.engine.orchestrator.worktree.worktree`.
    - `git: GitProcess`: from `hscaffold.core.git.process.process`.
    - `tree: FileTree`: from `hscaffold.core.file.tree.tree`.
    - `logger`.
  - Publicly exposed, sync:
    - `@property path -> Path`: `self.worktrees.path`, that is `root.parent / f".{root.name}-hscaffold"`. It is never in the system's temporary folder relative to the checkout.
    - `def new_task(self) -> str`: `f"{os.getpid()}-{secrets.token_hex(4)}"`.
    - `def entry_path(self, task: str) -> Path`: `self.worktrees.worktree_path(task)`, that is `path / f"scratch-{task}"`.
    - `def lock_path(self, task: str) -> Path`: `path / f"scratch-{task}.lock"`.
    - `def hold(self, task: str) -> FileLock`: creates `path` and the lock file and takes the lock with `FileLock.try_acquire()`, with `FileLock` from `hscaffold.core.file.lock.lock`. It returns the held lock, and raises `SEScratchUnavailableError` (from `hscaffold.engine.orchestrator.worktree.scratch.exception`) when `try_acquire()` is `False` or raises `SELockUnavailableError`.
    - `def free(self, task: str, lock: FileLock) -> None`: releases the lock, deletes its file and removes `path` when it is empty. It is safe twice and never raises `OSError`.
  - Publicly exposed, async:
    - `async def sweep(self) -> int`: removes every leftover area. An entry folder `scratch-<task>` under `path` is a leftover when its lock file is missing, or when its lock can be taken (its holder ended, even killed).
      - For each leftover, in this order: `git worktree remove --force <entry>` through `GitProcess.probe` in `root`, then the folder through `FileTree` if it is still there, then its lock file, the lock released first.
      - A lock file with no entry, whose lock can be taken, is deleted.
      - Then it runs `git worktree prune` through `probe`.
      - An entry whose lock another holder keeps is never touched, nor any folder that does not start with `scratch-`.
      - A Git failure (`SEGitError`, Git missing, or not a Git checkout) is logged at WARNING and never raised.
      - It returns the number of entries removed. A second call returns 0.

### <a id="k05"></a>K05: Tests of ThrowawayWorktree: a read-only call in a worktree beside the checkout

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/worktree/scratch/tree/test_tree.py`

**Done when:** The file holds one `TestThrowawayWorktree` class with every case above, `uv run ruff check tests/engine/orchestrator/worktree/scratch/tree` passes, and once K13 is integrated `uv run pytest tests/engine/orchestrator/worktree/scratch/tree -n 2` passes.

**Brief:**

Write the tests of `ThrowawayWorktree`, the throwaway worktree that a read-only agent call works in, against the interface pinned below. Use a stand-in agent: the test itself reads or writes files in `area.workdir` between `prepare()` and `verify()`.

Specifications:
- REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), criteria 1 to 4 and 9, and its Tests section:
  - a read-only stand-in reads a changed file and answers;
  - another one writes a file and is refused, the project unchanged;
  - a call that ends leaves no worktree.
- REQ-T06-04 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md): the worktree is made as the waves make theirs, beside the main checkout.
- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md.
- I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md): `SEAgentWriteRefused`.
- NFR-REL-08: docs/specs/05-non-functional/reliability-and-repeatability.md.
- Platforms: docs/specs/05-non-functional/platforms.md.

What to write: `tests/engine/orchestrator/worktree/scratch/tree/test_tree.py`, with one class `TestThrowawayWorktree`. It builds its own sample repository in `tmp_path`, in a folder whose name holds a space and a non-ASCII letter: commit `README.md`, `qa/plan.md` and `.gitignore` (ignoring `*.log`). Then leave uncommitted work: `README.md` modified, `qa/plan.md` deleted from the index or modified, and an untracked `notes.txt`. Do it in private helper methods or fixtures of this file only, and run every coroutine through `asyncio.run`. Cases:
1. `prepare()` returns a `ScratchArea` whose `kind` is `WORKTREE`, whose `root` is in `<parent>/.<checkout name>-hscaffold/` with a name starting `scratch-`, and whose `base_tree` is set. `workdir == root`. The modified `README.md` and the untracked `notes.txt` read in the worktree as in the checkout (criterion 1).
2. With `folder=Path("qa")`, and with the absolute `checkout / "qa"`, `workdir == root / "qa"`. A project given as `checkout / "qa"` with no folder gives `root / "qa"` too (criterion 2).
3. A folder outside the project (`Path("..")`, or an absolute path elsewhere) raises `SEScratchFolderOutsideError`.
4. A file added, a file changed, a file removed and an ignored `debug.log` added each make `verify()` raise `SEAgentWriteRefused`. Use parametrize. `error.paths` names the path, `error.cause` holds the first path and the count, and the checkout's files are byte for byte unchanged (criterion 3).
5. Two changes give `len(error.paths) == 2`, sorted.
6. A stand-in that only reads passes `verify()`.
7. After `dispose()`, whether `verify()` passed or raised, the worktree folder is gone and `git worktree list --porcelain` names nothing under the hscaffold folder. `dispose()` twice is safe (criterion 4).
8. `dispose()` without `prepare()` is safe, and `verify()` without `prepare()` raises `SEScratchUnavailableError`.
9. A project that is not in Git makes `prepare()` raise `SEScratchUnavailableError` and leaves nothing behind.
10. A leftover `scratch-*` worktree with no lock, made beforehand through `ScratchHome(checkout).worktrees.create(...)`, is removed by the next `prepare()` (criterion 4).
Read `tests/engine/orchestrator/worktree/test_worktree.py` for how the existing worktree tests set up Git.

Interface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.worktree.scratch.tree.tree` (src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py):
- `class ThrowawayWorktree(ScratchSpace)`, with `ScratchSpace` from `hscaffold.engine.orchestrator.worktree.scratch.scratch`. The throwaway worktree a read-only agent call works in, beside the main checkout.
  - `def __init__(self, project: Path, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None` calls `super().__init__(project, folder)` with no logger, stores its own logger, and sets these attributes:
    - `checkout: Optional[Path] = None`
    - `home: Optional[ScratchHome] = None`, with `ScratchHome` from `hscaffold.engine.orchestrator.worktree.scratch.home.home`.
    - `task: Optional[str] = None`
    - `lock: Optional[FileLock] = None`
    - `worktree: Optional[Worktree] = None`, with `Worktree` from `hscaffold.model.engine.orchestrator.worktree.worktree`.
    - `git: GitProcess`
  - `async def prepare(self) -> ScratchArea`:
    1. Finds the main checkout with `git rev-parse --show-toplevel` in `project`.
    2. Builds `ScratchHome(checkout)` and awaits `sweep()`.
    3. Takes `task = home.new_task()` and `lock = home.hold(task)`.
    4. Creates the worktree with `await home.worktrees.create(task)`: detached at HEAD, with the tracked changes and the untracked, not ignored, files of the checkout copied and staged.
    5. Sets and returns `area = ScratchArea(kind=ScratchKind.WORKTREE, root=worktree.path, workdir=worktree.path / project.relative_to(checkout) / self._folder_part(), base_tree=worktree.base_tree)`.
    - It raises:
      - `SEScratchFolderOutsideError`: the folder is outside the project.
      - `SEScratchUnavailableError`: the project is not in a Git checkout, Git fails (`SEGitError`) or a file cannot be copied (`OSError`), raised from the cause. The same error is raised when the workdir does not exist in the worktree, for example an ignored folder.
    - On any failure it leaves no worktree and no lock behind.
  - `async def verify(self) -> None`: runs `git add -A` in the worktree, then collects the paths of `git diff --cached --name-only -z --no-renames <base_tree>` and of the ignored files `git ls-files --others --ignored --exclude-standard -z`, relative POSIX paths to the worktree, sorted and unique. When there are any it calls `_refuse(paths)`, which raises `SEAgentWriteRefused` with `paths` set, the cause naming the first path and the number of paths. It raises `SEScratchUnavailableError` before `prepare()`. Nothing is ever copied back to the project.
  - `async def dispose(self) -> None`: removes the worktree through `home.worktrees.remove(worktree)` and frees the lock through `home.free(task, lock)`. It is safe after a failed or partial `prepare()`, without `prepare()`, and twice. Afterwards `git worktree list` names no `scratch-` worktree of this call.
- Inherited from `ScratchSpace` (`hscaffold.engine.orchestrator.worktree.scratch.scratch`):
  - The attributes `project` (resolved), `folder` and `area: Optional[ScratchArea]`.
  - `_folder_part(self) -> Path`, which raises `SEScratchFolderOutsideError`.
  - `_refuse(self, paths: Sequence[str]) -> None`, which always raises `SEAgentWriteRefused`.
- Errors, all from `hscaffold.engine.orchestrator.worktree.scratch.exception`:
  - `SEAgentWriteRefused(paths: Sequence[str], cause: str, action: str)`, with the attribute `paths: List[str]`.
  - `SEScratchFolderOutsideError` and `SEScratchUnavailableError`, built with `(cause, action)`.
  - All three subclass `SEScratchError(SEError)`.
- Models: `ScratchArea`, with the fields `kind`, `root`, `workdir` and `base_tree`, is from `hscaffold.model.engine.orchestrator.worktree.scratch.scratch`, and `ScratchKind` (`EMPTY`, `IN_PLACE`, `WORKTREE`) from `hscaffold.model.engine.orchestrator.worktree.scratch.enums`.

### <a id="k06"></a>K06: Tests of EmptyFolder: a kind with no tools runs in an empty throwaway folder

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/worktree/scratch/empty/test_empty.py`

**Done when:** The file holds one `TestEmptyFolder` class with every case above, `uv run ruff check tests/engine/orchestrator/worktree/scratch/empty` passes, and once K14 is integrated `uv run pytest tests/engine/orchestrator/worktree/scratch/empty -n 2` passes.

**Brief:**

Write the tests of `EmptyFolder`, the empty throwaway folder an agent of a kind with no tools works in, against the interface pinned below. Use a stand-in agent: the test writes into `area.workdir` or leaves it alone.

Specifications:
- REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), criterion 5: "the agent works in an empty throwaway folder beside the main checkout... a file found in it after the run refuses the answer in the same way, and the folder is removed in the same way". Also criteria 4 and 9.
- REQ-T06-21 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md): a kind's tools are `none`, `read-only` or `editing`.
- I-T06-01: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md
- Platforms: docs/specs/05-non-functional/platforms.md.

What to write: `tests/engine/orchestrator/worktree/scratch/empty/test_empty.py`, with one class `TestEmptyFolder`. Build the sample Git repository or plain folder in `tmp_path` yourself, in this file only, in a folder whose name holds a space and a non-ASCII letter. Run every coroutine through `asyncio.run`. Cases:
- In a Git checkout, `prepare()` returns `kind == ScratchKind.EMPTY`, `root == workdir`, `base_tree is None`, and an empty, existing root in `<checkout parent>/.<checkout name>-hscaffold/`, named `scratch-...`. A project given as a subfolder of the checkout still puts the folder beside the main checkout.
- In a plain folder outside Git, the root is in `<folder parent>/.<folder name>-hscaffold/`.
- A `folder` argument is ignored: the workdir is the empty root.
- A file, or a sub-folder, written in the workdir makes `verify()` raise `SEAgentWriteRefused` naming it. The project is unchanged.
- An untouched folder passes `verify()`.
- `dispose()` removes the folder and its lock file, whether `verify()` passed or raised. It is safe twice and safe without `prepare()`.
- `verify()` before `prepare()` raises `SEScratchUnavailableError`.
- A leftover `scratch-*` folder with no lock is removed by the next `prepare()`.

Interface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.worktree.scratch.empty.empty` (src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py):
- `class EmptyFolder(ScratchSpace)`, with `ScratchSpace` from `hscaffold.engine.orchestrator.worktree.scratch.scratch`. The empty throwaway folder an agent of a kind with no tools works in.
  - `def __init__(self, project: Path, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None` calls `super().__init__(project, folder)` with no logger and stores its own logger. The folder is ignored, since the agent reads nothing of the project. It sets these attributes:
    - `home: Optional[ScratchHome] = None`, with `ScratchHome` from `hscaffold.engine.orchestrator.worktree.scratch.home.home`.
    - `task: Optional[str] = None`
    - `lock: Optional[FileLock] = None`
    - `git: GitProcess`
  - `async def prepare(self) -> ScratchArea`:
    1. Takes as root the output of `git rev-parse --show-toplevel` in `project` when it exits 0 (through `GitProcess.probe`, then `call`), else `project`, Git missing included.
    2. Builds `ScratchHome(root)` and awaits `sweep()`.
    3. Takes `task = home.new_task()` and `lock = home.hold(task)`, then makes the empty folder `home.entry_path(task)`.
    4. Sets and returns `area = ScratchArea(kind=ScratchKind.EMPTY, root=entry, workdir=entry, base_tree=None)`.
    - It raises `SEScratchUnavailableError` when the folder cannot be made (`OSError`) or the lock cannot be taken, leaving nothing behind.
  - `async def verify(self) -> None`: every file or folder found below the folder, as relative POSIX paths, sorted, goes to `_refuse(paths)`, which raises `SEAgentWriteRefused`. It raises `SEScratchUnavailableError` before `prepare()`.
  - `async def dispose(self) -> None`: removes the folder through `FileTree` and frees the lock through `home.free(task, lock)`. It is safe after a failed or partial `prepare()`, without `prepare()`, and twice.
- Inherited from `ScratchSpace`:
  - The attributes `project` (resolved), `folder` and `area: Optional[ScratchArea]`.
  - `_folder_part(self) -> Path` and `_refuse(self, paths: Sequence[str]) -> None`.
- Errors, from `hscaffold.engine.orchestrator.worktree.scratch.exception`:
  - `SEAgentWriteRefused(paths, cause, action)`, with the attribute `paths: List[str]`, its cause naming the first path and the number of paths.
  - `SEScratchUnavailableError(cause, action)`.
- Models: `ScratchArea` is from `hscaffold.model.engine.orchestrator.worktree.scratch.scratch`, and `ScratchKind` from `hscaffold.model.engine.orchestrator.worktree.scratch.enums`.

### <a id="k07"></a>K07: Tests of UnisolatedFolder: the digest check of a folder outside Git

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/worktree/scratch/unisolated/test_unisolated.py`

**Done when:** The file holds one `TestUnisolatedFolder` class with every case above, `uv run ruff check tests/engine/orchestrator/worktree/scratch/unisolated` passes, and once K15 is integrated `uv run pytest tests/engine/orchestrator/worktree/scratch/unisolated -n 2` passes.

**Brief:**

Write the tests of `UnisolatedFolder`, against the interface pinned below. It is the read-only call in a folder that is not inside a Git checkout: the agent works in the project folder itself, a record of every file's digest before and after the run refuses any change, and a WARNING says that the run is not isolated.

Specifications:
- REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), criterion 6 and criterion 9.
- BR-F2-06: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md
- UC-F2-05: docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md
- I-T06-01: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md
- Platforms: docs/specs/05-non-functional/platforms.md.

What to write: `tests/engine/orchestrator/worktree/scratch/unisolated/test_unisolated.py`, with one class `TestUnisolatedFolder`. It uses a plain folder in `tmp_path`, never inside a Git checkout, whose name holds a space and a non-ASCII letter, with a few files and a sub-folder `qa/`. Run every coroutine through `asyncio.run`. Cases:
- `prepare()` returns `kind == ScratchKind.IN_PLACE`, `root == project` and `base_tree is None`. `workdir` is the project, or `project / "qa"` with `folder=Path("qa")`.
- `prepare()` logs a WARNING whose message holds `not isolated`. Use `caplog` at WARNING.
- A folder outside the project raises `SEScratchFolderOutsideError`.
- A file added, changed or removed between `prepare()` and `verify()` makes `verify()` raise `SEAgentWriteRefused` naming the path. Use parametrize. Two changes give two sorted paths.
- An untouched folder passes `verify()`.
- `dispose()` removes nothing of the project, and is safe twice and without `prepare()`.
- `verify()` before `prepare()` raises `SEScratchUnavailableError`.

Interface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.worktree.scratch.unisolated.unisolated` (src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py):
- `class UnisolatedFolder(ScratchSpace)`, with `ScratchSpace` from `hscaffold.engine.orchestrator.worktree.scratch.scratch`. A read-only call in a folder outside Git: the project folder itself, checked by the digests of its files before and after the run.
  - `def __init__(self, project: Path, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None` calls `super().__init__(project, folder)` with no logger, stores its own logger, and sets these attributes:
    - `digest: FolderDigest`: `FolderDigest(self.project)`, with `FolderDigest` from `hscaffold.engine.orchestrator.worktree.scratch.digest.digest`.
    - `before: List[FileDigest] = []`, with `FileDigest` from `hscaffold.model.module.adoption.inference.digest.digest`.
  - `async def prepare(self) -> ScratchArea`: logs at WARNING that the run in the project is not isolated, the message holding the words `not isolated`. It takes `before = digest.snapshot()` of the whole project, then sets and returns `area = ScratchArea(kind=ScratchKind.IN_PLACE, root=project, workdir=project / self._folder_part(), base_tree=None)`. It raises `SEScratchFolderOutsideError` when the folder is outside the project, and `SEScratchUnavailableError`, from the cause, when the project cannot be digested (`OSError`, `SEFileDigestInvalidPath`).
  - `async def verify(self) -> None`: `changed = digest.changed(before, digest.snapshot())`. When any path changed it calls `_refuse(changed)`, which raises `SEAgentWriteRefused`. It raises `SEScratchUnavailableError` before `prepare()`, or when the second snapshot cannot be taken.
  - `async def dispose(self) -> None`: removes nothing, since the project is the caller's, and clears `before`. It is safe without `prepare()` and twice.
- Inherited from `ScratchSpace`:
  - The attributes `project` (resolved), `folder` and `area: Optional[ScratchArea]`.
  - `_folder_part(self) -> Path`, which raises `SEScratchFolderOutsideError`.
  - `_refuse(self, paths: Sequence[str]) -> None`.
- Errors, from `hscaffold.engine.orchestrator.worktree.scratch.exception`:
  - `SEAgentWriteRefused(paths, cause, action)`, with the attribute `paths: List[str]`, its cause naming the first path and the number of paths.
  - `SEScratchFolderOutsideError` and `SEScratchUnavailableError`.
- Models: `ScratchArea` is from `hscaffold.model.engine.orchestrator.worktree.scratch.scratch`, and `ScratchKind` from `hscaffold.model.engine.orchestrator.worktree.scratch.enums`.

### <a id="k08"></a>K08: Tests of ScratchChoice: which area a call gets

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/worktree/scratch/choice/test_choice.py`

**Done when:** The file holds one `TestScratchChoice` class with the cases above, `uv run ruff check tests/engine/orchestrator/worktree/scratch/choice` passes, and once K16 is integrated `uv run pytest tests/engine/orchestrator/worktree/scratch/choice -n 2` passes.

**Brief:**

Write the tests of `ScratchChoice`, which gives a one-off call its throwaway area, against the interface pinned below:
- a kind with no tools gets an empty folder;
- a read-only kind gets a throwaway worktree when the project is in a Git checkout, and the in-place digest check otherwise.

Specifications:
- REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), criteria 1, 5 and 6.
- REQ-T06-21 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md): a kind's tools say which folder its agent works in.
- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md

What to write: `tests/engine/orchestrator/worktree/scratch/choice/test_choice.py`, with one class `TestScratchChoice`. Build the sample Git repository and the plain folder in `tmp_path` in this file only, and run every coroutine through `asyncio.run`. Cases:
- `for_no_tools(project)` returns an `EmptyFolder` whose `project` is the resolved project.
- `for_read_only(checkout)` returns a `ThrowawayWorktree`, and `for_read_only(checkout / "qa", Path("x"))` returns one too, keeping the folder.
- `for_read_only(plain_folder)` returns an `UnisolatedFolder`.
- `ScratchChoice(GitProcess(executable="git-missing-for-test"))` is not part of the interface: do not test a missing Git through a constructor argument.
- No area is prepared by the choice: no `.<name>-hscaffold` folder exists after it.

Interface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.worktree.scratch.choice.choice` (src/hscaffold/engine/orchestrator/worktree/scratch/choice/choice.py):
- `class ScratchChoice`, which gives a one-off agent call the throwaway area its kind's tools call for.
  - `def __init__(self, logger: Optional[Logger] = None) -> None` sets the attributes `git: GitProcess` (from `hscaffold.core.git.process.process`) and `logger`.
  - Publicly exposed, sync:
    - `def for_no_tools(self, project: Path) -> ScratchSpace`: returns `EmptyFolder(project)`, not prepared.
  - Publicly exposed, async:
    - `async def for_read_only(self, project: Path, folder: Optional[Path] = None) -> ScratchSpace`: returns `ThrowawayWorktree(project, folder)` when `git rev-parse --show-toplevel`, run through `GitProcess.probe` in `project`, exits 0. Otherwise it returns `UnisolatedFolder(project, folder)`. When Git is missing (`SEGitError` raised by `probe`), it logs at WARNING and returns an `UnisolatedFolder`. Nothing is prepared.
- The returned classes:
  - `ScratchSpace`: `hscaffold.engine.orchestrator.worktree.scratch.scratch`, abstract, with the attributes `project` (resolved), `folder` and `area`, and the async `prepare() -> ScratchArea`, `verify() -> None` and `dispose() -> None`.
  - `EmptyFolder`: `hscaffold.engine.orchestrator.worktree.scratch.empty.empty`.
  - `ThrowawayWorktree`: `hscaffold.engine.orchestrator.worktree.scratch.tree.tree`.
  - `UnisolatedFolder`: `hscaffold.engine.orchestrator.worktree.scratch.unisolated.unisolated`.
  - Each is built with `(project: Path, folder: Optional[Path] = None)` and no logger.

### <a id="k09"></a>K09: The ScratchArea model, the ScratchKind enum and their exceptions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/engine/orchestrator/worktree/scratch/__init__.py`
- `src/hscaffold/model/engine/orchestrator/worktree/scratch/enums.py`
- `src/hscaffold/model/engine/orchestrator/worktree/scratch/scratch.py`
- `src/hscaffold/model/engine/orchestrator/worktree/scratch/exception/__init__.py`
- `src/hscaffold/model/engine/orchestrator/worktree/scratch/exception/scratch_area_exceptions.py`

**Done when:** `uv run pytest tests/model/engine/orchestrator/worktree/scratch -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src` reports nothing for the new files.

**Brief:**

Create the Pydantic model of one throwaway area of a read-only agent call, its enum and its exceptions, as pinned below, so that K01's tests pass.

Specifications:
- REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), criteria 1, 5 and 6.
- I-T06-01: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md
- Repository layout (docs/specs/03-technical/repository-layout.md): models live in `model/<layer>/<folder>/<entity>/`.

Follow AGENT.md, "Pydantic models", "Exceptions" and "Messages":
- every field has a `Field(description=...)` and a `mode="before"` validator that raises its own exception, with no `@classmethod`;
- the model imports only `hscaffold.model` and `hscaffold.core.exception`, and never logs;
- the enum is `@unique`, and its members are listed under `Attributes:`;
- the exceptions are in one grouped file, the base first and the others sorted, re-exported by a sorted `__all__`.
Mirror `src/hscaffold/model/engine/orchestrator/worktree/worktree.py` (the `Worktree` model) for the kebab-case aliases and the path and object-id validators.

Interface (the tests and the code meet on it): Module `hscaffold.model.engine.orchestrator.worktree.scratch.enums` (src/hscaffold/model/engine/orchestrator/worktree/scratch/enums.py):
- `@unique class ScratchKind(StrEnum)`, with these members:
  - `EMPTY = "empty"`: an empty throwaway folder, for a kind with no tools.
  - `IN_PLACE = "in-place"`: the project folder itself, outside Git, checked by digests.
  - `WORKTREE = "worktree"`: a throwaway worktree beside the main checkout.

Module `hscaffold.model.engine.orchestrator.worktree.scratch.scratch` (src/hscaffold/model/engine/orchestrator/worktree/scratch/scratch.py):
- `class ScratchArea(BaseModel)`, the one throwaway area of a read-only agent call.
  - `model_config = ConfigDict(extra="forbid", frozen=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`
  - `OBJECT_ID_PATTERN: ClassVar[str] = r"[0-9a-f]{40}|[0-9a-f]{64}"`
  - Fields:
    - `kind: ScratchKind`: required, key `kind`.
    - `root: Path`: required, absolute, key `root`. The throwaway worktree, the empty folder, or the project folder in place.
    - `workdir: Path`: required, absolute, key `workdir`. The folder the agent works in, the root or a folder below it.
    - `base_tree: Optional[str] = None`: key `base-tree`. The Git tree the worktree was made with.
  - Validators, all `@field_validator(..., mode="before")` with no `@classmethod`:
    - `validate_kind(cls, value: Union[ScratchKind, JsonValue]) -> ScratchKind`: accepts a `ScratchKind` or its value, stripped. Anything else raises `SEScratchAreaInvalidKind`.
    - `validate_root(cls, value: Union[Path, JsonValue]) -> str`: accepts a non-empty str or Path that is absolute once stripped and returns it as a str. Anything else raises `SEScratchAreaInvalidRoot`.
    - `validate_workdir(cls, value: Union[Path, JsonValue]) -> str`: the same rule, raising `SEScratchAreaInvalidWorkdir`.
    - `validate_base_tree(cls, value: Optional[JsonValue]) -> Optional[str]`: `None` gives `None`. A str that matches `OBJECT_ID_PATTERN` once stripped and lower-cased is returned lower-cased. Anything else, the empty string included, raises `SEScratchAreaInvalidBaseTree`.
  - `@model_validator(mode="after") validate_area(self) -> ScratchArea`:
    - A workdir that is neither the root nor below it (`Path.is_relative_to`) raises `SEScratchAreaWorkdirOutsideRoot`.
    - A `base_tree` that is set while the kind is not `WORKTREE`, or missing while it is, raises `SEScratchAreaBaseTreeMismatch`.

Package `hscaffold.model.engine.orchestrator.worktree.scratch.exception`:
- Its `__init__.py` re-exports every exception in a sorted `__all__`.
- They are defined in `scratch_area_exceptions.py`. `SEInvalidScratchAreaException(SEInvalidModelException)` comes first, imported from `hscaffold.core.exception`, then, each subclassing it and built with `(cause: str, action: str)`: `SEScratchAreaBaseTreeMismatch`, `SEScratchAreaInvalidBaseTree`, `SEScratchAreaInvalidKind`, `SEScratchAreaInvalidRoot`, `SEScratchAreaInvalidWorkdir` and `SEScratchAreaWorkdirOutsideRoot`.

### <a id="k11"></a>K11: Move FolderDigest into the engine and repoint ConventionInference

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K15](#k15), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/worktree/scratch/digest/__init__.py`
- `src/hscaffold/engine/orchestrator/worktree/scratch/digest/digest.py`
- `src/hscaffold/module/adoption/inference/digest/__init__.py`
- `src/hscaffold/module/adoption/inference/digest/digest.py`
- `src/hscaffold/module/adoption/inference/inference/inference.py`

**Done when:** `uv run pytest tests/engine/orchestrator/worktree/scratch/digest -n 2`, `uv run pytest tests/module/adoption/inference -n 2` and `uv run pytest tests/convention -n 2` pass, and `src/hscaffold/module/adoption/inference/digest/` no longer exists.

**Brief:**

Move `FolderDigest`, unchanged, from `src/hscaffold/module/adoption/inference/digest/digest.py` to `src/hscaffold/engine/orchestrator/worktree/scratch/digest/digest.py`. REQ-T06-23 criterion 6 says the digest check is kept for a folder outside Git and moved into the engine, which the engine's throwaway areas use.

Specifications:
- REQ-T06-23: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md
- BR-F2-06: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md
- UC-F2-05: docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md
- Layers (D54, AGENT.md): the module layer may import the engine, never the reverse.

What to do:
- Create `src/hscaffold/engine/orchestrator/worktree/scratch/digest/__init__.py` (empty) and `digest.py`, holding the class as it is today.
- Delete both files of `src/hscaffold/module/adoption/inference/digest/`.
- In `src/hscaffold/module/adoption/inference/inference/inference.py`, change only the import of `FolderDigest` to the new path, and keep its behaviour: T9.21 removes this use later.
- `FileDigest` stays in `hscaffold.model.module.adoption.inference.digest.digest`. The `layer-imports` rule lets the engine import any `model` package, so do not move it.

The package `hscaffold.engine.orchestrator.worktree.scratch` itself (its `__init__.py`) belongs to K10, which may not be integrated yet. If it is missing when you run the tests, report it in `blocked_by` rather than creating it.

Interface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.worktree.scratch.digest.digest` (src/hscaffold/engine/orchestrator/worktree/scratch/digest/digest.py), moved unchanged from `hscaffold.module.adoption.inference.digest.digest`, which no longer exists:
- `class FolderDigest`, the digests of every file of one folder, taken before and after a run.
  - `def __init__(self, root: Path, logger: Optional[Logger] = None) -> None` sets the attributes `root: Path` and `logger: Logger`.
  - `def snapshot(self) -> List[FileDigest]`: the sha256 of every file under `root`, `.git` included, sorted by the path relative to `root` with `/`.
    - A symlink is never followed: its target text is digested.
    - A pipe or a socket is never opened: its file type is digested.
    - It raises `OSError` when a folder cannot be listed or a file cannot be read, and `SEFileDigestInvalidPath` when a file name holds a backslash.
  - `def changed(self, before: Sequence[FileDigest], after: Sequence[FileDigest]) -> List[str]`: the sorted paths added, removed or with another digest. It logs at WARNING when there are any, and at DEBUG otherwise.
- `FileDigest` stays in `hscaffold.model.module.adoption.inference.digest.digest`, unchanged: fields `path: str` and `sha256: str`, frozen. Its exceptions, among them `SEFileDigestInvalidPath`, are in `hscaffold.model.module.adoption.inference.digest.exception`.
- `ConventionInference` (`hscaffold.module.adoption.inference.inference.inference`) imports `FolderDigest` from the new path, and its behaviour does not change.

### <a id="k10"></a>K10: The scratch error family and the ScratchSpace base

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K09](#k09) | [K12](#k12), [K15](#k15), [K13](#k13), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/worktree/scratch/__init__.py`
- `src/hscaffold/engine/orchestrator/worktree/scratch/scratch.py`
- `src/hscaffold/engine/orchestrator/worktree/scratch/exception/__init__.py`
- `src/hscaffold/engine/orchestrator/worktree/scratch/exception/scratch_errors.py`

**Done when:** `uv run pytest tests/engine/orchestrator/worktree/scratch/exception -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src` reports nothing for the new files.

**Brief:**

Create the package `hscaffold.engine.orchestrator.worktree.scratch`, its error family with `SEAgentWriteRefused`, and the abstract base `ScratchSpace` that every throwaway area subclasses, as pinned below, so that K02's tests pass.

Specifications:
- REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), criteria 2 and 3: the refusal names the first path and the number of paths, and nothing is copied back.
- I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md): `SEAgentWriteRefused`, not retried.
- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md
- Repository layout: docs/specs/03-technical/repository-layout.md (the orchestrator's worktrees in `engine/orchestrator/worktree/`).

Follow AGENT.md:
- "Exceptions": one family per `<domain>_errors.py`, the base first, re-exported by a sorted `__all__`.
- "Messages": one sentence per line, the first ending with `# noqa: E501`.
- "Logging": ERROR just before the raise of `_refuse`, the logger stored by the class itself.
- The two banners, with the sync helpers before the async ones.
- Google docstrings.
Mirror `src/hscaffold/engine/orchestrator/worktree/exception/worktree_errors.py` and `src/hscaffold/module/adoption/inference/exception/inference_errors.py` (an error that carries its paths).

Interface (the tests and the code meet on it): Package `hscaffold.engine.orchestrator.worktree.scratch.exception` (src/hscaffold/engine/orchestrator/worktree/scratch/exception/__init__.py):
- It re-exports a sorted `__all__ = ["SEAgentWriteRefused", "SEScratchError", "SEScratchFolderOutsideError", "SEScratchUnavailableError"]`.
- They are defined in `scratch_errors.py`, the base first:
  - `class SEScratchError(SEError)`, with `SEError` from `hscaffold.core.exception`. `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE`, with `ExitCode` from `hscaffold.core.exception.enums`. The base of every error raised while a one-off call prepares, verifies or disposes of its throwaway area.
  - `class SEAgentWriteRefused(SEScratchError)`, with `EXIT_CODE = ExitCode.FAILURE`. Raised when a read-only agent changed its throwaway area.
    - `def __init__(self, paths: Sequence[str], cause: str, action: str) -> None` calls `super().__init__(cause, action)` and sets `self.paths: List[str] = list(paths)`, the relative POSIX paths that changed, in sorted order.
  - `class SEScratchFolderOutsideError(SEScratchError)`, with `EXIT_CODE = ExitCode.FAILURE`, built with `(cause: str, action: str)`. Raised when the folder named for the agent is not inside the project.
  - `class SEScratchUnavailableError(SEScratchError)`, with `EXIT_CODE = ExitCode.FAILURE`, built with `(cause: str, action: str)`. Raised when the throwaway area cannot be made, or is verified before it is prepared.

Module `hscaffold.engine.orchestrator.worktree.scratch.scratch` (src/hscaffold/engine/orchestrator/worktree/scratch/scratch.py):
- `class ScratchSpace(ABC)`, the throwaway area one read-only agent call works in.
  - `def __init__(self, project: Path, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None` sets these attributes:
    - `project: Path`: `project.resolve()`.
    - `folder: Optional[Path]`: as given, relative to the project or absolute inside it. `None` means the project itself.
    - `area: Optional[ScratchArea] = None`: set by `prepare()`. `ScratchArea` is from `hscaffold.model.engine.orchestrator.worktree.scratch.scratch`.
    - `logger`: `logger if logger else getLogger(__name__)`.
  - Internal helpers, sync:
    - `_folder_part(self) -> Path`: the folder relative to the project, `Path(".")` when `folder` is `None`. It raises `SEScratchFolderOutsideError` when an absolute folder is not below the project, or when a relative one leaves it with `..`.
    - `_refuse(self, paths: Sequence[str]) -> None`: logs at ERROR and always raises `SEAgentWriteRefused(paths, cause, action)`.
      - The cause holds the number of paths and the first path, for example `A read-only agent changed 2 paths of its throwaway area, the first 'notes.txt'.`.
      - The action says that nothing was copied to the project and to check the agent's tools.
  - Publicly exposed, all abstract and async:
    - `async def prepare(self) -> ScratchArea`: makes the area, sets `area` and returns it.
    - `async def verify(self) -> None`: refuses any change since `prepare()` through `_refuse`. It raises `SEScratchUnavailableError` when called before `prepare()`.
    - `async def dispose(self) -> None`: removes what `prepare()` made. It is safe after a failed or partial `prepare()` and safe to call twice.

### <a id="k12"></a>K12: ScratchHome: the locks, the folder beside the checkout and the sweep of leftovers

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K10](#k10) | [K13](#k13), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/worktree/scratch/home/__init__.py`
- `src/hscaffold/engine/orchestrator/worktree/scratch/home/home.py`

**Done when:** `uv run pytest tests/engine/orchestrator/worktree/scratch/home -n 2`, `uv run pytest tests/engine/orchestrator/worktree -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src` reports nothing for the new files.

**Brief:**

Create `ScratchHome` as pinned below, so that K04's tests pass. It places the throwaway areas in the waves' folder beside the main checkout, by reusing `WorktreeFolder` (`src/hscaffold/engine/orchestrator/worktree/worktree.py`) unchanged under the reserved ticket name `scratch`.

It tells a leftover of a killed command from an area in use by the OS file lock `FileLock` (`src/hscaffold/core/file/lock/lock.py`), which the system drops when its holder dies, even when the holder is killed. A lock that can be taken, or is missing, means the call that made the area has ended.

Specifications:
- REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), criteria 1, 4 and 9.
- REQ-T06-04 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md): beside the main checkout, never in a temporary folder of the system.
- NFR-REL-08: docs/specs/05-non-functional/reliability-and-repeatability.md
- Platforms: docs/specs/05-non-functional/platforms.md. Use no POSIX-only call: the PID only names the task, and liveness is the lock.

Rules (AGENT.md):
- Git runs only through `GitProcess`.
- Folders are removed through `FileTree`.
- Logging: DEBUG for the steps, INFO for what was removed, WARNING for a recovered Git failure, ERROR just before each raise.
- The two banners, with the sync public methods before the async ones.
- No logger is passed to the classes it builds.

Interface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.worktree.scratch.home.home` (src/hscaffold/engine/orchestrator/worktree/scratch/home/home.py):
- `class ScratchHome`, the folder beside the main checkout that holds the throwaway areas of one-off calls, with their locks.
  - `TICKET: ClassVar[str] = "scratch"`: the reserved ticket name given to `WorktreeFolder`.
  - `LOCK_SUFFIX: ClassVar[str] = ".lock"`
  - `def __init__(self, root: Path, logger: Optional[Logger] = None) -> None` sets these attributes:
    - `root: Path`: `root.resolve()`, the main checkout, or the project folder outside Git.
    - `worktrees: WorktreeFolder`: `WorktreeFolder(root, TICKET)`, from `hscaffold.engine.orchestrator.worktree.worktree`.
    - `git: GitProcess`: from `hscaffold.core.git.process.process`.
    - `tree: FileTree`: from `hscaffold.core.file.tree.tree`.
    - `logger`.
  - Publicly exposed, sync:
    - `@property path -> Path`: `self.worktrees.path`, that is `root.parent / f".{root.name}-hscaffold"`. It is never in the system's temporary folder relative to the checkout.
    - `def new_task(self) -> str`: `f"{os.getpid()}-{secrets.token_hex(4)}"`.
    - `def entry_path(self, task: str) -> Path`: `self.worktrees.worktree_path(task)`, that is `path / f"scratch-{task}"`.
    - `def lock_path(self, task: str) -> Path`: `path / f"scratch-{task}.lock"`.
    - `def hold(self, task: str) -> FileLock`: creates `path` and the lock file and takes the lock with `FileLock.try_acquire()`, with `FileLock` from `hscaffold.core.file.lock.lock`. It returns the held lock, and raises `SEScratchUnavailableError` (from `hscaffold.engine.orchestrator.worktree.scratch.exception`) when `try_acquire()` is `False` or raises `SELockUnavailableError`.
    - `def free(self, task: str, lock: FileLock) -> None`: releases the lock, deletes its file and removes `path` when it is empty. It is safe twice and never raises `OSError`.
  - Publicly exposed, async:
    - `async def sweep(self) -> int`: removes every leftover area. An entry folder `scratch-<task>` under `path` is a leftover when its lock file is missing, or when its lock can be taken (its holder ended, even killed).
      - For each leftover, in this order: `git worktree remove --force <entry>` through `GitProcess.probe` in `root`, then the folder through `FileTree` if it is still there, then its lock file, the lock released first.
      - A lock file with no entry, whose lock can be taken, is deleted.
      - Then it runs `git worktree prune` through `probe`.
      - An entry whose lock another holder keeps is never touched, nor any folder that does not start with `scratch-`.
      - A Git failure (`SEGitError`, Git missing, or not a Git checkout) is logged at WARNING and never raised.
      - It returns the number of entries removed. A second call returns 0.

### <a id="k15"></a>K15: UnisolatedFolder: the digest check of a read-only call outside Git

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K07](#k07), [K10](#k10), [K11](#k11) | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/__init__.py`
- `src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py`

**Done when:** `uv run pytest tests/engine/orchestrator/worktree/scratch/unisolated -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src` reports nothing for the new files.

**Brief:**

Create `UnisolatedFolder` as pinned below, so that K07's tests pass. It is the read-only call in a folder that is not inside a Git checkout:
- the agent works in the project folder itself;
- the moved `FolderDigest` records every file's digest before and after the run, and any change is refused;
- a WARNING says that the run is not isolated.

Specifications:
- REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), criteria 6 and 9.
- BR-F2-06: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md
- UC-F2-05: docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md
- I-T06-01: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md

Rules (AGENT.md):
- The logger is stored by the class itself, never handed to `super().__init__`.
- WARNING for the degraded isolation.
- ERROR before each raise, keeping the cause with `from error`.
- Google docstrings.
- The engine may import `hscaffold.model.module.adoption.inference.digest.digest.FileDigest`, since every model package is below the engine.

Interface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.worktree.scratch.unisolated.unisolated` (src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py):
- `class UnisolatedFolder(ScratchSpace)`, with `ScratchSpace` from `hscaffold.engine.orchestrator.worktree.scratch.scratch`. A read-only call in a folder outside Git: the project folder itself, checked by the digests of its files before and after the run.
  - `def __init__(self, project: Path, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None` calls `super().__init__(project, folder)` with no logger, stores its own logger, and sets these attributes:
    - `digest: FolderDigest`: `FolderDigest(self.project)`, with `FolderDigest` from `hscaffold.engine.orchestrator.worktree.scratch.digest.digest`.
    - `before: List[FileDigest] = []`, with `FileDigest` from `hscaffold.model.module.adoption.inference.digest.digest`.
  - `async def prepare(self) -> ScratchArea`: logs at WARNING that the run in the project is not isolated, the message holding the words `not isolated`. It takes `before = digest.snapshot()` of the whole project, then sets and returns `area = ScratchArea(kind=ScratchKind.IN_PLACE, root=project, workdir=project / self._folder_part(), base_tree=None)`. It raises `SEScratchFolderOutsideError` when the folder is outside the project, and `SEScratchUnavailableError`, from the cause, when the project cannot be digested (`OSError`, `SEFileDigestInvalidPath`).
  - `async def verify(self) -> None`: `changed = digest.changed(before, digest.snapshot())`. When any path changed it calls `_refuse(changed)`, which raises `SEAgentWriteRefused`. It raises `SEScratchUnavailableError` before `prepare()`, or when the second snapshot cannot be taken.
  - `async def dispose(self) -> None`: removes nothing, since the project is the caller's, and clears `before`. It is safe without `prepare()` and twice.
- Inherited from `ScratchSpace`:
  - The attributes `project` (resolved), `folder` and `area: Optional[ScratchArea]`.
  - `_folder_part(self) -> Path`, which raises `SEScratchFolderOutsideError`.
  - `_refuse(self, paths: Sequence[str]) -> None`.
- Errors, from `hscaffold.engine.orchestrator.worktree.scratch.exception`:
  - `SEAgentWriteRefused(paths, cause, action)`, with the attribute `paths: List[str]`, its cause naming the first path and the number of paths.
  - `SEScratchFolderOutsideError` and `SEScratchUnavailableError`.
- Models: `ScratchArea` is from `hscaffold.model.engine.orchestrator.worktree.scratch.scratch`, and `ScratchKind` from `hscaffold.model.engine.orchestrator.worktree.scratch.enums`.

### <a id="k13"></a>K13: ThrowawayWorktree: the read-only call's worktree, its diff check and its removal

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K05](#k05), [K10](#k10), [K12](#k12) | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/worktree/scratch/tree/__init__.py`
- `src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py`

**Done when:** `uv run pytest tests/engine/orchestrator/worktree/scratch/tree -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src` reports nothing for the new files.

**Brief:**

Create `ThrowawayWorktree` as pinned below, so that K05's tests pass. It is the worktree a read-only agent call works in:
- made beside the main checkout through `ScratchHome` and `WorktreeFolder.create`, with the uncommitted work copied in;
- with the caller's folder mapped into it;
- checked by a diff against its base tree, ignored files included;
- removed whatever happens.

Specifications:
- REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), criteria 1 to 4 and 9.
- REQ-T06-04: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md
- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md
- I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md): `SEAgentWriteRefused`, nothing reaches the project.
- NFR-REL-08: docs/specs/05-non-functional/reliability-and-repeatability.md
- Platforms: docs/specs/05-non-functional/platforms.md. Paths with spaces and non-ASCII letters: always pass paths as arguments, never through a shell, and read `-z` output.

Rules (AGENT.md):
- Git only through `GitProcess`.
- **Nothing commits, nor moves the main checkout's HEAD or index.**
- The logger is stored by the class itself, never handed to `super().__init__`.
- ERROR before each raise, keeping the cause with `from error`.
- Sync helpers before async ones.
- Google docstrings.
Do not change `WorktreeFolder` or `ScratchHome`: if they block you, report it in `blocked_by`.

Interface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.worktree.scratch.tree.tree` (src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py):
- `class ThrowawayWorktree(ScratchSpace)`, with `ScratchSpace` from `hscaffold.engine.orchestrator.worktree.scratch.scratch`. The throwaway worktree a read-only agent call works in, beside the main checkout.
  - `def __init__(self, project: Path, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None` calls `super().__init__(project, folder)` with no logger, stores its own logger, and sets these attributes:
    - `checkout: Optional[Path] = None`
    - `home: Optional[ScratchHome] = None`, with `ScratchHome` from `hscaffold.engine.orchestrator.worktree.scratch.home.home`.
    - `task: Optional[str] = None`
    - `lock: Optional[FileLock] = None`
    - `worktree: Optional[Worktree] = None`, with `Worktree` from `hscaffold.model.engine.orchestrator.worktree.worktree`.
    - `git: GitProcess`
  - `async def prepare(self) -> ScratchArea`:
    1. Finds the main checkout with `git rev-parse --show-toplevel` in `project`.
    2. Builds `ScratchHome(checkout)` and awaits `sweep()`.
    3. Takes `task = home.new_task()` and `lock = home.hold(task)`.
    4. Creates the worktree with `await home.worktrees.create(task)`: detached at HEAD, with the tracked changes and the untracked, not ignored, files of the checkout copied and staged.
    5. Sets and returns `area = ScratchArea(kind=ScratchKind.WORKTREE, root=worktree.path, workdir=worktree.path / project.relative_to(checkout) / self._folder_part(), base_tree=worktree.base_tree)`.
    - It raises:
      - `SEScratchFolderOutsideError`: the folder is outside the project.
      - `SEScratchUnavailableError`: the project is not in a Git checkout, Git fails (`SEGitError`) or a file cannot be copied (`OSError`), raised from the cause. The same error is raised when the workdir does not exist in the worktree, for example an ignored folder.
    - On any failure it leaves no worktree and no lock behind.
  - `async def verify(self) -> None`: runs `git add -A` in the worktree, then collects the paths of `git diff --cached --name-only -z --no-renames <base_tree>` and of the ignored files `git ls-files --others --ignored --exclude-standard -z`, relative POSIX paths to the worktree, sorted and unique. When there are any it calls `_refuse(paths)`, which raises `SEAgentWriteRefused` with `paths` set, the cause naming the first path and the number of paths. It raises `SEScratchUnavailableError` before `prepare()`. Nothing is ever copied back to the project.
  - `async def dispose(self) -> None`: removes the worktree through `home.worktrees.remove(worktree)` and frees the lock through `home.free(task, lock)`. It is safe after a failed or partial `prepare()`, without `prepare()`, and twice. Afterwards `git worktree list` names no `scratch-` worktree of this call.
- Inherited from `ScratchSpace` (`hscaffold.engine.orchestrator.worktree.scratch.scratch`):
  - The attributes `project` (resolved), `folder` and `area: Optional[ScratchArea]`.
  - `_folder_part(self) -> Path`, which raises `SEScratchFolderOutsideError`.
  - `_refuse(self, paths: Sequence[str]) -> None`, which always raises `SEAgentWriteRefused`.
- Errors, all from `hscaffold.engine.orchestrator.worktree.scratch.exception`:
  - `SEAgentWriteRefused(paths: Sequence[str], cause: str, action: str)`, with the attribute `paths: List[str]`.
  - `SEScratchFolderOutsideError` and `SEScratchUnavailableError`, built with `(cause, action)`.
  - All three subclass `SEScratchError(SEError)`.
- Models: `ScratchArea`, with the fields `kind`, `root`, `workdir` and `base_tree`, is from `hscaffold.model.engine.orchestrator.worktree.scratch.scratch`, and `ScratchKind` (`EMPTY`, `IN_PLACE`, `WORKTREE`) from `hscaffold.model.engine.orchestrator.worktree.scratch.enums`.

### <a id="k14"></a>K14: EmptyFolder: the empty throwaway folder of a kind with no tools

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K06](#k06), [K10](#k10), [K12](#k12) | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/worktree/scratch/empty/__init__.py`
- `src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py`

**Done when:** `uv run pytest tests/engine/orchestrator/worktree/scratch/empty -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src` reports nothing for the new files.

**Brief:**

Create `EmptyFolder` as pinned below, so that K06's tests pass. It is the empty throwaway folder an agent of a kind with no tools works in:
- placed beside the main checkout, or beside the project folder outside Git, through `ScratchHome`;
- refused when anything is found in it after the run;
- removed whatever happens.

Specifications:
- REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), criteria 4, 5 and 9.
- REQ-T06-21: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md
- I-T06-01: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md
- NFR-REL-08: docs/specs/05-non-functional/reliability-and-repeatability.md
- Platforms: docs/specs/05-non-functional/platforms.md.

Rules (AGENT.md):
- Git only through `GitProcess`, folders removed through `FileTree`.
- The logger is stored by the class itself, never handed to `super().__init__`.
- ERROR before each raise.
- Sync helpers before async ones.
- Google docstrings.
Do not change `ScratchHome` or `ScratchSpace`: if they block you, report it in `blocked_by`.

Interface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.worktree.scratch.empty.empty` (src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py):
- `class EmptyFolder(ScratchSpace)`, with `ScratchSpace` from `hscaffold.engine.orchestrator.worktree.scratch.scratch`. The empty throwaway folder an agent of a kind with no tools works in.
  - `def __init__(self, project: Path, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None` calls `super().__init__(project, folder)` with no logger and stores its own logger. The folder is ignored, since the agent reads nothing of the project. It sets these attributes:
    - `home: Optional[ScratchHome] = None`, with `ScratchHome` from `hscaffold.engine.orchestrator.worktree.scratch.home.home`.
    - `task: Optional[str] = None`
    - `lock: Optional[FileLock] = None`
    - `git: GitProcess`
  - `async def prepare(self) -> ScratchArea`:
    1. Takes as root the output of `git rev-parse --show-toplevel` in `project` when it exits 0 (through `GitProcess.probe`, then `call`), else `project`, Git missing included.
    2. Builds `ScratchHome(root)` and awaits `sweep()`.
    3. Takes `task = home.new_task()` and `lock = home.hold(task)`, then makes the empty folder `home.entry_path(task)`.
    4. Sets and returns `area = ScratchArea(kind=ScratchKind.EMPTY, root=entry, workdir=entry, base_tree=None)`.
    - It raises `SEScratchUnavailableError` when the folder cannot be made (`OSError`) or the lock cannot be taken, leaving nothing behind.
  - `async def verify(self) -> None`: every file or folder found below the folder, as relative POSIX paths, sorted, goes to `_refuse(paths)`, which raises `SEAgentWriteRefused`. It raises `SEScratchUnavailableError` before `prepare()`.
  - `async def dispose(self) -> None`: removes the folder through `FileTree` and frees the lock through `home.free(task, lock)`. It is safe after a failed or partial `prepare()`, without `prepare()`, and twice.
- Inherited from `ScratchSpace`:
  - The attributes `project` (resolved), `folder` and `area: Optional[ScratchArea]`.
  - `_folder_part(self) -> Path` and `_refuse(self, paths: Sequence[str]) -> None`.
- Errors, from `hscaffold.engine.orchestrator.worktree.scratch.exception`:
  - `SEAgentWriteRefused(paths, cause, action)`, with the attribute `paths: List[str]`, its cause naming the first path and the number of paths.
  - `SEScratchUnavailableError(cause, action)`.
- Models: `ScratchArea` is from `hscaffold.model.engine.orchestrator.worktree.scratch.scratch`, and `ScratchKind` from `hscaffold.model.engine.orchestrator.worktree.scratch.enums`.

### <a id="k16"></a>K16: ScratchChoice: the area a one-off call gets

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K08](#k08), [K13](#k13), [K14](#k14), [K15](#k15) | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/worktree/scratch/choice/__init__.py`
- `src/hscaffold/engine/orchestrator/worktree/scratch/choice/choice.py`

**Done when:** `uv run pytest tests/engine/orchestrator/worktree/scratch -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src` reports nothing for the new files.

**Brief:**

Create `ScratchChoice` as pinned below, so that K08's tests pass. It gives a one-off call its throwaway area:
- an `EmptyFolder` for a kind with no tools;
- a `ThrowawayWorktree` for a read-only kind in a Git checkout;
- an `UnisolatedFolder` for a read-only kind outside Git.
T9.19's `OneShotAgent` maps a kind's tools of T9.17 to one of these two methods, so this class takes no tools value.

Specifications:
- REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), criteria 1, 5 and 6.
- REQ-T06-21: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md
- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md

Rules (AGENT.md):
- Git only through `GitProcess`.
- No logger passed to the classes it builds.
- DEBUG for the choice, WARNING when Git is missing.
- The sync public method before the async one.
- Google docstrings.

Interface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.worktree.scratch.choice.choice` (src/hscaffold/engine/orchestrator/worktree/scratch/choice/choice.py):
- `class ScratchChoice`, which gives a one-off agent call the throwaway area its kind's tools call for.
  - `def __init__(self, logger: Optional[Logger] = None) -> None` sets the attributes `git: GitProcess` (from `hscaffold.core.git.process.process`) and `logger`.
  - Publicly exposed, sync:
    - `def for_no_tools(self, project: Path) -> ScratchSpace`: returns `EmptyFolder(project)`, not prepared.
  - Publicly exposed, async:
    - `async def for_read_only(self, project: Path, folder: Optional[Path] = None) -> ScratchSpace`: returns `ThrowawayWorktree(project, folder)` when `git rev-parse --show-toplevel`, run through `GitProcess.probe` in `project`, exits 0. Otherwise it returns `UnisolatedFolder(project, folder)`. When Git is missing (`SEGitError` raised by `probe`), it logs at WARNING and returns an `UnisolatedFolder`. Nothing is prepared.
- The returned classes:
  - `ScratchSpace`: `hscaffold.engine.orchestrator.worktree.scratch.scratch`, abstract, with the attributes `project` (resolved), `folder` and `area`, and the async `prepare() -> ScratchArea`, `verify() -> None` and `dispose() -> None`.
  - `EmptyFolder`: `hscaffold.engine.orchestrator.worktree.scratch.empty.empty`.
  - `ThrowawayWorktree`: `hscaffold.engine.orchestrator.worktree.scratch.tree.tree`.
  - `UnisolatedFolder`: `hscaffold.engine.orchestrator.worktree.scratch.unisolated.unisolated`.
  - Each is built with `(project: Path, folder: Optional[Path] = None)` and no logger.

### <a id="k17"></a>K17: Update the READMEs of the orchestrator and of the adoption module

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K11](#k11), [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/README.md`
- `src/hscaffold/module/adoption/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/orchestrator` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/adoption` print nothing, and every link of both READMEs to a file resolves.

**Brief:**

Document the throwaway areas of read-only one-off calls in the READMEs of the folders whose code changed, in the shape of the `readme` skill (`.claude/skills/readme/`, TKT-29). Draw no graph and touch no `.graphify/` folder.

Specifications:
- REQ-T06-23: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md
- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md
- REQ-T06-04: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md
- I-T06-01 (`SEAgentWriteRefused`): docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md
- BR-F2-06: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md

`src/hscaffold/engine/orchestrator/README.md`: add the `worktree/scratch/` package. Its prose says how it works:
- `ScratchChoice` picks the area: `EmptyFolder` for a kind with no tools, `ThrowawayWorktree` in a Git checkout, `UnisolatedFolder` with a WARNING outside Git.
- `ScratchHome` places the areas as `scratch-<pid>-<hex>` in `.<checkout>-hscaffold/` beside the main checkout, through `WorktreeFolder` and the reserved ticket name `scratch`, holds one OS file lock per area, and its `sweep()` removes the areas whose lock is free, those of a killed command.
- `prepare`, `verify` and `dispose`.
- The diff check against the base tree, ignored files included, and `SEAgentWriteRefused`, which names the first path and the count.
- `FolderDigest`, moved here.
Also add:
- a Mermaid diagram of `prepare`, the agent, `verify` and `dispose`;
- the class table rows;
- the error rows;
- the code tree lines for `scratch/`.

`src/hscaffold/module/adoption/README.md`: the inference step now takes `FolderDigest` from `hscaffold.engine.orchestrator.worktree.scratch.digest.digest`. Update its link, the code tree (the `inference/digest/` folder is gone) and the prose, keeping the behaviour described. T9.21 removes this use.

The container READMEs (`src/hscaffold/`, `src/hscaffold/engine/`, `src/hscaffold/module/`, `src/hscaffold/model/` and `src/hscaffold/model/engine/orchestrator/`) are not this task's: the run gives them if needed.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the ScratchArea model and the ScratchKind enum",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/engine/orchestrator/worktree/scratch/test_scratch.py",
      "tests/model/engine/orchestrator/worktree/scratch/test_enums.py"
    ],
    "brief": "Write the tests of the model that describes one throwaway area of a read-only agent call, before the code exists, against the interface pinned below.\n\nSpecifications: REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), criteria 1, 5 and 6: an area is a throwaway worktree, an empty throwaway folder, or the project folder itself checked by digests. I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md): the `worktree` an agent works in. Layout: docs/specs/03-technical/repository-layout.md.\n\nWhat to write:\n- `tests/model/engine/orchestrator/worktree/scratch/test_scratch.py`: one class `TestScratchArea` with the six model tests of AGENT.md (Tests): `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. Add sentence-named tests, using `pytest.mark.parametrize` where they apply, for these cases:\n  - a relative root or workdir is refused;\n  - a workdir outside the root is `SEScratchAreaWorkdirOutsideRoot`;\n  - a `worktree` kind with no `base_tree`, and an `empty` or `in-place` kind with one, are each `SEScratchAreaBaseTreeMismatch`;\n  - a bad object id is `SEScratchAreaInvalidBaseTree`;\n  - an upper-case id is lower-cased;\n  - the keys are kebab-case (`base-tree`) both when read and when written;\n  - a path with spaces and non-ASCII letters is kept.\n  Assert the specific exception every time.\n- `tests/model/engine/orchestrator/worktree/scratch/test_enums.py`: one class `TestEnums`. It checks the three members and their kebab-case values, and that the values are unique.\n\nRead `tests/model/engine/orchestrator/worktree/` (the tests of the `Worktree` model) for the style. There are no `__init__.py`, docstrings or banners in the tests.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.engine.orchestrator.worktree.scratch.enums` (src/hscaffold/model/engine/orchestrator/worktree/scratch/enums.py):\n- `@unique class ScratchKind(StrEnum)`, with these members:\n  - `EMPTY = \"empty\"`: an empty throwaway folder, for a kind with no tools.\n  - `IN_PLACE = \"in-place\"`: the project folder itself, outside Git, checked by digests.\n  - `WORKTREE = \"worktree\"`: a throwaway worktree beside the main checkout.\n\nModule `hscaffold.model.engine.orchestrator.worktree.scratch.scratch` (src/hscaffold/model/engine/orchestrator/worktree/scratch/scratch.py):\n- `class ScratchArea(BaseModel)`, the one throwaway area of a read-only agent call.\n  - `model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`\n  - `OBJECT_ID_PATTERN: ClassVar[str] = r\"[0-9a-f]{40}|[0-9a-f]{64}\"`\n  - Fields:\n    - `kind: ScratchKind`: required, key `kind`.\n    - `root: Path`: required, absolute, key `root`. The throwaway worktree, the empty folder, or the project folder in place.\n    - `workdir: Path`: required, absolute, key `workdir`. The folder the agent works in, the root or a folder below it.\n    - `base_tree: Optional[str] = None`: key `base-tree`. The Git tree the worktree was made with.\n  - Validators, all `@field_validator(..., mode=\"before\")` with no `@classmethod`:\n    - `validate_kind(cls, value: Union[ScratchKind, JsonValue]) -> ScratchKind`: accepts a `ScratchKind` or its value, stripped. Anything else raises `SEScratchAreaInvalidKind`.\n    - `validate_root(cls, value: Union[Path, JsonValue]) -> str`: accepts a non-empty str or Path that is absolute once stripped and returns it as a str. Anything else raises `SEScratchAreaInvalidRoot`.\n    - `validate_workdir(cls, value: Union[Path, JsonValue]) -> str`: the same rule, raising `SEScratchAreaInvalidWorkdir`.\n    - `validate_base_tree(cls, value: Optional[JsonValue]) -> Optional[str]`: `None` gives `None`. A str that matches `OBJECT_ID_PATTERN` once stripped and lower-cased is returned lower-cased. Anything else, the empty string included, raises `SEScratchAreaInvalidBaseTree`.\n  - `@model_validator(mode=\"after\") validate_area(self) -> ScratchArea`:\n    - A workdir that is neither the root nor below it (`Path.is_relative_to`) raises `SEScratchAreaWorkdirOutsideRoot`.\n    - A `base_tree` that is set while the kind is not `WORKTREE`, or missing while it is, raises `SEScratchAreaBaseTreeMismatch`.\n\nPackage `hscaffold.model.engine.orchestrator.worktree.scratch.exception`:\n- Its `__init__.py` re-exports every exception in a sorted `__all__`.\n- They are defined in `scratch_area_exceptions.py`. `SEInvalidScratchAreaException(SEInvalidModelException)` comes first, imported from `hscaffold.core.exception`, then, each subclassing it and built with `(cause: str, action: str)`: `SEScratchAreaBaseTreeMismatch`, `SEScratchAreaInvalidBaseTree`, `SEScratchAreaInvalidKind`, `SEScratchAreaInvalidRoot`, `SEScratchAreaInvalidWorkdir` and `SEScratchAreaWorkdirOutsideRoot`.",
    "done_when": "Both files hold one `Test<Subject>` class each, `uv run ruff check tests/model/engine/orchestrator/worktree/scratch` passes, and once K09 is integrated `uv run pytest tests/model/engine/orchestrator/worktree/scratch -n 2` passes.",
    "interface": "Module `hscaffold.model.engine.orchestrator.worktree.scratch.enums` (src/hscaffold/model/engine/orchestrator/worktree/scratch/enums.py):\n- `@unique class ScratchKind(StrEnum)`, with these members:\n  - `EMPTY = \"empty\"`: an empty throwaway folder, for a kind with no tools.\n  - `IN_PLACE = \"in-place\"`: the project folder itself, outside Git, checked by digests.\n  - `WORKTREE = \"worktree\"`: a throwaway worktree beside the main checkout.\n\nModule `hscaffold.model.engine.orchestrator.worktree.scratch.scratch` (src/hscaffold/model/engine/orchestrator/worktree/scratch/scratch.py):\n- `class ScratchArea(BaseModel)`, the one throwaway area of a read-only agent call.\n  - `model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`\n  - `OBJECT_ID_PATTERN: ClassVar[str] = r\"[0-9a-f]{40}|[0-9a-f]{64}\"`\n  - Fields:\n    - `kind: ScratchKind`: required, key `kind`.\n    - `root: Path`: required, absolute, key `root`. The throwaway worktree, the empty folder, or the project folder in place.\n    - `workdir: Path`: required, absolute, key `workdir`. The folder the agent works in, the root or a folder below it.\n    - `base_tree: Optional[str] = None`: key `base-tree`. The Git tree the worktree was made with.\n  - Validators, all `@field_validator(..., mode=\"before\")` with no `@classmethod`:\n    - `validate_kind(cls, value: Union[ScratchKind, JsonValue]) -> ScratchKind`: accepts a `ScratchKind` or its value, stripped. Anything else raises `SEScratchAreaInvalidKind`.\n    - `validate_root(cls, value: Union[Path, JsonValue]) -> str`: accepts a non-empty str or Path that is absolute once stripped and returns it as a str. Anything else raises `SEScratchAreaInvalidRoot`.\n    - `validate_workdir(cls, value: Union[Path, JsonValue]) -> str`: the same rule, raising `SEScratchAreaInvalidWorkdir`.\n    - `validate_base_tree(cls, value: Optional[JsonValue]) -> Optional[str]`: `None` gives `None`. A str that matches `OBJECT_ID_PATTERN` once stripped and lower-cased is returned lower-cased. Anything else, the empty string included, raises `SEScratchAreaInvalidBaseTree`.\n  - `@model_validator(mode=\"after\") validate_area(self) -> ScratchArea`:\n    - A workdir that is neither the root nor below it (`Path.is_relative_to`) raises `SEScratchAreaWorkdirOutsideRoot`.\n    - A `base_tree` that is set while the kind is not `WORKTREE`, or missing while it is, raises `SEScratchAreaBaseTreeMismatch`.\n\nPackage `hscaffold.model.engine.orchestrator.worktree.scratch.exception`:\n- Its `__init__.py` re-exports every exception in a sorted `__all__`.\n- They are defined in `scratch_area_exceptions.py`. `SEInvalidScratchAreaException(SEInvalidModelException)` comes first, imported from `hscaffold.core.exception`, then, each subclassing it and built with `(cause: str, action: str)`: `SEScratchAreaBaseTreeMismatch`, `SEScratchAreaInvalidBaseTree`, `SEScratchAreaInvalidKind`, `SEScratchAreaInvalidRoot`, `SEScratchAreaInvalidWorkdir` and `SEScratchAreaWorkdirOutsideRoot`.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the scratch error family and SEAgentWriteRefused",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/worktree/scratch/exception/test_scratch_errors.py"
    ],
    "brief": "Write the tests of the error family that a throwaway area raises, before the code exists, against the interface pinned below.\n\nSpecifications: REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), criterion 3: the refusal names the first path and the number of paths. I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md): `SEAgentWriteRefused` is raised when \"a read-only agent changed its throwaway worktree\", is not retried, and nothing reaches the project. D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md.\n\nWhat to write: `tests/engine/orchestrator/worktree/scratch/exception/test_scratch_errors.py`, with one class `TestScratchErrors`. It checks that:\n- every error subclasses `SEScratchError`, which subclasses `SEError`, and has `EXIT_CODE == ExitCode.FAILURE`;\n- `SEAgentWriteRefused(paths, cause, action)` keeps `paths` as a new list, in the order given, and keeps its `cause` and `action` stripped;\n- the package's `__all__` is sorted and holds the four names;\n- every error is imported from the package `hscaffold.engine.orchestrator.worktree.scratch.exception`.\n\nThe abstract base `ScratchSpace` is pinned below too, because its implementer (K10) writes both. It is tested through its subclasses in K05, K06 and K07, so write no test class for it here: one class per test file. Read `tests/engine/orchestrator/worktree/` and an existing errors test such as `tests/module/adoption/inference/exception/test_inference_errors.py` for the style.\n\nInterface (the tests and the code meet on it): Package `hscaffold.engine.orchestrator.worktree.scratch.exception` (src/hscaffold/engine/orchestrator/worktree/scratch/exception/__init__.py):\n- It re-exports a sorted `__all__ = [\"SEAgentWriteRefused\", \"SEScratchError\", \"SEScratchFolderOutsideError\", \"SEScratchUnavailableError\"]`.\n- They are defined in `scratch_errors.py`, the base first:\n  - `class SEScratchError(SEError)`, with `SEError` from `hscaffold.core.exception`. `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE`, with `ExitCode` from `hscaffold.core.exception.enums`. The base of every error raised while a one-off call prepares, verifies or disposes of its throwaway area.\n  - `class SEAgentWriteRefused(SEScratchError)`, with `EXIT_CODE = ExitCode.FAILURE`. Raised when a read-only agent changed its throwaway area.\n    - `def __init__(self, paths: Sequence[str], cause: str, action: str) -> None` calls `super().__init__(cause, action)` and sets `self.paths: List[str] = list(paths)`, the relative POSIX paths that changed, in sorted order.\n  - `class SEScratchFolderOutsideError(SEScratchError)`, with `EXIT_CODE = ExitCode.FAILURE`, built with `(cause: str, action: str)`. Raised when the folder named for the agent is not inside the project.\n  - `class SEScratchUnavailableError(SEScratchError)`, with `EXIT_CODE = ExitCode.FAILURE`, built with `(cause: str, action: str)`. Raised when the throwaway area cannot be made, or is verified before it is prepared.\n\nModule `hscaffold.engine.orchestrator.worktree.scratch.scratch` (src/hscaffold/engine/orchestrator/worktree/scratch/scratch.py):\n- `class ScratchSpace(ABC)`, the throwaway area one read-only agent call works in.\n  - `def __init__(self, project: Path, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None` sets these attributes:\n    - `project: Path`: `project.resolve()`.\n    - `folder: Optional[Path]`: as given, relative to the project or absolute inside it. `None` means the project itself.\n    - `area: Optional[ScratchArea] = None`: set by `prepare()`. `ScratchArea` is from `hscaffold.model.engine.orchestrator.worktree.scratch.scratch`.\n    - `logger`: `logger if logger else getLogger(__name__)`.\n  - Internal helpers, sync:\n    - `_folder_part(self) -> Path`: the folder relative to the project, `Path(\".\")` when `folder` is `None`. It raises `SEScratchFolderOutsideError` when an absolute folder is not below the project, or when a relative one leaves it with `..`.\n    - `_refuse(self, paths: Sequence[str]) -> None`: logs at ERROR and always raises `SEAgentWriteRefused(paths, cause, action)`.\n      - The cause holds the number of paths and the first path, for example `A read-only agent changed 2 paths of its throwaway area, the first 'notes.txt'.`.\n      - The action says that nothing was copied to the project and to check the agent's tools.\n  - Publicly exposed, all abstract and async:\n    - `async def prepare(self) -> ScratchArea`: makes the area, sets `area` and returns it.\n    - `async def verify(self) -> None`: refuses any change since `prepare()` through `_refuse`. It raises `SEScratchUnavailableError` when called before `prepare()`.\n    - `async def dispose(self) -> None`: removes what `prepare()` made. It is safe after a failed or partial `prepare()` and safe to call twice.",
    "done_when": "The file holds one `TestScratchErrors` class, `uv run ruff check tests/engine/orchestrator/worktree/scratch/exception` passes, and once K10 is integrated `uv run pytest tests/engine/orchestrator/worktree/scratch/exception -n 2` passes.",
    "interface": "Package `hscaffold.engine.orchestrator.worktree.scratch.exception` (src/hscaffold/engine/orchestrator/worktree/scratch/exception/__init__.py):\n- It re-exports a sorted `__all__ = [\"SEAgentWriteRefused\", \"SEScratchError\", \"SEScratchFolderOutsideError\", \"SEScratchUnavailableError\"]`.\n- They are defined in `scratch_errors.py`, the base first:\n  - `class SEScratchError(SEError)`, with `SEError` from `hscaffold.core.exception`. `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE`, with `ExitCode` from `hscaffold.core.exception.enums`. The base of every error raised while a one-off call prepares, verifies or disposes of its throwaway area.\n  - `class SEAgentWriteRefused(SEScratchError)`, with `EXIT_CODE = ExitCode.FAILURE`. Raised when a read-only agent changed its throwaway area.\n    - `def __init__(self, paths: Sequence[str], cause: str, action: str) -> None` calls `super().__init__(cause, action)` and sets `self.paths: List[str] = list(paths)`, the relative POSIX paths that changed, in sorted order.\n  - `class SEScratchFolderOutsideError(SEScratchError)`, with `EXIT_CODE = ExitCode.FAILURE`, built with `(cause: str, action: str)`. Raised when the folder named for the agent is not inside the project.\n  - `class SEScratchUnavailableError(SEScratchError)`, with `EXIT_CODE = ExitCode.FAILURE`, built with `(cause: str, action: str)`. Raised when the throwaway area cannot be made, or is verified before it is prepared.\n\nModule `hscaffold.engine.orchestrator.worktree.scratch.scratch` (src/hscaffold/engine/orchestrator/worktree/scratch/scratch.py):\n- `class ScratchSpace(ABC)`, the throwaway area one read-only agent call works in.\n  - `def __init__(self, project: Path, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None` sets these attributes:\n    - `project: Path`: `project.resolve()`.\n    - `folder: Optional[Path]`: as given, relative to the project or absolute inside it. `None` means the project itself.\n    - `area: Optional[ScratchArea] = None`: set by `prepare()`. `ScratchArea` is from `hscaffold.model.engine.orchestrator.worktree.scratch.scratch`.\n    - `logger`: `logger if logger else getLogger(__name__)`.\n  - Internal helpers, sync:\n    - `_folder_part(self) -> Path`: the folder relative to the project, `Path(\".\")` when `folder` is `None`. It raises `SEScratchFolderOutsideError` when an absolute folder is not below the project, or when a relative one leaves it with `..`.\n    - `_refuse(self, paths: Sequence[str]) -> None`: logs at ERROR and always raises `SEAgentWriteRefused(paths, cause, action)`.\n      - The cause holds the number of paths and the first path, for example `A read-only agent changed 2 paths of its throwaway area, the first 'notes.txt'.`.\n      - The action says that nothing was copied to the project and to check the agent's tools.\n  - Publicly exposed, all abstract and async:\n    - `async def prepare(self) -> ScratchArea`: makes the area, sets `area` and returns it.\n    - `async def verify(self) -> None`: refuses any change since `prepare()` through `_refuse`. It raises `SEScratchUnavailableError` when called before `prepare()`.\n    - `async def dispose(self) -> None`: removes what `prepare()` made. It is safe after a failed or partial `prepare()` and safe to call twice.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Move the FolderDigest tests into the engine",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/worktree/scratch/digest/test_digest.py",
      "tests/module/adoption/inference/digest/test_digest.py"
    ],
    "brief": "`FolderDigest` moves from `hscaffold.module.adoption.inference.digest.digest` into the engine, at `hscaffold.engine.orchestrator.worktree.scratch.digest.digest`, unchanged (REQ-T06-23 criterion 6: a folder outside Git keeps today's check, a record of every file's digest before and after the run; BR-F2-06: the folder is checked unchanged after its run).\n\nSpecifications:\n- REQ-T06-23: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md\n- BR-F2-06: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md\n- UC-F2-05: docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md\n\nWhat to do:\n- Move `tests/module/adoption/inference/digest/test_digest.py` to `tests/engine/orchestrator/worktree/scratch/digest/test_digest.py`, keeping its tests and its one `Test<Subject>` class, and change its import to the new module path.\n- Delete the old file, so that `tests/module/adoption/inference/digest/` no longer exists.\n- Add one test that a path with spaces and non-ASCII letters is digested, then reported when it changes (REQ-T06-23 criterion 9).\n\nThe tests keep their names and stay platform-neutral (Windows, macOS, Linux: docs/specs/05-non-functional/platforms.md).\n\nInterface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.worktree.scratch.digest.digest` (src/hscaffold/engine/orchestrator/worktree/scratch/digest/digest.py), moved unchanged from `hscaffold.module.adoption.inference.digest.digest`, which no longer exists:\n- `class FolderDigest`, the digests of every file of one folder, taken before and after a run.\n  - `def __init__(self, root: Path, logger: Optional[Logger] = None) -> None` sets the attributes `root: Path` and `logger: Logger`.\n  - `def snapshot(self) -> List[FileDigest]`: the sha256 of every file under `root`, `.git` included, sorted by the path relative to `root` with `/`.\n    - A symlink is never followed: its target text is digested.\n    - A pipe or a socket is never opened: its file type is digested.\n    - It raises `OSError` when a folder cannot be listed or a file cannot be read, and `SEFileDigestInvalidPath` when a file name holds a backslash.\n  - `def changed(self, before: Sequence[FileDigest], after: Sequence[FileDigest]) -> List[str]`: the sorted paths added, removed or with another digest. It logs at WARNING when there are any, and at DEBUG otherwise.\n- `FileDigest` stays in `hscaffold.model.module.adoption.inference.digest.digest`, unchanged: fields `path: str` and `sha256: str`, frozen. Its exceptions, among them `SEFileDigestInvalidPath`, are in `hscaffold.model.module.adoption.inference.digest.exception`.\n- `ConventionInference` (`hscaffold.module.adoption.inference.inference.inference`) imports `FolderDigest` from the new path, and its behaviour does not change.",
    "done_when": "`tests/module/adoption/inference/digest/test_digest.py` is deleted, the new file holds one test class importing `hscaffold.engine.orchestrator.worktree.scratch.digest.digest`, `uv run ruff check tests/engine/orchestrator/worktree/scratch/digest` passes, and once K11 is integrated `uv run pytest tests/engine/orchestrator/worktree/scratch/digest -n 2` passes.",
    "interface": "Module `hscaffold.engine.orchestrator.worktree.scratch.digest.digest` (src/hscaffold/engine/orchestrator/worktree/scratch/digest/digest.py), moved unchanged from `hscaffold.module.adoption.inference.digest.digest`, which no longer exists:\n- `class FolderDigest`, the digests of every file of one folder, taken before and after a run.\n  - `def __init__(self, root: Path, logger: Optional[Logger] = None) -> None` sets the attributes `root: Path` and `logger: Logger`.\n  - `def snapshot(self) -> List[FileDigest]`: the sha256 of every file under `root`, `.git` included, sorted by the path relative to `root` with `/`.\n    - A symlink is never followed: its target text is digested.\n    - A pipe or a socket is never opened: its file type is digested.\n    - It raises `OSError` when a folder cannot be listed or a file cannot be read, and `SEFileDigestInvalidPath` when a file name holds a backslash.\n  - `def changed(self, before: Sequence[FileDigest], after: Sequence[FileDigest]) -> List[str]`: the sorted paths added, removed or with another digest. It logs at WARNING when there are any, and at DEBUG otherwise.\n- `FileDigest` stays in `hscaffold.model.module.adoption.inference.digest.digest`, unchanged: fields `path: str` and `sha256: str`, frozen. Its exceptions, among them `SEFileDigestInvalidPath`, are in `hscaffold.model.module.adoption.inference.digest.exception`.\n- `ConventionInference` (`hscaffold.module.adoption.inference.inference.inference`) imports `FolderDigest` from the new path, and its behaviour does not change.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of ScratchHome: the locks, the folder beside the checkout and the sweep of leftovers",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/worktree/scratch/home/test_home.py"
    ],
    "brief": "Write the tests of `ScratchHome`, the folder beside the main checkout that holds the throwaway areas, against the interface pinned below. The class holds their locks and removes the leftovers of a killed command.\n\nSpecifications:\n- REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), criterion 4: \"a worktree left by a killed command is removed by the next call, so that `git worktree list` shows none of them afterwards\". Criterion 9: paths with spaces and non-ASCII letters.\n- REQ-T06-04 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md): beside the main checkout, never in a temporary folder of the system.\n- NFR-REL-08 (docs/specs/05-non-functional/reliability-and-repeatability.md): a later run removes what a killed one left.\n- Platforms: docs/specs/05-non-functional/platforms.md.\n\nWhat to write: `tests/engine/orchestrator/worktree/scratch/home/test_home.py`, with one class `TestScratchHome`. It builds its own sample Git repository in `tmp_path`, in a folder whose name holds a space and a non-ASCII letter (for example `my project é`): `git init`, a local user name and email, one commit. Do it in private helper methods of the class or in fixtures of the same file, never in a shared conftest. Run every coroutine through `asyncio.run`, never as an async test. Cases:\n- `path` is `<parent>/.<checkout name>-hscaffold` and is not below `tempfile.gettempdir()` relative to the checkout: it sits in the checkout's parent.\n- `new_task()` matches `[A-Za-z0-9][A-Za-z0-9._-]*`, starts with the PID, and differs between two calls.\n- `entry_path` and `lock_path` are named `scratch-<task>` and `scratch-<task>.lock` in `path`.\n- `hold` then `free` leaves no lock file, and `free` twice is safe.\n- `sweep` keeps an entry whose lock this test holds through another `ScratchHome`, and returns 0.\n- A worktree made with `home.worktrees.create(task)` and no lock file at all is removed by `sweep`. Afterwards `git worktree list --porcelain` names nothing under `path`.\n- A killed command: start a child process with `subprocess.Popen([sys.executable, \"-c\", code])`. Its code builds a `ScratchHome` on the checkout, holds a task's lock, creates the worktree through `asyncio.run(home.worktrees.create(task))`, prints `ready` and sleeps. Kill it with `.kill()` once it printed `ready`, then wait for it. The next `sweep()` removes its worktree and lock file and returns 1. `git worktree list` then shows none, and a second `sweep()` returns 0.\n- `sweep` never removes a worktree of a ticket, for example one made with `WorktreeFolder(checkout, \"T1.01\").create(\"K01\")`.\n- `sweep` on a plain folder outside Git removes an orphan `scratch-<task>` folder and raises nothing.\nRead `tests/engine/orchestrator/worktree/test_worktree.py` for how the existing worktree tests set up Git.\n\nInterface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.worktree.scratch.home.home` (src/hscaffold/engine/orchestrator/worktree/scratch/home/home.py):\n- `class ScratchHome`, the folder beside the main checkout that holds the throwaway areas of one-off calls, with their locks.\n  - `TICKET: ClassVar[str] = \"scratch\"`: the reserved ticket name given to `WorktreeFolder`.\n  - `LOCK_SUFFIX: ClassVar[str] = \".lock\"`\n  - `def __init__(self, root: Path, logger: Optional[Logger] = None) -> None` sets these attributes:\n    - `root: Path`: `root.resolve()`, the main checkout, or the project folder outside Git.\n    - `worktrees: WorktreeFolder`: `WorktreeFolder(root, TICKET)`, from `hscaffold.engine.orchestrator.worktree.worktree`.\n    - `git: GitProcess`: from `hscaffold.core.git.process.process`.\n    - `tree: FileTree`: from `hscaffold.core.file.tree.tree`.\n    - `logger`.\n  - Publicly exposed, sync:\n    - `@property path -> Path`: `self.worktrees.path`, that is `root.parent / f\".{root.name}-hscaffold\"`. It is never in the system's temporary folder relative to the checkout.\n    - `def new_task(self) -> str`: `f\"{os.getpid()}-{secrets.token_hex(4)}\"`.\n    - `def entry_path(self, task: str) -> Path`: `self.worktrees.worktree_path(task)`, that is `path / f\"scratch-{task}\"`.\n    - `def lock_path(self, task: str) -> Path`: `path / f\"scratch-{task}.lock\"`.\n    - `def hold(self, task: str) -> FileLock`: creates `path` and the lock file and takes the lock with `FileLock.try_acquire()`, with `FileLock` from `hscaffold.core.file.lock.lock`. It returns the held lock, and raises `SEScratchUnavailableError` (from `hscaffold.engine.orchestrator.worktree.scratch.exception`) when `try_acquire()` is `False` or raises `SELockUnavailableError`.\n    - `def free(self, task: str, lock: FileLock) -> None`: releases the lock, deletes its file and removes `path` when it is empty. It is safe twice and never raises `OSError`.\n  - Publicly exposed, async:\n    - `async def sweep(self) -> int`: removes every leftover area. An entry folder `scratch-<task>` under `path` is a leftover when its lock file is missing, or when its lock can be taken (its holder ended, even killed).\n      - For each leftover, in this order: `git worktree remove --force <entry>` through `GitProcess.probe` in `root`, then the folder through `FileTree` if it is still there, then its lock file, the lock released first.\n      - A lock file with no entry, whose lock can be taken, is deleted.\n      - Then it runs `git worktree prune` through `probe`.\n      - An entry whose lock another holder keeps is never touched, nor any folder that does not start with `scratch-`.\n      - A Git failure (`SEGitError`, Git missing, or not a Git checkout) is logged at WARNING and never raised.\n      - It returns the number of entries removed. A second call returns 0.",
    "done_when": "The file holds one `TestScratchHome` class with every case above, `uv run ruff check tests/engine/orchestrator/worktree/scratch/home` passes, and once K12 is integrated `uv run pytest tests/engine/orchestrator/worktree/scratch/home -n 2` passes.",
    "interface": "Module `hscaffold.engine.orchestrator.worktree.scratch.home.home` (src/hscaffold/engine/orchestrator/worktree/scratch/home/home.py):\n- `class ScratchHome`, the folder beside the main checkout that holds the throwaway areas of one-off calls, with their locks.\n  - `TICKET: ClassVar[str] = \"scratch\"`: the reserved ticket name given to `WorktreeFolder`.\n  - `LOCK_SUFFIX: ClassVar[str] = \".lock\"`\n  - `def __init__(self, root: Path, logger: Optional[Logger] = None) -> None` sets these attributes:\n    - `root: Path`: `root.resolve()`, the main checkout, or the project folder outside Git.\n    - `worktrees: WorktreeFolder`: `WorktreeFolder(root, TICKET)`, from `hscaffold.engine.orchestrator.worktree.worktree`.\n    - `git: GitProcess`: from `hscaffold.core.git.process.process`.\n    - `tree: FileTree`: from `hscaffold.core.file.tree.tree`.\n    - `logger`.\n  - Publicly exposed, sync:\n    - `@property path -> Path`: `self.worktrees.path`, that is `root.parent / f\".{root.name}-hscaffold\"`. It is never in the system's temporary folder relative to the checkout.\n    - `def new_task(self) -> str`: `f\"{os.getpid()}-{secrets.token_hex(4)}\"`.\n    - `def entry_path(self, task: str) -> Path`: `self.worktrees.worktree_path(task)`, that is `path / f\"scratch-{task}\"`.\n    - `def lock_path(self, task: str) -> Path`: `path / f\"scratch-{task}.lock\"`.\n    - `def hold(self, task: str) -> FileLock`: creates `path` and the lock file and takes the lock with `FileLock.try_acquire()`, with `FileLock` from `hscaffold.core.file.lock.lock`. It returns the held lock, and raises `SEScratchUnavailableError` (from `hscaffold.engine.orchestrator.worktree.scratch.exception`) when `try_acquire()` is `False` or raises `SELockUnavailableError`.\n    - `def free(self, task: str, lock: FileLock) -> None`: releases the lock, deletes its file and removes `path` when it is empty. It is safe twice and never raises `OSError`.\n  - Publicly exposed, async:\n    - `async def sweep(self) -> int`: removes every leftover area. An entry folder `scratch-<task>` under `path` is a leftover when its lock file is missing, or when its lock can be taken (its holder ended, even killed).\n      - For each leftover, in this order: `git worktree remove --force <entry>` through `GitProcess.probe` in `root`, then the folder through `FileTree` if it is still there, then its lock file, the lock released first.\n      - A lock file with no entry, whose lock can be taken, is deleted.\n      - Then it runs `git worktree prune` through `probe`.\n      - An entry whose lock another holder keeps is never touched, nor any folder that does not start with `scratch-`.\n      - A Git failure (`SEGitError`, Git missing, or not a Git checkout) is logged at WARNING and never raised.\n      - It returns the number of entries removed. A second call returns 0.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of ThrowawayWorktree: a read-only call in a worktree beside the checkout",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/worktree/scratch/tree/test_tree.py"
    ],
    "brief": "Write the tests of `ThrowawayWorktree`, the throwaway worktree that a read-only agent call works in, against the interface pinned below. Use a stand-in agent: the test itself reads or writes files in `area.workdir` between `prepare()` and `verify()`.\n\nSpecifications:\n- REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), criteria 1 to 4 and 9, and its Tests section:\n  - a read-only stand-in reads a changed file and answers;\n  - another one writes a file and is refused, the project unchanged;\n  - a call that ends leaves no worktree.\n- REQ-T06-04 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md): the worktree is made as the waves make theirs, beside the main checkout.\n- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md.\n- I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md): `SEAgentWriteRefused`.\n- NFR-REL-08: docs/specs/05-non-functional/reliability-and-repeatability.md.\n- Platforms: docs/specs/05-non-functional/platforms.md.\n\nWhat to write: `tests/engine/orchestrator/worktree/scratch/tree/test_tree.py`, with one class `TestThrowawayWorktree`. It builds its own sample repository in `tmp_path`, in a folder whose name holds a space and a non-ASCII letter: commit `README.md`, `qa/plan.md` and `.gitignore` (ignoring `*.log`). Then leave uncommitted work: `README.md` modified, `qa/plan.md` deleted from the index or modified, and an untracked `notes.txt`. Do it in private helper methods or fixtures of this file only, and run every coroutine through `asyncio.run`. Cases:\n1. `prepare()` returns a `ScratchArea` whose `kind` is `WORKTREE`, whose `root` is in `<parent>/.<checkout name>-hscaffold/` with a name starting `scratch-`, and whose `base_tree` is set. `workdir == root`. The modified `README.md` and the untracked `notes.txt` read in the worktree as in the checkout (criterion 1).\n2. With `folder=Path(\"qa\")`, and with the absolute `checkout / \"qa\"`, `workdir == root / \"qa\"`. A project given as `checkout / \"qa\"` with no folder gives `root / \"qa\"` too (criterion 2).\n3. A folder outside the project (`Path(\"..\")`, or an absolute path elsewhere) raises `SEScratchFolderOutsideError`.\n4. A file added, a file changed, a file removed and an ignored `debug.log` added each make `verify()` raise `SEAgentWriteRefused`. Use parametrize. `error.paths` names the path, `error.cause` holds the first path and the count, and the checkout's files are byte for byte unchanged (criterion 3).\n5. Two changes give `len(error.paths) == 2`, sorted.\n6. A stand-in that only reads passes `verify()`.\n7. After `dispose()`, whether `verify()` passed or raised, the worktree folder is gone and `git worktree list --porcelain` names nothing under the hscaffold folder. `dispose()` twice is safe (criterion 4).\n8. `dispose()` without `prepare()` is safe, and `verify()` without `prepare()` raises `SEScratchUnavailableError`.\n9. A project that is not in Git makes `prepare()` raise `SEScratchUnavailableError` and leaves nothing behind.\n10. A leftover `scratch-*` worktree with no lock, made beforehand through `ScratchHome(checkout).worktrees.create(...)`, is removed by the next `prepare()` (criterion 4).\nRead `tests/engine/orchestrator/worktree/test_worktree.py` for how the existing worktree tests set up Git.\n\nInterface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.worktree.scratch.tree.tree` (src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py):\n- `class ThrowawayWorktree(ScratchSpace)`, with `ScratchSpace` from `hscaffold.engine.orchestrator.worktree.scratch.scratch`. The throwaway worktree a read-only agent call works in, beside the main checkout.\n  - `def __init__(self, project: Path, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None` calls `super().__init__(project, folder)` with no logger, stores its own logger, and sets these attributes:\n    - `checkout: Optional[Path] = None`\n    - `home: Optional[ScratchHome] = None`, with `ScratchHome` from `hscaffold.engine.orchestrator.worktree.scratch.home.home`.\n    - `task: Optional[str] = None`\n    - `lock: Optional[FileLock] = None`\n    - `worktree: Optional[Worktree] = None`, with `Worktree` from `hscaffold.model.engine.orchestrator.worktree.worktree`.\n    - `git: GitProcess`\n  - `async def prepare(self) -> ScratchArea`:\n    1. Finds the main checkout with `git rev-parse --show-toplevel` in `project`.\n    2. Builds `ScratchHome(checkout)` and awaits `sweep()`.\n    3. Takes `task = home.new_task()` and `lock = home.hold(task)`.\n    4. Creates the worktree with `await home.worktrees.create(task)`: detached at HEAD, with the tracked changes and the untracked, not ignored, files of the checkout copied and staged.\n    5. Sets and returns `area = ScratchArea(kind=ScratchKind.WORKTREE, root=worktree.path, workdir=worktree.path / project.relative_to(checkout) / self._folder_part(), base_tree=worktree.base_tree)`.\n    - It raises:\n      - `SEScratchFolderOutsideError`: the folder is outside the project.\n      - `SEScratchUnavailableError`: the project is not in a Git checkout, Git fails (`SEGitError`) or a file cannot be copied (`OSError`), raised from the cause. The same error is raised when the workdir does not exist in the worktree, for example an ignored folder.\n    - On any failure it leaves no worktree and no lock behind.\n  - `async def verify(self) -> None`: runs `git add -A` in the worktree, then collects the paths of `git diff --cached --name-only -z --no-renames <base_tree>` and of the ignored files `git ls-files --others --ignored --exclude-standard -z`, relative POSIX paths to the worktree, sorted and unique. When there are any it calls `_refuse(paths)`, which raises `SEAgentWriteRefused` with `paths` set, the cause naming the first path and the number of paths. It raises `SEScratchUnavailableError` before `prepare()`. Nothing is ever copied back to the project.\n  - `async def dispose(self) -> None`: removes the worktree through `home.worktrees.remove(worktree)` and frees the lock through `home.free(task, lock)`. It is safe after a failed or partial `prepare()`, without `prepare()`, and twice. Afterwards `git worktree list` names no `scratch-` worktree of this call.\n- Inherited from `ScratchSpace` (`hscaffold.engine.orchestrator.worktree.scratch.scratch`):\n  - The attributes `project` (resolved), `folder` and `area: Optional[ScratchArea]`.\n  - `_folder_part(self) -> Path`, which raises `SEScratchFolderOutsideError`.\n  - `_refuse(self, paths: Sequence[str]) -> None`, which always raises `SEAgentWriteRefused`.\n- Errors, all from `hscaffold.engine.orchestrator.worktree.scratch.exception`:\n  - `SEAgentWriteRefused(paths: Sequence[str], cause: str, action: str)`, with the attribute `paths: List[str]`.\n  - `SEScratchFolderOutsideError` and `SEScratchUnavailableError`, built with `(cause, action)`.\n  - All three subclass `SEScratchError(SEError)`.\n- Models: `ScratchArea`, with the fields `kind`, `root`, `workdir` and `base_tree`, is from `hscaffold.model.engine.orchestrator.worktree.scratch.scratch`, and `ScratchKind` (`EMPTY`, `IN_PLACE`, `WORKTREE`) from `hscaffold.model.engine.orchestrator.worktree.scratch.enums`.",
    "done_when": "The file holds one `TestThrowawayWorktree` class with every case above, `uv run ruff check tests/engine/orchestrator/worktree/scratch/tree` passes, and once K13 is integrated `uv run pytest tests/engine/orchestrator/worktree/scratch/tree -n 2` passes.",
    "interface": "Module `hscaffold.engine.orchestrator.worktree.scratch.tree.tree` (src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py):\n- `class ThrowawayWorktree(ScratchSpace)`, with `ScratchSpace` from `hscaffold.engine.orchestrator.worktree.scratch.scratch`. The throwaway worktree a read-only agent call works in, beside the main checkout.\n  - `def __init__(self, project: Path, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None` calls `super().__init__(project, folder)` with no logger, stores its own logger, and sets these attributes:\n    - `checkout: Optional[Path] = None`\n    - `home: Optional[ScratchHome] = None`, with `ScratchHome` from `hscaffold.engine.orchestrator.worktree.scratch.home.home`.\n    - `task: Optional[str] = None`\n    - `lock: Optional[FileLock] = None`\n    - `worktree: Optional[Worktree] = None`, with `Worktree` from `hscaffold.model.engine.orchestrator.worktree.worktree`.\n    - `git: GitProcess`\n  - `async def prepare(self) -> ScratchArea`:\n    1. Finds the main checkout with `git rev-parse --show-toplevel` in `project`.\n    2. Builds `ScratchHome(checkout)` and awaits `sweep()`.\n    3. Takes `task = home.new_task()` and `lock = home.hold(task)`.\n    4. Creates the worktree with `await home.worktrees.create(task)`: detached at HEAD, with the tracked changes and the untracked, not ignored, files of the checkout copied and staged.\n    5. Sets and returns `area = ScratchArea(kind=ScratchKind.WORKTREE, root=worktree.path, workdir=worktree.path / project.relative_to(checkout) / self._folder_part(), base_tree=worktree.base_tree)`.\n    - It raises:\n      - `SEScratchFolderOutsideError`: the folder is outside the project.\n      - `SEScratchUnavailableError`: the project is not in a Git checkout, Git fails (`SEGitError`) or a file cannot be copied (`OSError`), raised from the cause. The same error is raised when the workdir does not exist in the worktree, for example an ignored folder.\n    - On any failure it leaves no worktree and no lock behind.\n  - `async def verify(self) -> None`: runs `git add -A` in the worktree, then collects the paths of `git diff --cached --name-only -z --no-renames <base_tree>` and of the ignored files `git ls-files --others --ignored --exclude-standard -z`, relative POSIX paths to the worktree, sorted and unique. When there are any it calls `_refuse(paths)`, which raises `SEAgentWriteRefused` with `paths` set, the cause naming the first path and the number of paths. It raises `SEScratchUnavailableError` before `prepare()`. Nothing is ever copied back to the project.\n  - `async def dispose(self) -> None`: removes the worktree through `home.worktrees.remove(worktree)` and frees the lock through `home.free(task, lock)`. It is safe after a failed or partial `prepare()`, without `prepare()`, and twice. Afterwards `git worktree list` names no `scratch-` worktree of this call.\n- Inherited from `ScratchSpace` (`hscaffold.engine.orchestrator.worktree.scratch.scratch`):\n  - The attributes `project` (resolved), `folder` and `area: Optional[ScratchArea]`.\n  - `_folder_part(self) -> Path`, which raises `SEScratchFolderOutsideError`.\n  - `_refuse(self, paths: Sequence[str]) -> None`, which always raises `SEAgentWriteRefused`.\n- Errors, all from `hscaffold.engine.orchestrator.worktree.scratch.exception`:\n  - `SEAgentWriteRefused(paths: Sequence[str], cause: str, action: str)`, with the attribute `paths: List[str]`.\n  - `SEScratchFolderOutsideError` and `SEScratchUnavailableError`, built with `(cause, action)`.\n  - All three subclass `SEScratchError(SEError)`.\n- Models: `ScratchArea`, with the fields `kind`, `root`, `workdir` and `base_tree`, is from `hscaffold.model.engine.orchestrator.worktree.scratch.scratch`, and `ScratchKind` (`EMPTY`, `IN_PLACE`, `WORKTREE`) from `hscaffold.model.engine.orchestrator.worktree.scratch.enums`.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of EmptyFolder: a kind with no tools runs in an empty throwaway folder",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/worktree/scratch/empty/test_empty.py"
    ],
    "brief": "Write the tests of `EmptyFolder`, the empty throwaway folder an agent of a kind with no tools works in, against the interface pinned below. Use a stand-in agent: the test writes into `area.workdir` or leaves it alone.\n\nSpecifications:\n- REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), criterion 5: \"the agent works in an empty throwaway folder beside the main checkout... a file found in it after the run refuses the answer in the same way, and the folder is removed in the same way\". Also criteria 4 and 9.\n- REQ-T06-21 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md): a kind's tools are `none`, `read-only` or `editing`.\n- I-T06-01: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md\n- Platforms: docs/specs/05-non-functional/platforms.md.\n\nWhat to write: `tests/engine/orchestrator/worktree/scratch/empty/test_empty.py`, with one class `TestEmptyFolder`. Build the sample Git repository or plain folder in `tmp_path` yourself, in this file only, in a folder whose name holds a space and a non-ASCII letter. Run every coroutine through `asyncio.run`. Cases:\n- In a Git checkout, `prepare()` returns `kind == ScratchKind.EMPTY`, `root == workdir`, `base_tree is None`, and an empty, existing root in `<checkout parent>/.<checkout name>-hscaffold/`, named `scratch-...`. A project given as a subfolder of the checkout still puts the folder beside the main checkout.\n- In a plain folder outside Git, the root is in `<folder parent>/.<folder name>-hscaffold/`.\n- A `folder` argument is ignored: the workdir is the empty root.\n- A file, or a sub-folder, written in the workdir makes `verify()` raise `SEAgentWriteRefused` naming it. The project is unchanged.\n- An untouched folder passes `verify()`.\n- `dispose()` removes the folder and its lock file, whether `verify()` passed or raised. It is safe twice and safe without `prepare()`.\n- `verify()` before `prepare()` raises `SEScratchUnavailableError`.\n- A leftover `scratch-*` folder with no lock is removed by the next `prepare()`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.worktree.scratch.empty.empty` (src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py):\n- `class EmptyFolder(ScratchSpace)`, with `ScratchSpace` from `hscaffold.engine.orchestrator.worktree.scratch.scratch`. The empty throwaway folder an agent of a kind with no tools works in.\n  - `def __init__(self, project: Path, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None` calls `super().__init__(project, folder)` with no logger and stores its own logger. The folder is ignored, since the agent reads nothing of the project. It sets these attributes:\n    - `home: Optional[ScratchHome] = None`, with `ScratchHome` from `hscaffold.engine.orchestrator.worktree.scratch.home.home`.\n    - `task: Optional[str] = None`\n    - `lock: Optional[FileLock] = None`\n    - `git: GitProcess`\n  - `async def prepare(self) -> ScratchArea`:\n    1. Takes as root the output of `git rev-parse --show-toplevel` in `project` when it exits 0 (through `GitProcess.probe`, then `call`), else `project`, Git missing included.\n    2. Builds `ScratchHome(root)` and awaits `sweep()`.\n    3. Takes `task = home.new_task()` and `lock = home.hold(task)`, then makes the empty folder `home.entry_path(task)`.\n    4. Sets and returns `area = ScratchArea(kind=ScratchKind.EMPTY, root=entry, workdir=entry, base_tree=None)`.\n    - It raises `SEScratchUnavailableError` when the folder cannot be made (`OSError`) or the lock cannot be taken, leaving nothing behind.\n  - `async def verify(self) -> None`: every file or folder found below the folder, as relative POSIX paths, sorted, goes to `_refuse(paths)`, which raises `SEAgentWriteRefused`. It raises `SEScratchUnavailableError` before `prepare()`.\n  - `async def dispose(self) -> None`: removes the folder through `FileTree` and frees the lock through `home.free(task, lock)`. It is safe after a failed or partial `prepare()`, without `prepare()`, and twice.\n- Inherited from `ScratchSpace`:\n  - The attributes `project` (resolved), `folder` and `area: Optional[ScratchArea]`.\n  - `_folder_part(self) -> Path` and `_refuse(self, paths: Sequence[str]) -> None`.\n- Errors, from `hscaffold.engine.orchestrator.worktree.scratch.exception`:\n  - `SEAgentWriteRefused(paths, cause, action)`, with the attribute `paths: List[str]`, its cause naming the first path and the number of paths.\n  - `SEScratchUnavailableError(cause, action)`.\n- Models: `ScratchArea` is from `hscaffold.model.engine.orchestrator.worktree.scratch.scratch`, and `ScratchKind` from `hscaffold.model.engine.orchestrator.worktree.scratch.enums`.",
    "done_when": "The file holds one `TestEmptyFolder` class with every case above, `uv run ruff check tests/engine/orchestrator/worktree/scratch/empty` passes, and once K14 is integrated `uv run pytest tests/engine/orchestrator/worktree/scratch/empty -n 2` passes.",
    "interface": "Module `hscaffold.engine.orchestrator.worktree.scratch.empty.empty` (src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py):\n- `class EmptyFolder(ScratchSpace)`, with `ScratchSpace` from `hscaffold.engine.orchestrator.worktree.scratch.scratch`. The empty throwaway folder an agent of a kind with no tools works in.\n  - `def __init__(self, project: Path, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None` calls `super().__init__(project, folder)` with no logger and stores its own logger. The folder is ignored, since the agent reads nothing of the project. It sets these attributes:\n    - `home: Optional[ScratchHome] = None`, with `ScratchHome` from `hscaffold.engine.orchestrator.worktree.scratch.home.home`.\n    - `task: Optional[str] = None`\n    - `lock: Optional[FileLock] = None`\n    - `git: GitProcess`\n  - `async def prepare(self) -> ScratchArea`:\n    1. Takes as root the output of `git rev-parse --show-toplevel` in `project` when it exits 0 (through `GitProcess.probe`, then `call`), else `project`, Git missing included.\n    2. Builds `ScratchHome(root)` and awaits `sweep()`.\n    3. Takes `task = home.new_task()` and `lock = home.hold(task)`, then makes the empty folder `home.entry_path(task)`.\n    4. Sets and returns `area = ScratchArea(kind=ScratchKind.EMPTY, root=entry, workdir=entry, base_tree=None)`.\n    - It raises `SEScratchUnavailableError` when the folder cannot be made (`OSError`) or the lock cannot be taken, leaving nothing behind.\n  - `async def verify(self) -> None`: every file or folder found below the folder, as relative POSIX paths, sorted, goes to `_refuse(paths)`, which raises `SEAgentWriteRefused`. It raises `SEScratchUnavailableError` before `prepare()`.\n  - `async def dispose(self) -> None`: removes the folder through `FileTree` and frees the lock through `home.free(task, lock)`. It is safe after a failed or partial `prepare()`, without `prepare()`, and twice.\n- Inherited from `ScratchSpace`:\n  - The attributes `project` (resolved), `folder` and `area: Optional[ScratchArea]`.\n  - `_folder_part(self) -> Path` and `_refuse(self, paths: Sequence[str]) -> None`.\n- Errors, from `hscaffold.engine.orchestrator.worktree.scratch.exception`:\n  - `SEAgentWriteRefused(paths, cause, action)`, with the attribute `paths: List[str]`, its cause naming the first path and the number of paths.\n  - `SEScratchUnavailableError(cause, action)`.\n- Models: `ScratchArea` is from `hscaffold.model.engine.orchestrator.worktree.scratch.scratch`, and `ScratchKind` from `hscaffold.model.engine.orchestrator.worktree.scratch.enums`.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of UnisolatedFolder: the digest check of a folder outside Git",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/worktree/scratch/unisolated/test_unisolated.py"
    ],
    "brief": "Write the tests of `UnisolatedFolder`, against the interface pinned below. It is the read-only call in a folder that is not inside a Git checkout: the agent works in the project folder itself, a record of every file's digest before and after the run refuses any change, and a WARNING says that the run is not isolated.\n\nSpecifications:\n- REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), criterion 6 and criterion 9.\n- BR-F2-06: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md\n- UC-F2-05: docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md\n- I-T06-01: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md\n- Platforms: docs/specs/05-non-functional/platforms.md.\n\nWhat to write: `tests/engine/orchestrator/worktree/scratch/unisolated/test_unisolated.py`, with one class `TestUnisolatedFolder`. It uses a plain folder in `tmp_path`, never inside a Git checkout, whose name holds a space and a non-ASCII letter, with a few files and a sub-folder `qa/`. Run every coroutine through `asyncio.run`. Cases:\n- `prepare()` returns `kind == ScratchKind.IN_PLACE`, `root == project` and `base_tree is None`. `workdir` is the project, or `project / \"qa\"` with `folder=Path(\"qa\")`.\n- `prepare()` logs a WARNING whose message holds `not isolated`. Use `caplog` at WARNING.\n- A folder outside the project raises `SEScratchFolderOutsideError`.\n- A file added, changed or removed between `prepare()` and `verify()` makes `verify()` raise `SEAgentWriteRefused` naming the path. Use parametrize. Two changes give two sorted paths.\n- An untouched folder passes `verify()`.\n- `dispose()` removes nothing of the project, and is safe twice and without `prepare()`.\n- `verify()` before `prepare()` raises `SEScratchUnavailableError`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.worktree.scratch.unisolated.unisolated` (src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py):\n- `class UnisolatedFolder(ScratchSpace)`, with `ScratchSpace` from `hscaffold.engine.orchestrator.worktree.scratch.scratch`. A read-only call in a folder outside Git: the project folder itself, checked by the digests of its files before and after the run.\n  - `def __init__(self, project: Path, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None` calls `super().__init__(project, folder)` with no logger, stores its own logger, and sets these attributes:\n    - `digest: FolderDigest`: `FolderDigest(self.project)`, with `FolderDigest` from `hscaffold.engine.orchestrator.worktree.scratch.digest.digest`.\n    - `before: List[FileDigest] = []`, with `FileDigest` from `hscaffold.model.module.adoption.inference.digest.digest`.\n  - `async def prepare(self) -> ScratchArea`: logs at WARNING that the run in the project is not isolated, the message holding the words `not isolated`. It takes `before = digest.snapshot()` of the whole project, then sets and returns `area = ScratchArea(kind=ScratchKind.IN_PLACE, root=project, workdir=project / self._folder_part(), base_tree=None)`. It raises `SEScratchFolderOutsideError` when the folder is outside the project, and `SEScratchUnavailableError`, from the cause, when the project cannot be digested (`OSError`, `SEFileDigestInvalidPath`).\n  - `async def verify(self) -> None`: `changed = digest.changed(before, digest.snapshot())`. When any path changed it calls `_refuse(changed)`, which raises `SEAgentWriteRefused`. It raises `SEScratchUnavailableError` before `prepare()`, or when the second snapshot cannot be taken.\n  - `async def dispose(self) -> None`: removes nothing, since the project is the caller's, and clears `before`. It is safe without `prepare()` and twice.\n- Inherited from `ScratchSpace`:\n  - The attributes `project` (resolved), `folder` and `area: Optional[ScratchArea]`.\n  - `_folder_part(self) -> Path`, which raises `SEScratchFolderOutsideError`.\n  - `_refuse(self, paths: Sequence[str]) -> None`.\n- Errors, from `hscaffold.engine.orchestrator.worktree.scratch.exception`:\n  - `SEAgentWriteRefused(paths, cause, action)`, with the attribute `paths: List[str]`, its cause naming the first path and the number of paths.\n  - `SEScratchFolderOutsideError` and `SEScratchUnavailableError`.\n- Models: `ScratchArea` is from `hscaffold.model.engine.orchestrator.worktree.scratch.scratch`, and `ScratchKind` from `hscaffold.model.engine.orchestrator.worktree.scratch.enums`.",
    "done_when": "The file holds one `TestUnisolatedFolder` class with every case above, `uv run ruff check tests/engine/orchestrator/worktree/scratch/unisolated` passes, and once K15 is integrated `uv run pytest tests/engine/orchestrator/worktree/scratch/unisolated -n 2` passes.",
    "interface": "Module `hscaffold.engine.orchestrator.worktree.scratch.unisolated.unisolated` (src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py):\n- `class UnisolatedFolder(ScratchSpace)`, with `ScratchSpace` from `hscaffold.engine.orchestrator.worktree.scratch.scratch`. A read-only call in a folder outside Git: the project folder itself, checked by the digests of its files before and after the run.\n  - `def __init__(self, project: Path, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None` calls `super().__init__(project, folder)` with no logger, stores its own logger, and sets these attributes:\n    - `digest: FolderDigest`: `FolderDigest(self.project)`, with `FolderDigest` from `hscaffold.engine.orchestrator.worktree.scratch.digest.digest`.\n    - `before: List[FileDigest] = []`, with `FileDigest` from `hscaffold.model.module.adoption.inference.digest.digest`.\n  - `async def prepare(self) -> ScratchArea`: logs at WARNING that the run in the project is not isolated, the message holding the words `not isolated`. It takes `before = digest.snapshot()` of the whole project, then sets and returns `area = ScratchArea(kind=ScratchKind.IN_PLACE, root=project, workdir=project / self._folder_part(), base_tree=None)`. It raises `SEScratchFolderOutsideError` when the folder is outside the project, and `SEScratchUnavailableError`, from the cause, when the project cannot be digested (`OSError`, `SEFileDigestInvalidPath`).\n  - `async def verify(self) -> None`: `changed = digest.changed(before, digest.snapshot())`. When any path changed it calls `_refuse(changed)`, which raises `SEAgentWriteRefused`. It raises `SEScratchUnavailableError` before `prepare()`, or when the second snapshot cannot be taken.\n  - `async def dispose(self) -> None`: removes nothing, since the project is the caller's, and clears `before`. It is safe without `prepare()` and twice.\n- Inherited from `ScratchSpace`:\n  - The attributes `project` (resolved), `folder` and `area: Optional[ScratchArea]`.\n  - `_folder_part(self) -> Path`, which raises `SEScratchFolderOutsideError`.\n  - `_refuse(self, paths: Sequence[str]) -> None`.\n- Errors, from `hscaffold.engine.orchestrator.worktree.scratch.exception`:\n  - `SEAgentWriteRefused(paths, cause, action)`, with the attribute `paths: List[str]`, its cause naming the first path and the number of paths.\n  - `SEScratchFolderOutsideError` and `SEScratchUnavailableError`.\n- Models: `ScratchArea` is from `hscaffold.model.engine.orchestrator.worktree.scratch.scratch`, and `ScratchKind` from `hscaffold.model.engine.orchestrator.worktree.scratch.enums`.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of ScratchChoice: which area a call gets",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/worktree/scratch/choice/test_choice.py"
    ],
    "brief": "Write the tests of `ScratchChoice`, which gives a one-off call its throwaway area, against the interface pinned below:\n- a kind with no tools gets an empty folder;\n- a read-only kind gets a throwaway worktree when the project is in a Git checkout, and the in-place digest check otherwise.\n\nSpecifications:\n- REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), criteria 1, 5 and 6.\n- REQ-T06-21 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md): a kind's tools say which folder its agent works in.\n- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md\n\nWhat to write: `tests/engine/orchestrator/worktree/scratch/choice/test_choice.py`, with one class `TestScratchChoice`. Build the sample Git repository and the plain folder in `tmp_path` in this file only, and run every coroutine through `asyncio.run`. Cases:\n- `for_no_tools(project)` returns an `EmptyFolder` whose `project` is the resolved project.\n- `for_read_only(checkout)` returns a `ThrowawayWorktree`, and `for_read_only(checkout / \"qa\", Path(\"x\"))` returns one too, keeping the folder.\n- `for_read_only(plain_folder)` returns an `UnisolatedFolder`.\n- `ScratchChoice(GitProcess(executable=\"git-missing-for-test\"))` is not part of the interface: do not test a missing Git through a constructor argument.\n- No area is prepared by the choice: no `.<name>-hscaffold` folder exists after it.\n\nInterface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.worktree.scratch.choice.choice` (src/hscaffold/engine/orchestrator/worktree/scratch/choice/choice.py):\n- `class ScratchChoice`, which gives a one-off agent call the throwaway area its kind's tools call for.\n  - `def __init__(self, logger: Optional[Logger] = None) -> None` sets the attributes `git: GitProcess` (from `hscaffold.core.git.process.process`) and `logger`.\n  - Publicly exposed, sync:\n    - `def for_no_tools(self, project: Path) -> ScratchSpace`: returns `EmptyFolder(project)`, not prepared.\n  - Publicly exposed, async:\n    - `async def for_read_only(self, project: Path, folder: Optional[Path] = None) -> ScratchSpace`: returns `ThrowawayWorktree(project, folder)` when `git rev-parse --show-toplevel`, run through `GitProcess.probe` in `project`, exits 0. Otherwise it returns `UnisolatedFolder(project, folder)`. When Git is missing (`SEGitError` raised by `probe`), it logs at WARNING and returns an `UnisolatedFolder`. Nothing is prepared.\n- The returned classes:\n  - `ScratchSpace`: `hscaffold.engine.orchestrator.worktree.scratch.scratch`, abstract, with the attributes `project` (resolved), `folder` and `area`, and the async `prepare() -> ScratchArea`, `verify() -> None` and `dispose() -> None`.\n  - `EmptyFolder`: `hscaffold.engine.orchestrator.worktree.scratch.empty.empty`.\n  - `ThrowawayWorktree`: `hscaffold.engine.orchestrator.worktree.scratch.tree.tree`.\n  - `UnisolatedFolder`: `hscaffold.engine.orchestrator.worktree.scratch.unisolated.unisolated`.\n  - Each is built with `(project: Path, folder: Optional[Path] = None)` and no logger.",
    "done_when": "The file holds one `TestScratchChoice` class with the cases above, `uv run ruff check tests/engine/orchestrator/worktree/scratch/choice` passes, and once K16 is integrated `uv run pytest tests/engine/orchestrator/worktree/scratch/choice -n 2` passes.",
    "interface": "Module `hscaffold.engine.orchestrator.worktree.scratch.choice.choice` (src/hscaffold/engine/orchestrator/worktree/scratch/choice/choice.py):\n- `class ScratchChoice`, which gives a one-off agent call the throwaway area its kind's tools call for.\n  - `def __init__(self, logger: Optional[Logger] = None) -> None` sets the attributes `git: GitProcess` (from `hscaffold.core.git.process.process`) and `logger`.\n  - Publicly exposed, sync:\n    - `def for_no_tools(self, project: Path) -> ScratchSpace`: returns `EmptyFolder(project)`, not prepared.\n  - Publicly exposed, async:\n    - `async def for_read_only(self, project: Path, folder: Optional[Path] = None) -> ScratchSpace`: returns `ThrowawayWorktree(project, folder)` when `git rev-parse --show-toplevel`, run through `GitProcess.probe` in `project`, exits 0. Otherwise it returns `UnisolatedFolder(project, folder)`. When Git is missing (`SEGitError` raised by `probe`), it logs at WARNING and returns an `UnisolatedFolder`. Nothing is prepared.\n- The returned classes:\n  - `ScratchSpace`: `hscaffold.engine.orchestrator.worktree.scratch.scratch`, abstract, with the attributes `project` (resolved), `folder` and `area`, and the async `prepare() -> ScratchArea`, `verify() -> None` and `dispose() -> None`.\n  - `EmptyFolder`: `hscaffold.engine.orchestrator.worktree.scratch.empty.empty`.\n  - `ThrowawayWorktree`: `hscaffold.engine.orchestrator.worktree.scratch.tree.tree`.\n  - `UnisolatedFolder`: `hscaffold.engine.orchestrator.worktree.scratch.unisolated.unisolated`.\n  - Each is built with `(project: Path, folder: Optional[Path] = None)` and no logger.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "The ScratchArea model, the ScratchKind enum and their exceptions",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/engine/orchestrator/worktree/scratch/__init__.py",
      "src/hscaffold/model/engine/orchestrator/worktree/scratch/enums.py",
      "src/hscaffold/model/engine/orchestrator/worktree/scratch/scratch.py",
      "src/hscaffold/model/engine/orchestrator/worktree/scratch/exception/__init__.py",
      "src/hscaffold/model/engine/orchestrator/worktree/scratch/exception/scratch_area_exceptions.py"
    ],
    "brief": "Create the Pydantic model of one throwaway area of a read-only agent call, its enum and its exceptions, as pinned below, so that K01's tests pass.\n\nSpecifications:\n- REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), criteria 1, 5 and 6.\n- I-T06-01: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md\n- Repository layout (docs/specs/03-technical/repository-layout.md): models live in `model/<layer>/<folder>/<entity>/`.\n\nFollow AGENT.md, \"Pydantic models\", \"Exceptions\" and \"Messages\":\n- every field has a `Field(description=...)` and a `mode=\"before\"` validator that raises its own exception, with no `@classmethod`;\n- the model imports only `hscaffold.model` and `hscaffold.core.exception`, and never logs;\n- the enum is `@unique`, and its members are listed under `Attributes:`;\n- the exceptions are in one grouped file, the base first and the others sorted, re-exported by a sorted `__all__`.\nMirror `src/hscaffold/model/engine/orchestrator/worktree/worktree.py` (the `Worktree` model) for the kebab-case aliases and the path and object-id validators.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.engine.orchestrator.worktree.scratch.enums` (src/hscaffold/model/engine/orchestrator/worktree/scratch/enums.py):\n- `@unique class ScratchKind(StrEnum)`, with these members:\n  - `EMPTY = \"empty\"`: an empty throwaway folder, for a kind with no tools.\n  - `IN_PLACE = \"in-place\"`: the project folder itself, outside Git, checked by digests.\n  - `WORKTREE = \"worktree\"`: a throwaway worktree beside the main checkout.\n\nModule `hscaffold.model.engine.orchestrator.worktree.scratch.scratch` (src/hscaffold/model/engine/orchestrator/worktree/scratch/scratch.py):\n- `class ScratchArea(BaseModel)`, the one throwaway area of a read-only agent call.\n  - `model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`\n  - `OBJECT_ID_PATTERN: ClassVar[str] = r\"[0-9a-f]{40}|[0-9a-f]{64}\"`\n  - Fields:\n    - `kind: ScratchKind`: required, key `kind`.\n    - `root: Path`: required, absolute, key `root`. The throwaway worktree, the empty folder, or the project folder in place.\n    - `workdir: Path`: required, absolute, key `workdir`. The folder the agent works in, the root or a folder below it.\n    - `base_tree: Optional[str] = None`: key `base-tree`. The Git tree the worktree was made with.\n  - Validators, all `@field_validator(..., mode=\"before\")` with no `@classmethod`:\n    - `validate_kind(cls, value: Union[ScratchKind, JsonValue]) -> ScratchKind`: accepts a `ScratchKind` or its value, stripped. Anything else raises `SEScratchAreaInvalidKind`.\n    - `validate_root(cls, value: Union[Path, JsonValue]) -> str`: accepts a non-empty str or Path that is absolute once stripped and returns it as a str. Anything else raises `SEScratchAreaInvalidRoot`.\n    - `validate_workdir(cls, value: Union[Path, JsonValue]) -> str`: the same rule, raising `SEScratchAreaInvalidWorkdir`.\n    - `validate_base_tree(cls, value: Optional[JsonValue]) -> Optional[str]`: `None` gives `None`. A str that matches `OBJECT_ID_PATTERN` once stripped and lower-cased is returned lower-cased. Anything else, the empty string included, raises `SEScratchAreaInvalidBaseTree`.\n  - `@model_validator(mode=\"after\") validate_area(self) -> ScratchArea`:\n    - A workdir that is neither the root nor below it (`Path.is_relative_to`) raises `SEScratchAreaWorkdirOutsideRoot`.\n    - A `base_tree` that is set while the kind is not `WORKTREE`, or missing while it is, raises `SEScratchAreaBaseTreeMismatch`.\n\nPackage `hscaffold.model.engine.orchestrator.worktree.scratch.exception`:\n- Its `__init__.py` re-exports every exception in a sorted `__all__`.\n- They are defined in `scratch_area_exceptions.py`. `SEInvalidScratchAreaException(SEInvalidModelException)` comes first, imported from `hscaffold.core.exception`, then, each subclassing it and built with `(cause: str, action: str)`: `SEScratchAreaBaseTreeMismatch`, `SEScratchAreaInvalidBaseTree`, `SEScratchAreaInvalidKind`, `SEScratchAreaInvalidRoot`, `SEScratchAreaInvalidWorkdir` and `SEScratchAreaWorkdirOutsideRoot`.",
    "done_when": "`uv run pytest tests/model/engine/orchestrator/worktree/scratch -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src` reports nothing for the new files.",
    "interface": "Module `hscaffold.model.engine.orchestrator.worktree.scratch.enums` (src/hscaffold/model/engine/orchestrator/worktree/scratch/enums.py):\n- `@unique class ScratchKind(StrEnum)`, with these members:\n  - `EMPTY = \"empty\"`: an empty throwaway folder, for a kind with no tools.\n  - `IN_PLACE = \"in-place\"`: the project folder itself, outside Git, checked by digests.\n  - `WORKTREE = \"worktree\"`: a throwaway worktree beside the main checkout.\n\nModule `hscaffold.model.engine.orchestrator.worktree.scratch.scratch` (src/hscaffold/model/engine/orchestrator/worktree/scratch/scratch.py):\n- `class ScratchArea(BaseModel)`, the one throwaway area of a read-only agent call.\n  - `model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`\n  - `OBJECT_ID_PATTERN: ClassVar[str] = r\"[0-9a-f]{40}|[0-9a-f]{64}\"`\n  - Fields:\n    - `kind: ScratchKind`: required, key `kind`.\n    - `root: Path`: required, absolute, key `root`. The throwaway worktree, the empty folder, or the project folder in place.\n    - `workdir: Path`: required, absolute, key `workdir`. The folder the agent works in, the root or a folder below it.\n    - `base_tree: Optional[str] = None`: key `base-tree`. The Git tree the worktree was made with.\n  - Validators, all `@field_validator(..., mode=\"before\")` with no `@classmethod`:\n    - `validate_kind(cls, value: Union[ScratchKind, JsonValue]) -> ScratchKind`: accepts a `ScratchKind` or its value, stripped. Anything else raises `SEScratchAreaInvalidKind`.\n    - `validate_root(cls, value: Union[Path, JsonValue]) -> str`: accepts a non-empty str or Path that is absolute once stripped and returns it as a str. Anything else raises `SEScratchAreaInvalidRoot`.\n    - `validate_workdir(cls, value: Union[Path, JsonValue]) -> str`: the same rule, raising `SEScratchAreaInvalidWorkdir`.\n    - `validate_base_tree(cls, value: Optional[JsonValue]) -> Optional[str]`: `None` gives `None`. A str that matches `OBJECT_ID_PATTERN` once stripped and lower-cased is returned lower-cased. Anything else, the empty string included, raises `SEScratchAreaInvalidBaseTree`.\n  - `@model_validator(mode=\"after\") validate_area(self) -> ScratchArea`:\n    - A workdir that is neither the root nor below it (`Path.is_relative_to`) raises `SEScratchAreaWorkdirOutsideRoot`.\n    - A `base_tree` that is set while the kind is not `WORKTREE`, or missing while it is, raises `SEScratchAreaBaseTreeMismatch`.\n\nPackage `hscaffold.model.engine.orchestrator.worktree.scratch.exception`:\n- Its `__init__.py` re-exports every exception in a sorted `__all__`.\n- They are defined in `scratch_area_exceptions.py`. `SEInvalidScratchAreaException(SEInvalidModelException)` comes first, imported from `hscaffold.core.exception`, then, each subclassing it and built with `(cause: str, action: str)`: `SEScratchAreaBaseTreeMismatch`, `SEScratchAreaInvalidBaseTree`, `SEScratchAreaInvalidKind`, `SEScratchAreaInvalidRoot`, `SEScratchAreaInvalidWorkdir` and `SEScratchAreaWorkdirOutsideRoot`.",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "Move FolderDigest into the engine and repoint ConventionInference",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/worktree/scratch/digest/__init__.py",
      "src/hscaffold/engine/orchestrator/worktree/scratch/digest/digest.py",
      "src/hscaffold/module/adoption/inference/digest/__init__.py",
      "src/hscaffold/module/adoption/inference/digest/digest.py",
      "src/hscaffold/module/adoption/inference/inference/inference.py"
    ],
    "brief": "Move `FolderDigest`, unchanged, from `src/hscaffold/module/adoption/inference/digest/digest.py` to `src/hscaffold/engine/orchestrator/worktree/scratch/digest/digest.py`. REQ-T06-23 criterion 6 says the digest check is kept for a folder outside Git and moved into the engine, which the engine's throwaway areas use.\n\nSpecifications:\n- REQ-T06-23: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md\n- BR-F2-06: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md\n- UC-F2-05: docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md\n- Layers (D54, AGENT.md): the module layer may import the engine, never the reverse.\n\nWhat to do:\n- Create `src/hscaffold/engine/orchestrator/worktree/scratch/digest/__init__.py` (empty) and `digest.py`, holding the class as it is today.\n- Delete both files of `src/hscaffold/module/adoption/inference/digest/`.\n- In `src/hscaffold/module/adoption/inference/inference/inference.py`, change only the import of `FolderDigest` to the new path, and keep its behaviour: T9.21 removes this use later.\n- `FileDigest` stays in `hscaffold.model.module.adoption.inference.digest.digest`. The `layer-imports` rule lets the engine import any `model` package, so do not move it.\n\nThe package `hscaffold.engine.orchestrator.worktree.scratch` itself (its `__init__.py`) belongs to K10, which may not be integrated yet. If it is missing when you run the tests, report it in `blocked_by` rather than creating it.\n\nInterface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.worktree.scratch.digest.digest` (src/hscaffold/engine/orchestrator/worktree/scratch/digest/digest.py), moved unchanged from `hscaffold.module.adoption.inference.digest.digest`, which no longer exists:\n- `class FolderDigest`, the digests of every file of one folder, taken before and after a run.\n  - `def __init__(self, root: Path, logger: Optional[Logger] = None) -> None` sets the attributes `root: Path` and `logger: Logger`.\n  - `def snapshot(self) -> List[FileDigest]`: the sha256 of every file under `root`, `.git` included, sorted by the path relative to `root` with `/`.\n    - A symlink is never followed: its target text is digested.\n    - A pipe or a socket is never opened: its file type is digested.\n    - It raises `OSError` when a folder cannot be listed or a file cannot be read, and `SEFileDigestInvalidPath` when a file name holds a backslash.\n  - `def changed(self, before: Sequence[FileDigest], after: Sequence[FileDigest]) -> List[str]`: the sorted paths added, removed or with another digest. It logs at WARNING when there are any, and at DEBUG otherwise.\n- `FileDigest` stays in `hscaffold.model.module.adoption.inference.digest.digest`, unchanged: fields `path: str` and `sha256: str`, frozen. Its exceptions, among them `SEFileDigestInvalidPath`, are in `hscaffold.model.module.adoption.inference.digest.exception`.\n- `ConventionInference` (`hscaffold.module.adoption.inference.inference.inference`) imports `FolderDigest` from the new path, and its behaviour does not change.",
    "done_when": "`uv run pytest tests/engine/orchestrator/worktree/scratch/digest -n 2`, `uv run pytest tests/module/adoption/inference -n 2` and `uv run pytest tests/convention -n 2` pass, and `src/hscaffold/module/adoption/inference/digest/` no longer exists.",
    "interface": "Module `hscaffold.engine.orchestrator.worktree.scratch.digest.digest` (src/hscaffold/engine/orchestrator/worktree/scratch/digest/digest.py), moved unchanged from `hscaffold.module.adoption.inference.digest.digest`, which no longer exists:\n- `class FolderDigest`, the digests of every file of one folder, taken before and after a run.\n  - `def __init__(self, root: Path, logger: Optional[Logger] = None) -> None` sets the attributes `root: Path` and `logger: Logger`.\n  - `def snapshot(self) -> List[FileDigest]`: the sha256 of every file under `root`, `.git` included, sorted by the path relative to `root` with `/`.\n    - A symlink is never followed: its target text is digested.\n    - A pipe or a socket is never opened: its file type is digested.\n    - It raises `OSError` when a folder cannot be listed or a file cannot be read, and `SEFileDigestInvalidPath` when a file name holds a backslash.\n  - `def changed(self, before: Sequence[FileDigest], after: Sequence[FileDigest]) -> List[str]`: the sorted paths added, removed or with another digest. It logs at WARNING when there are any, and at DEBUG otherwise.\n- `FileDigest` stays in `hscaffold.model.module.adoption.inference.digest.digest`, unchanged: fields `path: str` and `sha256: str`, frozen. Its exceptions, among them `SEFileDigestInvalidPath`, are in `hscaffold.model.module.adoption.inference.digest.exception`.\n- `ConventionInference` (`hscaffold.module.adoption.inference.inference.inference`) imports `FolderDigest` from the new path, and its behaviour does not change.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "The scratch error family and the ScratchSpace base",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K09"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/worktree/scratch/__init__.py",
      "src/hscaffold/engine/orchestrator/worktree/scratch/scratch.py",
      "src/hscaffold/engine/orchestrator/worktree/scratch/exception/__init__.py",
      "src/hscaffold/engine/orchestrator/worktree/scratch/exception/scratch_errors.py"
    ],
    "brief": "Create the package `hscaffold.engine.orchestrator.worktree.scratch`, its error family with `SEAgentWriteRefused`, and the abstract base `ScratchSpace` that every throwaway area subclasses, as pinned below, so that K02's tests pass.\n\nSpecifications:\n- REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), criteria 2 and 3: the refusal names the first path and the number of paths, and nothing is copied back.\n- I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md): `SEAgentWriteRefused`, not retried.\n- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md\n- Repository layout: docs/specs/03-technical/repository-layout.md (the orchestrator's worktrees in `engine/orchestrator/worktree/`).\n\nFollow AGENT.md:\n- \"Exceptions\": one family per `<domain>_errors.py`, the base first, re-exported by a sorted `__all__`.\n- \"Messages\": one sentence per line, the first ending with `# noqa: E501`.\n- \"Logging\": ERROR just before the raise of `_refuse`, the logger stored by the class itself.\n- The two banners, with the sync helpers before the async ones.\n- Google docstrings.\nMirror `src/hscaffold/engine/orchestrator/worktree/exception/worktree_errors.py` and `src/hscaffold/module/adoption/inference/exception/inference_errors.py` (an error that carries its paths).\n\nInterface (the tests and the code meet on it): Package `hscaffold.engine.orchestrator.worktree.scratch.exception` (src/hscaffold/engine/orchestrator/worktree/scratch/exception/__init__.py):\n- It re-exports a sorted `__all__ = [\"SEAgentWriteRefused\", \"SEScratchError\", \"SEScratchFolderOutsideError\", \"SEScratchUnavailableError\"]`.\n- They are defined in `scratch_errors.py`, the base first:\n  - `class SEScratchError(SEError)`, with `SEError` from `hscaffold.core.exception`. `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE`, with `ExitCode` from `hscaffold.core.exception.enums`. The base of every error raised while a one-off call prepares, verifies or disposes of its throwaway area.\n  - `class SEAgentWriteRefused(SEScratchError)`, with `EXIT_CODE = ExitCode.FAILURE`. Raised when a read-only agent changed its throwaway area.\n    - `def __init__(self, paths: Sequence[str], cause: str, action: str) -> None` calls `super().__init__(cause, action)` and sets `self.paths: List[str] = list(paths)`, the relative POSIX paths that changed, in sorted order.\n  - `class SEScratchFolderOutsideError(SEScratchError)`, with `EXIT_CODE = ExitCode.FAILURE`, built with `(cause: str, action: str)`. Raised when the folder named for the agent is not inside the project.\n  - `class SEScratchUnavailableError(SEScratchError)`, with `EXIT_CODE = ExitCode.FAILURE`, built with `(cause: str, action: str)`. Raised when the throwaway area cannot be made, or is verified before it is prepared.\n\nModule `hscaffold.engine.orchestrator.worktree.scratch.scratch` (src/hscaffold/engine/orchestrator/worktree/scratch/scratch.py):\n- `class ScratchSpace(ABC)`, the throwaway area one read-only agent call works in.\n  - `def __init__(self, project: Path, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None` sets these attributes:\n    - `project: Path`: `project.resolve()`.\n    - `folder: Optional[Path]`: as given, relative to the project or absolute inside it. `None` means the project itself.\n    - `area: Optional[ScratchArea] = None`: set by `prepare()`. `ScratchArea` is from `hscaffold.model.engine.orchestrator.worktree.scratch.scratch`.\n    - `logger`: `logger if logger else getLogger(__name__)`.\n  - Internal helpers, sync:\n    - `_folder_part(self) -> Path`: the folder relative to the project, `Path(\".\")` when `folder` is `None`. It raises `SEScratchFolderOutsideError` when an absolute folder is not below the project, or when a relative one leaves it with `..`.\n    - `_refuse(self, paths: Sequence[str]) -> None`: logs at ERROR and always raises `SEAgentWriteRefused(paths, cause, action)`.\n      - The cause holds the number of paths and the first path, for example `A read-only agent changed 2 paths of its throwaway area, the first 'notes.txt'.`.\n      - The action says that nothing was copied to the project and to check the agent's tools.\n  - Publicly exposed, all abstract and async:\n    - `async def prepare(self) -> ScratchArea`: makes the area, sets `area` and returns it.\n    - `async def verify(self) -> None`: refuses any change since `prepare()` through `_refuse`. It raises `SEScratchUnavailableError` when called before `prepare()`.\n    - `async def dispose(self) -> None`: removes what `prepare()` made. It is safe after a failed or partial `prepare()` and safe to call twice.",
    "done_when": "`uv run pytest tests/engine/orchestrator/worktree/scratch/exception -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src` reports nothing for the new files.",
    "interface": "Package `hscaffold.engine.orchestrator.worktree.scratch.exception` (src/hscaffold/engine/orchestrator/worktree/scratch/exception/__init__.py):\n- It re-exports a sorted `__all__ = [\"SEAgentWriteRefused\", \"SEScratchError\", \"SEScratchFolderOutsideError\", \"SEScratchUnavailableError\"]`.\n- They are defined in `scratch_errors.py`, the base first:\n  - `class SEScratchError(SEError)`, with `SEError` from `hscaffold.core.exception`. `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE`, with `ExitCode` from `hscaffold.core.exception.enums`. The base of every error raised while a one-off call prepares, verifies or disposes of its throwaway area.\n  - `class SEAgentWriteRefused(SEScratchError)`, with `EXIT_CODE = ExitCode.FAILURE`. Raised when a read-only agent changed its throwaway area.\n    - `def __init__(self, paths: Sequence[str], cause: str, action: str) -> None` calls `super().__init__(cause, action)` and sets `self.paths: List[str] = list(paths)`, the relative POSIX paths that changed, in sorted order.\n  - `class SEScratchFolderOutsideError(SEScratchError)`, with `EXIT_CODE = ExitCode.FAILURE`, built with `(cause: str, action: str)`. Raised when the folder named for the agent is not inside the project.\n  - `class SEScratchUnavailableError(SEScratchError)`, with `EXIT_CODE = ExitCode.FAILURE`, built with `(cause: str, action: str)`. Raised when the throwaway area cannot be made, or is verified before it is prepared.\n\nModule `hscaffold.engine.orchestrator.worktree.scratch.scratch` (src/hscaffold/engine/orchestrator/worktree/scratch/scratch.py):\n- `class ScratchSpace(ABC)`, the throwaway area one read-only agent call works in.\n  - `def __init__(self, project: Path, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None` sets these attributes:\n    - `project: Path`: `project.resolve()`.\n    - `folder: Optional[Path]`: as given, relative to the project or absolute inside it. `None` means the project itself.\n    - `area: Optional[ScratchArea] = None`: set by `prepare()`. `ScratchArea` is from `hscaffold.model.engine.orchestrator.worktree.scratch.scratch`.\n    - `logger`: `logger if logger else getLogger(__name__)`.\n  - Internal helpers, sync:\n    - `_folder_part(self) -> Path`: the folder relative to the project, `Path(\".\")` when `folder` is `None`. It raises `SEScratchFolderOutsideError` when an absolute folder is not below the project, or when a relative one leaves it with `..`.\n    - `_refuse(self, paths: Sequence[str]) -> None`: logs at ERROR and always raises `SEAgentWriteRefused(paths, cause, action)`.\n      - The cause holds the number of paths and the first path, for example `A read-only agent changed 2 paths of its throwaway area, the first 'notes.txt'.`.\n      - The action says that nothing was copied to the project and to check the agent's tools.\n  - Publicly exposed, all abstract and async:\n    - `async def prepare(self) -> ScratchArea`: makes the area, sets `area` and returns it.\n    - `async def verify(self) -> None`: refuses any change since `prepare()` through `_refuse`. It raises `SEScratchUnavailableError` when called before `prepare()`.\n    - `async def dispose(self) -> None`: removes what `prepare()` made. It is safe after a failed or partial `prepare()` and safe to call twice.",
    "wave": 3
  },
  {
    "id": "K12",
    "title": "ScratchHome: the locks, the folder beside the checkout and the sweep of leftovers",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K10"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/worktree/scratch/home/__init__.py",
      "src/hscaffold/engine/orchestrator/worktree/scratch/home/home.py"
    ],
    "brief": "Create `ScratchHome` as pinned below, so that K04's tests pass. It places the throwaway areas in the waves' folder beside the main checkout, by reusing `WorktreeFolder` (`src/hscaffold/engine/orchestrator/worktree/worktree.py`) unchanged under the reserved ticket name `scratch`.\n\nIt tells a leftover of a killed command from an area in use by the OS file lock `FileLock` (`src/hscaffold/core/file/lock/lock.py`), which the system drops when its holder dies, even when the holder is killed. A lock that can be taken, or is missing, means the call that made the area has ended.\n\nSpecifications:\n- REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), criteria 1, 4 and 9.\n- REQ-T06-04 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md): beside the main checkout, never in a temporary folder of the system.\n- NFR-REL-08: docs/specs/05-non-functional/reliability-and-repeatability.md\n- Platforms: docs/specs/05-non-functional/platforms.md. Use no POSIX-only call: the PID only names the task, and liveness is the lock.\n\nRules (AGENT.md):\n- Git runs only through `GitProcess`.\n- Folders are removed through `FileTree`.\n- Logging: DEBUG for the steps, INFO for what was removed, WARNING for a recovered Git failure, ERROR just before each raise.\n- The two banners, with the sync public methods before the async ones.\n- No logger is passed to the classes it builds.\n\nInterface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.worktree.scratch.home.home` (src/hscaffold/engine/orchestrator/worktree/scratch/home/home.py):\n- `class ScratchHome`, the folder beside the main checkout that holds the throwaway areas of one-off calls, with their locks.\n  - `TICKET: ClassVar[str] = \"scratch\"`: the reserved ticket name given to `WorktreeFolder`.\n  - `LOCK_SUFFIX: ClassVar[str] = \".lock\"`\n  - `def __init__(self, root: Path, logger: Optional[Logger] = None) -> None` sets these attributes:\n    - `root: Path`: `root.resolve()`, the main checkout, or the project folder outside Git.\n    - `worktrees: WorktreeFolder`: `WorktreeFolder(root, TICKET)`, from `hscaffold.engine.orchestrator.worktree.worktree`.\n    - `git: GitProcess`: from `hscaffold.core.git.process.process`.\n    - `tree: FileTree`: from `hscaffold.core.file.tree.tree`.\n    - `logger`.\n  - Publicly exposed, sync:\n    - `@property path -> Path`: `self.worktrees.path`, that is `root.parent / f\".{root.name}-hscaffold\"`. It is never in the system's temporary folder relative to the checkout.\n    - `def new_task(self) -> str`: `f\"{os.getpid()}-{secrets.token_hex(4)}\"`.\n    - `def entry_path(self, task: str) -> Path`: `self.worktrees.worktree_path(task)`, that is `path / f\"scratch-{task}\"`.\n    - `def lock_path(self, task: str) -> Path`: `path / f\"scratch-{task}.lock\"`.\n    - `def hold(self, task: str) -> FileLock`: creates `path` and the lock file and takes the lock with `FileLock.try_acquire()`, with `FileLock` from `hscaffold.core.file.lock.lock`. It returns the held lock, and raises `SEScratchUnavailableError` (from `hscaffold.engine.orchestrator.worktree.scratch.exception`) when `try_acquire()` is `False` or raises `SELockUnavailableError`.\n    - `def free(self, task: str, lock: FileLock) -> None`: releases the lock, deletes its file and removes `path` when it is empty. It is safe twice and never raises `OSError`.\n  - Publicly exposed, async:\n    - `async def sweep(self) -> int`: removes every leftover area. An entry folder `scratch-<task>` under `path` is a leftover when its lock file is missing, or when its lock can be taken (its holder ended, even killed).\n      - For each leftover, in this order: `git worktree remove --force <entry>` through `GitProcess.probe` in `root`, then the folder through `FileTree` if it is still there, then its lock file, the lock released first.\n      - A lock file with no entry, whose lock can be taken, is deleted.\n      - Then it runs `git worktree prune` through `probe`.\n      - An entry whose lock another holder keeps is never touched, nor any folder that does not start with `scratch-`.\n      - A Git failure (`SEGitError`, Git missing, or not a Git checkout) is logged at WARNING and never raised.\n      - It returns the number of entries removed. A second call returns 0.",
    "done_when": "`uv run pytest tests/engine/orchestrator/worktree/scratch/home -n 2`, `uv run pytest tests/engine/orchestrator/worktree -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src` reports nothing for the new files.",
    "interface": "Module `hscaffold.engine.orchestrator.worktree.scratch.home.home` (src/hscaffold/engine/orchestrator/worktree/scratch/home/home.py):\n- `class ScratchHome`, the folder beside the main checkout that holds the throwaway areas of one-off calls, with their locks.\n  - `TICKET: ClassVar[str] = \"scratch\"`: the reserved ticket name given to `WorktreeFolder`.\n  - `LOCK_SUFFIX: ClassVar[str] = \".lock\"`\n  - `def __init__(self, root: Path, logger: Optional[Logger] = None) -> None` sets these attributes:\n    - `root: Path`: `root.resolve()`, the main checkout, or the project folder outside Git.\n    - `worktrees: WorktreeFolder`: `WorktreeFolder(root, TICKET)`, from `hscaffold.engine.orchestrator.worktree.worktree`.\n    - `git: GitProcess`: from `hscaffold.core.git.process.process`.\n    - `tree: FileTree`: from `hscaffold.core.file.tree.tree`.\n    - `logger`.\n  - Publicly exposed, sync:\n    - `@property path -> Path`: `self.worktrees.path`, that is `root.parent / f\".{root.name}-hscaffold\"`. It is never in the system's temporary folder relative to the checkout.\n    - `def new_task(self) -> str`: `f\"{os.getpid()}-{secrets.token_hex(4)}\"`.\n    - `def entry_path(self, task: str) -> Path`: `self.worktrees.worktree_path(task)`, that is `path / f\"scratch-{task}\"`.\n    - `def lock_path(self, task: str) -> Path`: `path / f\"scratch-{task}.lock\"`.\n    - `def hold(self, task: str) -> FileLock`: creates `path` and the lock file and takes the lock with `FileLock.try_acquire()`, with `FileLock` from `hscaffold.core.file.lock.lock`. It returns the held lock, and raises `SEScratchUnavailableError` (from `hscaffold.engine.orchestrator.worktree.scratch.exception`) when `try_acquire()` is `False` or raises `SELockUnavailableError`.\n    - `def free(self, task: str, lock: FileLock) -> None`: releases the lock, deletes its file and removes `path` when it is empty. It is safe twice and never raises `OSError`.\n  - Publicly exposed, async:\n    - `async def sweep(self) -> int`: removes every leftover area. An entry folder `scratch-<task>` under `path` is a leftover when its lock file is missing, or when its lock can be taken (its holder ended, even killed).\n      - For each leftover, in this order: `git worktree remove --force <entry>` through `GitProcess.probe` in `root`, then the folder through `FileTree` if it is still there, then its lock file, the lock released first.\n      - A lock file with no entry, whose lock can be taken, is deleted.\n      - Then it runs `git worktree prune` through `probe`.\n      - An entry whose lock another holder keeps is never touched, nor any folder that does not start with `scratch-`.\n      - A Git failure (`SEGitError`, Git missing, or not a Git checkout) is logged at WARNING and never raised.\n      - It returns the number of entries removed. A second call returns 0.",
    "wave": 4
  },
  {
    "id": "K15",
    "title": "UnisolatedFolder: the digest check of a read-only call outside Git",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K10",
      "K11"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/__init__.py",
      "src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py"
    ],
    "brief": "Create `UnisolatedFolder` as pinned below, so that K07's tests pass. It is the read-only call in a folder that is not inside a Git checkout:\n- the agent works in the project folder itself;\n- the moved `FolderDigest` records every file's digest before and after the run, and any change is refused;\n- a WARNING says that the run is not isolated.\n\nSpecifications:\n- REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), criteria 6 and 9.\n- BR-F2-06: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md\n- UC-F2-05: docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md\n- I-T06-01: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md\n\nRules (AGENT.md):\n- The logger is stored by the class itself, never handed to `super().__init__`.\n- WARNING for the degraded isolation.\n- ERROR before each raise, keeping the cause with `from error`.\n- Google docstrings.\n- The engine may import `hscaffold.model.module.adoption.inference.digest.digest.FileDigest`, since every model package is below the engine.\n\nInterface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.worktree.scratch.unisolated.unisolated` (src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py):\n- `class UnisolatedFolder(ScratchSpace)`, with `ScratchSpace` from `hscaffold.engine.orchestrator.worktree.scratch.scratch`. A read-only call in a folder outside Git: the project folder itself, checked by the digests of its files before and after the run.\n  - `def __init__(self, project: Path, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None` calls `super().__init__(project, folder)` with no logger, stores its own logger, and sets these attributes:\n    - `digest: FolderDigest`: `FolderDigest(self.project)`, with `FolderDigest` from `hscaffold.engine.orchestrator.worktree.scratch.digest.digest`.\n    - `before: List[FileDigest] = []`, with `FileDigest` from `hscaffold.model.module.adoption.inference.digest.digest`.\n  - `async def prepare(self) -> ScratchArea`: logs at WARNING that the run in the project is not isolated, the message holding the words `not isolated`. It takes `before = digest.snapshot()` of the whole project, then sets and returns `area = ScratchArea(kind=ScratchKind.IN_PLACE, root=project, workdir=project / self._folder_part(), base_tree=None)`. It raises `SEScratchFolderOutsideError` when the folder is outside the project, and `SEScratchUnavailableError`, from the cause, when the project cannot be digested (`OSError`, `SEFileDigestInvalidPath`).\n  - `async def verify(self) -> None`: `changed = digest.changed(before, digest.snapshot())`. When any path changed it calls `_refuse(changed)`, which raises `SEAgentWriteRefused`. It raises `SEScratchUnavailableError` before `prepare()`, or when the second snapshot cannot be taken.\n  - `async def dispose(self) -> None`: removes nothing, since the project is the caller's, and clears `before`. It is safe without `prepare()` and twice.\n- Inherited from `ScratchSpace`:\n  - The attributes `project` (resolved), `folder` and `area: Optional[ScratchArea]`.\n  - `_folder_part(self) -> Path`, which raises `SEScratchFolderOutsideError`.\n  - `_refuse(self, paths: Sequence[str]) -> None`.\n- Errors, from `hscaffold.engine.orchestrator.worktree.scratch.exception`:\n  - `SEAgentWriteRefused(paths, cause, action)`, with the attribute `paths: List[str]`, its cause naming the first path and the number of paths.\n  - `SEScratchFolderOutsideError` and `SEScratchUnavailableError`.\n- Models: `ScratchArea` is from `hscaffold.model.engine.orchestrator.worktree.scratch.scratch`, and `ScratchKind` from `hscaffold.model.engine.orchestrator.worktree.scratch.enums`.",
    "done_when": "`uv run pytest tests/engine/orchestrator/worktree/scratch/unisolated -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src` reports nothing for the new files.",
    "interface": "Module `hscaffold.engine.orchestrator.worktree.scratch.unisolated.unisolated` (src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py):\n- `class UnisolatedFolder(ScratchSpace)`, with `ScratchSpace` from `hscaffold.engine.orchestrator.worktree.scratch.scratch`. A read-only call in a folder outside Git: the project folder itself, checked by the digests of its files before and after the run.\n  - `def __init__(self, project: Path, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None` calls `super().__init__(project, folder)` with no logger, stores its own logger, and sets these attributes:\n    - `digest: FolderDigest`: `FolderDigest(self.project)`, with `FolderDigest` from `hscaffold.engine.orchestrator.worktree.scratch.digest.digest`.\n    - `before: List[FileDigest] = []`, with `FileDigest` from `hscaffold.model.module.adoption.inference.digest.digest`.\n  - `async def prepare(self) -> ScratchArea`: logs at WARNING that the run in the project is not isolated, the message holding the words `not isolated`. It takes `before = digest.snapshot()` of the whole project, then sets and returns `area = ScratchArea(kind=ScratchKind.IN_PLACE, root=project, workdir=project / self._folder_part(), base_tree=None)`. It raises `SEScratchFolderOutsideError` when the folder is outside the project, and `SEScratchUnavailableError`, from the cause, when the project cannot be digested (`OSError`, `SEFileDigestInvalidPath`).\n  - `async def verify(self) -> None`: `changed = digest.changed(before, digest.snapshot())`. When any path changed it calls `_refuse(changed)`, which raises `SEAgentWriteRefused`. It raises `SEScratchUnavailableError` before `prepare()`, or when the second snapshot cannot be taken.\n  - `async def dispose(self) -> None`: removes nothing, since the project is the caller's, and clears `before`. It is safe without `prepare()` and twice.\n- Inherited from `ScratchSpace`:\n  - The attributes `project` (resolved), `folder` and `area: Optional[ScratchArea]`.\n  - `_folder_part(self) -> Path`, which raises `SEScratchFolderOutsideError`.\n  - `_refuse(self, paths: Sequence[str]) -> None`.\n- Errors, from `hscaffold.engine.orchestrator.worktree.scratch.exception`:\n  - `SEAgentWriteRefused(paths, cause, action)`, with the attribute `paths: List[str]`, its cause naming the first path and the number of paths.\n  - `SEScratchFolderOutsideError` and `SEScratchUnavailableError`.\n- Models: `ScratchArea` is from `hscaffold.model.engine.orchestrator.worktree.scratch.scratch`, and `ScratchKind` from `hscaffold.model.engine.orchestrator.worktree.scratch.enums`.",
    "wave": 4
  },
  {
    "id": "K13",
    "title": "ThrowawayWorktree: the read-only call's worktree, its diff check and its removal",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K10",
      "K12"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/worktree/scratch/tree/__init__.py",
      "src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py"
    ],
    "brief": "Create `ThrowawayWorktree` as pinned below, so that K05's tests pass. It is the worktree a read-only agent call works in:\n- made beside the main checkout through `ScratchHome` and `WorktreeFolder.create`, with the uncommitted work copied in;\n- with the caller's folder mapped into it;\n- checked by a diff against its base tree, ignored files included;\n- removed whatever happens.\n\nSpecifications:\n- REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), criteria 1 to 4 and 9.\n- REQ-T06-04: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md\n- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md\n- I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md): `SEAgentWriteRefused`, nothing reaches the project.\n- NFR-REL-08: docs/specs/05-non-functional/reliability-and-repeatability.md\n- Platforms: docs/specs/05-non-functional/platforms.md. Paths with spaces and non-ASCII letters: always pass paths as arguments, never through a shell, and read `-z` output.\n\nRules (AGENT.md):\n- Git only through `GitProcess`.\n- **Nothing commits, nor moves the main checkout's HEAD or index.**\n- The logger is stored by the class itself, never handed to `super().__init__`.\n- ERROR before each raise, keeping the cause with `from error`.\n- Sync helpers before async ones.\n- Google docstrings.\nDo not change `WorktreeFolder` or `ScratchHome`: if they block you, report it in `blocked_by`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.worktree.scratch.tree.tree` (src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py):\n- `class ThrowawayWorktree(ScratchSpace)`, with `ScratchSpace` from `hscaffold.engine.orchestrator.worktree.scratch.scratch`. The throwaway worktree a read-only agent call works in, beside the main checkout.\n  - `def __init__(self, project: Path, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None` calls `super().__init__(project, folder)` with no logger, stores its own logger, and sets these attributes:\n    - `checkout: Optional[Path] = None`\n    - `home: Optional[ScratchHome] = None`, with `ScratchHome` from `hscaffold.engine.orchestrator.worktree.scratch.home.home`.\n    - `task: Optional[str] = None`\n    - `lock: Optional[FileLock] = None`\n    - `worktree: Optional[Worktree] = None`, with `Worktree` from `hscaffold.model.engine.orchestrator.worktree.worktree`.\n    - `git: GitProcess`\n  - `async def prepare(self) -> ScratchArea`:\n    1. Finds the main checkout with `git rev-parse --show-toplevel` in `project`.\n    2. Builds `ScratchHome(checkout)` and awaits `sweep()`.\n    3. Takes `task = home.new_task()` and `lock = home.hold(task)`.\n    4. Creates the worktree with `await home.worktrees.create(task)`: detached at HEAD, with the tracked changes and the untracked, not ignored, files of the checkout copied and staged.\n    5. Sets and returns `area = ScratchArea(kind=ScratchKind.WORKTREE, root=worktree.path, workdir=worktree.path / project.relative_to(checkout) / self._folder_part(), base_tree=worktree.base_tree)`.\n    - It raises:\n      - `SEScratchFolderOutsideError`: the folder is outside the project.\n      - `SEScratchUnavailableError`: the project is not in a Git checkout, Git fails (`SEGitError`) or a file cannot be copied (`OSError`), raised from the cause. The same error is raised when the workdir does not exist in the worktree, for example an ignored folder.\n    - On any failure it leaves no worktree and no lock behind.\n  - `async def verify(self) -> None`: runs `git add -A` in the worktree, then collects the paths of `git diff --cached --name-only -z --no-renames <base_tree>` and of the ignored files `git ls-files --others --ignored --exclude-standard -z`, relative POSIX paths to the worktree, sorted and unique. When there are any it calls `_refuse(paths)`, which raises `SEAgentWriteRefused` with `paths` set, the cause naming the first path and the number of paths. It raises `SEScratchUnavailableError` before `prepare()`. Nothing is ever copied back to the project.\n  - `async def dispose(self) -> None`: removes the worktree through `home.worktrees.remove(worktree)` and frees the lock through `home.free(task, lock)`. It is safe after a failed or partial `prepare()`, without `prepare()`, and twice. Afterwards `git worktree list` names no `scratch-` worktree of this call.\n- Inherited from `ScratchSpace` (`hscaffold.engine.orchestrator.worktree.scratch.scratch`):\n  - The attributes `project` (resolved), `folder` and `area: Optional[ScratchArea]`.\n  - `_folder_part(self) -> Path`, which raises `SEScratchFolderOutsideError`.\n  - `_refuse(self, paths: Sequence[str]) -> None`, which always raises `SEAgentWriteRefused`.\n- Errors, all from `hscaffold.engine.orchestrator.worktree.scratch.exception`:\n  - `SEAgentWriteRefused(paths: Sequence[str], cause: str, action: str)`, with the attribute `paths: List[str]`.\n  - `SEScratchFolderOutsideError` and `SEScratchUnavailableError`, built with `(cause, action)`.\n  - All three subclass `SEScratchError(SEError)`.\n- Models: `ScratchArea`, with the fields `kind`, `root`, `workdir` and `base_tree`, is from `hscaffold.model.engine.orchestrator.worktree.scratch.scratch`, and `ScratchKind` (`EMPTY`, `IN_PLACE`, `WORKTREE`) from `hscaffold.model.engine.orchestrator.worktree.scratch.enums`.",
    "done_when": "`uv run pytest tests/engine/orchestrator/worktree/scratch/tree -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src` reports nothing for the new files.",
    "interface": "Module `hscaffold.engine.orchestrator.worktree.scratch.tree.tree` (src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py):\n- `class ThrowawayWorktree(ScratchSpace)`, with `ScratchSpace` from `hscaffold.engine.orchestrator.worktree.scratch.scratch`. The throwaway worktree a read-only agent call works in, beside the main checkout.\n  - `def __init__(self, project: Path, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None` calls `super().__init__(project, folder)` with no logger, stores its own logger, and sets these attributes:\n    - `checkout: Optional[Path] = None`\n    - `home: Optional[ScratchHome] = None`, with `ScratchHome` from `hscaffold.engine.orchestrator.worktree.scratch.home.home`.\n    - `task: Optional[str] = None`\n    - `lock: Optional[FileLock] = None`\n    - `worktree: Optional[Worktree] = None`, with `Worktree` from `hscaffold.model.engine.orchestrator.worktree.worktree`.\n    - `git: GitProcess`\n  - `async def prepare(self) -> ScratchArea`:\n    1. Finds the main checkout with `git rev-parse --show-toplevel` in `project`.\n    2. Builds `ScratchHome(checkout)` and awaits `sweep()`.\n    3. Takes `task = home.new_task()` and `lock = home.hold(task)`.\n    4. Creates the worktree with `await home.worktrees.create(task)`: detached at HEAD, with the tracked changes and the untracked, not ignored, files of the checkout copied and staged.\n    5. Sets and returns `area = ScratchArea(kind=ScratchKind.WORKTREE, root=worktree.path, workdir=worktree.path / project.relative_to(checkout) / self._folder_part(), base_tree=worktree.base_tree)`.\n    - It raises:\n      - `SEScratchFolderOutsideError`: the folder is outside the project.\n      - `SEScratchUnavailableError`: the project is not in a Git checkout, Git fails (`SEGitError`) or a file cannot be copied (`OSError`), raised from the cause. The same error is raised when the workdir does not exist in the worktree, for example an ignored folder.\n    - On any failure it leaves no worktree and no lock behind.\n  - `async def verify(self) -> None`: runs `git add -A` in the worktree, then collects the paths of `git diff --cached --name-only -z --no-renames <base_tree>` and of the ignored files `git ls-files --others --ignored --exclude-standard -z`, relative POSIX paths to the worktree, sorted and unique. When there are any it calls `_refuse(paths)`, which raises `SEAgentWriteRefused` with `paths` set, the cause naming the first path and the number of paths. It raises `SEScratchUnavailableError` before `prepare()`. Nothing is ever copied back to the project.\n  - `async def dispose(self) -> None`: removes the worktree through `home.worktrees.remove(worktree)` and frees the lock through `home.free(task, lock)`. It is safe after a failed or partial `prepare()`, without `prepare()`, and twice. Afterwards `git worktree list` names no `scratch-` worktree of this call.\n- Inherited from `ScratchSpace` (`hscaffold.engine.orchestrator.worktree.scratch.scratch`):\n  - The attributes `project` (resolved), `folder` and `area: Optional[ScratchArea]`.\n  - `_folder_part(self) -> Path`, which raises `SEScratchFolderOutsideError`.\n  - `_refuse(self, paths: Sequence[str]) -> None`, which always raises `SEAgentWriteRefused`.\n- Errors, all from `hscaffold.engine.orchestrator.worktree.scratch.exception`:\n  - `SEAgentWriteRefused(paths: Sequence[str], cause: str, action: str)`, with the attribute `paths: List[str]`.\n  - `SEScratchFolderOutsideError` and `SEScratchUnavailableError`, built with `(cause, action)`.\n  - All three subclass `SEScratchError(SEError)`.\n- Models: `ScratchArea`, with the fields `kind`, `root`, `workdir` and `base_tree`, is from `hscaffold.model.engine.orchestrator.worktree.scratch.scratch`, and `ScratchKind` (`EMPTY`, `IN_PLACE`, `WORKTREE`) from `hscaffold.model.engine.orchestrator.worktree.scratch.enums`.",
    "wave": 5
  },
  {
    "id": "K14",
    "title": "EmptyFolder: the empty throwaway folder of a kind with no tools",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K10",
      "K12"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/worktree/scratch/empty/__init__.py",
      "src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py"
    ],
    "brief": "Create `EmptyFolder` as pinned below, so that K06's tests pass. It is the empty throwaway folder an agent of a kind with no tools works in:\n- placed beside the main checkout, or beside the project folder outside Git, through `ScratchHome`;\n- refused when anything is found in it after the run;\n- removed whatever happens.\n\nSpecifications:\n- REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), criteria 4, 5 and 9.\n- REQ-T06-21: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md\n- I-T06-01: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md\n- NFR-REL-08: docs/specs/05-non-functional/reliability-and-repeatability.md\n- Platforms: docs/specs/05-non-functional/platforms.md.\n\nRules (AGENT.md):\n- Git only through `GitProcess`, folders removed through `FileTree`.\n- The logger is stored by the class itself, never handed to `super().__init__`.\n- ERROR before each raise.\n- Sync helpers before async ones.\n- Google docstrings.\nDo not change `ScratchHome` or `ScratchSpace`: if they block you, report it in `blocked_by`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.worktree.scratch.empty.empty` (src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py):\n- `class EmptyFolder(ScratchSpace)`, with `ScratchSpace` from `hscaffold.engine.orchestrator.worktree.scratch.scratch`. The empty throwaway folder an agent of a kind with no tools works in.\n  - `def __init__(self, project: Path, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None` calls `super().__init__(project, folder)` with no logger and stores its own logger. The folder is ignored, since the agent reads nothing of the project. It sets these attributes:\n    - `home: Optional[ScratchHome] = None`, with `ScratchHome` from `hscaffold.engine.orchestrator.worktree.scratch.home.home`.\n    - `task: Optional[str] = None`\n    - `lock: Optional[FileLock] = None`\n    - `git: GitProcess`\n  - `async def prepare(self) -> ScratchArea`:\n    1. Takes as root the output of `git rev-parse --show-toplevel` in `project` when it exits 0 (through `GitProcess.probe`, then `call`), else `project`, Git missing included.\n    2. Builds `ScratchHome(root)` and awaits `sweep()`.\n    3. Takes `task = home.new_task()` and `lock = home.hold(task)`, then makes the empty folder `home.entry_path(task)`.\n    4. Sets and returns `area = ScratchArea(kind=ScratchKind.EMPTY, root=entry, workdir=entry, base_tree=None)`.\n    - It raises `SEScratchUnavailableError` when the folder cannot be made (`OSError`) or the lock cannot be taken, leaving nothing behind.\n  - `async def verify(self) -> None`: every file or folder found below the folder, as relative POSIX paths, sorted, goes to `_refuse(paths)`, which raises `SEAgentWriteRefused`. It raises `SEScratchUnavailableError` before `prepare()`.\n  - `async def dispose(self) -> None`: removes the folder through `FileTree` and frees the lock through `home.free(task, lock)`. It is safe after a failed or partial `prepare()`, without `prepare()`, and twice.\n- Inherited from `ScratchSpace`:\n  - The attributes `project` (resolved), `folder` and `area: Optional[ScratchArea]`.\n  - `_folder_part(self) -> Path` and `_refuse(self, paths: Sequence[str]) -> None`.\n- Errors, from `hscaffold.engine.orchestrator.worktree.scratch.exception`:\n  - `SEAgentWriteRefused(paths, cause, action)`, with the attribute `paths: List[str]`, its cause naming the first path and the number of paths.\n  - `SEScratchUnavailableError(cause, action)`.\n- Models: `ScratchArea` is from `hscaffold.model.engine.orchestrator.worktree.scratch.scratch`, and `ScratchKind` from `hscaffold.model.engine.orchestrator.worktree.scratch.enums`.",
    "done_when": "`uv run pytest tests/engine/orchestrator/worktree/scratch/empty -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src` reports nothing for the new files.",
    "interface": "Module `hscaffold.engine.orchestrator.worktree.scratch.empty.empty` (src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py):\n- `class EmptyFolder(ScratchSpace)`, with `ScratchSpace` from `hscaffold.engine.orchestrator.worktree.scratch.scratch`. The empty throwaway folder an agent of a kind with no tools works in.\n  - `def __init__(self, project: Path, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None` calls `super().__init__(project, folder)` with no logger and stores its own logger. The folder is ignored, since the agent reads nothing of the project. It sets these attributes:\n    - `home: Optional[ScratchHome] = None`, with `ScratchHome` from `hscaffold.engine.orchestrator.worktree.scratch.home.home`.\n    - `task: Optional[str] = None`\n    - `lock: Optional[FileLock] = None`\n    - `git: GitProcess`\n  - `async def prepare(self) -> ScratchArea`:\n    1. Takes as root the output of `git rev-parse --show-toplevel` in `project` when it exits 0 (through `GitProcess.probe`, then `call`), else `project`, Git missing included.\n    2. Builds `ScratchHome(root)` and awaits `sweep()`.\n    3. Takes `task = home.new_task()` and `lock = home.hold(task)`, then makes the empty folder `home.entry_path(task)`.\n    4. Sets and returns `area = ScratchArea(kind=ScratchKind.EMPTY, root=entry, workdir=entry, base_tree=None)`.\n    - It raises `SEScratchUnavailableError` when the folder cannot be made (`OSError`) or the lock cannot be taken, leaving nothing behind.\n  - `async def verify(self) -> None`: every file or folder found below the folder, as relative POSIX paths, sorted, goes to `_refuse(paths)`, which raises `SEAgentWriteRefused`. It raises `SEScratchUnavailableError` before `prepare()`.\n  - `async def dispose(self) -> None`: removes the folder through `FileTree` and frees the lock through `home.free(task, lock)`. It is safe after a failed or partial `prepare()`, without `prepare()`, and twice.\n- Inherited from `ScratchSpace`:\n  - The attributes `project` (resolved), `folder` and `area: Optional[ScratchArea]`.\n  - `_folder_part(self) -> Path` and `_refuse(self, paths: Sequence[str]) -> None`.\n- Errors, from `hscaffold.engine.orchestrator.worktree.scratch.exception`:\n  - `SEAgentWriteRefused(paths, cause, action)`, with the attribute `paths: List[str]`, its cause naming the first path and the number of paths.\n  - `SEScratchUnavailableError(cause, action)`.\n- Models: `ScratchArea` is from `hscaffold.model.engine.orchestrator.worktree.scratch.scratch`, and `ScratchKind` from `hscaffold.model.engine.orchestrator.worktree.scratch.enums`.",
    "wave": 5
  },
  {
    "id": "K16",
    "title": "ScratchChoice: the area a one-off call gets",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K13",
      "K14",
      "K15"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/worktree/scratch/choice/__init__.py",
      "src/hscaffold/engine/orchestrator/worktree/scratch/choice/choice.py"
    ],
    "brief": "Create `ScratchChoice` as pinned below, so that K08's tests pass. It gives a one-off call its throwaway area:\n- an `EmptyFolder` for a kind with no tools;\n- a `ThrowawayWorktree` for a read-only kind in a Git checkout;\n- an `UnisolatedFolder` for a read-only kind outside Git.\nT9.19's `OneShotAgent` maps a kind's tools of T9.17 to one of these two methods, so this class takes no tools value.\n\nSpecifications:\n- REQ-T06-23 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), criteria 1, 5 and 6.\n- REQ-T06-21: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md\n- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md\n\nRules (AGENT.md):\n- Git only through `GitProcess`.\n- No logger passed to the classes it builds.\n- DEBUG for the choice, WARNING when Git is missing.\n- The sync public method before the async one.\n- Google docstrings.\n\nInterface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.worktree.scratch.choice.choice` (src/hscaffold/engine/orchestrator/worktree/scratch/choice/choice.py):\n- `class ScratchChoice`, which gives a one-off agent call the throwaway area its kind's tools call for.\n  - `def __init__(self, logger: Optional[Logger] = None) -> None` sets the attributes `git: GitProcess` (from `hscaffold.core.git.process.process`) and `logger`.\n  - Publicly exposed, sync:\n    - `def for_no_tools(self, project: Path) -> ScratchSpace`: returns `EmptyFolder(project)`, not prepared.\n  - Publicly exposed, async:\n    - `async def for_read_only(self, project: Path, folder: Optional[Path] = None) -> ScratchSpace`: returns `ThrowawayWorktree(project, folder)` when `git rev-parse --show-toplevel`, run through `GitProcess.probe` in `project`, exits 0. Otherwise it returns `UnisolatedFolder(project, folder)`. When Git is missing (`SEGitError` raised by `probe`), it logs at WARNING and returns an `UnisolatedFolder`. Nothing is prepared.\n- The returned classes:\n  - `ScratchSpace`: `hscaffold.engine.orchestrator.worktree.scratch.scratch`, abstract, with the attributes `project` (resolved), `folder` and `area`, and the async `prepare() -> ScratchArea`, `verify() -> None` and `dispose() -> None`.\n  - `EmptyFolder`: `hscaffold.engine.orchestrator.worktree.scratch.empty.empty`.\n  - `ThrowawayWorktree`: `hscaffold.engine.orchestrator.worktree.scratch.tree.tree`.\n  - `UnisolatedFolder`: `hscaffold.engine.orchestrator.worktree.scratch.unisolated.unisolated`.\n  - Each is built with `(project: Path, folder: Optional[Path] = None)` and no logger.",
    "done_when": "`uv run pytest tests/engine/orchestrator/worktree/scratch -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src` reports nothing for the new files.",
    "interface": "Module `hscaffold.engine.orchestrator.worktree.scratch.choice.choice` (src/hscaffold/engine/orchestrator/worktree/scratch/choice/choice.py):\n- `class ScratchChoice`, which gives a one-off agent call the throwaway area its kind's tools call for.\n  - `def __init__(self, logger: Optional[Logger] = None) -> None` sets the attributes `git: GitProcess` (from `hscaffold.core.git.process.process`) and `logger`.\n  - Publicly exposed, sync:\n    - `def for_no_tools(self, project: Path) -> ScratchSpace`: returns `EmptyFolder(project)`, not prepared.\n  - Publicly exposed, async:\n    - `async def for_read_only(self, project: Path, folder: Optional[Path] = None) -> ScratchSpace`: returns `ThrowawayWorktree(project, folder)` when `git rev-parse --show-toplevel`, run through `GitProcess.probe` in `project`, exits 0. Otherwise it returns `UnisolatedFolder(project, folder)`. When Git is missing (`SEGitError` raised by `probe`), it logs at WARNING and returns an `UnisolatedFolder`. Nothing is prepared.\n- The returned classes:\n  - `ScratchSpace`: `hscaffold.engine.orchestrator.worktree.scratch.scratch`, abstract, with the attributes `project` (resolved), `folder` and `area`, and the async `prepare() -> ScratchArea`, `verify() -> None` and `dispose() -> None`.\n  - `EmptyFolder`: `hscaffold.engine.orchestrator.worktree.scratch.empty.empty`.\n  - `ThrowawayWorktree`: `hscaffold.engine.orchestrator.worktree.scratch.tree.tree`.\n  - `UnisolatedFolder`: `hscaffold.engine.orchestrator.worktree.scratch.unisolated.unisolated`.\n  - Each is built with `(project: Path, folder: Optional[Path] = None)` and no logger.",
    "wave": 6
  },
  {
    "id": "K17",
    "title": "Update the READMEs of the orchestrator and of the adoption module",
    "agent": "doc-writer",
    "depends_on": [
      "K11",
      "K16"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/README.md",
      "src/hscaffold/module/adoption/README.md"
    ],
    "brief": "Document the throwaway areas of read-only one-off calls in the READMEs of the folders whose code changed, in the shape of the `readme` skill (`.claude/skills/readme/`, TKT-29). Draw no graph and touch no `.graphify/` folder.\n\nSpecifications:\n- REQ-T06-23: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md\n- D59: docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md\n- REQ-T06-04: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md\n- I-T06-01 (`SEAgentWriteRefused`): docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md\n- BR-F2-06: docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md\n\n`src/hscaffold/engine/orchestrator/README.md`: add the `worktree/scratch/` package. Its prose says how it works:\n- `ScratchChoice` picks the area: `EmptyFolder` for a kind with no tools, `ThrowawayWorktree` in a Git checkout, `UnisolatedFolder` with a WARNING outside Git.\n- `ScratchHome` places the areas as `scratch-<pid>-<hex>` in `.<checkout>-hscaffold/` beside the main checkout, through `WorktreeFolder` and the reserved ticket name `scratch`, holds one OS file lock per area, and its `sweep()` removes the areas whose lock is free, those of a killed command.\n- `prepare`, `verify` and `dispose`.\n- The diff check against the base tree, ignored files included, and `SEAgentWriteRefused`, which names the first path and the count.\n- `FolderDigest`, moved here.\nAlso add:\n- a Mermaid diagram of `prepare`, the agent, `verify` and `dispose`;\n- the class table rows;\n- the error rows;\n- the code tree lines for `scratch/`.\n\n`src/hscaffold/module/adoption/README.md`: the inference step now takes `FolderDigest` from `hscaffold.engine.orchestrator.worktree.scratch.digest.digest`. Update its link, the code tree (the `inference/digest/` folder is gone) and the prose, keeping the behaviour described. T9.21 removes this use.\n\nThe container READMEs (`src/hscaffold/`, `src/hscaffold/engine/`, `src/hscaffold/module/`, `src/hscaffold/model/` and `src/hscaffold/model/engine/orchestrator/`) are not this task's: the run gives them if needed.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/orchestrator` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/adoption` print nothing, and every link of both READMEs to a file resolves.",
    "interface": "",
    "wave": 7
  }
]
```

</details>
