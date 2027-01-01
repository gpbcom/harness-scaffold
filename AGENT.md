# Harness-Scaffold

Below this section, the only one written for Harness-Scaffold, is SimpleERP's `AGENT.md`, verbatim (D21,
REQ-T01-06). Where they differ, this section wins.

**Not applying here:** the FastAPI layers, services, `erp_models` and the models library, "Mono-repo" (services,
images, front ends, CI/CD, `@simpleerp`), the FastAPI application of "Lifecycle and factories", "Harness code" and the
graphify graphs of "READMEs".
The engine is one package, `src/hscaffold/`, laid out as in `docs/specs/03-technical/repository-layout.md`. The
bootstrap harness of T0.04 is SimpleERP's, copied (D34), under its "Harness code" rules, as `CLAUDE.md` says.

**Reversed:** SimpleERP has no command line, but the engine IS one:

- Typer is imported only in `src/hscaffold/command/`, and `argparse`, `optparse` and `getopt` never.
- A command class holds no logic (no branch, loop, `try`, `with`, comprehension): it calls a module.
- Nothing reads `sys.argv`: Typer's entry does. `pyproject.toml`'s console script names a static method of `command/`.

**Layers (D54):** `command` → `module` → `engine` → `extension` → `core` → `model`, each using only the ones below.

**Models (D37):** Pydantic models, never dataclasses, in `model/<layer>/<folder>/<entity>/` with their enums and
exceptions. They import only `hscaffold.model` and `hscaffold.core.exception`, never log. No `@classmethod` in `src/`.

**No raw dictionary returned:** a public method of `src/` or `packaging/` returns a Pydantic model (or a list), never a
dictionary; parameters, fields and private helpers may hold one; `tests/` and the bootstrap harness are exempt.

**Data names (D38):** enum values, keys of the files the engine reads or writes, other data and non-Python file names
are kebab-case (`ai-tool`). Python names keep snake_case. YAML lives only in
`src/hscaffold/conf/`, one section of `app.yaml` per catalogue, and Markdown but `README.md` only in
`conf/templates/<owner>/`.

**Layout rule:** a pack (`extension/pack/<name>/`) or adapter (`extension/adapter/<kind>/<name>/`) imports the
engine's interfaces, never another one.

**One class and one file per entity:** every operation on an entity (read, validate, write...) is a method of one
class, never a loader beside a writer: `HarnessConfigFile` reads and writes `harness.yaml`. Several test
classes of a file share a folder of its name.

**Entity folders:** a feature folder is the first below its layer (`core/config/`), deeper in `model/`, `pack/` and
`adapter/`. Its files are about no entity; each folder below is one.

**Folder names:** one singular word each; several words nest (`git/host`); runs go under `run/`.

**File names:** a Python file's name never starts with the name of a folder it sits in, nor its singular:
`spec/init.py`, never `spec_init.py`; `folder/folder.py` is fine. This reverses D580's file names below. Exempt: `<model>_exceptions.py`, `<domain>_errors.py`, `__init__.py`, `conftest.py`, `helpers.py`,
`enums.py`, `tests/harness/`, `tests/ci/`.

**Loggers:** a class that logs stores its own logger (see Logging below), never handed to `super().__init__`: each
logs under its own module's name.

**Exceptions:** only the roots `SEException`, `SEError` and `SEInvalidModelException` fit no grouped file; they are in
`core/exception/base_exceptions.py`.

**The convention tests** are in `tests/convention/` (`uv run pytest tests/convention -n 2`). Scanners read `src/hscaffold/`
and `tests/`, so a new package is covered unchanged. Each broken fixture (`*.txt`, copied without
it) fails its rule exactly once and names the file. `fixtures/clean/` and a new empty package pass every rule. A rule with several forms has one fixture folder per form, inside its own fixture folder, each failing the rule once.

