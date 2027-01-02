# 🎫 T9.71: No field of a Pydantic model is a dictionary

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.71](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S27](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27), no fixed dates: the one-shot call and the HTTP exchange; its part for this ticket is that no model field is a dictionary.
- **Epic:** [E9.4 Agent calls and runnables](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): one engine path for every one-off agent call, the decorators of errors and retries, every class that runs something a runnable, and no field of a Pydantic model a dictionary.

## 🔭 What it delivers

- The convention rule `model-dict-field`, with its scanner in `tests/convention/scanner/field/` and its broken fixture in `tests/convention/fixtures/model-dict-field/`, as [REQ-T01-15](../../specs/03-technical/t01-engine-core/requirements/req-t01-15-no-field-of-a-pydantic-model-is-a-dictionary.md) asks.
- The row of `model-dict-field` in the table of `AGENT.md`, and its paragraph "No raw dictionary returned" saying that a field of a model never holds a dictionary, as [D66](../../specs/06-decisions/technical/d66-a-model-s-field-is-never-a-dictionary.md) decides.
- Every dictionary field of a Pydantic model of `src/hscaffold/` and `packaging/` present when the ticket runs converted, with the code that reads them (51 fields in 36 files on 2026-12-29, among them `McpToolDescription.input_schema` and `output_schema` of T9.35), as [REQ-T01-15](../../specs/03-technical/t01-engine-core/requirements/req-t01-15-no-field-of-a-pydantic-model-is-a-dictionary.md) asks.
- A map keyed by an enum becomes a model with one field per member, a map with open keys a list of entry models, and a JSON Schema a model of the keys the engine uses, never a `RootModel` that keeps a dictionary, as [D66](../../specs/06-decisions/technical/d66-a-model-s-field-is-never-a-dictionary.md) decides.
- Each file the engine reads or writes, and each payload it exchanges, keeps its shape, a validator and a serialiser converting between the entries and the mapping (Proposed), as [REQ-T01-15](../../specs/03-technical/t01-engine-core/requirements/req-t01-15-no-field-of-a-pydantic-model-is-a-dictionary.md) criterion 12 says.

## 📚 Features, use cases and business rules

