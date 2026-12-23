# 🎫 T2.04: Several packs in one repository

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T02-04](../../specs/03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md)
- [🗃️ E-F3-01](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)
- [🔌 I-T02-01](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)
- [📜 D3 Language packs](../../specs/06-decisions/product/d3-language-packs.md)
- [⚙️ T2 Language packs](../../specs/03-technical/t02-language-packs/README.md)
- [Platforms](../../specs/05-non-functional/platforms.md#statement)
<!-- /ticket:specs -->

## 📑 Summary

T2.04 lets one generation take the files of several language packs. Each pack owns its own folders, and the check runs before anything is written. A new frozen model `PackOwnership` (in `src/hscaffold/models/managed/pack_ownerships/`) holds the folders one pack owns. The default is `["."]`, the whole root, so a single-pack project behaves as before. A new class `PackClaim` (in `src/hscaffold/managed/pack_claims/`) does the check and then hands the batch to the existing `Generation`. The check refuses, in this order: packs whose folders overlap (exit 2), two files on one path once case is ignored, naming both packs and the file (exit 2, REQ-T02-04 criterion 2, NFR-PLAT-03), and a pack file outside the pack's folders (exit 1). The existing manifest already records the pack that made each file, so criterion 3 follows from the generation. The three new errors are added to the existing `generation_errors.py`, because `managed/exceptions/` already holds 5 of 5 Python files. Six test-writer tasks come first: the model, the errors, `PackClaim` itself, then in `tests/packs/several_packs/` the pack-clash, manifest and single-pack-unchanged test (criteria 2 to 4), the mixed Python and TypeScript project with its commands (criterion 1), and the no-other-pack import test (criterion 5). Three implementer tasks follow, then two doc-writer tasks for the READMEs and graphs of `src/hscaffold/models/managed` and `src/hscaffold/managed`. No task touches `pyproject.toml`, `uv.lock`, a container README or `src/hscaffold/packs/`.

## 🧐 Assumptions

- [❓ Q7](../../specs/07-questions/q7-several-language-packs-in-one-project.md) is open, so several packs in one project is a proposal: built behind the pack interface, with single-pack projects unchanged.
- The folders each pack owns (`backend/` and `frontend/`) are Proposed in REQ-T02-04, so they are defaults, not a rule.
- The roadmap names no business rule or use case for this ticket, so the criteria cite REQ-T02-04, I-T02-01 and E-F3-01.
- Exit code 2 for a pack clash follows REQ-T02-04 criterion 2.
- The roadmap row names no budget: the platforms page is linked because the tests run on the three systems.
- REQ-T02-04 criteria 4 (done check per pack, Proposed) and 5 (adopt) belong to P5 and P7 and are left out.
- Names of the registry and models are those Proposed in I-T02-01, since T2.01 is not built yet.
- `tests-evidences/` was created as an empty folder holding a `.gitkeep`, because no shell was available to make a bare directory.
- `check_ticket.py` and `spec_ids.py` could not be run here (no shell), so the links were written by hand from the pages read.
- Q7 is still open, so several packs in one project is built as an opt-in path. The new `PackClaim.generate` wraps the existing `Generation`, which does not change. A single pack's `PackOwnership` defaults to the whole root (`.`), so single-pack projects behave the same (D3, REQ-T02-04 criterion 6).
- The pack interface, the Python pack and the TypeScript pack (T2.01, T2.02, T2.03) have no PLAN yet, so their names cannot be pinned. The engine code of this ticket is pinned only on existing engine interfaces (`ManagedFile`, `Manifest`, `ManifestFile`, `Generation`). Only the criterion 1 test (K05) uses the packs, as they are on the branch when the run starts, and it reports `blocked_by` if they are missing.
- The folders each pack owns (`backend/` for python, `frontend/` for typescript) are Proposed in REQ-T02-04, and the engine must hold no language name (REQ-T02-01). So the folders are an input of `PackOwnership` chosen by the caller. The criterion 1 test passes `backend` and `frontend`, and the wizard or init flow that picks them belongs to a later ticket (T2.05 and S07).
- Two packs whose folders overlap (equal, nested, or one owning the root `.`) are refused with exit 2. This is the conservative reading of "each pack owning its own folders" in REQ-T02-04.
- The clash check runs before the outside-folders check. That way a file claimed by two packs is always reported as a clash naming both packs and the file, with exit 2 (REQ-T02-04 criterion 2), even when it also lies outside one pack's folders.
- A pack file outside the folders it owns is a fault of the pack, so it exits 1, as I-T02-01 (Errors) sets exit 1 for pack errors and 2 for configuration errors. The clash and the folder overlap come from the configuration, so they exit 2.
- Two paths that differ only by case are a clash (NFR-PLAT-03), whichever tools claim them. Files of AI tool adapters (tools that are no owner) are clash-checked but not folder-checked.
- `src/hscaffold/managed/exceptions/` already holds 5 of 5 Python files, so the three new errors go into the existing `generation_errors.py` and no file is added there.
- In the criterion 1 test, a pack command whose executable (`uv`, `pnpm`) is not on `PATH` is skipped with a reason rather than failed. The three systems are judged by the CI matrix (NFR-PLAT-09), not by this ticket.
- Criterion 5 is already enforced for the whole source tree by the `pack-adapter-imports` convention scanner. The ticket's test in `tests/packs/several_packs/` reuses that scanner and adds no new scanner.
- The relayed user request, `/issue-plan P2`, was for the coordinator. This planner planned only T2.04 as its brief asks and changed nothing because of that request (TKT-19).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06) | 6 of 6 |
| 2 | [K07](#k07), [K08](#k08), [K12](#k12) | 3 of 3 |
| 3 | [K09](#k09), [K10](#k10) | 2 of 2 |
| 4 | [K11](#k11) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the PackOwnership model | 🧪 test-writer | none | [K07](#k07) |
| 1 | [K02](#k02) Tests of the pack clash errors of the generation family | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K03](#k03) Unit tests of PackClaim | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K04](#k04) Tests of a clash between packs, the shared manifest and single-pack projects | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K05](#k05) Test of a mixed Python and TypeScript project with the real packs | 🧪 test-writer | none | [K09](#k09), [K12](#k12) |
| 1 | [K06](#k06) Test that a pack imports no other pack | 🧪 test-writer | none | none |
| 2 | [K07](#k07) PackOwnership model and its exceptions | 🐍 implementer | [K01](#k01) | [K09](#k09), [K10](#k10) |
| 2 | [K08](#k08) Pack clash errors of the generation family | 🐍 implementer | [K02](#k02) | [K09](#k09), [K11](#k11) |
| 3 | [K09](#k09) PackClaim: check the files of several packs, then generate | 🐍 implementer | [K03](#k03), [K04](#k04), [K05](#k05), [K07](#k07), [K08](#k08) | [K11](#k11) |
| 3 | [K10](#k10) README and graph of src/hscaffold/models/managed | 📝 doc-writer | [K07](#k07) | none |
| 4 | [K11](#k11) README and graph of src/hscaffold/managed | 📝 doc-writer | [K08](#k08), [K09](#k09) | none |
| 2 | [K12](#k12) TypeScript pack: pnpm 11+ build approval in pnpm-workspace.yaml | 🐍 implementer | [K05](#k05) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the PackOwnership model"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the pack clash errors of the generation family"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Unit tests of PackClaim"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of a clash between packs, the shared manifest and single-pack projects"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Test of a mixed Python and TypeScript project with the real packs"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Test that a pack imports no other pack"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K07["K07 · 🐍 implementer<br/>PackOwnership model and its exceptions"]:::implementer
    K08["K08 · 🐍 implementer<br/>Pack clash errors of the generation family"]:::implementer
    K12["K12 · 🐍 implementer<br/>TypeScript pack: pnpm 11+ build approval in pnpm-workspace.yaml"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K09["K09 · 🐍 implementer<br/>PackClaim: check the files of several packs, then generate"]:::implementer
    K10["K10 · 📝 doc-writer<br/>README and graph of src/hscaffold/models/managed"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K11["K11 · 📝 doc-writer<br/>README and graph of src/hscaffold/managed"]:::doc_writer
  end
  K01 --> K07
  K02 --> K08
  K03 --> K09
  K04 --> K09
  K05 --> K09
  K07 --> K09
  K08 --> K09
  K07 --> K10
  K08 --> K11
  K09 --> K11
  K05 --> K12
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the PackOwnership model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/models/managed/pack_ownerships/test_pack_ownership.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/models/managed/pack_ownerships/test_pack_ownership.py` fails only on the missing `hscaffold.models.managed.pack_ownerships` modules the interface pins, and the test-writer reports it. With K07 in place, `uv run pytest tests/models/managed/pack_ownerships -n 2` passes.

**Brief:**

Write the tests of the new Pydantic model `PackOwnership`: the folders one language pack owns in a generation of several packs.

Specifications: REQ-T02-04 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md) says each pack owns its own folders. I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) passes `skeleton` the folders a pack owns. NFR-PLAT-03 (docs/specs/05-non-functional/platforms.md) wants forward slashes and treats paths that differ only by case as the same path. D3 (docs/specs/06-decisions/product/d3-language-packs.md) and its open question Q7 mean a single-pack project must stay unchanged, so the default `folders` is `["."]`, the whole root.

Write one `TestPackOwnership` class in `tests/models/managed/pack_ownerships/test_pack_ownership.py`. Give it the six model tests of AGENT.md (Tests): `test_defaults` (folders is `["."]`), `test_full_valid_construction`, `test_none_becomes_the_default` (`folders=None` gives `["."]`), `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. `test_rejects_bad_values` is parametrised: an empty or blank pack and a non-string pack raise `SEPackOwnershipInvalidPack`. For folders, each of these raises `SEPackOwnershipInvalidFolders`: an empty list, a non-list, a folder with a backslash, an absolute `/x`, a drive letter `C:/x`, an empty, `.` or `..` segment (`a//b`, `a/./b`, `../a`), `.` next to another folder, and two folders equal once case-folded (`backend`, `Backend`). Add these tests too:
- A trailing `/` is removed (`backend/` gives `backend`).
- `owns` holds for a file in a folder or below it, is case-insensitive, and refuses `backend2/x` for `backend`. The default `["."]` owns everything.
- `overlaps` returns the folder for an equal folder, a folder inside another, a folder above another, and the root `.`. It returns `None` for `backend` against `frontend`.

Assert the exact exceptions. Use `pytest.mark.parametrize`, and name each test as a sentence. Write no `__init__.py`, and no docstrings, banners or import comments. The model does not exist yet, so the import of the pinned module is the only expected collection error.

Interface (the tests and the code meet on it): Module `hscaffold.models.managed.pack_ownerships.pack_ownership` (new file `src/hscaffold/models/managed/pack_ownerships/pack_ownership.py`):

class PackOwnership(pydantic.BaseModel): the folders one language pack owns in a generation.
    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)
    ROOT: ClassVar[str] = "."
    PATH_SEPARATOR: ClassVar[str] = "/"
    DRIVE_PATTERN: ClassVar[str] = r"^[A-Za-z]:"
    pack: str: required, with `Field(description=...)`. `validate_pack(mode="before")` strips it and raises `SEPackOwnershipInvalidPack` when it is no string or is empty once stripped.
    folders: List[str]: defaults to `["."]`, with `Field(description=...)`. `validate_folders(mode="before")` does this:
        - `None` becomes `["."]`.
        - Otherwise the value must be a non-empty list of strings. Each one is stripped and loses one trailing `/`.
        - Each folder is either `.` (the whole root) or a relative path with `/` separators: no backslash, no leading `/`, no drive letter, and no empty, `.` or `..` segment.
        - `.` is allowed only alone, and no two folders may be equal once case-folded (`str.casefold`).
        - Any breach raises `SEPackOwnershipInvalidFolders`. The validator returns the cleaned list in its given order.
    def owns(self, path: str) -> bool: `True` when `folders == ["."]`, or when `path.casefold()` equals a folder's casefold or starts with `folder.casefold() + "/"`. Otherwise `False`.
    def overlaps(self, other: PackOwnership) -> Optional[str]: returns the first folder of `self`, in its order, that overlaps one of `other`'s folders. A folder overlaps another when it is `.`, or equal to, inside or above it, compared case-folded. `.` in `other` overlaps every folder. Returns `None` when they share nothing.

Module `hscaffold.models.managed.pack_ownerships.exceptions` (`__init__.py` re-exports, in a sorted `__all__`): `SEInvalidPackOwnershipException`, `SEPackOwnershipInvalidFolders`, `SEPackOwnershipInvalidPack`. They are defined in `hscaffold.models.managed.pack_ownerships.exceptions.pack_ownership_exceptions`:
    class SEInvalidPackOwnershipException(hscaffold.exceptions.SEInvalidModelException): exit code `ExitCode.USAGE` (2), inherited.
    class SEPackOwnershipInvalidFolders(SEInvalidPackOwnershipException)
    class SEPackOwnershipInvalidPack(SEInvalidPackOwnershipException)
Each is built as `Cls(cause: str, action: str)` and has `.cause`, `.action`, `.message` and `.exit_code` (from `SEException`).
`ExitCode` is in `hscaffold.exceptions.enums`: `SUCCESS=0`, `FAILURE=1`, `USAGE=2`.

### <a id="k02"></a>K02: Tests of the pack clash errors of the generation family

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/managed/exceptions/test_generation_errors.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/managed/exceptions/test_generation_errors.py` fails only on the import of the three new names the interface pins, and the test-writer reports it. With K08 in place, `uv run pytest tests/managed/exceptions/test_generation_errors.py -n 2` passes.

**Brief:**

Extend `tests/managed/exceptions/test_generation_errors.py`, the one `TestGenerationErrors` class, with three new errors of the `SEGenerationError` family.

Specifications:
- REQ-T02-04 criterion 2 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md): a file claimed by two packs is refused before writing, and the command exits 2.
- I-T02-01, Errors (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): a pack error exits 1, and an error caused by the configuration exits 2.
- NFR-PLAT-03 (docs/specs/05-non-functional/platforms.md): two paths that differ only by case are a clash.

Keep the existing tests. The parametrised `test_each_error_exits_with_failure` stays on `SEGenerationError`, `SEGenerationFileUnwritable` and `SEGenerationPackOutsideFolders`. Add these tests:
- `SEGenerationPackClash` and `SEGenerationPackFolderClash` exit with `ExitCode.USAGE` (2).
- The three new errors subclass `SEGenerationError`.
- Their message is the cause and the action on two lines.
- Each name is in `hscaffold.managed.exceptions.__all__`, and `__all__` is sorted.

Follow AGENT.md (Tests): sentence names, parametrize, no `__init__.py`, no import comments in tests. The new names do not exist yet, so their import is the only expected collection error.

Interface (the tests and the code meet on it): Module `hscaffold.managed.exceptions.generation_errors`: an existing file, extended. The folder `src/hscaffold/managed/exceptions/` already holds 5 of 5 Python files, so no file is added. The classes, base first then sorted by name:
    class SEGenerationError(hscaffold.exceptions.SEError): existing, `EXIT_CODE` `ExitCode.FAILURE`.
    class SEGenerationFileUnwritable(SEGenerationError): existing, `ExitCode.FAILURE`.
    class SEGenerationPackClash(SEGenerationError): `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE`. Raised when two packs or tools claim one file, or two paths that differ only by case.
    class SEGenerationPackFolderClash(SEGenerationError): `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE`. Raised when two packs own one folder, or one folder inside the other, or when one pack is listed twice.
    class SEGenerationPackOutsideFolders(SEGenerationError): keeps the inherited `ExitCode.FAILURE`. Raised when a pack's file lies outside the folders it owns.
The package `hscaffold.managed.exceptions` re-exports `SEGenerationPackClash`, `SEGenerationPackFolderClash` and `SEGenerationPackOutsideFolders` in its sorted `__all__`, beside the existing names.
Each error is built as `Cls(cause: str, action: str)` and has `.cause`, `.action`, `.message` (`f"{cause}\n{action}"`) and `.exit_code`.
`ExitCode` is in `hscaffold.exceptions.enums`: `SUCCESS=0`, `FAILURE=1`, `USAGE=2`.

### <a id="k03"></a>K03: Unit tests of PackClaim

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/managed/pack_claims/test_pack_claim.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/managed/pack_claims/test_pack_claim.py` fails only on the imports of the pinned modules not written yet (`hscaffold.managed.pack_claims.pack_claim`, `hscaffold.models.managed.pack_ownerships...` and the three new errors), and the test-writer reports it. With K09 in place, `uv run pytest tests/managed/pack_claims -n 2` passes.

**Brief:**

Write the unit tests of `PackClaim`, the check of the files several packs claim before a generation writes any of them.

Specifications:
- REQ-T02-04 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md): each pack owns its own folders, and a file claimed by two packs is refused before writing, with both packs and the file named, exit 2.
- I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): for `skeleton`, a target outside the pack's folders and a path another pack claims are errors, both named.
- E-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md): one manifest, each file once with its `tool`.
- NFR-PLAT-03 (docs/specs/05-non-functional/platforms.md): paths that differ only by case are a clash.

Write one `TestPackClaim` class in `tests/managed/pack_claims/test_pack_claim.py`. Use real files in `tmp_path` and no mocks. Build `ManagedFile` objects with `kind=ManagedFileKind.SKELETON` and `tool` set to the pack id, for example `alpha` and `beta`. Cover these cases:
- `check` returns the pairs unchanged, sorted by path, when two packs own `backend` and `frontend` and each file is in its own folder.
- Two owners with overlapping folders (`backend` and `backend/api`, `.` and `frontend`) raise `SEGenerationPackFolderClash`, and both pack ids are in the error's cause. So does one pack listed twice.
- Two packs that claim `backend/README.md`, or `README.md` and `readme.md`, raise `SEGenerationPackClash`. The cause names both packs and the path, and `exit_code == 2`. This clash is reported even when the file is outside one pack's folders, because the clash check runs first.
- A pack file outside its folders raises `SEGenerationPackOutsideFolders`, naming the pack and the file, with exit code 1.
- A file whose tool is no owner (`claude-code`) is not folder-checked, but is still clash-checked.
- No owners at all is allowed.
- `generate` writes nothing under `tmp_path` when the check fails: no file and no manifest.
- `generate` returns the `Manifest` of `Generation.generate` when the check passes.
- A single owner with the default folders (`["."]`) gives the same manifest and the same bytes on disk as `Generation.generate` called directly on the same batch (single-pack behaviour unchanged).

Follow AGENT.md (Tests). The code does not exist yet, so the import of the pinned modules is the only expected collection error.

Interface (the tests and the code meet on it): New module `hscaffold.managed.pack_claims.pack_claim` (file `src/hscaffold/managed/pack_claims/pack_claim.py`, with an empty `src/hscaffold/managed/pack_claims/__init__.py`):

class PackClaim: checks the files several packs claim before a generation writes any of them.
    def __init__(self, logger: Optional[Logger] = None) -> None: `self.logger = logger if logger else getLogger(__name__)`
    def check(self, owners: Sequence[PackOwnership], files: Sequence[Tuple[ManagedFile, bytes]]) -> List[Tuple[ManagedFile, bytes]]
        Runs these checks in this order. The first breach raises, and nothing is written:
        1. Two owners with the same `pack`, or two owners whose folders overlap (`PackOwnership.overlaps` is not `None`), raise `SEGenerationPackFolderClash`. Its cause names both packs and the folder.
        2. Two files whose `ManagedFile.path` is equal once case-folded (`str.casefold`) raise `SEGenerationPackClash`. Its cause names both claimants (`ManagedFile.tool`, in batch order, possibly the same tool twice) and the path or paths.
        3. A file whose `ManagedFile.tool` equals an owner's `pack`, and that this owner does not own (`owner.owns(file.path)` is `False`), raises `SEGenerationPackOutsideFolders`. Its cause names the pack and the file.
        A file whose tool is no owner's pack, such as an AI tool adapter's file, is checked only by rule 2. An empty `owners` is allowed. Returns the same `(file, content)` pairs, unchanged, sorted by `ManagedFile.path`.
    def generate(self, generation: Generation, owners: Sequence[PackOwnership], files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest
        Calls `self.check(owners, files)`, then returns `generation.generate(<the checked pairs>)`. It raises what `check` raises before anything is written, and lets `SEGenerationFileUnwritable` of `Generation` through.

New model `hscaffold.models.managed.pack_ownerships.pack_ownership.PackOwnership(pydantic.BaseModel)`, frozen, `extra="forbid"`:
    pack: str, required, a non-empty string.
    folders: List[str], default `["."]` (the whole root). Each folder is `.` alone or a relative `/` path inside the root, with one trailing `/` removed, and the folders are distinct once case-folded.
    def owns(self, path: str) -> bool: `True` for `["."]`, or when the path, case-folded, equals a folder or is below it (`folder + "/"` prefix).
    def overlaps(self, other: PackOwnership) -> Optional[str]: the first folder of `self` that is `.`, or equal to, inside or above one of `other`'s folders (case-folded, `.` in `other` overlaps all), else `None`.
    Its exceptions are in `hscaffold.models.managed.pack_ownerships.exceptions`: `SEInvalidPackOwnershipException(SEInvalidModelException)`, `SEPackOwnershipInvalidFolders` and `SEPackOwnershipInvalidPack`.

New errors in `hscaffold.managed.exceptions` (defined in `generation_errors.py`, subclasses of the existing `SEGenerationError(SEError)`):
    SEGenerationPackClash: `EXIT_CODE = ExitCode.USAGE` (2)
    SEGenerationPackFolderClash: `EXIT_CODE = ExitCode.USAGE` (2)
    SEGenerationPackOutsideFolders: `ExitCode.FAILURE` (1), inherited
    Each is built as `Cls(cause: str, action: str)` and has `.cause`, `.action`, `.message` and `.exit_code`.

Existing interfaces used, unchanged:
- `hscaffold.managed.generations.generation.Generation(scope_root: Path, scope: AiToolScope, engine_version: str, logger: Optional[Logger] = None)` with `.generate(files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`. It raises `SEGenerationFileUnwritable`.
- `hscaffold.models.managed.managed_files.managed_file.ManagedFile(path: str, tool: str, kind: ManagedFileKind, template: str, override: Optional[str] = None)`.
- `hscaffold.models.managed.enums.ManagedFileKind`, with `SKELETON = "skeleton"`.
- `hscaffold.models.managed.manifests.manifest.Manifest`: `files: List[ManifestEntry]` (each with `path`, `tool`, `kind`, `template`, `hash`, `override`), `entry(path) -> Optional[ManifestEntry]` and `is_managed(path) -> bool`.
- `hscaffold.managed.manifests.manifest_file.ManifestFile()`: `.read(scope_root: Path) -> Optional[Manifest]` and `.location(scope_root: Path) -> Path`.
- `hscaffold.models.config.ai_tools.enums.AiToolScope.PROJECT`.
- `hscaffold.exceptions.enums.ExitCode` (`FAILURE=1`, `USAGE=2`).

### <a id="k04"></a>K04: Tests of a clash between packs, the shared manifest and single-pack projects

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/packs/several_packs/test_pack_clash.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/packs/several_packs/test_pack_clash.py` fails only on the imports of the pinned modules not written yet, and the test-writer reports it. With K09 in place, `uv run pytest tests/packs/several_packs/test_pack_clash.py -n 2` passes.

**Brief:**

Write the behaviour tests of acceptance criteria 2, 3 and 4 of T2.04 in `tests/packs/several_packs/test_pack_clash.py`, one `TestPackClash` class. Here `tests/packs/` is the place REQ-T02-04 gives its tests.

Specifications:
- REQ-T02-04 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md), criteria 2, 3 and 6, and its Tests section: a fixture pack that claims a file of another fails with both names.
- I-T02-01, `skeleton` (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md).
- E-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md): one manifest, `files[].tool` is the pack that generated the file, and each path is listed once.
- D3 (docs/specs/06-decisions/product/d3-language-packs.md): single packs.
- NFR-PLAT-01 and NFR-PLAT-03 (docs/specs/05-non-functional/platforms.md).

The fixture packs are plain batches of `(ManagedFile, bytes)` with `tool` set to two fixture pack ids, for example `fixture-backend` owning `backend` and `fixture-frontend` owning `frontend`. They are generated with `PackClaim().generate(Generation(tmp_path, AiToolScope.PROJECT, "0.0.0"), owners, batch)`. The tests:
- Criterion 2: a fixture pack that also claims a file of the other (the same path, or a path that differs only by case) raises `SEGenerationPackClash` before anything is written. The cause names both pack ids and the file, and `exit_code == 2`. Afterwards no file and no `.hscaffold/manifest.json` exist under `tmp_path`.
- Criterion 3: after a valid generation of both fixture packs, `ManifestFile().read(tmp_path)` lists every generated path exactly once. Each entry's `tool` is the pack that owns it, the entries are sorted by path, and every path of one pack starts with that pack's folder.
- Criterion 4: a project with one pack (one `PackOwnership` with the default folders `["."]`, its files at the root) gives the same manifest bytes and the same file bytes through `PackClaim.generate` as through `Generation.generate` alone. A second run changes nothing.

Use sentence names and parametrize. Write no `__init__.py`. The new modules do not exist yet, so their import is the only expected collection error.

Interface (the tests and the code meet on it): New module `hscaffold.managed.pack_claims.pack_claim` (file `src/hscaffold/managed/pack_claims/pack_claim.py`, with an empty `src/hscaffold/managed/pack_claims/__init__.py`):

class PackClaim: checks the files several packs claim before a generation writes any of them.
    def __init__(self, logger: Optional[Logger] = None) -> None: `self.logger = logger if logger else getLogger(__name__)`
    def check(self, owners: Sequence[PackOwnership], files: Sequence[Tuple[ManagedFile, bytes]]) -> List[Tuple[ManagedFile, bytes]]
        Runs these checks in this order. The first breach raises, and nothing is written:
        1. Two owners with the same `pack`, or two owners whose folders overlap (`PackOwnership.overlaps` is not `None`), raise `SEGenerationPackFolderClash`. Its cause names both packs and the folder.
        2. Two files whose `ManagedFile.path` is equal once case-folded (`str.casefold`) raise `SEGenerationPackClash`. Its cause names both claimants (`ManagedFile.tool`, in batch order, possibly the same tool twice) and the path or paths.
        3. A file whose `ManagedFile.tool` equals an owner's `pack`, and that this owner does not own (`owner.owns(file.path)` is `False`), raises `SEGenerationPackOutsideFolders`. Its cause names the pack and the file.
        A file whose tool is no owner's pack, such as an AI tool adapter's file, is checked only by rule 2. An empty `owners` is allowed. Returns the same `(file, content)` pairs, unchanged, sorted by `ManagedFile.path`.
    def generate(self, generation: Generation, owners: Sequence[PackOwnership], files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest
        Calls `self.check(owners, files)`, then returns `generation.generate(<the checked pairs>)`. It raises what `check` raises before anything is written, and lets `SEGenerationFileUnwritable` of `Generation` through.

New model `hscaffold.models.managed.pack_ownerships.pack_ownership.PackOwnership(pydantic.BaseModel)`, frozen, `extra="forbid"`:
    pack: str, required, a non-empty string.
    folders: List[str], default `["."]` (the whole root). Each folder is `.` alone or a relative `/` path inside the root, with one trailing `/` removed, and the folders are distinct once case-folded.
    def owns(self, path: str) -> bool: `True` for `["."]`, or when the path, case-folded, equals a folder or is below it (`folder + "/"` prefix).
    def overlaps(self, other: PackOwnership) -> Optional[str]: the first folder of `self` that is `.`, or equal to, inside or above one of `other`'s folders (case-folded, `.` in `other` overlaps all), else `None`.
    Its exceptions are in `hscaffold.models.managed.pack_ownerships.exceptions`: `SEInvalidPackOwnershipException(SEInvalidModelException)`, `SEPackOwnershipInvalidFolders` and `SEPackOwnershipInvalidPack`.

New errors in `hscaffold.managed.exceptions` (defined in `generation_errors.py`, subclasses of the existing `SEGenerationError(SEError)`):
    SEGenerationPackClash: `EXIT_CODE = ExitCode.USAGE` (2)
    SEGenerationPackFolderClash: `EXIT_CODE = ExitCode.USAGE` (2)
    SEGenerationPackOutsideFolders: `ExitCode.FAILURE` (1), inherited
    Each is built as `Cls(cause: str, action: str)` and has `.cause`, `.action`, `.message` and `.exit_code`.

Existing interfaces used, unchanged:
- `hscaffold.managed.generations.generation.Generation(scope_root: Path, scope: AiToolScope, engine_version: str, logger: Optional[Logger] = None)` with `.generate(files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`. It raises `SEGenerationFileUnwritable`.
- `hscaffold.models.managed.managed_files.managed_file.ManagedFile(path: str, tool: str, kind: ManagedFileKind, template: str, override: Optional[str] = None)`.
- `hscaffold.models.managed.enums.ManagedFileKind`, with `SKELETON = "skeleton"`.
- `hscaffold.models.managed.manifests.manifest.Manifest`: `files: List[ManifestEntry]` (each with `path`, `tool`, `kind`, `template`, `hash`, `override`), `entry(path) -> Optional[ManifestEntry]` and `is_managed(path) -> bool`.
- `hscaffold.managed.manifests.manifest_file.ManifestFile()`: `.read(scope_root: Path) -> Optional[Manifest]` and `.location(scope_root: Path) -> Path`.
- `hscaffold.models.config.ai_tools.enums.AiToolScope.PROJECT`.
- `hscaffold.exceptions.enums.ExitCode` (`FAILURE=1`, `USAGE=2`).

### <a id="k05"></a>K05: Test of a mixed Python and TypeScript project with the real packs

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/packs/several_packs/test_mixed_project.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/packs/several_packs/test_mixed_project.py` fails only on the imports of this ticket's pinned modules not written yet, and the test-writer reports it. With K09 in place, `uv run pytest tests/packs/several_packs/test_mixed_project.py -n 2` passes, skipping only the command runs whose tool is missing.

**Brief:**

Write the test of acceptance criterion 1 of T2.04 in `tests/packs/several_packs/test_mixed_project.py`, one `TestMixedProject` class. The test generates a project in a temporary folder with the real Python and TypeScript packs. Both skeletons are generated, each in its own folders, and each passes its own commands.

Specifications:
- REQ-T02-04 criterion 1 and its Tests section (docs/specs/03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md). The folders `backend/` for `python` and `frontend/` for `typescript` are Proposed there, and are taken as the test's input.
- I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): `skeleton(config, folders)` returns `SkeletonFile`s (target path, template, kind). `commands(toolchain)` returns the five `ToolchainCommand`s (install, format, lint, typecheck, test), each a command line and a working folder. The engine, not the pack, runs them.
- E-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md).
- NFR-PLAT-01 (docs/specs/05-non-functional/platforms.md).

The pack interface, the Python pack and the TypeScript pack come from T2.01, T2.02 and T2.03 (`src/hscaffold/packs/`). They are merged before this ticket starts (start rule, TKT-16). Use them as they are on the branch: read their code first, reach them the way T2.01's own tests do (the registry kind `language-pack` or their modules), and render each `SkeletonFile` to bytes through the template code of `src/hscaffold/managed/` the packs' own tests use. Then:
1. Build a `ManagedFile` per skeleton file, with `tool` = the pack id and `kind = ManagedFileKind.SKELETON`.
2. Generate the whole batch with `PackClaim().generate(Generation(tmp_path, AiToolScope.PROJECT, "0.0.0"), [PackOwnership(pack="python", folders=["backend"]), PackOwnership(pack="typescript", folders=["frontend"])], batch)`.
3. Assert that every Python file lies under `backend/`, every TypeScript file under `frontend/`, and that the manifest lists each path once with its pack.
4. Run each pack's five commands with `subprocess` in their working folder below `tmp_path`, and assert exit code 0.

When a command's executable (`uv`, `pnpm`...) is not on `PATH` (`shutil.which`), skip that pack's command run with a reason, because a missing tool is no failure of the engine. Raise the timeout with `@pytest.mark.timeout` where an install needs more than the 300 s default.

If the pack interface or a pack is missing on the branch, stop and report it in `blocked_by` (TKT-19). Do not write a stand-in pack. Follow AGENT.md (Tests). The new modules of this ticket do not exist yet, so their import is the only expected collection error.

Interface (the tests and the code meet on it): New module `hscaffold.managed.pack_claims.pack_claim` (file `src/hscaffold/managed/pack_claims/pack_claim.py`, with an empty `src/hscaffold/managed/pack_claims/__init__.py`):

class PackClaim: checks the files several packs claim before a generation writes any of them.
    def __init__(self, logger: Optional[Logger] = None) -> None: `self.logger = logger if logger else getLogger(__name__)`
    def check(self, owners: Sequence[PackOwnership], files: Sequence[Tuple[ManagedFile, bytes]]) -> List[Tuple[ManagedFile, bytes]]
        Runs these checks in this order. The first breach raises, and nothing is written:
        1. Two owners with the same `pack`, or two owners whose folders overlap (`PackOwnership.overlaps` is not `None`), raise `SEGenerationPackFolderClash`. Its cause names both packs and the folder.
        2. Two files whose `ManagedFile.path` is equal once case-folded (`str.casefold`) raise `SEGenerationPackClash`. Its cause names both claimants (`ManagedFile.tool`, in batch order, possibly the same tool twice) and the path or paths.
        3. A file whose `ManagedFile.tool` equals an owner's `pack`, and that this owner does not own (`owner.owns(file.path)` is `False`), raises `SEGenerationPackOutsideFolders`. Its cause names the pack and the file.
        A file whose tool is no owner's pack, such as an AI tool adapter's file, is checked only by rule 2. An empty `owners` is allowed. Returns the same `(file, content)` pairs, unchanged, sorted by `ManagedFile.path`.
    def generate(self, generation: Generation, owners: Sequence[PackOwnership], files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest
        Calls `self.check(owners, files)`, then returns `generation.generate(<the checked pairs>)`. It raises what `check` raises before anything is written, and lets `SEGenerationFileUnwritable` of `Generation` through.

New model `hscaffold.models.managed.pack_ownerships.pack_ownership.PackOwnership(pydantic.BaseModel)`, frozen, `extra="forbid"`:
    pack: str, required, a non-empty string.
    folders: List[str], default `["."]` (the whole root). Each folder is `.` alone or a relative `/` path inside the root, with one trailing `/` removed, and the folders are distinct once case-folded.
    def owns(self, path: str) -> bool: `True` for `["."]`, or when the path, case-folded, equals a folder or is below it (`folder + "/"` prefix).
    def overlaps(self, other: PackOwnership) -> Optional[str]: the first folder of `self` that is `.`, or equal to, inside or above one of `other`'s folders (case-folded, `.` in `other` overlaps all), else `None`.
    Its exceptions are in `hscaffold.models.managed.pack_ownerships.exceptions`: `SEInvalidPackOwnershipException(SEInvalidModelException)`, `SEPackOwnershipInvalidFolders` and `SEPackOwnershipInvalidPack`.

New errors in `hscaffold.managed.exceptions` (defined in `generation_errors.py`, subclasses of the existing `SEGenerationError(SEError)`):
    SEGenerationPackClash: `EXIT_CODE = ExitCode.USAGE` (2)
    SEGenerationPackFolderClash: `EXIT_CODE = ExitCode.USAGE` (2)
    SEGenerationPackOutsideFolders: `ExitCode.FAILURE` (1), inherited
    Each is built as `Cls(cause: str, action: str)` and has `.cause`, `.action`, `.message` and `.exit_code`.

Existing interfaces used, unchanged:
- `hscaffold.managed.generations.generation.Generation(scope_root: Path, scope: AiToolScope, engine_version: str, logger: Optional[Logger] = None)` with `.generate(files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`. It raises `SEGenerationFileUnwritable`.
- `hscaffold.models.managed.managed_files.managed_file.ManagedFile(path: str, tool: str, kind: ManagedFileKind, template: str, override: Optional[str] = None)`.
- `hscaffold.models.managed.enums.ManagedFileKind`, with `SKELETON = "skeleton"`.
- `hscaffold.models.managed.manifests.manifest.Manifest`: `files: List[ManifestEntry]` (each with `path`, `tool`, `kind`, `template`, `hash`, `override`), `entry(path) -> Optional[ManifestEntry]` and `is_managed(path) -> bool`.
- `hscaffold.managed.manifests.manifest_file.ManifestFile()`: `.read(scope_root: Path) -> Optional[Manifest]` and `.location(scope_root: Path) -> Path`.
- `hscaffold.models.config.ai_tools.enums.AiToolScope.PROJECT`.
- `hscaffold.exceptions.enums.ExitCode` (`FAILURE=1`, `USAGE=2`).

### <a id="k06"></a>K06: Test that a pack imports no other pack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | none |

**Files** (only this task may change them in its wave):

- `tests/packs/several_packs/test_pack_imports.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/packs/several_packs/test_pack_imports.py` collects with no error, and `uv run pytest tests/packs/several_packs/test_pack_imports.py -n 2` passes.

**Brief:**

Write the test of acceptance criterion 5 of T2.04 in `tests/packs/several_packs/test_pack_imports.py`, one `TestPackImports` class: a pack module imports no other pack.

Specifications:
- I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): a pack never reads another pack's files.
- REQ-T02-04 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md).
- Repository layout (docs/specs/03-technical/repository-layout.md): "a pack or an adapter imports the engine's interfaces, never another pack or adapter".

Reuse the existing convention scanner. Do not write a new one.
1. On the repository root (`Path` of the checkout), `PackAdapterImportScanner(root).breaches()` holds no breach whose file is under `src/hscaffold/packs/`.
2. In a temporary tree, write two pack modules under `tmp_path / "src" / "hscaffold" / "packs"`: `alpha/alpha_pack.py`, importing `hscaffold.packs.beta.beta_pack`, and `beta/beta_pack.py`. The scanner then reports exactly one breach naming `packs/alpha` and `packs/beta`.
3. An import of the interface module `hscaffold.packs` itself is no breach.

Write the tree's files with `encoding="utf-8"`. Follow AGENT.md (Tests). This test uses only existing code, so it must collect and pass now.

Interface (the tests and the code meet on it): Existing test code, used unchanged:
- `tests.conventions.scanners.layout.pack_adapter_import.PackAdapterImportScanner(tests.conventions.base.rule.RuleScanner)`, built as `PackAdapterImportScanner(root: Path)`. Its `breaches(self) -> List[str]` returns sorted lines `"<file>:<line> packs/<own> imports packs/<other>"` for every import, in `<root>/<SOURCE_FOLDER>/packs/<name>/...`, of another pack (`hscaffold.packs.<other>...`). The interface modules `hscaffold.packs` and `hscaffold.adapters.<kind>` are allowed.
- `tests.conventions.helpers.SOURCE_FOLDER`: the source folder below the root (`src/hscaffold`).
This task creates no module of `src/`.

### <a id="k07"></a>K07: PackOwnership model and its exceptions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K09](#k09), [K10](#k10) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/models/managed/pack_ownerships/__init__.py`
- `src/hscaffold/models/managed/pack_ownerships/pack_ownership.py`
- `src/hscaffold/models/managed/pack_ownerships/exceptions/__init__.py`
- `src/hscaffold/models/managed/pack_ownerships/exceptions/pack_ownership_exceptions.py`

**Done when:** `uv run pytest tests/models/managed/pack_ownerships -n 2` passes. `uv run pytest tests/conventions -n 2` passes. `uv run ruff check src/hscaffold/models/managed/pack_ownerships` and `uv run mypy src` report nothing new.

**Brief:**

Create the Pydantic model `PackOwnership`, the folders one language pack owns in a generation, with its exceptions, in the `models` layer (D37: it imports only `hscaffold.models` and `hscaffold.exceptions`, and never logs).

Specifications:
- REQ-T02-04 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md): each pack owns its own folders.
- I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): `skeleton` takes the folders the pack owns.
- NFR-PLAT-03 (docs/specs/05-non-functional/platforms.md): forward slashes, case-insensitive file systems.
- D3 (docs/specs/06-decisions/product/d3-language-packs.md): single-pack projects unchanged, so the default is `["."]`.

Follow AGENT.md, the Pydantic models section:
- `Field(description=...)` on each field, with one `validate_<field>` (`mode="before"`, no `@classmethod`) that raises its own exception.
- `None` becomes the default.
- `extra="forbid"`, `frozen=True` and `validate_default=True`.

Write the path rules the way `ManagedFile._inside_root` does in `src/hscaffold/models/managed/managed_files/managed_file.py`. The messages follow AGENT.md (Messages): `Invalid folders: {value!r}.` then `Must be ...`. Write Google docstrings with `Attributes:` listing every constant. The exceptions file has the base `SEInvalidPackOwnershipException` first, then the others sorted, re-exported by `exceptions/__init__.py` in a sorted `__all__`. `pack_ownerships/__init__.py` is empty.

Interface (the tests and the code meet on it): Module `hscaffold.models.managed.pack_ownerships.pack_ownership` (new file `src/hscaffold/models/managed/pack_ownerships/pack_ownership.py`):

class PackOwnership(pydantic.BaseModel): the folders one language pack owns in a generation.
    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)
    ROOT: ClassVar[str] = "."
    PATH_SEPARATOR: ClassVar[str] = "/"
    DRIVE_PATTERN: ClassVar[str] = r"^[A-Za-z]:"
    pack: str: required, with `Field(description=...)`. `validate_pack(mode="before")` strips it and raises `SEPackOwnershipInvalidPack` when it is no string or is empty once stripped.
    folders: List[str]: defaults to `["."]`, with `Field(description=...)`. `validate_folders(mode="before")` does this:
        - `None` becomes `["."]`.
        - Otherwise the value must be a non-empty list of strings. Each one is stripped and loses one trailing `/`.
        - Each folder is either `.` (the whole root) or a relative path with `/` separators: no backslash, no leading `/`, no drive letter, and no empty, `.` or `..` segment.
        - `.` is allowed only alone, and no two folders may be equal once case-folded (`str.casefold`).
        - Any breach raises `SEPackOwnershipInvalidFolders`. The validator returns the cleaned list in its given order.
    def owns(self, path: str) -> bool: `True` when `folders == ["."]`, or when `path.casefold()` equals a folder's casefold or starts with `folder.casefold() + "/"`. Otherwise `False`.
    def overlaps(self, other: PackOwnership) -> Optional[str]: returns the first folder of `self`, in its order, that overlaps one of `other`'s folders. A folder overlaps another when it is `.`, or equal to, inside or above it, compared case-folded. `.` in `other` overlaps every folder. Returns `None` when they share nothing.

Module `hscaffold.models.managed.pack_ownerships.exceptions` (`__init__.py` re-exports, in a sorted `__all__`): `SEInvalidPackOwnershipException`, `SEPackOwnershipInvalidFolders`, `SEPackOwnershipInvalidPack`. They are defined in `hscaffold.models.managed.pack_ownerships.exceptions.pack_ownership_exceptions`:
    class SEInvalidPackOwnershipException(hscaffold.exceptions.SEInvalidModelException): exit code `ExitCode.USAGE` (2), inherited.
    class SEPackOwnershipInvalidFolders(SEInvalidPackOwnershipException)
    class SEPackOwnershipInvalidPack(SEInvalidPackOwnershipException)
Each is built as `Cls(cause: str, action: str)` and has `.cause`, `.action`, `.message` and `.exit_code` (from `SEException`).
`ExitCode` is in `hscaffold.exceptions.enums`: `SUCCESS=0`, `FAILURE=1`, `USAGE=2`.

### <a id="k08"></a>K08: Pack clash errors of the generation family

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K09](#k09), [K11](#k11) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/managed/exceptions/generation_errors.py`
- `src/hscaffold/managed/exceptions/__init__.py`

**Done when:** `uv run pytest tests/managed/exceptions -n 2` passes. `uv run pytest tests/conventions -n 2` passes. `uv run ruff check src/hscaffold/managed/exceptions` reports nothing.

**Brief:**

Add three errors to the `SEGenerationError` family in the existing `src/hscaffold/managed/exceptions/generation_errors.py`, and re-export them from `src/hscaffold/managed/exceptions/__init__.py` in its sorted `__all__`. The folder already holds 5 of 5 Python files (AGENT.md, File shape), so add no file.

Specifications:
- REQ-T02-04 criterion 2 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md): a clash between packs exits 2.
- I-T02-01, Errors (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): exit 1 for a pack's fault, exit 2 when the cause is the configuration.
- NFR-PLAT-03 (docs/specs/05-non-functional/platforms.md): a case-only clash.

Follow AGENT.md (Exceptions):
- The base comes first, then the others sorted by name.
- Each docstring reads `Raised when ...`. `EXIT_CODE` is a `ClassVar[ExitCode]`, listed under `Attributes:`, as `src/hscaffold/registry/exceptions/registry_errors.py` does.

Interface (the tests and the code meet on it): Module `hscaffold.managed.exceptions.generation_errors`: an existing file, extended. The folder `src/hscaffold/managed/exceptions/` already holds 5 of 5 Python files, so no file is added. The classes, base first then sorted by name:
    class SEGenerationError(hscaffold.exceptions.SEError): existing, `EXIT_CODE` `ExitCode.FAILURE`.
    class SEGenerationFileUnwritable(SEGenerationError): existing, `ExitCode.FAILURE`.
    class SEGenerationPackClash(SEGenerationError): `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE`. Raised when two packs or tools claim one file, or two paths that differ only by case.
    class SEGenerationPackFolderClash(SEGenerationError): `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE`. Raised when two packs own one folder, or one folder inside the other, or when one pack is listed twice.
    class SEGenerationPackOutsideFolders(SEGenerationError): keeps the inherited `ExitCode.FAILURE`. Raised when a pack's file lies outside the folders it owns.
The package `hscaffold.managed.exceptions` re-exports `SEGenerationPackClash`, `SEGenerationPackFolderClash` and `SEGenerationPackOutsideFolders` in its sorted `__all__`, beside the existing names.
Each error is built as `Cls(cause: str, action: str)` and has `.cause`, `.action`, `.message` (`f"{cause}\n{action}"`) and `.exit_code`.
`ExitCode` is in `hscaffold.exceptions.enums`: `SUCCESS=0`, `FAILURE=1`, `USAGE=2`.

### <a id="k09"></a>K09: PackClaim: check the files of several packs, then generate

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K04](#k04), [K05](#k05), [K07](#k07), [K08](#k08) | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/managed/pack_claims/__init__.py`
- `src/hscaffold/managed/pack_claims/pack_claim.py`

**Done when:** `uv run pytest tests/managed/pack_claims tests/packs/several_packs -n 2` passes. `uv run pytest tests/managed -n 2` passes. `uv run pytest tests/conventions -n 2` passes. `uv run ruff check src/hscaffold/managed/pack_claims` and `uv run mypy src` report nothing new.

**Brief:**

Create `PackClaim` in `src/hscaffold/managed/pack_claims/pack_claim.py`, with an empty `__init__.py`. It is the check that runs before a generation of several language packs writes anything, and then the generation itself through the existing `Generation`.

Specifications:
- REQ-T02-04 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md): several packs in `languages`, each owning its folders, one manifest, a file claimed by two packs refused before writing with both packs and the file named, exit 2, and single-pack projects unchanged.
- I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): a target outside the pack's folders, or a path another pack claims, both named.
- E-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md): `files[].tool` is the pack.
- NFR-PLAT-03 (docs/specs/05-non-functional/platforms.md): case-only clashes.
- D3 (docs/specs/06-decisions/product/d3-language-packs.md).
- Repository layout (docs/specs/03-technical/repository-layout.md): `managed/` holds the manifest and the generation.

**Do not change `Generation`**, so single-pack behaviour stays the same: `PackClaim.generate` checks the batch, then calls `generation.generate`. Follow AGENT.md:
- One class in the file, with the two banners, a Google docstring on every method, and the logger stored as `self.logger = logger if logger else getLogger(__name__)`.
- `DEBUG` for decisions, `INFO` for what was done, and `ERROR` with lazy arguments just before each raise. Messages carry one sentence per line, the first ending with `# noqa: E501`.
- Imports in their three commented groups, and no file content in the logs, only paths and counts.

Interface (the tests and the code meet on it): New module `hscaffold.managed.pack_claims.pack_claim` (file `src/hscaffold/managed/pack_claims/pack_claim.py`, with an empty `src/hscaffold/managed/pack_claims/__init__.py`):

class PackClaim: checks the files several packs claim before a generation writes any of them.
    def __init__(self, logger: Optional[Logger] = None) -> None: `self.logger = logger if logger else getLogger(__name__)`
    def check(self, owners: Sequence[PackOwnership], files: Sequence[Tuple[ManagedFile, bytes]]) -> List[Tuple[ManagedFile, bytes]]
        Runs these checks in this order. The first breach raises, and nothing is written:
        1. Two owners with the same `pack`, or two owners whose folders overlap (`PackOwnership.overlaps` is not `None`), raise `SEGenerationPackFolderClash`. Its cause names both packs and the folder.
        2. Two files whose `ManagedFile.path` is equal once case-folded (`str.casefold`) raise `SEGenerationPackClash`. Its cause names both claimants (`ManagedFile.tool`, in batch order, possibly the same tool twice) and the path or paths.
        3. A file whose `ManagedFile.tool` equals an owner's `pack`, and that this owner does not own (`owner.owns(file.path)` is `False`), raises `SEGenerationPackOutsideFolders`. Its cause names the pack and the file.
        A file whose tool is no owner's pack, such as an AI tool adapter's file, is checked only by rule 2. An empty `owners` is allowed. Returns the same `(file, content)` pairs, unchanged, sorted by `ManagedFile.path`.
    def generate(self, generation: Generation, owners: Sequence[PackOwnership], files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest
        Calls `self.check(owners, files)`, then returns `generation.generate(<the checked pairs>)`. It raises what `check` raises before anything is written, and lets `SEGenerationFileUnwritable` of `Generation` through.

New model `hscaffold.models.managed.pack_ownerships.pack_ownership.PackOwnership(pydantic.BaseModel)`, frozen, `extra="forbid"`:
    pack: str, required, a non-empty string.
    folders: List[str], default `["."]` (the whole root). Each folder is `.` alone or a relative `/` path inside the root, with one trailing `/` removed, and the folders are distinct once case-folded.
    def owns(self, path: str) -> bool: `True` for `["."]`, or when the path, case-folded, equals a folder or is below it (`folder + "/"` prefix).
    def overlaps(self, other: PackOwnership) -> Optional[str]: the first folder of `self` that is `.`, or equal to, inside or above one of `other`'s folders (case-folded, `.` in `other` overlaps all), else `None`.
    Its exceptions are in `hscaffold.models.managed.pack_ownerships.exceptions`: `SEInvalidPackOwnershipException(SEInvalidModelException)`, `SEPackOwnershipInvalidFolders` and `SEPackOwnershipInvalidPack`.

New errors in `hscaffold.managed.exceptions` (defined in `generation_errors.py`, subclasses of the existing `SEGenerationError(SEError)`):
    SEGenerationPackClash: `EXIT_CODE = ExitCode.USAGE` (2)
    SEGenerationPackFolderClash: `EXIT_CODE = ExitCode.USAGE` (2)
    SEGenerationPackOutsideFolders: `ExitCode.FAILURE` (1), inherited
    Each is built as `Cls(cause: str, action: str)` and has `.cause`, `.action`, `.message` and `.exit_code`.

Existing interfaces used, unchanged:
- `hscaffold.managed.generations.generation.Generation(scope_root: Path, scope: AiToolScope, engine_version: str, logger: Optional[Logger] = None)` with `.generate(files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`. It raises `SEGenerationFileUnwritable`.
- `hscaffold.models.managed.managed_files.managed_file.ManagedFile(path: str, tool: str, kind: ManagedFileKind, template: str, override: Optional[str] = None)`.
- `hscaffold.models.managed.enums.ManagedFileKind`, with `SKELETON = "skeleton"`.
- `hscaffold.models.managed.manifests.manifest.Manifest`: `files: List[ManifestEntry]` (each with `path`, `tool`, `kind`, `template`, `hash`, `override`), `entry(path) -> Optional[ManifestEntry]` and `is_managed(path) -> bool`.
- `hscaffold.managed.manifests.manifest_file.ManifestFile()`: `.read(scope_root: Path) -> Optional[Manifest]` and `.location(scope_root: Path) -> Path`.
- `hscaffold.models.config.ai_tools.enums.AiToolScope.PROJECT`.
- `hscaffold.exceptions.enums.ExitCode` (`FAILURE=1`, `USAGE=2`).

### <a id="k10"></a>K10: README and graph of src/hscaffold/models/managed

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K07](#k07) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/models/managed/README.md`
- `src/hscaffold/models/managed/.graphify/graph.svg`
- `src/hscaffold/models/managed/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/models/managed` prints nothing.

**Brief:**

Update `src/hscaffold/models/managed/README.md` for the new `PackOwnership` model (`pack_ownerships/`), following the `readme` skill (`.claude/skills/readme/`) and TKT-29 (docs/harness/rules/tkt-29.md). Say what the model holds, how it works and how it fits beside `ManagedFile` and `Manifest` in the Mermaid diagram:
- the folders one language pack owns, with the default `.` (the whole root) that keeps a single-pack project unchanged;
- the path rules (forward slashes, inside the root, distinct once case-folded);
- `owns` and `overlaps`;
- its three exceptions.

Then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/models/managed`.

Link these specifications by their IDs, as paths relative to the README:
- REQ-T02-04 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md)
- I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)
- E-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)
- NFR-PLAT-03 (docs/specs/05-non-functional/platforms.md)

Write plain British English, with no em dash. Do not touch the container READMEs (`src/hscaffold/models/README.md`, `src/hscaffold/README.md`): `ticket_tree.py integrate` redraws them.

### <a id="k11"></a>K11: README and graph of src/hscaffold/managed

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K08](#k08), [K09](#k09) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/managed/README.md`
- `src/hscaffold/managed/.graphify/graph.svg`
- `src/hscaffold/managed/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/managed` prints nothing.

**Brief:**

Update `src/hscaffold/managed/README.md` for the new `pack_claims/` (`PackClaim`) and the three new errors of `exceptions/generation_errors.py`, following the `readme` skill (`.claude/skills/readme/`) and TKT-29 (docs/harness/rules/tkt-29.md). Explain:
- how a generation of several language packs is checked before anything is written: overlapping folders first (exit 2), then two claims on one path once case-folded, naming both packs and the file (exit 2), then a pack file outside its folders (exit 1);
- that the checked batch then goes to the unchanged `Generation`, so the one manifest lists each file once with its pack in `tool`;
- that a single-pack project behaves as before.

Add `PackClaim` to the Mermaid diagram beside `Generation` and `ManifestFile`. Then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/managed`.

Link these specifications by their IDs, as paths relative to the README:
- REQ-T02-04 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md)
- I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)
- E-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)
- D3 (docs/specs/06-decisions/product/d3-language-packs.md)
- NFR-PLAT-03 (docs/specs/05-non-functional/platforms.md)

Write plain British English, with no em dash. Do not touch the container README `src/hscaffold/README.md`.

### <a id="k12"></a>K12: TypeScript pack: pnpm 11+ build approval in pnpm-workspace.yaml

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K05](#k05) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/packs/typescript/templates/common/pnpm-workspace.yaml.tpl`
- `src/hscaffold/packs/typescript/skeletons/skeleton.py`
- `tests/packs/typescript/skeletons/test_skeleton.py`
- `src/hscaffold/packs/typescript/README.md`
- `src/hscaffold/packs/typescript/.graphify/graph.svg`
- `src/hscaffold/packs/typescript/.graphify/GRAPH_REPORT.md`

**Done when:** `uv run pytest tests/packs/typescript -n 2 --ignore=tests/packs/typescript/generated_projects` passes. `HSCAFFOLD_NODE_PROJECTS=1 uv run pytest tests/packs/typescript/generated_projects -p no:xdist` passes. `uv run pytest tests/packs/several_packs -p no:xdist` passes. `uv run pytest tests/conventions -n 2` passes. `python3 .claude/scripts/docs/readmes.py check` prints nothing for `src/hscaffold/packs/typescript`.

**Brief:**

Make the TypeScript pack's generated projects install with current pnpm. Today `pnpm install` fails in a generated project with pnpm 11 and later (12.21 on this machine): the project approves esbuild's build script only through `pnpm.onlyBuiltDependencies` in `package.json`, which those versions ignore, as they read the build approvals from `pnpm-workspace.yaml`. This makes `test_each_pack_passes_its_five_commands_in_its_own_folder[typescript]` of `tests/packs/several_packs/test_mixed_project.py` fail. Fix the pack, never the test.

Specifications:
- REQ-T02-04 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md): each pack's project passes its own commands in its own folder.
- I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): `skeleton` writes a project that runs.

