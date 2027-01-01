# 🎫 T9.71: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- No field of a model of the engine or packaging code is a dictionary, and no `RootModel` or `JsonValue` field may keep the mapping ([TICKET.md](TICKET.md), criteria 1, 9 and 10, [D66](../../specs/06-decisions/technical/d66-a-model-s-field-is-never-a-dictionary.md)).
- Files and payloads keep their shape and a project that sets nothing sees no change ([REQ-T01-15](../../specs/03-technical/t01-engine-core/requirements/req-t01-15-no-field-of-a-pydantic-model-is-a-dictionary.md) criteria 12 and 13, [D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- Models are Pydantic models in their own entity folders, import only `hscaffold.model` and `hscaffold.core.exception`, and never log ([`AGENT.md:16-17`](../../../AGENT.md#L16-L17)).
- Each model has its six tests and every field a test that refuses a bad value ([maintainability](../../specs/05-non-functional/maintainability.md#measure), NFR-MAINT-05).
- The instructions loaded by every session stay within a byte budget ([`tests/harness/rules/helpers.py:27`](../../../tests/harness/rules/helpers.py#L27)).
- Wave 7 (K67 to K69) was added after approval because the conversions broke the type check of the tests: 170 mypy errors in 69 files, as recorded in [PROGRESS.md](PROGRESS.md).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Shape on disk after the conversion | Read the old mapping, write it back with a serialiser | Write lists to disk | A validator and a serialiser per field |
| [📜 D2](#d2) | Which shape replaces a dictionary | By the kind of its keys: per-member model for enum or fixed names, list of entry models for open keys | One list of entries everywhere | More classes and folders |
| [📜 D3](#d3) | Three enum-keyed maps kept as lists | `routing`, `by_status` and `by_origin` are lists of entries | One field per member | Departs from D66 for three fields |
| [📜 D4](#d4) | Where the entry models live | Five generic entries in `model/core/entry/`, and specific entries where the value is a model or an enum | One entry per field | Generic `key` and `value` names |
| [📜 D5](#d5) | How a JSON Schema is modelled | One self-referencing `McpJsonSchema` that refuses unknown keys and preserves their order | A `JsonValue` field (refused) | Unknown schema keys are refused |
| [📜 D6](#d6) | Values that are any JSON | Store each value in a `JsonEntry` next to its key | A typed model per payload | Values stay unchecked |
| [📜 D7](#d7) | The untrusted briefs catalogue | Change the section of the engine catalogue to a list of `{path, fields}` | Keep the mapping and convert | The old form is refused |
| [📜 D8](#d8) | How readers compare and rebuild mappings | Turn entries back into a mapping at the point of use | Compare entry lists | Mappings rebuilt at use |
| [📜 D9](#d9) | How the scanner detects a dictionary | Subclass the scanner of `public-raw-dict` | An independent scanner | Coupled to `public-raw-dict` |
| [📜 D10](#d10) | Room for the rule in [`AGENT.md`](../../../AGENT.md) | Shorten other text of the project section | Raise the load budget | Some rule sentences dropped |
| [📜 D11](#d11) | Feeding a mapping to a test of by-name loading | Use `model_validate` with instances as values | Construct with aliases | One input not type-checked |
| [📜 D12](#d12) | Keeping the mapping coverage of FindingCounts | Build `CountEntry` lists in the full construction and add a test for mappings | Entries only | One extra test |
| [📜 D13](#d13) | The answers file-order test | Read the mapping with `SetupSummary.model_validate` | Build `TextEntry` objects | Untyped input |
| [📜 D14](#d14) | Mixed lists of entries and mappings | Declare them as typed locals such as `List[Union[CountEntry, JsonValue]]` | Split the cases | One extra local per test |
| [📜 D15](#d15) | Reading the shipped interview fragments in a test | Narrow each `JsonValue` level with `isinstance` asserts | Validate into a model | More lines |
| [📜 D16](#d16) | Converting the `make_verdict` fixture | Keep its dictionary signature and call `RunVerdict` field validators on the loaded instance | Take entry models | An unusual validator call |
| [📜 D17](#d17) | Test helpers that take dictionaries | Keep their signatures and convert where the model is built | Rewrite the cases as lists | Repeated conversions |
| [📜 D18](#d18) | Large expected values in tests | Write the panel briefs and comment styles out entry by entry | Comprehensions | Longer tests |

## <a id="d1"></a>📜 D1: Shape on disk after the conversion

**Chosen:** Read the old mapping, write it back with a serialiser · **Where:** [`src/hscaffold/model/extension/adapter/ai/headless/command/command.py:63-109`](../../../src/hscaffold/model/extension/adapter/ai/headless/command/command.py#L63-L109) · **Source:** plan (REQ-T01-15 criterion 12, Proposed)

| Option | For | Against |
| --- | --- | --- |
| ✅ Validator reads the mapping, serialiser writes it | `harness.yaml`, catalogues and payloads stay unchanged, so criteria 12 and 13 and D47 hold. Applied to fields kept only in memory too. | Each converted field carries a validator and a serialiser to keep in step. |
| Change the files to lists of entries | No converter code. | A project that sets nothing would see its files and payloads change, against criterion 12 and D47. |

**Trade-off:** More code per field, and the in-memory shape differs from the written one. It is the price of changing no file format.

**Revisit when:** a file format gets a versioned change of its own, where the list form could be written directly.

## <a id="d2"></a>📜 D2: Which shape replaces a dictionary

**Chosen:** By the kind of its keys: per-member model for enum or fixed names, list of entry models for open keys · **Where:** [`src/hscaffold/model/module/qa/verdict/count/kind/kind.py:25`](../../../src/hscaffold/model/module/qa/verdict/count/kind/kind.py#L25) · **Source:** plan, D66

| Option | For | Against |
| --- | --- | --- |
| ✅ Shape chosen by key kind | A per-member model makes an unknown key a validation error and names every key. It is what D66 and criteria 6 and 7 ask. | Several new classes and folders. |
| A list of entries everywhere | One pattern only. | Loses the fixed key set for enum maps, against criterion 6. |
| A `RootModel` or a `JsonValue` field holding the mapping | Almost no code. | Refused by D66 and criterion 9. |

**Trade-off:** More types to maintain in exchange for a checked shape.

**Revisit when:** a map gains or loses a member often, so that a field per member costs more than it checks.

## <a id="d3"></a>📜 D3: Three enum-keyed maps kept as lists

**Chosen:** `routing`, `by_status` and `by_origin` are lists of entries · **Where:** [`src/hscaffold/model/core/config/orchestrator/config.py:104`](../../../src/hscaffold/model/core/config/orchestrator/config.py#L104) · **Source:** plan, reviewer follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ Lists of `TextEntry` and `CountEntry` | The approved plan pins them as open-key entries, and the files keep their shape. | Departs from D66 and criterion 6, which ask for one field per member. |
| A model with one field per member | Follows D66; an unknown kind is refused by the shape. | Was not in the plan. Its cost was not measured. |

**Trade-off:** Less shape checking by type; the validators keep the checks they had. Why the plan treated these keys as open is not recorded: this is an open point for the person.

**Revisit when:** the person rejects the departure, or a later ticket converts them (K16, K20).

## <a id="d4"></a>📜 D4: Where the entry models live

**Chosen:** Five generic entries in `model/core/entry/`, and specific entries where the value is a model or an enum · **Where:** [`src/hscaffold/model/core/entry/text/text.py:13`](../../../src/hscaffold/model/core/entry/text/text.py#L13) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Generic entries plus specific ones | [`AGENT.md`](../../../AGENT.md) asks that similar logic be written once; one place for key and value checks. | A generic `key` says less than a named field. |
| One entry model per converted field | Every field name says what it is, as `EnvironmentVariable` does. | Many near-identical classes, each with six tests and its exceptions. |

**Trade-off:** Generic names for plain maps. `EnvironmentVariable`, which REQ-T01-15 names, is specific.

**Revisit when:** a generic entry needs a field-specific rule: then it earns its own class.

## <a id="d5"></a>📜 D5: How a JSON Schema is modelled

**Chosen:** One self-referencing `McpJsonSchema` that refuses unknown keys and preserves their order · **Where:** [`src/hscaffold/model/module/mcp/schema/schema.py:33`](../../../src/hscaffold/model/module/mcp/schema/schema.py#L33) · **Source:** plan, read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ One self-referencing model, named schemas | Keeps criteria 8, 9 and 12. Each property carries its name, which avoids an import loop between two files. | It needs a wrap validator that reorders the instance dictionary ([`src/hscaffold/model/module/mcp/schema/schema.py:87-108`](../../../src/hscaffold/model/module/mcp/schema/schema.py#L87-L108)) and refuses keys it does not list. |
| A separate model for a property | Names the property entry explicitly. | The two files would import each other. |
| A `JsonValue` schema field | No model to maintain. | Would hold the same mapping, which criterion 9 refuses. |

**Trade-off:** A future tool using another JSON Schema key fails until the key is added.

**Revisit when:** a tool needs `format`, `minimum`, `oneOf` or another key the model does not list.

## <a id="d6"></a>📜 D6: Values that are any JSON

**Chosen:** Store each value in a `JsonEntry` next to its key · **Where:** [`src/hscaffold/model/core/entry/value/value.py:12`](../../../src/hscaffold/model/core/entry/value/value.py#L12) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ List of `JsonEntry` | The keys are list entries, so no field holds the old mapping. Covers Notion properties, agent results, MCP answers and QA scenarios. | The value itself is unchecked JSON. |
| A typed model per payload | Checked values. | The values of a Notion property or an agent result are open; no source lists their shape. |

**Trade-off:** Values stay untyped, as they were.

**Revisit when:** a payload gets a fixed schema.

## <a id="d7"></a>📜 D7: The untrusted briefs catalogue

**Chosen:** Change the section of the engine catalogue to a list of `{path, fields}` · **Where:** [`src/hscaffold/conf/app.yaml:8525`](../../../src/hscaffold/conf/app.yaml#L8525) · **Source:** K66 plan change, reviewer follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ List form in the file | The model reads what it holds, with no converter; only the engine reads this catalogue. | Departs from "each file keeps its shape"; the mapping form is now refused. |
| Keep the mapping in the file and convert on read | Consistent with D1. | Why K66 did not choose it is not recorded: an open point. |

**Trade-off:** One file format changed, inside the engine only.

**Revisit when:** the person prefers the mapping, by adding it to the validator.

## <a id="d8"></a>📜 D8: How readers compare and rebuild mappings

**Chosen:** Turn entries back into a mapping at the point of use · **Where:** [`src/hscaffold/engine/managed/layer/merge/merge.py:57-61`](../../../src/hscaffold/engine/managed/layer/merge/merge.py#L57-L61) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Call `serialize_fields` and compare dictionaries | The merge keeps its previous comparisons: dictionary equality ignores order, which list equality would not. | A dictionary is rebuilt at each comparison, and readers call a serialiser method directly. |
| Compare the entry lists | No rebuild. | Two items with the same settings in another order would then differ, a change of behaviour (D47). |

**Trade-off:** Some repeated conversion for unchanged behaviour. No performance was measured.

**Revisit when:** a measurement shows the rebuild matters.

## <a id="d9"></a>📜 D9: How the scanner detects a dictionary

**Chosen:** Subclass the scanner of `public-raw-dict` · **Where:** [`tests/convention/scanner/field/model_dict.py:12`](../../../tests/convention/scanner/field/model_dict.py#L12) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Subclass `PublicRawDictScanner` | Both rules name a dictionary the same way, string annotations and `Literal` included. | The new rule changes if the detection of the other changes. |
| A scanner written on its own | Independent. | Duplicates the detection, against the rule that similar logic is written once (D36). |

**Trade-off:** A coupling between two rules, which mean the same thing by "dictionary".

**Revisit when:** the two rules need to differ on what counts as a dictionary.

## <a id="d10"></a>📜 D10: Room for the rule in [`AGENT.md`](../../../AGENT.md)

**Chosen:** Shorten other text of the project section · **Where:** [`AGENT.md:21-23`](../../../AGENT.md#L21-L23) · **Source:** plan change of 2027-01-01 01:51, K65

| Option | For | Against |
| --- | --- | --- |
| ✅ Shorten sentences above the table | Keeps the loaded instructions under the budget of [`tests/harness/rules/helpers.py:27`](../../../tests/harness/rules/helpers.py#L27) bytes. | Some rule sentences are gone, not only wording. |
| Raise the budget | Nothing is dropped. | Every session pays for it; no decision asked for this. |

**Trade-off:** Less detail in [`AGENT.md`](../../../AGENT.md); the follow-up asks to check that the coding rules still state it.

**Revisit when:** the budget changes, or the sentences are found nowhere else.

## <a id="d11"></a>📜 D11: Feeding a mapping to a test of by-name loading

**Chosen:** Use `model_validate` with instances as values · **Where:** [`tests/model/module/mcp/schema/test_schema.py:102`](../../../tests/model/module/mcp/schema/test_schema.py#L102) · **Source:** K67

| Option | For | Against |
| --- | --- | --- |
| ✅ `model_validate` | Still tests loading by field name. | That input is not statically checked. |
| Construct with the aliases `additionalProperties` and `anyOf` | Statically checked, as the Pydantic mypy plugin accepts them. | No longer tests loading by name. |

**Trade-off:** Static typing of one input, to keep what the test proves.

**Revisit when:** the mypy plugin accepts field names in the constructor.

## <a id="d12"></a>📜 D12: Keeping the mapping coverage of FindingCounts

**Chosen:** Build `CountEntry` lists in the full construction and add a test for mappings · **Where:** [`tests/model/module/qa/verdict/count/kind/test_kind.py:49`](../../../tests/model/module/qa/verdict/count/kind/test_kind.py#L49) · **Source:** K67

| Option | For | Against |
| --- | --- | --- |
| ✅ A separate test through `model_validate` | Keeps the coverage of mappings and lists of mappings. | One more test. |
| Convert to entries only | Shorter. | Loses the list-of-mappings coverage. |

**Trade-off:** One extra test.

**Revisit when:** the model stops accepting mappings.

## <a id="d13"></a>📜 D13: The answers file-order test

**Chosen:** Read the mapping with `SetupSummary.model_validate` · **Where:** [`tests/model/module/setup/summary/test_summary.py:134-138`](../../../tests/model/module/setup/summary/test_summary.py#L134-L138) · **Source:** K67

| Option | For | Against |
| --- | --- | --- |
| ✅ `model_validate` on the mapping | The order of the file is really checked. | That input is not statically typed. |
| Build `TextEntry` objects | Typed. | The order check would be trivial. |

**Trade-off:** Static typing, for a meaningful assertion.

**Revisit when:** the file form of the answers changes.

## <a id="d14"></a>📜 D14: Mixed lists of entries and mappings

**Chosen:** Declare them as typed locals such as `List[Union[CountEntry, JsonValue]]` · **Where:** [`tests/model/module/ticket/timing/call/test_call.py:169`](../../../tests/model/module/ticket/timing/call/test_call.py#L169) · **Source:** K67

| Option | For | Against |
| --- | --- | --- |
| ✅ Typed local and widened value aliases | The mixed input is still exercised. | One extra local per test. |
| `type: ignore` or `cast` | Shorter. | Forbidden by the task brief. |
| Split into entry-only and mapping-only cases | No wide type. | The mixed input would no longer be exercised. |

**Trade-off:** One extra local per test.

**Revisit when:** the models stop accepting both forms.

## <a id="d15"></a>📜 D15: Reading the shipped interview fragments in a test

**Chosen:** Narrow each `JsonValue` level with `isinstance` asserts · **Where:** [`tests/model/module/setup/interview/fragment/topic/test_topic.py:196`](../../../tests/model/module/setup/interview/fragment/topic/test_topic.py#L196) · **Source:** K67

| Option | For | Against |
| --- | --- | --- |
| ✅ `isinstance` asserts | A wrongly shaped catalogue fails at an explicit assert. | More lines. |
| Validate each pack into a model first | Less narrowing. | Why it was not chosen is not recorded beyond the trade-off above. |

**Trade-off:** More lines of test code.

**Revisit when:** a model of a pack file exists and the test can use it.

## <a id="d16"></a>📜 D16: Converting the `make_verdict` fixture

**Chosen:** Keep its dictionary signature and call `RunVerdict` field validators on the loaded instance · **Where:** [`tests/module/qa/report/text/conftest.py:31-48`](../../../tests/module/qa/report/text/conftest.py#L31-L48) · **Source:** K68

| Option | For | Against |
| --- | --- | --- |
| ✅ Call the validators on the instance | Callers stay unchanged and the model itself converts. | Calling a validator on an instance is unusual; on the class, mypy reads it as an instance method. |
| Build the entry and group models by hand | Typed and explicit. | More code in the fixture. |
| Change the signature to take entry models | Cleanest types. | Means editing two test files outside the task. |

**Trade-off:** An unusual call in one fixture, for unchanged callers.

**Revisit when:** the callers are edited anyway: then take entry models.

## <a id="d17"></a>📜 D17: Test helpers that take dictionaries

**Chosen:** Keep their signatures and convert where the model is built · **Where:** [`tests/extension/adapter/pm/notion/reader/test_page.py:64`](../../../tests/extension/adapter/pm/notion/reader/test_page.py#L64) · **Source:** K68 and K69

| Option | For | Against |
| --- | --- | --- |
| ✅ Convert inside the helper | Parametrised cases and assertions read as before. | A conversion line or comprehension repeated in several helpers. |
| Rewrite fixtures and cases as entry lists | No conversion. | A larger diff and less readable data. |
| `model_validate` on a dictionary | Short. | Forbidden by the task briefs. |

**Trade-off:** Repeated conversion lines ([`tests/module/mcp/answer/test_answer.py:53-54`](../../../tests/module/mcp/answer/test_answer.py#L53-L54), [`tests/module/setup/generation/pipeline/test_render.py:37-43`](../../../tests/module/setup/generation/pipeline/test_render.py#L37-L43)).

**Revisit when:** the repetition grows enough to earn a shared helper.

## <a id="d18"></a>📜 D18: Large expected values in tests

**Chosen:** Write the panel briefs and comment styles out entry by entry · **Where:** [`tests/extension/pack/typescript/typescript/test_description.py:45-57`](../../../tests/extension/pack/typescript/typescript/test_description.py#L45-L57) · **Source:** K68 and K69

| Option | For | Against |
| --- | --- | --- |
| ✅ Explicit entries | Type-checked, literal, and the TypeScript test now also pins the order. A new role or technique makes the model refuse the construction of [`tests/module/setup/interview/facilitation/agent/headless/test_headless.py:39`](../../../tests/module/setup/interview/facilitation/agent/headless/test_headless.py#L39). | Longer. |
| A comprehension over a local dictionary or through `model_validate` | Shorter. | The brief of K68 forbade `model_validate`; the pinned value would no longer be literal. |

**Trade-off:** Longer test code.

**Revisit when:** the lists of roles or styles change often.

## 🧐 Assumptions behind the choices

None.
