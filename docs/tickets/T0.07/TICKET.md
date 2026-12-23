# 🎫 T0.07: Registry of language packs and adapters

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T0.07](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#s02) in [🛣️ P0: Foundations](../../specs/00-vision/roadmap/phases/01-p0-foundations.md)
- **Phase:** [🛣️ P0: Foundations](../../specs/00-vision/roadmap/phases/01-p0-foundations.md)
- **Sprint:** [S02](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#s02), no fixed dates (sprints are ordering groups): The engine's core
- **Epic:** [E0.2 Engine core](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#epics): the package and its command, the `harness.yaml` model, the registry, the logging and the error messages

## 🔭 What it delivers

- The discovery of language packs and adapters through Python entry points, first-party and third-party alike, in `src/hscaffold/registry/`, with its entries and contracts as Pydantic models in `src/hscaffold/models/registry/` (D37), as [REQ-T01-05](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md) and [I-T01-03](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#operations) state.
- A name asked for and not installed gives an error that names it and lists the installed ones of that kind, as [I-T01-03](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#errors) states.
- The tests of the registry in `tests/registry/` and of its models in `tests/models/registry/`; the registry's tests install a throw-away package that declares an entry point, as [REQ-T01-05](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md) states under its tests.

## 📚 Features, use cases and business rules

- [📌 REQ-T01-05: Packs and adapters found through a registry, third-party ones included](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
- [🔌 I-T01-03: Registry of packs and adapters](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)
- [📜 D3: Language packs](../../specs/06-decisions/product/d3-language-packs.md)
- [📜 D36 Runnables and generic base classes](../../specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md), with `AGENT.md`, the owner's notes for this plan:
  - Every error is built on T0.08's roots in `src/hscaffold/exceptions/` (`SEException`, `SEError`, `SEInvalidModelException`, `ExitCode`): a family `SE<Domain>Error` derives from `SEError` in `exceptions/<domain>_errors.py`, an invalid model from `SEInvalidModelException` in `exceptions/<model>_exceptions.py`, each re-exported by `exceptions/__init__.py`: a model's exceptions beside it in `src/hscaffold/models/registry/`, the `SERegistryError` family in `src/hscaffold/registry/exceptions/`, as the owner chose on 2026-12-04. Never another root, never a plain `Exception`.
  - Any class that runs something uses the runnables of `src/hscaffold/runnables/` (`Runnable`, `AsyncRunnable`, `RunnableFactory[RunnableT]`).
  - Logic that classes repeat over different types is written once, in a generic base class (`TypeVar`, `TypeVarTuple` or `ParamSpec`, a module-level `<Name>T`).
  - Method banners are the box of 28 `#`, and `src/` never passes a logger when it creates a class.
- [📜 D37 Pydantic models in one models package, in layers, with no class methods](../../specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md):
  - D37: the models are Pydantic models, never dataclasses, in `src/hscaffold/models/<domain>/<entity>/` with their enums and model exceptions; the domain package keeps only behaviour; `models` imports only `hscaffold.models` and `hscaffold.exceptions` and never logs; no `@classmethod` anywhere in `src/`, validators included.
- [📜 D38 Data names in kebab-case, Python names in snake_case](../../specs/06-decisions/technical/d38-kebab-case-data-names.md): the keys of `harness.yaml`, the enum values and the entry-point groups are kebab-case, the Python names keep snake_case.

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md#tree): `src/hscaffold/registry/` as the place of the discovery of packs and adapters through entry points, and `src/hscaffold/models/registry/` of its models.
- [⚙️ T1 Engine core](../../specs/03-technical/t01-engine-core/README.md): the technical capability that holds REQ-T01-05 and I-T01-03.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds a library of the engine and no front end.

## 📊 Budgets touched

- [⏱️ Performance](../../specs/05-non-functional/performance.md#measure): NFR-PERF-01, the registry of the first-party packs and adapters lists in under 1 second (Proposed target).
- [🧹 Maintainability](../../specs/05-non-functional/maintainability.md): NFR-MAINT-02, the engine holds no list of the names of packs and adapters.

## ☑️ Acceptance criteria

1. **Given** a throw-away test package that declares an entry point, **when** it is installed beside the engine, **then** the registry finds it without any change to the engine. ([REQ-T01-05](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md))
2. **Given** a name asked for and not installed, **when** it is resolved, **then** the error names it and lists the installed names of that kind. ([REQ-T01-05](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md), [I-T01-03](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md))
3. **Given** a first-party pack or adapter and a third-party one, **when** each registers, **then** both use the same entry points and the engine's code holds no list of names. ([REQ-T01-05](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md))
4. **Given** a pack or an adapter whose interface version is not supported, **when** it is loaded, **then** it is refused with the versions it needs and the ones the engine speaks. ([I-T01-03](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md))

## 🚫 Out of scope

- The `harness.yaml` model and its validation, see [T0.06](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#s02).
- The logging set-up and the `SE` exception bases, see [T0.08](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#s02).
- The first-party packs and adapters themselves, filled by P1 and P2, see [P0](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#scope).
- The frozen binary that holds the registry, see [T0.10](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#s03).

## 🧐 Assumptions

- The roadmap row names no use case, business rule, entity or flow, so the acceptance criteria cite the technical requirement and the interface that state them.
- The "done when" of the roadmap row holds the first two criteria; criteria 3 and 4 come from REQ-T01-05 and I-T01-03, whose acceptance criteria are not marked Proposed.
- The duplicated-name and failing-import criteria of REQ-T01-05 (3 and 4) are Proposed and not in the roadmap row, so they are left out.
- The kind names, the entry-point groups, the error names and the interface version string of I-T01-03 are Proposed, so the ticket takes them as the page writes them without treating them as settled.
- The under 1 second listing target is Proposed; it is a budget to keep, not a measured gate of this ticket's "done when".