| Rule | What it enforces | Scanner, in `tests/convention/` | Broken fixture, in `tests/convention/` |
| --- | --- | --- | --- |
| `one-class-per-file` | File shape: one class per file, but `enums.py` and exceptions | `scanner/shape/class_per_file.py` | `fixtures/one-class-per-file/` |
| `one-class-per-entity` | File shape: no two classes of a folder differ only in their last word, but `SE`, enum and `Test` ones | `scanner/entity/class_per_entity.py` | `fixtures/one-class-per-entity/` |
| `files-per-folder` | File shape: five Python files per folder at most, but `__init__.py` and `conftest.py` | `scanner/shape/folder_limit.py` | `fixtures/files-per-folder/` |
| `entity-folders` | File shape: see **File names**, but grouped exception files | `scanner/shape/entity_folder.py` | `fixtures/entity-folders/` |
| `sibling-folders` | File shape: no sibling folders sharing a first word, but `UNRELATED_SIBLINGS` | `scanner/entity/sibling_folder.py` | `fixtures/sibling-folders/` |
| `module-level-code` | File shape: at module level only the docstring, imports, classes, `__all__`, type variables | `scanner/shape/module_level.py` | `fixtures/module-level-code/` |
| `no-classmethod` | No `@classmethod` in `src/` (D37) | `scanner/shape/classmethod.py` | `fixtures/no-classmethod/` |
| `enum-placement` | Data and enums: an enum is in its folder's `enums.py` | `scanner/enumeration/enum_placement.py` | `fixtures/enum-placement/` |
| `enum-order` | File shape: the enums of an `enums.py` are sorted by name | `scanner/enumeration/enum_order.py` | `fixtures/enum-order/` |
| `enum-unique` | Data and enums: every enum has `@unique` | `scanner/enumeration/enum_unique.py` | `fixtures/enum-unique/` |
| `enum-tests` | Tests: each `enums.py` is mirrored by a `test_enums.py` | `scanner/enumeration/enum_tests.py` | `fixtures/enum-tests/` |
| `kebab-case-values` | Names (D38): an enum value holds no underscore | `scanner/name/kebab_value.py` | `fixtures/kebab-case-values/` |
| `folder-names` | Names: every folder is one singular word | `scanner/name/folder.py` | `fixtures/folder-names/` |
| `kebab-case-files` | Names (D38): a non-Python file's name holds no underscore | `scanner/name/kebab_file.py` | `fixtures/kebab-case-files/` |
| `data-placement` | Data: YAML only in `conf/`, Markdown in `conf/templates/` or `README.md` | `scanner/layout/data_placement.py` | `fixtures/data-placement/` |
| `unit-names` | Naming: sizes and durations carry their unit, bounds are `<FIELD>_MIN`/`_MAX` | `scanner/name/unit_name.py` | `fixtures/unit-names/` |
| `enum-folder` | File shape: no folder is named `enums` | `scanner/enumeration/enum_folder.py` | `fixtures/enum-folder/` |
| `exception-names` | Exceptions: every exception starts with `SE` | `scanner/exception/name.py` | `fixtures/exception-names/` |
| `exception-shape` | Exceptions: grouped in `<model>_exceptions.py` and `<domain>_errors.py`, base class first | `scanner/exception/shape.py` | `fixtures/exception-shape/` |
| `exception-exports` | Exceptions: `exceptions/__init__.py` re-exports every exception in a sorted `__all__` | `scanner/exception/export.py` | `fixtures/exception-exports/` |
| `internal-helper-names` | File shape: every method under "Internal Helpers Methods" starts with an underscore | `scanner/banner/internal_helper.py` | `fixtures/internal-helper-names/` |
| `banner-order` | File shape: the Internal banner comes before the Public banner | `scanner/banner/order.py` | `fixtures/banner-order/` |
| `banner-shape` | File shape: each method banner is a box of 28 `#` | `scanner/banner/shape.py` | `fixtures/banner-shape/` |
| `banner-names` | File shape: only the two method banners | `scanner/banner/name.py` | `fixtures/banner-names/` |
| `async-after-sync` | File shape: async methods after the sync ones within each banner section | `scanner/banner/async_order.py` | `fixtures/async-after-sync/` |
| `future-import` | Imports: `from __future__ import annotations` first in every non-empty file | `scanner/importing/future_import.py` | `fixtures/future-import/` |
| `import-groups` | Imports: every import under the comment of its own group | `scanner/importing/group.py` | `fixtures/import-groups/` |
| `import-placement` | Imports: absolute and at the top of the file, never inside a function | `scanner/importing/placement.py` | `fixtures/import-placement/` |
| `union-pipe` | Typing: never a union written with `|` | `scanner/annotation/union.py` | `fixtures/union-pipe/` |
| `any-object` | Typing: never `Any` or `object` in an annotation (D577), but `FORCED_ANNOTATIONS` | `scanner/annotation/any_object.py` | `fixtures/any-object/` |
| `public-raw-dict` | Typing: no public method of `src/` or `packaging/` returns a dictionary, but Pydantic validators and serializers | `scanner/annotation/raw_dict.py` | `fixtures/public-raw-dict/` |
| `builtin-generics` | Typing: `List`, `Dict`... from `typing`, never `list[str]` | `scanner/annotation/builtin_generic.py` | `fixtures/builtin-generics/` |
| `unannotated` | Typing: annotate every signature, `-> None` included | `scanner/annotation/unannotated.py` | `fixtures/unannotated/` |
| `missing-docstring` | Docstrings: every class and method of `src/` has one, private ones included | `scanner/docstring/missing_docstring.py` | `fixtures/missing-docstring/` |
| `docstring-sections` | Docstrings: after the summary line, only Google sections | `scanner/docstring/section.py` | `fixtures/docstring-sections/` |
| `docstring-completeness` | Docstrings: every parameter in `Args:`, `Returns:` and `Raises:` where they apply | `scanner/docstring/completeness.py` | `fixtures/docstring-completeness/` |
| `attribute-docs` | Docstrings: `Attributes:` lists every attribute, constants included | `scanner/docstring/attribute_docstring.py` | `fixtures/attribute-docs/` |
| `logger-argument` | Logging: a logging class takes its logger last and stores it itself | `scanner/log/logger_argument.py` | `fixtures/logger-argument/` |
| `logger-not-passed` | Logging: `src/` never passes a logger when it creates a class, nor to `super().__init__` | `scanner/logger/passed.py` | `fixtures/logger-not-passed/` |
| `lazy-log` | Logging: lazy arguments, never an f-string | `scanner/log/lazy_log.py` | `fixtures/lazy-log/` |
| `raise-log` | Logging: log at `ERROR` just before each `raise` | `scanner/log/raise_log.py` | `fixtures/raise-log/` |
| `message-lines` | Messages: one sentence per line, the first ending with `# noqa: E501` | `scanner/message/line.py` | `fixtures/message-lines/` |
| `silent-function` | Logging: every function of several statements logs, but the exempt kinds | `scanner/log/silent_function.py` | `fixtures/silent-function/` |
| `runnable-lifecycle` | Lifecycle: a running class subclasses `Runnable` or `AsyncRunnable`, no `start` or `stop` | `scanner/lifecycle/runnable.py` | `fixtures/runnable-lifecycle/` |
| `task-node` | File shape: a `TaskNode` works in `async def __call__`, never `run` | `scanner/lifecycle/task_node.py` | `fixtures/task-node/` |
| `runnable-factory` | Lifecycle: a runnable is built only in `factory/` | `scanner/lifecycle/runnable_factory.py` | `fixtures/runnable-factory/` |
| `process-runnable` | Lifecycle (REQ-T01-10): a process or a network call (`urlopen`, `http.client`, `httpx`, `asyncio` streams, `socket`) only in an `AsyncRunnable`; a thread, a pool, `to_thread` or `run_in_executor` only in `TelemetryWorker`; in `src/hscaffold/` and `packaging/` | `scanner/lifecycle/process.py` | `fixtures/process-runnable/` |
| `agent-run-path` | Agent calls (REQ-T06-20, REQ-T06-21): `AgentRunFactory`, `AgentRun` and `AgentRequest` are called only in `engine/`; `module/` names no `AgentTier` or `AgentTool` and holds no `TIER` | `scanner/agent/run_path.py` | `fixtures/agent-run-path/` |
| `async-sleep` | Lifecycle (REQ-T01-09): no `time.sleep` inside an `async def` of `src/hscaffold/` or `packaging/` | `scanner/coroutine/sleep.py` | `fixtures/async-sleep/` |
| `git-command` | Git calls (REQ-T03-09): only `GitCommand` of `core/git/` starts `git` | `scanner/git/call.py` | `fixtures/git-command/` |
| `command-line-library` | Typer only in `src/hscaffold/command/`, never `argparse` | `scanner/command/line_library.py` | `fixtures/command-line-library/` |
| `sys-argv` | nothing reads `sys.argv`, Typer's entry does | `scanner/command/argv.py` | `fixtures/sys-argv/` |
| `command-logic` | a command class holds no logic and calls a module | `scanner/command/logic.py` | `fixtures/command-logic/` |
| `pack-adapter-imports` | a pack or an adapter never imports another pack or adapter | `scanner/layout/pack_adapter_import.py` | `fixtures/pack-adapter-imports/` |
| `layer-imports` | Layers (D54): no import of a layer above, no file beside the layers; `model/` never imports `logging` | `scanner/layout/layer_import.py` | `fixtures/layer-imports/` |
| `file-encoding` | Data and enums: open files with `encoding="utf-8"` | `scanner/style/encoding.py` | `fixtures/file-encoding/` |
| `except-name` | Naming: `error` for a caught exception | `scanner/style/except_name.py` | `fixtures/except-name/` |
| `em-dash` | Formatting and prose: no em dash | `scanner/style/em_dash.py` | `fixtures/em-dash/` |
| `british-english` | Prose: docstrings and comments in British English | `scanner/prose/british_spelling.py` | `fixtures/british-english/` |
| `print-call` | Logging: nothing in `src/` uses `print` | `scanner/style/print.py` | `fixtures/print-call/` |
| `pytest-files` | Tests: one `Test<Subject>` class per `test_*.py`, no `__init__.py` in `tests/` | `scanner/style/pytest_file.py` | `fixtures/pytest-files/` |
| `async-test` | Tests: a coroutine runs through `asyncio.run`, no async test or runner | `scanner/lifecycle/async_test.py` | `fixtures/async-test/` |

