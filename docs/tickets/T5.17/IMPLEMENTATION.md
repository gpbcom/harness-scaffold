# 🎫 T5.17: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A pack or agent pack naming a model, provider or tool is refused with the pack, the line and the word; the shipped packs pass (acceptance criteria 1 to 3 of [TICKET.md](TICKET.md), [BR-F5-13](../../specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md), [REQ-T05-09](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md)).
- A lack is reported, and a lacking headless mode stops the run (criterion 5, [REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
- A project that sets none of the new keys behaves as today, and existing tests pass unchanged ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), NFR-MAINT-10 of [maintainability](../../specs/05-non-functional/maintainability.md#measure)).
- One class per file, enums, exceptions and layers as [`AGENT.md`](../../../AGENT.md) states; models are Pydantic under `model/` (D37).
- A test or scanner is never weakened to pass (TKT-19).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Which words a pack may not hold, and how they match | The existing vendor words plus provider ids, catalogue model names and tier models, matched as `ensure_neutral` matches | A new word list of its own for this check | A duplicated pattern of two lines, in exchange for line numbers and catalogue names without changing the installed-pack check |
| [📜 D2](#d2) | What the "agent pack" is | The agents' files each adapter renders through `files()` | Create the neutral agent pack of D43 in this ticket | The check covers renderings, not a neutral source. The owner is still to confirm this reading (open point) |
| [📜 D3](#d3) | Where the capability check is wired | An optional `adapter` argument of `WorkflowPackRun` and its factory | Make the adapter required | The behaviour waits for the workflow commands and routing (T5.19, T5.20) to pass an adapter |
| [📜 D4](#d4) | Which family the new errors belong to | A new family `SEWorkflowPackCheckError` under `SEWorkflowPackError`, in its own folder | Add the errors to the existing workflow pack error file | A slightly deeper layout for unchanged existing tests |
| [📜 D5](#d5) | When and in what order the capability check runs | In `initialize()`, after the performer check, only with an adapter | Check the capabilities first | A later failure in exchange for unchanged order |
| [📜 D6](#d6) | What the run keeps of the check | The lacks in `self.lacks`, and their count at `INFO` | Call `lacks()` and test for headless in the run | One more attribute |
| [📜 D7](#d7) | How a lack is decided | From `adapter.CAPABILITIES`, not from the presence of a row in `lacks()` | Treat every capability listed by `lacks()` as missing | The two sources could disagree silently |
| [📜 D8](#d8) | Indexing the adapter's own lacks | Index `lacks()` by capability once, then walk `needs()` | Filter `lacks()` by the needed capabilities, then append the missing ones | A small unneeded call |
| [📜 D9](#d9) | Listing each needed capability once | `dict.fromkeys` | A loop that appends when not yet listed | A language guarantee stands in for explicit code |
| [📜 D10](#d10) | Where the line of a shipped pack is counted | In the YAML dump of its `app.yaml` entry; in the file for a folder pack | Map the finding back to the line in `app.yaml` | An approximate location that no shipped pack triggers, since they pass |
| [📜 D11](#d11) | Matching by line | Split on newlines and search each line | Search the whole text and count newlines before each match | No multi-line matching |
| [📜 D12](#d12) | The placeholder model name `default` | Left out of the words as `PLACEHOLDER_MODEL` | Keep every catalogue name | One hard-coded word |
| [📜 D13](#d13) | What the refusal logs | The pack and the line, not the word | Log the word too | A less detailed log |
| [📜 D14](#d14) | The action text of the refusal | "Name a tier, a reasoning level or a neutral tool name instead." | Change or exempt the guard test | A word of the specification |
| [📜 D15](#d15) | The docstring form of the `catalogs` attribute | `catalogs(Type):` with no space | `catalogs (Type):` | A departure from the usual docstring form |
| [📜 D16](#d16) | How tests narrow the class that the registry returns | An `assert issubclass` in the fixture, a typed local in the rendering test | `typing.cast` | Run-time trust in the registry's contract |
| [📜 D17](#d17) | How the run contract test is parametrised | By pack, looping over every adapter inside one test | Parametrise by pack and adapter against a result derived from the pack | Less isolated failures |
| [📜 D18](#d18) | How the stand-in adapter fixture works | A factory that writes one launcher per adapter and sets the tool variable when it builds the adapter | A fixture parametrised by adapter | Sequential runs |
| [📜 D19](#d19) | The name of the adapter fixture | `adapter_name`, not `adapter_class` | Reuse `adapter_class` of the parent conftest | A second listing |
| [📜 D20](#d20) | Which stand-in answers the tools | A new `PackStandInTool` for five adapters, exit code 2 for an unknown one | Reuse the headless suite's stand-in | Duplicated formats |
| [📜 D21](#d21) | The pack of the lack contract test | One planner step with the three capabilities, then a gate, the code review and the finish | One agent step per capability | Less realism |
| [📜 D22](#d22) | How the refused word is put in the contract pack | In a step name (`ask-<word>`), with a control test on the unchanged pack | A trailing YAML comment on the step line | Comment coverage is left to the unit test ([`tests/engine/orchestrator/pack/check/test_check.py:32-42`](../../../tests/engine/orchestrator/pack/check/test_check.py#L32-L42)) |
| [📜 D23](#d23) | What the rendering tests assert | Two parametrised tests per adapter, each collecting every violation | One test with both assertions | Rendering time |
| [📜 D24](#d24) | How the agent files are picked and read | The `FileKind.AGENT` paths of `files()`, content from `ScopeRender` at each scope, on a validated config | Filter the output of `ScopeRender` on `ManagedFileKind.AGENT` | No command-line coverage |
| [📜 D25](#d25) | The form of the test with no default model fields | `test_none_becomes_the_default` parametrised over the three fields, each with its own exception | One test method per field | A shared constant |
| [📜 D26](#d26) | What the error family test asserts | Both `SEWorkflowPackError` and `SEError` | Assert only `SEWorkflowPackError` | One extra line |
| [📜 D27](#d27) | What the expected words of the unit test are | Computed from `app.yaml` and the catalogues, plus a literal test with its own catalogue | A literal list of every shipped word | Some duplication of logic |
| [📜 D28](#d28) | How the folder pack of the unit test holds the word | Handwritten text with the word in a comment on a step line | Put the word in a field and dump with `yaml.safe_dump` | No value case for folder packs (the contract test covers a step name) |
| [📜 D29](#d29) | How an unlisted lack is produced in a unit test | Narrow `CAPABILITIES` on a real `ClaudeCodeAdapter` with monkeypatch | An adapter subclass in the test file | A patched instance |
| [📜 D30](#d30) | What the steps of the capability test packs are | Planner `run-agent` steps followed by gate, code review and finish | Worker steps with an approval stop and gates | Narrow coverage of step kinds |
| [📜 D31](#d31) | How the run tests build an agent pack | A `_agent_run` helper that puts one `run-agent` step before the three steps of `PACK` | Change `PACK` or `_performers` | A longer test run |
| [📜 D32](#d32) | What the no-adapter run test needs | A pack needing `headless` and `structured-output` | The existing `PACK`, which needs nothing | A little more setup |
| [📜 D33](#d33) | How the order of the two refusals is proven | The AGENTS.md adapter with a pack needing `headless`, so both refusals apply | An adapter that lacks nothing | None of note |
| [📜 D34](#d34) | How the contract README shows the pack suite | Its own "The pack suite" subsection with a flowchart and a step per test file | One sentence in the status note | Length |
| [📜 D35](#d35) | How the contract README tree shows the folder | Its own `ai/pack/` block with `fake/` | List only the test files flat under `ai/` | Length |
| [📜 D36](#d36) | How the tests README mentions the suite | Extend the intro, the `contract/` row and the tree comment | A separate table row for `ai/pack/` | A long row |
| [📜 D37](#d37) | How the orchestrator diagram draws the neutrality check | A dotted side branch from `WorkflowPackFile`, labelled for T5.19 | Keep it in the chain before the factory | A diagram that needs its label |

## <a id="d1"></a>📜 D1: Which words a pack may not hold, and how they match

**Chosen:** The existing vendor words plus provider ids, catalogue model names and tier models, matched as `ensure_neutral` matches · **Where:** [`src/hscaffold/engine/orchestrator/pack/check/check.py:82-96`](../../../src/hscaffold/engine/orchestrator/pack/check/check.py#L82-L96) · **Source:** PLAN.md, K10

| Option | For | Against |
| --- | --- | --- |
| ✅ The existing vendor words plus provider ids, catalogue model names and tier models, matched as `ensure_neutral` matches | REQ-T05-09 refuses the names the catalogues hold; no second list or second matching rule is invented | The pattern is written a second time beside [`src/hscaffold/extension/registry/source/manifest/manifest.py:168-169`](../../../src/hscaffold/extension/registry/source/manifest/manifest.py#L168-L169) |
| A new word list of its own for this check | Could be tuned to packs only | Two lists to keep in step; new catalogue models would be missed |
| Call `ensure_neutral` itself | One implementation of the matching | It reads files of a folder, gives no line number and does not know the catalogues |

**Trade-off:** A duplicated pattern of two lines, in exchange for line numbers and catalogue names without changing the installed-pack check.

**Revisit when:** a third scanner needs the same pattern: move it to one shared class.

## <a id="d2"></a>📜 D2: What the "agent pack" is

**Chosen:** The agents' files each adapter renders through `files()` · **Where:** [`tests/contract/ai/pack/test_rendering.py:36-56`](../../../tests/contract/ai/pack/test_rendering.py#L36-L56) · **Source:** PLAN.md, K07

| Option | For | Against |
| --- | --- | --- |
| ✅ The agents' files each adapter renders through `files()` | Covers what the engine really renders today, for every adapter | No tool-neutral agent pack exists, so only rendered files are checked |
| Create the neutral agent pack of D43 in this ticket | Would match the wording of REQ-T05-09 exactly | No roadmap row names building it and the row's paths are only the check and the suite (TKT-8) |

**Trade-off:** The check covers renderings, not a neutral source. The owner is still to confirm this reading (open point).

**Revisit when:** a ticket builds the neutral agent pack.

## <a id="d3"></a>📜 D3: Where the capability check is wired

**Chosen:** An optional `adapter` argument of `WorkflowPackRun` and its factory · **Where:** [`src/hscaffold/engine/orchestrator/pack/run/run.py:30-36`](../../../src/hscaffold/engine/orchestrator/pack/run/run.py#L30-L36) · **Source:** PLAN.md, K12

| Option | For | Against |
| --- | --- | --- |
| ✅ An optional `adapter` argument of `WorkflowPackRun` and its factory | Without an adapter a run behaves as before (D47, NFR-MAINT-10) and existing tests pass unchanged | No production caller passes an adapter yet, so the ticket flow does not report lacks today |
| Make the adapter required | Every run would be checked | Changes every caller and existing test, against D47 |
| Call the check from each caller of the run | No change to the run | Every future caller would have to remember it |

**Trade-off:** The behaviour waits for the workflow commands and routing (T5.19, T5.20) to pass an adapter.

**Revisit when:** those tickets wire the run: then consider making the adapter required.

## <a id="d4"></a>📜 D4: Which family the new errors belong to

**Chosen:** A new family `SEWorkflowPackCheckError` under `SEWorkflowPackError`, in its own folder · **Where:** [`src/hscaffold/engine/orchestrator/pack/check/exception/workflow_pack_check_errors.py:7-16`](../../../src/hscaffold/engine/orchestrator/pack/check/exception/workflow_pack_check_errors.py#L7-L16) · **Source:** PLAN.md, K09

| Option | For | Against |
| --- | --- | --- |
| ✅ A new family `SEWorkflowPackCheckError` under `SEWorkflowPackError`, in its own folder | Callers that catch `SEWorkflowPackError` still catch them; the existing test that counts seven errors passes unchanged (D47) | One more folder and file |
| Add the errors to the existing workflow pack error file | One file for the pack errors | Changes the existing count test |

**Trade-off:** A slightly deeper layout for unchanged existing tests.

**Revisit when:** the two families are reorganised.

## <a id="d5"></a>📜 D5: When and in what order the capability check runs

**Chosen:** In `initialize()`, after the performer check, only with an adapter · **Where:** [`src/hscaffold/engine/orchestrator/pack/run/run.py:73-75`](../../../src/hscaffold/engine/orchestrator/pack/run/run.py#L73-L75) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ In `initialize()`, after the performer check, only with an adapter | A missing performer is still reported first; no step runs without headless | A missing headless mode is seen only when the run is initialised, not when it is built |
| Check the capabilities first | Fails on the tool before the wiring | Changes which error an existing run reports first |
| Check in the constructor or the factory | Fails at build time | Work that can raise would sit outside the lifecycle of a runnable |

**Trade-off:** A later failure in exchange for unchanged order.

**Revisit when:** a caller needs to know before initialising.

## <a id="d6"></a>📜 D6: What the run keeps of the check

**Chosen:** The lacks in `self.lacks`, and their count at `INFO` · **Where:** [`src/hscaffold/engine/orchestrator/pack/run/run.py:74`](../../../src/hscaffold/engine/orchestrator/pack/run/run.py#L74) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ The lacks in `self.lacks`, and their count at `INFO` | Callers read the lacks after `initialize()`; the headless rule stays in one class | The check already logs each lack, so the run adds only a summary line |
| Call `lacks()` and test for headless in the run | No second method on the check | The rule would live in the run |
| Keep no attribute, rely on the warnings | Less state | A caller could not report the lacks |

**Trade-off:** One more attribute.

**Revisit when:** a reporting command needs more than the list.

## <a id="d7"></a>📜 D7: How a lack is decided

**Chosen:** From `adapter.CAPABILITIES`, not from the presence of a row in `lacks()` · **Where:** [`src/hscaffold/engine/orchestrator/pack/check/capability/capability.py:68`](../../../src/hscaffold/engine/orchestrator/pack/check/capability/capability.py#L68) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ From `adapter.CAPABILITIES`, not from the presence of a row in `lacks()` | Follows the approved interface | A lack row for a capability the adapter implements is not reported |
| Treat every capability listed by `lacks()` as missing | Uses one source | Would report capabilities the adapter does implement |

**Trade-off:** The two sources could disagree silently.

**Revisit when:** an adapter lists a partial lack of a capability it declares.

## <a id="d8"></a>📜 D8: Indexing the adapter's own lacks

**Chosen:** Index `lacks()` by capability once, then walk `needs()` · **Where:** [`src/hscaffold/engine/orchestrator/pack/check/capability/capability.py:65-81`](../../../src/hscaffold/engine/orchestrator/pack/check/capability/capability.py#L65-L81) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Index `lacks()` by capability once, then walk `needs()` | Keeps the order of `needs()` | Builds the whole lack list even for a pack that needs nothing |
| Filter `lacks()` by the needed capabilities, then append the missing ones | Only one pass over the adapter's list | The order would not be that of `needs()` |

**Trade-off:** A small unneeded call.

**Revisit when:** `lacks()` becomes expensive.

## <a id="d9"></a>📜 D9: Listing each needed capability once

**Chosen:** `dict.fromkeys` · **Where:** [`src/hscaffold/engine/orchestrator/pack/check/capability/capability.py:51`](../../../src/hscaffold/engine/orchestrator/pack/check/capability/capability.py#L51) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ `dict.fromkeys` | Short, keeps first-appearance order | Relies on the insertion order of `dict` |
| A loop that appends when not yet listed | Order is explicit | Longer |

**Trade-off:** A language guarantee stands in for explicit code.

**Revisit when:** never expected.

## <a id="d10"></a>📜 D10: Where the line of a shipped pack is counted

**Chosen:** In the YAML dump of its `app.yaml` entry; in the file for a folder pack · **Where:** [`src/hscaffold/engine/orchestrator/pack/check/check.py:160-165`](../../../src/hscaffold/engine/orchestrator/pack/check/check.py#L160-L165) · **Source:** PLAN.md, K10

| Option | For | Against |
| --- | --- | --- |
| ✅ In the YAML dump of its `app.yaml` entry; in the file for a folder pack | Shipped packs are entries of `app.yaml`, not files, and every pack gets one text to scan | For a shipped pack the line is not a line of `app.yaml` (a follow-up) |
| Map the finding back to the line in `app.yaml` | The line would open in the real file | Needs position tracking when parsing; not built |

**Trade-off:** An approximate location that no shipped pack triggers, since they pass.

**Revisit when:** the follow-up is taken up.

## <a id="d11"></a>📜 D11: Matching by line

**Chosen:** Split on newlines and search each line · **Where:** [`src/hscaffold/engine/orchestrator/pack/check/check.py:117-121`](../../../src/hscaffold/engine/orchestrator/pack/check/check.py#L117-L121) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Split on newlines and search each line | Line and column order come from the iteration | A word can never span two lines, which no catalogue word does |
| Search the whole text and count newlines before each match | Finds matches across lines | More code for a case that cannot happen |

**Trade-off:** No multi-line matching.

**Revisit when:** a catalogue word holds a newline.

## <a id="d12"></a>📜 D12: The placeholder model name `default`

**Chosen:** Left out of the words as `PLACEHOLDER_MODEL` · **Where:** [`src/hscaffold/engine/orchestrator/pack/check/check.py:45`](../../../src/hscaffold/engine/orchestrator/pack/check/check.py#L45) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Left out of the words as `PLACEHOLDER_MODEL` | The shipped `default` pack passes, and so does the ordinary word | A real model named `default` would not be caught; the value is in code, not in data |
| Keep every catalogue name | No special case | Refuses the shipped `default` pack |
| Put the placeholder in `app.yaml` | Data in data, as AGENT.md asks | That file was outside the task's files |

**Trade-off:** One hard-coded word.

**Revisit when:** the catalogues gain another placeholder, or the value moves to `app.yaml`.

## <a id="d13"></a>📜 D13: What the refusal logs

**Chosen:** The pack and the line, not the word · **Where:** [`src/hscaffold/engine/orchestrator/pack/check/check.py:139`](../../../src/hscaffold/engine/orchestrator/pack/check/check.py#L139) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ The pack and the line, not the word | No pack content is logged; the word is still in the exception | A log alone does not say which word |
| Log the word too | Easier to diagnose from the log | Logs pack content |

**Trade-off:** A less detailed log.

**Revisit when:** a reader needs the word without the exception.

## <a id="d14"></a>📜 D14: The action text of the refusal

**Chosen:** "Name a tier, a reasoning level or a neutral tool name instead." · **Where:** [`src/hscaffold/engine/orchestrator/pack/check/check.py:44`](../../../src/hscaffold/engine/orchestrator/pack/check/check.py#L44) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ "Name a tier, a reasoning level or a neutral tool name instead." | Passes the guard that the engine code does not use `generic`, the name of a language pack | Differs from the specification term "generic tool names"; "neutral" matches REQ-T05-09 in meaning |
| Change or exempt the guard test | Keeps the specification term | Forbidden by TKT-19 |
| Build the word at run time | Keeps the term | Hides a name from the scanner |
| Move the message into a YAML catalogue | Data out of code | Needs files outside the task |

**Trade-off:** A word of the specification.

**Revisit when:** the message moves to a catalogue.

## <a id="d15"></a>📜 D15: The docstring form of the `catalogs` attribute

**Chosen:** `catalogs(Type):` with no space · **Where:** [`src/hscaffold/engine/orchestrator/pack/check/check.py:34`](../../../src/hscaffold/engine/orchestrator/pack/check/check.py#L34) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ `catalogs(Type):` with no space | The repository already uses this form for `catalog` attributes; keeps the approved name | Relies on the British spelling scanner treating a word joined to `(` as code (a follow-up) |
| `catalogs (Type):` | The usual form | The british-english convention test reads it as American prose |
| Rename the attribute | Removes the question | Breaks the approved interface and its test |
| Double backticks | Marks it as code | The attribute-docs scanner does not recognise it |

**Trade-off:** A departure from the usual docstring form.

**Revisit when:** the scanner learns to skip attribute names.

## <a id="d16"></a>📜 D16: How tests narrow the class that the registry returns

**Chosen:** An `assert issubclass` in the fixture, a typed local in the rendering test · **Where:** [`tests/contract/ai/pack/conftest.py:50`](../../../tests/contract/ai/pack/conftest.py#L50) · **Source:** K06, K07

| Option | For | Against |
| --- | --- | --- |
| ✅ An `assert issubclass` in the fixture, a typed local in the rendering test | mypy checks the class attributes and no check is suppressed; the assert also runs | The assert is skipped under `python -O`, which the tests do not use; two forms in one suite (the rendering test relies on the annotation, [`tests/contract/ai/pack/test_rendering.py:31`](../../../tests/contract/ai/pack/test_rendering.py#L31)) |
| `typing.cast` | One expression | Checks nothing at run time |
| A `type: ignore` comment | Shortest | Silences the checker |
| Make `Registry.get` return a more precise type | Static guarantee | Outside the task's files |

**Trade-off:** Run-time trust in the registry's contract.

**Revisit when:** `Registry.get` gains a precise return type.

## <a id="d17"></a>📜 D17: How the run contract test is parametrised

**Chosen:** By pack, looping over every adapter inside one test · **Where:** [`tests/contract/ai/pack/test_run.py:25-36`](../../../tests/contract/ai/pack/test_run.py#L25-L36) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ By pack, looping over every adapter inside one test | Results are compared across adapters without shared state between tests | The first failing adapter stops the others for that pack |
| Parametrise by pack and adapter against a result derived from the pack | Each adapter fails on its own | Does not compare adapters with each other |
| A session cache compared by a later test | Independent cases | Tests would depend on each other |

**Trade-off:** Less isolated failures.

**Revisit when:** debugging several failing adapters becomes common.

## <a id="d18"></a>📜 D18: How the stand-in adapter fixture works

**Chosen:** A factory that writes one launcher per adapter and sets the tool variable when it builds the adapter · **Where:** [`tests/contract/ai/pack/conftest.py:41-68`](../../../tests/contract/ai/pack/conftest.py#L41-L68) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ A factory that writes one launcher per adapter and sets the tool variable when it builds the adapter | One test can drive every adapter | Adapters must be built and run one after another: the variable is process-wide |
| A fixture parametrised by adapter | Simple isolation | One adapter per test, so no cross-adapter comparison |
| Write the tool name into each launcher script | No process-wide variable | Not chosen by the worker; no further reason was recorded |

**Trade-off:** Sequential runs.

**Revisit when:** the suite is run concurrently within one process.

## <a id="d19"></a>📜 D19: The name of the adapter fixture

**Chosen:** `adapter_name`, not `adapter_class` · **Where:** [`tests/contract/ai/pack/conftest.py:18-21`](../../../tests/contract/ai/pack/conftest.py#L18-L21) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ `adapter_name`, not `adapter_class` | Avoids the parent suite's parametrisation, which adds the fake adapter and builds no launcher | A second listing of the registry |
| Reuse `adapter_class` of the parent conftest | One listing | Brings the fake adapter, which has no launcher |

**Trade-off:** A second listing.

**Revisit when:** the parent fixture is reorganised.

## <a id="d20"></a>📜 D20: Which stand-in answers the tools

**Chosen:** A new `PackStandInTool` for five adapters, exit code 2 for an unknown one · **Where:** [`tests/contract/ai/pack/fake/tool.py:11-28`](../../../tests/contract/ai/pack/fake/tool.py#L11-L28) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ A new `PackStandInTool` for five adapters, exit code 2 for an unknown one | Knows `antigravity`; the other stand-in may not be changed | The canned answer formats are written in two places |
| Reuse the headless suite's stand-in | One set of formats | It does not know `antigravity` |

**Trade-off:** Duplicated formats.

**Revisit when:** the two stand-ins can be merged.

## <a id="d21"></a>📜 D21: The pack of the lack contract test

**Chosen:** One planner step with the three capabilities, then a gate, the code review and the finish · **Where:** [`tests/contract/ai/pack/test_lack.py:23-41`](../../../tests/contract/ai/pack/test_lack.py#L23-L41) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ One planner step with the three capabilities, then a gate, the code review and the finish | The smallest pack that keeps the controls of the model; only `run-agent` steps set capabilities | Not one of the shipped packs |
| One agent step per capability | Closer to real packs | More steps for the same check |
| A shipped pack with capabilities added | Realistic | Larger, and changes a shipped pack's data |

**Trade-off:** Less realism.

**Revisit when:** shipped packs declare capabilities.

## <a id="d22"></a>📜 D22: How the refused word is put in the contract pack

**Chosen:** In a step name (`ask-<word>`), with a control test on the unchanged pack · **Where:** [`tests/contract/ai/pack/test_check.py:39-50`](../../../tests/contract/ai/pack/test_check.py#L39-L50) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ In a step name (`ask-<word>`), with a control test on the unchanged pack | The word sits in data the pack model reads, and the control shows it alone causes the refusal | Words in comments are not covered by this test |
| A trailing YAML comment on the step line | Covers comments | Not data the model reads |
| A separate pack text per word | Explicit | Repetition |

**Trade-off:** Comment coverage is left to the unit test ([`tests/engine/orchestrator/pack/check/test_check.py:32-42`](../../../tests/engine/orchestrator/pack/check/test_check.py#L32-L42)).

**Revisit when:** comments are treated differently.

## <a id="d23"></a>📜 D23: What the rendering tests assert

**Chosen:** Two parametrised tests per adapter, each collecting every violation · **Where:** [`tests/contract/ai/pack/test_rendering.py:65-96`](../../../tests/contract/ai/pack/test_rendering.py#L65-L96) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Two parametrised tests per adapter, each collecting every violation | A failure lists every offending file and word at once | Each adapter is rendered twice |
| One test with both assertions | One rendering | One failure hides the other |
| One case per rendered file | Fine-grained | Cases depend on rendering at collection time |

**Trade-off:** Rendering time.

**Revisit when:** the suite becomes slow.

## <a id="d24"></a>📜 D24: How the agent files are picked and read

**Chosen:** The `FileKind.AGENT` paths of `files()`, content from `ScopeRender` at each scope, on a validated config · **Where:** [`tests/contract/ai/pack/test_rendering.py:36-56`](../../../tests/contract/ai/pack/test_rendering.py#L36-L56) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ The `FileKind.AGENT` paths of `files()`, content from `ScopeRender` at each scope, on a validated config | Follows the definition of the agent pack and fails with a `KeyError` if a declared file is not rendered | Does not exercise the command line |
| Filter the output of `ScopeRender` on `ManagedFileKind.AGENT` | Simpler | A declared file that is not rendered would go unnoticed |
| Write `harness.yaml` and run the upgrade command | End to end | Slower, and tests more than this rule |

**Trade-off:** No command-line coverage.

**Revisit when:** `workflow check` or the upgrade flow needs an end-to-end test.

## <a id="d25"></a>📜 D25: The form of the test with no default model fields

**Chosen:** `test_none_becomes_the_default` parametrised over the three fields, each with its own exception · **Where:** [`tests/model/engine/orchestrator/pack/finding/test_finding.py:24`](../../../tests/model/engine/orchestrator/pack/finding/test_finding.py#L24) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ `test_none_becomes_the_default` parametrised over the three fields, each with its own exception | Less repetition | The field list is defined away from the test (`FIELD_EXCEPTIONS`) |
| One test method per field | Each reads alone | Repetition |

**Trade-off:** A shared constant.

**Revisit when:** a field needs a different shape of check.

## <a id="d26"></a>📜 D26: What the error family test asserts

**Chosen:** Both `SEWorkflowPackError` and `SEError` · **Where:** [`tests/engine/orchestrator/pack/check/exception/test_workflow_pack_check_errors.py:28-30`](../../../tests/engine/orchestrator/pack/check/exception/test_workflow_pack_check_errors.py#L28-L30) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Both `SEWorkflowPackError` and `SEError` | States both points of the brief | One redundant assertion |
| Assert only `SEWorkflowPackError` | No redundancy | The `SEError` link is left to another test |

**Trade-off:** One extra line.

**Revisit when:** never expected.

## <a id="d27"></a>📜 D27: What the expected words of the unit test are

**Chosen:** Computed from `app.yaml` and the catalogues, plus a literal test with its own catalogue · **Where:** [`tests/engine/orchestrator/pack/check/test_check.py:54-65`](../../../tests/engine/orchestrator/pack/check/test_check.py#L54-L65) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Computed from `app.yaml` and the catalogues, plus a literal test with its own catalogue | Follows catalogue updates without edits; the literal test ([`tests/engine/orchestrator/pack/check/test_check.py:186-204`](../../../tests/engine/orchestrator/pack/check/test_check.py#L186-L204)) covers the weakness | Partly repeats the collection logic |
| A literal list of every shipped word | Independent of the code | Edited at every catalogue update |
| Check that a few words are members | Short | Misses missing or extra words |

**Trade-off:** Some duplication of logic.

**Revisit when:** the logic of `words()` grows.

## <a id="d28"></a>📜 D28: How the folder pack of the unit test holds the word

**Chosen:** Handwritten text with the word in a comment on a step line · **Where:** [`tests/engine/orchestrator/pack/check/test_check.py:32-42`](../../../tests/engine/orchestrator/pack/check/test_check.py#L32-L42) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Handwritten text with the word in a comment on a step line | The line number is fixed and visible and the pack stays valid | No folder case puts the word in a YAML value |
| Put the word in a field and dump with `yaml.safe_dump` | Tests a value | Less visible line, and depends on the schema |

**Trade-off:** No value case for folder packs (the contract test covers a step name).

**Revisit when:** comments are excluded from the scan.

## <a id="d29"></a>📜 D29: How an unlisted lack is produced in a unit test

**Chosen:** Narrow `CAPABILITIES` on a real `ClaudeCodeAdapter` with monkeypatch · **Where:** [`tests/engine/orchestrator/pack/check/capability/test_capability.py:107-115`](../../../tests/engine/orchestrator/pack/check/capability/test_capability.py#L107-L115) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Narrow `CAPABILITIES` on a real `ClaudeCodeAdapter` with monkeypatch | One class per file and one file for the task | Relies on the check reading `CAPABILITIES` through the instance, as the interface writes it |
| An adapter subclass in the test file | Explicit | Two classes in one file (one-class-per-file) |
| A subclass in a helper file | Explicit | Outside the files of the task |

**Trade-off:** A patched instance.

**Revisit when:** the check reads the class attribute instead.

## <a id="d30"></a>📜 D30: What the steps of the capability test packs are

**Chosen:** Planner `run-agent` steps followed by gate, code review and finish · **Where:** [`tests/engine/orchestrator/pack/check/capability/test_capability.py:30-47`](../../../tests/engine/orchestrator/pack/check/capability/test_capability.py#L30-L47) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Planner `run-agent` steps followed by gate, code review and finish | Keeps every control with the fewest steps | `needs()` is only exercised on planner steps |
| Worker steps with an approval stop and gates | Also exercises work steps | More steps |

**Trade-off:** Narrow coverage of step kinds.

**Revisit when:** `needs()` depends on the kind of step.

## <a id="d31"></a>📜 D31: How the run tests build an agent pack

**Chosen:** A `_agent_run` helper that puts one `run-agent` step before the three steps of `PACK` · **Where:** [`tests/engine/orchestrator/pack/run/test_run.py:44-50`](../../../tests/engine/orchestrator/pack/run/test_run.py#L44-L50) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ A `_agent_run` helper that puts one `run-agent` step before the three steps of `PACK` | Existing `PACK` and helpers are untouched (NFR-MAINT-10); the pack keeps the controls the model requires | Four steps run instead of two, and one more helper |
| Change `PACK` or `_performers` | One pack | Changes existing tests |
| A second hand-written pack constant | Explicit | Duplication |
| Only a plan and a gate step | Shortest | The model refuses it with `SEWorkflowPackRemovesControl` |

**Trade-off:** A longer test run.

**Revisit when:** the model's required controls change.

## <a id="d32"></a>📜 D32: What the no-adapter run test needs

**Chosen:** A pack needing `headless` and `structured-output` · **Where:** [`tests/engine/orchestrator/pack/run/test_run.py:126-134`](../../../tests/engine/orchestrator/pack/run/test_run.py#L126-L134) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ A pack needing `headless` and `structured-output` | Shows that no check runs without an adapter (D47) | None recorded |
| The existing `PACK`, which needs nothing | No helper | Would pass even if a check ran |

**Trade-off:** A little more setup.

**Revisit when:** never expected.

## <a id="d33"></a>📜 D33: How the order of the two refusals is proven

**Chosen:** The AGENTS.md adapter with a pack needing `headless`, so both refusals apply · **Where:** [`tests/engine/orchestrator/pack/run/test_run.py:184-193`](../../../tests/engine/orchestrator/pack/run/test_run.py#L184-L193) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ The AGENTS.md adapter with a pack needing `headless`, so both refusals apply | Proves the order of the two checks | None recorded |
| An adapter that lacks nothing | Shows the performer check still runs | Says nothing about the order |

**Trade-off:** None of note.

**Revisit when:** the order is changed on purpose.

## <a id="d34"></a>📜 D34: How the contract README shows the pack suite

**Chosen:** Its own "The pack suite" subsection with a flowchart and a step per test file · **Where:** [`tests/contract/README.md:548-586`](../../../tests/contract/README.md#L548-L586) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Its own "The pack suite" subsection with a flowchart and a step per test file | Matches the headless and catalogue sections (TKT-29) | A longer README |
| One sentence in the status note | Short | No explanation of how it works |
| Fold it into the headless section | No new section | Mixes two suites |

**Trade-off:** Length.

**Revisit when:** the README is split.

## <a id="d35"></a>📜 D35: How the contract README tree shows the folder

**Chosen:** Its own `ai/pack/` block with `fake/` · **Where:** [`tests/contract/README.md:848-856`](../../../tests/contract/README.md#L848-L856) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Its own `ai/pack/` block with `fake/` | The tree mirrors the folders | More lines |
| List only the test files flat under `ai/` | Short | Hides `fake/` |
| Leave the tree unchanged | No edit | Out of date |

**Trade-off:** Length.

**Revisit when:** folders move.

## <a id="d36"></a>📜 D36: How the tests README mentions the suite

**Chosen:** Extend the intro, the `contract/` row and the tree comment · **Where:** [`tests/README.md:51`](../../../tests/README.md#L51) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Extend the intro, the `contract/` row and the tree comment | One row covers the folder; the table keeps two columns | The row is long |
| A separate table row for `ai/pack/` | Clearer | Lists a sub-folder the table does not list |
| Change only the intro | Smallest | The table and tree stay silent |

**Trade-off:** A long row.

**Revisit when:** the suite gets its own README.

## <a id="d37"></a>📜 D37: How the orchestrator diagram draws the neutrality check

**Chosen:** A dotted side branch from `WorkflowPackFile`, labelled for T5.19 · **Where:** [`src/hscaffold/engine/orchestrator/README.md:296`](../../../src/hscaffold/engine/orchestrator/README.md#L296) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ A dotted side branch from `WorkflowPackFile`, labelled for T5.19 | Matches the code: the run does not call the check | A reader must read the label to see it is not yet called |
| Keep it in the chain before the factory | Shows the intended order | Wrong: the review's blocking finding of round 1 |
| Remove the node | Simplest | The diagram would omit a delivered part |

**Trade-off:** A diagram that needs its label.

**Revisit when:** T5.19 calls the check.

## 🧐 Assumptions behind the choices

None.
