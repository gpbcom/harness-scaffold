# 🎫 T9.17: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- One kind per role, each with its tier, tools, time limit and routing, in a section of the configuration; a test fails a kind with no entry and an entry that names no kind ([REQ-T06-21](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md), [D59](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)).
- With nothing set, behaviour stays as before, but for the two kinds made read-only ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- Models are Pydantic, in `model/<layer>/`, one class per file, five Python files per folder at most, and `model/` never logs ([`AGENT.md`](../../../AGENT.md)).
- Module classes outside the ticket read the builder's read-only tools ([`src/hscaffold/module/ticket/agent/agent.py:162`](../../../src/hscaffold/module/ticket/agent/agent.py#L162)).
- Tests that passed before a V2 ticket must not fail after it ([maintainability](../../specs/05-non-functional/maintainability.md#measure)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Shape of the section | Mapping `kinds`, keyed by kind | A list of entries naming their kind | A shape the specifications do not give |
| [📜 D2](#d2) | How tools are written | `AgentToolSet` of three values | A list of tools per kind | No custom combination |
| [📜 D3](#d3) | Old tables of the builder | Removed, read from the catalogue | Keep them beside the data | One test changed |
| [📜 D4](#d4) | Run time limit | `build` keeps `timeout_s` | Read it from the catalogue | `timeout-s` not yet used at run time |
| [📜 D5](#d5) | Time limit of kinds no class runs | 3600, the largest of today | A shorter value | A generous limit |
| [📜 D6](#d6) | Builder's source of configuration | Optional `config` argument | Always the shipped file | Every caller uses the default |
| [📜 D7](#d7) | Order of the new members | Appended after `runner` | Grouped by role | Order follows the requirement, not roles |
| [📜 D8](#d8) | Where the new error lives | A new family file | Add to the run errors | Two families in one package |
| [📜 D9](#d9) | Which errors become unreadable | The five named ones | `except Exception` | Unforeseen errors surface as themselves |
| [📜 D10](#d10) | Cache of the catalogue | An `Optional` attribute | A dictionary or `cached_property` | A failed read is retried |
| [📜 D11](#d11) | Tool set to tools | `match` with no default | A trailing raising case | No run-time fallback |
| [📜 D12](#d12) | Tier and tool validators | Check the string, then build | `try`/`except ValueError` | No cause kept |
| [📜 D13](#d13) | Missing-kind check | `model_validator` after | Inside `validate_kinds` | A `noqa` |
| [📜 D14](#d14) | YAML layout of entries | One flow mapping per line | Block mappings | Differs from some sections |
| [📜 D15](#d15) | Pack write-tool refusal | Left as it is | Extend to the two new read-only kinds | A pack may give them write tools |
| [📜 D16](#d16) | Documented role of each member | Wording of REQ-T06-21 | New wording | Two lines read alike |
| [📜 D17](#d17) | `test_defaults` of the entry | Parametrised, expects `ValidationError` | Inspect `model_fields` | Not the model's own error |
| [📜 D18](#d18) | Entry round trip | Compare the dumped keys too | Compare models only | Stricter |
| [📜 D19](#d19) | Missing kind tests | Every member | One example | 24 more cases |
| [📜 D20](#d20) | Bad catalogue values | Factories in one test | Literals, one test per error | Some indirection |
| [📜 D21](#d21) | Table of the builder tests | Value strings | Enum members | Less static checking |
| [📜 D22](#d22) | Proving a single read | Delete the file, clear the cache | A counting subclass | Relies on the reader's cache |
| [📜 D23](#d23) | Test fixtures | One `shipped_entries()` helper | Copy the shipped file | A second copy of the table |
| [📜 D24](#d24) | New kinds in routing tests | Explicit `NEW_KINDS` | Slice the enum | A later kind must be added |
| [📜 D25](#d25) | No agent definition test | Assert folders hold files first | Assert absence only | One more assertion |
| [📜 D26](#d26) | Pack step tests | Literal values | Enum members or a slice | The list is repeated |
| [📜 D27](#d27) | Run errors export test | Subset and sorted | Exact list | An extra export goes unseen |
| [📜 D28](#d28) | Placing the routing tests | New `routing/test_kind.py` | The existing files | One more test file |
| [📜 D29](#d29) | Read-only kinds in prose | Name all ten | Link to the catalogue | Can drift |
| [📜 D30](#d30) | Where the keys are documented | A conf README subsection | A table row only | A second place to keep true |
| [📜 D31](#d31) | Models README | Its own subsection | Rows in the adapters section | About 30 more lines |
| [📜 D32](#d32) | Adapter tier tables | Only the headless table lists 24 | All tables, or none | Readers check two places |

## <a id="d1"></a>📜 D1: Shape of the `agent-kinds` section

**Chosen:** one mapping `kinds`, keyed by kind value · **Where:** [`src/hscaffold/conf/app.yaml:7504`](../../../src/hscaffold/conf/app.yaml#L7504) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Mapping keyed by kind | An entry that names no kind is an unknown key, a kind without one a missing key, and no kind can appear twice in the loaded data | The specifications give the keys, not this shape |
| A list of entries, each with its kind | Every entry is self-describing | Duplicates and unknown kinds need their own checks |

**Trade-off:** a shape chosen by the plan, in exchange for checks that follow from it.

**Revisit when:** the owner confirms another shape for the proposed items of REQ-T06-21.

## <a id="d2"></a>📜 D2: How the tools of a kind are written

**Chosen:** an `AgentToolSet` of `none`, `read-only`, `editing` · **Where:** [`src/hscaffold/model/engine/orchestrator/run/agent/kind/enums.py:17`](../../../src/hscaffold/model/engine/orchestrator/run/agent/kind/enums.py#L17) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Three named sets | Criterion 3 of REQ-T06-21 names exactly these; a reader cannot be given a write tool by a typo in a list | A new combination needs code |
| A list of `AgentTool` per entry | Any combination | The specification names sets, and each of 24 entries would repeat its list |

**Trade-off:** flexibility for the specification's own vocabulary.

**Revisit when:** a role needs a tool combination outside the three.

## <a id="d3"></a>📜 D3: The tier and read-only tables of the builder

**Chosen:** remove `KIND_TIERS` and `READ_ONLY_KINDS`, keep `READ_ONLY_TOOLS` and `EDITING_TOOLS` · **Where:** [`src/hscaffold/engine/orchestrator/run/agent/request.py:41-50`](../../../src/hscaffold/engine/orchestrator/run/agent/request.py#L41-L50) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Read from the catalogue | Criterion 3 asks it; one source of truth | [`tests/engine/orchestrator/pack/default/test_parity.py:21`](../../../tests/engine/orchestrator/pack/default/test_parity.py#L21) had to change |
| Keep the tables beside the data | No test change | Two sources that can disagree |

**Trade-off:** one test line rewritten with the same values.

**Revisit when:** T9.21 to T9.23 move the module classes and the two tool constants lose their readers.

## <a id="d4"></a>📜 D4: Where a run's time limit comes from

**Chosen:** `build` keeps its `timeout_s` argument, and `timeout_for` is offered beside it · **Where:** [`src/hscaffold/engine/orchestrator/run/agent/request.py:206`](../../../src/hscaffold/engine/orchestrator/run/agent/request.py#L206) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Caller passes it | No module class outside the ticket changes | The catalogue's `timeout-s` and each class's `TIMEOUT_S` are two copies until they move |
| `build` reads it from the catalogue | One source now | Changes every caller, which T9.21 to T9.23 own |

**Trade-off:** a temporary duplication.

**Revisit when:** T9.21, T9.22 and T9.23 move the classes onto their kinds.

## <a id="d5"></a>📜 D5: Time limit of the kinds no class runs

**Chosen:** 3600 for `explainer`, `scribe`, `verifier`, `runner` and `doc-writer` · **Where:** [`src/hscaffold/conf/app.yaml:7514-7518`](../../../src/hscaffold/conf/app.yaml#L7514-L7518) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ The largest agent limit of today, the worker's | Conservative: no run is cut short ([`src/hscaffold/module/ticket/run/worker/worker.py:75`](../../../src/hscaffold/module/ticket/run/worker/worker.py#L75)) | A hung agent holds its slot longer |
| 1800, as the doc writer's runs in spec generation | A value the code already uses for that role | Shorter than the worker allows the same kind |

**Trade-off:** generous limits for roles whose need the specifications do not state.

**Revisit when:** the owner gives limits for these kinds.

## <a id="d6"></a>📜 D6: Where the builder reads its configuration

**Chosen:** an optional `config: AppConfigFile` before the logger, the shipped file by default · **Where:** [`src/hscaffold/engine/orchestrator/run/agent/request.py:52-61`](../../../src/hscaffold/engine/orchestrator/run/agent/request.py#L52-L61) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Optional argument | No caller changes; tests read their own file | Each new builder validates the section again |
| Always the shipped file | Simpler | Tests could not prove the values come from the file |

**Trade-off:** callers that create a builder per run validate the section per builder.

**Revisit when:** validating the section shows up as a cost, which nobody has measured.

## <a id="d7"></a>📜 D7: Order of the new members

**Chosen:** appended after `runner`, in the order of the requirement's table · **Where:** [`src/hscaffold/model/extension/adapter/ai/run/enums.py:51-61`](../../../src/hscaffold/model/extension/adapter/ai/run/enums.py#L51-L61) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Append | The order of the existing members, which the routes list follows, does not change | Related roles are apart |
| Group each beside a related kind | Reads by role | Reorders the listed routes |

**Trade-off:** readability for stability.

**Revisit when:** never needed for behaviour.

## <a id="d8"></a>📜 D8: Where the new error lives

**Chosen:** a new family, `SEAgentKindError`, in its own file · **Where:** [`src/hscaffold/engine/orchestrator/run/agent/exception/agent_kind_errors.py:7-12`](../../../src/hscaffold/engine/orchestrator/run/agent/exception/agent_kind_errors.py#L7-L12) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Own family | [`AGENT.md`](../../../AGENT.md) asks one family per file; reading a catalogue is not running an agent | A caller catching run errors does not catch it |
| Subclass `SEAgentRunError` | Existing handlers would catch it | A configuration fault would be reported as a failed run |

**Trade-off:** handlers of run errors let it through.

**Revisit when:** T9.19's one-off call needs one base for both.

## <a id="d9"></a>📜 D9: Which errors become `SEAgentKindCatalogUnreadable`

**Chosen:** the five named errors · **Where:** [`src/hscaffold/engine/orchestrator/run/agent/request.py:81-87`](../../../src/hscaffold/engine/orchestrator/run/agent/request.py#L81-L87) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Named errors | [`AGENT.md`](../../../AGENT.md) says to catch specific types | An unforeseen error keeps its own type |
| Broad `except Exception` | Every failure reads the same | Allowed only where a failure must not end the process |

**Trade-off:** an odd failure surfaces unwrapped.

**Revisit when:** such a failure is met.

## <a id="d10"></a>📜 D10: The per-instance cache

**Chosen:** `self.cache: Optional[AgentKindCatalog]` · **Where:** [`src/hscaffold/engine/orchestrator/run/agent/request.py:61`](../../../src/hscaffold/engine/orchestrator/run/agent/request.py#L61) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Optional attribute | Simplest typed form | A failed read is not cached, so the next call reads again |
| A dictionary like `AppConfigFile.cache` | Matches the reader | One value needs no key |
| `functools.cached_property` | No cache code | Makes `kind_catalog()` an attribute, which the interface does not allow |

**Trade-off:** repeated reads only when the file is broken.

**Revisit when:** a broken file is read in a loop.

## <a id="d11"></a>📜 D11: From a tool set to tools

**Chosen:** `match` with no default case · **Where:** [`src/hscaffold/engine/orchestrator/run/agent/request.py:126-132`](../../../src/hscaffold/engine/orchestrator/run/agent/request.py#L126-L132) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Exhaustive `match` | mypy reports a missing return if a member is added | No run-time fallback, which validation makes unreachable |
| A trailing case that raises | Fails loudly at run time | Hides the missing member from mypy |
| A class mapping from set to tools | Short | Another class constant to keep in step |

**Trade-off:** reliance on the type check.

**Revisit when:** mypy no longer covers this file.

## <a id="d12"></a>📜 D12: Validating the tier and the tool set

**Chosen:** check the stripped string against the values, then build the member · **Where:** [`src/hscaffold/model/engine/orchestrator/run/agent/kind/entry/entry.py:46-83`](../../../src/hscaffold/model/engine/orchestrator/run/agent/kind/entry/entry.py#L46-L83) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Check first | One raise covers `None`, wrong types and unknown values | No `ValueError` kept as cause |
| Call the constructor in `try` | Keeps the cause | More branches |

**Trade-off:** no cause, which the message replaces.

**Revisit when:** a caller needs the underlying error.

## <a id="d13"></a>📜 D13: Where the missing-kind check runs

**Chosen:** `model_validator(mode="after")` taking `self`, with `# noqa: N804` · **Where:** [`src/hscaffold/model/engine/orchestrator/run/agent/kind/catalog/catalog.py:67-83`](../../../src/hscaffold/model/engine/orchestrator/run/agent/kind/catalog/catalog.py#L67-L83) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ After validator | Matches the repository's other models and the interface | Needs the lint suppression, because of the classmethod-decorators setting of [`pyproject.toml`](../../../pyproject.toml) |
| Inside `validate_kinds` | No suppression | Mixes checking entries with checking completeness |

**Trade-off:** one suppression.

**Revisit when:** the lint setting changes.

## <a id="d14"></a>📜 D14: Layout of the entries in YAML

**Chosen:** one flow mapping per line · **Where:** [`src/hscaffold/conf/app.yaml:7506`](../../../src/hscaffold/conf/app.yaml#L7506) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ One line per kind | 24 kinds read as a table | Differs from the block style of some sections |
| Block mappings | Matches them | About four times as many lines |

**Trade-off:** local style for readability.

**Revisit when:** an entry gains many more keys.

## <a id="d15"></a>📜 D15: Write tools in a workflow pack step

**Chosen:** the pack model still refuses write tools for the planner and reviewer only · **Where:** [`src/hscaffold/model/engine/orchestrator/pack/step/step.py:96`](../../../src/hscaffold/model/engine/orchestrator/pack/step/step.py#L96) · **Source:** plan, ticket

| Option | For | Against |
| --- | --- | --- |
| ✅ Leave it | No specification asks otherwise ([TKT-8](../../harness/rules/tkt-8.md)) | A pack may name write tools for the ticket writer or the efficiency analyst |
| Refuse them for every read-only kind | Matches the catalogue | Changes pack behaviour the specifications do not state |

**Trade-off:** an open gap, recorded as an assumption.

**Revisit when:** the specifications say which kinds a pack may let write.

## <a id="d16"></a>📜 D16: The documented role of each new member

**Chosen:** the role wording of the requirement's table · **Where:** [`src/hscaffold/model/extension/adapter/ai/run/enums.py:11`](../../../src/hscaffold/model/extension/adapter/ai/run/enums.py#L11) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Specification wording | Traceable to REQ-T06-21 | `SPEC_WRITER` and `SPEC_REVIEWER` read almost alike |
| New, shorter wording | Could tell them apart | Drifts from the specification |

**Trade-off:** similar lines.

**Revisit when:** the requirement's table is reworded.

## <a id="d17"></a>📜 D17: `test_defaults` of the entry

**Chosen:** parametrised over the three keys, expecting pydantic's `ValidationError` · **Where:** [`tests/model/engine/orchestrator/run/agent/kind/entry/test_entry.py:33`](../../../tests/model/engine/orchestrator/run/agent/kind/entry/test_entry.py#L33) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Behaviour a caller sees | A missing field never reaches the before validator | The model's own exception cannot be asserted |
| Inspect `model_fields[...].is_required()` | Direct | Tests the declaration, not the behaviour |
| Build once from an empty mapping | Shorter | Does not show each key is required |

**Trade-off:** a library exception in the assertion.

**Revisit when:** missing fields raise the model's own error.

## <a id="d18"></a>📜 D18: The entry's round trip

**Chosen:** the JSON dump must equal the kebab-case input, and validate back · **Where:** [`tests/model/engine/orchestrator/run/agent/kind/entry/test_entry.py:103`](../../../tests/model/engine/orchestrator/run/agent/kind/entry/test_entry.py#L103) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Compare keys and values | Fixes the kebab-case keys of [`AGENT.md`](../../../AGENT.md) | An added serialised field fails it |
| Compare the re-validated entry only | Looser | A wrong key would pass |

**Trade-off:** strictness.

**Revisit when:** the entry gains a computed field.

## <a id="d19"></a>📜 D19: Testing a missing kind

**Chosen:** every `AgentKind` member, asserting the message names it · **Where:** [`tests/model/engine/orchestrator/run/agent/kind/catalog/test_catalog.py:86`](../../../tests/model/engine/orchestrator/run/agent/kind/catalog/test_catalog.py#L86) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Every member | Each kind shown to be required, without listing them by hand | 24 more cases |
| The `spec-judge` example only | Fewer cases | Says nothing about the others |

**Trade-off:** more cases.

**Revisit when:** the suite's run time demands it.

## <a id="d20"></a>📜 D20: Bad catalogue values

**Chosen:** factories with their expected exception in `test_rejects_bad_values` · **Where:** [`tests/model/engine/orchestrator/run/agent/kind/catalog/test_catalog.py:79`](../../../tests/model/engine/orchestrator/run/agent/kind/catalog/test_catalog.py#L79) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Factories | Fresh data and a readable id per case | Some indirection |
| Literal dictionaries built at import | Plain | Shared data between cases |
| One method per exception | Explicit | Breaks the standard six model tests of [`AGENT.md`](../../../AGENT.md) |

**Trade-off:** indirection.

**Revisit when:** the cases become hard to read.

## <a id="d21"></a>📜 D21: The table of the builder's tests

**Chosen:** value strings, turned into members in the test, with a test that the table equals the enum · **Where:** [`tests/engine/orchestrator/run/agent/test_request.py:96`](../../../tests/engine/orchestrator/run/agent/test_request.py#L96) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Strings | The file collected before the members existed | Less static checking of names |
| Members in the decorator | Checked statically | Collection fails while tests are written first |

**Trade-off:** less static checking.

**Revisit when:** the table is rewritten.

## <a id="d22"></a>📜 D22: Proving the section is read once

**Chosen:** delete the file, clear `AppConfigFile.cache`, expect the same object · **Where:** [`tests/engine/orchestrator/run/agent/test_request.py:125`](../../../tests/engine/orchestrator/run/agent/test_request.py#L125) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Real object | Fails if the builder reads again; no mock | Relies on the reader's cache attribute |
| A counting subclass | Counts reads | A new file in a folder already holding five |
| Identity check alone | Simple | Would pass if the reader served its cache |

**Trade-off:** coupling to the reader.

**Revisit when:** `AppConfigFile` changes its cache.

## <a id="d23"></a>📜 D23: Test fixtures for the section

**Chosen:** one `shipped_entries()` helper built from the table · **Where:** [`tests/engine/orchestrator/run/agent/test_request.py:72`](../../../tests/engine/orchestrator/run/agent/test_request.py#L72) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Helper | No dependence on the shipped file; table written once | A module-level helper in the test file |
| Copy and edit the shipped `app.yaml` | Real data | Fixtures move with it |
| Repeat the comprehension | Local | Duplicated code |

**Trade-off:** the table mirrors the YAML and both change together.

**Revisit when:** the folder needs a `helpers.py` for more shared code.

## <a id="d24"></a>📜 D24: Naming the new kinds in the routing tests

**Chosen:** an explicit `NEW_KINDS` `ClassVar` · **Where:** [`tests/engine/orchestrator/routing/test_kind.py:21`](../../../tests/engine/orchestrator/routing/test_kind.py#L21) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Explicit list | Fails loudly on a missing or renamed member; no dependence on order | A later kind is not covered until added |
| `list(AgentKind)[13:]` | Covers later kinds | Depends on order |
| Repeat in each decorator | Local | Three copies |

**Trade-off:** manual upkeep.

**Revisit when:** kinds are added often.

## <a id="d25"></a>📜 D25: Guarding the no-definition test

**Chosen:** first assert the agents folders hold files · **Where:** [`tests/engine/orchestrator/routing/test_kind.py:89`](../../../tests/engine/orchestrator/routing/test_kind.py#L89) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Assert files exist | Cannot pass vacuously if the templates move | One more assertion |
| Assert absence only | Shorter | Could pass on an empty list |

**Trade-off:** none of note.

**Revisit when:** agent definitions stop being templates.

## <a id="d26"></a>📜 D26: Parametrising the pack step test

**Chosen:** the 11 values as literal strings · **Where:** [`tests/model/engine/orchestrator/pack/step/test_step.py:208`](../../../tests/model/engine/orchestrator/pack/step/test_step.py#L208) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Literals | The file loads before the code, and each case fails on its missing value | The list is repeated |
| Enum members | Static checking | The file would not load while tests are written first |
| A slice of the enum | No list | No cases before the code |

**Trade-off:** repetition.

**Revisit when:** the tests are consolidated.

## <a id="d27"></a>📜 D27: The export test of the run errors

**Chosen:** `__all__` sorted and containing the four run errors · **Where:** [`tests/engine/orchestrator/run/agent/exception/test_agent_run_errors.py:41-43`](../../../tests/engine/orchestrator/run/agent/exception/test_agent_run_errors.py#L41-L43) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Subset and order | Each family checks its own names | An unexpected export goes unseen (a follow-up) |
| List all six here | Exact | This file knows the other family |
| Add the kind errors to `ALL_ERRORS` | Keeps equality | Breaks the constructor tests, whose signature differs |

**Trade-off:** a weaker check.

**Revisit when:** the follow-up adds one exact test across both families.

## <a id="d28"></a>📜 D28: Placing the routing and definition tests

**Chosen:** a new `routing/test_kind.py` · **Where:** [`tests/engine/orchestrator/routing/test_kind.py:20`](../../../tests/engine/orchestrator/routing/test_kind.py#L20) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ New file | T5.20's routing tests stay unchanged (criterion 7); the Claude adapter's test folder already holds five files | Criterion 9 is tested beside routing, not the adapter |
| Extend the existing routing tests | One place | Edits tests that must pass unchanged |

**Trade-off:** criterion 9 sits under routing.

**Revisit when:** the adapter's test folder is split.

## <a id="d29"></a>📜 D29: Read-only kinds in the READMEs

**Chosen:** name all ten in prose · **Where:** [`src/hscaffold/engine/orchestrator/README.md:234-237`](../../../src/hscaffold/engine/orchestrator/README.md#L234-L237), [`src/hscaffold/conf/README.md:164-167`](../../../src/hscaffold/conf/README.md#L164-L167) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Name all ten | Concrete and complete | Must change with the catalogue |
| Point to the catalogue only | Cannot drift | A reader learns nothing from the page |
| Name D59's four, the rest in general terms | Shorter | Incomplete |

**Trade-off:** upkeep. The first version named only some, which the review's first round turned into the full list of ten. The closing sentence about D59 is still to be fixed (follow-ups in [EXPLAIN.md](EXPLAIN.md)).

**Revisit when:** a kind's tools change.

## <a id="d30"></a>📜 D30: Where the keys of the section are documented

**Chosen:** a subsection of the conf README, plus a catalogue row, linked from the engine README · **Where:** [`src/hscaffold/conf/README.md:152`](../../../src/hscaffold/conf/README.md#L152) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Subsection | Keys documented where the configuration lives | A second place that must match the model's rules |
| Table row only | Less text | No room for the keys |
| Describe them in the model README | Beside the model | A person configuring reads conf |

**Trade-off:** duplication.

**Revisit when:** the section's keys change.

## <a id="d31"></a>📜 D31: The models README

**Chosen:** an `Agent kinds` subsection with its enum, models and exceptions · **Where:** [`src/hscaffold/model/README.md:353`](../../../src/hscaffold/model/README.md#L353) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Own subsection | Matches the folder `run/agent/kind/` | About 30 more lines |
| Rows in the AI tool adapters section | Shorter | The models are not adapters' |
| Only extend the `AgentKind` row | Smallest | The new models go undocumented |

**Trade-off:** length.

**Revisit when:** the README is split.

## <a id="d32"></a>📜 D32: The tier tables of the adapter READMEs

**Chosen:** all 24 kinds in the Codex headless table only; the two tables of 13 agents stay, with a sentence on the other kinds · **Where:** [`src/hscaffold/extension/adapter/ai/codex/README.md:137-139`](../../../src/hscaffold/extension/adapter/ai/codex/README.md#L137-L139), [`src/hscaffold/extension/adapter/ai/claude/README.md:235`](../../../src/hscaffold/extension/adapter/ai/claude/README.md#L235) · **Source:** K13, review fix

| Option | For | Against |
| --- | --- | --- |
| ✅ As chosen | The rendered-agent tables stay true to the code; the headless table, fed by `agent-kinds`, shows every tier | Two places to read |
| All 24 in every table | Complete everywhere | Claims agent definitions that are not rendered |
| Drop the tables and point to `app.yaml` | Cannot drift | Loses the model per tier at a glance |

**Trade-off:** the plan first asked to add the kinds to every tier table; the review's fix restricted the agent tables to the 13 rendered agents.

**Revisit when:** a new kind gets an agent definition.

## 🧐 Assumptions behind the choices

- The proposed items of REQ-T06-21 (kind names, section name, the two read-only kinds, no new agent definition) are taken as written: supports [D1](#d1), [D7](#d7) and [D28](#d28).
- Each class's time limit of today is used, and the largest one for kinds no class runs: supports [D5](#d5).
- The pack model is left as it is: supports [D15](#d15).
- The reviewer's note for round 2 adds no assumption: those accepted in round 1 still stand.