What to do:
1. Add the template `src/hscaffold/packs/typescript/templates/common/pnpm-workspace.yaml.tpl`, which approves the build of `esbuild` in the form the installed pnpm reads. A refused hand-off of this run found that `allowBuilds:` with `esbuild: true` works with pnpm 12.21. Check with `pnpm --version` and a real `pnpm install` in a generated project, and keep the file accepted by pnpm 10 too, which CI pins: if pnpm 10 needs `onlyBuiltDependencies` in this file, write both keys. Record what you checked as a decision.
2. In `src/hscaffold/packs/typescript/skeletons/skeleton.py`, write this file as `pnpm-workspace.yaml` beside `package.json` for the toolchains that run pnpm (`default` and `jest`), and never for `npm`. The skeleton chooses its files by test runner today, and `npm` shares the `vitest` runner with `default`, so key this file on the toolchain. Keep the `pnpm.onlyBuiltDependencies` entry of the `package.json` templates unchanged.
3. Update `tests/packs/typescript/skeletons/test_skeleton.py` (T2.03's test of the exact file lists) for the new file, with a test that `npm` gets no `pnpm-workspace.yaml`.
4. Update `src/hscaffold/packs/typescript/README.md` for the new file, and redraw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/packs/typescript` (TKT-29).

Do not touch `tests/conventions/helpers.py`. Follow AGENT.md.

Interface (the tests and the code meet on it): Existing class `hscaffold.packs.typescript.skeletons.skeleton.TypeScriptSkeleton`: `files_of(folders: Sequence[str], toolchain: str) -> List[SkeletonFile]`, unchanged in signature. For `default` and `jest` its list now also holds one `SkeletonFile(target_path="<folder>/pnpm-workspace.yaml", template="common/pnpm-workspace.yaml.tpl")` per folder (no folder prefix for the root); for `npm` it does not. `TypeScriptPack.skeleton` and `TypeScriptPack.templates_folder()` are unchanged.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the PackOwnership model",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/models/managed/pack_ownerships/test_pack_ownership.py"
    ],
    "brief": "Write the tests of the new Pydantic model `PackOwnership`: the folders one language pack owns in a generation of several packs.\n\nSpecifications: REQ-T02-04 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md) says each pack owns its own folders. I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) passes `skeleton` the folders a pack owns. NFR-PLAT-03 (docs/specs/05-non-functional/platforms.md) wants forward slashes and treats paths that differ only by case as the same path. D3 (docs/specs/06-decisions/product/d3-language-packs.md) and its open question Q7 mean a single-pack project must stay unchanged, so the default `folders` is `[\".\"]`, the whole root.\n\nWrite one `TestPackOwnership` class in `tests/models/managed/pack_ownerships/test_pack_ownership.py`. Give it the six model tests of AGENT.md (Tests): `test_defaults` (folders is `[\".\"]`), `test_full_valid_construction`, `test_none_becomes_the_default` (`folders=None` gives `[\".\"]`), `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. `test_rejects_bad_values` is parametrised: an empty or blank pack and a non-string pack raise `SEPackOwnershipInvalidPack`. For folders, each of these raises `SEPackOwnershipInvalidFolders`: an empty list, a non-list, a folder with a backslash, an absolute `/x`, a drive letter `C:/x`, an empty, `.` or `..` segment (`a//b`, `a/./b`, `../a`), `.` next to another folder, and two folders equal once case-folded (`backend`, `Backend`). Add these tests too:\n- A trailing `/` is removed (`backend/` gives `backend`).\n- `owns` holds for a file in a folder or below it, is case-insensitive, and refuses `backend2/x` for `backend`. The default `[\".\"]` owns everything.\n- `overlaps` returns the folder for an equal folder, a folder inside another, a folder above another, and the root `.`. It returns `None` for `backend` against `frontend`.\n\nAssert the exact exceptions. Use `pytest.mark.parametrize`, and name each test as a sentence. Write no `__init__.py`, and no docstrings, banners or import comments. The model does not exist yet, so the import of the pinned module is the only expected collection error.\n\nInterface (the tests and the code meet on it): Module `hscaffold.models.managed.pack_ownerships.pack_ownership` (new file `src/hscaffold/models/managed/pack_ownerships/pack_ownership.py`):\n\nclass PackOwnership(pydantic.BaseModel): the folders one language pack owns in a generation.\n    model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True)\n    ROOT: ClassVar[str] = \".\"\n    PATH_SEPARATOR: ClassVar[str] = \"/\"\n    DRIVE_PATTERN: ClassVar[str] = r\"^[A-Za-z]:\"\n    pack: str: required, with `Field(description=...)`. `validate_pack(mode=\"before\")` strips it and raises `SEPackOwnershipInvalidPack` when it is no string or is empty once stripped.\n    folders: List[str]: defaults to `[\".\"]`, with `Field(description=...)`. `validate_folders(mode=\"before\")` does this:\n        - `None` becomes `[\".\"]`.\n        - Otherwise the value must be a non-empty list of strings. Each one is stripped and loses one trailing `/`.\n        - Each folder is either `.` (the whole root) or a relative path with `/` separators: no backslash, no leading `/`, no drive letter, and no empty, `.` or `..` segment.\n        - `.` is allowed only alone, and no two folders may be equal once case-folded (`str.casefold`).\n        - Any breach raises `SEPackOwnershipInvalidFolders`. The validator returns the cleaned list in its given order.\n    def owns(self, path: str) -> bool: `True` when `folders == [\".\"]`, or when `path.casefold()` equals a folder's casefold or starts with `folder.casefold() + \"/\"`. Otherwise `False`.\n    def overlaps(self, other: PackOwnership) -> Optional[str]: returns the first folder of `self`, in its order, that overlaps one of `other`'s folders. A folder overlaps another when it is `.`, or equal to, inside or above it, compared case-folded. `.` in `other` overlaps every folder. Returns `None` when they share nothing.\n\nModule `hscaffold.models.managed.pack_ownerships.exceptions` (`__init__.py` re-exports, in a sorted `__all__`): `SEInvalidPackOwnershipException`, `SEPackOwnershipInvalidFolders`, `SEPackOwnershipInvalidPack`. They are defined in `hscaffold.models.managed.pack_ownerships.exceptions.pack_ownership_exceptions`:\n    class SEInvalidPackOwnershipException(hscaffold.exceptions.SEInvalidModelException): exit code `ExitCode.USAGE` (2), inherited.\n    class SEPackOwnershipInvalidFolders(SEInvalidPackOwnershipException)\n    class SEPackOwnershipInvalidPack(SEInvalidPackOwnershipException)\nEach is built as `Cls(cause: str, action: str)` and has `.cause`, `.action`, `.message` and `.exit_code` (from `SEException`).\n`ExitCode` is in `hscaffold.exceptions.enums`: `SUCCESS=0`, `FAILURE=1`, `USAGE=2`.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/models/managed/pack_ownerships/test_pack_ownership.py` fails only on the missing `hscaffold.models.managed.pack_ownerships` modules the interface pins, and the test-writer reports it. With K07 in place, `uv run pytest tests/models/managed/pack_ownerships -n 2` passes.",
    "interface": "Module `hscaffold.models.managed.pack_ownerships.pack_ownership` (new file `src/hscaffold/models/managed/pack_ownerships/pack_ownership.py`):\n\nclass PackOwnership(pydantic.BaseModel): the folders one language pack owns in a generation.\n    model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True)\n    ROOT: ClassVar[str] = \".\"\n    PATH_SEPARATOR: ClassVar[str] = \"/\"\n    DRIVE_PATTERN: ClassVar[str] = r\"^[A-Za-z]:\"\n    pack: str: required, with `Field(description=...)`. `validate_pack(mode=\"before\")` strips it and raises `SEPackOwnershipInvalidPack` when it is no string or is empty once stripped.\n    folders: List[str]: defaults to `[\".\"]`, with `Field(description=...)`. `validate_folders(mode=\"before\")` does this:\n        - `None` becomes `[\".\"]`.\n        - Otherwise the value must be a non-empty list of strings. Each one is stripped and loses one trailing `/`.\n        - Each folder is either `.` (the whole root) or a relative path with `/` separators: no backslash, no leading `/`, no drive letter, and no empty, `.` or `..` segment.\n        - `.` is allowed only alone, and no two folders may be equal once case-folded (`str.casefold`).\n        - Any breach raises `SEPackOwnershipInvalidFolders`. The validator returns the cleaned list in its given order.\n    def owns(self, path: str) -> bool: `True` when `folders == [\".\"]`, or when `path.casefold()` equals a folder's casefold or starts with `folder.casefold() + \"/\"`. Otherwise `False`.\n    def overlaps(self, other: PackOwnership) -> Optional[str]: returns the first folder of `self`, in its order, that overlaps one of `other`'s folders. A folder overlaps another when it is `.`, or equal to, inside or above it, compared case-folded. `.` in `other` overlaps every folder. Returns `None` when they share nothing.\n\nModule `hscaffold.models.managed.pack_ownerships.exceptions` (`__init__.py` re-exports, in a sorted `__all__`): `SEInvalidPackOwnershipException`, `SEPackOwnershipInvalidFolders`, `SEPackOwnershipInvalidPack`. They are defined in `hscaffold.models.managed.pack_ownerships.exceptions.pack_ownership_exceptions`:\n    class SEInvalidPackOwnershipException(hscaffold.exceptions.SEInvalidModelException): exit code `ExitCode.USAGE` (2), inherited.\n    class SEPackOwnershipInvalidFolders(SEInvalidPackOwnershipException)\n    class SEPackOwnershipInvalidPack(SEInvalidPackOwnershipException)\nEach is built as `Cls(cause: str, action: str)` and has `.cause`, `.action`, `.message` and `.exit_code` (from `SEException`).\n`ExitCode` is in `hscaffold.exceptions.enums`: `SUCCESS=0`, `FAILURE=1`, `USAGE=2`.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the pack clash errors of the generation family",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/managed/exceptions/test_generation_errors.py"
    ],
    "brief": "Extend `tests/managed/exceptions/test_generation_errors.py`, the one `TestGenerationErrors` class, with three new errors of the `SEGenerationError` family.\n\nSpecifications:\n- REQ-T02-04 criterion 2 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md): a file claimed by two packs is refused before writing, and the command exits 2.\n- I-T02-01, Errors (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): a pack error exits 1, and an error caused by the configuration exits 2.\n- NFR-PLAT-03 (docs/specs/05-non-functional/platforms.md): two paths that differ only by case are a clash.\n\nKeep the existing tests. The parametrised `test_each_error_exits_with_failure` stays on `SEGenerationError`, `SEGenerationFileUnwritable` and `SEGenerationPackOutsideFolders`. Add these tests:\n- `SEGenerationPackClash` and `SEGenerationPackFolderClash` exit with `ExitCode.USAGE` (2).\n- The three new errors subclass `SEGenerationError`.\n- Their message is the cause and the action on two lines.\n- Each name is in `hscaffold.managed.exceptions.__all__`, and `__all__` is sorted.\n\nFollow AGENT.md (Tests): sentence names, parametrize, no `__init__.py`, no import comments in tests. The new names do not exist yet, so their import is the only expected collection error.\n\nInterface (the tests and the code meet on it): Module `hscaffold.managed.exceptions.generation_errors`: an existing file, extended. The folder `src/hscaffold/managed/exceptions/` already holds 5 of 5 Python files, so no file is added. The classes, base first then sorted by name:\n    class SEGenerationError(hscaffold.exceptions.SEError): existing, `EXIT_CODE` `ExitCode.FAILURE`.\n    class SEGenerationFileUnwritable(SEGenerationError): existing, `ExitCode.FAILURE`.\n    class SEGenerationPackClash(SEGenerationError): `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE`. Raised when two packs or tools claim one file, or two paths that differ only by case.\n    class SEGenerationPackFolderClash(SEGenerationError): `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE`. Raised when two packs own one folder, or one folder inside the other, or when one pack is listed twice.\n    class SEGenerationPackOutsideFolders(SEGenerationError): keeps the inherited `ExitCode.FAILURE`. Raised when a pack's file lies outside the folders it owns.\nThe package `hscaffold.managed.exceptions` re-exports `SEGenerationPackClash`, `SEGenerationPackFolderClash` and `SEGenerationPackOutsideFolders` in its sorted `__all__`, beside the existing names.\nEach error is built as `Cls(cause: str, action: str)` and has `.cause`, `.action`, `.message` (`f\"{cause}\\n{action}\"`) and `.exit_code`.\n`ExitCode` is in `hscaffold.exceptions.enums`: `SUCCESS=0`, `FAILURE=1`, `USAGE=2`.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/managed/exceptions/test_generation_errors.py` fails only on the import of the three new names the interface pins, and the test-writer reports it. With K08 in place, `uv run pytest tests/managed/exceptions/test_generation_errors.py -n 2` passes.",
    "interface": "Module `hscaffold.managed.exceptions.generation_errors`: an existing file, extended. The folder `src/hscaffold/managed/exceptions/` already holds 5 of 5 Python files, so no file is added. The classes, base first then sorted by name:\n    class SEGenerationError(hscaffold.exceptions.SEError): existing, `EXIT_CODE` `ExitCode.FAILURE`.\n    class SEGenerationFileUnwritable(SEGenerationError): existing, `ExitCode.FAILURE`.\n    class SEGenerationPackClash(SEGenerationError): `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE`. Raised when two packs or tools claim one file, or two paths that differ only by case.\n    class SEGenerationPackFolderClash(SEGenerationError): `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE`. Raised when two packs own one folder, or one folder inside the other, or when one pack is listed twice.\n    class SEGenerationPackOutsideFolders(SEGenerationError): keeps the inherited `ExitCode.FAILURE`. Raised when a pack's file lies outside the folders it owns.\nThe package `hscaffold.managed.exceptions` re-exports `SEGenerationPackClash`, `SEGenerationPackFolderClash` and `SEGenerationPackOutsideFolders` in its sorted `__all__`, beside the existing names.\nEach error is built as `Cls(cause: str, action: str)` and has `.cause`, `.action`, `.message` (`f\"{cause}\\n{action}\"`) and `.exit_code`.\n`ExitCode` is in `hscaffold.exceptions.enums`: `SUCCESS=0`, `FAILURE=1`, `USAGE=2`.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Unit tests of PackClaim",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/managed/pack_claims/test_pack_claim.py"
    ],
    "brief": "Write the unit tests of `PackClaim`, the check of the files several packs claim before a generation writes any of them.\n\nSpecifications:\n- REQ-T02-04 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md): each pack owns its own folders, and a file claimed by two packs is refused before writing, with both packs and the file named, exit 2.\n- I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): for `skeleton`, a target outside the pack's folders and a path another pack claims are errors, both named.\n- E-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md): one manifest, each file once with its `tool`.\n- NFR-PLAT-03 (docs/specs/05-non-functional/platforms.md): paths that differ only by case are a clash.\n\nWrite one `TestPackClaim` class in `tests/managed/pack_claims/test_pack_claim.py`. Use real files in `tmp_path` and no mocks. Build `ManagedFile` objects with `kind=ManagedFileKind.SKELETON` and `tool` set to the pack id, for example `alpha` and `beta`. Cover these cases:\n- `check` returns the pairs unchanged, sorted by path, when two packs own `backend` and `frontend` and each file is in its own folder.\n- Two owners with overlapping folders (`backend` and `backend/api`, `.` and `frontend`) raise `SEGenerationPackFolderClash`, and both pack ids are in the error's cause. So does one pack listed twice.\n- Two packs that claim `backend/README.md`, or `README.md` and `readme.md`, raise `SEGenerationPackClash`. The cause names both packs and the path, and `exit_code == 2`. This clash is reported even when the file is outside one pack's folders, because the clash check runs first.\n- A pack file outside its folders raises `SEGenerationPackOutsideFolders`, naming the pack and the file, with exit code 1.\n- A file whose tool is no owner (`claude-code`) is not folder-checked, but is still clash-checked.\n- No owners at all is allowed.\n- `generate` writes nothing under `tmp_path` when the check fails: no file and no manifest.\n- `generate` returns the `Manifest` of `Generation.generate` when the check passes.\n- A single owner with the default folders (`[\".\"]`) gives the same manifest and the same bytes on disk as `Generation.generate` called directly on the same batch (single-pack behaviour unchanged).\n\nFollow AGENT.md (Tests). The code does not exist yet, so the import of the pinned modules is the only expected collection error.\n\nInterface (the tests and the code meet on it): New module `hscaffold.managed.pack_claims.pack_claim` (file `src/hscaffold/managed/pack_claims/pack_claim.py`, with an empty `src/hscaffold/managed/pack_claims/__init__.py`):\n\nclass PackClaim: checks the files several packs claim before a generation writes any of them.\n    def __init__(self, logger: Optional[Logger] = None) -> None: `self.logger = logger if logger else getLogger(__name__)`\n    def check(self, owners: Sequence[PackOwnership], files: Sequence[Tuple[ManagedFile, bytes]]) -> List[Tuple[ManagedFile, bytes]]\n        Runs these checks in this order. The first breach raises, and nothing is written:\n        1. Two owners with the same `pack`, or two owners whose folders overlap (`PackOwnership.overlaps` is not `None`), raise `SEGenerationPackFolderClash`. Its cause names both packs and the folder.\n        2. Two files whose `ManagedFile.path` is equal once case-folded (`str.casefold`) raise `SEGenerationPackClash`. Its cause names both claimants (`ManagedFile.tool`, in batch order, possibly the same tool twice) and the path or paths.\n        3. A file whose `ManagedFile.tool` equals an owner's `pack`, and that this owner does not own (`owner.owns(file.path)` is `False`), raises `SEGenerationPackOutsideFolders`. Its cause names the pack and the file.\n        A file whose tool is no owner's pack, such as an AI tool adapter's file, is checked only by rule 2. An empty `owners` is allowed. Returns the same `(file, content)` pairs, unchanged, sorted by `ManagedFile.path`.\n    def generate(self, generation: Generation, owners: Sequence[PackOwnership], files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest\n        Calls `self.check(owners, files)`, then returns `generation.generate(<the checked pairs>)`. It raises what `check` raises before anything is written, and lets `SEGenerationFileUnwritable` of `Generation` through.\n\nNew model `hscaffold.models.managed.pack_ownerships.pack_ownership.PackOwnership(pydantic.BaseModel)`, frozen, `extra=\"forbid\"`:\n    pack: str, required, a non-empty string.\n    folders: List[str], default `[\".\"]` (the whole root). Each folder is `.` alone or a relative `/` path inside the root, with one trailing `/` removed, and the folders are distinct once case-folded.\n    def owns(self, path: str) -> bool: `True` for `[\".\"]`, or when the path, case-folded, equals a folder or is below it (`folder + \"/\"` prefix).\n    def overlaps(self, other: PackOwnership) -> Optional[str]: the first folder of `self` that is `.`, or equal to, inside or above one of `other`'s folders (case-folded, `.` in `other` overlaps all), else `None`.\n    Its exceptions are in `hscaffold.models.managed.pack_ownerships.exceptions`: `SEInvalidPackOwnershipException(SEInvalidModelException)`, `SEPackOwnershipInvalidFolders` and `SEPackOwnershipInvalidPack`.\n\nNew errors in `hscaffold.managed.exceptions` (defined in `generation_errors.py`, subclasses of the existing `SEGenerationError(SEError)`):\n    SEGenerationPackClash: `EXIT_CODE = ExitCode.USAGE` (2)\n    SEGenerationPackFolderClash: `EXIT_CODE = ExitCode.USAGE` (2)\n    SEGenerationPackOutsideFolders: `ExitCode.FAILURE` (1), inherited\n    Each is built as `Cls(cause: str, action: str)` and has `.cause`, `.action`, `.message` and `.exit_code`.\n\nExisting interfaces used, unchanged:\n- `hscaffold.managed.generations.generation.Generation(scope_root: Path, scope: AiToolScope, engine_version: str, logger: Optional[Logger] = None)` with `.generate(files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`. It raises `SEGenerationFileUnwritable`.\n- `hscaffold.models.managed.managed_files.managed_file.ManagedFile(path: str, tool: str, kind: ManagedFileKind, template: str, override: Optional[str] = None)`.\n- `hscaffold.models.managed.enums.ManagedFileKind`, with `SKELETON = \"skeleton\"`.\n- `hscaffold.models.managed.manifests.manifest.Manifest`: `files: List[ManifestEntry]` (each with `path`, `tool`, `kind`, `template`, `hash`, `override`), `entry(path) -> Optional[ManifestEntry]` and `is_managed(path) -> bool`.\n- `hscaffold.managed.manifests.manifest_file.ManifestFile()`: `.read(scope_root: Path) -> Optional[Manifest]` and `.location(scope_root: Path) -> Path`.\n- `hscaffold.models.config.ai_tools.enums.AiToolScope.PROJECT`.\n- `hscaffold.exceptions.enums.ExitCode` (`FAILURE=1`, `USAGE=2`).",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/managed/pack_claims/test_pack_claim.py` fails only on the imports of the pinned modules not written yet (`hscaffold.managed.pack_claims.pack_claim`, `hscaffold.models.managed.pack_ownerships...` and the three new errors), and the test-writer reports it. With K09 in place, `uv run pytest tests/managed/pack_claims -n 2` passes.",
    "interface": "New module `hscaffold.managed.pack_claims.pack_claim` (file `src/hscaffold/managed/pack_claims/pack_claim.py`, with an empty `src/hscaffold/managed/pack_claims/__init__.py`):\n\nclass PackClaim: checks the files several packs claim before a generation writes any of them.\n    def __init__(self, logger: Optional[Logger] = None) -> None: `self.logger = logger if logger else getLogger(__name__)`\n    def check(self, owners: Sequence[PackOwnership], files: Sequence[Tuple[ManagedFile, bytes]]) -> List[Tuple[ManagedFile, bytes]]\n        Runs these checks in this order. The first breach raises, and nothing is written:\n        1. Two owners with the same `pack`, or two owners whose folders overlap (`PackOwnership.overlaps` is not `None`), raise `SEGenerationPackFolderClash`. Its cause names both packs and the folder.\n        2. Two files whose `ManagedFile.path` is equal once case-folded (`str.casefold`) raise `SEGenerationPackClash`. Its cause names both claimants (`ManagedFile.tool`, in batch order, possibly the same tool twice) and the path or paths.\n        3. A file whose `ManagedFile.tool` equals an owner's `pack`, and that this owner does not own (`owner.owns(file.path)` is `False`), raises `SEGenerationPackOutsideFolders`. Its cause names the pack and the file.\n        A file whose tool is no owner's pack, such as an AI tool adapter's file, is checked only by rule 2. An empty `owners` is allowed. Returns the same `(file, content)` pairs, unchanged, sorted by `ManagedFile.path`.\n    def generate(self, generation: Generation, owners: Sequence[PackOwnership], files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest\n        Calls `self.check(owners, files)`, then returns `generation.generate(<the checked pairs>)`. It raises what `check` raises before anything is written, and lets `SEGenerationFileUnwritable` of `Generation` through.\n\nNew model `hscaffold.models.managed.pack_ownerships.pack_ownership.PackOwnership(pydantic.BaseModel)`, frozen, `extra=\"forbid\"`:\n    pack: str, required, a non-empty string.\n    folders: List[str], default `[\".\"]` (the whole root). Each folder is `.` alone or a relative `/` path inside the root, with one trailing `/` removed, and the folders are distinct once case-folded.\n    def owns(self, path: str) -> bool: `True` for `[\".\"]`, or when the path, case-folded, equals a folder or is below it (`folder + \"/\"` prefix).\n    def overlaps(self, other: PackOwnership) -> Optional[str]: the first folder of `self` that is `.`, or equal to, inside or above one of `other`'s folders (case-folded, `.` in `other` overlaps all), else `None`.\n    Its exceptions are in `hscaffold.models.managed.pack_ownerships.exceptions`: `SEInvalidPackOwnershipException(SEInvalidModelException)`, `SEPackOwnershipInvalidFolders` and `SEPackOwnershipInvalidPack`.\n\nNew errors in `hscaffold.managed.exceptions` (defined in `generation_errors.py`, subclasses of the existing `SEGenerationError(SEError)`):\n    SEGenerationPackClash: `EXIT_CODE = ExitCode.USAGE` (2)\n    SEGenerationPackFolderClash: `EXIT_CODE = ExitCode.USAGE` (2)\n    SEGenerationPackOutsideFolders: `ExitCode.FAILURE` (1), inherited\n    Each is built as `Cls(cause: str, action: str)` and has `.cause`, `.action`, `.message` and `.exit_code`.\n\nExisting interfaces used, unchanged:\n- `hscaffold.managed.generations.generation.Generation(scope_root: Path, scope: AiToolScope, engine_version: str, logger: Optional[Logger] = None)` with `.generate(files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`. It raises `SEGenerationFileUnwritable`.\n- `hscaffold.models.managed.managed_files.managed_file.ManagedFile(path: str, tool: str, kind: ManagedFileKind, template: str, override: Optional[str] = None)`.\n- `hscaffold.models.managed.enums.ManagedFileKind`, with `SKELETON = \"skeleton\"`.\n- `hscaffold.models.managed.manifests.manifest.Manifest`: `files: List[ManifestEntry]` (each with `path`, `tool`, `kind`, `template`, `hash`, `override`), `entry(path) -> Optional[ManifestEntry]` and `is_managed(path) -> bool`.\n- `hscaffold.managed.manifests.manifest_file.ManifestFile()`: `.read(scope_root: Path) -> Optional[Manifest]` and `.location(scope_root: Path) -> Path`.\n- `hscaffold.models.config.ai_tools.enums.AiToolScope.PROJECT`.\n- `hscaffold.exceptions.enums.ExitCode` (`FAILURE=1`, `USAGE=2`).",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of a clash between packs, the shared manifest and single-pack projects",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packs/several_packs/test_pack_clash.py"
    ],
    "brief": "Write the behaviour tests of acceptance criteria 2, 3 and 4 of T2.04 in `tests/packs/several_packs/test_pack_clash.py`, one `TestPackClash` class. Here `tests/packs/` is the place REQ-T02-04 gives its tests.\n\nSpecifications:\n- REQ-T02-04 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md), criteria 2, 3 and 6, and its Tests section: a fixture pack that claims a file of another fails with both names.\n- I-T02-01, `skeleton` (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md).\n- E-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md): one manifest, `files[].tool` is the pack that generated the file, and each path is listed once.\n- D3 (docs/specs/06-decisions/product/d3-language-packs.md): single packs.\n- NFR-PLAT-01 and NFR-PLAT-03 (docs/specs/05-non-functional/platforms.md).\n\nThe fixture packs are plain batches of `(ManagedFile, bytes)` with `tool` set to two fixture pack ids, for example `fixture-backend` owning `backend` and `fixture-frontend` owning `frontend`. They are generated with `PackClaim().generate(Generation(tmp_path, AiToolScope.PROJECT, \"0.0.0\"), owners, batch)`. The tests:\n- Criterion 2: a fixture pack that also claims a file of the other (the same path, or a path that differs only by case) raises `SEGenerationPackClash` before anything is written. The cause names both pack ids and the file, and `exit_code == 2`. Afterwards no file and no `.hscaffold/manifest.json` exist under `tmp_path`.\n- Criterion 3: after a valid generation of both fixture packs, `ManifestFile().read(tmp_path)` lists every generated path exactly once. Each entry's `tool` is the pack that owns it, the entries are sorted by path, and every path of one pack starts with that pack's folder.\n- Criterion 4: a project with one pack (one `PackOwnership` with the default folders `[\".\"]`, its files at the root) gives the same manifest bytes and the same file bytes through `PackClaim.generate` as through `Generation.generate` alone. A second run changes nothing.\n\nUse sentence names and parametrize. Write no `__init__.py`. The new modules do not exist yet, so their import is the only expected collection error.\n\nInterface (the tests and the code meet on it): New module `hscaffold.managed.pack_claims.pack_claim` (file `src/hscaffold/managed/pack_claims/pack_claim.py`, with an empty `src/hscaffold/managed/pack_claims/__init__.py`):\n\nclass PackClaim: checks the files several packs claim before a generation writes any of them.\n    def __init__(self, logger: Optional[Logger] = None) -> None: `self.logger = logger if logger else getLogger(__name__)`\n    def check(self, owners: Sequence[PackOwnership], files: Sequence[Tuple[ManagedFile, bytes]]) -> List[Tuple[ManagedFile, bytes]]\n        Runs these checks in this order. The first breach raises, and nothing is written:\n        1. Two owners with the same `pack`, or two owners whose folders overlap (`PackOwnership.overlaps` is not `None`), raise `SEGenerationPackFolderClash`. Its cause names both packs and the folder.\n        2. Two files whose `ManagedFile.path` is equal once case-folded (`str.casefold`) raise `SEGenerationPackClash`. Its cause names both claimants (`ManagedFile.tool`, in batch order, possibly the same tool twice) and the path or paths.\n        3. A file whose `ManagedFile.tool` equals an owner's `pack`, and that this owner does not own (`owner.owns(file.path)` is `False`), raises `SEGenerationPackOutsideFolders`. Its cause names the pack and the file.\n        A file whose tool is no owner's pack, such as an AI tool adapter's file, is checked only by rule 2. An empty `owners` is allowed. Returns the same `(file, content)` pairs, unchanged, sorted by `ManagedFile.path`.\n    def generate(self, generation: Generation, owners: Sequence[PackOwnership], files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest\n        Calls `self.check(owners, files)`, then returns `generation.generate(<the checked pairs>)`. It raises what `check` raises before anything is written, and lets `SEGenerationFileUnwritable` of `Generation` through.\n\nNew model `hscaffold.models.managed.pack_ownerships.pack_ownership.PackOwnership(pydantic.BaseModel)`, frozen, `extra=\"forbid\"`:\n    pack: str, required, a non-empty string.\n    folders: List[str], default `[\".\"]` (the whole root). Each folder is `.` alone or a relative `/` path inside the root, with one trailing `/` removed, and the folders are distinct once case-folded.\n    def owns(self, path: str) -> bool: `True` for `[\".\"]`, or when the path, case-folded, equals a folder or is below it (`folder + \"/\"` prefix).\n    def overlaps(self, other: PackOwnership) -> Optional[str]: the first folder of `self` that is `.`, or equal to, inside or above one of `other`'s folders (case-folded, `.` in `other` overlaps all), else `None`.\n    Its exceptions are in `hscaffold.models.managed.pack_ownerships.exceptions`: `SEInvalidPackOwnershipException(SEInvalidModelException)`, `SEPackOwnershipInvalidFolders` and `SEPackOwnershipInvalidPack`.\n\nNew errors in `hscaffold.managed.exceptions` (defined in `generation_errors.py`, subclasses of the existing `SEGenerationError(SEError)`):\n    SEGenerationPackClash: `EXIT_CODE = ExitCode.USAGE` (2)\n    SEGenerationPackFolderClash: `EXIT_CODE = ExitCode.USAGE` (2)\n    SEGenerationPackOutsideFolders: `ExitCode.FAILURE` (1), inherited\n    Each is built as `Cls(cause: str, action: str)` and has `.cause`, `.action`, `.message` and `.exit_code`.\n\nExisting interfaces used, unchanged:\n- `hscaffold.managed.generations.generation.Generation(scope_root: Path, scope: AiToolScope, engine_version: str, logger: Optional[Logger] = None)` with `.generate(files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`. It raises `SEGenerationFileUnwritable`.\n- `hscaffold.models.managed.managed_files.managed_file.ManagedFile(path: str, tool: str, kind: ManagedFileKind, template: str, override: Optional[str] = None)`.\n- `hscaffold.models.managed.enums.ManagedFileKind`, with `SKELETON = \"skeleton\"`.\n- `hscaffold.models.managed.manifests.manifest.Manifest`: `files: List[ManifestEntry]` (each with `path`, `tool`, `kind`, `template`, `hash`, `override`), `entry(path) -> Optional[ManifestEntry]` and `is_managed(path) -> bool`.\n- `hscaffold.managed.manifests.manifest_file.ManifestFile()`: `.read(scope_root: Path) -> Optional[Manifest]` and `.location(scope_root: Path) -> Path`.\n- `hscaffold.models.config.ai_tools.enums.AiToolScope.PROJECT`.\n- `hscaffold.exceptions.enums.ExitCode` (`FAILURE=1`, `USAGE=2`).",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/packs/several_packs/test_pack_clash.py` fails only on the imports of the pinned modules not written yet, and the test-writer reports it. With K09 in place, `uv run pytest tests/packs/several_packs/test_pack_clash.py -n 2` passes.",
    "interface": "New module `hscaffold.managed.pack_claims.pack_claim` (file `src/hscaffold/managed/pack_claims/pack_claim.py`, with an empty `src/hscaffold/managed/pack_claims/__init__.py`):\n\nclass PackClaim: checks the files several packs claim before a generation writes any of them.\n    def __init__(self, logger: Optional[Logger] = None) -> None: `self.logger = logger if logger else getLogger(__name__)`\n    def check(self, owners: Sequence[PackOwnership], files: Sequence[Tuple[ManagedFile, bytes]]) -> List[Tuple[ManagedFile, bytes]]\n        Runs these checks in this order. The first breach raises, and nothing is written:\n        1. Two owners with the same `pack`, or two owners whose folders overlap (`PackOwnership.overlaps` is not `None`), raise `SEGenerationPackFolderClash`. Its cause names both packs and the folder.\n        2. Two files whose `ManagedFile.path` is equal once case-folded (`str.casefold`) raise `SEGenerationPackClash`. Its cause names both claimants (`ManagedFile.tool`, in batch order, possibly the same tool twice) and the path or paths.\n        3. A file whose `ManagedFile.tool` equals an owner's `pack`, and that this owner does not own (`owner.owns(file.path)` is `False`), raises `SEGenerationPackOutsideFolders`. Its cause names the pack and the file.\n        A file whose tool is no owner's pack, such as an AI tool adapter's file, is checked only by rule 2. An empty `owners` is allowed. Returns the same `(file, content)` pairs, unchanged, sorted by `ManagedFile.path`.\n    def generate(self, generation: Generation, owners: Sequence[PackOwnership], files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest\n        Calls `self.check(owners, files)`, then returns `generation.generate(<the checked pairs>)`. It raises what `check` raises before anything is written, and lets `SEGenerationFileUnwritable` of `Generation` through.\n\nNew model `hscaffold.models.managed.pack_ownerships.pack_ownership.PackOwnership(pydantic.BaseModel)`, frozen, `extra=\"forbid\"`:\n    pack: str, required, a non-empty string.\n    folders: List[str], default `[\".\"]` (the whole root). Each folder is `.` alone or a relative `/` path inside the root, with one trailing `/` removed, and the folders are distinct once case-folded.\n    def owns(self, path: str) -> bool: `True` for `[\".\"]`, or when the path, case-folded, equals a folder or is below it (`folder + \"/\"` prefix).\n    def overlaps(self, other: PackOwnership) -> Optional[str]: the first folder of `self` that is `.`, or equal to, inside or above one of `other`'s folders (case-folded, `.` in `other` overlaps all), else `None`.\n    Its exceptions are in `hscaffold.models.managed.pack_ownerships.exceptions`: `SEInvalidPackOwnershipException(SEInvalidModelException)`, `SEPackOwnershipInvalidFolders` and `SEPackOwnershipInvalidPack`.\n\nNew errors in `hscaffold.managed.exceptions` (defined in `generation_errors.py`, subclasses of the existing `SEGenerationError(SEError)`):\n    SEGenerationPackClash: `EXIT_CODE = ExitCode.USAGE` (2)\n    SEGenerationPackFolderClash: `EXIT_CODE = ExitCode.USAGE` (2)\n    SEGenerationPackOutsideFolders: `ExitCode.FAILURE` (1), inherited\n    Each is built as `Cls(cause: str, action: str)` and has `.cause`, `.action`, `.message` and `.exit_code`.\n\nExisting interfaces used, unchanged:\n- `hscaffold.managed.generations.generation.Generation(scope_root: Path, scope: AiToolScope, engine_version: str, logger: Optional[Logger] = None)` with `.generate(files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`. It raises `SEGenerationFileUnwritable`.\n- `hscaffold.models.managed.managed_files.managed_file.ManagedFile(path: str, tool: str, kind: ManagedFileKind, template: str, override: Optional[str] = None)`.\n- `hscaffold.models.managed.enums.ManagedFileKind`, with `SKELETON = \"skeleton\"`.\n- `hscaffold.models.managed.manifests.manifest.Manifest`: `files: List[ManifestEntry]` (each with `path`, `tool`, `kind`, `template`, `hash`, `override`), `entry(path) -> Optional[ManifestEntry]` and `is_managed(path) -> bool`.\n- `hscaffold.managed.manifests.manifest_file.ManifestFile()`: `.read(scope_root: Path) -> Optional[Manifest]` and `.location(scope_root: Path) -> Path`.\n- `hscaffold.models.config.ai_tools.enums.AiToolScope.PROJECT`.\n- `hscaffold.exceptions.enums.ExitCode` (`FAILURE=1`, `USAGE=2`).",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Test of a mixed Python and TypeScript project with the real packs",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packs/several_packs/test_mixed_project.py"
    ],
    "brief": "Write the test of acceptance criterion 1 of T2.04 in `tests/packs/several_packs/test_mixed_project.py`, one `TestMixedProject` class. The test generates a project in a temporary folder with the real Python and TypeScript packs. Both skeletons are generated, each in its own folders, and each passes its own commands.\n\nSpecifications:\n- REQ-T02-04 criterion 1 and its Tests section (docs/specs/03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md). The folders `backend/` for `python` and `frontend/` for `typescript` are Proposed there, and are taken as the test's input.\n- I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): `skeleton(config, folders)` returns `SkeletonFile`s (target path, template, kind). `commands(toolchain)` returns the five `ToolchainCommand`s (install, format, lint, typecheck, test), each a command line and a working folder. The engine, not the pack, runs them.\n- E-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md).\n- NFR-PLAT-01 (docs/specs/05-non-functional/platforms.md).\n\nThe pack interface, the Python pack and the TypeScript pack come from T2.01, T2.02 and T2.03 (`src/hscaffold/packs/`). They are merged before this ticket starts (start rule, TKT-16). Use them as they are on the branch: read their code first, reach them the way T2.01's own tests do (the registry kind `language-pack` or their modules), and render each `SkeletonFile` to bytes through the template code of `src/hscaffold/managed/` the packs' own tests use. Then:\n1. Build a `ManagedFile` per skeleton file, with `tool` = the pack id and `kind = ManagedFileKind.SKELETON`.\n2. Generate the whole batch with `PackClaim().generate(Generation(tmp_path, AiToolScope.PROJECT, \"0.0.0\"), [PackOwnership(pack=\"python\", folders=[\"backend\"]), PackOwnership(pack=\"typescript\", folders=[\"frontend\"])], batch)`.\n3. Assert that every Python file lies under `backend/`, every TypeScript file under `frontend/`, and that the manifest lists each path once with its pack.\n4. Run each pack's five commands with `subprocess` in their working folder below `tmp_path`, and assert exit code 0.\n\nWhen a command's executable (`uv`, `pnpm`...) is not on `PATH` (`shutil.which`), skip that pack's command run with a reason, because a missing tool is no failure of the engine. Raise the timeout with `@pytest.mark.timeout` where an install needs more than the 300 s default.\n\nIf the pack interface or a pack is missing on the branch, stop and report it in `blocked_by` (TKT-19). Do not write a stand-in pack. Follow AGENT.md (Tests). The new modules of this ticket do not exist yet, so their import is the only expected collection error.\n\nInterface (the tests and the code meet on it): New module `hscaffold.managed.pack_claims.pack_claim` (file `src/hscaffold/managed/pack_claims/pack_claim.py`, with an empty `src/hscaffold/managed/pack_claims/__init__.py`):\n\nclass PackClaim: checks the files several packs claim before a generation writes any of them.\n    def __init__(self, logger: Optional[Logger] = None) -> None: `self.logger = logger if logger else getLogger(__name__)`\n    def check(self, owners: Sequence[PackOwnership], files: Sequence[Tuple[ManagedFile, bytes]]) -> List[Tuple[ManagedFile, bytes]]\n        Runs these checks in this order. The first breach raises, and nothing is written:\n        1. Two owners with the same `pack`, or two owners whose folders overlap (`PackOwnership.overlaps` is not `None`), raise `SEGenerationPackFolderClash`. Its cause names both packs and the folder.\n        2. Two files whose `ManagedFile.path` is equal once case-folded (`str.casefold`) raise `SEGenerationPackClash`. Its cause names both claimants (`ManagedFile.tool`, in batch order, possibly the same tool twice) and the path or paths.\n        3. A file whose `ManagedFile.tool` equals an owner's `pack`, and that this owner does not own (`owner.owns(file.path)` is `False`), raises `SEGenerationPackOutsideFolders`. Its cause names the pack and the file.\n        A file whose tool is no owner's pack, such as an AI tool adapter's file, is checked only by rule 2. An empty `owners` is allowed. Returns the same `(file, content)` pairs, unchanged, sorted by `ManagedFile.path`.\n    def generate(self, generation: Generation, owners: Sequence[PackOwnership], files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest\n        Calls `self.check(owners, files)`, then returns `generation.generate(<the checked pairs>)`. It raises what `check` raises before anything is written, and lets `SEGenerationFileUnwritable` of `Generation` through.\n\nNew model `hscaffold.models.managed.pack_ownerships.pack_ownership.PackOwnership(pydantic.BaseModel)`, frozen, `extra=\"forbid\"`:\n    pack: str, required, a non-empty string.\n    folders: List[str], default `[\".\"]` (the whole root). Each folder is `.` alone or a relative `/` path inside the root, with one trailing `/` removed, and the folders are distinct once case-folded.\n    def owns(self, path: str) -> bool: `True` for `[\".\"]`, or when the path, case-folded, equals a folder or is below it (`folder + \"/\"` prefix).\n    def overlaps(self, other: PackOwnership) -> Optional[str]: the first folder of `self` that is `.`, or equal to, inside or above one of `other`'s folders (case-folded, `.` in `other` overlaps all), else `None`.\n    Its exceptions are in `hscaffold.models.managed.pack_ownerships.exceptions`: `SEInvalidPackOwnershipException(SEInvalidModelException)`, `SEPackOwnershipInvalidFolders` and `SEPackOwnershipInvalidPack`.\n\nNew errors in `hscaffold.managed.exceptions` (defined in `generation_errors.py`, subclasses of the existing `SEGenerationError(SEError)`):\n    SEGenerationPackClash: `EXIT_CODE = ExitCode.USAGE` (2)\n    SEGenerationPackFolderClash: `EXIT_CODE = ExitCode.USAGE` (2)\n    SEGenerationPackOutsideFolders: `ExitCode.FAILURE` (1), inherited\n    Each is built as `Cls(cause: str, action: str)` and has `.cause`, `.action`, `.message` and `.exit_code`.\n\nExisting interfaces used, unchanged:\n- `hscaffold.managed.generations.generation.Generation(scope_root: Path, scope: AiToolScope, engine_version: str, logger: Optional[Logger] = None)` with `.generate(files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`. It raises `SEGenerationFileUnwritable`.\n- `hscaffold.models.managed.managed_files.managed_file.ManagedFile(path: str, tool: str, kind: ManagedFileKind, template: str, override: Optional[str] = None)`.\n- `hscaffold.models.managed.enums.ManagedFileKind`, with `SKELETON = \"skeleton\"`.\n- `hscaffold.models.managed.manifests.manifest.Manifest`: `files: List[ManifestEntry]` (each with `path`, `tool`, `kind`, `template`, `hash`, `override`), `entry(path) -> Optional[ManifestEntry]` and `is_managed(path) -> bool`.\n- `hscaffold.managed.manifests.manifest_file.ManifestFile()`: `.read(scope_root: Path) -> Optional[Manifest]` and `.location(scope_root: Path) -> Path`.\n- `hscaffold.models.config.ai_tools.enums.AiToolScope.PROJECT`.\n- `hscaffold.exceptions.enums.ExitCode` (`FAILURE=1`, `USAGE=2`).",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/packs/several_packs/test_mixed_project.py` fails only on the imports of this ticket's pinned modules not written yet, and the test-writer reports it. With K09 in place, `uv run pytest tests/packs/several_packs/test_mixed_project.py -n 2` passes, skipping only the command runs whose tool is missing.",
    "interface": "New module `hscaffold.managed.pack_claims.pack_claim` (file `src/hscaffold/managed/pack_claims/pack_claim.py`, with an empty `src/hscaffold/managed/pack_claims/__init__.py`):\n\nclass PackClaim: checks the files several packs claim before a generation writes any of them.\n    def __init__(self, logger: Optional[Logger] = None) -> None: `self.logger = logger if logger else getLogger(__name__)`\n    def check(self, owners: Sequence[PackOwnership], files: Sequence[Tuple[ManagedFile, bytes]]) -> List[Tuple[ManagedFile, bytes]]\n        Runs these checks in this order. The first breach raises, and nothing is written:\n        1. Two owners with the same `pack`, or two owners whose folders overlap (`PackOwnership.overlaps` is not `None`), raise `SEGenerationPackFolderClash`. Its cause names both packs and the folder.\n        2. Two files whose `ManagedFile.path` is equal once case-folded (`str.casefold`) raise `SEGenerationPackClash`. Its cause names both claimants (`ManagedFile.tool`, in batch order, possibly the same tool twice) and the path or paths.\n        3. A file whose `ManagedFile.tool` equals an owner's `pack`, and that this owner does not own (`owner.owns(file.path)` is `False`), raises `SEGenerationPackOutsideFolders`. Its cause names the pack and the file.\n        A file whose tool is no owner's pack, such as an AI tool adapter's file, is checked only by rule 2. An empty `owners` is allowed. Returns the same `(file, content)` pairs, unchanged, sorted by `ManagedFile.path`.\n    def generate(self, generation: Generation, owners: Sequence[PackOwnership], files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest\n        Calls `self.check(owners, files)`, then returns `generation.generate(<the checked pairs>)`. It raises what `check` raises before anything is written, and lets `SEGenerationFileUnwritable` of `Generation` through.\n\nNew model `hscaffold.models.managed.pack_ownerships.pack_ownership.PackOwnership(pydantic.BaseModel)`, frozen, `extra=\"forbid\"`:\n    pack: str, required, a non-empty string.\n    folders: List[str], default `[\".\"]` (the whole root). Each folder is `.` alone or a relative `/` path inside the root, with one trailing `/` removed, and the folders are distinct once case-folded.\n    def owns(self, path: str) -> bool: `True` for `[\".\"]`, or when the path, case-folded, equals a folder or is below it (`folder + \"/\"` prefix).\n    def overlaps(self, other: PackOwnership) -> Optional[str]: the first folder of `self` that is `.`, or equal to, inside or above one of `other`'s folders (case-folded, `.` in `other` overlaps all), else `None`.\n    Its exceptions are in `hscaffold.models.managed.pack_ownerships.exceptions`: `SEInvalidPackOwnershipException(SEInvalidModelException)`, `SEPackOwnershipInvalidFolders` and `SEPackOwnershipInvalidPack`.\n\nNew errors in `hscaffold.managed.exceptions` (defined in `generation_errors.py`, subclasses of the existing `SEGenerationError(SEError)`):\n    SEGenerationPackClash: `EXIT_CODE = ExitCode.USAGE` (2)\n    SEGenerationPackFolderClash: `EXIT_CODE = ExitCode.USAGE` (2)\n    SEGenerationPackOutsideFolders: `ExitCode.FAILURE` (1), inherited\n    Each is built as `Cls(cause: str, action: str)` and has `.cause`, `.action`, `.message` and `.exit_code`.\n\nExisting interfaces used, unchanged:\n- `hscaffold.managed.generations.generation.Generation(scope_root: Path, scope: AiToolScope, engine_version: str, logger: Optional[Logger] = None)` with `.generate(files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`. It raises `SEGenerationFileUnwritable`.\n- `hscaffold.models.managed.managed_files.managed_file.ManagedFile(path: str, tool: str, kind: ManagedFileKind, template: str, override: Optional[str] = None)`.\n- `hscaffold.models.managed.enums.ManagedFileKind`, with `SKELETON = \"skeleton\"`.\n- `hscaffold.models.managed.manifests.manifest.Manifest`: `files: List[ManifestEntry]` (each with `path`, `tool`, `kind`, `template`, `hash`, `override`), `entry(path) -> Optional[ManifestEntry]` and `is_managed(path) -> bool`.\n- `hscaffold.managed.manifests.manifest_file.ManifestFile()`: `.read(scope_root: Path) -> Optional[Manifest]` and `.location(scope_root: Path) -> Path`.\n- `hscaffold.models.config.ai_tools.enums.AiToolScope.PROJECT`.\n- `hscaffold.exceptions.enums.ExitCode` (`FAILURE=1`, `USAGE=2`).",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Test that a pack imports no other pack",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/packs/several_packs/test_pack_imports.py"
    ],
    "brief": "Write the test of acceptance criterion 5 of T2.04 in `tests/packs/several_packs/test_pack_imports.py`, one `TestPackImports` class: a pack module imports no other pack.\n\nSpecifications:\n- I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): a pack never reads another pack's files.\n- REQ-T02-04 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md).\n- Repository layout (docs/specs/03-technical/repository-layout.md): \"a pack or an adapter imports the engine's interfaces, never another pack or adapter\".\n\nReuse the existing convention scanner. Do not write a new one.\n1. On the repository root (`Path` of the checkout), `PackAdapterImportScanner(root).breaches()` holds no breach whose file is under `src/hscaffold/packs/`.\n2. In a temporary tree, write two pack modules under `tmp_path / \"src\" / \"hscaffold\" / \"packs\"`: `alpha/alpha_pack.py`, importing `hscaffold.packs.beta.beta_pack`, and `beta/beta_pack.py`. The scanner then reports exactly one breach naming `packs/alpha` and `packs/beta`.\n3. An import of the interface module `hscaffold.packs` itself is no breach.\n\nWrite the tree's files with `encoding=\"utf-8\"`. Follow AGENT.md (Tests). This test uses only existing code, so it must collect and pass now.\n\nInterface (the tests and the code meet on it): Existing test code, used unchanged:\n- `tests.conventions.scanners.layout.pack_adapter_import.PackAdapterImportScanner(tests.conventions.base.rule.RuleScanner)`, built as `PackAdapterImportScanner(root: Path)`. Its `breaches(self) -> List[str]` returns sorted lines `\"<file>:<line> packs/<own> imports packs/<other>\"` for every import, in `<root>/<SOURCE_FOLDER>/packs/<name>/...`, of another pack (`hscaffold.packs.<other>...`). The interface modules `hscaffold.packs` and `hscaffold.adapters.<kind>` are allowed.\n- `tests.conventions.helpers.SOURCE_FOLDER`: the source folder below the root (`src/hscaffold`).\nThis task creates no module of `src/`.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/packs/several_packs/test_pack_imports.py` collects with no error, and `uv run pytest tests/packs/several_packs/test_pack_imports.py -n 2` passes.",
    "interface": "Existing test code, used unchanged:\n- `tests.conventions.scanners.layout.pack_adapter_import.PackAdapterImportScanner(tests.conventions.base.rule.RuleScanner)`, built as `PackAdapterImportScanner(root: Path)`. Its `breaches(self) -> List[str]` returns sorted lines `\"<file>:<line> packs/<own> imports packs/<other>\"` for every import, in `<root>/<SOURCE_FOLDER>/packs/<name>/...`, of another pack (`hscaffold.packs.<other>...`). The interface modules `hscaffold.packs` and `hscaffold.adapters.<kind>` are allowed.\n- `tests.conventions.helpers.SOURCE_FOLDER`: the source folder below the root (`src/hscaffold`).\nThis task creates no module of `src/`.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "PackOwnership model and its exceptions",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/models/managed/pack_ownerships/__init__.py",
      "src/hscaffold/models/managed/pack_ownerships/pack_ownership.py",
      "src/hscaffold/models/managed/pack_ownerships/exceptions/__init__.py",
      "src/hscaffold/models/managed/pack_ownerships/exceptions/pack_ownership_exceptions.py"
    ],
    "brief": "Create the Pydantic model `PackOwnership`, the folders one language pack owns in a generation, with its exceptions, in the `models` layer (D37: it imports only `hscaffold.models` and `hscaffold.exceptions`, and never logs).\n\nSpecifications:\n- REQ-T02-04 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md): each pack owns its own folders.\n- I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): `skeleton` takes the folders the pack owns.\n- NFR-PLAT-03 (docs/specs/05-non-functional/platforms.md): forward slashes, case-insensitive file systems.\n- D3 (docs/specs/06-decisions/product/d3-language-packs.md): single-pack projects unchanged, so the default is `[\".\"]`.\n\nFollow AGENT.md, the Pydantic models section:\n- `Field(description=...)` on each field, with one `validate_<field>` (`mode=\"before\"`, no `@classmethod`) that raises its own exception.\n- `None` becomes the default.\n- `extra=\"forbid\"`, `frozen=True` and `validate_default=True`.\n\nWrite the path rules the way `ManagedFile._inside_root` does in `src/hscaffold/models/managed/managed_files/managed_file.py`. The messages follow AGENT.md (Messages): `Invalid folders: {value!r}.` then `Must be ...`. Write Google docstrings with `Attributes:` listing every constant. The exceptions file has the base `SEInvalidPackOwnershipException` first, then the others sorted, re-exported by `exceptions/__init__.py` in a sorted `__all__`. `pack_ownerships/__init__.py` is empty.\n\nInterface (the tests and the code meet on it): Module `hscaffold.models.managed.pack_ownerships.pack_ownership` (new file `src/hscaffold/models/managed/pack_ownerships/pack_ownership.py`):\n\nclass PackOwnership(pydantic.BaseModel): the folders one language pack owns in a generation.\n    model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True)\n    ROOT: ClassVar[str] = \".\"\n    PATH_SEPARATOR: ClassVar[str] = \"/\"\n    DRIVE_PATTERN: ClassVar[str] = r\"^[A-Za-z]:\"\n    pack: str: required, with `Field(description=...)`. `validate_pack(mode=\"before\")` strips it and raises `SEPackOwnershipInvalidPack` when it is no string or is empty once stripped.\n    folders: List[str]: defaults to `[\".\"]`, with `Field(description=...)`. `validate_folders(mode=\"before\")` does this:\n        - `None` becomes `[\".\"]`.\n        - Otherwise the value must be a non-empty list of strings. Each one is stripped and loses one trailing `/`.\n        - Each folder is either `.` (the whole root) or a relative path with `/` separators: no backslash, no leading `/`, no drive letter, and no empty, `.` or `..` segment.\n        - `.` is allowed only alone, and no two folders may be equal once case-folded (`str.casefold`).\n        - Any breach raises `SEPackOwnershipInvalidFolders`. The validator returns the cleaned list in its given order.\n    def owns(self, path: str) -> bool: `True` when `folders == [\".\"]`, or when `path.casefold()` equals a folder's casefold or starts with `folder.casefold() + \"/\"`. Otherwise `False`.\n    def overlaps(self, other: PackOwnership) -> Optional[str]: returns the first folder of `self`, in its order, that overlaps one of `other`'s folders. A folder overlaps another when it is `.`, or equal to, inside or above it, compared case-folded. `.` in `other` overlaps every folder. Returns `None` when they share nothing.\n\nModule `hscaffold.models.managed.pack_ownerships.exceptions` (`__init__.py` re-exports, in a sorted `__all__`): `SEInvalidPackOwnershipException`, `SEPackOwnershipInvalidFolders`, `SEPackOwnershipInvalidPack`. They are defined in `hscaffold.models.managed.pack_ownerships.exceptions.pack_ownership_exceptions`:\n    class SEInvalidPackOwnershipException(hscaffold.exceptions.SEInvalidModelException): exit code `ExitCode.USAGE` (2), inherited.\n    class SEPackOwnershipInvalidFolders(SEInvalidPackOwnershipException)\n    class SEPackOwnershipInvalidPack(SEInvalidPackOwnershipException)\nEach is built as `Cls(cause: str, action: str)` and has `.cause`, `.action`, `.message` and `.exit_code` (from `SEException`).\n`ExitCode` is in `hscaffold.exceptions.enums`: `SUCCESS=0`, `FAILURE=1`, `USAGE=2`.",
    "done_when": "`uv run pytest tests/models/managed/pack_ownerships -n 2` passes. `uv run pytest tests/conventions -n 2` passes. `uv run ruff check src/hscaffold/models/managed/pack_ownerships` and `uv run mypy src` report nothing new.",
    "interface": "Module `hscaffold.models.managed.pack_ownerships.pack_ownership` (new file `src/hscaffold/models/managed/pack_ownerships/pack_ownership.py`):\n\nclass PackOwnership(pydantic.BaseModel): the folders one language pack owns in a generation.\n    model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True)\n    ROOT: ClassVar[str] = \".\"\n    PATH_SEPARATOR: ClassVar[str] = \"/\"\n    DRIVE_PATTERN: ClassVar[str] = r\"^[A-Za-z]:\"\n    pack: str: required, with `Field(description=...)`. `validate_pack(mode=\"before\")` strips it and raises `SEPackOwnershipInvalidPack` when it is no string or is empty once stripped.\n    folders: List[str]: defaults to `[\".\"]`, with `Field(description=...)`. `validate_folders(mode=\"before\")` does this:\n        - `None` becomes `[\".\"]`.\n        - Otherwise the value must be a non-empty list of strings. Each one is stripped and loses one trailing `/`.\n        - Each folder is either `.` (the whole root) or a relative path with `/` separators: no backslash, no leading `/`, no drive letter, and no empty, `.` or `..` segment.\n        - `.` is allowed only alone, and no two folders may be equal once case-folded (`str.casefold`).\n        - Any breach raises `SEPackOwnershipInvalidFolders`. The validator returns the cleaned list in its given order.\n    def owns(self, path: str) -> bool: `True` when `folders == [\".\"]`, or when `path.casefold()` equals a folder's casefold or starts with `folder.casefold() + \"/\"`. Otherwise `False`.\n    def overlaps(self, other: PackOwnership) -> Optional[str]: returns the first folder of `self`, in its order, that overlaps one of `other`'s folders. A folder overlaps another when it is `.`, or equal to, inside or above it, compared case-folded. `.` in `other` overlaps every folder. Returns `None` when they share nothing.\n\nModule `hscaffold.models.managed.pack_ownerships.exceptions` (`__init__.py` re-exports, in a sorted `__all__`): `SEInvalidPackOwnershipException`, `SEPackOwnershipInvalidFolders`, `SEPackOwnershipInvalidPack`. They are defined in `hscaffold.models.managed.pack_ownerships.exceptions.pack_ownership_exceptions`:\n    class SEInvalidPackOwnershipException(hscaffold.exceptions.SEInvalidModelException): exit code `ExitCode.USAGE` (2), inherited.\n    class SEPackOwnershipInvalidFolders(SEInvalidPackOwnershipException)\n    class SEPackOwnershipInvalidPack(SEInvalidPackOwnershipException)\nEach is built as `Cls(cause: str, action: str)` and has `.cause`, `.action`, `.message` and `.exit_code` (from `SEException`).\n`ExitCode` is in `hscaffold.exceptions.enums`: `SUCCESS=0`, `FAILURE=1`, `USAGE=2`.",
    "wave": 2
  },
  {
    "id": "K08",
    "title": "Pack clash errors of the generation family",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/managed/exceptions/generation_errors.py",
      "src/hscaffold/managed/exceptions/__init__.py"
    ],
    "brief": "Add three errors to the `SEGenerationError` family in the existing `src/hscaffold/managed/exceptions/generation_errors.py`, and re-export them from `src/hscaffold/managed/exceptions/__init__.py` in its sorted `__all__`. The folder already holds 5 of 5 Python files (AGENT.md, File shape), so add no file.\n\nSpecifications:\n- REQ-T02-04 criterion 2 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md): a clash between packs exits 2.\n- I-T02-01, Errors (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): exit 1 for a pack's fault, exit 2 when the cause is the configuration.\n- NFR-PLAT-03 (docs/specs/05-non-functional/platforms.md): a case-only clash.\n\nFollow AGENT.md (Exceptions):\n- The base comes first, then the others sorted by name.\n- Each docstring reads `Raised when ...`. `EXIT_CODE` is a `ClassVar[ExitCode]`, listed under `Attributes:`, as `src/hscaffold/registry/exceptions/registry_errors.py` does.\n\nInterface (the tests and the code meet on it): Module `hscaffold.managed.exceptions.generation_errors`: an existing file, extended. The folder `src/hscaffold/managed/exceptions/` already holds 5 of 5 Python files, so no file is added. The classes, base first then sorted by name:\n    class SEGenerationError(hscaffold.exceptions.SEError): existing, `EXIT_CODE` `ExitCode.FAILURE`.\n    class SEGenerationFileUnwritable(SEGenerationError): existing, `ExitCode.FAILURE`.\n    class SEGenerationPackClash(SEGenerationError): `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE`. Raised when two packs or tools claim one file, or two paths that differ only by case.\n    class SEGenerationPackFolderClash(SEGenerationError): `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE`. Raised when two packs own one folder, or one folder inside the other, or when one pack is listed twice.\n    class SEGenerationPackOutsideFolders(SEGenerationError): keeps the inherited `ExitCode.FAILURE`. Raised when a pack's file lies outside the folders it owns.\nThe package `hscaffold.managed.exceptions` re-exports `SEGenerationPackClash`, `SEGenerationPackFolderClash` and `SEGenerationPackOutsideFolders` in its sorted `__all__`, beside the existing names.\nEach error is built as `Cls(cause: str, action: str)` and has `.cause`, `.action`, `.message` (`f\"{cause}\\n{action}\"`) and `.exit_code`.\n`ExitCode` is in `hscaffold.exceptions.enums`: `SUCCESS=0`, `FAILURE=1`, `USAGE=2`.",
    "done_when": "`uv run pytest tests/managed/exceptions -n 2` passes. `uv run pytest tests/conventions -n 2` passes. `uv run ruff check src/hscaffold/managed/exceptions` reports nothing.",
    "interface": "Module `hscaffold.managed.exceptions.generation_errors`: an existing file, extended. The folder `src/hscaffold/managed/exceptions/` already holds 5 of 5 Python files, so no file is added. The classes, base first then sorted by name:\n    class SEGenerationError(hscaffold.exceptions.SEError): existing, `EXIT_CODE` `ExitCode.FAILURE`.\n    class SEGenerationFileUnwritable(SEGenerationError): existing, `ExitCode.FAILURE`.\n    class SEGenerationPackClash(SEGenerationError): `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE`. Raised when two packs or tools claim one file, or two paths that differ only by case.\n    class SEGenerationPackFolderClash(SEGenerationError): `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE`. Raised when two packs own one folder, or one folder inside the other, or when one pack is listed twice.\n    class SEGenerationPackOutsideFolders(SEGenerationError): keeps the inherited `ExitCode.FAILURE`. Raised when a pack's file lies outside the folders it owns.\nThe package `hscaffold.managed.exceptions` re-exports `SEGenerationPackClash`, `SEGenerationPackFolderClash` and `SEGenerationPackOutsideFolders` in its sorted `__all__`, beside the existing names.\nEach error is built as `Cls(cause: str, action: str)` and has `.cause`, `.action`, `.message` (`f\"{cause}\\n{action}\"`) and `.exit_code`.\n`ExitCode` is in `hscaffold.exceptions.enums`: `SUCCESS=0`, `FAILURE=1`, `USAGE=2`.",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "PackClaim: check the files of several packs, then generate",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K04",
      "K05",
      "K07",
      "K08"
    ],
    "files": [
      "src/hscaffold/managed/pack_claims/__init__.py",
      "src/hscaffold/managed/pack_claims/pack_claim.py"
    ],
    "brief": "Create `PackClaim` in `src/hscaffold/managed/pack_claims/pack_claim.py`, with an empty `__init__.py`. It is the check that runs before a generation of several language packs writes anything, and then the generation itself through the existing `Generation`.\n\nSpecifications:\n- REQ-T02-04 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md): several packs in `languages`, each owning its folders, one manifest, a file claimed by two packs refused before writing with both packs and the file named, exit 2, and single-pack projects unchanged.\n- I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): a target outside the pack's folders, or a path another pack claims, both named.\n- E-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md): `files[].tool` is the pack.\n- NFR-PLAT-03 (docs/specs/05-non-functional/platforms.md): case-only clashes.\n- D3 (docs/specs/06-decisions/product/d3-language-packs.md).\n- Repository layout (docs/specs/03-technical/repository-layout.md): `managed/` holds the manifest and the generation.\n\n**Do not change `Generation`**, so single-pack behaviour stays the same: `PackClaim.generate` checks the batch, then calls `generation.generate`. Follow AGENT.md:\n- One class in the file, with the two banners, a Google docstring on every method, and the logger stored as `self.logger = logger if logger else getLogger(__name__)`.\n- `DEBUG` for decisions, `INFO` for what was done, and `ERROR` with lazy arguments just before each raise. Messages carry one sentence per line, the first ending with `# noqa: E501`.\n- Imports in their three commented groups, and no file content in the logs, only paths and counts.\n\nInterface (the tests and the code meet on it): New module `hscaffold.managed.pack_claims.pack_claim` (file `src/hscaffold/managed/pack_claims/pack_claim.py`, with an empty `src/hscaffold/managed/pack_claims/__init__.py`):\n\nclass PackClaim: checks the files several packs claim before a generation writes any of them.\n    def __init__(self, logger: Optional[Logger] = None) -> None: `self.logger = logger if logger else getLogger(__name__)`\n    def check(self, owners: Sequence[PackOwnership], files: Sequence[Tuple[ManagedFile, bytes]]) -> List[Tuple[ManagedFile, bytes]]\n        Runs these checks in this order. The first breach raises, and nothing is written:\n        1. Two owners with the same `pack`, or two owners whose folders overlap (`PackOwnership.overlaps` is not `None`), raise `SEGenerationPackFolderClash`. Its cause names both packs and the folder.\n        2. Two files whose `ManagedFile.path` is equal once case-folded (`str.casefold`) raise `SEGenerationPackClash`. Its cause names both claimants (`ManagedFile.tool`, in batch order, possibly the same tool twice) and the path or paths.\n        3. A file whose `ManagedFile.tool` equals an owner's `pack`, and that this owner does not own (`owner.owns(file.path)` is `False`), raises `SEGenerationPackOutsideFolders`. Its cause names the pack and the file.\n        A file whose tool is no owner's pack, such as an AI tool adapter's file, is checked only by rule 2. An empty `owners` is allowed. Returns the same `(file, content)` pairs, unchanged, sorted by `ManagedFile.path`.\n    def generate(self, generation: Generation, owners: Sequence[PackOwnership], files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest\n        Calls `self.check(owners, files)`, then returns `generation.generate(<the checked pairs>)`. It raises what `check` raises before anything is written, and lets `SEGenerationFileUnwritable` of `Generation` through.\n\nNew model `hscaffold.models.managed.pack_ownerships.pack_ownership.PackOwnership(pydantic.BaseModel)`, frozen, `extra=\"forbid\"`:\n    pack: str, required, a non-empty string.\n    folders: List[str], default `[\".\"]` (the whole root). Each folder is `.` alone or a relative `/` path inside the root, with one trailing `/` removed, and the folders are distinct once case-folded.\n    def owns(self, path: str) -> bool: `True` for `[\".\"]`, or when the path, case-folded, equals a folder or is below it (`folder + \"/\"` prefix).\n    def overlaps(self, other: PackOwnership) -> Optional[str]: the first folder of `self` that is `.`, or equal to, inside or above one of `other`'s folders (case-folded, `.` in `other` overlaps all), else `None`.\n    Its exceptions are in `hscaffold.models.managed.pack_ownerships.exceptions`: `SEInvalidPackOwnershipException(SEInvalidModelException)`, `SEPackOwnershipInvalidFolders` and `SEPackOwnershipInvalidPack`.\n\nNew errors in `hscaffold.managed.exceptions` (defined in `generation_errors.py`, subclasses of the existing `SEGenerationError(SEError)`):\n    SEGenerationPackClash: `EXIT_CODE = ExitCode.USAGE` (2)\n    SEGenerationPackFolderClash: `EXIT_CODE = ExitCode.USAGE` (2)\n    SEGenerationPackOutsideFolders: `ExitCode.FAILURE` (1), inherited\n    Each is built as `Cls(cause: str, action: str)` and has `.cause`, `.action`, `.message` and `.exit_code`.\n\nExisting interfaces used, unchanged:\n- `hscaffold.managed.generations.generation.Generation(scope_root: Path, scope: AiToolScope, engine_version: str, logger: Optional[Logger] = None)` with `.generate(files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`. It raises `SEGenerationFileUnwritable`.\n- `hscaffold.models.managed.managed_files.managed_file.ManagedFile(path: str, tool: str, kind: ManagedFileKind, template: str, override: Optional[str] = None)`.\n- `hscaffold.models.managed.enums.ManagedFileKind`, with `SKELETON = \"skeleton\"`.\n- `hscaffold.models.managed.manifests.manifest.Manifest`: `files: List[ManifestEntry]` (each with `path`, `tool`, `kind`, `template`, `hash`, `override`), `entry(path) -> Optional[ManifestEntry]` and `is_managed(path) -> bool`.\n- `hscaffold.managed.manifests.manifest_file.ManifestFile()`: `.read(scope_root: Path) -> Optional[Manifest]` and `.location(scope_root: Path) -> Path`.\n- `hscaffold.models.config.ai_tools.enums.AiToolScope.PROJECT`.\n- `hscaffold.exceptions.enums.ExitCode` (`FAILURE=1`, `USAGE=2`).",
    "done_when": "`uv run pytest tests/managed/pack_claims tests/packs/several_packs -n 2` passes. `uv run pytest tests/managed -n 2` passes. `uv run pytest tests/conventions -n 2` passes. `uv run ruff check src/hscaffold/managed/pack_claims` and `uv run mypy src` report nothing new.",
    "interface": "New module `hscaffold.managed.pack_claims.pack_claim` (file `src/hscaffold/managed/pack_claims/pack_claim.py`, with an empty `src/hscaffold/managed/pack_claims/__init__.py`):\n\nclass PackClaim: checks the files several packs claim before a generation writes any of them.\n    def __init__(self, logger: Optional[Logger] = None) -> None: `self.logger = logger if logger else getLogger(__name__)`\n    def check(self, owners: Sequence[PackOwnership], files: Sequence[Tuple[ManagedFile, bytes]]) -> List[Tuple[ManagedFile, bytes]]\n        Runs these checks in this order. The first breach raises, and nothing is written:\n        1. Two owners with the same `pack`, or two owners whose folders overlap (`PackOwnership.overlaps` is not `None`), raise `SEGenerationPackFolderClash`. Its cause names both packs and the folder.\n        2. Two files whose `ManagedFile.path` is equal once case-folded (`str.casefold`) raise `SEGenerationPackClash`. Its cause names both claimants (`ManagedFile.tool`, in batch order, possibly the same tool twice) and the path or paths.\n        3. A file whose `ManagedFile.tool` equals an owner's `pack`, and that this owner does not own (`owner.owns(file.path)` is `False`), raises `SEGenerationPackOutsideFolders`. Its cause names the pack and the file.\n        A file whose tool is no owner's pack, such as an AI tool adapter's file, is checked only by rule 2. An empty `owners` is allowed. Returns the same `(file, content)` pairs, unchanged, sorted by `ManagedFile.path`.\n    def generate(self, generation: Generation, owners: Sequence[PackOwnership], files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest\n        Calls `self.check(owners, files)`, then returns `generation.generate(<the checked pairs>)`. It raises what `check` raises before anything is written, and lets `SEGenerationFileUnwritable` of `Generation` through.\n\nNew model `hscaffold.models.managed.pack_ownerships.pack_ownership.PackOwnership(pydantic.BaseModel)`, frozen, `extra=\"forbid\"`:\n    pack: str, required, a non-empty string.\n    folders: List[str], default `[\".\"]` (the whole root). Each folder is `.` alone or a relative `/` path inside the root, with one trailing `/` removed, and the folders are distinct once case-folded.\n    def owns(self, path: str) -> bool: `True` for `[\".\"]`, or when the path, case-folded, equals a folder or is below it (`folder + \"/\"` prefix).\n    def overlaps(self, other: PackOwnership) -> Optional[str]: the first folder of `self` that is `.`, or equal to, inside or above one of `other`'s folders (case-folded, `.` in `other` overlaps all), else `None`.\n    Its exceptions are in `hscaffold.models.managed.pack_ownerships.exceptions`: `SEInvalidPackOwnershipException(SEInvalidModelException)`, `SEPackOwnershipInvalidFolders` and `SEPackOwnershipInvalidPack`.\n\nNew errors in `hscaffold.managed.exceptions` (defined in `generation_errors.py`, subclasses of the existing `SEGenerationError(SEError)`):\n    SEGenerationPackClash: `EXIT_CODE = ExitCode.USAGE` (2)\n    SEGenerationPackFolderClash: `EXIT_CODE = ExitCode.USAGE` (2)\n    SEGenerationPackOutsideFolders: `ExitCode.FAILURE` (1), inherited\n    Each is built as `Cls(cause: str, action: str)` and has `.cause`, `.action`, `.message` and `.exit_code`.\n\nExisting interfaces used, unchanged:\n- `hscaffold.managed.generations.generation.Generation(scope_root: Path, scope: AiToolScope, engine_version: str, logger: Optional[Logger] = None)` with `.generate(files: Sequence[Tuple[ManagedFile, bytes]]) -> Manifest`. It raises `SEGenerationFileUnwritable`.\n- `hscaffold.models.managed.managed_files.managed_file.ManagedFile(path: str, tool: str, kind: ManagedFileKind, template: str, override: Optional[str] = None)`.\n- `hscaffold.models.managed.enums.ManagedFileKind`, with `SKELETON = \"skeleton\"`.\n- `hscaffold.models.managed.manifests.manifest.Manifest`: `files: List[ManifestEntry]` (each with `path`, `tool`, `kind`, `template`, `hash`, `override`), `entry(path) -> Optional[ManifestEntry]` and `is_managed(path) -> bool`.\n- `hscaffold.managed.manifests.manifest_file.ManifestFile()`: `.read(scope_root: Path) -> Optional[Manifest]` and `.location(scope_root: Path) -> Path`.\n- `hscaffold.models.config.ai_tools.enums.AiToolScope.PROJECT`.\n- `hscaffold.exceptions.enums.ExitCode` (`FAILURE=1`, `USAGE=2`).",
    "wave": 3
  },
  {
    "id": "K10",
    "title": "README and graph of src/hscaffold/models/managed",
    "agent": "doc-writer",
    "depends_on": [
      "K07"
    ],
    "files": [
      "src/hscaffold/models/managed/README.md",
      "src/hscaffold/models/managed/.graphify/graph.svg",
      "src/hscaffold/models/managed/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Update `src/hscaffold/models/managed/README.md` for the new `PackOwnership` model (`pack_ownerships/`), following the `readme` skill (`.claude/skills/readme/`) and TKT-29 (docs/harness/rules/tkt-29.md). Say what the model holds, how it works and how it fits beside `ManagedFile` and `Manifest` in the Mermaid diagram:\n- the folders one language pack owns, with the default `.` (the whole root) that keeps a single-pack project unchanged;\n- the path rules (forward slashes, inside the root, distinct once case-folded);\n- `owns` and `overlaps`;\n- its three exceptions.\n\nThen redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/models/managed`.\n\nLink these specifications by their IDs, as paths relative to the README:\n- REQ-T02-04 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md)\n- I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)\n- E-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)\n- NFR-PLAT-03 (docs/specs/05-non-functional/platforms.md)\n\nWrite plain British English, with no em dash. Do not touch the container READMEs (`src/hscaffold/models/README.md`, `src/hscaffold/README.md`): `ticket_tree.py integrate` redraws them.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/models/managed` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "README and graph of src/hscaffold/managed",
    "agent": "doc-writer",
    "depends_on": [
      "K08",
      "K09"
    ],
    "files": [
      "src/hscaffold/managed/README.md",
      "src/hscaffold/managed/.graphify/graph.svg",
      "src/hscaffold/managed/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Update `src/hscaffold/managed/README.md` for the new `pack_claims/` (`PackClaim`) and the three new errors of `exceptions/generation_errors.py`, following the `readme` skill (`.claude/skills/readme/`) and TKT-29 (docs/harness/rules/tkt-29.md). Explain:\n- how a generation of several language packs is checked before anything is written: overlapping folders first (exit 2), then two claims on one path once case-folded, naming both packs and the file (exit 2), then a pack file outside its folders (exit 1);\n- that the checked batch then goes to the unchanged `Generation`, so the one manifest lists each file once with its pack in `tool`;\n- that a single-pack project behaves as before.\n\nAdd `PackClaim` to the Mermaid diagram beside `Generation` and `ManifestFile`. Then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/managed`.\n\nLink these specifications by their IDs, as paths relative to the README:\n- REQ-T02-04 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md)\n- I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)\n- E-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)\n- D3 (docs/specs/06-decisions/product/d3-language-packs.md)\n- NFR-PLAT-03 (docs/specs/05-non-functional/platforms.md)\n\nWrite plain British English, with no em dash. Do not touch the container README `src/hscaffold/README.md`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/managed` prints nothing.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K12",
    "title": "TypeScript pack: pnpm 11+ build approval in pnpm-workspace.yaml",
    "agent": "implementer",
    "depends_on": [
      "K05"
    ],
    "files": [
      "src/hscaffold/packs/typescript/templates/common/pnpm-workspace.yaml.tpl",
      "src/hscaffold/packs/typescript/skeletons/skeleton.py",
      "tests/packs/typescript/skeletons/test_skeleton.py",
      "src/hscaffold/packs/typescript/README.md",
      "src/hscaffold/packs/typescript/.graphify/graph.svg",
      "src/hscaffold/packs/typescript/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Make the TypeScript pack's generated projects install with current pnpm. Today `pnpm install` fails in a generated project with pnpm 11 and later (12.21 on this machine): the project approves esbuild's build script only through `pnpm.onlyBuiltDependencies` in `package.json`, which those versions ignore, as they read the build approvals from `pnpm-workspace.yaml`. This makes `test_each_pack_passes_its_five_commands_in_its_own_folder[typescript]` of `tests/packs/several_packs/test_mixed_project.py` fail. Fix the pack, never the test.\n\nSpecifications:\n- REQ-T02-04 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md): each pack's project passes its own commands in its own folder.\n- I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md): `skeleton` writes a project that runs.\n\nWhat to do:\n1. Add the template `src/hscaffold/packs/typescript/templates/common/pnpm-workspace.yaml.tpl`, which approves the build of `esbuild` in the form the installed pnpm reads. A refused hand-off of this run found that `allowBuilds:` with `esbuild: true` works with pnpm 12.21. Check with `pnpm --version` and a real `pnpm install` in a generated project, and keep the file accepted by pnpm 10 too, which CI pins: if pnpm 10 needs `onlyBuiltDependencies` in this file, write both keys. Record what you checked as a decision.\n2. In `src/hscaffold/packs/typescript/skeletons/skeleton.py`, write this file as `pnpm-workspace.yaml` beside `package.json` for the toolchains that run pnpm (`default` and `jest`), and never for `npm`. The skeleton chooses its files by test runner today, and `npm` shares the `vitest` runner with `default`, so key this file on the toolchain. Keep the `pnpm.onlyBuiltDependencies` entry of the `package.json` templates unchanged.\n3. Update `tests/packs/typescript/skeletons/test_skeleton.py` (T2.03's test of the exact file lists) for the new file, with a test that `npm` gets no `pnpm-workspace.yaml`.\n4. Update `src/hscaffold/packs/typescript/README.md` for the new file, and redraw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/packs/typescript` (TKT-29).\n\nDo not touch `tests/conventions/helpers.py`. Follow AGENT.md.\n\nInterface (the tests and the code meet on it): Existing class `hscaffold.packs.typescript.skeletons.skeleton.TypeScriptSkeleton`: `files_of(folders: Sequence[str], toolchain: str) -> List[SkeletonFile]`, unchanged in signature. For `default` and `jest` its list now also holds one `SkeletonFile(target_path=\"<folder>/pnpm-workspace.yaml\", template=\"common/pnpm-workspace.yaml.tpl\")` per folder (no folder prefix for the root); for `npm` it does not. `TypeScriptPack.skeleton` and `TypeScriptPack.templates_folder()` are unchanged.",
    "done_when": "`uv run pytest tests/packs/typescript -n 2 --ignore=tests/packs/typescript/generated_projects` passes. `HSCAFFOLD_NODE_PROJECTS=1 uv run pytest tests/packs/typescript/generated_projects -p no:xdist` passes. `uv run pytest tests/packs/several_packs -p no:xdist` passes. `uv run pytest tests/conventions -n 2` passes. `python3 .claude/scripts/docs/readmes.py check` prints nothing for `src/hscaffold/packs/typescript`.",
    "interface": "Existing class `hscaffold.packs.typescript.skeletons.skeleton.TypeScriptSkeleton`: `files_of(folders: Sequence[str], toolchain: str) -> List[SkeletonFile]`, unchanged in signature. For `default` and `jest` its list now also holds one `SkeletonFile(target_path=\"<folder>/pnpm-workspace.yaml\", template=\"common/pnpm-workspace.yaml.tpl\")` per folder (no folder prefix for the root); for `npm` it does not. `TypeScriptPack.skeleton` and `TypeScriptPack.templates_folder()` are unchanged.",
    "wave": 2
  }
]
```

</details>