**Kept by review**, untestable (LV-P0-01): `_key` fields hold no secret, data goes in YAML catalogues, `match`/`case`
branches on enums, and classes sharing a public method name share a base class.

---

# AGENT.md

How code is written in SimpleERP. See `README.md` for what it does and how to use it.

When you edit a file, follow these rules even where a neighbouring file does not.

## Commands

```bash
uv sync
uv run ruff check backend plugins sdk tests
uv run ruff format <the files you edited>
uv run mypy backend/*/src backend/shared/*/src plugins/*/src sdk/src
uv run --package <service> pytest backend/<service>/tests -n 2
uv run pytest tests/<folder> -n 2
pnpm install
pnpm --filter ./frontend/<app> run lint
pnpm --filter ./frontend/<app> run typecheck
```

- `.github/workflows/ci.yml` runs on every push and pull request, for what the change touches: `ruff check`,
  `ruff format --check`, `mypy` and `pytest` for each Python package (`python.yml`), and lint, type check and tests for
  each front end (`typescript.yml`). All of them must pass.
- Run a service's tests with `--package <service>`, from its own `tests/` folder.
- Serve a service on a laptop from its folder, `backend/<service>/`, with
  `uv run --package <service> uvicorn --factory <service_pkg>.api.app_factory:AppFactory.create --port 8000`.
- Run tests one file or one folder at a time.
- Format only the files you edited, never a whole folder.

## Layout

Each back-end service holds these layers, under its own package, in `backend/<service>/`:

| Path | Holds |
| --- | --- |
| `src/<service_pkg>/api/` | The FastAPI application: its routers, their dependencies, middlewares and exception handlers, and its application factory. They call `service` and hold no business rules. Every endpoint is an `async def` (D576) |
| `src/<service_pkg>/service/` | The business rules, one `<Entity>Service` per entity |
| `src/<service_pkg>/storage/` | Reading and writing data, and nothing else: one `<Entity>Repository` per entity |
| `src/<service_pkg>/models/` | Only in the closed devops service (`backend/devops`): its own Pydantic models, enums and their exceptions. They only load and validate, and never log. An open service has no `models/` package: its models are in `erp_models` |
| `conf/app.yaml` | The configuration, with every default written out |
| `conf/logger.yaml` | The logging: coloured console and coloured rotating file, written to `logs/` |
| `conf/catalogs/` | Data that would otherwise be hard-coded |
| `tests/` | Mirrors `src/<service_pkg>/` folder by folder |
| `Dockerfile`, `pyproject.toml` | The service's image and its uv package |

