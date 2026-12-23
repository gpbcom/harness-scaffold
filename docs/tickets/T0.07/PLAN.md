# 🎫 T0.07 plan: Registry of language packs and adapters

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T01-05](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
- [🔌 I-T01-03](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#operations)
- [🔌 I-T01-03](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#errors)
- [🔌 I-T01-03: Registry of packs and adapters](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)
- [📜 D3: Language packs](../../specs/06-decisions/product/d3-language-packs.md)
- [📜 D36 Runnables and generic base classes](../../specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md)
- [📜 D37 Pydantic models in one models package, in layers, with no class methods](../../specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)
- [📜 D38 Data names in kebab-case, Python names in snake_case](../../specs/06-decisions/technical/d38-kebab-case-data-names.md)
- [⚙️ T1 Engine core](../../specs/03-technical/t01-engine-core/README.md)
- [Performance](../../specs/05-non-functional/performance.md#measure)
- [🧹 Maintainability](../../specs/05-non-functional/maintainability.md)
<!-- /ticket:specs -->

## 📑 Summary

T0.07 builds the engine's registry of language packs and adapters. It reads the Python entry points of four kind groups, `hscaffold.<kind>s`, which come from the `RegistryKind` value, so the engine holds no list of names. Its Pydantic models go in `src/hscaffold/models/registry/` (D37):

- `RegistryKind` in `enums.py`
- `RegistryEntry` in `entries/`, which `describe()` returns with its interface version
- `RegistryContract` in `contracts/`, with the interface versions the engine speaks and the operations it requires

The behaviour goes in `src/hscaffold/registry/`:

- the `SERegistryError` family in `exceptions/registry_errors.py`, built on T0.08's `SEError`
- `EntryPointScanner`, which reads entry points without importing them and refuses a duplicated name
- `ContractVerifier`, which checks `INTERFACE_VERSION` and the operations
- the `Registry` facade, with `kinds`, `names`, `get`, `describe`, `check` and `reload`

There are 15 tasks:

- **Wave 1:** seven test-writer tasks, one per behaviour. They include the throw-away package that is "installed" as a dist-info folder on sys.path, and a test that the registry's source holds none of the first-party names, read from the folders of `packs/` and `adapters/`.
- **Implementer chain:** enums and errors, then the two models, then the scanner and the verifier, then the `Registry`.
- **Last:** a doc-writer task for the READMEs and graphs of `registry/` and `models/`.

`pyproject.toml`, `uv.lock` and the container README `src/hscaffold/README.md` stay unchanged. No other ticket is open, so no task holds a file another ticket holds.

## 🧐 Assumptions

- TICKET.md and PROGRESS.md already existed and were complete, so they were kept unchanged; only the empty tests-evidences/ folder (with .gitkeep) was added.
- The roadmap row names no use case, business rule, entity or flow, so the criteria cite REQ-T01-05 and I-T01-03.
- Criteria 3 and 4 come from REQ-T01-05 and I-T01-03; the Proposed duplicated-name and failing-import criteria are left out.
- Kind names, entry-point groups, error names and the interface version string of I-T01-03 are Proposed.
- The under 1 second listing target (NFR-PERF-01) is Proposed, a budget to keep rather than a gate.
- Installing the throw-away test package means writing what an installer writes into site-packages: a `<name>-<version>.dist-info/` folder with `METADATA` and `entry_points.txt`, plus its module, in a temporary folder put on `sys.path`. No pip, uv or network is used. This is how `importlib.metadata` finds any installed package, and it runs fast on Windows, macOS and Linux (REQ-T01-05, I-T01-03 Tests).
- An implementation declares the interface version it speaks in a class attribute, `INTERFACE_VERSION`, a str. I-T01-03 says that an implementation declares a version but not how; the name follows AGENT.md's `UPPER_CASE` `ClassVar` constants.
- The engine speaks interface version "1" for each of the four kinds, the Proposed example of I-T01-03. So the default `RegistryContract` supports `["1"]` and requires no operation until the kinds' interfaces (I-T02-01, I-T03-01, I-T04-01, I-T05-01) are built in P1 and P2. Those tickets pass their contracts to `Registry(contracts=...)`.
- The entry-point group is derived from the kind's value as `hscaffold.<kind>s`, which gives exactly the four Proposed groups of I-T01-03, so no table of groups is written in Python.
- No entry point is declared in `pyproject.toml` by this ticket: the first-party packs and adapters have no class yet (out of scope, P1 and P2), so `pyproject.toml` and `uv.lock` stay unchanged. Acceptance criterion 3 is proven by the same code path for any distribution, a first-party-like name included, and by a test that the registry's source holds none of the first-party names. Those names are read from the folders of `src/hscaffold/packs/` and `src/hscaffold/adapters/`.
- The ticket leaves the duplicated-name and failed-import criteria of REQ-T01-05 out of its acceptance criteria, but I-T01-03's operations table, which the ticket delivers, lists their errors for `reload()` and `get()`. So `SERegistryDuplicateNameError` and `SERegistryImportError` are implemented and tested as part of those operations, with no reporting through `doctor`, which comes later.
- One distribution found twice on the path (the same package and the same name) is one entry, not a duplicate. Only two different packages with one name in one group are a duplicate.
- `describe()` returns the scanned `RegistryEntry` with its `interface_version` filled, rather than a separate model. I-T01-03 describes a class by name, package, package version and interface version, which is one entity.
- The registry runs nothing, so it is a plain library class and not a `Runnable` (D36 applies to classes that run). No logic repeats over types, so it needs no generic base class.
- The verifier's method is named `verify`, not `check`, so that it shares no public method name with `Registry.check` in the same layer (AGENT.md, File shape).
- Exit codes follow I-T01-03's Errors section: `SERegistryUnknownNameError` uses `ExitCode.USAGE` (2), and the other three keep `SEError`'s `ExitCode.FAILURE` (1).
- Kind names, groups, error names and the interface version string are Proposed in I-T01-03 and taken as written. NFR-PERF-01's under 1 second target is a budget the lazy listing keeps, not a measured test of this ticket.
- `src/hscaffold/README.md` is the README of a container folder: no task owns it, and `ticket_tree.py integrate` redraws it (TKT-29). `models/registry/` gets no README of its own: it is described in `src/hscaffold/models/README.md`, like the other first-level folders.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07) | 7 of 7 |
| 2 | [K08](#k08), [K09](#k09) | 2 of 2 |
| 3 | [K10](#k10), [K11](#k11) | 2 of 2 |
| 4 | [K12](#k12), [K13](#k13) | 2 of 2 |
| 5 | [K14](#k14) | 1 of 1 |
| 6 | [K15](#k15) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of RegistryKind, the kinds of the registry | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K02](#k02) Tests of the RegistryEntry model | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K03](#k03) Tests of the RegistryContract model | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K04](#k04) Tests of the SERegistryError family | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K05](#k05) Throw-away package fixtures, and tests of EntryPointScanner and Registry | 🧪 test-writer | none | [K12](#k12), [K14](#k14) |
| 1 | [K06](#k06) Tests of ContractVerifier | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K07](#k07) Test that the registry holds no list of names (NFR-MAINT-02) | 🧪 test-writer | none | [K14](#k14) |
| 2 | [K08](#k08) RegistryKind enum and the models/registry package | 🐍 implementer | [K01](#k01) | [K10](#k10), [K11](#k11) |
| 2 | [K09](#k09) SERegistryError family in registry/exceptions | 🐍 implementer | [K04](#k04) | [K12](#k12), [K13](#k13) |
| 3 | [K10](#k10) RegistryEntry model and its exceptions | 🐍 implementer | [K02](#k02), [K08](#k08) | [K12](#k12), [K13](#k13), [K15](#k15) |
| 3 | [K11](#k11) RegistryContract model and its exceptions | 🐍 implementer | [K03](#k03), [K08](#k08) | [K13](#k13), [K15](#k15) |
| 4 | [K12](#k12) EntryPointScanner: read the entry points of one kind | 🐍 implementer | [K05](#k05), [K09](#k09), [K10](#k10) | [K14](#k14) |
| 4 | [K13](#k13) ContractVerifier: interface version and operations check | 🐍 implementer | [K06](#k06), [K09](#k09), [K10](#k10), [K11](#k11) | [K14](#k14) |
| 5 | [K14](#k14) Registry: kinds, names, get, describe, check and reload | 🐍 implementer | [K05](#k05), [K07](#k07), [K12](#k12), [K13](#k13) | [K15](#k15) |
| 6 | [K15](#k15) READMEs and graphs of registry/ and models/ | 📝 doc-writer | [K10](#k10), [K11](#k11), [K14](#k14) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of RegistryKind, the kinds of the registry"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the RegistryEntry model"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the RegistryContract model"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the SERegistryError family"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Throw-away package fixtures, and tests of EntryPointScanner and Registry"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of ContractVerifier"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Test that the registry holds no list of names (NFR-MAINT-02)"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K08["K08 · 🐍 implementer<br/>RegistryKind enum and the models/registry package"]:::implementer
    K09["K09 · 🐍 implementer<br/>SERegistryError family in registry/exceptions"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K10["K10 · 🐍 implementer<br/>RegistryEntry model and its exceptions"]:::implementer
    K11["K11 · 🐍 implementer<br/>RegistryContract model and its exceptions"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K12["K12 · 🐍 implementer<br/>EntryPointScanner: read the entry points of one kind"]:::implementer
    K13["K13 · 🐍 implementer<br/>ContractVerifier: interface version and operations check"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K14["K14 · 🐍 implementer<br/>Registry: kinds, names, get, describe, check and reload"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K15["K15 · 📝 doc-writer<br/>READMEs and graphs of registry/ and models/"]:::doc_writer
  end
  K01 --> K08
  K04 --> K09
  K02 --> K10
  K08 --> K10
  K03 --> K11
  K08 --> K11
  K05 --> K12
  K09 --> K12
  K10 --> K12
  K06 --> K13
  K09 --> K13
  K10 --> K13
  K11 --> K13
  K05 --> K14
  K07 --> K14
  K12 --> K14
  K13 --> K14
  K10 --> K15
  K11 --> K15
  K14 --> K15
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of RegistryKind, the kinds of the registry

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/models/registry/test_enums.py`

**Done when:** `uv run pytest --collect-only -q tests/models/registry/test_enums.py` collects. The only error allowed is the import of `hscaffold.models.registry.enums`, which is not written yet; report it. `uv run ruff check tests/models/registry/test_enums.py` passes. `uv run ruff format --check tests/models/registry/test_enums.py` passes.

**Brief:**

~~~~text
Write the tests of the enum `RegistryKind` in `tests/models/registry/test_enums.py`. Use one class, `TestEnums`. The code does not exist yet: write the tests against the pinned interface only.

Specifications:
- the kinds and their entry-point groups of I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#operations)
- REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
- D37 (docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md): enums live in the models package
- AGENT.md, sections Tests and Data and enums

Test the following:
- the four members and their values
- the order of `list(RegistryKind)`
- building a member from its value
- an unknown value raises `ValueError`
- the class carries `@unique`: each value maps to exactly one member, and the class has no aliases
- `group` for each kind; use `pytest.mark.parametrize`

Name the tests as sentences. Follow every rule of `tests/conventions/`, which also scans tests:
- `from __future__ import annotations` first
- every signature annotated
- `Optional`/`List` from `typing`, never `|`, `Any` or `object`
- no `__init__.py`

Interface (the tests and the code meet on it): Module `hscaffold.models.registry.enums` (`src/hscaffold/models/registry/enums.py`). The package `src/hscaffold/models/registry/__init__.py` is empty.

```python
# Standard library imports
from enum import StrEnum, unique

@unique
class RegistryKind(StrEnum):
    LANGUAGE_PACK = "language_pack"
    GIT_HOST = "git_host"
    PM_TOOL = "pm_tool"
    AI_TOOL = "ai_tool"

    @property
    def group(self) -> str: ...  # returns f"hscaffold.{self.value}s"
```

- The members are declared in exactly this order, so `list(RegistryKind) == [RegistryKind.LANGUAGE_PACK, RegistryKind.GIT_HOST, RegistryKind.PM_TOOL, RegistryKind.AI_TOOL]` (the order of I-T01-03).
- `RegistryKind("git_host") is RegistryKind.GIT_HOST`. An unknown value raises Python's own `ValueError`.
- `group` values:
  - `RegistryKind.LANGUAGE_PACK.group == "hscaffold.language_packs"`
  - `RegistryKind.GIT_HOST.group == "hscaffold.git_hosts"`
  - `RegistryKind.PM_TOOL.group == "hscaffold.pm_tools"`
  - `RegistryKind.AI_TOOL.group == "hscaffold.ai_tools"`
- The class docstring lists the four members under `Attributes:`. `group` has its own Google docstring with `Returns:`.
- Tests: `tests/models/registry/test_enums.py`, one class `TestEnums`.
~~~~

### <a id="k02"></a>K02: Tests of the RegistryEntry model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/models/registry/entries/test_entry.py`

**Done when:** `uv run pytest --collect-only -q tests/models/registry/entries/test_entry.py` collects. The only error allowed is the import of `hscaffold.models.registry.entries...` or `hscaffold.models.registry.enums`, not written yet; report it. `uv run ruff check tests/models/registry/entries/test_entry.py` passes. `uv run ruff format --check tests/models/registry/entries/test_entry.py` passes.

**Brief:**

~~~~text
Write the tests of the Pydantic model `RegistryEntry` in `tests/models/registry/entries/test_entry.py`. Use one class, `TestRegistryEntry`. The code does not exist yet: write against the pinned interface only.

Specifications:
- I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#data-exchanged): an installed class is described by its name, package, package version and interface version.
- REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
- D37 (docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)
- AGENT.md, sections Pydantic models, Exceptions and Tests

Write the six tests every model has:
- `test_defaults`: `interface_version` is `None` when left out. Leaving out any required field raises `pydantic.ValidationError`; parametrize this.
- `test_full_valid_construction`: also covers kind given as a string, and stripping.
- `test_none_becomes_the_default`: `interface_version=None` gives `None`. `None` for a required field raises its own field exception.
- `test_rejects_bad_values`: parametrize field, value and the specific exception. Cover each case of the interface:
  - a bool and an int where a str is expected
  - empty or blank strings
  - a target with no `:`, two `:` or an empty side
  - an unknown kind
- `test_rejects_unknown_keys`: `pydantic.ValidationError`.
- `test_round_trip`: `model_dump()` then `RegistryEntry(**dump)` gives an equal model. Also check that the model is frozen.

Also assert that every field exception subclasses `SEInvalidRegistryEntryException`, which subclasses `SEInvalidModelException`, and that its `exit_code` is `ExitCode.USAGE`.

Use `pytest.raises` with the specific exception. No `unittest.mock`. Name the tests as sentences. Follow the rules of `tests/conventions/`, which scans tests too:
- future import first
- annotations
- no `|`, `Any` or `object`
- one class per file
- no `__init__.py`

Interface (the tests and the code meet on it): Built on:
- `hscaffold.models.registry.enums.RegistryKind(StrEnum)`, with members in this order: `LANGUAGE_PACK="language_pack"`, `GIT_HOST="git_host"`, `PM_TOOL="pm_tool"`, `AI_TOOL="ai_tool"`. Its property `group` returns `f"hscaffold.{value}s"`.
- T0.08's roots in `hscaffold.exceptions`: `SEException(Exception)` with `__init__(self, cause: str, action: str)`, the attributes `cause`, `action`, the property `message` (cause, a newline, then action) and the property `exit_code`; `SEError(SEException)`; `SEInvalidModelException(SEException)` with `EXIT_CODE = ExitCode.USAGE`. `ExitCode` is in `hscaffold.exceptions.enums` (`FAILURE=1`, `SUCCESS=0`, `USAGE=2`).

Module `hscaffold.models.registry.entries.entry` (`src/hscaffold/models/registry/entries/entry.py`, with an empty `src/hscaffold/models/registry/entries/__init__.py`):

```python
class RegistryEntry(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    kind: RegistryKind
    name: str
    target: str
    package: str
    package_version: str
    interface_version: Optional[str] = None
```

It is one installed entry point of one kind and, once described, the interface version its class speaks. Every field has `Field(description=...)` and its own `@field_validator("<field>", mode="before")` named `validate_<field>`, with no `@classmethod`. The field rules:
- `kind`: accepts a `RegistryKind` or its string value (`"git_host"`). Anything else, `None` included, raises `SERegistryEntryInvalidKind`.
- `name`: the entry point's name, the id used in `harness.yaml`. It is stripped. A non-str (bool and int included), `None`, or a string empty after stripping raises `SERegistryEntryInvalidName`.
- `target`: the entry point's value, `"module.path:ClassName"`. It is stripped and must hold exactly one `:` with a non-empty module part and a non-empty attribute part, both stripped. Otherwise, `None` and non-str included, it raises `SERegistryEntryInvalidTarget`.
- `package`: the name of the distribution that declares it. It must be a non-empty str once stripped, else `SERegistryEntryInvalidPackage`.
- `package_version`: that distribution's version. It must be a non-empty str once stripped, else `SERegistryEntryInvalidPackageVersion`.
- `interface_version`: the version the class declares; it is `None` until the entry is described. `None` stays `None`. A str is stripped and must not be empty. Anything else (bool and int included) raises `SERegistryEntryInvalidInterfaceVersion`.
- An unknown key, or a missing required field, raises `pydantic.ValidationError`.

Exceptions are in `src/hscaffold/models/registry/entries/exceptions/registry_entry_exceptions.py`, re-exported by `src/hscaffold/models/registry/entries/exceptions/__init__.py` through a sorted `__all__`. Import them from `hscaffold.models.registry.entries.exceptions`:
- `SEInvalidRegistryEntryException(SEInvalidModelException)` comes first in the file, with the docstring `Exception raised when an invalid RegistryEntry is provided.`
- Then these, sorted by name, each subclassing `SEInvalidRegistryEntryException`: `SERegistryEntryInvalidInterfaceVersion`, `SERegistryEntryInvalidKind`, `SERegistryEntryInvalidName`, `SERegistryEntryInvalidPackage`, `SERegistryEntryInvalidPackageVersion`, `SERegistryEntryInvalidTarget`.
- All keep `SEException`'s constructor `(cause: str, action: str)`. A field error's cause reads `Invalid <field>: {value!r}.` and its action starts with `Must be`. `exit_code` is `ExitCode.USAGE` (inherited).

The module imports only `pydantic`, `typing`, `hscaffold.models` and `hscaffold.exceptions`, and never logs.

Tests: `tests/models/registry/entries/test_entry.py`, one class `TestRegistryEntry`.
~~~~

### <a id="k03"></a>K03: Tests of the RegistryContract model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/models/registry/contracts/test_contract.py`

**Done when:** `uv run pytest --collect-only -q tests/models/registry/contracts/test_contract.py` collects. The only error allowed is the import of the not-yet-written `hscaffold.models.registry.contracts...` or `hscaffold.models.registry.enums`; report it. `uv run ruff check tests/models/registry/contracts/test_contract.py` passes. `uv run ruff format --check tests/models/registry/contracts/test_contract.py` passes.

**Brief:**

~~~~text
Write the tests of the Pydantic model `RegistryContract` in `tests/models/registry/contracts/test_contract.py`. Use one class, `TestRegistryContract`. The code does not exist yet: write against the pinned interface only.

Specifications:
- the Versioning section of I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#versioning): each kind's interface has a version, and the engine supports the current one and the one before it.
- the `check(kind, name)` operation (operations exist, version supported).
- REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
- D37 (docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)
- AGENT.md, sections Pydantic models, Exceptions and Tests

Write the six tests every model has:
- `test_defaults`: `interface_versions == ["1"]` and `operations == []`. `kind` is required, so leaving it out raises `pydantic.ValidationError`.
- `test_full_valid_construction`: covers stripping and kind given as a string.
- `test_none_becomes_the_default`: `None` gives the defaults for the two lists. `kind=None` raises `SERegistryContractInvalidKind`.
- `test_rejects_bad_values`: parametrized. Cover:
  - a str instead of a list
  - an empty list of versions
  - a duplicated version or operation
  - a blank item
  - a non-str item, bool included
  - an operation that is not an identifier, such as `"do it"`
  - an unknown kind
- `test_rejects_unknown_keys`: `pydantic.ValidationError`.
- `test_round_trip`: covers frozen too.

Also assert the hierarchy of the exceptions and their `exit_code` `ExitCode.USAGE`.

Follow the rules of `tests/conventions/`, which scans tests too. Name the tests as sentences, and assert the specific exception.

Interface (the tests and the code meet on it): Built on:
- `hscaffold.models.registry.enums.RegistryKind(StrEnum)`, with members in this order: `LANGUAGE_PACK="language_pack"`, `GIT_HOST="git_host"`, `PM_TOOL="pm_tool"`, `AI_TOOL="ai_tool"`. Its property `group` returns `f"hscaffold.{value}s"`.
- T0.08's roots in `hscaffold.exceptions`: `SEException(Exception)` with `__init__(self, cause: str, action: str)`, the attributes `cause`, `action`, `message` and `exit_code`; `SEInvalidModelException(SEException)` with `EXIT_CODE = ExitCode.USAGE`. `ExitCode` is in `hscaffold.exceptions.enums` (`FAILURE=1`, `SUCCESS=0`, `USAGE=2`).

Module `hscaffold.models.registry.contracts.contract` (`src/hscaffold/models/registry/contracts/contract.py`, with an empty `src/hscaffold/models/registry/contracts/__init__.py`):

```python
class RegistryContract(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    kind: RegistryKind
    interface_versions: List[str]  # default ["1"]
    operations: List[str]          # default []
```

It is what the engine asks of every implementation of one kind. Every field has `Field(description=...)` and its own `@field_validator("<field>", mode="before")` named `validate_<field>`, with no `@classmethod`. The field rules:
- `kind`: required. Accepts a `RegistryKind` or its string value. Anything else, `None` included, raises `SERegistryContractInvalidKind`.
- `interface_versions`: the interface versions the engine speaks for that kind, the current one then the one before it. The default is `["1"]`, and `None` becomes `["1"]`. It must be a list (a str is refused) of str items, each stripped and non-empty, with no duplicates, and the list must not be empty. Otherwise it raises `SERegistryContractInvalidInterfaceVersions`.
- `operations`: the names of the methods an implementation must have. The default is `[]`, and `None` becomes `[]`. It must be a list (a str is refused) of str items, each stripped, non-empty and a valid Python identifier (`str.isidentifier()`), with no duplicates. Otherwise it raises `SERegistryContractInvalidOperations`.
- An unknown key, or a missing `kind`, raises `pydantic.ValidationError`.

Exceptions are in `src/hscaffold/models/registry/contracts/exceptions/registry_contract_exceptions.py`, re-exported by `src/hscaffold/models/registry/contracts/exceptions/__init__.py` through a sorted `__all__`. Import them from `hscaffold.models.registry.contracts.exceptions`:
- `SEInvalidRegistryContractException(SEInvalidModelException)` comes first, with the docstring `Exception raised when an invalid RegistryContract is provided.`
- Then these, sorted, each subclassing `SEInvalidRegistryContractException`: `SERegistryContractInvalidInterfaceVersions`, `SERegistryContractInvalidKind`, `SERegistryContractInvalidOperations`.
- All keep the constructor `(cause: str, action: str)`. The cause reads `Invalid <field>: {value!r}.` and the action starts with `Must be`. `exit_code` is `ExitCode.USAGE`.

The module imports only `pydantic`, `typing`, `hscaffold.models` and `hscaffold.exceptions`, and never logs.

Tests: `tests/models/registry/contracts/test_contract.py`, one class `TestRegistryContract`.
~~~~

### <a id="k04"></a>K04: Tests of the SERegistryError family

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/registry/exceptions/test_registry_errors.py`

**Done when:** `uv run pytest --collect-only -q tests/registry/exceptions/test_registry_errors.py` collects. The only error allowed is the import of the not-yet-written `hscaffold.registry.exceptions`; report it. `uv run ruff check tests/registry/exceptions/test_registry_errors.py` passes. `uv run ruff format --check tests/registry/exceptions/test_registry_errors.py` passes.

**Brief:**

Write the tests of the registry's error family in `tests/registry/exceptions/test_registry_errors.py`. Use one class, `TestRegistryErrors`. The code does not exist yet: write against the pinned interface only.

Specifications:
- the Errors section of I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#errors): four errors in one family, `registry_errors.py`; exit 2 for an unknown name, 1 for a package that fails to import.
- REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
- D36 (docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md): every error is built on T0.08's roots.
- AGENT.md, Exceptions

Test the following, parametrizing where the cases are alike:
- each error is importable from `hscaffold.registry.exceptions`
- `__all__` of that package is sorted and holds the five names
- each subclasses `SERegistryError`, which subclasses `SEError`
- the exit codes: `SERegistryUnknownNameError(...).exit_code == ExitCode.USAGE`, and the other four `ExitCode.FAILURE`
- `cause`, `action` and `message` keep what the constructor was given (`message == f"{cause}\n{action}"`)

Follow the rules of `tests/conventions/`, which scans tests too, and name the tests as sentences.

Interface (the tests and the code meet on it): Built on T0.08's roots in `hscaffold.exceptions`:
- `SEException(Exception)` with `__init__(self, cause: str, action: str)`, the attributes `cause` and `action` (stripped), the property `message` (`f"{cause}\n{action}"`) and the property `exit_code` (the class's `EXIT_CODE`)
- `SEError(SEException)`, with `EXIT_CODE = ExitCode.FAILURE`
- `ExitCode` in `hscaffold.exceptions.enums` (`FAILURE=1`, `SUCCESS=0`, `USAGE=2`)

Package `hscaffold.registry.exceptions`: `src/hscaffold/registry/exceptions/__init__.py` re-exports, through a sorted `__all__`, the classes of `src/hscaffold/registry/exceptions/registry_errors.py`, in this order in the file:
- `SERegistryError(SEError)`: `Base class for every error raised while finding or loading a pack or an adapter.` Its `EXIT_CODE` is inherited: `ExitCode.FAILURE`.
- `SERegistryContractError(SERegistryError)`: `Raised when a pack or an adapter fails the interface check of its kind.` (no interface version, an unsupported one, a missing operation, or a target that is not a class). Exit code `FAILURE`.
- `SERegistryDuplicateNameError(SERegistryError)`: `Raised when two packages register the same name for one kind.` Exit code `FAILURE`.
- `SERegistryImportError(SERegistryError)`: `Raised when a pack or an adapter fails to import.` Exit code `FAILURE`.
- `SERegistryUnknownNameError(SERegistryError)`: `Raised when a name is asked for and is not installed.` It declares `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE` (2).

All keep `SEException`'s constructor `(cause: str, action: str)`, and none adds a method.

`__all__ == ["SERegistryContractError", "SERegistryDuplicateNameError", "SERegistryError", "SERegistryImportError", "SERegistryUnknownNameError"]`.

Tests: `tests/registry/exceptions/test_registry_errors.py`, one class `TestRegistryErrors`.

### <a id="k05"></a>K05: Throw-away package fixtures, and tests of EntryPointScanner and Registry

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/registry/conftest.py`
- `tests/registry/throw_away_package.py`
- `tests/registry/test_entry_point_scanner.py`
- `tests/registry/test_registry.py`

**Done when:** `uv run pytest --collect-only -q tests/registry/test_entry_point_scanner.py tests/registry/test_registry.py` collects. The only error allowed is the import of the not-yet-written `hscaffold.registry...` or `hscaffold.models.registry...` modules; report it. `uv run ruff check` and `uv run ruff format --check` pass on the four files.

**Brief:**

~~~~text
Write the throw-away package helper, its fixtures, and the tests of `EntryPointScanner` and of `Registry`. The code does not exist yet: write against the pinned interface only.

Specifications:
- REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md): criteria 1, 2, 5 and 6, and its Tests section.
- I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md): Operations, Data exchanged, Errors, Versioning and Tests.
- D3 (docs/specs/06-decisions/product/d3-language-packs.md)
- the ticket's acceptance criteria 1 to 4 (docs/tickets/T0.07/TICKET.md)
- AGENT.md, section Tests

The files:
1. `tests/registry/throw_away_package.py`: class `ThrowAwayPackage`, as pinned. `install()` writes `<site>/<dist>-<version>.dist-info/METADATA` (`Metadata-Version: 2.1`, `Name: <package>`, `Version: <version>`) and `entry_points.txt` in INI form (`[group]` then `name = target` lines), with `encoding="utf-8"`, then calls `importlib.invalidate_caches()`. `<dist>` is the package name with `-` replaced by `_`. Installing is writing what an installer writes into site-packages: no pip, no uv, no network, on Windows, macOS and Linux.
2. `tests/registry/conftest.py`: the fixtures `site` and `install_package`, as pinned. `site` removes from `sys.modules`, at teardown, every module whose file is under the site folder.
   - Give each test's modules unique names (for example with `tmp_path.name`, or a counter) so that two tests never share a cached module.
3. `tests/registry/test_entry_point_scanner.py`, one class `TestEntryPointScanner`:
   - an entry point of each kind is found as a `RegistryEntry` with its package, version and target; parametrize over `RegistryKind`
   - entries come back sorted by name
   - a group of another kind is not returned
   - scanning never imports the target: a module that raises on import is scanned fine
   - one package found twice (the same site folder twice in `paths`) gives one entry
   - two packages with the same name in one group raise `SERegistryDuplicateNameError`, whose `cause` holds the name and both packages
   - `EntryPointScanner(paths=[str(site)])` sees only that folder
4. `tests/registry/test_registry.py`, one class `TestRegistry`, building `Registry(scanner=EntryPointScanner(paths=[str(site)]))`:
   - `kinds()` lists the four kinds
   - `names()` lists a throw-away package's entry with no change to the engine (AC1)
   - a first-party-like name (`python` in `hscaffold.language_packs`) and a third-party one (`cobol`), from two packages, are found the same way (AC3)
   - `get` returns the class
   - an unknown name raises `SERegistryUnknownNameError`, with exit code 2, whose `cause` holds the name and every installed name of the kind (AC2)
   - an unsupported `INTERFACE_VERSION` (`"9"`) raises `SERegistryContractError`, whose `cause` holds `"9"` and `"1"` (AC4)
   - a target that raises on import raises `SERegistryImportError`, which names the package, while `get` of another name still works and `names()` is not affected
   - a target that is not a class raises `SERegistryContractError`
   - `describe` returns the entry with `interface_version` set
   - `check` returns the version
   - a contract with `operations=["run"]` refuses a class without `run`
   - `reload()` sees a package installed after the first `names()`
   - a duplicate is raised by `reload()`

   Write the throw-away classes as module source strings, such as `"class Pack:\n    INTERFACE_VERSION = \"1\"\n"`. A test file holds no class statement but its `Test<Subject>` class.

No `unittest.mock`. Name the tests as sentences, and assert the specific exceptions. Follow every rule of `tests/conventions/`, which scans tests too:
- future import first
- every signature annotated, fixtures included
- `typing` generics
- no `|`, `Any` or `object`
- one class per file
- no `__init__.py`

`tests/registry/` holds at most 5 Python files besides `conftest.py`. This task adds 3 of them, K06 and K07 add the other 2.

Interface (the tests and the code meet on it): Built on:
- `RegistryKind` (`hscaffold.models.registry.enums`): a `StrEnum` with members in this order: `LANGUAGE_PACK="language_pack"`, `GIT_HOST="git_host"`, `PM_TOOL="pm_tool"`, `AI_TOOL="ai_tool"`. Its property `group` returns `f"hscaffold.{value}s"`, for example `"hscaffold.language_packs"`.
- `RegistryEntry` (`hscaffold.models.registry.entries.entry`): a frozen Pydantic model, `extra="forbid"`, with the fields `kind: RegistryKind`, `name: str`, `target: str` (`"module:Class"`), `package: str`, `package_version: str` and `interface_version: Optional[str] = None`.
- `RegistryContract` (`hscaffold.models.registry.contracts.contract`): a frozen Pydantic model with the fields `kind: RegistryKind`, `interface_versions: List[str] = ["1"]` and `operations: List[str] = []`.
- `ContractVerifier` (`hscaffold.registry.contract_verifier`): `VERSION_ATTRIBUTE: ClassVar[str] = "INTERFACE_VERSION"`; `__init__(self, logger: Optional[Logger] = None) -> None`; `verify(self, entry: RegistryEntry, implementation: type, contract: RegistryContract) -> str` returns the class's `INTERFACE_VERSION` and raises `SERegistryContractError` (no or non-str version, a version not in `contract.interface_versions`, a missing or non-callable operation).
- The errors of `hscaffold.registry.exceptions`: `SERegistryError(SEError)`, `SERegistryContractError`, `SERegistryDuplicateNameError`, `SERegistryImportError` and `SERegistryUnknownNameError` (`EXIT_CODE = ExitCode.USAGE`, 2; the others `ExitCode.FAILURE`, 1). All have `SEException`'s constructor `(cause: str, action: str)` and its `cause`, `action`, `message` and `exit_code`.

1. Module `hscaffold.registry.entry_point_scanner` (`src/hscaffold/registry/entry_point_scanner.py`):

```python
class EntryPointScanner:
    def __init__(self, paths: Optional[List[str]] = None, logger: Optional[Logger] = None) -> None: ...
    def scan(self, kind: RegistryKind) -> List[RegistryEntry]: ...
```

- `paths` are the folders searched for installed distributions. `None` means `sys.path`, the default of `importlib.metadata.distributions()`.
- `scan` returns one `RegistryEntry` per entry point of the group `kind.group`, from every distribution of `importlib.metadata.distributions(path=paths)` (or `distributions()` when `paths` is `None`). Each entry has:
  - `kind`
  - `name` = the entry point's name
  - `target` = the entry point's value
  - `package` = the distribution's `Name` metadata
  - `package_version` = the distribution's version
  - `interface_version=None`
- The entries are sorted by name. `scan` never imports a target (`EntryPoint.load` is never called).
- The same package declaring the same name twice (one distribution found on two paths) yields one entry.
- Two different packages declaring the same name in the group raise `SERegistryDuplicateNameError`, whose `cause` holds the name, the kind's value and both package names.

2. Module `hscaffold.registry.registry` (`src/hscaffold/registry/registry.py`):

```python
class Registry:
    def __init__(self, contracts: Optional[List[RegistryContract]] = None, scanner: Optional[EntryPointScanner] = None, verifier: Optional[ContractVerifier] = None, logger: Optional[Logger] = None) -> None: ...
    def kinds(self) -> List[RegistryKind]: ...
    def names(self, kind: RegistryKind) -> List[str]: ...
    def get(self, kind: RegistryKind, name: str) -> type: ...
    def describe(self, kind: RegistryKind, name: str) -> RegistryEntry: ...
    def check(self, kind: RegistryKind, name: str) -> str: ...
    def reload(self) -> None: ...
```

The constructor:
- `contracts`: a kind with no contract given gets `RegistryContract(kind=kind)`, so `None` means one default contract per kind.
- `scanner`: `None` means `EntryPointScanner()`.
- `verifier`: `None` means `ContractVerifier()`.
- It reads nothing. Entry points are read at the first call that needs them, and again on each `reload()`.

The methods:
- `kinds()`: returns `list(RegistryKind)`.
- `names(kind)`: the installed names of the kind, sorted, or `[]`. It imports nothing.
- `get(kind, name)`:
  - It loads the entry's target with `importlib.metadata.EntryPoint(name=entry.name, value=entry.target, group=kind.group).load()`, checks it with `verifier.verify(entry, loaded, contract_of_kind)`, and returns the class.
  - A name not installed for the kind raises `SERegistryUnknownNameError`. Its `cause` holds the name, the kind's value and every installed name of the kind, or says that none is installed.
  - Any exception raised while importing the target is re-raised as `SERegistryImportError` (raised `from` the error). Its `cause` holds the package name and the error's type and message.
  - A loaded object that is not a class raises `SERegistryContractError`, which names it.
  - The errors of `verify` propagate.
  - A package that fails to load never affects `names()` or `get()` of another name.
- `describe(kind, name)`: returns the scanned entry with `interface_version` set to the version `verify` returned. It raises as `get`.
- `check(kind, name)`: returns the interface version the class speaks, as `verify` returned it. It raises as `get`.
- `reload()`: reads the entry points of every kind again through `scanner.scan`. It raises `SERegistryDuplicateNameError` from the scanner. The first `names`, `get`, `describe` or `check` reads them the same way, so it raises the same error.

3. Test fixtures, in the test-writer's own files:
- `tests/registry/throw_away_package.py`:

```python
class ThrowAwayPackage:
    def __init__(self, site: Path, package: str, version: str = "1.0.0") -> None: ...
    def declare(self, group: str, name: str, target: str) -> ThrowAwayPackage: ...  # one entry point line
    def module(self, module: str, source: str) -> ThrowAwayPackage: ...  # writes <site>/<module>.py
    def install(self) -> None: ...  # writes <site>/<package with - as _>-<version>.dist-info/{METADATA,entry_points.txt}, then importlib.invalidate_caches()
```

- `tests/registry/conftest.py`:
  - fixture `site(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]`: an empty folder put first on `sys.path` with `monkeypatch.syspath_prepend`. At teardown, the modules loaded from it are removed from `sys.modules`.
  - fixture `install_package(site: Path) -> Callable[[str], ThrowAwayPackage]`: returns a function that builds `ThrowAwayPackage(site, package)` from a package name.
- An implementation class declares `INTERFACE_VERSION = "1"` as a class attribute.

Tests: `tests/registry/test_entry_point_scanner.py` (class `TestEntryPointScanner`) and `tests/registry/test_registry.py` (class `TestRegistry`).
~~~~

### <a id="k06"></a>K06: Tests of ContractVerifier

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/registry/test_contract_verifier.py`

**Done when:** `uv run pytest --collect-only -q tests/registry/test_contract_verifier.py` collects. The only error allowed is the import of the not-yet-written `hscaffold.registry...` or `hscaffold.models.registry...` modules; report it. `uv run ruff check tests/registry/test_contract_verifier.py` passes. `uv run ruff format --check tests/registry/test_contract_verifier.py` passes.

**Brief:**

~~~~text
Write the tests of `ContractVerifier` in `tests/registry/test_contract_verifier.py`. Use one class, `TestContractVerifier`. The code does not exist yet: write against the pinned interface only.

Specifications:
- I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#versioning): an implementation declares the interface version it speaks. One on an unsupported version is refused, with the versions it needs and the ones the engine speaks, and never half loaded. `check(kind, name)` names the missing operation.
- REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md): criterion 5
- ticket acceptance criterion 4 (docs/tickets/T0.07/TICKET.md)
- AGENT.md, Tests

Build the implementations with `type("Pack", (), {"INTERFACE_VERSION": "1", "run": lambda self: None})`, never with a class statement: a test file holds one class only. Build `RegistryEntry` and `RegistryContract` directly.

Test the following, parametrizing where the cases are alike:
- a supported version returns it
- the previous version listed in `interface_versions=["2", "1"]` is accepted
- an unsupported `"9"` raises `SERegistryContractError`, whose `cause` holds `"9"`, every supported version, the entry's name and its package
- a missing `INTERFACE_VERSION`, or a non-str one (`1`, `None`), is refused, and the `cause` lists the supported versions
- a missing operation and a non-callable one (`"run": 3`) are refused, and the `cause` names the operation
- `ContractVerifier.VERSION_ATTRIBUTE == "INTERFACE_VERSION"`

Follow the rules of `tests/conventions/`, which scans tests too, and name the tests as sentences.

Interface (the tests and the code meet on it): Built on:
- `RegistryKind` (`hscaffold.models.registry.enums`): a `StrEnum` with `LANGUAGE_PACK="language_pack"`, `GIT_HOST="git_host"`, `PM_TOOL="pm_tool"` and `AI_TOOL="ai_tool"`. Its property `group` returns `f"hscaffold.{value}s"`.
- `RegistryEntry` (`hscaffold.models.registry.entries.entry`): a frozen Pydantic model with the fields `kind: RegistryKind`, `name: str`, `target: str` (`"module:Class"`), `package: str`, `package_version: str` and `interface_version: Optional[str] = None`.
- `RegistryContract` (`hscaffold.models.registry.contracts.contract`): a frozen Pydantic model with the fields `kind: RegistryKind`, `interface_versions: List[str] = ["1"]` and `operations: List[str] = []`.
- `SERegistryContractError(SERegistryError)` of `hscaffold.registry.exceptions` (`SERegistryError(SEError)`), with `SEException`'s constructor `(cause: str, action: str)` and its `cause`, `action`, `message` and `exit_code` (`ExitCode.FAILURE`).

Module `hscaffold.registry.contract_verifier` (`src/hscaffold/registry/contract_verifier.py`):

```python
class ContractVerifier:
    VERSION_ATTRIBUTE: ClassVar[str] = "INTERFACE_VERSION"
    def __init__(self, logger: Optional[Logger] = None) -> None: ...
    def verify(self, entry: RegistryEntry, implementation: type, contract: RegistryContract) -> str: ...
```

It checks a loaded class against the contract of its kind:
- `VERSION_ATTRIBUTE` names the class attribute in which an implementation declares the interface version it speaks, a str such as `"1"`.
- `verify` returns the implementation's `INTERFACE_VERSION` when it is a str in `contract.interface_versions` and every name of `contract.operations` is a callable attribute of the class.
- It raises `SERegistryContractError` in three cases:
  - The class has no `INTERFACE_VERSION`, or it is not a str. The `cause` holds `entry.name`, `entry.package` and every version of `contract.interface_versions`.
  - The version is not in `contract.interface_versions`. The `cause` holds `entry.name`, `entry.package`, the version the class needs (its `INTERFACE_VERSION`) and every version the engine speaks.
  - An operation is missing or not callable. The `cause` holds the operation's name (the first such one, in the contract's order), `entry.name` and `entry.package`.
- It logs at `ERROR` just before each raise, and at `DEBUG` or `INFO` what it checked.

Tests: `tests/registry/test_contract_verifier.py`, one class `TestContractVerifier`.
~~~~

### <a id="k07"></a>K07: Test that the registry holds no list of names (NFR-MAINT-02)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/registry/test_name_list.py`

**Done when:** `uv run pytest --collect-only -q tests/registry/test_name_list.py` collects with no error. `uv run ruff check tests/registry/test_name_list.py` passes. `uv run ruff format --check tests/registry/test_name_list.py` passes.

**Brief:**

~~~~text
Write `tests/registry/test_name_list.py`, with one class, `TestNameList`. It proves that the engine's registry code holds no list of the names of packs and adapters.

Specifications:
- REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md): criterion 6 and its Measure, "names the engine's code holds for packs and adapters: 0".
- NFR-MAINT-02 (docs/specs/05-non-functional/maintainability.md)
- I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#implementations)
- ticket acceptance criterion 3 (docs/tickets/T0.07/TICKET.md)

The test holds no list of names either. It derives the first-party names from the repository: the name of every sub-folder of `src/hscaffold/packs/`, and of every `src/hscaffold/adapters/<kind>/<name>/`, that holds an `__init__.py`. Then:
- It parses with `ast` every `.py` file under `src/hscaffold/registry/` and `src/hscaffold/models/registry/`, and asserts that no string constant equals one of those names.
- It asserts that the names found are not empty, and that `src/hscaffold/registry/registry.py` is among the parsed files, so the test never passes on nothing.

Find the repository root from `Path(__file__)`. Open files with `encoding="utf-8"`. Follow the rules of `tests/conventions/`, which scans tests too, and name the tests as sentences. The test fails until K14 writes `registry.py`, which is expected.

Interface (the tests and the code meet on it): Built on:
- `RegistryKind` (`hscaffold.models.registry.enums`): a `StrEnum` with members in this order: `LANGUAGE_PACK="language_pack"`, `GIT_HOST="git_host"`, `PM_TOOL="pm_tool"`, `AI_TOOL="ai_tool"`. Its property `group` returns `f"hscaffold.{value}s"`, for example `"hscaffold.language_packs"`.
- `RegistryEntry` (`hscaffold.models.registry.entries.entry`): a frozen Pydantic model, `extra="forbid"`, with the fields `kind: RegistryKind`, `name: str`, `target: str` (`"module:Class"`), `package: str`, `package_version: str` and `interface_version: Optional[str] = None`.
- `RegistryContract` (`hscaffold.models.registry.contracts.contract`): a frozen Pydantic model with the fields `kind: RegistryKind`, `interface_versions: List[str] = ["1"]` and `operations: List[str] = []`.
- `ContractVerifier` (`hscaffold.registry.contract_verifier`): `VERSION_ATTRIBUTE: ClassVar[str] = "INTERFACE_VERSION"`; `__init__(self, logger: Optional[Logger] = None) -> None`; `verify(self, entry: RegistryEntry, implementation: type, contract: RegistryContract) -> str` returns the class's `INTERFACE_VERSION` and raises `SERegistryContractError` (no or non-str version, a version not in `contract.interface_versions`, a missing or non-callable operation).
- The errors of `hscaffold.registry.exceptions`: `SERegistryError(SEError)`, `SERegistryContractError`, `SERegistryDuplicateNameError`, `SERegistryImportError` and `SERegistryUnknownNameError` (`EXIT_CODE = ExitCode.USAGE`, 2; the others `ExitCode.FAILURE`, 1). All have `SEException`'s constructor `(cause: str, action: str)` and its `cause`, `action`, `message` and `exit_code`.

1. Module `hscaffold.registry.entry_point_scanner` (`src/hscaffold/registry/entry_point_scanner.py`):

```python
class EntryPointScanner:
    def __init__(self, paths: Optional[List[str]] = None, logger: Optional[Logger] = None) -> None: ...
    def scan(self, kind: RegistryKind) -> List[RegistryEntry]: ...
```

- `paths` are the folders searched for installed distributions. `None` means `sys.path`, the default of `importlib.metadata.distributions()`.
- `scan` returns one `RegistryEntry` per entry point of the group `kind.group`, from every distribution of `importlib.metadata.distributions(path=paths)` (or `distributions()` when `paths` is `None`). Each entry has:
  - `kind`
  - `name` = the entry point's name
  - `target` = the entry point's value
  - `package` = the distribution's `Name` metadata
  - `package_version` = the distribution's version
  - `interface_version=None`
- The entries are sorted by name. `scan` never imports a target (`EntryPoint.load` is never called).
- The same package declaring the same name twice (one distribution found on two paths) yields one entry.
- Two different packages declaring the same name in the group raise `SERegistryDuplicateNameError`, whose `cause` holds the name, the kind's value and both package names.

2. Module `hscaffold.registry.registry` (`src/hscaffold/registry/registry.py`):

```python
class Registry:
    def __init__(self, contracts: Optional[List[RegistryContract]] = None, scanner: Optional[EntryPointScanner] = None, verifier: Optional[ContractVerifier] = None, logger: Optional[Logger] = None) -> None: ...
    def kinds(self) -> List[RegistryKind]: ...
    def names(self, kind: RegistryKind) -> List[str]: ...
    def get(self, kind: RegistryKind, name: str) -> type: ...
    def describe(self, kind: RegistryKind, name: str) -> RegistryEntry: ...
    def check(self, kind: RegistryKind, name: str) -> str: ...
    def reload(self) -> None: ...
```

The constructor:
- `contracts`: a kind with no contract given gets `RegistryContract(kind=kind)`, so `None` means one default contract per kind.
- `scanner`: `None` means `EntryPointScanner()`.
- `verifier`: `None` means `ContractVerifier()`.
- It reads nothing. Entry points are read at the first call that needs them, and again on each `reload()`.

The methods:
- `kinds()`: returns `list(RegistryKind)`.
- `names(kind)`: the installed names of the kind, sorted, or `[]`. It imports nothing.
- `get(kind, name)`:
  - It loads the entry's target with `importlib.metadata.EntryPoint(name=entry.name, value=entry.target, group=kind.group).load()`, checks it with `verifier.verify(entry, loaded, contract_of_kind)`, and returns the class.
  - A name not installed for the kind raises `SERegistryUnknownNameError`. Its `cause` holds the name, the kind's value and every installed name of the kind, or says that none is installed.
  - Any exception raised while importing the target is re-raised as `SERegistryImportError` (raised `from` the error). Its `cause` holds the package name and the error's type and message.
  - A loaded object that is not a class raises `SERegistryContractError`, which names it.
  - The errors of `verify` propagate.
  - A package that fails to load never affects `names()` or `get()` of another name.
- `describe(kind, name)`: returns the scanned entry with `interface_version` set to the version `verify` returned. It raises as `get`.
- `check(kind, name)`: returns the interface version the class speaks, as `verify` returned it. It raises as `get`.
- `reload()`: reads the entry points of every kind again through `scanner.scan`. It raises `SERegistryDuplicateNameError` from the scanner. The first `names`, `get`, `describe` or `check` reads them the same way, so it raises the same error.

3. Test fixtures, in the test-writer's own files:
- `tests/registry/throw_away_package.py`:

```python
class ThrowAwayPackage:
    def __init__(self, site: Path, package: str, version: str = "1.0.0") -> None: ...
    def declare(self, group: str, name: str, target: str) -> ThrowAwayPackage: ...  # one entry point line
    def module(self, module: str, source: str) -> ThrowAwayPackage: ...  # writes <site>/<module>.py
    def install(self) -> None: ...  # writes <site>/<package with - as _>-<version>.dist-info/{METADATA,entry_points.txt}, then importlib.invalidate_caches()
```

- `tests/registry/conftest.py`:
  - fixture `site(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]`: an empty folder put first on `sys.path` with `monkeypatch.syspath_prepend`. At teardown, the modules loaded from it are removed from `sys.modules`.
  - fixture `install_package(site: Path) -> Callable[[str], ThrowAwayPackage]`: returns a function that builds `ThrowAwayPackage(site, package)` from a package name.
- An implementation class declares `INTERFACE_VERSION = "1"` as a class attribute.

Tests: `tests/registry/test_entry_point_scanner.py` (class `TestEntryPointScanner`) and `tests/registry/test_registry.py` (class `TestRegistry`).
~~~~

### <a id="k08"></a>K08: RegistryKind enum and the models/registry package

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K10](#k10), [K11](#k11) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/models/registry/__init__.py`
- `src/hscaffold/models/registry/enums.py`

**Done when:** `uv run pytest tests/models/registry/test_enums.py -n 2` passes. `uv run pytest tests/conventions -n 2` passes. `uv run ruff check src/hscaffold/models/registry` passes. `uv run ruff format --check src/hscaffold/models/registry` passes. `uv run mypy src/hscaffold` passes.

**Brief:**

~~~~text
Create the package `src/hscaffold/models/registry/` (an empty `__init__.py`) and its `enums.py`, with the `StrEnum` `RegistryKind` exactly as pinned. This is the first piece of the registry's models (D37).

Specifications:
- D37 (docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md): models and their enums in `src/hscaffold/models/<domain>/`; `models` imports only `hscaffold.models` and `hscaffold.exceptions` and never logs.
- I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#operations): the four kinds and their entry-point groups (Proposed names, taken as written).
- the repository layout (docs/specs/03-technical/repository-layout.md)
- AGENT.md, sections Data and enums, Docstrings and Imports

Rules to follow:
- `@unique`
- the members listed under `Attributes:`
- `from __future__ import annotations` first, then the `# Standard library imports` group comment
- `group` derives the group from the value, so no table of groups is written
- British English and no em dash

The tests are `tests/models/registry/test_enums.py`, written by K01: make them pass, and do not change them.

Interface (the tests and the code meet on it): Module `hscaffold.models.registry.enums` (`src/hscaffold/models/registry/enums.py`). The package `src/hscaffold/models/registry/__init__.py` is empty.

```python
# Standard library imports
from enum import StrEnum, unique

@unique
class RegistryKind(StrEnum):
    LANGUAGE_PACK = "language_pack"
    GIT_HOST = "git_host"
    PM_TOOL = "pm_tool"
    AI_TOOL = "ai_tool"

    @property
    def group(self) -> str: ...  # returns f"hscaffold.{self.value}s"
```

- The members are declared in exactly this order, so `list(RegistryKind) == [RegistryKind.LANGUAGE_PACK, RegistryKind.GIT_HOST, RegistryKind.PM_TOOL, RegistryKind.AI_TOOL]` (the order of I-T01-03).
- `RegistryKind("git_host") is RegistryKind.GIT_HOST`. An unknown value raises Python's own `ValueError`.
- `group` values:
  - `RegistryKind.LANGUAGE_PACK.group == "hscaffold.language_packs"`
  - `RegistryKind.GIT_HOST.group == "hscaffold.git_hosts"`
  - `RegistryKind.PM_TOOL.group == "hscaffold.pm_tools"`
  - `RegistryKind.AI_TOOL.group == "hscaffold.ai_tools"`
- The class docstring lists the four members under `Attributes:`. `group` has its own Google docstring with `Returns:`.
- Tests: `tests/models/registry/test_enums.py`, one class `TestEnums`.
~~~~

### <a id="k09"></a>K09: SERegistryError family in registry/exceptions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K04](#k04) | [K12](#k12), [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/registry/exceptions/__init__.py`
- `src/hscaffold/registry/exceptions/registry_errors.py`

**Done when:** `uv run pytest tests/registry/exceptions/test_registry_errors.py -n 2` passes. `uv run pytest tests/conventions -n 2` passes. `uv run ruff check src/hscaffold/registry/exceptions` passes. `uv run ruff format --check src/hscaffold/registry/exceptions` passes. `uv run mypy src/hscaffold` passes.

**Brief:**

Create the registry's error family, `src/hscaffold/registry/exceptions/registry_errors.py`, and its package `__init__.py`, which re-exports the five classes through a sorted `__all__`, exactly as pinned.

Specifications:
- I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#errors): one family in `registry_errors.py`, exit 2 for an unknown name and 1 for a package that fails to import.
- REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
- D36 (docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md): the owner's notes in TICKET.md. Every error is built on T0.08's `SEError`, never another root, and the family lives in `src/hscaffold/registry/exceptions/`.
- AGENT.md, Exceptions and File shape: the family base first, then its subclasses, sorted by name.

Each class has a docstring in the pinned form. `SERegistryUnknownNameError` lists `EXIT_CODE` under `Attributes:`. The `__init__.py` has no group comments.

The tests are `tests/registry/exceptions/test_registry_errors.py`, written by K04: make them pass, and do not change them.

Interface (the tests and the code meet on it): Built on T0.08's roots in `hscaffold.exceptions`:
- `SEException(Exception)` with `__init__(self, cause: str, action: str)`, the attributes `cause` and `action` (stripped), the property `message` (`f"{cause}\n{action}"`) and the property `exit_code` (the class's `EXIT_CODE`)
- `SEError(SEException)`, with `EXIT_CODE = ExitCode.FAILURE`
- `ExitCode` in `hscaffold.exceptions.enums` (`FAILURE=1`, `SUCCESS=0`, `USAGE=2`)

Package `hscaffold.registry.exceptions`: `src/hscaffold/registry/exceptions/__init__.py` re-exports, through a sorted `__all__`, the classes of `src/hscaffold/registry/exceptions/registry_errors.py`, in this order in the file:
- `SERegistryError(SEError)`: `Base class for every error raised while finding or loading a pack or an adapter.` Its `EXIT_CODE` is inherited: `ExitCode.FAILURE`.
- `SERegistryContractError(SERegistryError)`: `Raised when a pack or an adapter fails the interface check of its kind.` (no interface version, an unsupported one, a missing operation, or a target that is not a class). Exit code `FAILURE`.
- `SERegistryDuplicateNameError(SERegistryError)`: `Raised when two packages register the same name for one kind.` Exit code `FAILURE`.
- `SERegistryImportError(SERegistryError)`: `Raised when a pack or an adapter fails to import.` Exit code `FAILURE`.
- `SERegistryUnknownNameError(SERegistryError)`: `Raised when a name is asked for and is not installed.` It declares `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE` (2).

All keep `SEException`'s constructor `(cause: str, action: str)`, and none adds a method.

`__all__ == ["SERegistryContractError", "SERegistryDuplicateNameError", "SERegistryError", "SERegistryImportError", "SERegistryUnknownNameError"]`.

Tests: `tests/registry/exceptions/test_registry_errors.py`, one class `TestRegistryErrors`.

### <a id="k10"></a>K10: RegistryEntry model and its exceptions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K08](#k08) | [K12](#k12), [K13](#k13), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/models/registry/entries/__init__.py`
- `src/hscaffold/models/registry/entries/entry.py`
- `src/hscaffold/models/registry/entries/exceptions/__init__.py`
- `src/hscaffold/models/registry/entries/exceptions/registry_entry_exceptions.py`

**Done when:** `uv run pytest tests/models/registry/entries/test_entry.py -n 2` passes. `uv run pytest tests/conventions -n 2` passes. `uv run ruff check src/hscaffold/models/registry/entries` passes. `uv run ruff format --check src/hscaffold/models/registry/entries` passes. `uv run mypy src/hscaffold` passes.

**Brief:**

~~~~text
Create the Pydantic model `RegistryEntry` in `src/hscaffold/models/registry/entries/entry.py`, with its exceptions in `entries/exceptions/registry_entry_exceptions.py`, re-exported by `entries/exceptions/__init__.py`, exactly as pinned.

Specifications:
- D37 (docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md):
  - Pydantic, never a dataclass
  - in `models/<domain>/<entity>/`
  - no `@classmethod`, validators included
  - imports only `pydantic`, `typing`, `hscaffold.models` and `hscaffold.exceptions`
  - never logs
- I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#data-exchanged): a name, a package, its version and the interface version.
- REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
- D36 (docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md): the owner's note on exceptions. A model's exceptions derive from `SEInvalidModelException` and sit beside the model.
- AGENT.md, Pydantic models, Exceptions, Messages and Docstrings

Use the `exception-and-log-messages` skill for every `raise`.

The rules:
- every field has `Field(description=...)` and its own `validate_<field>` with `mode="before"`
- reject `bool` where a str is expected
- strip strings and reject empty ones
- `extra="forbid"`, `frozen=True`

If two validators repeat the same stripping logic, write it once in a private helper of the class.

The tests are `tests/models/registry/entries/test_entry.py`, written by K02: make them pass, and do not change them.

Interface (the tests and the code meet on it): Built on:
- `hscaffold.models.registry.enums.RegistryKind(StrEnum)`, with members in this order: `LANGUAGE_PACK="language_pack"`, `GIT_HOST="git_host"`, `PM_TOOL="pm_tool"`, `AI_TOOL="ai_tool"`. Its property `group` returns `f"hscaffold.{value}s"`.
- T0.08's roots in `hscaffold.exceptions`: `SEException(Exception)` with `__init__(self, cause: str, action: str)`, the attributes `cause`, `action`, the property `message` (cause, a newline, then action) and the property `exit_code`; `SEError(SEException)`; `SEInvalidModelException(SEException)` with `EXIT_CODE = ExitCode.USAGE`. `ExitCode` is in `hscaffold.exceptions.enums` (`FAILURE=1`, `SUCCESS=0`, `USAGE=2`).

Module `hscaffold.models.registry.entries.entry` (`src/hscaffold/models/registry/entries/entry.py`, with an empty `src/hscaffold/models/registry/entries/__init__.py`):

```python
class RegistryEntry(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    kind: RegistryKind
    name: str
    target: str
    package: str
    package_version: str
    interface_version: Optional[str] = None
```

It is one installed entry point of one kind and, once described, the interface version its class speaks. Every field has `Field(description=...)` and its own `@field_validator("<field>", mode="before")` named `validate_<field>`, with no `@classmethod`. The field rules:
- `kind`: accepts a `RegistryKind` or its string value (`"git_host"`). Anything else, `None` included, raises `SERegistryEntryInvalidKind`.
- `name`: the entry point's name, the id used in `harness.yaml`. It is stripped. A non-str (bool and int included), `None`, or a string empty after stripping raises `SERegistryEntryInvalidName`.
- `target`: the entry point's value, `"module.path:ClassName"`. It is stripped and must hold exactly one `:` with a non-empty module part and a non-empty attribute part, both stripped. Otherwise, `None` and non-str included, it raises `SERegistryEntryInvalidTarget`.
- `package`: the name of the distribution that declares it. It must be a non-empty str once stripped, else `SERegistryEntryInvalidPackage`.
- `package_version`: that distribution's version. It must be a non-empty str once stripped, else `SERegistryEntryInvalidPackageVersion`.
- `interface_version`: the version the class declares; it is `None` until the entry is described. `None` stays `None`. A str is stripped and must not be empty. Anything else (bool and int included) raises `SERegistryEntryInvalidInterfaceVersion`.
- An unknown key, or a missing required field, raises `pydantic.ValidationError`.

Exceptions are in `src/hscaffold/models/registry/entries/exceptions/registry_entry_exceptions.py`, re-exported by `src/hscaffold/models/registry/entries/exceptions/__init__.py` through a sorted `__all__`. Import them from `hscaffold.models.registry.entries.exceptions`:
- `SEInvalidRegistryEntryException(SEInvalidModelException)` comes first in the file, with the docstring `Exception raised when an invalid RegistryEntry is provided.`
- Then these, sorted by name, each subclassing `SEInvalidRegistryEntryException`: `SERegistryEntryInvalidInterfaceVersion`, `SERegistryEntryInvalidKind`, `SERegistryEntryInvalidName`, `SERegistryEntryInvalidPackage`, `SERegistryEntryInvalidPackageVersion`, `SERegistryEntryInvalidTarget`.
- All keep `SEException`'s constructor `(cause: str, action: str)`. A field error's cause reads `Invalid <field>: {value!r}.` and its action starts with `Must be`. `exit_code` is `ExitCode.USAGE` (inherited).

The module imports only `pydantic`, `typing`, `hscaffold.models` and `hscaffold.exceptions`, and never logs.

Tests: `tests/models/registry/entries/test_entry.py`, one class `TestRegistryEntry`.
~~~~

### <a id="k11"></a>K11: RegistryContract model and its exceptions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K08](#k08) | [K13](#k13), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/models/registry/contracts/__init__.py`
- `src/hscaffold/models/registry/contracts/contract.py`
- `src/hscaffold/models/registry/contracts/exceptions/__init__.py`
- `src/hscaffold/models/registry/contracts/exceptions/registry_contract_exceptions.py`

**Done when:** `uv run pytest tests/models/registry/contracts/test_contract.py -n 2` passes. `uv run pytest tests/conventions -n 2` passes. `uv run ruff check src/hscaffold/models/registry/contracts` passes. `uv run ruff format --check src/hscaffold/models/registry/contracts` passes. `uv run mypy src/hscaffold` passes.

**Brief:**

~~~~text
Create the Pydantic model `RegistryContract` in `src/hscaffold/models/registry/contracts/contract.py`, with its exceptions in `contracts/exceptions/registry_contract_exceptions.py`, re-exported by `contracts/exceptions/__init__.py`, exactly as pinned.

Specifications:
- I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#versioning): each kind's interface has a version, and the engine supports the current one and the one before it.
  - The default `["1"]` is the Proposed example of I-T01-03, kept until the kinds' interfaces of P1 and P2 exist; record it in the class's `Notes:`.
- REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
- D37 (docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md): Pydantic, no `@classmethod`, imports only `hscaffold.models` and `hscaffold.exceptions`, never logs.
- D36 (docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md): the model exceptions derive from `SEInvalidModelException`.
- AGENT.md, Pydantic models, Exceptions and Messages

Use the `exception-and-log-messages` skill for every `raise`. Use a `default_factory` or a validator for the list defaults, never a shared mutable default. A constant goes in a `ClassVar` in `UPPER_CASE`.

The tests are `tests/models/registry/contracts/test_contract.py`, written by K03: make them pass, and do not change them.

Interface (the tests and the code meet on it): Built on:
- `hscaffold.models.registry.enums.RegistryKind(StrEnum)`, with members in this order: `LANGUAGE_PACK="language_pack"`, `GIT_HOST="git_host"`, `PM_TOOL="pm_tool"`, `AI_TOOL="ai_tool"`. Its property `group` returns `f"hscaffold.{value}s"`.
- T0.08's roots in `hscaffold.exceptions`: `SEException(Exception)` with `__init__(self, cause: str, action: str)`, the attributes `cause`, `action`, `message` and `exit_code`; `SEInvalidModelException(SEException)` with `EXIT_CODE = ExitCode.USAGE`. `ExitCode` is in `hscaffold.exceptions.enums` (`FAILURE=1`, `SUCCESS=0`, `USAGE=2`).

Module `hscaffold.models.registry.contracts.contract` (`src/hscaffold/models/registry/contracts/contract.py`, with an empty `src/hscaffold/models/registry/contracts/__init__.py`):

```python
class RegistryContract(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    kind: RegistryKind
    interface_versions: List[str]  # default ["1"]
    operations: List[str]          # default []
```

It is what the engine asks of every implementation of one kind. Every field has `Field(description=...)` and its own `@field_validator("<field>", mode="before")` named `validate_<field>`, with no `@classmethod`. The field rules:
- `kind`: required. Accepts a `RegistryKind` or its string value. Anything else, `None` included, raises `SERegistryContractInvalidKind`.
- `interface_versions`: the interface versions the engine speaks for that kind, the current one then the one before it. The default is `["1"]`, and `None` becomes `["1"]`. It must be a list (a str is refused) of str items, each stripped and non-empty, with no duplicates, and the list must not be empty. Otherwise it raises `SERegistryContractInvalidInterfaceVersions`.
- `operations`: the names of the methods an implementation must have. The default is `[]`, and `None` becomes `[]`. It must be a list (a str is refused) of str items, each stripped, non-empty and a valid Python identifier (`str.isidentifier()`), with no duplicates. Otherwise it raises `SERegistryContractInvalidOperations`.
- An unknown key, or a missing `kind`, raises `pydantic.ValidationError`.

Exceptions are in `src/hscaffold/models/registry/contracts/exceptions/registry_contract_exceptions.py`, re-exported by `src/hscaffold/models/registry/contracts/exceptions/__init__.py` through a sorted `__all__`. Import them from `hscaffold.models.registry.contracts.exceptions`:
- `SEInvalidRegistryContractException(SEInvalidModelException)` comes first, with the docstring `Exception raised when an invalid RegistryContract is provided.`
- Then these, sorted, each subclassing `SEInvalidRegistryContractException`: `SERegistryContractInvalidInterfaceVersions`, `SERegistryContractInvalidKind`, `SERegistryContractInvalidOperations`.
- All keep the constructor `(cause: str, action: str)`. The cause reads `Invalid <field>: {value!r}.` and the action starts with `Must be`. `exit_code` is `ExitCode.USAGE`.

The module imports only `pydantic`, `typing`, `hscaffold.models` and `hscaffold.exceptions`, and never logs.

Tests: `tests/models/registry/contracts/test_contract.py`, one class `TestRegistryContract`.
~~~~

### <a id="k12"></a>K12: EntryPointScanner: read the entry points of one kind

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K05](#k05), [K09](#k09), [K10](#k10) | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/registry/entry_point_scanner.py`

**Done when:** `uv run pytest tests/registry/test_entry_point_scanner.py -n 2` passes. `uv run pytest tests/conventions -n 2` passes. `uv run ruff check src/hscaffold/registry/entry_point_scanner.py` passes. `uv run ruff format --check src/hscaffold/registry/entry_point_scanner.py` passes. `uv run mypy src/hscaffold` passes.

**Brief:**

~~~~text
Create `EntryPointScanner` in `src/hscaffold/registry/entry_point_scanner.py`, exactly as part 1 of the pinned interface says. It reads the Python entry points of one kind's group from the installed distributions, through `importlib.metadata`, and imports nothing.

Specifications:
- REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md): first-party and third-party packages found through the same entry points, with no list of names in the engine.
- I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md):
  - Operations: the groups and `reload`'s duplicated-name error
  - Data exchanged: never import a pack before it is asked for
- D3 (docs/specs/06-decisions/product/d3-language-packs.md)
- D37 (docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md): `registry/` keeps the behaviour, and the models come from `hscaffold.models.registry`.
- NFR-MAINT-02 (docs/specs/05-non-functional/maintainability.md)
- AGENT.md, Logging, Messages, File shape and Docstrings

The rules:
- the logger is the last constructor argument, `self.logger = logger if logger else getLogger(__name__)`
- lazy log arguments
- `ERROR` just before the raise
- `DEBUG` for each entry found, `INFO` for what one scan found
- the two banners of 28 `#`
- private helpers start with `_`
- import exceptions from `hscaffold.registry.exceptions`
- no string literal of a pack or adapter name

Use the `exception-and-log-messages` skill.

Two equal distributions (the same `package` and `name`) found on two paths are not a duplicate. Python is 3.11 or newer: use `distributions(path=...)` and `Distribution.entry_points`.

The tests are `tests/registry/test_entry_point_scanner.py`, with its fixtures in `tests/registry/conftest.py` and `tests/registry/throw_away_package.py`, written by K05: make them pass, and do not change them.

Interface (the tests and the code meet on it): Built on:
- `RegistryKind` (`hscaffold.models.registry.enums`): a `StrEnum` with members in this order: `LANGUAGE_PACK="language_pack"`, `GIT_HOST="git_host"`, `PM_TOOL="pm_tool"`, `AI_TOOL="ai_tool"`. Its property `group` returns `f"hscaffold.{value}s"`, for example `"hscaffold.language_packs"`.
- `RegistryEntry` (`hscaffold.models.registry.entries.entry`): a frozen Pydantic model, `extra="forbid"`, with the fields `kind: RegistryKind`, `name: str`, `target: str` (`"module:Class"`), `package: str`, `package_version: str` and `interface_version: Optional[str] = None`.
- `RegistryContract` (`hscaffold.models.registry.contracts.contract`): a frozen Pydantic model with the fields `kind: RegistryKind`, `interface_versions: List[str] = ["1"]` and `operations: List[str] = []`.
- `ContractVerifier` (`hscaffold.registry.contract_verifier`): `VERSION_ATTRIBUTE: ClassVar[str] = "INTERFACE_VERSION"`; `__init__(self, logger: Optional[Logger] = None) -> None`; `verify(self, entry: RegistryEntry, implementation: type, contract: RegistryContract) -> str` returns the class's `INTERFACE_VERSION` and raises `SERegistryContractError` (no or non-str version, a version not in `contract.interface_versions`, a missing or non-callable operation).
- The errors of `hscaffold.registry.exceptions`: `SERegistryError(SEError)`, `SERegistryContractError`, `SERegistryDuplicateNameError`, `SERegistryImportError` and `SERegistryUnknownNameError` (`EXIT_CODE = ExitCode.USAGE`, 2; the others `ExitCode.FAILURE`, 1). All have `SEException`'s constructor `(cause: str, action: str)` and its `cause`, `action`, `message` and `exit_code`.

1. Module `hscaffold.registry.entry_point_scanner` (`src/hscaffold/registry/entry_point_scanner.py`):

```python
class EntryPointScanner:
    def __init__(self, paths: Optional[List[str]] = None, logger: Optional[Logger] = None) -> None: ...
    def scan(self, kind: RegistryKind) -> List[RegistryEntry]: ...
```

- `paths` are the folders searched for installed distributions. `None` means `sys.path`, the default of `importlib.metadata.distributions()`.
- `scan` returns one `RegistryEntry` per entry point of the group `kind.group`, from every distribution of `importlib.metadata.distributions(path=paths)` (or `distributions()` when `paths` is `None`). Each entry has:
  - `kind`
  - `name` = the entry point's name
  - `target` = the entry point's value
  - `package` = the distribution's `Name` metadata
  - `package_version` = the distribution's version
  - `interface_version=None`
- The entries are sorted by name. `scan` never imports a target (`EntryPoint.load` is never called).
- The same package declaring the same name twice (one distribution found on two paths) yields one entry.
- Two different packages declaring the same name in the group raise `SERegistryDuplicateNameError`, whose `cause` holds the name, the kind's value and both package names.

2. Module `hscaffold.registry.registry` (`src/hscaffold/registry/registry.py`):

```python
class Registry:
    def __init__(self, contracts: Optional[List[RegistryContract]] = None, scanner: Optional[EntryPointScanner] = None, verifier: Optional[ContractVerifier] = None, logger: Optional[Logger] = None) -> None: ...
    def kinds(self) -> List[RegistryKind]: ...
    def names(self, kind: RegistryKind) -> List[str]: ...
    def get(self, kind: RegistryKind, name: str) -> type: ...
    def describe(self, kind: RegistryKind, name: str) -> RegistryEntry: ...
    def check(self, kind: RegistryKind, name: str) -> str: ...
    def reload(self) -> None: ...
```

The constructor:
- `contracts`: a kind with no contract given gets `RegistryContract(kind=kind)`, so `None` means one default contract per kind.
- `scanner`: `None` means `EntryPointScanner()`.
- `verifier`: `None` means `ContractVerifier()`.
- It reads nothing. Entry points are read at the first call that needs them, and again on each `reload()`.

The methods:
- `kinds()`: returns `list(RegistryKind)`.
- `names(kind)`: the installed names of the kind, sorted, or `[]`. It imports nothing.
- `get(kind, name)`:
  - It loads the entry's target with `importlib.metadata.EntryPoint(name=entry.name, value=entry.target, group=kind.group).load()`, checks it with `verifier.verify(entry, loaded, contract_of_kind)`, and returns the class.
  - A name not installed for the kind raises `SERegistryUnknownNameError`. Its `cause` holds the name, the kind's value and every installed name of the kind, or says that none is installed.
  - Any exception raised while importing the target is re-raised as `SERegistryImportError` (raised `from` the error). Its `cause` holds the package name and the error's type and message.
  - A loaded object that is not a class raises `SERegistryContractError`, which names it.
  - The errors of `verify` propagate.
  - A package that fails to load never affects `names()` or `get()` of another name.
- `describe(kind, name)`: returns the scanned entry with `interface_version` set to the version `verify` returned. It raises as `get`.
- `check(kind, name)`: returns the interface version the class speaks, as `verify` returned it. It raises as `get`.
- `reload()`: reads the entry points of every kind again through `scanner.scan`. It raises `SERegistryDuplicateNameError` from the scanner. The first `names`, `get`, `describe` or `check` reads them the same way, so it raises the same error.

3. Test fixtures, in the test-writer's own files:
- `tests/registry/throw_away_package.py`:

```python
class ThrowAwayPackage:
    def __init__(self, site: Path, package: str, version: str = "1.0.0") -> None: ...
    def declare(self, group: str, name: str, target: str) -> ThrowAwayPackage: ...  # one entry point line
    def module(self, module: str, source: str) -> ThrowAwayPackage: ...  # writes <site>/<module>.py
    def install(self) -> None: ...  # writes <site>/<package with - as _>-<version>.dist-info/{METADATA,entry_points.txt}, then importlib.invalidate_caches()
```

- `tests/registry/conftest.py`:
  - fixture `site(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]`: an empty folder put first on `sys.path` with `monkeypatch.syspath_prepend`. At teardown, the modules loaded from it are removed from `sys.modules`.
  - fixture `install_package(site: Path) -> Callable[[str], ThrowAwayPackage]`: returns a function that builds `ThrowAwayPackage(site, package)` from a package name.
- An implementation class declares `INTERFACE_VERSION = "1"` as a class attribute.

Tests: `tests/registry/test_entry_point_scanner.py` (class `TestEntryPointScanner`) and `tests/registry/test_registry.py` (class `TestRegistry`).
~~~~

### <a id="k13"></a>K13: ContractVerifier: interface version and operations check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K06](#k06), [K09](#k09), [K10](#k10), [K11](#k11) | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/registry/contract_verifier.py`

**Done when:** `uv run pytest tests/registry/test_contract_verifier.py -n 2` passes. `uv run pytest tests/conventions -n 2` passes. `uv run ruff check src/hscaffold/registry/contract_verifier.py` passes. `uv run ruff format --check src/hscaffold/registry/contract_verifier.py` passes. `uv run mypy src/hscaffold` passes.

**Brief:**

~~~~text
Create `ContractVerifier` in `src/hscaffold/registry/contract_verifier.py`, exactly as pinned. It checks a loaded pack or adapter class against its kind's `RegistryContract`:
- its `INTERFACE_VERSION` is a str the engine speaks
- every required operation is a callable attribute

The method is named `verify`, not `check`, because `Registry.check` lives in the same layer: classes of one layer that share a public method name share a base class (AGENT.md, File shape).

Specifications:
- I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#versioning): the engine supports the current interface version and the one before it. One on an unsupported version is refused with the versions it needs and the ones the engine speaks, and never half loaded. `check` names the missing operation.
- REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md): criterion 5
- ticket acceptance criterion 4 (docs/tickets/T0.07/TICKET.md)
- D36 (docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md): the owner's notes, errors on T0.08's roots, banners, the logger never passed
- D37 (docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)
- AGENT.md, Logging, Messages and Docstrings

Use the `exception-and-log-messages` skill. The cause and action follow REQ-T09-06's form, cited by I-T01-03: the cause names the file, value or tool, and the action says what to do, for example to install a version of the package that speaks one of the listed versions.

The tests are `tests/registry/test_contract_verifier.py`, written by K06: make them pass, and do not change them.

Interface (the tests and the code meet on it): Built on:
- `RegistryKind` (`hscaffold.models.registry.enums`): a `StrEnum` with `LANGUAGE_PACK="language_pack"`, `GIT_HOST="git_host"`, `PM_TOOL="pm_tool"` and `AI_TOOL="ai_tool"`. Its property `group` returns `f"hscaffold.{value}s"`.
- `RegistryEntry` (`hscaffold.models.registry.entries.entry`): a frozen Pydantic model with the fields `kind: RegistryKind`, `name: str`, `target: str` (`"module:Class"`), `package: str`, `package_version: str` and `interface_version: Optional[str] = None`.
- `RegistryContract` (`hscaffold.models.registry.contracts.contract`): a frozen Pydantic model with the fields `kind: RegistryKind`, `interface_versions: List[str] = ["1"]` and `operations: List[str] = []`.
- `SERegistryContractError(SERegistryError)` of `hscaffold.registry.exceptions` (`SERegistryError(SEError)`), with `SEException`'s constructor `(cause: str, action: str)` and its `cause`, `action`, `message` and `exit_code` (`ExitCode.FAILURE`).

Module `hscaffold.registry.contract_verifier` (`src/hscaffold/registry/contract_verifier.py`):

```python
class ContractVerifier:
    VERSION_ATTRIBUTE: ClassVar[str] = "INTERFACE_VERSION"
    def __init__(self, logger: Optional[Logger] = None) -> None: ...
    def verify(self, entry: RegistryEntry, implementation: type, contract: RegistryContract) -> str: ...
```

It checks a loaded class against the contract of its kind:
- `VERSION_ATTRIBUTE` names the class attribute in which an implementation declares the interface version it speaks, a str such as `"1"`.
- `verify` returns the implementation's `INTERFACE_VERSION` when it is a str in `contract.interface_versions` and every name of `contract.operations` is a callable attribute of the class.
- It raises `SERegistryContractError` in three cases:
  - The class has no `INTERFACE_VERSION`, or it is not a str. The `cause` holds `entry.name`, `entry.package` and every version of `contract.interface_versions`.
  - The version is not in `contract.interface_versions`. The `cause` holds `entry.name`, `entry.package`, the version the class needs (its `INTERFACE_VERSION`) and every version the engine speaks.
  - An operation is missing or not callable. The `cause` holds the operation's name (the first such one, in the contract's order), `entry.name` and `entry.package`.
- It logs at `ERROR` just before each raise, and at `DEBUG` or `INFO` what it checked.

Tests: `tests/registry/test_contract_verifier.py`, one class `TestContractVerifier`.
~~~~

### <a id="k14"></a>K14: Registry: kinds, names, get, describe, check and reload

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K05](#k05), [K07](#k07), [K12](#k12), [K13](#k13) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/registry/registry.py`

**Done when:** `uv run pytest tests/registry tests/models/registry -n 2` passes. `uv run pytest tests/conventions -n 2` passes. `uv run ruff check src/hscaffold/registry` passes. `uv run ruff format --check src/hscaffold/registry/registry.py` passes. `uv run mypy src/hscaffold` passes.

**Brief:**

~~~~text
Create the `Registry` facade in `src/hscaffold/registry/registry.py`, exactly as part 2 of the pinned interface says. It is built on `EntryPointScanner` (K12) and `ContractVerifier` (K13), which exist already: do not change them. If one of them blocks you, report it in `blocked_by` (TKT-19).

Specifications:
- REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md): criteria 1, 2, 5 and 6, and the Measure, no list of names in the engine.
- I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md): Operations, Data exchanged (never import before asked, a broken package does not break the others), Errors (exit 2 for an unknown name, 1 for a failed import) and Versioning.
- D3 (docs/specs/06-decisions/product/d3-language-packs.md)
- D36 (docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md): the owner's notes. The registry runs nothing, so it is no runnable. Errors are on T0.08's roots, and `src/` never passes a logger when it creates a class: `EntryPointScanner()`, `ContractVerifier()`.
- D37 (docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)
- NFR-MAINT-02 (docs/specs/05-non-functional/maintainability.md)
- NFR-PERF-01 (docs/specs/05-non-functional/performance.md#measure): listing imports nothing, so it stays fast
- the ticket's acceptance criteria 1 to 4 (docs/tickets/T0.07/TICKET.md)
- AGENT.md, Logging, Messages, Exceptions, File shape and Docstrings

Wrapping any failure of a third-party import is the one place where `except Exception as error` is allowed. Explain it under `Notes:`, log `type(error).__name__` at `ERROR`, and raise `SERegistryImportError(...) from error`. Use the `exception-and-log-messages` skill.

The file holds no string literal of a pack or adapter name: `tests/registry/test_name_list.py` (K07) checks this.

The tests are `tests/registry/test_registry.py` (K05) and `tests/registry/test_name_list.py` (K07): make them pass, and do not change them.

Interface (the tests and the code meet on it): Built on:
- `RegistryKind` (`hscaffold.models.registry.enums`): a `StrEnum` with members in this order: `LANGUAGE_PACK="language_pack"`, `GIT_HOST="git_host"`, `PM_TOOL="pm_tool"`, `AI_TOOL="ai_tool"`. Its property `group` returns `f"hscaffold.{value}s"`, for example `"hscaffold.language_packs"`.
- `RegistryEntry` (`hscaffold.models.registry.entries.entry`): a frozen Pydantic model, `extra="forbid"`, with the fields `kind: RegistryKind`, `name: str`, `target: str` (`"module:Class"`), `package: str`, `package_version: str` and `interface_version: Optional[str] = None`.
- `RegistryContract` (`hscaffold.models.registry.contracts.contract`): a frozen Pydantic model with the fields `kind: RegistryKind`, `interface_versions: List[str] = ["1"]` and `operations: List[str] = []`.
- `ContractVerifier` (`hscaffold.registry.contract_verifier`): `VERSION_ATTRIBUTE: ClassVar[str] = "INTERFACE_VERSION"`; `__init__(self, logger: Optional[Logger] = None) -> None`; `verify(self, entry: RegistryEntry, implementation: type, contract: RegistryContract) -> str` returns the class's `INTERFACE_VERSION` and raises `SERegistryContractError` (no or non-str version, a version not in `contract.interface_versions`, a missing or non-callable operation).
- The errors of `hscaffold.registry.exceptions`: `SERegistryError(SEError)`, `SERegistryContractError`, `SERegistryDuplicateNameError`, `SERegistryImportError` and `SERegistryUnknownNameError` (`EXIT_CODE = ExitCode.USAGE`, 2; the others `ExitCode.FAILURE`, 1). All have `SEException`'s constructor `(cause: str, action: str)` and its `cause`, `action`, `message` and `exit_code`.

1. Module `hscaffold.registry.entry_point_scanner` (`src/hscaffold/registry/entry_point_scanner.py`):

```python
class EntryPointScanner:
    def __init__(self, paths: Optional[List[str]] = None, logger: Optional[Logger] = None) -> None: ...
    def scan(self, kind: RegistryKind) -> List[RegistryEntry]: ...
```

- `paths` are the folders searched for installed distributions. `None` means `sys.path`, the default of `importlib.metadata.distributions()`.
- `scan` returns one `RegistryEntry` per entry point of the group `kind.group`, from every distribution of `importlib.metadata.distributions(path=paths)` (or `distributions()` when `paths` is `None`). Each entry has:
  - `kind`
  - `name` = the entry point's name
  - `target` = the entry point's value
  - `package` = the distribution's `Name` metadata
  - `package_version` = the distribution's version
  - `interface_version=None`
- The entries are sorted by name. `scan` never imports a target (`EntryPoint.load` is never called).
- The same package declaring the same name twice (one distribution found on two paths) yields one entry.
- Two different packages declaring the same name in the group raise `SERegistryDuplicateNameError`, whose `cause` holds the name, the kind's value and both package names.

2. Module `hscaffold.registry.registry` (`src/hscaffold/registry/registry.py`):

```python
class Registry:
    def __init__(self, contracts: Optional[List[RegistryContract]] = None, scanner: Optional[EntryPointScanner] = None, verifier: Optional[ContractVerifier] = None, logger: Optional[Logger] = None) -> None: ...
    def kinds(self) -> List[RegistryKind]: ...
    def names(self, kind: RegistryKind) -> List[str]: ...
    def get(self, kind: RegistryKind, name: str) -> type: ...
    def describe(self, kind: RegistryKind, name: str) -> RegistryEntry: ...
    def check(self, kind: RegistryKind, name: str) -> str: ...
    def reload(self) -> None: ...
```

The constructor:
- `contracts`: a kind with no contract given gets `RegistryContract(kind=kind)`, so `None` means one default contract per kind.
- `scanner`: `None` means `EntryPointScanner()`.
- `verifier`: `None` means `ContractVerifier()`.
- It reads nothing. Entry points are read at the first call that needs them, and again on each `reload()`.

The methods:
- `kinds()`: returns `list(RegistryKind)`.
- `names(kind)`: the installed names of the kind, sorted, or `[]`. It imports nothing.
- `get(kind, name)`:
  - It loads the entry's target with `importlib.metadata.EntryPoint(name=entry.name, value=entry.target, group=kind.group).load()`, checks it with `verifier.verify(entry, loaded, contract_of_kind)`, and returns the class.
  - A name not installed for the kind raises `SERegistryUnknownNameError`. Its `cause` holds the name, the kind's value and every installed name of the kind, or says that none is installed.
  - Any exception raised while importing the target is re-raised as `SERegistryImportError` (raised `from` the error). Its `cause` holds the package name and the error's type and message.
  - A loaded object that is not a class raises `SERegistryContractError`, which names it.
  - The errors of `verify` propagate.
  - A package that fails to load never affects `names()` or `get()` of another name.
- `describe(kind, name)`: returns the scanned entry with `interface_version` set to the version `verify` returned. It raises as `get`.
- `check(kind, name)`: returns the interface version the class speaks, as `verify` returned it. It raises as `get`.
- `reload()`: reads the entry points of every kind again through `scanner.scan`. It raises `SERegistryDuplicateNameError` from the scanner. The first `names`, `get`, `describe` or `check` reads them the same way, so it raises the same error.

3. Test fixtures, in the test-writer's own files:
- `tests/registry/throw_away_package.py`:

```python
class ThrowAwayPackage:
    def __init__(self, site: Path, package: str, version: str = "1.0.0") -> None: ...
    def declare(self, group: str, name: str, target: str) -> ThrowAwayPackage: ...  # one entry point line
    def module(self, module: str, source: str) -> ThrowAwayPackage: ...  # writes <site>/<module>.py
    def install(self) -> None: ...  # writes <site>/<package with - as _>-<version>.dist-info/{METADATA,entry_points.txt}, then importlib.invalidate_caches()
```

- `tests/registry/conftest.py`:
  - fixture `site(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]`: an empty folder put first on `sys.path` with `monkeypatch.syspath_prepend`. At teardown, the modules loaded from it are removed from `sys.modules`.
  - fixture `install_package(site: Path) -> Callable[[str], ThrowAwayPackage]`: returns a function that builds `ThrowAwayPackage(site, package)` from a package name.
- An implementation class declares `INTERFACE_VERSION = "1"` as a class attribute.

Tests: `tests/registry/test_entry_point_scanner.py` (class `TestEntryPointScanner`) and `tests/registry/test_registry.py` (class `TestRegistry`).
~~~~

### <a id="k15"></a>K15: READMEs and graphs of registry/ and models/

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K10](#k10), [K11](#k11), [K14](#k14) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/registry/README.md`
- `src/hscaffold/registry/.graphify/graph.svg`
- `src/hscaffold/registry/.graphify/GRAPH_REPORT.md`
- `src/hscaffold/models/README.md`
- `src/hscaffold/models/.graphify/graph.svg`
- `src/hscaffold/models/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/registry` prints nothing. `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/models` prints nothing.

**Brief:**

Rewrite `src/hscaffold/registry/README.md` and update `src/hscaffold/models/README.md` in the shape of the root README, using the `readme` skill (`.claude/skills/readme/`, TKT-29). Then draw each folder's graph:
- `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/registry`
- `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/models`

Leave alone `src/hscaffold/README.md`, a container folder's README: `ticket_tree.py integrate` redraws it.

The registry README says what the registry is and how it works:
- the four kinds and their entry-point groups `hscaffold.<kind>s`
- the throw-away/third-party path, identical to the first-party one: a package declares `[project.entry-points."hscaffold.language_packs"] <name> = "module:Class"` in its `pyproject.toml`, is installed beside the engine, and is found by the next command
- an implementation declares `INTERFACE_VERSION`
- the lazy loading: listing imports nothing
- the contract check and its supported versions
- the four errors and their exit codes (2 for an unknown name, 1 otherwise)
- a Mermaid diagram of `Registry` → `EntryPointScanner` / `ContractVerifier` → the models
- its structure: `entry_point_scanner.py`, `contract_verifier.py`, `registry.py`, `exceptions/`
- its tests: `tests/registry/`, with the throw-away package written as a dist-info on `sys.path`

State the Proposed items as Proposed, as I-T01-03 does: the kind names, the groups, the error names, the interface version `"1"` and the under 1 second target. Write that no first-party pack or adapter declares an entry point yet: they come in P1 and P2.

In the models README, add `models/registry/`: `RegistryKind` in `enums.py`, `RegistryEntry` in `entries/`, `RegistryContract` in `contracts/`, each with its model exceptions.

Link, by their IDs, as relative links:
- REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
- I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)
- D3 (docs/specs/06-decisions/product/d3-language-packs.md)
- D36 (docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md)
- D37 (docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)
- the repository layout (docs/specs/03-technical/repository-layout.md)
- NFR-MAINT-02 (docs/specs/05-non-functional/maintainability.md)
- NFR-PERF-01 (docs/specs/05-non-functional/performance.md)

Write in plain British English, with no em dash. Describe only what the code and the specifications say.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of RegistryKind, the kinds of the registry",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/models/registry/test_enums.py"
    ],
    "brief": "Write the tests of the enum `RegistryKind` in `tests/models/registry/test_enums.py`. Use one class, `TestEnums`. The code does not exist yet: write the tests against the pinned interface only.\n\nSpecifications:\n- the kinds and their entry-point groups of I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#operations)\n- REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)\n- D37 (docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md): enums live in the models package\n- AGENT.md, sections Tests and Data and enums\n\nTest the following:\n- the four members and their values\n- the order of `list(RegistryKind)`\n- building a member from its value\n- an unknown value raises `ValueError`\n- the class carries `@unique`: each value maps to exactly one member, and the class has no aliases\n- `group` for each kind; use `pytest.mark.parametrize`\n\nName the tests as sentences. Follow every rule of `tests/conventions/`, which also scans tests:\n- `from __future__ import annotations` first\n- every signature annotated\n- `Optional`/`List` from `typing`, never `|`, `Any` or `object`\n- no `__init__.py`\n\nInterface (the tests and the code meet on it): Module `hscaffold.models.registry.enums` (`src/hscaffold/models/registry/enums.py`). The package `src/hscaffold/models/registry/__init__.py` is empty.\n\n```python\n# Standard library imports\nfrom enum import StrEnum, unique\n\n@unique\nclass RegistryKind(StrEnum):\n    LANGUAGE_PACK = \"language_pack\"\n    GIT_HOST = \"git_host\"\n    PM_TOOL = \"pm_tool\"\n    AI_TOOL = \"ai_tool\"\n\n    @property\n    def group(self) -> str: ...  # returns f\"hscaffold.{self.value}s\"\n```\n\n- The members are declared in exactly this order, so `list(RegistryKind) == [RegistryKind.LANGUAGE_PACK, RegistryKind.GIT_HOST, RegistryKind.PM_TOOL, RegistryKind.AI_TOOL]` (the order of I-T01-03).\n- `RegistryKind(\"git_host\") is RegistryKind.GIT_HOST`. An unknown value raises Python's own `ValueError`.\n- `group` values:\n  - `RegistryKind.LANGUAGE_PACK.group == \"hscaffold.language_packs\"`\n  - `RegistryKind.GIT_HOST.group == \"hscaffold.git_hosts\"`\n  - `RegistryKind.PM_TOOL.group == \"hscaffold.pm_tools\"`\n  - `RegistryKind.AI_TOOL.group == \"hscaffold.ai_tools\"`\n- The class docstring lists the four members under `Attributes:`. `group` has its own Google docstring with `Returns:`.\n- Tests: `tests/models/registry/test_enums.py`, one class `TestEnums`.",
    "done_when": "`uv run pytest --collect-only -q tests/models/registry/test_enums.py` collects. The only error allowed is the import of `hscaffold.models.registry.enums`, which is not written yet; report it. `uv run ruff check tests/models/registry/test_enums.py` passes. `uv run ruff format --check tests/models/registry/test_enums.py` passes.",
    "interface": "Module `hscaffold.models.registry.enums` (`src/hscaffold/models/registry/enums.py`). The package `src/hscaffold/models/registry/__init__.py` is empty.\n\n```python\n# Standard library imports\nfrom enum import StrEnum, unique\n\n@unique\nclass RegistryKind(StrEnum):\n    LANGUAGE_PACK = \"language_pack\"\n    GIT_HOST = \"git_host\"\n    PM_TOOL = \"pm_tool\"\n    AI_TOOL = \"ai_tool\"\n\n    @property\n    def group(self) -> str: ...  # returns f\"hscaffold.{self.value}s\"\n```\n\n- The members are declared in exactly this order, so `list(RegistryKind) == [RegistryKind.LANGUAGE_PACK, RegistryKind.GIT_HOST, RegistryKind.PM_TOOL, RegistryKind.AI_TOOL]` (the order of I-T01-03).\n- `RegistryKind(\"git_host\") is RegistryKind.GIT_HOST`. An unknown value raises Python's own `ValueError`.\n- `group` values:\n  - `RegistryKind.LANGUAGE_PACK.group == \"hscaffold.language_packs\"`\n  - `RegistryKind.GIT_HOST.group == \"hscaffold.git_hosts\"`\n  - `RegistryKind.PM_TOOL.group == \"hscaffold.pm_tools\"`\n  - `RegistryKind.AI_TOOL.group == \"hscaffold.ai_tools\"`\n- The class docstring lists the four members under `Attributes:`. `group` has its own Google docstring with `Returns:`.\n- Tests: `tests/models/registry/test_enums.py`, one class `TestEnums`.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the RegistryEntry model",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/models/registry/entries/test_entry.py"
    ],
    "brief": "Write the tests of the Pydantic model `RegistryEntry` in `tests/models/registry/entries/test_entry.py`. Use one class, `TestRegistryEntry`. The code does not exist yet: write against the pinned interface only.\n\nSpecifications:\n- I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#data-exchanged): an installed class is described by its name, package, package version and interface version.\n- REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)\n- D37 (docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)\n- AGENT.md, sections Pydantic models, Exceptions and Tests\n\nWrite the six tests every model has:\n- `test_defaults`: `interface_version` is `None` when left out. Leaving out any required field raises `pydantic.ValidationError`; parametrize this.\n- `test_full_valid_construction`: also covers kind given as a string, and stripping.\n- `test_none_becomes_the_default`: `interface_version=None` gives `None`. `None` for a required field raises its own field exception.\n- `test_rejects_bad_values`: parametrize field, value and the specific exception. Cover each case of the interface:\n  - a bool and an int where a str is expected\n  - empty or blank strings\n  - a target with no `:`, two `:` or an empty side\n  - an unknown kind\n- `test_rejects_unknown_keys`: `pydantic.ValidationError`.\n- `test_round_trip`: `model_dump()` then `RegistryEntry(**dump)` gives an equal model. Also check that the model is frozen.\n\nAlso assert that every field exception subclasses `SEInvalidRegistryEntryException`, which subclasses `SEInvalidModelException`, and that its `exit_code` is `ExitCode.USAGE`.\n\nUse `pytest.raises` with the specific exception. No `unittest.mock`. Name the tests as sentences. Follow the rules of `tests/conventions/`, which scans tests too:\n- future import first\n- annotations\n- no `|`, `Any` or `object`\n- one class per file\n- no `__init__.py`\n\nInterface (the tests and the code meet on it): Built on:\n- `hscaffold.models.registry.enums.RegistryKind(StrEnum)`, with members in this order: `LANGUAGE_PACK=\"language_pack\"`, `GIT_HOST=\"git_host\"`, `PM_TOOL=\"pm_tool\"`, `AI_TOOL=\"ai_tool\"`. Its property `group` returns `f\"hscaffold.{value}s\"`.\n- T0.08's roots in `hscaffold.exceptions`: `SEException(Exception)` with `__init__(self, cause: str, action: str)`, the attributes `cause`, `action`, the property `message` (cause, a newline, then action) and the property `exit_code`; `SEError(SEException)`; `SEInvalidModelException(SEException)` with `EXIT_CODE = ExitCode.USAGE`. `ExitCode` is in `hscaffold.exceptions.enums` (`FAILURE=1`, `SUCCESS=0`, `USAGE=2`).\n\nModule `hscaffold.models.registry.entries.entry` (`src/hscaffold/models/registry/entries/entry.py`, with an empty `src/hscaffold/models/registry/entries/__init__.py`):\n\n```python\nclass RegistryEntry(BaseModel):\n    model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    kind: RegistryKind\n    name: str\n    target: str\n    package: str\n    package_version: str\n    interface_version: Optional[str] = None\n```\n\nIt is one installed entry point of one kind and, once described, the interface version its class speaks. Every field has `Field(description=...)` and its own `@field_validator(\"<field>\", mode=\"before\")` named `validate_<field>`, with no `@classmethod`. The field rules:\n- `kind`: accepts a `RegistryKind` or its string value (`\"git_host\"`). Anything else, `None` included, raises `SERegistryEntryInvalidKind`.\n- `name`: the entry point's name, the id used in `harness.yaml`. It is stripped. A non-str (bool and int included), `None`, or a string empty after stripping raises `SERegistryEntryInvalidName`.\n- `target`: the entry point's value, `\"module.path:ClassName\"`. It is stripped and must hold exactly one `:` with a non-empty module part and a non-empty attribute part, both stripped. Otherwise, `None` and non-str included, it raises `SERegistryEntryInvalidTarget`.\n- `package`: the name of the distribution that declares it. It must be a non-empty str once stripped, else `SERegistryEntryInvalidPackage`.\n- `package_version`: that distribution's version. It must be a non-empty str once stripped, else `SERegistryEntryInvalidPackageVersion`.\n- `interface_version`: the version the class declares; it is `None` until the entry is described. `None` stays `None`. A str is stripped and must not be empty. Anything else (bool and int included) raises `SERegistryEntryInvalidInterfaceVersion`.\n- An unknown key, or a missing required field, raises `pydantic.ValidationError`.\n\nExceptions are in `src/hscaffold/models/registry/entries/exceptions/registry_entry_exceptions.py`, re-exported by `src/hscaffold/models/registry/entries/exceptions/__init__.py` through a sorted `__all__`. Import them from `hscaffold.models.registry.entries.exceptions`:\n- `SEInvalidRegistryEntryException(SEInvalidModelException)` comes first in the file, with the docstring `Exception raised when an invalid RegistryEntry is provided.`\n- Then these, sorted by name, each subclassing `SEInvalidRegistryEntryException`: `SERegistryEntryInvalidInterfaceVersion`, `SERegistryEntryInvalidKind`, `SERegistryEntryInvalidName`, `SERegistryEntryInvalidPackage`, `SERegistryEntryInvalidPackageVersion`, `SERegistryEntryInvalidTarget`.\n- All keep `SEException`'s constructor `(cause: str, action: str)`. A field error's cause reads `Invalid <field>: {value!r}.` and its action starts with `Must be`. `exit_code` is `ExitCode.USAGE` (inherited).\n\nThe module imports only `pydantic`, `typing`, `hscaffold.models` and `hscaffold.exceptions`, and never logs.\n\nTests: `tests/models/registry/entries/test_entry.py`, one class `TestRegistryEntry`.",
    "done_when": "`uv run pytest --collect-only -q tests/models/registry/entries/test_entry.py` collects. The only error allowed is the import of `hscaffold.models.registry.entries...` or `hscaffold.models.registry.enums`, not written yet; report it. `uv run ruff check tests/models/registry/entries/test_entry.py` passes. `uv run ruff format --check tests/models/registry/entries/test_entry.py` passes.",
    "interface": "Built on:\n- `hscaffold.models.registry.enums.RegistryKind(StrEnum)`, with members in this order: `LANGUAGE_PACK=\"language_pack\"`, `GIT_HOST=\"git_host\"`, `PM_TOOL=\"pm_tool\"`, `AI_TOOL=\"ai_tool\"`. Its property `group` returns `f\"hscaffold.{value}s\"`.\n- T0.08's roots in `hscaffold.exceptions`: `SEException(Exception)` with `__init__(self, cause: str, action: str)`, the attributes `cause`, `action`, the property `message` (cause, a newline, then action) and the property `exit_code`; `SEError(SEException)`; `SEInvalidModelException(SEException)` with `EXIT_CODE = ExitCode.USAGE`. `ExitCode` is in `hscaffold.exceptions.enums` (`FAILURE=1`, `SUCCESS=0`, `USAGE=2`).\n\nModule `hscaffold.models.registry.entries.entry` (`src/hscaffold/models/registry/entries/entry.py`, with an empty `src/hscaffold/models/registry/entries/__init__.py`):\n\n```python\nclass RegistryEntry(BaseModel):\n    model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    kind: RegistryKind\n    name: str\n    target: str\n    package: str\n    package_version: str\n    interface_version: Optional[str] = None\n```\n\nIt is one installed entry point of one kind and, once described, the interface version its class speaks. Every field has `Field(description=...)` and its own `@field_validator(\"<field>\", mode=\"before\")` named `validate_<field>`, with no `@classmethod`. The field rules:\n- `kind`: accepts a `RegistryKind` or its string value (`\"git_host\"`). Anything else, `None` included, raises `SERegistryEntryInvalidKind`.\n- `name`: the entry point's name, the id used in `harness.yaml`. It is stripped. A non-str (bool and int included), `None`, or a string empty after stripping raises `SERegistryEntryInvalidName`.\n- `target`: the entry point's value, `\"module.path:ClassName\"`. It is stripped and must hold exactly one `:` with a non-empty module part and a non-empty attribute part, both stripped. Otherwise, `None` and non-str included, it raises `SERegistryEntryInvalidTarget`.\n- `package`: the name of the distribution that declares it. It must be a non-empty str once stripped, else `SERegistryEntryInvalidPackage`.\n- `package_version`: that distribution's version. It must be a non-empty str once stripped, else `SERegistryEntryInvalidPackageVersion`.\n- `interface_version`: the version the class declares; it is `None` until the entry is described. `None` stays `None`. A str is stripped and must not be empty. Anything else (bool and int included) raises `SERegistryEntryInvalidInterfaceVersion`.\n- An unknown key, or a missing required field, raises `pydantic.ValidationError`.\n\nExceptions are in `src/hscaffold/models/registry/entries/exceptions/registry_entry_exceptions.py`, re-exported by `src/hscaffold/models/registry/entries/exceptions/__init__.py` through a sorted `__all__`. Import them from `hscaffold.models.registry.entries.exceptions`:\n- `SEInvalidRegistryEntryException(SEInvalidModelException)` comes first in the file, with the docstring `Exception raised when an invalid RegistryEntry is provided.`\n- Then these, sorted by name, each subclassing `SEInvalidRegistryEntryException`: `SERegistryEntryInvalidInterfaceVersion`, `SERegistryEntryInvalidKind`, `SERegistryEntryInvalidName`, `SERegistryEntryInvalidPackage`, `SERegistryEntryInvalidPackageVersion`, `SERegistryEntryInvalidTarget`.\n- All keep `SEException`'s constructor `(cause: str, action: str)`. A field error's cause reads `Invalid <field>: {value!r}.` and its action starts with `Must be`. `exit_code` is `ExitCode.USAGE` (inherited).\n\nThe module imports only `pydantic`, `typing`, `hscaffold.models` and `hscaffold.exceptions`, and never logs.\n\nTests: `tests/models/registry/entries/test_entry.py`, one class `TestRegistryEntry`.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the RegistryContract model",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/models/registry/contracts/test_contract.py"
    ],
    "brief": "Write the tests of the Pydantic model `RegistryContract` in `tests/models/registry/contracts/test_contract.py`. Use one class, `TestRegistryContract`. The code does not exist yet: write against the pinned interface only.\n\nSpecifications:\n- the Versioning section of I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#versioning): each kind's interface has a version, and the engine supports the current one and the one before it.\n- the `check(kind, name)` operation (operations exist, version supported).\n- REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)\n- D37 (docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)\n- AGENT.md, sections Pydantic models, Exceptions and Tests\n\nWrite the six tests every model has:\n- `test_defaults`: `interface_versions == [\"1\"]` and `operations == []`. `kind` is required, so leaving it out raises `pydantic.ValidationError`.\n- `test_full_valid_construction`: covers stripping and kind given as a string.\n- `test_none_becomes_the_default`: `None` gives the defaults for the two lists. `kind=None` raises `SERegistryContractInvalidKind`.\n- `test_rejects_bad_values`: parametrized. Cover:\n  - a str instead of a list\n  - an empty list of versions\n  - a duplicated version or operation\n  - a blank item\n  - a non-str item, bool included\n  - an operation that is not an identifier, such as `\"do it\"`\n  - an unknown kind\n- `test_rejects_unknown_keys`: `pydantic.ValidationError`.\n- `test_round_trip`: covers frozen too.\n\nAlso assert the hierarchy of the exceptions and their `exit_code` `ExitCode.USAGE`.\n\nFollow the rules of `tests/conventions/`, which scans tests too. Name the tests as sentences, and assert the specific exception.\n\nInterface (the tests and the code meet on it): Built on:\n- `hscaffold.models.registry.enums.RegistryKind(StrEnum)`, with members in this order: `LANGUAGE_PACK=\"language_pack\"`, `GIT_HOST=\"git_host\"`, `PM_TOOL=\"pm_tool\"`, `AI_TOOL=\"ai_tool\"`. Its property `group` returns `f\"hscaffold.{value}s\"`.\n- T0.08's roots in `hscaffold.exceptions`: `SEException(Exception)` with `__init__(self, cause: str, action: str)`, the attributes `cause`, `action`, `message` and `exit_code`; `SEInvalidModelException(SEException)` with `EXIT_CODE = ExitCode.USAGE`. `ExitCode` is in `hscaffold.exceptions.enums` (`FAILURE=1`, `SUCCESS=0`, `USAGE=2`).\n\nModule `hscaffold.models.registry.contracts.contract` (`src/hscaffold/models/registry/contracts/contract.py`, with an empty `src/hscaffold/models/registry/contracts/__init__.py`):\n\n```python\nclass RegistryContract(BaseModel):\n    model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    kind: RegistryKind\n    interface_versions: List[str]  # default [\"1\"]\n    operations: List[str]          # default []\n```\n\nIt is what the engine asks of every implementation of one kind. Every field has `Field(description=...)` and its own `@field_validator(\"<field>\", mode=\"before\")` named `validate_<field>`, with no `@classmethod`. The field rules:\n- `kind`: required. Accepts a `RegistryKind` or its string value. Anything else, `None` included, raises `SERegistryContractInvalidKind`.\n- `interface_versions`: the interface versions the engine speaks for that kind, the current one then the one before it. The default is `[\"1\"]`, and `None` becomes `[\"1\"]`. It must be a list (a str is refused) of str items, each stripped and non-empty, with no duplicates, and the list must not be empty. Otherwise it raises `SERegistryContractInvalidInterfaceVersions`.\n- `operations`: the names of the methods an implementation must have. The default is `[]`, and `None` becomes `[]`. It must be a list (a str is refused) of str items, each stripped, non-empty and a valid Python identifier (`str.isidentifier()`), with no duplicates. Otherwise it raises `SERegistryContractInvalidOperations`.\n- An unknown key, or a missing `kind`, raises `pydantic.ValidationError`.\n\nExceptions are in `src/hscaffold/models/registry/contracts/exceptions/registry_contract_exceptions.py`, re-exported by `src/hscaffold/models/registry/contracts/exceptions/__init__.py` through a sorted `__all__`. Import them from `hscaffold.models.registry.contracts.exceptions`:\n- `SEInvalidRegistryContractException(SEInvalidModelException)` comes first, with the docstring `Exception raised when an invalid RegistryContract is provided.`\n- Then these, sorted, each subclassing `SEInvalidRegistryContractException`: `SERegistryContractInvalidInterfaceVersions`, `SERegistryContractInvalidKind`, `SERegistryContractInvalidOperations`.\n- All keep the constructor `(cause: str, action: str)`. The cause reads `Invalid <field>: {value!r}.` and the action starts with `Must be`. `exit_code` is `ExitCode.USAGE`.\n\nThe module imports only `pydantic`, `typing`, `hscaffold.models` and `hscaffold.exceptions`, and never logs.\n\nTests: `tests/models/registry/contracts/test_contract.py`, one class `TestRegistryContract`.",
    "done_when": "`uv run pytest --collect-only -q tests/models/registry/contracts/test_contract.py` collects. The only error allowed is the import of the not-yet-written `hscaffold.models.registry.contracts...` or `hscaffold.models.registry.enums`; report it. `uv run ruff check tests/models/registry/contracts/test_contract.py` passes. `uv run ruff format --check tests/models/registry/contracts/test_contract.py` passes.",
    "interface": "Built on:\n- `hscaffold.models.registry.enums.RegistryKind(StrEnum)`, with members in this order: `LANGUAGE_PACK=\"language_pack\"`, `GIT_HOST=\"git_host\"`, `PM_TOOL=\"pm_tool\"`, `AI_TOOL=\"ai_tool\"`. Its property `group` returns `f\"hscaffold.{value}s\"`.\n- T0.08's roots in `hscaffold.exceptions`: `SEException(Exception)` with `__init__(self, cause: str, action: str)`, the attributes `cause`, `action`, `message` and `exit_code`; `SEInvalidModelException(SEException)` with `EXIT_CODE = ExitCode.USAGE`. `ExitCode` is in `hscaffold.exceptions.enums` (`FAILURE=1`, `SUCCESS=0`, `USAGE=2`).\n\nModule `hscaffold.models.registry.contracts.contract` (`src/hscaffold/models/registry/contracts/contract.py`, with an empty `src/hscaffold/models/registry/contracts/__init__.py`):\n\n```python\nclass RegistryContract(BaseModel):\n    model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    kind: RegistryKind\n    interface_versions: List[str]  # default [\"1\"]\n    operations: List[str]          # default []\n```\n\nIt is what the engine asks of every implementation of one kind. Every field has `Field(description=...)` and its own `@field_validator(\"<field>\", mode=\"before\")` named `validate_<field>`, with no `@classmethod`. The field rules:\n- `kind`: required. Accepts a `RegistryKind` or its string value. Anything else, `None` included, raises `SERegistryContractInvalidKind`.\n- `interface_versions`: the interface versions the engine speaks for that kind, the current one then the one before it. The default is `[\"1\"]`, and `None` becomes `[\"1\"]`. It must be a list (a str is refused) of str items, each stripped and non-empty, with no duplicates, and the list must not be empty. Otherwise it raises `SERegistryContractInvalidInterfaceVersions`.\n- `operations`: the names of the methods an implementation must have. The default is `[]`, and `None` becomes `[]`. It must be a list (a str is refused) of str items, each stripped, non-empty and a valid Python identifier (`str.isidentifier()`), with no duplicates. Otherwise it raises `SERegistryContractInvalidOperations`.\n- An unknown key, or a missing `kind`, raises `pydantic.ValidationError`.\n\nExceptions are in `src/hscaffold/models/registry/contracts/exceptions/registry_contract_exceptions.py`, re-exported by `src/hscaffold/models/registry/contracts/exceptions/__init__.py` through a sorted `__all__`. Import them from `hscaffold.models.registry.contracts.exceptions`:\n- `SEInvalidRegistryContractException(SEInvalidModelException)` comes first, with the docstring `Exception raised when an invalid RegistryContract is provided.`\n- Then these, sorted, each subclassing `SEInvalidRegistryContractException`: `SERegistryContractInvalidInterfaceVersions`, `SERegistryContractInvalidKind`, `SERegistryContractInvalidOperations`.\n- All keep the constructor `(cause: str, action: str)`. The cause reads `Invalid <field>: {value!r}.` and the action starts with `Must be`. `exit_code` is `ExitCode.USAGE`.\n\nThe module imports only `pydantic`, `typing`, `hscaffold.models` and `hscaffold.exceptions`, and never logs.\n\nTests: `tests/models/registry/contracts/test_contract.py`, one class `TestRegistryContract`.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the SERegistryError family",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/registry/exceptions/test_registry_errors.py"
    ],
    "brief": "Write the tests of the registry's error family in `tests/registry/exceptions/test_registry_errors.py`. Use one class, `TestRegistryErrors`. The code does not exist yet: write against the pinned interface only.\n\nSpecifications:\n- the Errors section of I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#errors): four errors in one family, `registry_errors.py`; exit 2 for an unknown name, 1 for a package that fails to import.\n- REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)\n- D36 (docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md): every error is built on T0.08's roots.\n- AGENT.md, Exceptions\n\nTest the following, parametrizing where the cases are alike:\n- each error is importable from `hscaffold.registry.exceptions`\n- `__all__` of that package is sorted and holds the five names\n- each subclasses `SERegistryError`, which subclasses `SEError`\n- the exit codes: `SERegistryUnknownNameError(...).exit_code == ExitCode.USAGE`, and the other four `ExitCode.FAILURE`\n- `cause`, `action` and `message` keep what the constructor was given (`message == f\"{cause}\\n{action}\"`)\n\nFollow the rules of `tests/conventions/`, which scans tests too, and name the tests as sentences.\n\nInterface (the tests and the code meet on it): Built on T0.08's roots in `hscaffold.exceptions`:\n- `SEException(Exception)` with `__init__(self, cause: str, action: str)`, the attributes `cause` and `action` (stripped), the property `message` (`f\"{cause}\\n{action}\"`) and the property `exit_code` (the class's `EXIT_CODE`)\n- `SEError(SEException)`, with `EXIT_CODE = ExitCode.FAILURE`\n- `ExitCode` in `hscaffold.exceptions.enums` (`FAILURE=1`, `SUCCESS=0`, `USAGE=2`)\n\nPackage `hscaffold.registry.exceptions`: `src/hscaffold/registry/exceptions/__init__.py` re-exports, through a sorted `__all__`, the classes of `src/hscaffold/registry/exceptions/registry_errors.py`, in this order in the file:\n- `SERegistryError(SEError)`: `Base class for every error raised while finding or loading a pack or an adapter.` Its `EXIT_CODE` is inherited: `ExitCode.FAILURE`.\n- `SERegistryContractError(SERegistryError)`: `Raised when a pack or an adapter fails the interface check of its kind.` (no interface version, an unsupported one, a missing operation, or a target that is not a class). Exit code `FAILURE`.\n- `SERegistryDuplicateNameError(SERegistryError)`: `Raised when two packages register the same name for one kind.` Exit code `FAILURE`.\n- `SERegistryImportError(SERegistryError)`: `Raised when a pack or an adapter fails to import.` Exit code `FAILURE`.\n- `SERegistryUnknownNameError(SERegistryError)`: `Raised when a name is asked for and is not installed.` It declares `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE` (2).\n\nAll keep `SEException`'s constructor `(cause: str, action: str)`, and none adds a method.\n\n`__all__ == [\"SERegistryContractError\", \"SERegistryDuplicateNameError\", \"SERegistryError\", \"SERegistryImportError\", \"SERegistryUnknownNameError\"]`.\n\nTests: `tests/registry/exceptions/test_registry_errors.py`, one class `TestRegistryErrors`.",
    "done_when": "`uv run pytest --collect-only -q tests/registry/exceptions/test_registry_errors.py` collects. The only error allowed is the import of the not-yet-written `hscaffold.registry.exceptions`; report it. `uv run ruff check tests/registry/exceptions/test_registry_errors.py` passes. `uv run ruff format --check tests/registry/exceptions/test_registry_errors.py` passes.",
    "interface": "Built on T0.08's roots in `hscaffold.exceptions`:\n- `SEException(Exception)` with `__init__(self, cause: str, action: str)`, the attributes `cause` and `action` (stripped), the property `message` (`f\"{cause}\\n{action}\"`) and the property `exit_code` (the class's `EXIT_CODE`)\n- `SEError(SEException)`, with `EXIT_CODE = ExitCode.FAILURE`\n- `ExitCode` in `hscaffold.exceptions.enums` (`FAILURE=1`, `SUCCESS=0`, `USAGE=2`)\n\nPackage `hscaffold.registry.exceptions`: `src/hscaffold/registry/exceptions/__init__.py` re-exports, through a sorted `__all__`, the classes of `src/hscaffold/registry/exceptions/registry_errors.py`, in this order in the file:\n- `SERegistryError(SEError)`: `Base class for every error raised while finding or loading a pack or an adapter.` Its `EXIT_CODE` is inherited: `ExitCode.FAILURE`.\n- `SERegistryContractError(SERegistryError)`: `Raised when a pack or an adapter fails the interface check of its kind.` (no interface version, an unsupported one, a missing operation, or a target that is not a class). Exit code `FAILURE`.\n- `SERegistryDuplicateNameError(SERegistryError)`: `Raised when two packages register the same name for one kind.` Exit code `FAILURE`.\n- `SERegistryImportError(SERegistryError)`: `Raised when a pack or an adapter fails to import.` Exit code `FAILURE`.\n- `SERegistryUnknownNameError(SERegistryError)`: `Raised when a name is asked for and is not installed.` It declares `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE` (2).\n\nAll keep `SEException`'s constructor `(cause: str, action: str)`, and none adds a method.\n\n`__all__ == [\"SERegistryContractError\", \"SERegistryDuplicateNameError\", \"SERegistryError\", \"SERegistryImportError\", \"SERegistryUnknownNameError\"]`.\n\nTests: `tests/registry/exceptions/test_registry_errors.py`, one class `TestRegistryErrors`.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Throw-away package fixtures, and tests of EntryPointScanner and Registry",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/registry/conftest.py",
      "tests/registry/throw_away_package.py",
      "tests/registry/test_entry_point_scanner.py",
      "tests/registry/test_registry.py"
    ],
    "brief": "Write the throw-away package helper, its fixtures, and the tests of `EntryPointScanner` and of `Registry`. The code does not exist yet: write against the pinned interface only.\n\nSpecifications:\n- REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md): criteria 1, 2, 5 and 6, and its Tests section.\n- I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md): Operations, Data exchanged, Errors, Versioning and Tests.\n- D3 (docs/specs/06-decisions/product/d3-language-packs.md)\n- the ticket's acceptance criteria 1 to 4 (docs/tickets/T0.07/TICKET.md)\n- AGENT.md, section Tests\n\nThe files:\n1. `tests/registry/throw_away_package.py`: class `ThrowAwayPackage`, as pinned. `install()` writes `<site>/<dist>-<version>.dist-info/METADATA` (`Metadata-Version: 2.1`, `Name: <package>`, `Version: <version>`) and `entry_points.txt` in INI form (`[group]` then `name = target` lines), with `encoding=\"utf-8\"`, then calls `importlib.invalidate_caches()`. `<dist>` is the package name with `-` replaced by `_`. Installing is writing what an installer writes into site-packages: no pip, no uv, no network, on Windows, macOS and Linux.\n2. `tests/registry/conftest.py`: the fixtures `site` and `install_package`, as pinned. `site` removes from `sys.modules`, at teardown, every module whose file is under the site folder.\n   - Give each test's modules unique names (for example with `tmp_path.name`, or a counter) so that two tests never share a cached module.\n3. `tests/registry/test_entry_point_scanner.py`, one class `TestEntryPointScanner`:\n   - an entry point of each kind is found as a `RegistryEntry` with its package, version and target; parametrize over `RegistryKind`\n   - entries come back sorted by name\n   - a group of another kind is not returned\n   - scanning never imports the target: a module that raises on import is scanned fine\n   - one package found twice (the same site folder twice in `paths`) gives one entry\n   - two packages with the same name in one group raise `SERegistryDuplicateNameError`, whose `cause` holds the name and both packages\n   - `EntryPointScanner(paths=[str(site)])` sees only that folder\n4. `tests/registry/test_registry.py`, one class `TestRegistry`, building `Registry(scanner=EntryPointScanner(paths=[str(site)]))`:\n   - `kinds()` lists the four kinds\n   - `names()` lists a throw-away package's entry with no change to the engine (AC1)\n   - a first-party-like name (`python` in `hscaffold.language_packs`) and a third-party one (`cobol`), from two packages, are found the same way (AC3)\n   - `get` returns the class\n   - an unknown name raises `SERegistryUnknownNameError`, with exit code 2, whose `cause` holds the name and every installed name of the kind (AC2)\n   - an unsupported `INTERFACE_VERSION` (`\"9\"`) raises `SERegistryContractError`, whose `cause` holds `\"9\"` and `\"1\"` (AC4)\n   - a target that raises on import raises `SERegistryImportError`, which names the package, while `get` of another name still works and `names()` is not affected\n   - a target that is not a class raises `SERegistryContractError`\n   - `describe` returns the entry with `interface_version` set\n   - `check` returns the version\n   - a contract with `operations=[\"run\"]` refuses a class without `run`\n   - `reload()` sees a package installed after the first `names()`\n   - a duplicate is raised by `reload()`\n\n   Write the throw-away classes as module source strings, such as `\"class Pack:\\n    INTERFACE_VERSION = \\\"1\\\"\\n\"`. A test file holds no class statement but its `Test<Subject>` class.\n\nNo `unittest.mock`. Name the tests as sentences, and assert the specific exceptions. Follow every rule of `tests/conventions/`, which scans tests too:\n- future import first\n- every signature annotated, fixtures included\n- `typing` generics\n- no `|`, `Any` or `object`\n- one class per file\n- no `__init__.py`\n\n`tests/registry/` holds at most 5 Python files besides `conftest.py`. This task adds 3 of them, K06 and K07 add the other 2.\n\nInterface (the tests and the code meet on it): Built on:\n- `RegistryKind` (`hscaffold.models.registry.enums`): a `StrEnum` with members in this order: `LANGUAGE_PACK=\"language_pack\"`, `GIT_HOST=\"git_host\"`, `PM_TOOL=\"pm_tool\"`, `AI_TOOL=\"ai_tool\"`. Its property `group` returns `f\"hscaffold.{value}s\"`, for example `\"hscaffold.language_packs\"`.\n- `RegistryEntry` (`hscaffold.models.registry.entries.entry`): a frozen Pydantic model, `extra=\"forbid\"`, with the fields `kind: RegistryKind`, `name: str`, `target: str` (`\"module:Class\"`), `package: str`, `package_version: str` and `interface_version: Optional[str] = None`.\n- `RegistryContract` (`hscaffold.models.registry.contracts.contract`): a frozen Pydantic model with the fields `kind: RegistryKind`, `interface_versions: List[str] = [\"1\"]` and `operations: List[str] = []`.\n- `ContractVerifier` (`hscaffold.registry.contract_verifier`): `VERSION_ATTRIBUTE: ClassVar[str] = \"INTERFACE_VERSION\"`; `__init__(self, logger: Optional[Logger] = None) -> None`; `verify(self, entry: RegistryEntry, implementation: type, contract: RegistryContract) -> str` returns the class's `INTERFACE_VERSION` and raises `SERegistryContractError` (no or non-str version, a version not in `contract.interface_versions`, a missing or non-callable operation).\n- The errors of `hscaffold.registry.exceptions`: `SERegistryError(SEError)`, `SERegistryContractError`, `SERegistryDuplicateNameError`, `SERegistryImportError` and `SERegistryUnknownNameError` (`EXIT_CODE = ExitCode.USAGE`, 2; the others `ExitCode.FAILURE`, 1). All have `SEException`'s constructor `(cause: str, action: str)` and its `cause`, `action`, `message` and `exit_code`.\n\n1. Module `hscaffold.registry.entry_point_scanner` (`src/hscaffold/registry/entry_point_scanner.py`):\n\n```python\nclass EntryPointScanner:\n    def __init__(self, paths: Optional[List[str]] = None, logger: Optional[Logger] = None) -> None: ...\n    def scan(self, kind: RegistryKind) -> List[RegistryEntry]: ...\n```\n\n- `paths` are the folders searched for installed distributions. `None` means `sys.path`, the default of `importlib.metadata.distributions()`.\n- `scan` returns one `RegistryEntry` per entry point of the group `kind.group`, from every distribution of `importlib.metadata.distributions(path=paths)` (or `distributions()` when `paths` is `None`). Each entry has:\n  - `kind`\n  - `name` = the entry point's name\n  - `target` = the entry point's value\n  - `package` = the distribution's `Name` metadata\n  - `package_version` = the distribution's version\n  - `interface_version=None`\n- The entries are sorted by name. `scan` never imports a target (`EntryPoint.load` is never called).\n- The same package declaring the same name twice (one distribution found on two paths) yields one entry.\n- Two different packages declaring the same name in the group raise `SERegistryDuplicateNameError`, whose `cause` holds the name, the kind's value and both package names.\n\n2. Module `hscaffold.registry.registry` (`src/hscaffold/registry/registry.py`):\n\n```python\nclass Registry:\n    def __init__(self, contracts: Optional[List[RegistryContract]] = None, scanner: Optional[EntryPointScanner] = None, verifier: Optional[ContractVerifier] = None, logger: Optional[Logger] = None) -> None: ...\n    def kinds(self) -> List[RegistryKind]: ...\n    def names(self, kind: RegistryKind) -> List[str]: ...\n    def get(self, kind: RegistryKind, name: str) -> type: ...\n    def describe(self, kind: RegistryKind, name: str) -> RegistryEntry: ...\n    def check(self, kind: RegistryKind, name: str) -> str: ...\n    def reload(self) -> None: ...\n```\n\nThe constructor:\n- `contracts`: a kind with no contract given gets `RegistryContract(kind=kind)`, so `None` means one default contract per kind.\n- `scanner`: `None` means `EntryPointScanner()`.\n- `verifier`: `None` means `ContractVerifier()`.\n- It reads nothing. Entry points are read at the first call that needs them, and again on each `reload()`.\n\nThe methods:\n- `kinds()`: returns `list(RegistryKind)`.\n- `names(kind)`: the installed names of the kind, sorted, or `[]`. It imports nothing.\n- `get(kind, name)`:\n  - It loads the entry's target with `importlib.metadata.EntryPoint(name=entry.name, value=entry.target, group=kind.group).load()`, checks it with `verifier.verify(entry, loaded, contract_of_kind)`, and returns the class.\n  - A name not installed for the kind raises `SERegistryUnknownNameError`. Its `cause` holds the name, the kind's value and every installed name of the kind, or says that none is installed.\n  - Any exception raised while importing the target is re-raised as `SERegistryImportError` (raised `from` the error). Its `cause` holds the package name and the error's type and message.\n  - A loaded object that is not a class raises `SERegistryContractError`, which names it.\n  - The errors of `verify` propagate.\n  - A package that fails to load never affects `names()` or `get()` of another name.\n- `describe(kind, name)`: returns the scanned entry with `interface_version` set to the version `verify` returned. It raises as `get`.\n- `check(kind, name)`: returns the interface version the class speaks, as `verify` returned it. It raises as `get`.\n- `reload()`: reads the entry points of every kind again through `scanner.scan`. It raises `SERegistryDuplicateNameError` from the scanner. The first `names`, `get`, `describe` or `check` reads them the same way, so it raises the same error.\n\n3. Test fixtures, in the test-writer's own files:\n- `tests/registry/throw_away_package.py`:\n\n```python\nclass ThrowAwayPackage:\n    def __init__(self, site: Path, package: str, version: str = \"1.0.0\") -> None: ...\n    def declare(self, group: str, name: str, target: str) -> ThrowAwayPackage: ...  # one entry point line\n    def module(self, module: str, source: str) -> ThrowAwayPackage: ...  # writes <site>/<module>.py\n    def install(self) -> None: ...  # writes <site>/<package with - as _>-<version>.dist-info/{METADATA,entry_points.txt}, then importlib.invalidate_caches()\n```\n\n- `tests/registry/conftest.py`:\n  - fixture `site(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]`: an empty folder put first on `sys.path` with `monkeypatch.syspath_prepend`. At teardown, the modules loaded from it are removed from `sys.modules`.\n  - fixture `install_package(site: Path) -> Callable[[str], ThrowAwayPackage]`: returns a function that builds `ThrowAwayPackage(site, package)` from a package name.\n- An implementation class declares `INTERFACE_VERSION = \"1\"` as a class attribute.\n\nTests: `tests/registry/test_entry_point_scanner.py` (class `TestEntryPointScanner`) and `tests/registry/test_registry.py` (class `TestRegistry`).",
    "done_when": "`uv run pytest --collect-only -q tests/registry/test_entry_point_scanner.py tests/registry/test_registry.py` collects. The only error allowed is the import of the not-yet-written `hscaffold.registry...` or `hscaffold.models.registry...` modules; report it. `uv run ruff check` and `uv run ruff format --check` pass on the four files.",
    "interface": "Built on:\n- `RegistryKind` (`hscaffold.models.registry.enums`): a `StrEnum` with members in this order: `LANGUAGE_PACK=\"language_pack\"`, `GIT_HOST=\"git_host\"`, `PM_TOOL=\"pm_tool\"`, `AI_TOOL=\"ai_tool\"`. Its property `group` returns `f\"hscaffold.{value}s\"`, for example `\"hscaffold.language_packs\"`.\n- `RegistryEntry` (`hscaffold.models.registry.entries.entry`): a frozen Pydantic model, `extra=\"forbid\"`, with the fields `kind: RegistryKind`, `name: str`, `target: str` (`\"module:Class\"`), `package: str`, `package_version: str` and `interface_version: Optional[str] = None`.\n- `RegistryContract` (`hscaffold.models.registry.contracts.contract`): a frozen Pydantic model with the fields `kind: RegistryKind`, `interface_versions: List[str] = [\"1\"]` and `operations: List[str] = []`.\n- `ContractVerifier` (`hscaffold.registry.contract_verifier`): `VERSION_ATTRIBUTE: ClassVar[str] = \"INTERFACE_VERSION\"`; `__init__(self, logger: Optional[Logger] = None) -> None`; `verify(self, entry: RegistryEntry, implementation: type, contract: RegistryContract) -> str` returns the class's `INTERFACE_VERSION` and raises `SERegistryContractError` (no or non-str version, a version not in `contract.interface_versions`, a missing or non-callable operation).\n- The errors of `hscaffold.registry.exceptions`: `SERegistryError(SEError)`, `SERegistryContractError`, `SERegistryDuplicateNameError`, `SERegistryImportError` and `SERegistryUnknownNameError` (`EXIT_CODE = ExitCode.USAGE`, 2; the others `ExitCode.FAILURE`, 1). All have `SEException`'s constructor `(cause: str, action: str)` and its `cause`, `action`, `message` and `exit_code`.\n\n1. Module `hscaffold.registry.entry_point_scanner` (`src/hscaffold/registry/entry_point_scanner.py`):\n\n```python\nclass EntryPointScanner:\n    def __init__(self, paths: Optional[List[str]] = None, logger: Optional[Logger] = None) -> None: ...\n    def scan(self, kind: RegistryKind) -> List[RegistryEntry]: ...\n```\n\n- `paths` are the folders searched for installed distributions. `None` means `sys.path`, the default of `importlib.metadata.distributions()`.\n- `scan` returns one `RegistryEntry` per entry point of the group `kind.group`, from every distribution of `importlib.metadata.distributions(path=paths)` (or `distributions()` when `paths` is `None`). Each entry has:\n  - `kind`\n  - `name` = the entry point's name\n  - `target` = the entry point's value\n  - `package` = the distribution's `Name` metadata\n  - `package_version` = the distribution's version\n  - `interface_version=None`\n- The entries are sorted by name. `scan` never imports a target (`EntryPoint.load` is never called).\n- The same package declaring the same name twice (one distribution found on two paths) yields one entry.\n- Two different packages declaring the same name in the group raise `SERegistryDuplicateNameError`, whose `cause` holds the name, the kind's value and both package names.\n\n2. Module `hscaffold.registry.registry` (`src/hscaffold/registry/registry.py`):\n\n```python\nclass Registry:\n    def __init__(self, contracts: Optional[List[RegistryContract]] = None, scanner: Optional[EntryPointScanner] = None, verifier: Optional[ContractVerifier] = None, logger: Optional[Logger] = None) -> None: ...\n    def kinds(self) -> List[RegistryKind]: ...\n    def names(self, kind: RegistryKind) -> List[str]: ...\n    def get(self, kind: RegistryKind, name: str) -> type: ...\n    def describe(self, kind: RegistryKind, name: str) -> RegistryEntry: ...\n    def check(self, kind: RegistryKind, name: str) -> str: ...\n    def reload(self) -> None: ...\n```\n\nThe constructor:\n- `contracts`: a kind with no contract given gets `RegistryContract(kind=kind)`, so `None` means one default contract per kind.\n- `scanner`: `None` means `EntryPointScanner()`.\n- `verifier`: `None` means `ContractVerifier()`.\n- It reads nothing. Entry points are read at the first call that needs them, and again on each `reload()`.\n\nThe methods:\n- `kinds()`: returns `list(RegistryKind)`.\n- `names(kind)`: the installed names of the kind, sorted, or `[]`. It imports nothing.\n- `get(kind, name)`:\n  - It loads the entry's target with `importlib.metadata.EntryPoint(name=entry.name, value=entry.target, group=kind.group).load()`, checks it with `verifier.verify(entry, loaded, contract_of_kind)`, and returns the class.\n  - A name not installed for the kind raises `SERegistryUnknownNameError`. Its `cause` holds the name, the kind's value and every installed name of the kind, or says that none is installed.\n  - Any exception raised while importing the target is re-raised as `SERegistryImportError` (raised `from` the error). Its `cause` holds the package name and the error's type and message.\n  - A loaded object that is not a class raises `SERegistryContractError`, which names it.\n  - The errors of `verify` propagate.\n  - A package that fails to load never affects `names()` or `get()` of another name.\n- `describe(kind, name)`: returns the scanned entry with `interface_version` set to the version `verify` returned. It raises as `get`.\n- `check(kind, name)`: returns the interface version the class speaks, as `verify` returned it. It raises as `get`.\n- `reload()`: reads the entry points of every kind again through `scanner.scan`. It raises `SERegistryDuplicateNameError` from the scanner. The first `names`, `get`, `describe` or `check` reads them the same way, so it raises the same error.\n\n3. Test fixtures, in the test-writer's own files:\n- `tests/registry/throw_away_package.py`:\n\n```python\nclass ThrowAwayPackage:\n    def __init__(self, site: Path, package: str, version: str = \"1.0.0\") -> None: ...\n    def declare(self, group: str, name: str, target: str) -> ThrowAwayPackage: ...  # one entry point line\n    def module(self, module: str, source: str) -> ThrowAwayPackage: ...  # writes <site>/<module>.py\n    def install(self) -> None: ...  # writes <site>/<package with - as _>-<version>.dist-info/{METADATA,entry_points.txt}, then importlib.invalidate_caches()\n```\n\n- `tests/registry/conftest.py`:\n  - fixture `site(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]`: an empty folder put first on `sys.path` with `monkeypatch.syspath_prepend`. At teardown, the modules loaded from it are removed from `sys.modules`.\n  - fixture `install_package(site: Path) -> Callable[[str], ThrowAwayPackage]`: returns a function that builds `ThrowAwayPackage(site, package)` from a package name.\n- An implementation class declares `INTERFACE_VERSION = \"1\"` as a class attribute.\n\nTests: `tests/registry/test_entry_point_scanner.py` (class `TestEntryPointScanner`) and `tests/registry/test_registry.py` (class `TestRegistry`).",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of ContractVerifier",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/registry/test_contract_verifier.py"
    ],
    "brief": "Write the tests of `ContractVerifier` in `tests/registry/test_contract_verifier.py`. Use one class, `TestContractVerifier`. The code does not exist yet: write against the pinned interface only.\n\nSpecifications:\n- I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#versioning): an implementation declares the interface version it speaks. One on an unsupported version is refused, with the versions it needs and the ones the engine speaks, and never half loaded. `check(kind, name)` names the missing operation.\n- REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md): criterion 5\n- ticket acceptance criterion 4 (docs/tickets/T0.07/TICKET.md)\n- AGENT.md, Tests\n\nBuild the implementations with `type(\"Pack\", (), {\"INTERFACE_VERSION\": \"1\", \"run\": lambda self: None})`, never with a class statement: a test file holds one class only. Build `RegistryEntry` and `RegistryContract` directly.\n\nTest the following, parametrizing where the cases are alike:\n- a supported version returns it\n- the previous version listed in `interface_versions=[\"2\", \"1\"]` is accepted\n- an unsupported `\"9\"` raises `SERegistryContractError`, whose `cause` holds `\"9\"`, every supported version, the entry's name and its package\n- a missing `INTERFACE_VERSION`, or a non-str one (`1`, `None`), is refused, and the `cause` lists the supported versions\n- a missing operation and a non-callable one (`\"run\": 3`) are refused, and the `cause` names the operation\n- `ContractVerifier.VERSION_ATTRIBUTE == \"INTERFACE_VERSION\"`\n\nFollow the rules of `tests/conventions/`, which scans tests too, and name the tests as sentences.\n\nInterface (the tests and the code meet on it): Built on:\n- `RegistryKind` (`hscaffold.models.registry.enums`): a `StrEnum` with `LANGUAGE_PACK=\"language_pack\"`, `GIT_HOST=\"git_host\"`, `PM_TOOL=\"pm_tool\"` and `AI_TOOL=\"ai_tool\"`. Its property `group` returns `f\"hscaffold.{value}s\"`.\n- `RegistryEntry` (`hscaffold.models.registry.entries.entry`): a frozen Pydantic model with the fields `kind: RegistryKind`, `name: str`, `target: str` (`\"module:Class\"`), `package: str`, `package_version: str` and `interface_version: Optional[str] = None`.\n- `RegistryContract` (`hscaffold.models.registry.contracts.contract`): a frozen Pydantic model with the fields `kind: RegistryKind`, `interface_versions: List[str] = [\"1\"]` and `operations: List[str] = []`.\n- `SERegistryContractError(SERegistryError)` of `hscaffold.registry.exceptions` (`SERegistryError(SEError)`), with `SEException`'s constructor `(cause: str, action: str)` and its `cause`, `action`, `message` and `exit_code` (`ExitCode.FAILURE`).\n\nModule `hscaffold.registry.contract_verifier` (`src/hscaffold/registry/contract_verifier.py`):\n\n```python\nclass ContractVerifier:\n    VERSION_ATTRIBUTE: ClassVar[str] = \"INTERFACE_VERSION\"\n    def __init__(self, logger: Optional[Logger] = None) -> None: ...\n    def verify(self, entry: RegistryEntry, implementation: type, contract: RegistryContract) -> str: ...\n```\n\nIt checks a loaded class against the contract of its kind:\n- `VERSION_ATTRIBUTE` names the class attribute in which an implementation declares the interface version it speaks, a str such as `\"1\"`.\n- `verify` returns the implementation's `INTERFACE_VERSION` when it is a str in `contract.interface_versions` and every name of `contract.operations` is a callable attribute of the class.\n- It raises `SERegistryContractError` in three cases:\n  - The class has no `INTERFACE_VERSION`, or it is not a str. The `cause` holds `entry.name`, `entry.package` and every version of `contract.interface_versions`.\n  - The version is not in `contract.interface_versions`. The `cause` holds `entry.name`, `entry.package`, the version the class needs (its `INTERFACE_VERSION`) and every version the engine speaks.\n  - An operation is missing or not callable. The `cause` holds the operation's name (the first such one, in the contract's order), `entry.name` and `entry.package`.\n- It logs at `ERROR` just before each raise, and at `DEBUG` or `INFO` what it checked.\n\nTests: `tests/registry/test_contract_verifier.py`, one class `TestContractVerifier`.",
    "done_when": "`uv run pytest --collect-only -q tests/registry/test_contract_verifier.py` collects. The only error allowed is the import of the not-yet-written `hscaffold.registry...` or `hscaffold.models.registry...` modules; report it. `uv run ruff check tests/registry/test_contract_verifier.py` passes. `uv run ruff format --check tests/registry/test_contract_verifier.py` passes.",
    "interface": "Built on:\n- `RegistryKind` (`hscaffold.models.registry.enums`): a `StrEnum` with `LANGUAGE_PACK=\"language_pack\"`, `GIT_HOST=\"git_host\"`, `PM_TOOL=\"pm_tool\"` and `AI_TOOL=\"ai_tool\"`. Its property `group` returns `f\"hscaffold.{value}s\"`.\n- `RegistryEntry` (`hscaffold.models.registry.entries.entry`): a frozen Pydantic model with the fields `kind: RegistryKind`, `name: str`, `target: str` (`\"module:Class\"`), `package: str`, `package_version: str` and `interface_version: Optional[str] = None`.\n- `RegistryContract` (`hscaffold.models.registry.contracts.contract`): a frozen Pydantic model with the fields `kind: RegistryKind`, `interface_versions: List[str] = [\"1\"]` and `operations: List[str] = []`.\n- `SERegistryContractError(SERegistryError)` of `hscaffold.registry.exceptions` (`SERegistryError(SEError)`), with `SEException`'s constructor `(cause: str, action: str)` and its `cause`, `action`, `message` and `exit_code` (`ExitCode.FAILURE`).\n\nModule `hscaffold.registry.contract_verifier` (`src/hscaffold/registry/contract_verifier.py`):\n\n```python\nclass ContractVerifier:\n    VERSION_ATTRIBUTE: ClassVar[str] = \"INTERFACE_VERSION\"\n    def __init__(self, logger: Optional[Logger] = None) -> None: ...\n    def verify(self, entry: RegistryEntry, implementation: type, contract: RegistryContract) -> str: ...\n```\n\nIt checks a loaded class against the contract of its kind:\n- `VERSION_ATTRIBUTE` names the class attribute in which an implementation declares the interface version it speaks, a str such as `\"1\"`.\n- `verify` returns the implementation's `INTERFACE_VERSION` when it is a str in `contract.interface_versions` and every name of `contract.operations` is a callable attribute of the class.\n- It raises `SERegistryContractError` in three cases:\n  - The class has no `INTERFACE_VERSION`, or it is not a str. The `cause` holds `entry.name`, `entry.package` and every version of `contract.interface_versions`.\n  - The version is not in `contract.interface_versions`. The `cause` holds `entry.name`, `entry.package`, the version the class needs (its `INTERFACE_VERSION`) and every version the engine speaks.\n  - An operation is missing or not callable. The `cause` holds the operation's name (the first such one, in the contract's order), `entry.name` and `entry.package`.\n- It logs at `ERROR` just before each raise, and at `DEBUG` or `INFO` what it checked.\n\nTests: `tests/registry/test_contract_verifier.py`, one class `TestContractVerifier`.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Test that the registry holds no list of names (NFR-MAINT-02)",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/registry/test_name_list.py"
    ],
    "brief": "Write `tests/registry/test_name_list.py`, with one class, `TestNameList`. It proves that the engine's registry code holds no list of the names of packs and adapters.\n\nSpecifications:\n- REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md): criterion 6 and its Measure, \"names the engine's code holds for packs and adapters: 0\".\n- NFR-MAINT-02 (docs/specs/05-non-functional/maintainability.md)\n- I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#implementations)\n- ticket acceptance criterion 3 (docs/tickets/T0.07/TICKET.md)\n\nThe test holds no list of names either. It derives the first-party names from the repository: the name of every sub-folder of `src/hscaffold/packs/`, and of every `src/hscaffold/adapters/<kind>/<name>/`, that holds an `__init__.py`. Then:\n- It parses with `ast` every `.py` file under `src/hscaffold/registry/` and `src/hscaffold/models/registry/`, and asserts that no string constant equals one of those names.\n- It asserts that the names found are not empty, and that `src/hscaffold/registry/registry.py` is among the parsed files, so the test never passes on nothing.\n\nFind the repository root from `Path(__file__)`. Open files with `encoding=\"utf-8\"`. Follow the rules of `tests/conventions/`, which scans tests too, and name the tests as sentences. The test fails until K14 writes `registry.py`, which is expected.\n\nInterface (the tests and the code meet on it): Built on:\n- `RegistryKind` (`hscaffold.models.registry.enums`): a `StrEnum` with members in this order: `LANGUAGE_PACK=\"language_pack\"`, `GIT_HOST=\"git_host\"`, `PM_TOOL=\"pm_tool\"`, `AI_TOOL=\"ai_tool\"`. Its property `group` returns `f\"hscaffold.{value}s\"`, for example `\"hscaffold.language_packs\"`.\n- `RegistryEntry` (`hscaffold.models.registry.entries.entry`): a frozen Pydantic model, `extra=\"forbid\"`, with the fields `kind: RegistryKind`, `name: str`, `target: str` (`\"module:Class\"`), `package: str`, `package_version: str` and `interface_version: Optional[str] = None`.\n- `RegistryContract` (`hscaffold.models.registry.contracts.contract`): a frozen Pydantic model with the fields `kind: RegistryKind`, `interface_versions: List[str] = [\"1\"]` and `operations: List[str] = []`.\n- `ContractVerifier` (`hscaffold.registry.contract_verifier`): `VERSION_ATTRIBUTE: ClassVar[str] = \"INTERFACE_VERSION\"`; `__init__(self, logger: Optional[Logger] = None) -> None`; `verify(self, entry: RegistryEntry, implementation: type, contract: RegistryContract) -> str` returns the class's `INTERFACE_VERSION` and raises `SERegistryContractError` (no or non-str version, a version not in `contract.interface_versions`, a missing or non-callable operation).\n- The errors of `hscaffold.registry.exceptions`: `SERegistryError(SEError)`, `SERegistryContractError`, `SERegistryDuplicateNameError`, `SERegistryImportError` and `SERegistryUnknownNameError` (`EXIT_CODE = ExitCode.USAGE`, 2; the others `ExitCode.FAILURE`, 1). All have `SEException`'s constructor `(cause: str, action: str)` and its `cause`, `action`, `message` and `exit_code`.\n\n1. Module `hscaffold.registry.entry_point_scanner` (`src/hscaffold/registry/entry_point_scanner.py`):\n\n```python\nclass EntryPointScanner:\n    def __init__(self, paths: Optional[List[str]] = None, logger: Optional[Logger] = None) -> None: ...\n    def scan(self, kind: RegistryKind) -> List[RegistryEntry]: ...\n```\n\n- `paths` are the folders searched for installed distributions. `None` means `sys.path`, the default of `importlib.metadata.distributions()`.\n- `scan` returns one `RegistryEntry` per entry point of the group `kind.group`, from every distribution of `importlib.metadata.distributions(path=paths)` (or `distributions()` when `paths` is `None`). Each entry has:\n  - `kind`\n  - `name` = the entry point's name\n  - `target` = the entry point's value\n  - `package` = the distribution's `Name` metadata\n  - `package_version` = the distribution's version\n  - `interface_version=None`\n- The entries are sorted by name. `scan` never imports a target (`EntryPoint.load` is never called).\n- The same package declaring the same name twice (one distribution found on two paths) yields one entry.\n- Two different packages declaring the same name in the group raise `SERegistryDuplicateNameError`, whose `cause` holds the name, the kind's value and both package names.\n\n2. Module `hscaffold.registry.registry` (`src/hscaffold/registry/registry.py`):\n\n```python\nclass Registry:\n    def __init__(self, contracts: Optional[List[RegistryContract]] = None, scanner: Optional[EntryPointScanner] = None, verifier: Optional[ContractVerifier] = None, logger: Optional[Logger] = None) -> None: ...\n    def kinds(self) -> List[RegistryKind]: ...\n    def names(self, kind: RegistryKind) -> List[str]: ...\n    def get(self, kind: RegistryKind, name: str) -> type: ...\n    def describe(self, kind: RegistryKind, name: str) -> RegistryEntry: ...\n    def check(self, kind: RegistryKind, name: str) -> str: ...\n    def reload(self) -> None: ...\n```\n\nThe constructor:\n- `contracts`: a kind with no contract given gets `RegistryContract(kind=kind)`, so `None` means one default contract per kind.\n- `scanner`: `None` means `EntryPointScanner()`.\n- `verifier`: `None` means `ContractVerifier()`.\n- It reads nothing. Entry points are read at the first call that needs them, and again on each `reload()`.\n\nThe methods:\n- `kinds()`: returns `list(RegistryKind)`.\n- `names(kind)`: the installed names of the kind, sorted, or `[]`. It imports nothing.\n- `get(kind, name)`:\n  - It loads the entry's target with `importlib.metadata.EntryPoint(name=entry.name, value=entry.target, group=kind.group).load()`, checks it with `verifier.verify(entry, loaded, contract_of_kind)`, and returns the class.\n  - A name not installed for the kind raises `SERegistryUnknownNameError`. Its `cause` holds the name, the kind's value and every installed name of the kind, or says that none is installed.\n  - Any exception raised while importing the target is re-raised as `SERegistryImportError` (raised `from` the error). Its `cause` holds the package name and the error's type and message.\n  - A loaded object that is not a class raises `SERegistryContractError`, which names it.\n  - The errors of `verify` propagate.\n  - A package that fails to load never affects `names()` or `get()` of another name.\n- `describe(kind, name)`: returns the scanned entry with `interface_version` set to the version `verify` returned. It raises as `get`.\n- `check(kind, name)`: returns the interface version the class speaks, as `verify` returned it. It raises as `get`.\n- `reload()`: reads the entry points of every kind again through `scanner.scan`. It raises `SERegistryDuplicateNameError` from the scanner. The first `names`, `get`, `describe` or `check` reads them the same way, so it raises the same error.\n\n3. Test fixtures, in the test-writer's own files:\n- `tests/registry/throw_away_package.py`:\n\n```python\nclass ThrowAwayPackage:\n    def __init__(self, site: Path, package: str, version: str = \"1.0.0\") -> None: ...\n    def declare(self, group: str, name: str, target: str) -> ThrowAwayPackage: ...  # one entry point line\n    def module(self, module: str, source: str) -> ThrowAwayPackage: ...  # writes <site>/<module>.py\n    def install(self) -> None: ...  # writes <site>/<package with - as _>-<version>.dist-info/{METADATA,entry_points.txt}, then importlib.invalidate_caches()\n```\n\n- `tests/registry/conftest.py`:\n  - fixture `site(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]`: an empty folder put first on `sys.path` with `monkeypatch.syspath_prepend`. At teardown, the modules loaded from it are removed from `sys.modules`.\n  - fixture `install_package(site: Path) -> Callable[[str], ThrowAwayPackage]`: returns a function that builds `ThrowAwayPackage(site, package)` from a package name.\n- An implementation class declares `INTERFACE_VERSION = \"1\"` as a class attribute.\n\nTests: `tests/registry/test_entry_point_scanner.py` (class `TestEntryPointScanner`) and `tests/registry/test_registry.py` (class `TestRegistry`).",
    "done_when": "`uv run pytest --collect-only -q tests/registry/test_name_list.py` collects with no error. `uv run ruff check tests/registry/test_name_list.py` passes. `uv run ruff format --check tests/registry/test_name_list.py` passes.",
    "interface": "Built on:\n- `RegistryKind` (`hscaffold.models.registry.enums`): a `StrEnum` with members in this order: `LANGUAGE_PACK=\"language_pack\"`, `GIT_HOST=\"git_host\"`, `PM_TOOL=\"pm_tool\"`, `AI_TOOL=\"ai_tool\"`. Its property `group` returns `f\"hscaffold.{value}s\"`, for example `\"hscaffold.language_packs\"`.\n- `RegistryEntry` (`hscaffold.models.registry.entries.entry`): a frozen Pydantic model, `extra=\"forbid\"`, with the fields `kind: RegistryKind`, `name: str`, `target: str` (`\"module:Class\"`), `package: str`, `package_version: str` and `interface_version: Optional[str] = None`.\n- `RegistryContract` (`hscaffold.models.registry.contracts.contract`): a frozen Pydantic model with the fields `kind: RegistryKind`, `interface_versions: List[str] = [\"1\"]` and `operations: List[str] = []`.\n- `ContractVerifier` (`hscaffold.registry.contract_verifier`): `VERSION_ATTRIBUTE: ClassVar[str] = \"INTERFACE_VERSION\"`; `__init__(self, logger: Optional[Logger] = None) -> None`; `verify(self, entry: RegistryEntry, implementation: type, contract: RegistryContract) -> str` returns the class's `INTERFACE_VERSION` and raises `SERegistryContractError` (no or non-str version, a version not in `contract.interface_versions`, a missing or non-callable operation).\n- The errors of `hscaffold.registry.exceptions`: `SERegistryError(SEError)`, `SERegistryContractError`, `SERegistryDuplicateNameError`, `SERegistryImportError` and `SERegistryUnknownNameError` (`EXIT_CODE = ExitCode.USAGE`, 2; the others `ExitCode.FAILURE`, 1). All have `SEException`'s constructor `(cause: str, action: str)` and its `cause`, `action`, `message` and `exit_code`.\n\n1. Module `hscaffold.registry.entry_point_scanner` (`src/hscaffold/registry/entry_point_scanner.py`):\n\n```python\nclass EntryPointScanner:\n    def __init__(self, paths: Optional[List[str]] = None, logger: Optional[Logger] = None) -> None: ...\n    def scan(self, kind: RegistryKind) -> List[RegistryEntry]: ...\n```\n\n- `paths` are the folders searched for installed distributions. `None` means `sys.path`, the default of `importlib.metadata.distributions()`.\n- `scan` returns one `RegistryEntry` per entry point of the group `kind.group`, from every distribution of `importlib.metadata.distributions(path=paths)` (or `distributions()` when `paths` is `None`). Each entry has:\n  - `kind`\n  - `name` = the entry point's name\n  - `target` = the entry point's value\n  - `package` = the distribution's `Name` metadata\n  - `package_version` = the distribution's version\n  - `interface_version=None`\n- The entries are sorted by name. `scan` never imports a target (`EntryPoint.load` is never called).\n- The same package declaring the same name twice (one distribution found on two paths) yields one entry.\n- Two different packages declaring the same name in the group raise `SERegistryDuplicateNameError`, whose `cause` holds the name, the kind's value and both package names.\n\n2. Module `hscaffold.registry.registry` (`src/hscaffold/registry/registry.py`):\n\n```python\nclass Registry:\n    def __init__(self, contracts: Optional[List[RegistryContract]] = None, scanner: Optional[EntryPointScanner] = None, verifier: Optional[ContractVerifier] = None, logger: Optional[Logger] = None) -> None: ...\n    def kinds(self) -> List[RegistryKind]: ...\n    def names(self, kind: RegistryKind) -> List[str]: ...\n    def get(self, kind: RegistryKind, name: str) -> type: ...\n    def describe(self, kind: RegistryKind, name: str) -> RegistryEntry: ...\n    def check(self, kind: RegistryKind, name: str) -> str: ...\n    def reload(self) -> None: ...\n```\n\nThe constructor:\n- `contracts`: a kind with no contract given gets `RegistryContract(kind=kind)`, so `None` means one default contract per kind.\n- `scanner`: `None` means `EntryPointScanner()`.\n- `verifier`: `None` means `ContractVerifier()`.\n- It reads nothing. Entry points are read at the first call that needs them, and again on each `reload()`.\n\nThe methods:\n- `kinds()`: returns `list(RegistryKind)`.\n- `names(kind)`: the installed names of the kind, sorted, or `[]`. It imports nothing.\n- `get(kind, name)`:\n  - It loads the entry's target with `importlib.metadata.EntryPoint(name=entry.name, value=entry.target, group=kind.group).load()`, checks it with `verifier.verify(entry, loaded, contract_of_kind)`, and returns the class.\n  - A name not installed for the kind raises `SERegistryUnknownNameError`. Its `cause` holds the name, the kind's value and every installed name of the kind, or says that none is installed.\n  - Any exception raised while importing the target is re-raised as `SERegistryImportError` (raised `from` the error). Its `cause` holds the package name and the error's type and message.\n  - A loaded object that is not a class raises `SERegistryContractError`, which names it.\n  - The errors of `verify` propagate.\n  - A package that fails to load never affects `names()` or `get()` of another name.\n- `describe(kind, name)`: returns the scanned entry with `interface_version` set to the version `verify` returned. It raises as `get`.\n- `check(kind, name)`: returns the interface version the class speaks, as `verify` returned it. It raises as `get`.\n- `reload()`: reads the entry points of every kind again through `scanner.scan`. It raises `SERegistryDuplicateNameError` from the scanner. The first `names`, `get`, `describe` or `check` reads them the same way, so it raises the same error.\n\n3. Test fixtures, in the test-writer's own files:\n- `tests/registry/throw_away_package.py`:\n\n```python\nclass ThrowAwayPackage:\n    def __init__(self, site: Path, package: str, version: str = \"1.0.0\") -> None: ...\n    def declare(self, group: str, name: str, target: str) -> ThrowAwayPackage: ...  # one entry point line\n    def module(self, module: str, source: str) -> ThrowAwayPackage: ...  # writes <site>/<module>.py\n    def install(self) -> None: ...  # writes <site>/<package with - as _>-<version>.dist-info/{METADATA,entry_points.txt}, then importlib.invalidate_caches()\n```\n\n- `tests/registry/conftest.py`:\n  - fixture `site(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]`: an empty folder put first on `sys.path` with `monkeypatch.syspath_prepend`. At teardown, the modules loaded from it are removed from `sys.modules`.\n  - fixture `install_package(site: Path) -> Callable[[str], ThrowAwayPackage]`: returns a function that builds `ThrowAwayPackage(site, package)` from a package name.\n- An implementation class declares `INTERFACE_VERSION = \"1\"` as a class attribute.\n\nTests: `tests/registry/test_entry_point_scanner.py` (class `TestEntryPointScanner`) and `tests/registry/test_registry.py` (class `TestRegistry`).",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "RegistryKind enum and the models/registry package",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/models/registry/__init__.py",
      "src/hscaffold/models/registry/enums.py"
    ],
    "brief": "Create the package `src/hscaffold/models/registry/` (an empty `__init__.py`) and its `enums.py`, with the `StrEnum` `RegistryKind` exactly as pinned. This is the first piece of the registry's models (D37).\n\nSpecifications:\n- D37 (docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md): models and their enums in `src/hscaffold/models/<domain>/`; `models` imports only `hscaffold.models` and `hscaffold.exceptions` and never logs.\n- I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#operations): the four kinds and their entry-point groups (Proposed names, taken as written).\n- the repository layout (docs/specs/03-technical/repository-layout.md)\n- AGENT.md, sections Data and enums, Docstrings and Imports\n\nRules to follow:\n- `@unique`\n- the members listed under `Attributes:`\n- `from __future__ import annotations` first, then the `# Standard library imports` group comment\n- `group` derives the group from the value, so no table of groups is written\n- British English and no em dash\n\nThe tests are `tests/models/registry/test_enums.py`, written by K01: make them pass, and do not change them.\n\nInterface (the tests and the code meet on it): Module `hscaffold.models.registry.enums` (`src/hscaffold/models/registry/enums.py`). The package `src/hscaffold/models/registry/__init__.py` is empty.\n\n```python\n# Standard library imports\nfrom enum import StrEnum, unique\n\n@unique\nclass RegistryKind(StrEnum):\n    LANGUAGE_PACK = \"language_pack\"\n    GIT_HOST = \"git_host\"\n    PM_TOOL = \"pm_tool\"\n    AI_TOOL = \"ai_tool\"\n\n    @property\n    def group(self) -> str: ...  # returns f\"hscaffold.{self.value}s\"\n```\n\n- The members are declared in exactly this order, so `list(RegistryKind) == [RegistryKind.LANGUAGE_PACK, RegistryKind.GIT_HOST, RegistryKind.PM_TOOL, RegistryKind.AI_TOOL]` (the order of I-T01-03).\n- `RegistryKind(\"git_host\") is RegistryKind.GIT_HOST`. An unknown value raises Python's own `ValueError`.\n- `group` values:\n  - `RegistryKind.LANGUAGE_PACK.group == \"hscaffold.language_packs\"`\n  - `RegistryKind.GIT_HOST.group == \"hscaffold.git_hosts\"`\n  - `RegistryKind.PM_TOOL.group == \"hscaffold.pm_tools\"`\n  - `RegistryKind.AI_TOOL.group == \"hscaffold.ai_tools\"`\n- The class docstring lists the four members under `Attributes:`. `group` has its own Google docstring with `Returns:`.\n- Tests: `tests/models/registry/test_enums.py`, one class `TestEnums`.",
    "done_when": "`uv run pytest tests/models/registry/test_enums.py -n 2` passes. `uv run pytest tests/conventions -n 2` passes. `uv run ruff check src/hscaffold/models/registry` passes. `uv run ruff format --check src/hscaffold/models/registry` passes. `uv run mypy src/hscaffold` passes.",
    "interface": "Module `hscaffold.models.registry.enums` (`src/hscaffold/models/registry/enums.py`). The package `src/hscaffold/models/registry/__init__.py` is empty.\n\n```python\n# Standard library imports\nfrom enum import StrEnum, unique\n\n@unique\nclass RegistryKind(StrEnum):\n    LANGUAGE_PACK = \"language_pack\"\n    GIT_HOST = \"git_host\"\n    PM_TOOL = \"pm_tool\"\n    AI_TOOL = \"ai_tool\"\n\n    @property\n    def group(self) -> str: ...  # returns f\"hscaffold.{self.value}s\"\n```\n\n- The members are declared in exactly this order, so `list(RegistryKind) == [RegistryKind.LANGUAGE_PACK, RegistryKind.GIT_HOST, RegistryKind.PM_TOOL, RegistryKind.AI_TOOL]` (the order of I-T01-03).\n- `RegistryKind(\"git_host\") is RegistryKind.GIT_HOST`. An unknown value raises Python's own `ValueError`.\n- `group` values:\n  - `RegistryKind.LANGUAGE_PACK.group == \"hscaffold.language_packs\"`\n  - `RegistryKind.GIT_HOST.group == \"hscaffold.git_hosts\"`\n  - `RegistryKind.PM_TOOL.group == \"hscaffold.pm_tools\"`\n  - `RegistryKind.AI_TOOL.group == \"hscaffold.ai_tools\"`\n- The class docstring lists the four members under `Attributes:`. `group` has its own Google docstring with `Returns:`.\n- Tests: `tests/models/registry/test_enums.py`, one class `TestEnums`.",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "SERegistryError family in registry/exceptions",
    "agent": "implementer",
    "depends_on": [
      "K04"
    ],
    "files": [
      "src/hscaffold/registry/exceptions/__init__.py",
      "src/hscaffold/registry/exceptions/registry_errors.py"
    ],
    "brief": "Create the registry's error family, `src/hscaffold/registry/exceptions/registry_errors.py`, and its package `__init__.py`, which re-exports the five classes through a sorted `__all__`, exactly as pinned.\n\nSpecifications:\n- I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#errors): one family in `registry_errors.py`, exit 2 for an unknown name and 1 for a package that fails to import.\n- REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)\n- D36 (docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md): the owner's notes in TICKET.md. Every error is built on T0.08's `SEError`, never another root, and the family lives in `src/hscaffold/registry/exceptions/`.\n- AGENT.md, Exceptions and File shape: the family base first, then its subclasses, sorted by name.\n\nEach class has a docstring in the pinned form. `SERegistryUnknownNameError` lists `EXIT_CODE` under `Attributes:`. The `__init__.py` has no group comments.\n\nThe tests are `tests/registry/exceptions/test_registry_errors.py`, written by K04: make them pass, and do not change them.\n\nInterface (the tests and the code meet on it): Built on T0.08's roots in `hscaffold.exceptions`:\n- `SEException(Exception)` with `__init__(self, cause: str, action: str)`, the attributes `cause` and `action` (stripped), the property `message` (`f\"{cause}\\n{action}\"`) and the property `exit_code` (the class's `EXIT_CODE`)\n- `SEError(SEException)`, with `EXIT_CODE = ExitCode.FAILURE`\n- `ExitCode` in `hscaffold.exceptions.enums` (`FAILURE=1`, `SUCCESS=0`, `USAGE=2`)\n\nPackage `hscaffold.registry.exceptions`: `src/hscaffold/registry/exceptions/__init__.py` re-exports, through a sorted `__all__`, the classes of `src/hscaffold/registry/exceptions/registry_errors.py`, in this order in the file:\n- `SERegistryError(SEError)`: `Base class for every error raised while finding or loading a pack or an adapter.` Its `EXIT_CODE` is inherited: `ExitCode.FAILURE`.\n- `SERegistryContractError(SERegistryError)`: `Raised when a pack or an adapter fails the interface check of its kind.` (no interface version, an unsupported one, a missing operation, or a target that is not a class). Exit code `FAILURE`.\n- `SERegistryDuplicateNameError(SERegistryError)`: `Raised when two packages register the same name for one kind.` Exit code `FAILURE`.\n- `SERegistryImportError(SERegistryError)`: `Raised when a pack or an adapter fails to import.` Exit code `FAILURE`.\n- `SERegistryUnknownNameError(SERegistryError)`: `Raised when a name is asked for and is not installed.` It declares `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE` (2).\n\nAll keep `SEException`'s constructor `(cause: str, action: str)`, and none adds a method.\n\n`__all__ == [\"SERegistryContractError\", \"SERegistryDuplicateNameError\", \"SERegistryError\", \"SERegistryImportError\", \"SERegistryUnknownNameError\"]`.\n\nTests: `tests/registry/exceptions/test_registry_errors.py`, one class `TestRegistryErrors`.",
    "done_when": "`uv run pytest tests/registry/exceptions/test_registry_errors.py -n 2` passes. `uv run pytest tests/conventions -n 2` passes. `uv run ruff check src/hscaffold/registry/exceptions` passes. `uv run ruff format --check src/hscaffold/registry/exceptions` passes. `uv run mypy src/hscaffold` passes.",
    "interface": "Built on T0.08's roots in `hscaffold.exceptions`:\n- `SEException(Exception)` with `__init__(self, cause: str, action: str)`, the attributes `cause` and `action` (stripped), the property `message` (`f\"{cause}\\n{action}\"`) and the property `exit_code` (the class's `EXIT_CODE`)\n- `SEError(SEException)`, with `EXIT_CODE = ExitCode.FAILURE`\n- `ExitCode` in `hscaffold.exceptions.enums` (`FAILURE=1`, `SUCCESS=0`, `USAGE=2`)\n\nPackage `hscaffold.registry.exceptions`: `src/hscaffold/registry/exceptions/__init__.py` re-exports, through a sorted `__all__`, the classes of `src/hscaffold/registry/exceptions/registry_errors.py`, in this order in the file:\n- `SERegistryError(SEError)`: `Base class for every error raised while finding or loading a pack or an adapter.` Its `EXIT_CODE` is inherited: `ExitCode.FAILURE`.\n- `SERegistryContractError(SERegistryError)`: `Raised when a pack or an adapter fails the interface check of its kind.` (no interface version, an unsupported one, a missing operation, or a target that is not a class). Exit code `FAILURE`.\n- `SERegistryDuplicateNameError(SERegistryError)`: `Raised when two packages register the same name for one kind.` Exit code `FAILURE`.\n- `SERegistryImportError(SERegistryError)`: `Raised when a pack or an adapter fails to import.` Exit code `FAILURE`.\n- `SERegistryUnknownNameError(SERegistryError)`: `Raised when a name is asked for and is not installed.` It declares `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE` (2).\n\nAll keep `SEException`'s constructor `(cause: str, action: str)`, and none adds a method.\n\n`__all__ == [\"SERegistryContractError\", \"SERegistryDuplicateNameError\", \"SERegistryError\", \"SERegistryImportError\", \"SERegistryUnknownNameError\"]`.\n\nTests: `tests/registry/exceptions/test_registry_errors.py`, one class `TestRegistryErrors`.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "RegistryEntry model and its exceptions",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K08"
    ],
    "files": [
      "src/hscaffold/models/registry/entries/__init__.py",
      "src/hscaffold/models/registry/entries/entry.py",
      "src/hscaffold/models/registry/entries/exceptions/__init__.py",
      "src/hscaffold/models/registry/entries/exceptions/registry_entry_exceptions.py"
    ],
    "brief": "Create the Pydantic model `RegistryEntry` in `src/hscaffold/models/registry/entries/entry.py`, with its exceptions in `entries/exceptions/registry_entry_exceptions.py`, re-exported by `entries/exceptions/__init__.py`, exactly as pinned.\n\nSpecifications:\n- D37 (docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md):\n  - Pydantic, never a dataclass\n  - in `models/<domain>/<entity>/`\n  - no `@classmethod`, validators included\n  - imports only `pydantic`, `typing`, `hscaffold.models` and `hscaffold.exceptions`\n  - never logs\n- I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#data-exchanged): a name, a package, its version and the interface version.\n- REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)\n- D36 (docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md): the owner's note on exceptions. A model's exceptions derive from `SEInvalidModelException` and sit beside the model.\n- AGENT.md, Pydantic models, Exceptions, Messages and Docstrings\n\nUse the `exception-and-log-messages` skill for every `raise`.\n\nThe rules:\n- every field has `Field(description=...)` and its own `validate_<field>` with `mode=\"before\"`\n- reject `bool` where a str is expected\n- strip strings and reject empty ones\n- `extra=\"forbid\"`, `frozen=True`\n\nIf two validators repeat the same stripping logic, write it once in a private helper of the class.\n\nThe tests are `tests/models/registry/entries/test_entry.py`, written by K02: make them pass, and do not change them.\n\nInterface (the tests and the code meet on it): Built on:\n- `hscaffold.models.registry.enums.RegistryKind(StrEnum)`, with members in this order: `LANGUAGE_PACK=\"language_pack\"`, `GIT_HOST=\"git_host\"`, `PM_TOOL=\"pm_tool\"`, `AI_TOOL=\"ai_tool\"`. Its property `group` returns `f\"hscaffold.{value}s\"`.\n- T0.08's roots in `hscaffold.exceptions`: `SEException(Exception)` with `__init__(self, cause: str, action: str)`, the attributes `cause`, `action`, the property `message` (cause, a newline, then action) and the property `exit_code`; `SEError(SEException)`; `SEInvalidModelException(SEException)` with `EXIT_CODE = ExitCode.USAGE`. `ExitCode` is in `hscaffold.exceptions.enums` (`FAILURE=1`, `SUCCESS=0`, `USAGE=2`).\n\nModule `hscaffold.models.registry.entries.entry` (`src/hscaffold/models/registry/entries/entry.py`, with an empty `src/hscaffold/models/registry/entries/__init__.py`):\n\n```python\nclass RegistryEntry(BaseModel):\n    model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    kind: RegistryKind\n    name: str\n    target: str\n    package: str\n    package_version: str\n    interface_version: Optional[str] = None\n```\n\nIt is one installed entry point of one kind and, once described, the interface version its class speaks. Every field has `Field(description=...)` and its own `@field_validator(\"<field>\", mode=\"before\")` named `validate_<field>`, with no `@classmethod`. The field rules:\n- `kind`: accepts a `RegistryKind` or its string value (`\"git_host\"`). Anything else, `None` included, raises `SERegistryEntryInvalidKind`.\n- `name`: the entry point's name, the id used in `harness.yaml`. It is stripped. A non-str (bool and int included), `None`, or a string empty after stripping raises `SERegistryEntryInvalidName`.\n- `target`: the entry point's value, `\"module.path:ClassName\"`. It is stripped and must hold exactly one `:` with a non-empty module part and a non-empty attribute part, both stripped. Otherwise, `None` and non-str included, it raises `SERegistryEntryInvalidTarget`.\n- `package`: the name of the distribution that declares it. It must be a non-empty str once stripped, else `SERegistryEntryInvalidPackage`.\n- `package_version`: that distribution's version. It must be a non-empty str once stripped, else `SERegistryEntryInvalidPackageVersion`.\n- `interface_version`: the version the class declares; it is `None` until the entry is described. `None` stays `None`. A str is stripped and must not be empty. Anything else (bool and int included) raises `SERegistryEntryInvalidInterfaceVersion`.\n- An unknown key, or a missing required field, raises `pydantic.ValidationError`.\n\nExceptions are in `src/hscaffold/models/registry/entries/exceptions/registry_entry_exceptions.py`, re-exported by `src/hscaffold/models/registry/entries/exceptions/__init__.py` through a sorted `__all__`. Import them from `hscaffold.models.registry.entries.exceptions`:\n- `SEInvalidRegistryEntryException(SEInvalidModelException)` comes first in the file, with the docstring `Exception raised when an invalid RegistryEntry is provided.`\n- Then these, sorted by name, each subclassing `SEInvalidRegistryEntryException`: `SERegistryEntryInvalidInterfaceVersion`, `SERegistryEntryInvalidKind`, `SERegistryEntryInvalidName`, `SERegistryEntryInvalidPackage`, `SERegistryEntryInvalidPackageVersion`, `SERegistryEntryInvalidTarget`.\n- All keep `SEException`'s constructor `(cause: str, action: str)`. A field error's cause reads `Invalid <field>: {value!r}.` and its action starts with `Must be`. `exit_code` is `ExitCode.USAGE` (inherited).\n\nThe module imports only `pydantic`, `typing`, `hscaffold.models` and `hscaffold.exceptions`, and never logs.\n\nTests: `tests/models/registry/entries/test_entry.py`, one class `TestRegistryEntry`.",
    "done_when": "`uv run pytest tests/models/registry/entries/test_entry.py -n 2` passes. `uv run pytest tests/conventions -n 2` passes. `uv run ruff check src/hscaffold/models/registry/entries` passes. `uv run ruff format --check src/hscaffold/models/registry/entries` passes. `uv run mypy src/hscaffold` passes.",
    "interface": "Built on:\n- `hscaffold.models.registry.enums.RegistryKind(StrEnum)`, with members in this order: `LANGUAGE_PACK=\"language_pack\"`, `GIT_HOST=\"git_host\"`, `PM_TOOL=\"pm_tool\"`, `AI_TOOL=\"ai_tool\"`. Its property `group` returns `f\"hscaffold.{value}s\"`.\n- T0.08's roots in `hscaffold.exceptions`: `SEException(Exception)` with `__init__(self, cause: str, action: str)`, the attributes `cause`, `action`, the property `message` (cause, a newline, then action) and the property `exit_code`; `SEError(SEException)`; `SEInvalidModelException(SEException)` with `EXIT_CODE = ExitCode.USAGE`. `ExitCode` is in `hscaffold.exceptions.enums` (`FAILURE=1`, `SUCCESS=0`, `USAGE=2`).\n\nModule `hscaffold.models.registry.entries.entry` (`src/hscaffold/models/registry/entries/entry.py`, with an empty `src/hscaffold/models/registry/entries/__init__.py`):\n\n```python\nclass RegistryEntry(BaseModel):\n    model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    kind: RegistryKind\n    name: str\n    target: str\n    package: str\n    package_version: str\n    interface_version: Optional[str] = None\n```\n\nIt is one installed entry point of one kind and, once described, the interface version its class speaks. Every field has `Field(description=...)` and its own `@field_validator(\"<field>\", mode=\"before\")` named `validate_<field>`, with no `@classmethod`. The field rules:\n- `kind`: accepts a `RegistryKind` or its string value (`\"git_host\"`). Anything else, `None` included, raises `SERegistryEntryInvalidKind`.\n- `name`: the entry point's name, the id used in `harness.yaml`. It is stripped. A non-str (bool and int included), `None`, or a string empty after stripping raises `SERegistryEntryInvalidName`.\n- `target`: the entry point's value, `\"module.path:ClassName\"`. It is stripped and must hold exactly one `:` with a non-empty module part and a non-empty attribute part, both stripped. Otherwise, `None` and non-str included, it raises `SERegistryEntryInvalidTarget`.\n- `package`: the name of the distribution that declares it. It must be a non-empty str once stripped, else `SERegistryEntryInvalidPackage`.\n- `package_version`: that distribution's version. It must be a non-empty str once stripped, else `SERegistryEntryInvalidPackageVersion`.\n- `interface_version`: the version the class declares; it is `None` until the entry is described. `None` stays `None`. A str is stripped and must not be empty. Anything else (bool and int included) raises `SERegistryEntryInvalidInterfaceVersion`.\n- An unknown key, or a missing required field, raises `pydantic.ValidationError`.\n\nExceptions are in `src/hscaffold/models/registry/entries/exceptions/registry_entry_exceptions.py`, re-exported by `src/hscaffold/models/registry/entries/exceptions/__init__.py` through a sorted `__all__`. Import them from `hscaffold.models.registry.entries.exceptions`:\n- `SEInvalidRegistryEntryException(SEInvalidModelException)` comes first in the file, with the docstring `Exception raised when an invalid RegistryEntry is provided.`\n- Then these, sorted by name, each subclassing `SEInvalidRegistryEntryException`: `SERegistryEntryInvalidInterfaceVersion`, `SERegistryEntryInvalidKind`, `SERegistryEntryInvalidName`, `SERegistryEntryInvalidPackage`, `SERegistryEntryInvalidPackageVersion`, `SERegistryEntryInvalidTarget`.\n- All keep `SEException`'s constructor `(cause: str, action: str)`. A field error's cause reads `Invalid <field>: {value!r}.` and its action starts with `Must be`. `exit_code` is `ExitCode.USAGE` (inherited).\n\nThe module imports only `pydantic`, `typing`, `hscaffold.models` and `hscaffold.exceptions`, and never logs.\n\nTests: `tests/models/registry/entries/test_entry.py`, one class `TestRegistryEntry`.",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "RegistryContract model and its exceptions",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K08"
    ],
    "files": [
      "src/hscaffold/models/registry/contracts/__init__.py",
      "src/hscaffold/models/registry/contracts/contract.py",
      "src/hscaffold/models/registry/contracts/exceptions/__init__.py",
      "src/hscaffold/models/registry/contracts/exceptions/registry_contract_exceptions.py"
    ],
    "brief": "Create the Pydantic model `RegistryContract` in `src/hscaffold/models/registry/contracts/contract.py`, with its exceptions in `contracts/exceptions/registry_contract_exceptions.py`, re-exported by `contracts/exceptions/__init__.py`, exactly as pinned.\n\nSpecifications:\n- I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#versioning): each kind's interface has a version, and the engine supports the current one and the one before it.\n  - The default `[\"1\"]` is the Proposed example of I-T01-03, kept until the kinds' interfaces of P1 and P2 exist; record it in the class's `Notes:`.\n- REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)\n- D37 (docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md): Pydantic, no `@classmethod`, imports only `hscaffold.models` and `hscaffold.exceptions`, never logs.\n- D36 (docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md): the model exceptions derive from `SEInvalidModelException`.\n- AGENT.md, Pydantic models, Exceptions and Messages\n\nUse the `exception-and-log-messages` skill for every `raise`. Use a `default_factory` or a validator for the list defaults, never a shared mutable default. A constant goes in a `ClassVar` in `UPPER_CASE`.\n\nThe tests are `tests/models/registry/contracts/test_contract.py`, written by K03: make them pass, and do not change them.\n\nInterface (the tests and the code meet on it): Built on:\n- `hscaffold.models.registry.enums.RegistryKind(StrEnum)`, with members in this order: `LANGUAGE_PACK=\"language_pack\"`, `GIT_HOST=\"git_host\"`, `PM_TOOL=\"pm_tool\"`, `AI_TOOL=\"ai_tool\"`. Its property `group` returns `f\"hscaffold.{value}s\"`.\n- T0.08's roots in `hscaffold.exceptions`: `SEException(Exception)` with `__init__(self, cause: str, action: str)`, the attributes `cause`, `action`, `message` and `exit_code`; `SEInvalidModelException(SEException)` with `EXIT_CODE = ExitCode.USAGE`. `ExitCode` is in `hscaffold.exceptions.enums` (`FAILURE=1`, `SUCCESS=0`, `USAGE=2`).\n\nModule `hscaffold.models.registry.contracts.contract` (`src/hscaffold/models/registry/contracts/contract.py`, with an empty `src/hscaffold/models/registry/contracts/__init__.py`):\n\n```python\nclass RegistryContract(BaseModel):\n    model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    kind: RegistryKind\n    interface_versions: List[str]  # default [\"1\"]\n    operations: List[str]          # default []\n```\n\nIt is what the engine asks of every implementation of one kind. Every field has `Field(description=...)` and its own `@field_validator(\"<field>\", mode=\"before\")` named `validate_<field>`, with no `@classmethod`. The field rules:\n- `kind`: required. Accepts a `RegistryKind` or its string value. Anything else, `None` included, raises `SERegistryContractInvalidKind`.\n- `interface_versions`: the interface versions the engine speaks for that kind, the current one then the one before it. The default is `[\"1\"]`, and `None` becomes `[\"1\"]`. It must be a list (a str is refused) of str items, each stripped and non-empty, with no duplicates, and the list must not be empty. Otherwise it raises `SERegistryContractInvalidInterfaceVersions`.\n- `operations`: the names of the methods an implementation must have. The default is `[]`, and `None` becomes `[]`. It must be a list (a str is refused) of str items, each stripped, non-empty and a valid Python identifier (`str.isidentifier()`), with no duplicates. Otherwise it raises `SERegistryContractInvalidOperations`.\n- An unknown key, or a missing `kind`, raises `pydantic.ValidationError`.\n\nExceptions are in `src/hscaffold/models/registry/contracts/exceptions/registry_contract_exceptions.py`, re-exported by `src/hscaffold/models/registry/contracts/exceptions/__init__.py` through a sorted `__all__`. Import them from `hscaffold.models.registry.contracts.exceptions`:\n- `SEInvalidRegistryContractException(SEInvalidModelException)` comes first, with the docstring `Exception raised when an invalid RegistryContract is provided.`\n- Then these, sorted, each subclassing `SEInvalidRegistryContractException`: `SERegistryContractInvalidInterfaceVersions`, `SERegistryContractInvalidKind`, `SERegistryContractInvalidOperations`.\n- All keep the constructor `(cause: str, action: str)`. The cause reads `Invalid <field>: {value!r}.` and the action starts with `Must be`. `exit_code` is `ExitCode.USAGE`.\n\nThe module imports only `pydantic`, `typing`, `hscaffold.models` and `hscaffold.exceptions`, and never logs.\n\nTests: `tests/models/registry/contracts/test_contract.py`, one class `TestRegistryContract`.",
    "done_when": "`uv run pytest tests/models/registry/contracts/test_contract.py -n 2` passes. `uv run pytest tests/conventions -n 2` passes. `uv run ruff check src/hscaffold/models/registry/contracts` passes. `uv run ruff format --check src/hscaffold/models/registry/contracts` passes. `uv run mypy src/hscaffold` passes.",
    "interface": "Built on:\n- `hscaffold.models.registry.enums.RegistryKind(StrEnum)`, with members in this order: `LANGUAGE_PACK=\"language_pack\"`, `GIT_HOST=\"git_host\"`, `PM_TOOL=\"pm_tool\"`, `AI_TOOL=\"ai_tool\"`. Its property `group` returns `f\"hscaffold.{value}s\"`.\n- T0.08's roots in `hscaffold.exceptions`: `SEException(Exception)` with `__init__(self, cause: str, action: str)`, the attributes `cause`, `action`, `message` and `exit_code`; `SEInvalidModelException(SEException)` with `EXIT_CODE = ExitCode.USAGE`. `ExitCode` is in `hscaffold.exceptions.enums` (`FAILURE=1`, `SUCCESS=0`, `USAGE=2`).\n\nModule `hscaffold.models.registry.contracts.contract` (`src/hscaffold/models/registry/contracts/contract.py`, with an empty `src/hscaffold/models/registry/contracts/__init__.py`):\n\n```python\nclass RegistryContract(BaseModel):\n    model_config = ConfigDict(extra=\"forbid\", frozen=True)\n    kind: RegistryKind\n    interface_versions: List[str]  # default [\"1\"]\n    operations: List[str]          # default []\n```\n\nIt is what the engine asks of every implementation of one kind. Every field has `Field(description=...)` and its own `@field_validator(\"<field>\", mode=\"before\")` named `validate_<field>`, with no `@classmethod`. The field rules:\n- `kind`: required. Accepts a `RegistryKind` or its string value. Anything else, `None` included, raises `SERegistryContractInvalidKind`.\n- `interface_versions`: the interface versions the engine speaks for that kind, the current one then the one before it. The default is `[\"1\"]`, and `None` becomes `[\"1\"]`. It must be a list (a str is refused) of str items, each stripped and non-empty, with no duplicates, and the list must not be empty. Otherwise it raises `SERegistryContractInvalidInterfaceVersions`.\n- `operations`: the names of the methods an implementation must have. The default is `[]`, and `None` becomes `[]`. It must be a list (a str is refused) of str items, each stripped, non-empty and a valid Python identifier (`str.isidentifier()`), with no duplicates. Otherwise it raises `SERegistryContractInvalidOperations`.\n- An unknown key, or a missing `kind`, raises `pydantic.ValidationError`.\n\nExceptions are in `src/hscaffold/models/registry/contracts/exceptions/registry_contract_exceptions.py`, re-exported by `src/hscaffold/models/registry/contracts/exceptions/__init__.py` through a sorted `__all__`. Import them from `hscaffold.models.registry.contracts.exceptions`:\n- `SEInvalidRegistryContractException(SEInvalidModelException)` comes first, with the docstring `Exception raised when an invalid RegistryContract is provided.`\n- Then these, sorted, each subclassing `SEInvalidRegistryContractException`: `SERegistryContractInvalidInterfaceVersions`, `SERegistryContractInvalidKind`, `SERegistryContractInvalidOperations`.\n- All keep the constructor `(cause: str, action: str)`. The cause reads `Invalid <field>: {value!r}.` and the action starts with `Must be`. `exit_code` is `ExitCode.USAGE`.\n\nThe module imports only `pydantic`, `typing`, `hscaffold.models` and `hscaffold.exceptions`, and never logs.\n\nTests: `tests/models/registry/contracts/test_contract.py`, one class `TestRegistryContract`.",
    "wave": 3
  },
  {
    "id": "K12",
    "title": "EntryPointScanner: read the entry points of one kind",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/registry/entry_point_scanner.py"
    ],
    "brief": "Create `EntryPointScanner` in `src/hscaffold/registry/entry_point_scanner.py`, exactly as part 1 of the pinned interface says. It reads the Python entry points of one kind's group from the installed distributions, through `importlib.metadata`, and imports nothing.\n\nSpecifications:\n- REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md): first-party and third-party packages found through the same entry points, with no list of names in the engine.\n- I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md):\n  - Operations: the groups and `reload`'s duplicated-name error\n  - Data exchanged: never import a pack before it is asked for\n- D3 (docs/specs/06-decisions/product/d3-language-packs.md)\n- D37 (docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md): `registry/` keeps the behaviour, and the models come from `hscaffold.models.registry`.\n- NFR-MAINT-02 (docs/specs/05-non-functional/maintainability.md)\n- AGENT.md, Logging, Messages, File shape and Docstrings\n\nThe rules:\n- the logger is the last constructor argument, `self.logger = logger if logger else getLogger(__name__)`\n- lazy log arguments\n- `ERROR` just before the raise\n- `DEBUG` for each entry found, `INFO` for what one scan found\n- the two banners of 28 `#`\n- private helpers start with `_`\n- import exceptions from `hscaffold.registry.exceptions`\n- no string literal of a pack or adapter name\n\nUse the `exception-and-log-messages` skill.\n\nTwo equal distributions (the same `package` and `name`) found on two paths are not a duplicate. Python is 3.11 or newer: use `distributions(path=...)` and `Distribution.entry_points`.\n\nThe tests are `tests/registry/test_entry_point_scanner.py`, with its fixtures in `tests/registry/conftest.py` and `tests/registry/throw_away_package.py`, written by K05: make them pass, and do not change them.\n\nInterface (the tests and the code meet on it): Built on:\n- `RegistryKind` (`hscaffold.models.registry.enums`): a `StrEnum` with members in this order: `LANGUAGE_PACK=\"language_pack\"`, `GIT_HOST=\"git_host\"`, `PM_TOOL=\"pm_tool\"`, `AI_TOOL=\"ai_tool\"`. Its property `group` returns `f\"hscaffold.{value}s\"`, for example `\"hscaffold.language_packs\"`.\n- `RegistryEntry` (`hscaffold.models.registry.entries.entry`): a frozen Pydantic model, `extra=\"forbid\"`, with the fields `kind: RegistryKind`, `name: str`, `target: str` (`\"module:Class\"`), `package: str`, `package_version: str` and `interface_version: Optional[str] = None`.\n- `RegistryContract` (`hscaffold.models.registry.contracts.contract`): a frozen Pydantic model with the fields `kind: RegistryKind`, `interface_versions: List[str] = [\"1\"]` and `operations: List[str] = []`.\n- `ContractVerifier` (`hscaffold.registry.contract_verifier`): `VERSION_ATTRIBUTE: ClassVar[str] = \"INTERFACE_VERSION\"`; `__init__(self, logger: Optional[Logger] = None) -> None`; `verify(self, entry: RegistryEntry, implementation: type, contract: RegistryContract) -> str` returns the class's `INTERFACE_VERSION` and raises `SERegistryContractError` (no or non-str version, a version not in `contract.interface_versions`, a missing or non-callable operation).\n- The errors of `hscaffold.registry.exceptions`: `SERegistryError(SEError)`, `SERegistryContractError`, `SERegistryDuplicateNameError`, `SERegistryImportError` and `SERegistryUnknownNameError` (`EXIT_CODE = ExitCode.USAGE`, 2; the others `ExitCode.FAILURE`, 1). All have `SEException`'s constructor `(cause: str, action: str)` and its `cause`, `action`, `message` and `exit_code`.\n\n1. Module `hscaffold.registry.entry_point_scanner` (`src/hscaffold/registry/entry_point_scanner.py`):\n\n```python\nclass EntryPointScanner:\n    def __init__(self, paths: Optional[List[str]] = None, logger: Optional[Logger] = None) -> None: ...\n    def scan(self, kind: RegistryKind) -> List[RegistryEntry]: ...\n```\n\n- `paths` are the folders searched for installed distributions. `None` means `sys.path`, the default of `importlib.metadata.distributions()`.\n- `scan` returns one `RegistryEntry` per entry point of the group `kind.group`, from every distribution of `importlib.metadata.distributions(path=paths)` (or `distributions()` when `paths` is `None`). Each entry has:\n  - `kind`\n  - `name` = the entry point's name\n  - `target` = the entry point's value\n  - `package` = the distribution's `Name` metadata\n  - `package_version` = the distribution's version\n  - `interface_version=None`\n- The entries are sorted by name. `scan` never imports a target (`EntryPoint.load` is never called).\n- The same package declaring the same name twice (one distribution found on two paths) yields one entry.\n- Two different packages declaring the same name in the group raise `SERegistryDuplicateNameError`, whose `cause` holds the name, the kind's value and both package names.\n\n2. Module `hscaffold.registry.registry` (`src/hscaffold/registry/registry.py`):\n\n```python\nclass Registry:\n    def __init__(self, contracts: Optional[List[RegistryContract]] = None, scanner: Optional[EntryPointScanner] = None, verifier: Optional[ContractVerifier] = None, logger: Optional[Logger] = None) -> None: ...\n    def kinds(self) -> List[RegistryKind]: ...\n    def names(self, kind: RegistryKind) -> List[str]: ...\n    def get(self, kind: RegistryKind, name: str) -> type: ...\n    def describe(self, kind: RegistryKind, name: str) -> RegistryEntry: ...\n    def check(self, kind: RegistryKind, name: str) -> str: ...\n    def reload(self) -> None: ...\n```\n\nThe constructor:\n- `contracts`: a kind with no contract given gets `RegistryContract(kind=kind)`, so `None` means one default contract per kind.\n- `scanner`: `None` means `EntryPointScanner()`.\n- `verifier`: `None` means `ContractVerifier()`.\n- It reads nothing. Entry points are read at the first call that needs them, and again on each `reload()`.\n\nThe methods:\n- `kinds()`: returns `list(RegistryKind)`.\n- `names(kind)`: the installed names of the kind, sorted, or `[]`. It imports nothing.\n- `get(kind, name)`:\n  - It loads the entry's target with `importlib.metadata.EntryPoint(name=entry.name, value=entry.target, group=kind.group).load()`, checks it with `verifier.verify(entry, loaded, contract_of_kind)`, and returns the class.\n  - A name not installed for the kind raises `SERegistryUnknownNameError`. Its `cause` holds the name, the kind's value and every installed name of the kind, or says that none is installed.\n  - Any exception raised while importing the target is re-raised as `SERegistryImportError` (raised `from` the error). Its `cause` holds the package name and the error's type and message.\n  - A loaded object that is not a class raises `SERegistryContractError`, which names it.\n  - The errors of `verify` propagate.\n  - A package that fails to load never affects `names()` or `get()` of another name.\n- `describe(kind, name)`: returns the scanned entry with `interface_version` set to the version `verify` returned. It raises as `get`.\n- `check(kind, name)`: returns the interface version the class speaks, as `verify` returned it. It raises as `get`.\n- `reload()`: reads the entry points of every kind again through `scanner.scan`. It raises `SERegistryDuplicateNameError` from the scanner. The first `names`, `get`, `describe` or `check` reads them the same way, so it raises the same error.\n\n3. Test fixtures, in the test-writer's own files:\n- `tests/registry/throw_away_package.py`:\n\n```python\nclass ThrowAwayPackage:\n    def __init__(self, site: Path, package: str, version: str = \"1.0.0\") -> None: ...\n    def declare(self, group: str, name: str, target: str) -> ThrowAwayPackage: ...  # one entry point line\n    def module(self, module: str, source: str) -> ThrowAwayPackage: ...  # writes <site>/<module>.py\n    def install(self) -> None: ...  # writes <site>/<package with - as _>-<version>.dist-info/{METADATA,entry_points.txt}, then importlib.invalidate_caches()\n```\n\n- `tests/registry/conftest.py`:\n  - fixture `site(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]`: an empty folder put first on `sys.path` with `monkeypatch.syspath_prepend`. At teardown, the modules loaded from it are removed from `sys.modules`.\n  - fixture `install_package(site: Path) -> Callable[[str], ThrowAwayPackage]`: returns a function that builds `ThrowAwayPackage(site, package)` from a package name.\n- An implementation class declares `INTERFACE_VERSION = \"1\"` as a class attribute.\n\nTests: `tests/registry/test_entry_point_scanner.py` (class `TestEntryPointScanner`) and `tests/registry/test_registry.py` (class `TestRegistry`).",
    "done_when": "`uv run pytest tests/registry/test_entry_point_scanner.py -n 2` passes. `uv run pytest tests/conventions -n 2` passes. `uv run ruff check src/hscaffold/registry/entry_point_scanner.py` passes. `uv run ruff format --check src/hscaffold/registry/entry_point_scanner.py` passes. `uv run mypy src/hscaffold` passes.",
    "interface": "Built on:\n- `RegistryKind` (`hscaffold.models.registry.enums`): a `StrEnum` with members in this order: `LANGUAGE_PACK=\"language_pack\"`, `GIT_HOST=\"git_host\"`, `PM_TOOL=\"pm_tool\"`, `AI_TOOL=\"ai_tool\"`. Its property `group` returns `f\"hscaffold.{value}s\"`, for example `\"hscaffold.language_packs\"`.\n- `RegistryEntry` (`hscaffold.models.registry.entries.entry`): a frozen Pydantic model, `extra=\"forbid\"`, with the fields `kind: RegistryKind`, `name: str`, `target: str` (`\"module:Class\"`), `package: str`, `package_version: str` and `interface_version: Optional[str] = None`.\n- `RegistryContract` (`hscaffold.models.registry.contracts.contract`): a frozen Pydantic model with the fields `kind: RegistryKind`, `interface_versions: List[str] = [\"1\"]` and `operations: List[str] = []`.\n- `ContractVerifier` (`hscaffold.registry.contract_verifier`): `VERSION_ATTRIBUTE: ClassVar[str] = \"INTERFACE_VERSION\"`; `__init__(self, logger: Optional[Logger] = None) -> None`; `verify(self, entry: RegistryEntry, implementation: type, contract: RegistryContract) -> str` returns the class's `INTERFACE_VERSION` and raises `SERegistryContractError` (no or non-str version, a version not in `contract.interface_versions`, a missing or non-callable operation).\n- The errors of `hscaffold.registry.exceptions`: `SERegistryError(SEError)`, `SERegistryContractError`, `SERegistryDuplicateNameError`, `SERegistryImportError` and `SERegistryUnknownNameError` (`EXIT_CODE = ExitCode.USAGE`, 2; the others `ExitCode.FAILURE`, 1). All have `SEException`'s constructor `(cause: str, action: str)` and its `cause`, `action`, `message` and `exit_code`.\n\n1. Module `hscaffold.registry.entry_point_scanner` (`src/hscaffold/registry/entry_point_scanner.py`):\n\n```python\nclass EntryPointScanner:\n    def __init__(self, paths: Optional[List[str]] = None, logger: Optional[Logger] = None) -> None: ...\n    def scan(self, kind: RegistryKind) -> List[RegistryEntry]: ...\n```\n\n- `paths` are the folders searched for installed distributions. `None` means `sys.path`, the default of `importlib.metadata.distributions()`.\n- `scan` returns one `RegistryEntry` per entry point of the group `kind.group`, from every distribution of `importlib.metadata.distributions(path=paths)` (or `distributions()` when `paths` is `None`). Each entry has:\n  - `kind`\n  - `name` = the entry point's name\n  - `target` = the entry point's value\n  - `package` = the distribution's `Name` metadata\n  - `package_version` = the distribution's version\n  - `interface_version=None`\n- The entries are sorted by name. `scan` never imports a target (`EntryPoint.load` is never called).\n- The same package declaring the same name twice (one distribution found on two paths) yields one entry.\n- Two different packages declaring the same name in the group raise `SERegistryDuplicateNameError`, whose `cause` holds the name, the kind's value and both package names.\n\n2. Module `hscaffold.registry.registry` (`src/hscaffold/registry/registry.py`):\n\n```python\nclass Registry:\n    def __init__(self, contracts: Optional[List[RegistryContract]] = None, scanner: Optional[EntryPointScanner] = None, verifier: Optional[ContractVerifier] = None, logger: Optional[Logger] = None) -> None: ...\n    def kinds(self) -> List[RegistryKind]: ...\n    def names(self, kind: RegistryKind) -> List[str]: ...\n    def get(self, kind: RegistryKind, name: str) -> type: ...\n    def describe(self, kind: RegistryKind, name: str) -> RegistryEntry: ...\n    def check(self, kind: RegistryKind, name: str) -> str: ...\n    def reload(self) -> None: ...\n```\n\nThe constructor:\n- `contracts`: a kind with no contract given gets `RegistryContract(kind=kind)`, so `None` means one default contract per kind.\n- `scanner`: `None` means `EntryPointScanner()`.\n- `verifier`: `None` means `ContractVerifier()`.\n- It reads nothing. Entry points are read at the first call that needs them, and again on each `reload()`.\n\nThe methods:\n- `kinds()`: returns `list(RegistryKind)`.\n- `names(kind)`: the installed names of the kind, sorted, or `[]`. It imports nothing.\n- `get(kind, name)`:\n  - It loads the entry's target with `importlib.metadata.EntryPoint(name=entry.name, value=entry.target, group=kind.group).load()`, checks it with `verifier.verify(entry, loaded, contract_of_kind)`, and returns the class.\n  - A name not installed for the kind raises `SERegistryUnknownNameError`. Its `cause` holds the name, the kind's value and every installed name of the kind, or says that none is installed.\n  - Any exception raised while importing the target is re-raised as `SERegistryImportError` (raised `from` the error). Its `cause` holds the package name and the error's type and message.\n  - A loaded object that is not a class raises `SERegistryContractError`, which names it.\n  - The errors of `verify` propagate.\n  - A package that fails to load never affects `names()` or `get()` of another name.\n- `describe(kind, name)`: returns the scanned entry with `interface_version` set to the version `verify` returned. It raises as `get`.\n- `check(kind, name)`: returns the interface version the class speaks, as `verify` returned it. It raises as `get`.\n- `reload()`: reads the entry points of every kind again through `scanner.scan`. It raises `SERegistryDuplicateNameError` from the scanner. The first `names`, `get`, `describe` or `check` reads them the same way, so it raises the same error.\n\n3. Test fixtures, in the test-writer's own files:\n- `tests/registry/throw_away_package.py`:\n\n```python\nclass ThrowAwayPackage:\n    def __init__(self, site: Path, package: str, version: str = \"1.0.0\") -> None: ...\n    def declare(self, group: str, name: str, target: str) -> ThrowAwayPackage: ...  # one entry point line\n    def module(self, module: str, source: str) -> ThrowAwayPackage: ...  # writes <site>/<module>.py\n    def install(self) -> None: ...  # writes <site>/<package with - as _>-<version>.dist-info/{METADATA,entry_points.txt}, then importlib.invalidate_caches()\n```\n\n- `tests/registry/conftest.py`:\n  - fixture `site(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]`: an empty folder put first on `sys.path` with `monkeypatch.syspath_prepend`. At teardown, the modules loaded from it are removed from `sys.modules`.\n  - fixture `install_package(site: Path) -> Callable[[str], ThrowAwayPackage]`: returns a function that builds `ThrowAwayPackage(site, package)` from a package name.\n- An implementation class declares `INTERFACE_VERSION = \"1\"` as a class attribute.\n\nTests: `tests/registry/test_entry_point_scanner.py` (class `TestEntryPointScanner`) and `tests/registry/test_registry.py` (class `TestRegistry`).",
    "wave": 4
  },
  {
    "id": "K13",
    "title": "ContractVerifier: interface version and operations check",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K09",
      "K10",
      "K11"
    ],
    "files": [
      "src/hscaffold/registry/contract_verifier.py"
    ],
    "brief": "Create `ContractVerifier` in `src/hscaffold/registry/contract_verifier.py`, exactly as pinned. It checks a loaded pack or adapter class against its kind's `RegistryContract`:\n- its `INTERFACE_VERSION` is a str the engine speaks\n- every required operation is a callable attribute\n\nThe method is named `verify`, not `check`, because `Registry.check` lives in the same layer: classes of one layer that share a public method name share a base class (AGENT.md, File shape).\n\nSpecifications:\n- I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#versioning): the engine supports the current interface version and the one before it. One on an unsupported version is refused with the versions it needs and the ones the engine speaks, and never half loaded. `check` names the missing operation.\n- REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md): criterion 5\n- ticket acceptance criterion 4 (docs/tickets/T0.07/TICKET.md)\n- D36 (docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md): the owner's notes, errors on T0.08's roots, banners, the logger never passed\n- D37 (docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)\n- AGENT.md, Logging, Messages and Docstrings\n\nUse the `exception-and-log-messages` skill. The cause and action follow REQ-T09-06's form, cited by I-T01-03: the cause names the file, value or tool, and the action says what to do, for example to install a version of the package that speaks one of the listed versions.\n\nThe tests are `tests/registry/test_contract_verifier.py`, written by K06: make them pass, and do not change them.\n\nInterface (the tests and the code meet on it): Built on:\n- `RegistryKind` (`hscaffold.models.registry.enums`): a `StrEnum` with `LANGUAGE_PACK=\"language_pack\"`, `GIT_HOST=\"git_host\"`, `PM_TOOL=\"pm_tool\"` and `AI_TOOL=\"ai_tool\"`. Its property `group` returns `f\"hscaffold.{value}s\"`.\n- `RegistryEntry` (`hscaffold.models.registry.entries.entry`): a frozen Pydantic model with the fields `kind: RegistryKind`, `name: str`, `target: str` (`\"module:Class\"`), `package: str`, `package_version: str` and `interface_version: Optional[str] = None`.\n- `RegistryContract` (`hscaffold.models.registry.contracts.contract`): a frozen Pydantic model with the fields `kind: RegistryKind`, `interface_versions: List[str] = [\"1\"]` and `operations: List[str] = []`.\n- `SERegistryContractError(SERegistryError)` of `hscaffold.registry.exceptions` (`SERegistryError(SEError)`), with `SEException`'s constructor `(cause: str, action: str)` and its `cause`, `action`, `message` and `exit_code` (`ExitCode.FAILURE`).\n\nModule `hscaffold.registry.contract_verifier` (`src/hscaffold/registry/contract_verifier.py`):\n\n```python\nclass ContractVerifier:\n    VERSION_ATTRIBUTE: ClassVar[str] = \"INTERFACE_VERSION\"\n    def __init__(self, logger: Optional[Logger] = None) -> None: ...\n    def verify(self, entry: RegistryEntry, implementation: type, contract: RegistryContract) -> str: ...\n```\n\nIt checks a loaded class against the contract of its kind:\n- `VERSION_ATTRIBUTE` names the class attribute in which an implementation declares the interface version it speaks, a str such as `\"1\"`.\n- `verify` returns the implementation's `INTERFACE_VERSION` when it is a str in `contract.interface_versions` and every name of `contract.operations` is a callable attribute of the class.\n- It raises `SERegistryContractError` in three cases:\n  - The class has no `INTERFACE_VERSION`, or it is not a str. The `cause` holds `entry.name`, `entry.package` and every version of `contract.interface_versions`.\n  - The version is not in `contract.interface_versions`. The `cause` holds `entry.name`, `entry.package`, the version the class needs (its `INTERFACE_VERSION`) and every version the engine speaks.\n  - An operation is missing or not callable. The `cause` holds the operation's name (the first such one, in the contract's order), `entry.name` and `entry.package`.\n- It logs at `ERROR` just before each raise, and at `DEBUG` or `INFO` what it checked.\n\nTests: `tests/registry/test_contract_verifier.py`, one class `TestContractVerifier`.",
    "done_when": "`uv run pytest tests/registry/test_contract_verifier.py -n 2` passes. `uv run pytest tests/conventions -n 2` passes. `uv run ruff check src/hscaffold/registry/contract_verifier.py` passes. `uv run ruff format --check src/hscaffold/registry/contract_verifier.py` passes. `uv run mypy src/hscaffold` passes.",
    "interface": "Built on:\n- `RegistryKind` (`hscaffold.models.registry.enums`): a `StrEnum` with `LANGUAGE_PACK=\"language_pack\"`, `GIT_HOST=\"git_host\"`, `PM_TOOL=\"pm_tool\"` and `AI_TOOL=\"ai_tool\"`. Its property `group` returns `f\"hscaffold.{value}s\"`.\n- `RegistryEntry` (`hscaffold.models.registry.entries.entry`): a frozen Pydantic model with the fields `kind: RegistryKind`, `name: str`, `target: str` (`\"module:Class\"`), `package: str`, `package_version: str` and `interface_version: Optional[str] = None`.\n- `RegistryContract` (`hscaffold.models.registry.contracts.contract`): a frozen Pydantic model with the fields `kind: RegistryKind`, `interface_versions: List[str] = [\"1\"]` and `operations: List[str] = []`.\n- `SERegistryContractError(SERegistryError)` of `hscaffold.registry.exceptions` (`SERegistryError(SEError)`), with `SEException`'s constructor `(cause: str, action: str)` and its `cause`, `action`, `message` and `exit_code` (`ExitCode.FAILURE`).\n\nModule `hscaffold.registry.contract_verifier` (`src/hscaffold/registry/contract_verifier.py`):\n\n```python\nclass ContractVerifier:\n    VERSION_ATTRIBUTE: ClassVar[str] = \"INTERFACE_VERSION\"\n    def __init__(self, logger: Optional[Logger] = None) -> None: ...\n    def verify(self, entry: RegistryEntry, implementation: type, contract: RegistryContract) -> str: ...\n```\n\nIt checks a loaded class against the contract of its kind:\n- `VERSION_ATTRIBUTE` names the class attribute in which an implementation declares the interface version it speaks, a str such as `\"1\"`.\n- `verify` returns the implementation's `INTERFACE_VERSION` when it is a str in `contract.interface_versions` and every name of `contract.operations` is a callable attribute of the class.\n- It raises `SERegistryContractError` in three cases:\n  - The class has no `INTERFACE_VERSION`, or it is not a str. The `cause` holds `entry.name`, `entry.package` and every version of `contract.interface_versions`.\n  - The version is not in `contract.interface_versions`. The `cause` holds `entry.name`, `entry.package`, the version the class needs (its `INTERFACE_VERSION`) and every version the engine speaks.\n  - An operation is missing or not callable. The `cause` holds the operation's name (the first such one, in the contract's order), `entry.name` and `entry.package`.\n- It logs at `ERROR` just before each raise, and at `DEBUG` or `INFO` what it checked.\n\nTests: `tests/registry/test_contract_verifier.py`, one class `TestContractVerifier`.",
    "wave": 4
  },
  {
    "id": "K14",
    "title": "Registry: kinds, names, get, describe, check and reload",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K07",
      "K12",
      "K13"
    ],
    "files": [
      "src/hscaffold/registry/registry.py"
    ],
    "brief": "Create the `Registry` facade in `src/hscaffold/registry/registry.py`, exactly as part 2 of the pinned interface says. It is built on `EntryPointScanner` (K12) and `ContractVerifier` (K13), which exist already: do not change them. If one of them blocks you, report it in `blocked_by` (TKT-19).\n\nSpecifications:\n- REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md): criteria 1, 2, 5 and 6, and the Measure, no list of names in the engine.\n- I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md): Operations, Data exchanged (never import before asked, a broken package does not break the others), Errors (exit 2 for an unknown name, 1 for a failed import) and Versioning.\n- D3 (docs/specs/06-decisions/product/d3-language-packs.md)\n- D36 (docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md): the owner's notes. The registry runs nothing, so it is no runnable. Errors are on T0.08's roots, and `src/` never passes a logger when it creates a class: `EntryPointScanner()`, `ContractVerifier()`.\n- D37 (docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)\n- NFR-MAINT-02 (docs/specs/05-non-functional/maintainability.md)\n- NFR-PERF-01 (docs/specs/05-non-functional/performance.md#measure): listing imports nothing, so it stays fast\n- the ticket's acceptance criteria 1 to 4 (docs/tickets/T0.07/TICKET.md)\n- AGENT.md, Logging, Messages, Exceptions, File shape and Docstrings\n\nWrapping any failure of a third-party import is the one place where `except Exception as error` is allowed. Explain it under `Notes:`, log `type(error).__name__` at `ERROR`, and raise `SERegistryImportError(...) from error`. Use the `exception-and-log-messages` skill.\n\nThe file holds no string literal of a pack or adapter name: `tests/registry/test_name_list.py` (K07) checks this.\n\nThe tests are `tests/registry/test_registry.py` (K05) and `tests/registry/test_name_list.py` (K07): make them pass, and do not change them.\n\nInterface (the tests and the code meet on it): Built on:\n- `RegistryKind` (`hscaffold.models.registry.enums`): a `StrEnum` with members in this order: `LANGUAGE_PACK=\"language_pack\"`, `GIT_HOST=\"git_host\"`, `PM_TOOL=\"pm_tool\"`, `AI_TOOL=\"ai_tool\"`. Its property `group` returns `f\"hscaffold.{value}s\"`, for example `\"hscaffold.language_packs\"`.\n- `RegistryEntry` (`hscaffold.models.registry.entries.entry`): a frozen Pydantic model, `extra=\"forbid\"`, with the fields `kind: RegistryKind`, `name: str`, `target: str` (`\"module:Class\"`), `package: str`, `package_version: str` and `interface_version: Optional[str] = None`.\n- `RegistryContract` (`hscaffold.models.registry.contracts.contract`): a frozen Pydantic model with the fields `kind: RegistryKind`, `interface_versions: List[str] = [\"1\"]` and `operations: List[str] = []`.\n- `ContractVerifier` (`hscaffold.registry.contract_verifier`): `VERSION_ATTRIBUTE: ClassVar[str] = \"INTERFACE_VERSION\"`; `__init__(self, logger: Optional[Logger] = None) -> None`; `verify(self, entry: RegistryEntry, implementation: type, contract: RegistryContract) -> str` returns the class's `INTERFACE_VERSION` and raises `SERegistryContractError` (no or non-str version, a version not in `contract.interface_versions`, a missing or non-callable operation).\n- The errors of `hscaffold.registry.exceptions`: `SERegistryError(SEError)`, `SERegistryContractError`, `SERegistryDuplicateNameError`, `SERegistryImportError` and `SERegistryUnknownNameError` (`EXIT_CODE = ExitCode.USAGE`, 2; the others `ExitCode.FAILURE`, 1). All have `SEException`'s constructor `(cause: str, action: str)` and its `cause`, `action`, `message` and `exit_code`.\n\n1. Module `hscaffold.registry.entry_point_scanner` (`src/hscaffold/registry/entry_point_scanner.py`):\n\n```python\nclass EntryPointScanner:\n    def __init__(self, paths: Optional[List[str]] = None, logger: Optional[Logger] = None) -> None: ...\n    def scan(self, kind: RegistryKind) -> List[RegistryEntry]: ...\n```\n\n- `paths` are the folders searched for installed distributions. `None` means `sys.path`, the default of `importlib.metadata.distributions()`.\n- `scan` returns one `RegistryEntry` per entry point of the group `kind.group`, from every distribution of `importlib.metadata.distributions(path=paths)` (or `distributions()` when `paths` is `None`). Each entry has:\n  - `kind`\n  - `name` = the entry point's name\n  - `target` = the entry point's value\n  - `package` = the distribution's `Name` metadata\n  - `package_version` = the distribution's version\n  - `interface_version=None`\n- The entries are sorted by name. `scan` never imports a target (`EntryPoint.load` is never called).\n- The same package declaring the same name twice (one distribution found on two paths) yields one entry.\n- Two different packages declaring the same name in the group raise `SERegistryDuplicateNameError`, whose `cause` holds the name, the kind's value and both package names.\n\n2. Module `hscaffold.registry.registry` (`src/hscaffold/registry/registry.py`):\n\n```python\nclass Registry:\n    def __init__(self, contracts: Optional[List[RegistryContract]] = None, scanner: Optional[EntryPointScanner] = None, verifier: Optional[ContractVerifier] = None, logger: Optional[Logger] = None) -> None: ...\n    def kinds(self) -> List[RegistryKind]: ...\n    def names(self, kind: RegistryKind) -> List[str]: ...\n    def get(self, kind: RegistryKind, name: str) -> type: ...\n    def describe(self, kind: RegistryKind, name: str) -> RegistryEntry: ...\n    def check(self, kind: RegistryKind, name: str) -> str: ...\n    def reload(self) -> None: ...\n```\n\nThe constructor:\n- `contracts`: a kind with no contract given gets `RegistryContract(kind=kind)`, so `None` means one default contract per kind.\n- `scanner`: `None` means `EntryPointScanner()`.\n- `verifier`: `None` means `ContractVerifier()`.\n- It reads nothing. Entry points are read at the first call that needs them, and again on each `reload()`.\n\nThe methods:\n- `kinds()`: returns `list(RegistryKind)`.\n- `names(kind)`: the installed names of the kind, sorted, or `[]`. It imports nothing.\n- `get(kind, name)`:\n  - It loads the entry's target with `importlib.metadata.EntryPoint(name=entry.name, value=entry.target, group=kind.group).load()`, checks it with `verifier.verify(entry, loaded, contract_of_kind)`, and returns the class.\n  - A name not installed for the kind raises `SERegistryUnknownNameError`. Its `cause` holds the name, the kind's value and every installed name of the kind, or says that none is installed.\n  - Any exception raised while importing the target is re-raised as `SERegistryImportError` (raised `from` the error). Its `cause` holds the package name and the error's type and message.\n  - A loaded object that is not a class raises `SERegistryContractError`, which names it.\n  - The errors of `verify` propagate.\n  - A package that fails to load never affects `names()` or `get()` of another name.\n- `describe(kind, name)`: returns the scanned entry with `interface_version` set to the version `verify` returned. It raises as `get`.\n- `check(kind, name)`: returns the interface version the class speaks, as `verify` returned it. It raises as `get`.\n- `reload()`: reads the entry points of every kind again through `scanner.scan`. It raises `SERegistryDuplicateNameError` from the scanner. The first `names`, `get`, `describe` or `check` reads them the same way, so it raises the same error.\n\n3. Test fixtures, in the test-writer's own files:\n- `tests/registry/throw_away_package.py`:\n\n```python\nclass ThrowAwayPackage:\n    def __init__(self, site: Path, package: str, version: str = \"1.0.0\") -> None: ...\n    def declare(self, group: str, name: str, target: str) -> ThrowAwayPackage: ...  # one entry point line\n    def module(self, module: str, source: str) -> ThrowAwayPackage: ...  # writes <site>/<module>.py\n    def install(self) -> None: ...  # writes <site>/<package with - as _>-<version>.dist-info/{METADATA,entry_points.txt}, then importlib.invalidate_caches()\n```\n\n- `tests/registry/conftest.py`:\n  - fixture `site(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]`: an empty folder put first on `sys.path` with `monkeypatch.syspath_prepend`. At teardown, the modules loaded from it are removed from `sys.modules`.\n  - fixture `install_package(site: Path) -> Callable[[str], ThrowAwayPackage]`: returns a function that builds `ThrowAwayPackage(site, package)` from a package name.\n- An implementation class declares `INTERFACE_VERSION = \"1\"` as a class attribute.\n\nTests: `tests/registry/test_entry_point_scanner.py` (class `TestEntryPointScanner`) and `tests/registry/test_registry.py` (class `TestRegistry`).",
    "done_when": "`uv run pytest tests/registry tests/models/registry -n 2` passes. `uv run pytest tests/conventions -n 2` passes. `uv run ruff check src/hscaffold/registry` passes. `uv run ruff format --check src/hscaffold/registry/registry.py` passes. `uv run mypy src/hscaffold` passes.",
    "interface": "Built on:\n- `RegistryKind` (`hscaffold.models.registry.enums`): a `StrEnum` with members in this order: `LANGUAGE_PACK=\"language_pack\"`, `GIT_HOST=\"git_host\"`, `PM_TOOL=\"pm_tool\"`, `AI_TOOL=\"ai_tool\"`. Its property `group` returns `f\"hscaffold.{value}s\"`, for example `\"hscaffold.language_packs\"`.\n- `RegistryEntry` (`hscaffold.models.registry.entries.entry`): a frozen Pydantic model, `extra=\"forbid\"`, with the fields `kind: RegistryKind`, `name: str`, `target: str` (`\"module:Class\"`), `package: str`, `package_version: str` and `interface_version: Optional[str] = None`.\n- `RegistryContract` (`hscaffold.models.registry.contracts.contract`): a frozen Pydantic model with the fields `kind: RegistryKind`, `interface_versions: List[str] = [\"1\"]` and `operations: List[str] = []`.\n- `ContractVerifier` (`hscaffold.registry.contract_verifier`): `VERSION_ATTRIBUTE: ClassVar[str] = \"INTERFACE_VERSION\"`; `__init__(self, logger: Optional[Logger] = None) -> None`; `verify(self, entry: RegistryEntry, implementation: type, contract: RegistryContract) -> str` returns the class's `INTERFACE_VERSION` and raises `SERegistryContractError` (no or non-str version, a version not in `contract.interface_versions`, a missing or non-callable operation).\n- The errors of `hscaffold.registry.exceptions`: `SERegistryError(SEError)`, `SERegistryContractError`, `SERegistryDuplicateNameError`, `SERegistryImportError` and `SERegistryUnknownNameError` (`EXIT_CODE = ExitCode.USAGE`, 2; the others `ExitCode.FAILURE`, 1). All have `SEException`'s constructor `(cause: str, action: str)` and its `cause`, `action`, `message` and `exit_code`.\n\n1. Module `hscaffold.registry.entry_point_scanner` (`src/hscaffold/registry/entry_point_scanner.py`):\n\n```python\nclass EntryPointScanner:\n    def __init__(self, paths: Optional[List[str]] = None, logger: Optional[Logger] = None) -> None: ...\n    def scan(self, kind: RegistryKind) -> List[RegistryEntry]: ...\n```\n\n- `paths` are the folders searched for installed distributions. `None` means `sys.path`, the default of `importlib.metadata.distributions()`.\n- `scan` returns one `RegistryEntry` per entry point of the group `kind.group`, from every distribution of `importlib.metadata.distributions(path=paths)` (or `distributions()` when `paths` is `None`). Each entry has:\n  - `kind`\n  - `name` = the entry point's name\n  - `target` = the entry point's value\n  - `package` = the distribution's `Name` metadata\n  - `package_version` = the distribution's version\n  - `interface_version=None`\n- The entries are sorted by name. `scan` never imports a target (`EntryPoint.load` is never called).\n- The same package declaring the same name twice (one distribution found on two paths) yields one entry.\n- Two different packages declaring the same name in the group raise `SERegistryDuplicateNameError`, whose `cause` holds the name, the kind's value and both package names.\n\n2. Module `hscaffold.registry.registry` (`src/hscaffold/registry/registry.py`):\n\n```python\nclass Registry:\n    def __init__(self, contracts: Optional[List[RegistryContract]] = None, scanner: Optional[EntryPointScanner] = None, verifier: Optional[ContractVerifier] = None, logger: Optional[Logger] = None) -> None: ...\n    def kinds(self) -> List[RegistryKind]: ...\n    def names(self, kind: RegistryKind) -> List[str]: ...\n    def get(self, kind: RegistryKind, name: str) -> type: ...\n    def describe(self, kind: RegistryKind, name: str) -> RegistryEntry: ...\n    def check(self, kind: RegistryKind, name: str) -> str: ...\n    def reload(self) -> None: ...\n```\n\nThe constructor:\n- `contracts`: a kind with no contract given gets `RegistryContract(kind=kind)`, so `None` means one default contract per kind.\n- `scanner`: `None` means `EntryPointScanner()`.\n- `verifier`: `None` means `ContractVerifier()`.\n- It reads nothing. Entry points are read at the first call that needs them, and again on each `reload()`.\n\nThe methods:\n- `kinds()`: returns `list(RegistryKind)`.\n- `names(kind)`: the installed names of the kind, sorted, or `[]`. It imports nothing.\n- `get(kind, name)`:\n  - It loads the entry's target with `importlib.metadata.EntryPoint(name=entry.name, value=entry.target, group=kind.group).load()`, checks it with `verifier.verify(entry, loaded, contract_of_kind)`, and returns the class.\n  - A name not installed for the kind raises `SERegistryUnknownNameError`. Its `cause` holds the name, the kind's value and every installed name of the kind, or says that none is installed.\n  - Any exception raised while importing the target is re-raised as `SERegistryImportError` (raised `from` the error). Its `cause` holds the package name and the error's type and message.\n  - A loaded object that is not a class raises `SERegistryContractError`, which names it.\n  - The errors of `verify` propagate.\n  - A package that fails to load never affects `names()` or `get()` of another name.\n- `describe(kind, name)`: returns the scanned entry with `interface_version` set to the version `verify` returned. It raises as `get`.\n- `check(kind, name)`: returns the interface version the class speaks, as `verify` returned it. It raises as `get`.\n- `reload()`: reads the entry points of every kind again through `scanner.scan`. It raises `SERegistryDuplicateNameError` from the scanner. The first `names`, `get`, `describe` or `check` reads them the same way, so it raises the same error.\n\n3. Test fixtures, in the test-writer's own files:\n- `tests/registry/throw_away_package.py`:\n\n```python\nclass ThrowAwayPackage:\n    def __init__(self, site: Path, package: str, version: str = \"1.0.0\") -> None: ...\n    def declare(self, group: str, name: str, target: str) -> ThrowAwayPackage: ...  # one entry point line\n    def module(self, module: str, source: str) -> ThrowAwayPackage: ...  # writes <site>/<module>.py\n    def install(self) -> None: ...  # writes <site>/<package with - as _>-<version>.dist-info/{METADATA,entry_points.txt}, then importlib.invalidate_caches()\n```\n\n- `tests/registry/conftest.py`:\n  - fixture `site(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]`: an empty folder put first on `sys.path` with `monkeypatch.syspath_prepend`. At teardown, the modules loaded from it are removed from `sys.modules`.\n  - fixture `install_package(site: Path) -> Callable[[str], ThrowAwayPackage]`: returns a function that builds `ThrowAwayPackage(site, package)` from a package name.\n- An implementation class declares `INTERFACE_VERSION = \"1\"` as a class attribute.\n\nTests: `tests/registry/test_entry_point_scanner.py` (class `TestEntryPointScanner`) and `tests/registry/test_registry.py` (class `TestRegistry`).",
    "wave": 5
  },
  {
    "id": "K15",
    "title": "READMEs and graphs of registry/ and models/",
    "agent": "doc-writer",
    "depends_on": [
      "K10",
      "K11",
      "K14"
    ],
    "files": [
      "src/hscaffold/registry/README.md",
      "src/hscaffold/registry/.graphify/graph.svg",
      "src/hscaffold/registry/.graphify/GRAPH_REPORT.md",
      "src/hscaffold/models/README.md",
      "src/hscaffold/models/.graphify/graph.svg",
      "src/hscaffold/models/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Rewrite `src/hscaffold/registry/README.md` and update `src/hscaffold/models/README.md` in the shape of the root README, using the `readme` skill (`.claude/skills/readme/`, TKT-29). Then draw each folder's graph:\n- `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/registry`\n- `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/models`\n\nLeave alone `src/hscaffold/README.md`, a container folder's README: `ticket_tree.py integrate` redraws it.\n\nThe registry README says what the registry is and how it works:\n- the four kinds and their entry-point groups `hscaffold.<kind>s`\n- the throw-away/third-party path, identical to the first-party one: a package declares `[project.entry-points.\"hscaffold.language_packs\"] <name> = \"module:Class\"` in its `pyproject.toml`, is installed beside the engine, and is found by the next command\n- an implementation declares `INTERFACE_VERSION`\n- the lazy loading: listing imports nothing\n- the contract check and its supported versions\n- the four errors and their exit codes (2 for an unknown name, 1 otherwise)\n- a Mermaid diagram of `Registry` → `EntryPointScanner` / `ContractVerifier` → the models\n- its structure: `entry_point_scanner.py`, `contract_verifier.py`, `registry.py`, `exceptions/`\n- its tests: `tests/registry/`, with the throw-away package written as a dist-info on `sys.path`\n\nState the Proposed items as Proposed, as I-T01-03 does: the kind names, the groups, the error names, the interface version `\"1\"` and the under 1 second target. Write that no first-party pack or adapter declares an entry point yet: they come in P1 and P2.\n\nIn the models README, add `models/registry/`: `RegistryKind` in `enums.py`, `RegistryEntry` in `entries/`, `RegistryContract` in `contracts/`, each with its model exceptions.\n\nLink, by their IDs, as relative links:\n- REQ-T01-05 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)\n- I-T01-03 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)\n- D3 (docs/specs/06-decisions/product/d3-language-packs.md)\n- D36 (docs/specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md)\n- D37 (docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)\n- the repository layout (docs/specs/03-technical/repository-layout.md)\n- NFR-MAINT-02 (docs/specs/05-non-functional/maintainability.md)\n- NFR-PERF-01 (docs/specs/05-non-functional/performance.md)\n\nWrite in plain British English, with no em dash. Describe only what the code and the specifications say.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/registry` prints nothing. `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/models` prints nothing.",
    "interface": "",
    "wave": 6
  }
]
```

</details>
