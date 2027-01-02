# 🎫 T0.06: `harness.yaml` model and its validation

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T0.06](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#s02) in [🛣️ P0: Foundations](../../specs/00-vision/roadmap/phases/01-p0-foundations.md)
- **Phase:** [🛣️ P0: Foundations](../../specs/00-vision/roadmap/phases/01-p0-foundations.md)
- **Sprint:** [S02](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#s02), no fixed dates (sprints are ordering groups): The engine's core
- **Epic:** [E0.2 Engine core](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#epics): the package and its command, the `harness.yaml` model, the registry, the logging and the error messages

## 🔭 What it delivers

- The models of `harness.yaml`: languages, Git host, project management, AI coding tools and scope, modules, each field validated, with an error that names the field and the value, as Pydantic models in `src/hscaffold/models/config/`, read, validated and written back by `src/hscaffold/config/` (D37), as [I-T01-02](../../specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md) and [E-F1-01](../../specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md) state.
- Loading and writing back of a valid file with the same bytes, as [REQ-T01-02](../../specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md) states.
- The refusal of an unknown key, of a value outside its list, and of a field that would hold a credential, as [BR-F1-06](../../specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md) states.
- The tests of `tests/models/config/` and `tests/config/`, with the six tests of every model of the coding rules, as [I-T01-02](../../specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md#tests) lists them.

## 📚 Features, use cases and business rules

- [📌 REQ-T01-02 `harness.yaml` validated with clear errors](../../specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md)
- [🔌 I-T01-02 `harness.yaml` schema](../../specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md)
- [🗃️ E-F1-01 Harness configuration (`harness.yaml`)](../../specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md)
- [📏 BR-F1-06 No credential is ever written to `harness.yaml`](../../specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)
- [📜 D21 Harness-Scaffold's own code follows the source project's AGENT.md](../../specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md)
- [📜 D36 Runnables and generic base classes](../../specs/06-decisions/technical/d36-runnables-and-generic-base-classes.md), with `AGENT.md`, the owner's notes for this plan:
  - Every error is built on T0.08's roots in `src/hscaffold/exceptions/` (`SEException`, `SEError`, `SEInvalidModelException`, `ExitCode`): a family `SE<Domain>Error` derives from `SEError` in `exceptions/<domain>_errors.py`, an invalid model from `SEInvalidModelException` in `exceptions/<model>_exceptions.py`, each re-exported by `exceptions/__init__.py`: a model's exceptions beside it in `src/hscaffold/models/config/`, the file errors in `src/hscaffold/config/exceptions/`, as the owner chose on 2026-12-04. Never another root, never a plain `Exception`.
  - Any class that runs something uses the runnables of `src/hscaffold/runnables/` (`Runnable`, `AsyncRunnable`, `RunnableFactory[RunnableT]`).
  - Logic that classes repeat over different types is written once, in a generic base class (`TypeVar`, `TypeVarTuple` or `ParamSpec`, a module-level `<Name>T`).
  - Method banners are the box of 28 `#`, and `src/` never passes a logger when it creates a class.
- [📜 D37 Pydantic models in one models package, in layers, with no class methods](../../specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md):
  - D37: the models are Pydantic models, never dataclasses, in `src/hscaffold/models/<domain>/<entity>/` with their enums and model exceptions; the domain package keeps only behaviour; `models` imports only `hscaffold.models` and `hscaffold.exceptions` and never logs; no `@classmethod` anywhere in `src/`, validators included.
- [📜 D38 Data names in kebab-case, Python names in snake_case](../../specs/06-decisions/technical/d38-kebab-case-data-names.md): the keys of `harness.yaml`, the enum values and the entry-point groups are kebab-case, the Python names keep snake_case.

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md#tree): `src/hscaffold/models/config/` as the place of the `harness.yaml` models, and `src/hscaffold/config/` of reading, validating and writing the file.
- [⚙️ T1 Engine core](../../specs/03-technical/t01-engine-core/README.md): the technical capability that holds REQ-T01-02 and I-T01-02.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds models and their validation, and no front end.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md): NFR-PLAT-04, the file is written as UTF-8 with `\n` line ends, the same bytes on Windows, macOS and Linux (NFR-PLAT-01).

## ☑️ Acceptance criteria

1. **Given** a valid `harness.yaml`, **when** it is loaded and written back, **then** the bytes are the same: keys in the model's stable order, UTF-8, `\n` line ends. ([REQ-T01-02](../../specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md), [E-F1-01](../../specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md))
2. **Given** a value outside its list, such as `git.host: svn`, **when** the file is loaded, **then** the message names the field `git.host`, the value `svn` and the values expected. ([REQ-T01-02](../../specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md))
3. **Given** a key no model knows, **when** the file is loaded, **then** it is refused and the message names the key and the keys allowed there. ([REQ-T01-02](../../specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md), [I-T01-02](../../specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md))
4. **Given** a wrong type, such as a string where a list is expected, **when** the file is loaded, **then** the field and the expected type are named. ([REQ-T01-02](../../specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md))
5. **Given** a field that would hold a credential, **when** the file is loaded or written, **then** it is refused and the value is never printed or logged. ([BR-F1-06](../../specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md), [REQ-T01-02](../../specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md))
6. **Given** a field ending `-key`, **when** it names a keyring entry, **then** it is allowed, as it holds a name and never the secret. ([BR-F1-06](../../specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md))
7. **Given** each model, **when** `tests/models/config/` runs, **then** it holds the six tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`, and they pass. ([I-T01-02](../../specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md))

## 🚫 Out of scope

- The sections added by later phases (`board`, `release`, `team`, `qa`), each validated by its own model, see [P1](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md) to [P4](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md).
- Checking that a name used in the file is installed, which needs the registry, see [T0.07](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#s02).
- The logging set-up and the error messages of the whole engine, see [T0.08](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#s02).

## 🧐 Assumptions

- The roadmap row names no use case, so the acceptance criteria cite the technical requirement, the interface, the entity and the business rule that state them.
- The exit code 2 of a refusal, the YAML parse error with line and column, and the report of every fault at once are Proposed in the specifications and the roadmap row does not list them in its "done when", so they are left out of the criteria.
- The round-trip bytes, the stable key order and the `-key` fields are Proposed in the specifications; the criteria keep them as the roadmap's "writes back unchanged" asks.
- The exact field set follows E-F1-01, whose keys are Proposed.
- No performance budget is given to this ticket by the roadmap or the specifications.
