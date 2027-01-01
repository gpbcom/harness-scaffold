🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › ⚙️ [T1 Engine core](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T01-15 No field of a Pydantic model is a dictionary

# 📌 REQ-T01-15 No field of a Pydantic model is a dictionary

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

**Built:** ⬜ not yet

## 🗣️ Statement

No field of a Pydantic model of `src/hscaffold/` or `packaging/` may be a dictionary: a map keyed by an enum must be a
model with one field per member, a map with open keys a list of entry models, and a JSON Schema a model of the keys the
engine uses, and a convention test, `model-dict-field`, must refuse a new dictionary field.

## 💭 Why

[D66](../../../06-decisions/technical/d66-a-model-s-field-is-never-a-dictionary.md): a dictionary field has none of a
model's checks, so its keys are not validated and the code that reads it has no type for what it reads. The rule "No
raw dictionary returned" of `AGENT.md` (`public-raw-dict`) already refuses a public method that returns a dictionary,
but lets a field hold one. On 2026-12-29, 51 fields in 36 files of `src/hscaffold/` are dictionaries
([REQ-T01-06](req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md)).

## ☑️ Acceptance criteria

1. Given a field of a Pydantic model (a class that derives from `BaseModel` or `RootModel`, directly or through
   another model of the engine) typed `Dict`, `dict`, `Mapping`, `MutableMapping`, `DefaultDict` or `OrderedDict`,
   alone or inside an `Optional`, a `Union` or a `List`, in a file of `src/hscaffold/` or `packaging/`, when
   `tests/convention` runs, then `model-dict-field` fails once, naming the file, the line, the class and the field.
2. Given a `RootModel` whose root type is a dictionary, when the conventions run, then the rule fails the same way.
3. Given a `ClassVar` constant, a parameter, a local variable, a private helper, a Pydantic validator or serialiser
   that converts the data on disk, or `model_config`, when the conventions run, then the rule does not judge it; nor
   does it read `tests/` or the bootstrap harness, as `public-raw-dict` does not.
4. Given the rule's broken fixture (`tests/convention/fixtures/model-dict-field/`, its files `*.txt`), when it is copied
   without that suffix and the conventions run on it, then the rule fails exactly once and names the file; the clean
   fixture and a new empty package pass it ([REQ-T01-06](req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md)).
5. Given `AGENT.md`, when it is read, then its table holds the row of `model-dict-field` with its scanner and its
   broken fixture, and its paragraph "No raw dictionary returned" says that a field of a model never holds a dictionary.
6. Given a map keyed by an enum, when it is converted, then it is a model with one field per member of the enum,
   optional where the map may leave the member out today. (Proposed: the same holds for a map whose keys are a fixed
   set of names that no enum lists, such as a count of tokens.)
7. Given a map with open keys (environment variables, paths, names), when it is converted, then it is a list of entry
   models, each with its key and its value: the environment of `HeadlessCommand` is a `List[EnvironmentVariable]`, each
   with its `name` and its `value`.
8. Given a JSON Schema (the `input_schema` and `output_schema` of the MCP server's tools), when it is converted, then
   it is a model of the schema's keys the engine uses (`type`, `properties`, `required` and the others it reads or
   writes), its `properties` a list of entries by criterion 7.
9. Given the converted models, when the source is read, then none is a `RootModel` that keeps a dictionary inside, and
   no dictionary is replaced by a field typed `JsonValue` that would hold the same mapping.
10. Given the development branch once the ticket is merged, when the conventions run, then `model-dict-field` reports
    none: every dictionary field present when the ticket runs is converted, the 51 of 2026-12-29 and those the tickets
    merged before it added.
11. Given each converted model and each new entry model, when its tests are listed, then it has the six tests of a
    model: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`,
    `test_rejects_unknown_keys` and `test_round_trip` ([NFR-MAINT-05](../../../05-non-functional/maintainability.md)).
12. (Proposed, the conservative assumption where the specifications say nothing.) Given a file the engine reads or
    writes (`harness.yaml`, the catalogues of `conf/`, the JSON files of a ticket or a run) or a payload it exchanges
    with another program (the MCP protocol, a Git host's or a project tool's API), when it holds a mapping today, then
    it keeps that shape: a validator reads the mapping into the list of entries or the model, and a serialiser writes
    the same mapping back, so that a file written before the change is read unchanged and a file written after it is
    byte for byte the one written before.
13. Given a project that sets nothing, when any command runs, then its output, its messages, its files and its exit
    codes are as before, and every existing test passes but those that build a converted model, which build it the new
    way ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📊 Measure

Dictionary fields of Pydantic models in `src/hscaffold/` and `packaging/` on the main branch: 0. Files and payloads
whose shape changed: 0. Converted models without their six tests: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[T1 Engine core](../README.md) and every capability whose models change, [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md).

## 🧪 Tests

The broken fixture of `model-dict-field` in `tests/convention/`, and a test of the scanner for each form of criteria 1
to 3. The six tests of each
converted model and each new entry model in `tests/model/`, the round trip of each one that reads a mapping from disk
checking that the mapping comes back unchanged. The existing tests of the code that reads the models, run unchanged
but for the models they build. On Windows, macOS and Linux (P9, ticket T9.71).

## ❓ Open questions

None.

---

⬅️ [REQ-T01-14 A personal level for the method, on one's own tickets](req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md) · ⬆️ [Up](README.md)