- [📌 REQ-T01-15 No field of a Pydantic model is a dictionary](../../specs/03-technical/t01-engine-core/requirements/req-t01-15-no-field-of-a-pydantic-model-is-a-dictionary.md): "No field of a Pydantic model of `src/hscaffold/` or `packaging/` may be a dictionary".
- [📜 D66 A model's field is never a dictionary](../../specs/06-decisions/technical/d66-a-model-s-field-is-never-a-dictionary.md): "each becomes a Pydantic model, by the kind of its keys, and a convention test, `model-dict-field`, refuses a new one".
- [📌 REQ-T01-06 The engine's code follows the source project's AGENT.md](../../specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md): the convention tests and fixtures the new rule joins.
- [📜 D47 v2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a project that sets nothing sees no change.

## 🏗️ Technical pages it builds on

- [🏗️ Coding rules](../../technical/coding-rules.md#the-convention-tests): each convention rule "has a scanner that reads every file of `src/hscaffold/` and `tests/`, and a broken fixture that the scanner must fail exactly once".
- [🏗️ Coding rules, models and data names](../../technical/coding-rules.md#models-and-data-names): "Models are Pydantic models, never dataclasses", in `model/<layer>/<folder>/<entity>/`, which is where the new entry models go.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout): `model/` imports only `model/` and `core/exception/` and never logs, and `tests/` has the same folders as the code it tests.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes the engine's models and convention tests, and no front end.

## 📊 Budgets touched

- [⏱️ Maintainability](../../specs/05-non-functional/maintainability.md#measure): NFR-MAINT-05, every model has its round-trip test, and every field of every model has a test that refuses a bad value and one that accepts a good one.

## ☑️ Acceptance criteria

1. **Given** a field of a Pydantic model (deriving from `BaseModel` or `RootModel`, directly or through another model of the engine) typed `Dict`, `dict`, `Mapping`, `MutableMapping`, `DefaultDict` or `OrderedDict`, alone or inside an `Optional`, a `Union` or a `List`, in a file of `src/hscaffold/` or `packaging/`, **when** `tests/convention` runs, **then** `model-dict-field` fails once, naming the file, the line, the class and the field. ([REQ-T01-15](../../specs/03-technical/t01-engine-core/requirements/req-t01-15-no-field-of-a-pydantic-model-is-a-dictionary.md) criterion 1)
2. **Given** a `RootModel` whose root type is a dictionary, **when** the conventions run, **then** the rule fails the same way. (REQ-T01-15 criterion 2)
3. **Given** a `ClassVar` constant, a parameter, a local variable, a private helper, a Pydantic validator or serialiser that converts the data on disk, `model_config`, a file of `tests/` or of the bootstrap harness, **when** the conventions run, **then** the rule does not judge it. (REQ-T01-15 criterion 3)
4. **Given** the broken fixture of `model-dict-field`, its files `*.txt`, **when** it is copied without that suffix and the conventions run on it, **then** the rule fails exactly once and names the file, and the clean fixture and a new empty package pass it. (REQ-T01-15 criterion 4)
5. **Given** `AGENT.md`, **when** it is read, **then** its table holds the row of `model-dict-field` with its scanner and its broken fixture, and its paragraph "No raw dictionary returned" says that a field of a model never holds a dictionary. (REQ-T01-15 criterion 5)
6. **Given** a map keyed by an enum, **when** it is converted, **then** it is a model with one field per member of the enum, optional where the map may leave the member out today, and the same holds for a map whose keys are a fixed set of names that no enum lists (Proposed). (REQ-T01-15 criterion 6)
7. **Given** a map with open keys (environment variables, paths, names), **when** it is converted, **then** it is a list of entry models, each with its key and its value, such as the environment of `HeadlessCommand` as a `List[EnvironmentVariable]`, each with its `name` and its `value`. (REQ-T01-15 criterion 7)
8. **Given** a JSON Schema, such as the `input_schema` and `output_schema` of the MCP server's tools, **when** it is converted, **then** it is a model of the schema's keys the engine uses (`type`, `properties`, `required` and the others it reads or writes), its `properties` a list of entries. (REQ-T01-15 criterion 8)
9. **Given** the converted models, **when** the source is read, **then** none is a `RootModel` that keeps a dictionary inside, and no dictionary is replaced by a field typed `JsonValue` that would hold the same mapping. (REQ-T01-15 criterion 9)
10. **Given** the development branch once the ticket is merged, **when** the conventions run, **then** `model-dict-field` reports none: every dictionary field present when the ticket runs is converted, those of 2026-12-29 and those the tickets merged before it added. (REQ-T01-15 criterion 10)
11. **Given** each converted model and each new entry model, **when** its tests are listed, **then** it has `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. (REQ-T01-15 criterion 11)
12. **Given** a file the engine reads or writes (`harness.yaml`, the catalogues of `conf/`, the JSON files of a ticket or a run) or a payload it exchanges with another program (the MCP protocol, a Git host's or a project tool's API) that holds a mapping today, **when** it is read and written back after the change, **then** a file written before is read unchanged and a file written after is byte for byte the one written before (Proposed). (REQ-T01-15 criterion 12)
13. **Given** a project that sets nothing, **when** any command runs, **then** its output, messages, files and exit codes are as before, and every existing test passes but those that build a converted model, which build it the new way. (REQ-T01-15 criterion 13, [D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))

## 🚫 Out of scope

- Dictionaries in parameters, local variables, private helpers and `ClassVar` constants, which may stay, see [D66](../../specs/06-decisions/technical/d66-a-model-s-field-is-never-a-dictionary.md).
- The models of `tests/` and of the bootstrap harness, which are exempt as for `public-raw-dict`, see [D66](../../specs/06-decisions/technical/d66-a-model-s-field-is-never-a-dictionary.md).
- The dictionary fields that tickets merged after this one would add: they meet the rule as they land, see [D66](../../specs/06-decisions/technical/d66-a-model-s-field-is-never-a-dictionary.md).
- The publication of 1.0.0, which waits for this ticket, see [T9.70](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s34).

## 🧐 Assumptions

- [REQ-T01-15](../../specs/03-technical/t01-engine-core/requirements/req-t01-15-no-field-of-a-pydantic-model-is-a-dictionary.md) is still proposed. Its "(Proposed)" items are taken as written: a map with a fixed set of names that no enum lists becomes a model with one field per name, and files and payloads keep their shape.
- The files and counts named by the roadmap row and the requirement are those of 2026-12-29. The fields converted are those present when the ticket runs, so the plan lists them again from the source.
- The roadmap row lists model files, their tests, the scanner, the fixture and documents, but no file of the code that reads the models, although it asks to convert that code. The plan adds each such file it finds.
