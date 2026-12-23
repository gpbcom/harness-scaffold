# 🎫 T5.20: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A project that sets none of the new keys behaves as today ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), criterion 8 of [TICKET.md](TICKET.md)).
- Each agent kind runs on any tool of `ai-tools`, and the default is the first one ([REQ-T06-16](../../specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md)).
- A refused configuration value names the file, the field, the value and the values expected ([REQ-T01-02](../../specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md)).
- No routing removes or changes a person's control ([BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)).
- The model files of the configuration were held by T6.02 while this ticket ran ([PLAN.md](PLAN.md)).
- Layering, file shape and exception naming follow [`AGENT.md`](../../../AGENT.md).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the journal keeps the tool | Optional `tool` per task, written only when routed | Always write the key | A restart with no tool drops the earlier one |
| [📜 D2](#d2) | When a run is routed | Only when no adapter is given | Always route | Two code paths in the run |
| [📜 D3](#d3) | Where the routed tools are checked | The configuration file class | A model validator | The model alone does not refuse them |
| [📜 D4](#d4) | What a routing value holds | A tool name only | A tool with its model | No model per route |
| [📜 D5](#d5) | How a pack run is routed | A wrapping performer with a `tools` mapping | A persistent pack journal | The record is in memory only |
| [📜 D6](#d6) | When availability is checked | In `initialize`, after the gate | When each agent starts | One more check per tool |
| [📜 D7](#d7) | When `passed` is set | After the routing check | Right after the gate | Old leftovers stay after a refusal |
| [📜 D8](#d8) | When adapters are loaded | On first use, in one helper | In the constructor | One helper does two jobs |
| [📜 D9](#d9) | How availability is checked | Once per tool, in order | Concurrently | Slower with several tools |
| [📜 D10](#d10) | Which provider a kind draws on | Catalogue provider, else adapter id | None named | Instance providers are not read |
| [📜 D11](#d11) | The adapter given to the gate | Default one only when a tool is listed | Always ask for it | One more condition |
| [📜 D12](#d12) | How each place resolves an adapter | A helper in the run, inline elsewhere | A shared method | A few repeated lines |
| [📜 D13](#d13) | Where the wave resolves the tool | Inside the slot's `try` | Before the slot | A routing error waits for a slot |
| [📜 D14](#d14) | Shape of the check in the file class | A private helper after the `try` | Inline loop | One more method |
| [📜 D15](#d15) | How the model validates `tool` | Own validator with `fullmatch` | `Field(pattern=...)` | More code |
| [📜 D16](#d16) | How a start is logged | A second DEBUG line | Extend the old line | One more line per start |
| [📜 D17](#d17) | Steps with no agent kind | Logged at DEBUG | Silent | One more line per step |
| [📜 D18](#d18) | Routing section of the orchestrator README | Its own section and diagram | Inside the request section | A longer README |
| [📜 D19](#d19) | Diagram of the workflow packs | Extend it | A second diagram | The optional node looks fixed |
| [📜 D20](#d20) | Wording on the load check | Stay with the specification | Name the code path | Less precise |
| [📜 D21](#d21) | Journal models README | Inline links beside the field | Links at the end only | A longer paragraph |
| [📜 D22](#d22) | Configuration README flow | One diagram with a routing node | A second diagram | A busier diagram |
| [📜 D23](#d23) | Configuration README errors | In both tables | Prose only | A longer table |
| [📜 D24](#d24) | Ticket module README parameters | A subsection with a table | A flat list | More sections |
| [📜 D25](#d25) | Ticket module README on the journal | Say it in the running steps | Journal README only | Told in two places |
| [📜 D26](#d26) | Tool names in the tests | Real ids served by stand-ins | Unvalidated fake ids | Names differ from the stand-ins |
| [📜 D27](#d27) | Second routing stand-in | A subclass of the first | Two classes | Coupled stand-ins |
| [📜 D28](#d28) | Availability in the stand-ins | Override `check_available` | Override lower hooks | Base logic not exercised there |
| [📜 D29](#d29) | Provider in the stand-ins | Only the second sets it | Both or neither | Asymmetric stand-ins |
| [📜 D30](#d30) | Loading real adapters in tests | One extra test | Injected adapters only | Depends on shipped entry points |
| [📜 D31](#d31) | Pack test stand-ins | Minimal adapters | Copy the full stand-in | They cannot run an agent |
| [📜 D32](#d32) | Routing builder in pack tests | One per test class | A shared helper | Duplicated lines |
| [📜 D33](#d33) | Typing of the test adapters | Annotate the dictionary | `type: ignore` | One more import |
| [📜 D34](#d34) | Asserting the refusal text | Exact strings | Check ids appear | Rewording needs a test change |
| [📜 D35](#d35) | "Loads as before" | Compare with the model | Assert selected fields | Relies on the model |
| [📜 D36](#d36) | Byte-for-byte journal test | Expected document in the test | Two new runs compared | Tied to the writer's format |
| [📜 D37](#d37) | Journal model tests | Model-test names, `tool` only | Extend the existing class | Some repetition |
| [📜 D38](#d38) | Run test workers | Subclass the stand-in worker | Answer `done` only | Depends on the run tests |
| [📜 D39](#d39) | Routing builder in run tests | A static method on a stand-in | A copy per file | A stand-in carries a builder |
| [📜 D40](#d40) | Kinds in the fix-round test | Its own two tasks | Change the shared helper | Differs from the plan on disk |
| [📜 D41](#d41) | Exception catalogue test | Add a constructor case | Change the signature | A new signature needs a test edit |

## <a id="d1"></a>📜 D1: Where the journal keeps the tool

**Chosen:** an optional `tool` key on each task, written only when there is one, holding the tool of the last start · **Where:** [`src/hscaffold/engine/orchestrator/run/journal/journal.py:557`](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py#L557) · **Source:** plan, K04, K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Optional key, omitted when absent | A run with no routing writes the same bytes as before (D47); old journals load | A restart with no tool removes the earlier tool |
| Always write the key | One shape for every journal | Changes the journal of a project that set nothing |

**Trade-off:** history of earlier starts is not kept. The provider, model and reasoning level of each step are left to T5.25.

**Revisit when:** T5.25 records each step in full.

## <a id="d2"></a>📜 D2: When a run is routed

**Chosen:** `TicketRun` builds a routing only when it is given neither a routing nor an adapter · **Where:** [`src/hscaffold/module/ticket/run/run.py:186`](../../../src/hscaffold/module/ticket/run/run.py#L186) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Route only when no adapter is given | The tests of T5.07, which give an adapter, pass unchanged | The default path now always builds a routing, even with no `orchestrator.routing` |
| Always route | One path | An injected adapter would be replaced by the configured tools |

**Trade-off:** with no routing set, the journal records the first tool of each task, which the reviewer accepted as added data.

**Revisit when:** the double check of the first tool (see [EXPLAIN.md](EXPLAIN.md)) is removed.

## <a id="d3"></a>📜 D3: Where the routed tools are checked against `ai-tools`

**Chosen:** in the configuration file class, after model validation · **Where:** [`src/hscaffold/core/config/file.py:286`](../../../src/hscaffold/core/config/file.py#L286) · **Source:** plan, K08

| Option | For | Against |
| --- | --- | --- |
| ✅ `HarnessConfigFile` | Names the file as REQ-T01-02 asks; leaves the model files held by T6.02 untouched | `HarnessConfig.model_validate` alone accepts an unknown tool, and a write through `write_keys` keeps its per-section check |
| A `model_validator` on the harness model | Every validation of the model would refuse it | Needs a change to files held by T6.02 |

**Trade-off:** the refusal holds for `load` and `validate` only.

**Revisit when:** T6.02 has merged, if another caller validates the model directly.

## <a id="d4"></a>📜 D4: What a routing value holds

**Chosen:** a tool name only · **Where:** [`src/hscaffold/model/core/config/orchestrator/config.py:222`](../../../src/hscaffold/model/core/config/orchestrator/config.py#L222) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ A tool name | What the model already accepts, and what REQ-T06-16 maps a kind to | No model can be named per route |
| A tool with its model in parentheses | The [configuration page](../../technical/configuration.md) says a value may carry one | Needs a new shape the requirement does not ask for |

**Trade-off:** the most conservative reading is taken (TKT-8). The tier still picks the model.

**Revisit when:** the owner confirms the parentheses form.

## <a id="d5"></a>📜 D5: How a workflow pack run is routed

**Chosen:** `RoutedStepPerformer` wraps the pack's performer and keeps a `tools` mapping by step name · **Where:** [`src/hscaffold/engine/orchestrator/routing/performer/performer.py:45`](../../../src/hscaffold/engine/orchestrator/routing/performer/performer.py#L45) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ A wrapping performer | Changes neither the step nor the pack, so no control changes (BR-F5-12) | The record is lost when the run ends; a step run twice keeps the latest tool |
| A persistent journal for pack runs | The record would survive | The pack run has no persistent journal yet |

**Trade-off:** criterion 5 is shown on the performer's mapping for packs, and on the journal for ticket runs.

**Revisit when:** a pack run gets its own journal.

## <a id="d6"></a>📜 D6: When the routed tools are checked for availability

**Chosen:** in `TicketRun.initialize`, after the gate and before the journal or any worktree · **Where:** [`src/hscaffold/module/ticket/run/run.py:196`](../../../src/hscaffold/module/ticket/run/run.py#L196) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ At the start of the run | A missing tool stops the run before anything is written | The first tool is also checked by the gate |
| When each agent starts | No check of a tool that never runs | A run could fail after some waves |

**Trade-off:** one extra `--version` process when nothing is routed.

**Revisit when:** the double check is removed.

## <a id="d7"></a>📜 D7: When `passed` is set

**Chosen:** only after the routing check · **Where:** [`src/hscaffold/module/ticket/run/run.py:199`](../../../src/hscaffold/module/ticket/run/run.py#L199) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ After the check | A refused run touches no worktree | Leftovers of a killed run stay until a run gets past the check |
| Right after the gate | `close()` removes the ticket's worktrees | A refused tool would change worktrees |

**Trade-off:** clean-up is delayed, not lost.

**Revisit when:** leftovers after a refusal become a problem.

## <a id="d8"></a>📜 D8: When the adapters are loaded

**Chosen:** on first use, in the private `_adapter` helper, which also refuses a missing adapter · **Where:** [`src/hscaffold/engine/orchestrator/routing/routing.py:58`](../../../src/hscaffold/engine/orchestrator/routing/routing.py#L58) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ One lazy helper | Every path to an adapter has the same load and error | One method does two jobs |
| Load in the constructor | Simpler helper | Ruled out by the brief |
| A separate loading method | One job each | Two places for the same rule |

**Trade-off:** a small mixed responsibility for one error path.

**Revisit when:** loading needs its own options.

## <a id="d9"></a>📜 D9: How availability is checked

**Chosen:** group the kinds into an ordered mapping of tool to first kind, then check in turn · **Where:** [`src/hscaffold/engine/orchestrator/routing/routing.py:192`](../../../src/hscaffold/engine/orchestrator/routing/routing.py#L192) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Sequential, once per tool | The error and the kind it names are deterministic; every kind is resolved before a process starts | Slower with several tools |
| A set of checked tools in one loop | Same order | Mixes resolving and checking |
| `asyncio.gather` | Faster | Which failure is reported is less clear |

**Trade-off:** start-up time for a predictable message. No timing was measured.

**Revisit when:** a project routes to many tools and the start is slow.

## <a id="d10"></a>📜 D10: Which provider a kind draws on

**Chosen:** the adapter's `CATALOG_PROVIDER` when set, else its id · **Where:** [`src/hscaffold/engine/orchestrator/routing/routing.py:175`](../../../src/hscaffold/engine/orchestrator/routing/routing.py#L175) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Catalogue provider, else id | Every kind has a budget name (REQ-T06-09) | A provider kept on an adapter instance is not read |
| Leave a provider unnamed | No invented name | No budget to meter |

**Trade-off:** the credit check is not wired into the ticket run (T5.14), so budgets are shown at unit level only.

**Revisit when:** T5.26 lands its open adapter.

## <a id="d11"></a>📜 D11: The adapter given to the gate

**Chosen:** the default adapter only when the routing lists a tool · **Where:** [`src/hscaffold/module/ticket/run/run.py:189`](../../../src/hscaffold/module/ticket/run/run.py#L189) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Only with a listed tool | A run with no tool still raises `SETicketToolMissing` | One more condition |
| Always call `default_adapter` | Shorter | The error would change to the routing's |

**Trade-off:** a condition to keep today's error.

**Revisit when:** the gate takes the routing itself.

## <a id="d12"></a>📜 D12: How each place resolves a routed adapter

**Chosen:** a private `_routed` helper in the run, inline code in the wave and the fix round · **Where:** [`src/hscaffold/module/ticket/run/run.py:151`](../../../src/hscaffold/module/ticket/run/run.py#L151) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Local code | No file outside the task changes | A few lines repeat in three places |
| A shared method on `AgentRouting` or a base class | Written once, as [`AGENT.md`](../../../AGENT.md) prefers for similar logic | Those files were outside the task |

**Trade-off:** small duplication for a narrow task.

**Revisit when:** another caller needs the same fallback.

## <a id="d13"></a>📜 D13: Where the wave resolves the tool

**Chosen:** inside the `try` block that counts running agents · **Where:** [`src/hscaffold/module/ticket/run/wave/wave.py:268`](../../../src/hscaffold/module/ticket/run/wave/wave.py#L268) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Inside the `try` | A routing error releases the slot | It is raised only once a slot is free |
| Before the slot | Fails sooner | Sits outside the block that releases |

**Trade-off:** later failure; the start-up check already catches these cases.

**Revisit when:** a task can change its kind during a run.

## <a id="d14"></a>📜 D14: Shape of the check in the file class

**Chosen:** a private `_check_routing`, called after the `try` block of `validate` · **Where:** [`src/hscaffold/core/config/file.py:413`](../../../src/hscaffold/core/config/file.py#L413) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Private helper after the `try` | The `try` covers only model validation | One more method |
| Inline loop | Fewer methods | `validate` mixes two concerns |
| Call inside the `try` | One exit path | Widens what the `try` covers |

**Trade-off:** one method for a clear `validate`.

**Revisit when:** more cross-section checks arrive.

## <a id="d15"></a>📜 D15: How the journal model validates `tool`

**Chosen:** a validator that strips and uses `fullmatch` on `TOOL_PATTERN`; a non-string becomes an empty string and is refused · **Where:** [`src/hscaffold/model/engine/orchestrator/run/journal/task/task.py:201`](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/task.py#L201) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Own validator | One `raise` gives the model's own exception, as [`AGENT.md`](../../../AGENT.md) asks of every field | More code |
| `Field(pattern=...)` | Shorter | Raises a generic Pydantic error |
| A separate `isinstance` branch | Explicit | A second `raise` for the same refusal |

**Trade-off:** a few lines for the right exception.

**Revisit when:** tool names leave kebab-case.

## <a id="d16"></a>📜 D16: How a task start is logged

**Chosen:** a second DEBUG line with the task id and the tool · **Where:** [`src/hscaffold/engine/orchestrator/run/journal/journal.py:579`](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py#L579) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ A second line | The existing line is unchanged | One more line per start |
| Extend the existing line | One line | Changes a message that existed |

**Trade-off:** slightly more log output.

**Revisit when:** the journal's messages are reworked.

## <a id="d17"></a>📜 D17: Steps with no agent kind

**Chosen:** log them at DEBUG before handing them on · **Where:** [`src/hscaffold/engine/orchestrator/routing/performer/performer.py:63`](../../../src/hscaffold/engine/orchestrator/routing/performer/performer.py#L63) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ A DEBUG line | Says why a step has no tool | One more line per step |
| Log nothing | Quieter | The skipped routing is invisible |

**Trade-off:** more DEBUG output.

**Revisit when:** packs have very many steps.

## <a id="d18"></a>📜 D18: Where the orchestrator README describes routing

**Chosen:** a section of its own, with a diagram, before the workflow packs · **Where:** [`src/hscaffold/engine/orchestrator/README.md:232`](../../../src/hscaffold/engine/orchestrator/README.md#L232) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Own section | Its own diagram and steps | A longer README |
| Inside the request section, or only in the Overview table | Shorter | No room for the mechanism TKT-29 asks to explain |

**Trade-off:** length for clarity.

**Revisit when:** the routing gets its own README.

## <a id="d19"></a>📜 D19: The workflow pack diagram

**Chosen:** add a `RoutedStepPerformer` node to the existing diagram · **Where:** [`src/hscaffold/engine/orchestrator/README.md:295`](../../../src/hscaffold/engine/orchestrator/README.md#L295) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Extend the diagram | The pack path is shown end to end | An optional wrapper looks like a fixed step |
| A second diagram | Shows it as optional | Repeats nodes |

**Trade-off:** one view over precision.

**Revisit when:** more wrappers appear.

## <a id="d20"></a>📜 D20: What the orchestrator README says about the load check

**Chosen:** shape at load, and an unknown tool refused with the names that are listed, citing REQ-T06-16 · **Where:** [`src/hscaffold/engine/orchestrator/README.md:232`](../../../src/hscaffold/engine/orchestrator/README.md#L232) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Stay with the specification | Asserts nothing the writer had not confirmed (TKT-8) | Does not name the code that refuses |
| Name the code path | More useful to a reader | Was not confirmed when written |

**Trade-off:** less detail; [`src/hscaffold/core/config/README.md`](../../../src/hscaffold/core/config/README.md) describes the check.

**Revisit when:** the README is next edited.

## <a id="d21"></a>📜 D21: How the journal models README presents the tool

**Chosen:** link REQ-T06-16 and D47 beside the field, and point to REQ-T06-18 in its own paragraph · **Where:** [`src/hscaffold/model/engine/orchestrator/run/journal/README.md:120`](../../../src/hscaffold/model/engine/orchestrator/run/journal/README.md#L120) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Inline links | The rule sits beside the field | A longer paragraph |
| Links only in Related documentation | Shorter | The reader must search |
| Describe routing in full | Self-contained | Repeats the orchestrator README |

**Trade-off:** a longer paragraph.

**Revisit when:** T5.25 adds the other fields.

## <a id="d22"></a>📜 D22: How the configuration README shows the routing check

**Chosen:** a second step after model validation, with a decision node in the existing diagram · **Where:** [`src/hscaffold/core/config/README.md:108`](../../../src/hscaffold/core/config/README.md#L108) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ One diagram | A single view of the validate flow | A busier diagram |
| A separate diagram | Simpler each | Duplicates nodes |
| Prose only | No diagram change | The diagram would be incomplete |

**Trade-off:** one more node.

**Revisit when:** more checks follow the models.

## <a id="d23"></a>📜 D23: Where the configuration README lists the new error

**Chosen:** in the errors table and the `validate` row of the public methods table · **Where:** [`src/hscaffold/core/config/README.md:198`](../../../src/hscaffold/core/config/README.md#L198) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Both tables | The table stays the full list of refusals | A longer table |
| Prose only | Shorter | The table would be incomplete |

**Trade-off:** a longer table.

**Revisit when:** the tables are generated.

## <a id="d24"></a>📜 D24: How the ticket module README lists the new parameters

**Chosen:** a "Routing the agent kinds" subsection with a table per class · **Where:** [`src/hscaffold/module/ticket/README.md:1067`](../../../src/hscaffold/module/ticket/README.md#L1067) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Subsection with a table | The four parameters are easy to find | One more section |
| A flat list in Usage | Shorter | Harder to scan |

**Trade-off:** length.

**Revisit when:** the parameters are shared by a base class.

## <a id="d25"></a>📜 D25: Whether the ticket module README says the journal records the tool

**Chosen:** say so in step 4 of running a ticket · **Where:** [`src/hscaffold/module/ticket/README.md:496`](../../../src/hscaffold/module/ticket/README.md#L496) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Say it in the running steps | States the behaviour where the run is described | Told in two READMEs |
| Only the journal models README | One place | The run's behaviour would be missing here |

**Trade-off:** one sentence in two places.

**Revisit when:** the journal field changes.

## <a id="d26"></a>📜 D26: Tool names in the tests

**Chosen:** real tool ids, mapped to stand-in adapters; the pack and performer tests take them by position from the enum · **Where:** [`tests/engine/orchestrator/routing/conftest.py:17`](../../../tests/engine/orchestrator/routing/conftest.py#L17), [`tests/engine/orchestrator/routing/pack/test_default.py:20`](../../../tests/engine/orchestrator/routing/pack/test_default.py#L20), [`tests/module/ticket/run/run/test_routing.py:41`](../../../tests/module/ticket/run/run/test_routing.py#L41) · **Source:** K01, K02, K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Real ids, stand-in adapters | The configuration is validated | The name differs from the stand-in's id and from the brief's wording |
| `model_construct` with `first-tool` and `second-tool` | Neutral names | Bypasses validation |
| Report the task as blocked | No compromise | The tests could be written |

**Trade-off:** readability for a valid configuration. The pack tests depend on the enum's order, which they do not care about.

**Revisit when:** `ai-tools` accepts free ids.

## <a id="d27"></a>📜 D27: The second routing stand-in

**Chosen:** a subclass of the first that overrides only its id, provider and tier models · **Where:** [`tests/engine/orchestrator/routing/tool/second.py:11`](../../../tests/engine/orchestrator/routing/tool/second.py#L11) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Subclass | No duplicated code | The two are coupled |
| Two independent classes | Independent | Repeats the adapter |

**Trade-off:** coupling in test code.

**Revisit when:** the stand-in pairs are merged.

## <a id="d28"></a>📜 D28: Availability in the stand-ins

**Chosen:** override `check_available` to return the constructor's flags and count the calls · **Where:** [`tests/engine/orchestrator/routing/tool/first.py:43`](../../../tests/engine/orchestrator/routing/tool/first.py#L43) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Override the check | The once-per-tool rule is directly observable | The base availability logic is not run here |
| Override `_resolve_executable` and `_version` | Runs the base check | Calls are harder to observe |

**Trade-off:** narrower coverage here; the run tests use the real check.

**Revisit when:** the base check gains routing-relevant logic.

## <a id="d29"></a>📜 D29: Catalogue provider in the stand-ins

**Chosen:** only the second sets `CATALOG_PROVIDER` · **Where:** [`tests/engine/orchestrator/routing/tool/second.py:16`](../../../tests/engine/orchestrator/routing/tool/second.py#L16) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ One sets it | Both branches of `provider_for` are covered by one pair | Asymmetric |
| Both or neither | Symmetric | One branch untested |

**Trade-off:** none of substance.

**Revisit when:** `provider_for` reads instance providers.

## <a id="d30"></a>📜 D30: Testing the loading of real adapters

**Chosen:** one extra test that loads through the real lookup when none is given · **Where:** [`tests/engine/orchestrator/routing/test_routing.py`](../../../tests/engine/orchestrator/routing/test_routing.py) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Extra test | Covers the lazy loading | Depends on the shipped `codex` and `gemini` entry points |
| Injected adapters only | No such dependency | Lazy loading untested |

**Trade-off:** a test tied to shipped adapters.

**Revisit when:** an entry point is renamed.

## <a id="d31"></a>📜 D31: Stand-ins of the pack tests

**Chosen:** minimal adapters with only the two abstract methods · **Where:** [`tests/engine/orchestrator/routing/pack/stand_in_first.py:14`](../../../tests/engine/orchestrator/routing/pack/stand_in_first.py#L14), [`tests/engine/orchestrator/routing/pack/stand_in_second.py:14`](../../../tests/engine/orchestrator/routing/pack/stand_in_second.py#L14) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Minimal | Short and within the five-file limit | Cannot run an agent, which these tests never do |
| Copy the full stand-in with its output reader | Could run | Needs more files |

**Trade-off:** limited stand-ins.

**Revisit when:** the pack tests run agents.

## <a id="d32"></a>📜 D32: Routing builder in the pack tests

**Chosen:** a small private method in each of the two test classes · **Where:** [`tests/engine/orchestrator/routing/pack/test_default.py:23`](../../../tests/engine/orchestrator/routing/pack/test_default.py#L23), [`tests/engine/orchestrator/routing/performer/test_performer.py:31`](../../../tests/engine/orchestrator/routing/performer/test_performer.py#L31) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ One per class | Stays within the task's files | A few duplicated lines |
| A shared helper or fixture file | Written once | Outside the task's files |

**Trade-off:** duplication in tests.

**Revisit when:** the stand-ins are merged.

## <a id="d33"></a>📜 D33: Typing the adapters in the performer test

**Chosen:** annotate the dictionary with the base adapter type · **Where:** [`tests/engine/orchestrator/routing/performer/test_performer.py:42`](../../../tests/engine/orchestrator/routing/performer/test_performer.py#L42) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Annotate | States the type `AgentRouting` takes | One more import |
| Build both, then remove the second | No annotation | Roundabout |
| `type: ignore` | Short | Hides the error |

**Trade-off:** one import.

**Revisit when:** not expected.

## <a id="d34"></a>📜 D34: Asserting the refusal text

**Chosen:** assert the action and the `validate` cause exactly · **Where:** [`tests/core/config/test_routing_tool.py:73`](../../../tests/core/config/test_routing_tool.py#L73) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Exact strings | Check the order of the tools and the `none` case | Any rewording needs a test change |
| Check each id appears | Looser | Misses order and `none` |

**Trade-off:** brittleness for precision.

**Revisit when:** messages move to a catalogue.

## <a id="d35"></a>📜 D35: Testing that a file with no routing loads as before

**Chosen:** compare with `HarnessConfig.model_validate` of the same YAML · **Where:** [`tests/core/config/test_routing_tool.py:96`](../../../tests/core/config/test_routing_tool.py#L96) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Compare with the model | Covers every field | Relies on the model as reference |
| Assert selected fields | Independent | Partial |

**Trade-off:** the model is trusted as the baseline.

**Revisit when:** loading gains steps that change the model.

## <a id="d36"></a>📜 D36: The byte-for-byte journal test

**Chosen:** an expected document written in the test, with the planner's digests · **Where:** [`tests/engine/orchestrator/run/journal/test_tool.py:41`](../../../tests/engine/orchestrator/run/journal/test_tool.py#L41) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Expected document | Catches a change the new code compared with itself would miss | Depends on the writer's JSON format |
| Compare two runs of the new recorder | No format knowledge | Cannot catch a changed format |
| A committed golden file | Easy to read | Fixed digests to keep |

**Trade-off:** tied to the format, which is the point of the test.

**Revisit when:** the journal format changes on purpose.

## <a id="d37"></a>📜 D37: Tests of the journal model's `tool`

**Chosen:** the names of the six model tests, limited to `tool`, in a new file · **Where:** [`tests/model/engine/orchestrator/run/journal/task/test_tool.py:18`](../../../tests/model/engine/orchestrator/run/journal/task/test_tool.py#L18) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ New class | Stays within the task's files and follows [`AGENT.md`](../../../AGENT.md)'s model tests | Unknown-key and round-trip cases partly repeat |
| Extend the existing task test | No repetition | Outside the task's files |
| Only the four briefed behaviours | Shorter | Not the model-test shape |

**Trade-off:** some repetition.

**Revisit when:** the task model tests are regrouped.

## <a id="d38"></a>📜 D38: Workers of the run tests

**Chosen:** subclass the existing stand-in worker adapter · **Where:** [`tests/module/ticket/run/tool/first.py:20`](../../../tests/module/ticket/run/tool/first.py#L20) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Subclass the stand-in worker | Real files are written, so integration, loading check and review behave as in the other tests | Depends on the run tests' stand-in |
| Stand-ins that only answer `done` | Independent | The run would not be exercised |

**Trade-off:** a shared test dependency.

**Revisit when:** the stand-in pairs are merged.

## <a id="d39"></a>📜 D39: Routing builder in the run tests

**Chosen:** one static method on the first stand-in, shared by four test files · **Where:** [`tests/module/ticket/run/tool/first.py:46`](../../../tests/module/ticket/run/tool/first.py#L46) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Static method | No duplication | A stand-in also carries a builder |
| A copy per test file | Each file is self-contained | Repeated code |
| Change the existing helpers file | Natural home | The brief forbids it |

**Trade-off:** mixed roles in a test class.

**Revisit when:** the stand-in pairs are merged.

## <a id="d40"></a>📜 D40: Agent kinds in the fix-round test

**Chosen:** pass its own two tasks with different kinds to the integration and the fix round · **Where:** [`tests/module/ticket/review/fix/test_routing.py:29`](../../../tests/module/ticket/review/fix/test_routing.py#L29) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Own tasks | No existing helper changes | The kinds differ from the plan on disk, which the fix round does not read |
| Change the done-check helper | Matches the disk | Changes a shared helper |

**Trade-off:** a test input that differs from the plan file.

**Revisit when:** the fix round reads the plan itself.

## <a id="d41"></a>📜 D41: The exception catalogue test

**Chosen:** a case that builds exceptions taking `kind` and `tool` · **Where:** [`tests/core/exception/test_catalog.py:49`](../../../tests/core/exception/test_catalog.py#L49) · **Source:** fix of the catalogue test

| Option | For | Against |
| --- | --- | --- |
| ✅ Add a case | Every exception class is still built and checked | Each new signature needs a test edit |
| Change the error's signature | No test edit | Outside the task and against the planned interface |
| Report as blocked | Respects the guard-test rule | The brief assigned this file to be fixed |

**Trade-off:** test upkeep.

**Revisit when:** the catalogue test builds errors generically.

## 🧐 Assumptions behind the choices

- A restart with no tool removes the earlier tool: supports [D1](#d1).
- With no routing set, the journal records the first tool, and the gate still checks it: supports [D2](#d2) and [D11](#d11).
- An unusable configuration is now reported before the plan approval: supports [D2](#d2).
- Tools are compared exactly with the ids of `ai-tools`, and only the first unknown one is refused: supports [D3](#d3).
- The model checks only the shape of a tool name: supports [D15](#d15).
- A step performed twice keeps the tool of its latest run: supports [D5](#d5).
- A tool counts as usable only when installed and headless: supports [D9](#d9).
- A missing adapter raises before anything is recorded, and lookup errors are not wrapped: supports [D8](#d8).
- `passed` is set only after the routing check: supports [D7](#d7).
- Real tool ids are served by stand-ins, because the configuration stays validated: supports [D26](#d26).
- The new constructor case in the catalogue test is normal upkeep: supports [D41](#d41).