The public contracts several packages use (API resources, events, plugin and connector contracts, enums and their
`SE` exceptions) are not in a service: they are the shared models of `backend/models/src/erp_models/`, defined once,
by kind, with the same rules as a `models` layer. See [Models library](#models-library).

Each layer only calls the one below it: `api` imports `service`, and `service` imports `storage`. All three import
`models`, and `models` imports none of them. `api` never imports `storage`, and no layer imports one above it. Any
layer may import `erp_models`, which imports no service and no library of `backend/shared/`.

**One service and one repository per entity**, on `BaseService` and `BaseRepository` of `erp_entities`: see
[the service and repository layers](docs/technical/architecture/service-and-repository-layers.md) (D576, D578). Every
service and repository is built the way the `devops` service's are, as that page lists.

**Every service is a regular FastAPI application, and no package has a command line.**

- A service's `api/` layer is its FastAPI application: the routers of `api/v1/`, their `Depends` providers, the
  middlewares and the exception handlers, and `api/app_factory.py`. `AppFactory.create()`, a `@classmethod` that
  takes no argument, reads `conf/app.yaml` in the working folder, configures logging from `conf/logger.yaml` and
  returns the `FastAPI` application.
- uvicorn serves it, in the image and on a laptop:
  `uvicorn --factory <service_pkg>.api.app_factory:AppFactory.create --host <host> --port <port>`. The address and the
  port are uvicorn's options, never the service's configuration.
- **NEVER a `cli` module or package** (`cli.py`, `cli/`, `<name>_cli.py`, `cli_<name>.py`), a `__main__.py`, a console
  script (`[project.scripts]` or any other) in a `pyproject.toml`, an argument parser (`argparse`, `click`, `typer`) or
  a read of `sys.argv`, in any package of `backend/`, `plugins/` or `sdk/`. Only the harness (`.claude/`) and CI
  (`.github/`) keep command lines.
- What a command would have done is done the FastAPI way:

  | Instead of a command that | Do |
  | --- | --- |
  | Serves the service | uvicorn serves the application factory |
  | Exports the OpenAPI document | The application serves it at `/openapi.json`, and a script of `.github/scripts/` writes the committed copy from `app.openapi()` |
  | Checks a contract or a generated file | A test in the service's `tests/`, which CI runs with the others |
  | Runs a job beside the service (a consumer, a scheduler, the outbox relay) | An `AsyncRunnable` that the application's lifespan initialises at startup and closes at shutdown |
  | Runs an operation a person starts (an import, a re-index) | An endpoint, behind the rights it needs, that starts the job's runnable |
  | Runs a CI or release step | A script of `.github/scripts/` |

Elsewhere in this file:

- `src/` means every Python source folder: `backend/<service>/src/<service_pkg>/`,
  `backend/shared/<lib>/src/<lib_pkg>/`, `backend/models/src/erp_models/`, `plugins/<plugin>/src/` and `sdk/src/`.
- `src/models/` means the closed devops service's own `models/` package, or `erp_models`.
- `from service.customers...` reads `from <service_pkg>.service.customers...`.
- `tests/` means the tests folder of the package concerned, or the repository's `tests/`.

## Models library

`backend/models/src/erp_models/` is the one models library of the open product. Every Pydantic model, enum and model
exception is defined there once, by kind, and never by the package that uses it. The kinds are:

- `base`, the base classes of the models;
- `exceptions`, with `errors/` for the error families;
- `ids`, `money`, `times`, `idempotency`, `paging` and `events`;
- `catalogs/<domain>`, `configuration` and `context`;
- `schema/requests/<domain>` and `schema/responses/<domain>`, `outputs/<domain>`, `records/<domain>` and
  `testing/<domain>`.

A new kind comes with a decision (D576, [D388](docs/specs/06-decisions/vision/d388-hosted-edition-open-core.md) and
[D438](docs/specs/06-decisions/technical/d438-repository-layout.md)), and the design is in
[the repository layout](docs/technical/architecture/repository-layout.md).

- Each folder's enums are in one `enums.py`, and a model's exceptions in `exceptions/<model>_exceptions.py`.
- `backend/models/importers.yaml` maps each module to the packages that import it. It is generated by
  `python3 .github/scripts/models/importers.py write`, never edited by hand, and checked by
  `tests/ci/models/test_model_importers.py`.
- An open service holds the layers `api`, `service` and `storage`, and no `models/` package. Only the closed devops
  service, at `backend/devops`, keeps its own `models/` package.

## Mono-repo

SimpleERP is a mono-repo with the back end and the front end apart
([D438](docs/specs/06-decisions/technical/d438-repository-layout.md)): Python back-end micro-services and Vue front
ends, each with its own Docker image. The first tickets of phase P0 create this layout, and the tests of
`tests/conventions/` that enforce it.

| Path | Holds |
| --- | --- |
| `pyproject.toml`, `uv.lock` | The uv workspace root (Python 3.13), with one lock for every Python package |
| `package.json`, `pnpm-workspace.yaml`, `pnpm-lock.yaml` | The pnpm workspace of the front ends, with one lock |
| `backend/models/` | `erp_models`: the shared Pydantic models of every public contract, imported by the services, `plugins/` and `sdk/` |
| `backend/shared/<lib>/` | The libraries the services share, with no business rules: lifecycle, logging, configuration, company context and rights, entities (`erp_entities`, the bases of the service and storage layers), event outbox, metering client, country-pack rules, test helpers |
| `backend/<service>/` | One back-end service, recognised by its `Dockerfile`: its `pyproject.toml`, `conf/`, `src/<service_pkg>/` (`erp_<service>`, or `erp_<service>_service`), `tests/` |
| `frontend/backoffice/` | The back-office web app |
| `frontend/portals/<portal>/` | The customer and supplier portals |
| `frontend/mobile/` | The offline-first mobile app, a progressive web app |
| `frontend/packages/<pkg>/` | The shared TypeScript packages: design tokens, components, API client |
| `plugins/<plugin>/` | The first-party plugins, built on `backend/models/` |
| `sdk/` | The plugin SDK ([D425](docs/specs/06-decisions/technical/d425-plugin-sdk-and-cli.md)), built on `backend/models/` |
| `infra/compose/`, `infra/helm/`, `infra/terraform/` | The laptop and one-server Compose profiles, the Helm charts, the Terraform modules and cloud deployments |
| `packs/countries/`, `packs/sectors/` | The country and sector packs, as data |
| `qa/` | QA persona fleet: black-box agents testing SimpleERP; own uv project, no monorepo import |
| `tests/` | The repository-level tests: `tests/harness/`, `tests/ci/`, and `tests/conventions/`, the [rules a test enforces](#rules-a-test-enforces), run against every Python package |
| `compose.e2e.yaml` | Starts the real images for Playwright |
| `.github/workflows/` | The CI/CD pipeline |

The Python rules in this file apply to `backend/`, `plugins/` and `sdk/`. They do not apply to front-end code.

**Services**

- The layers in [Layout](#layout) sit inside each service, under its own package:
  `backend/<service>/src/<service_pkg>/{api,service,storage,models}/`.
- NEVER add a top-level `api`, `service`, `storage` or `models` package to a service. Services share one uv environment,
  so they would overwrite each other.
- A service never imports another service. Code they share goes in `backend/shared/`, which holds no business rules,
  and the contracts they share go in `backend/models/`.
- Services call each other through their HTTP API for reads and commands, and publish what happened as events through
  their outbox.
- `plugins/` and `sdk/` import `erp_models`, never a service: a plugin reaches SimpleERP only through the public API.
- Adding a service must not need a change to `tests/conventions/`, so that its rules cover new code automatically.

**Docker images**

- Each service and front end has exactly one image, built by a multi-stage `Dockerfile` in its own folder.
- The build context is the repository root, because the shared `uv.lock` and `pnpm-lock.yaml` are there.
- A service's image runs uvicorn on its application factory, listening on `0.0.0.0` inside the container. It has no
  console script of its own.

**Front ends**

- Vue 3 with TypeScript and Vite, Pinia for state, and the components of `frontend/packages/` built on the design
  system's tokens ([D407](docs/specs/06-decisions/technical/d407-front-end.md)).
- **Every npm package uses the `@simpleerp` scope**, apps and shared packages alike: `@simpleerp/backoffice`,
  `@simpleerp/config`, `@simpleerp/tokens`, `@simpleerp/ui`, `@simpleerp/api-client`. Never `@simple-erp` or another
  scope.
- Each screen follows its screen page and its HTML mock-ups in `docs/specs/`.
- Front-end tests use Playwright, and live in the app's `e2e/` folder: `frontend/backoffice/e2e/`,
  `frontend/portals/<portal>/e2e/`, `frontend/mobile/e2e/`.
- They run against the real images started by `compose.e2e.yaml`, never a development server, so that they test what
  ships.
- In an app's `api/`, `components/`, `composables/`, `stores/`, `views/` and `locales/`, every file sits in a sub-folder
  named after one entity, or in `shared/`. No two files of one app's `src/` share a name, but for `index.ts`
  ([D580](docs/specs/06-decisions/technical/d580-one-folder-per-entity.md)).

**CI/CD**

Each step must pass before the next one starts:

1. Detect what changed, and run jobs only for those services, packages and front ends. A change in `backend/models/`,
   `backend/shared/`, `frontend/packages/`, `uv.lock` or `pnpm-lock.yaml` runs all of them.
2. Run `ruff check`, `ruff format --check`, `mypy` and `pytest` for each changed Python package, and lint, type check
   and tests for each changed front end.
3. Build each changed image.
4. Run Playwright against those images when a front end or an `openapi.json` changed (TKT-6), and upload the HTML
   report if a test fails.
5. Publish the images tagged with the commit SHA, from `develop` or `master` only.

## Rules a test enforces

`tests/conventions/` and the other tests fail on the rules listed in
[the rules a test enforces](docs/technical/architecture/conventions.md), which holds every one with its links.

## File shape

**NEVER more than one class in one file, whatever the kind of class**, but for the two groups below. This covers
Pydantic models, `TypedDict`, helpers and test classes, in `src/` and in `tests/`. Each class has its own file, named
after the entity or action it is about, never after its layer or kind: `CustomerService` in
`service/customers/customer.py`.

- **Enums:** a folder's `StrEnum`s share its `enums.py`, sorted by name, and no folder is named `enums`:
  `CustomerStatus` and `CustomerKind` are in `customers/enums.py`.
- **Exceptions:** a model's exceptions share `exceptions/<model>_exceptions.py`, its base `SEInvalid<Model>Exception`
  first, and an error family, `SE<Domain>Error` and its subclasses, shares `exceptions/<domain>_errors.py`.

**Classes of one layer that share a public method name share a base class.** `TaskNode` has `__call__`, and
`YamlCatalog` has `load`. If two methods only happen to share a name and mean different things, rename one instead.

**Similar logic is written once, in a generic base class** (`TypeVar`, `TypeVarTuple` or `ParamSpec`), as
`RunnableFactory[ImportJob]` does (D36).

**NEVER more than five Python files in one folder.** When a folder would go past five, create sub-folders and dispatch
its files by entity type: `storage/customers/repositories/` for the repositories, `models/customers/exceptions/` for the
exceptions. This applies to `src/` and `tests/`, including `exceptions/` folders. `__init__.py` and `conftest.py` do not
count towards the five. A folder's `enums.py` counts as one file.

**One folder per entity** ([D580](docs/specs/06-decisions/technical/d580-one-folder-per-entity.md)): below each layer, a
folder is named after one entity and holds only that entity's files, every file's name starting with the entity's name.
A domain that mixes entities is split into sibling folders. The folders about no entity are listed in
`tests/conventions/helpers.py`. A folder's entity is its name made singular, so `request_budgets/` holds the
`request_budget` files.

An `exceptions/` package's `__init__.py` re-exports its grouped files, so callers import from the package, and an enum
from its `enums` module (`from models.customers.enums import CustomerStatus`). Other code is imported by its full path:
`from service.customers.customer import CustomerService`.

Nothing else sits at module level, so there are no module constants, helper functions, module-level loggers or
module-level applications. The only exceptions are `__all__`, a type variable named `<Name>T` (Python 3.11 has no
`class Name[T]`), and a service's `api/`: a router module holds its
`router = APIRouter(...)` and the endpoints it decorates, and `api/dependencies.py` the `get_<x>` providers. Constants
become `ClassVar` attributes in `UPPER_CASE`, above the constructor.

Inside a class, the order is: constants and fields, `__init__`, validators, then these two banners. Leave out a banner
whose section would be empty. Each banner is SimpleERP's box: its name between two lines of 28 `#`.

`@property` and `@classmethod` constructors such as `load` are public, so they go under the second banner.

Every method under the "Internal Helpers Methods" banner starts with an underscore, as `_unsupported` does. A method
whose name is public goes under "Publicly Exposed Methods".

**Async methods MUST always be declared after the sync methods**, within each banner section: the sync helpers, then
the async helpers under "Internal Helpers Methods"; the sync public methods, then the async public methods under
"Publicly Exposed Methods". A class with no banner, such as a test class, is one section.

A task graph node subclasses `TaskNode`, and its work is in `async def __call__(self, state)`, never a `run` method. The
graph adds the instance itself: `graph.add_node(NodeName.CHECK.value, self.check)`. `__call__` goes under the second
banner.

## Lifecycle and factories

Every runnable class except the nodes subclasses `Runnable` or `AsyncRunnable` of `hscaffold.runnables` (D36), and
has exactly these methods:

| Method | Does |
| --- | --- |
| `initialize()` | Acquires what the work needs. A service is already serving when it returns |
| `run()` | Does the work. A service blocks here until it is closed, and a job returns when it is done |
| `close()` | Releases everything, and must be safe after a failed or partial `initialize` |

- `execute()` on the base class calls all three, and closes whatever happens. Use it unless something runs alongside.
- They take no arguments. Inputs go to the constructor, and results are read from attributes afterwards, such as
  `ImportJob.imported_count`.
- Runnables are created by an abstract factory in their layer's `factories/` package, with concrete ones in its
  sub-folders: `JobFactory` in `service/factories/`, and `ImportJobFactory` in `service/factories/imports/`. Do not
  call a runnable's constructor in `src/` outside a factory.
- Every factory subclasses `RunnableFactory[<Runnable>]`.
- The FastAPI application is not a runnable: `AppFactory` builds it and uvicorn runs it. A job that runs beside it is
  initialised in the application's lifespan and closed when the lifespan ends.

## Imports

`from __future__ import annotations` comes first in every non-empty file, after the module docstring if there is one.
Then come up to three groups, each under its own comment:

```python
from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import List, Optional

# Third-party imports
import yaml

# First-party imports
from models.customers.exceptions import SECustomerCatalogUnreadable
```

- **Every import sits under the comment of its own group.** Standard library: a module of Python itself. Third-party:
  a module installed from a package index (`pydantic`, `fastapi`, `yaml`). First-party: a module of this repository,
  whichever package imports it: every workspace package (`erp_models`, `erp_outbox`, `erp_platform`...), `tests`,
  the `backend` namespace of the packages' test helpers, and a relative import. `erp_models` imported from
  `erp_country_rules` is first-party, never third-party.
- ruff sorts the imports (`known-first-party = ["tests", "backend", "erp_*"]` in `pyproject.toml`) but moves a
  comment with the import below it: after `ruff check --fix`, check that each comment still heads its own group.
- Imports are absolute, at the top of the file, never inside a function.
- Import exceptions from their package (`models.customers.exceptions`), not from the file that defines them.
- Test files, `__init__.py` files and most exception files have no group comments.

## Typing

- Annotate every signature, including `-> None`.
- Use `Optional`, `List`, `Dict`, `Tuple`, `Set` and `Union` from `typing`, not `X | None` or `list[str]`.
- **Never write a union with `|`**, in a signature, a variable, a string annotation, a docstring or an `isinstance`:
  `Union[JsonValue, CompanyId]`, `Optional[str]`, `isinstance(value, (int, str))`. This holds in every Python file of
  the repository, `.claude/` and `.github/` included. A `|` between sets, dictionaries or numbers is no type and stays.
- Use `JsonValue` for raw input in validators.
- **Never write `Any` or `object` in a type annotation** (D577), in any Python file of the repository, the harness's
  included. Use `JsonValue`, a precise model, a generic, a `Protocol` or a `Union` instead. In the harness, use
  `JsonTypes.Value` and `JsonTypes.Object` of `erp_harness.models.json_types` and `erp_ci.models.json_types`.
- The signatures a Python or third-party base class forces are listed by name in `FORCED_ANNOTATIONS` of
  `tests/conventions/helpers.py`, and nowhere else.

## Naming

- Exceptions start with `SE` (see [Exceptions](#exceptions)). Other classes write acronyms in title case: `HttpClient`,
  `SqlConfig`.
- Durations and sizes carry their unit: `start_timeout_s`, `poll_interval_ms`, `page_width_px`.
- Bounds on a field are `ClassVar`s named `<FIELD>_MIN` and `<FIELD>_MAX`.
- A field ending in `_key` names a secret store entry and never holds a secret.
- Use `error` for a caught exception and `value` for a validator's input.

## Docstrings and comments

Every class and method in `src/` has a Google-style docstring, private ones included. Types go in parentheses.

- A docstring's summary line is followed only by Google sections: `Attributes:`, `Args:`, `Returns:`, `Yields:`,
  `Raises:` and `Notes:`. Every other detail goes under `Notes:`, after the other sections. Use bullets for several
  points, and bold the ones that would cause harm if missed.
- A class summary says what the class is. A method summary starts with a verb: `Create one customer.`
- List every attribute under `Attributes:`, constants included.
- `Args:` lists every parameter but `self` and `cls`. `Returns:` (or `Yields:`) goes with every function that returns a
  value, and `Raises:` with every one whose body raises. This holds for `backend/`, `plugins/`, `sdk/` and the harness,
  and is checked by `tests/conventions/docstrings/completeness/`.
- An endpoint's docstring is its OpenAPI description, then a line holding only `\f`, then its Google sections. No other
  docstring holds `\f`.
- Write ``` ``double_backticks`` ``` around code.
- Avoid inline comments: `src/` has almost none. A reason belongs in `Notes:`.

## Exceptions

Exceptions share their grouped file (see [File shape](#file-shape)), re-exported by `exceptions/__init__.py` through a
sorted `__all__`.

| Kind | Name | Docstring |
| --- | --- | --- |
| Family base | `SE<Domain>Error` | `Base class for every error raised while storing a customer.` |
| Family | `SE<Domain><Problem>Error` | `Raised when a customer cannot be found.` |
| Model base | `SEInvalid<Model>Exception` | `Exception raised when an invalid DatabaseConfig is provided.` |
| Model field | `SE<Model>Invalid<Field>` | `Exception raised when an invalid ``port`` is provided.` |
| Model, other | `SE<Model><Problem>` | `SECustomerCatalogUnreadable`, `SEDatabaseConfigNoHost` |

- `SEInvalidDatabaseConfigException` opens `database_config_exceptions.py`, the model's other exceptions after it,
  sorted by name. `SEStorageError` and its subclasses share `storage_errors.py`, one family per file.
- Keep the cause: `raise SECustomerCatalogUnreadable(...) from error`.
- Outside `models`, log at `ERROR` just before raising.
- Catch specific types. A broad `except Exception` exists only where any failure must be reported rather than end the
  process.

## Messages

**Use the `exception-and-log-messages` skill whenever you write a `raise` or a log call.** A message with two or more
sentences has one sentence per source line, with no comma between them, and the first line ends with `# noqa: E501`:

```python
raise SEDatabaseConfigInvalidPort(
    f"Invalid port: {value}. "  # noqa: E501
    f"Must be in [{cls.PORT_MIN}, {cls.PORT_MAX}]."
)
```

- A field error reads `Invalid <field>: {value!r}.` then `Must be ...`
- Write full sentences that end with a full stop, and no semicolons.

## Logging

Classes outside `models` that log take the logger as their last constructor argument:

```python
def __init__(self, config: DatabaseConfig, logger: Optional[Logger] = None) -> None:
    self.config = config
    self.logger = logger if logger else getLogger(__name__)
```

- **`src/` never passes a logger when it creates a class** (`SecretMask()`), which makes its own.

- Use lazy arguments, never an f-string: `self.logger.info("Created customer %s in %d ms.", name, duration_ms)`.
- Use the levels this way:

  | Level | For |
  | --- | --- |
  | `DEBUG` | Decisions and small steps |
  | `INFO` | What was actually done |
  | `WARNING` | A degraded result the code recovers from |
  | `ERROR` | A failure, just before raising |

- **Every endpoint of an `api/` layer logs at `INFO`, at least once, what it did,** so that each request can be traced.
- **Every other function and method of `backend/`, `plugins/`, `sdk/` and the harness logs, at each level that applies
  to it,** through the logger its class takes. Not every method has a failure to report, so do not invent one, but
  every failure path has its `WARNING` or `ERROR`. The levels are the table above: `DEBUG` for decisions and small
  steps, `INFO` for what was done, `WARNING` for a degraded result the code recovers from, and `ERROR` just before each
  `raise`. `raise self._unsupported(...)` is covered by the `ERROR` log of the helper.
- **The exempt kinds stay silent,** because they have nothing to report, and their outcome is logged one level up:
  - the Pydantic models and every `models/` package, which never log;
  - `tests/`;
  - one-line getters and predicates, a body of one statement, its docstring left out;
  - constructors (`__init__`) and abstract methods;
  - data holders: dataclasses, `NamedTuple`, `TypedDict`, `Protocol`, enums and exceptions;
  - code that runs for every event, marked by a `Notes:` bullet `- Runs for every event: <where its outcome is
    logged>.`
- The harness logs to stderr at `ERP_HARNESS_LOG_LEVEL`, so that its stdout never changes.
- The log file holds colour codes. Read it with `tail -f` or `less -R`.
- `DEBUG` lines are written by default, because the root level in `conf/logger.yaml` is `DEBUG`. Keep them short.
- **Never log a secret or a typed value.** If an error might quote one, log `type(error).__name__`.
- `models` never logs. It raises.
- Nothing in `src/` uses `print`: a service answers through its HTTP API and reports through its logs.

## Pydantic models

Models are defined in `backend/models/src/erp_models/`, by kind, and imported from there (see
[Models library](#models-library)). Only the closed devops service keeps models of its own, in its `models/` package.

Every field has a `Field(description=...)` and a `@field_validator` that raises its own exception. Fields with the same
rule may share a validator.

- Validators are named `validate_<field>` and use `mode="before"`. Do not add `@classmethod`: ruff is configured for
  `field_validator`.
- `None` becomes the default, if the field has one.
- Reject `bool` where a number is expected, because Python treats it as an `int`.
- Strip strings, and reject empty ones.
- Check rules across fields in `@model_validator(mode="after")`.
- Use `extra="forbid"`. Configuration sections add `validate_default=True`. Models that must not change use
  `frozen=True`.

## Data and enums

- Do not hard-code data in Python. It goes in `conf/catalogs/*.yaml`, loaded by a model that subclasses `YamlCatalog`,
  which provides `load(path)` and raises the model's `UNREADABLE` exception.
- A string that selects behaviour is a `StrEnum` with `@unique`, in its folder's `enums.py` (see
  [File shape](#file-shape)), with its members listed under `Attributes:`.
- Use `match`/`case` to branch on an enum.
- Open files with `encoding="utf-8"`.
- Secrets live in a secret store. They never appear in configuration or logs.

## Tests

- Name files `test_<subject>.py`, in the folder that mirrors the source. There are no `__init__.py` files.
- Each `enums.py` is mirrored by a `test_enums.py` beside the tests of its folder, with one `TestEnums` class.
- Put each file's tests in one `Test<Subject>` class. A helper class, such as a stand-in server, gets its own file.
- When a source file needs several test classes, give it a folder of its name:
  `tests/service/customers/customer/`.
- In that folder, `helpers.py` holds the functions and constants several classes share, and `conftest.py` the fixtures.
  Import them by their full path: `from tests.service.customers.customer.helpers import a_customer`.
- Scripts that tests run as child processes load their helpers by path, so keep them in place.
- Name tests as sentences: `test_a_customer_without_a_name_is_refused`.
- Tests need no docstrings, banners or import comments. Add a docstring only if the purpose is not obvious.
- Assert the specific exception: `pytest.raises(SEDatabaseConfigInvalidPort)`.
- Use `pytest.mark.parametrize` for cases of the same behaviour.
- Async tests need no marker, because `asyncio_mode` is `auto`.
- Prefer real things to mocks. `unittest.mock` is not used: tests use real services, such as a local test server.
- Every model gets a `Test<Model>` class with the six tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`.

## READMEs

Every `README.md` of a folder is as professional as the root one: every service, shared library, front end, package,
infra module, pack, `plugins/` and `sdk/`, and every container folder above them (`backend/`, `frontend/packages/`).
A new package gets its README in the ticket that creates it, and a ticket that changes a folder's code updates its
README and redraws its graph (TKT-29). The `readme` skill (`.claude/skills/readme/`) gives the shape: the root
README's header, the sections in order, prose on how it works, a Mermaid diagram, and a graphify graph
(`.graphify/graph.svg`, drawn by `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`). An empty graph
is replaced by `> No code graph: <why>`. `python3 .claude/scripts/docs/readmes.py check` lists the gaps.

## Harness code

The harness's Python (`.claude/scripts/`, `.claude/hooks/`, `.claude/skills/*/scripts/`, `.github/scripts/`)
follows every rule of this file, written like the code of `backend/shared/`, with these differences (TKT-33):

- **Its classes live in packages**: `erp_harness` in `.claude/scripts/erp_harness/` and `erp_ci` in
  `.github/scripts/erp_ci/`, one sub-package per concern (`specs`, `tickets`, `plans`, `github`...), with its command
  classes in `commands/`, its data holders in `models/` and its exceptions in `models/exceptions/`.
- **No module docstring, and a Google docstring on every class, function and method**, in every harness file, as in
  the code of P0: private and nested ones included, and the files of the backlog too. The same rules as
  [Docstrings and comments](#docstrings-and-comments) apply: prose after the summary line goes under `Notes:`. What a
  file does and how it is used are written under the `Notes:` of its class's docstring (a command's usage under its
  `<Name>Command` class), or, in a file of the backlog, in the docstring of its `main` or main function; a text a command
  prints stays in its argparse description or its `USAGE` constant.
- **A command file keeps its path**, since workflows, skills, hooks and agents call it. It holds no docstring, only
  `from __future__ import annotations`, `import sys` and `from pathlib import Path` under their comment (after its
  shebang, when it is executable), and this block, the only code at module level and the only import below the top
  of a file:

  ```python
  if __name__ == "__main__":
      sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
      from erp_harness.specs.commands.spec_ids_command import SpecIdsCommand

      sys.exit(SpecIdsCommand().main(sys.argv[1:]))
  ```

- Every command subclasses `HarnessCommand` (`erp_harness/commands/harness_command.py`) and writes its work in
  `handle(argv)`. `main(argv)` sends the logs to stderr at the level of `ERP_HARNESS_LOG_LEVEL` (`WARNING` by
  default), so stdout, which tests, hooks and workflows parse, never changes. A refusal the command prints itself
  (its usage, a hook's message) is logged at `INFO`. Commands print, may use `argparse`, and read `sys.argv` only
  through `main`; other classes return values.
- **Standard library only**, and `yaml`: no Pydantic. Data holders are `@dataclass(frozen=True)` or `NamedTuple`.
- Tests import the classes (`.claude/scripts` is on pytest's `pythonpath`) and run a command file as a child process.
- **The files not converted yet are their lines in `[tool.ruff.lint.per-file-ignores]` of `pyproject.toml`, and
  nothing else.** `tests/conventions/` skips exactly those, but for the two docstring rules, and fails on a line that
  names no file. Converting a file removes its line; a new harness file is written to this standard and never listed.

## Formatting and prose

- Ruff handles formatting, with lines up to 120 characters and double quotes.
- Write docstrings, messages and documentation in plain British English: `Initialise`, `normalised`, `colour`,
  `catalogue`. Identifiers use `catalog`.
- Do not use em dashes.
