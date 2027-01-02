🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › ⚙️ [Technical](README.md) › 📜 D66 A model's field is never a dictionary

# 📜 D66 A model's field is never a dictionary

**Status:** ✅ decided by the owner on 2026-12-29

## 🗺️ Context

The rule "No raw dictionary returned" of `AGENT.md`, enforced by the convention test `public-raw-dict` since T7.05,
refuses a public method of `src/` or `packaging/` that returns a dictionary: it returns a Pydantic model instead. The
same rule still lets a field of a model hold one ("parameters, fields and private helpers may hold one"). On
2026-12-29, 51 fields of Pydantic models in 36 files of `src/hscaffold/` are dictionaries, among them:

- maps keyed by an enum, such as the tiers and the reasoning levels of `ProviderCatalog` (`Dict[AgentTier, str]`,
  `Dict[ReasoningLevel, str]`) and the commands of `LanguageConfig` (`Dict[LanguageCommand, LanguageCommandConfig]`);
- maps with open keys, such as the environment variables of `HeadlessCommand` (`Dict[str, str]`), the files of
  `IntegrationResult` (`Dict[str, List[str]]`), the owners of `SpecsConfig` and the properties of a Notion page or
  database (`Dict[str, JsonValue]`);
- JSON Schemas, such as `input_schema` and `output_schema` of the MCP server's tool descriptions
  (`Dict[str, JsonValue]`, from T9.35, still running on that day).

A dictionary field has none of a model's checks: its keys are not validated, a misspelt key is kept, and the code that
reads it has no type for what it reads.

## ⚖️ Options

| Question | Option | Trade-off |
|---|---|---|
| Where the work goes | **A new ticket of P9, before the publication of 1.0.0** | The running tickets are not changed, and 1.0.0 is published with the rule. One more ticket before T9.70 |
| | Inside the running tickets that wrote the fields | Each fixes its own, but approved plans change and the older fields stay |
| | After 1.0.0 | Nothing waits, but the published models change shape in the next version |
| How each map is replaced | **Fields for a map keyed by an enum, a list of entry models for a map with open keys, a model of the keys a JSON Schema uses** | Every key checked, every value typed. The models that change, and the code that reads them, change together |
| | A `RootModel` that wraps the dictionary | Few changes, but the dictionary stays inside and its keys stay unchecked |
| | A model per field, keys kept as a dictionary inside | The same dictionary one level down |

## 🔑 Choice

**No field of a Pydantic model of `src/` or `packaging/` is a dictionary: each becomes a Pydantic model, by the kind
of its keys, and a convention test, `model-dict-field`, refuses a new one.**

- **A map keyed by an enum** becomes a model with one field per member of the enum: `Dict[AgentTier, str]` becomes a
  model with one field per tier. (Proposed: the same holds for a map whose keys are a fixed set of names that no enum
  lists, such as the `input` and `output` of a count of tokens.)
- **A map with open keys** (environment variables, paths, names) becomes a list of entry models, each holding its key
  and its value: `Dict[str, str]` of environment variables becomes `List[EnvironmentVariable]`, each with its `name` and
  its `value`.
- **A JSON Schema** becomes a model of the keys of the schema the engine uses (`type`, `properties`, `required` and the
  others it reads or writes), its `properties` a list of entries by the rule above.
- **No `RootModel` wrapper** keeps a dictionary inside.
- **Scope:** every field of every Pydantic model of `src/` and `packaging/`. A `ClassVar` constant is no field.
  `tests/` and the bootstrap harness are exempt, as for `public-raw-dict`. Parameters, local variables and private
  helpers may still hold a dictionary.

## 🖋️ Decided by

The owner, on 2026-12-29: "No dictionaries in Pydantic BaseModels attributes (example: `Dict[str, JsonValue]` to be
replaced by a Pydantic model)", with the work in a new ticket of P9 placed before the publication of 1.0.0, the
running tickets left unchanged, and the three kinds of replacement above.

## 🌱 Consequences

- `AGENT.md` gains the row of `model-dict-field`, with its scanner and its broken fixture, and its paragraph "No raw
  dictionary returned" says that a field of a model never holds a dictionary
  ([REQ-T01-15](../../03-technical/t01-engine-core/requirements/req-t01-15-no-field-of-a-pydantic-model-is-a-dictionary.md),
  [REQ-T01-06](../../03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md)).
- Each model that changes keeps the six tests of a model, and each new entry model has its own six
  ([NFR-MAINT-05](../../05-non-functional/maintainability.md)).
- (Proposed, the conservative assumption where the specifications say nothing, TKT-8.) Every file the
  engine reads or writes, and every payload it exchanges with another program (the MCP protocol, a host's or a project
  tool's API), keeps its shape: where it holds a mapping, a validator reads the mapping into the list of entries or the
  model, and a serialiser writes it back as the same mapping. A project that sets nothing sees no change
  ([D47](../vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- The work is the ticket T9.71 of P9, in the epic of the agent calls and the runnables, which holds the engine's
  convention rules, and T9.70 waits for it
  ([D65](../distribution/d65-the-first-published-release-is-1-0-0-with-every-p9-epic.md)). It converts every such field
  present when it runs, the 51 of 2026-12-29 and those the running tickets add; the tickets that follow it meet the
  rule as they land.
- It rules out a model field typed `Dict`, `dict`, `Mapping`, `MutableMapping`, `DefaultDict` or `OrderedDict`, alone,
  in an `Optional`, a `Union` or a list, and a `RootModel` over one.

## 🔗 Related

[D37 Pydantic models in one models package, in layers, with no class methods](d37-pydantic-models-layers-and-no-classmethods.md),
[D38 Data names in kebab-case, Python names in snake_case](d38-kebab-case-data-names.md),
[D54 The engine's code in layers, and one class per entity or action](d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md),
[D21 Harness-Scaffold's own code follows the source project's AGENT.md](../vision/d21-own-rules-are-simpleerp-s-agent-md.md),
[REQ-T01-06](../../03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md),
[REQ-T01-15](../../03-technical/t01-engine-core/requirements/req-t01-15-no-field-of-a-pydantic-model-is-a-dictionary.md)

---

⬅️ [D63 The bootstrap harness's improvements become the engine's](d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md) · ⬆️ [Up](README.md) · ➡️ [D67 Faster tickets with the same gates](d67-faster-tickets-with-the-same-gates.md)
