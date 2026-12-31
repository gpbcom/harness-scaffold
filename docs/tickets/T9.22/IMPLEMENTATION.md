# 🎫 T9.22: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Each of the six classes keeps only its brief, its answer model and the error decorator, and none builds a request, a run or a retry loop (criterion 1 of [TICKET.md](TICKET.md), [REQ-T06-20](../../specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md)).
- No class holds a `TIER` constant or names a tier or a tool (criterion 2, [REQ-T06-21](../../specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md)).
- Read-only agents run in a throwaway worktree, agents with no tools in an empty folder, the writer in its own worktree, and a write is refused (criteria 3 to 7, [REQ-T06-23](../../specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md)).
- Messages and exit codes are as before the move, and the existing tests pass (criterion 8, [NFR-MAINT-10](../../specs/05-non-functional/maintainability.md#measure)).
- No log, report or brief holds a secret or a typed value ([security](../../specs/05-non-functional/security.md#measure)), and the throwaway areas are removed even on failure ([reliability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)).
- One class per file, one `Test<Model>` class per model with its six tests, no mocks, and no more than five Python files in a folder ([`AGENT.md`](../../../AGENT.md)).
- One path for every one-off agent call ([D59](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)).
- The engine's call takes a `folder`, a routing and a journal, and its exceptions take a cause and an action ([`src/hscaffold/engine/orchestrator/run/agent/call/call.py:95-166`](../../../src/hscaffold/engine/orchestrator/run/agent/call/call.py#L95-L166)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How a caller's test adapter reaches the call | Each caller builds an `AgentRouting` over every tool of `ai-tools` | One shared helper | Four near-identical methods |
| [📜 D2](#d2) | How the call's errors become the class's errors | `AsyncCallGuard` around a private coroutine | `try`/`except` in the public method | One more private method per class |
| [📜 D3](#d3) | Which cause an error carries | Fixed causes by nested guards for drawer and generation, the engine's cause elsewhere | One guard with one cause | Guard order matters |
| [📜 D4](#d4) | Who builds the routing | Built once and shared, or in the constructor | Let each call build its own | Built even if never used |
| [📜 D5](#d5) | What the writer answers | An empty `GenerationHandback` | No answer model | An exception class nothing raises |
| [📜 D6](#d6) | Judgement models | Two models with their own validators | A shared generic base | About twenty repeated lines |
| [📜 D7](#d7) | Validating lists of panel models | Check the list type, let Pydantic validate items | Validate and wrap each item | A non-mapping item raises `ValidationError` |
| [📜 D8](#d8) | A call that ends with no answer | Explicit check, log and raise | Cast or ignore | A branch that should not be reached |
| [📜 D9](#d9) | Turning panel questions into proposals | A sync helper outside the guard | Convert inside the guarded coroutine | The class raises its error itself |
| [📜 D10](#d10) | The interviewer's author | One `_author` helper | Work it out twice | `_ask` looks the author up twice |
| [📜 D11](#d11) | Building the judges' and generation calls | A private coroutine per call or role | One generic coroutine | The factory construction is written twice |
| [📜 D12](#d12) | Keeping shared files out of the real home | Autouse fixture that moves `HOME` | Pass folders to each call | Applies to tests that do not need it |
| [📜 D13](#d13) | Recording requests in tests | Reuse or extend existing stand-ins | A new adapter per folder | Tests depend on other folders' helpers |
| [📜 D14](#d14) | Observing what the agent saw and how often | The tool script and the call journal | Patch the factory or read the request | Tied to the journal record |
| [📜 D15](#d15) | How strict the model tests are | Six tests per model, root exception for nested refusals | Exact nested exceptions | Looser assertions |
| [📜 D16](#d16) | Narrowing types in tests | `assert` or a typed local | `# type: ignore` or `cast` | One extra line |
| [📜 D17](#d17) | Shape of the READMEs | One section and a table for the shared mechanism | Repeat it per flow | The table duplicates `app.yaml` |

## <a id="d1"></a>📜 D1: How a caller's test adapter reaches the call

**Chosen:** each caller turns its `adapter` seam into an `AgentRouting` over every tool of `ai-tools` · **Where:** [`src/hscaffold/module/spec/mockup/mockup.py:438-451`](../../../src/hscaffold/module/spec/mockup/mockup.py#L438-L451) · **Source:** plan, K14

| Option | For | Against |
| --- | --- | --- |
| ✅ A `_routing` method in each caller | Public constructors are unchanged, and the stand-in passes through the routing as [REQ-T06-20](../../specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md) criterion 2 expects | The same method exists four times, and a test that gives an adapter must now list a tool in `ai-tools` |
| One shared helper (review follow-up) | Written once, as D36 asks of similar logic | Not done in this ticket |
| `AgentRouting(config, lookup=self.lookup)` (K12) | An injected lookup would also serve the calls | The interface did not state it: the lookup decides only whether an adapter exists |
| Let each call build its own routing | No plumbing | The test adapter would not reach the call |

**Trade-off:** duplication across four callers in exchange for unchanged public signatures. An injected lookup only decides whether a tool exists, in [`src/hscaffold/module/spec/contradiction/contradiction.py:240`](../../../src/hscaffold/module/spec/contradiction/contradiction.py#L240).

**Revisit when:** the follow-up that moves the routing into one helper is taken up.

## <a id="d2"></a>📜 D2: How the call's errors become the class's errors

**Chosen:** an `AsyncCallGuard` around a private coroutine that builds, runs and reads the call · **Where:** [`src/hscaffold/module/spec/data/model/agent/headless/headless.py:192-198`](../../../src/hscaffold/module/spec/data/model/agent/headless/headless.py#L192-L198) · **Source:** K11, K13, plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Guard around a private coroutine | Building the call and running it are both covered, and no `except` is hand-written | One more private method |
| Guard only `call.execute`, as the triage agent does (K11, K13) | Smaller guarded scope | Errors from building the call would not be mapped |
| `try`/`except` in `draft()` or `review()` | Familiar | Ruled out by the plan's interface |

**Trade-off:** an extra method per class for one place that maps every engine error.

**Revisit when:** the engine's call offers its own error mapping.

## <a id="d3"></a>📜 D3: Which cause an error carries

**Chosen:** three nested guards for the drawer and the generation agents, the engine error's own cause for the others · **Where:** [`src/hscaffold/module/spec/mockup/generation/generation.py:200-219`](../../../src/hscaffold/module/spec/mockup/generation/generation.py#L200-L219) · **Source:** K12, K14, K15, plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Nested guards with fixed causes, built by `_guard` in the generation agents ([`src/hscaffold/module/spec/generation/agent/agent.py:120-131`](../../../src/hscaffold/module/spec/generation/agent/agent.py#L120-L131)) | Today's messages are kept (criterion 8); the outer guard re-raises an error already in the family | The order of nesting matters |
| One guard with a single cause | Shorter | The three causes would be lost |
| Each guard built in full inside the method, as `ScenarioCompilerAgent` does | Target and action visible at the call | More repetition in the generation agents |
| Inner guards with distinct causes in the judges too | Causes specific to contradictions | The callers count the failure without printing it, so the engine's cause is enough |

**Trade-off:** the judges, data modeller and interviewer report the engine's message, which is not specific to their flow. The plan records that their callers either only count the failure or are not wired into a command yet.

**Revisit when:** one of these errors is printed to a person.

## <a id="d4"></a>📜 D4: Who builds the routing

**Chosen:** `SpecMockups` builds one routing per run and passes it on; the data modeller, interviewer and generation agents default to `AgentRouting(config)` in the constructor · **Where:** [`src/hscaffold/module/spec/mockup/mockup.py:659-661`](../../../src/hscaffold/module/spec/mockup/mockup.py#L659-L661) · **Source:** K11, K14

| Option | For | Against |
| --- | --- | --- |
| ✅ One routing shared by the check and the calls; default built in the constructor ([`src/hscaffold/module/spec/data/model/agent/headless/headless.py:93`](../../../src/hscaffold/module/spec/data/model/agent/headless/headless.py#L93)) | Adapters are loaded once, the seam is honoured, and `agent.routing` is always set | The routing is built even if no call is made |
| Each call builds its own, as the QA agents do | No parameter to pass | Loads again per call and skips the seam |

**Trade-off:** one more constructor argument on `MockupGeneration`.

**Revisit when:** building a routing has a measurable cost.

## <a id="d5"></a>📜 D5: What the writer answers

**Chosen:** an empty `GenerationHandback` · **Where:** [`src/hscaffold/model/module/spec/generation/handback/handback.py:7-23`](../../../src/hscaffold/model/module/spec/generation/handback/handback.py#L7-L23) · **Source:** K09, plan

| Option | For | Against |
| --- | --- | --- |
| ✅ A model with no fields and a base exception | The call always needs an answer model and checks the writer's `{"status": "done"}`; `extra="forbid"` refuses unknown keys | The base exception is never raised |
| No exception package for a model without fields | No unused class | The plan's interface asks for it |

**Trade-off:** an unused class. The writer must now answer its template's status line, where today it needed no answer (recorded in [PLAN.md](PLAN.md)).

**Revisit when:** the writer has something to hand back.

## <a id="d6"></a>📜 D6: The two judgement models

**Chosen:** each model has its own `validate_reason` · **Where:** [`src/hscaffold/model/module/spec/duplicate/judgement/judgement.py:59-79`](../../../src/hscaffold/model/module/spec/duplicate/judgement/judgement.py#L59-L79) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Two independent models | Each raises its own exception, as the plan's interface asks | About twenty repeated lines |
| A generic base that holds `reason` (D36) | The validator is written once | The plan's file list and interface (each subclasses `BaseModel`) allow none |

**Trade-off:** duplication for the exceptions of each model. An empty reason becomes `None` rather than being refused, because today's classes ignored the reason (D47, [PLAN.md](PLAN.md)).

**Revisit when:** a third judgement model appears.

## <a id="d7"></a>📜 D7: Validating the lists of the panel models

**Chosen:** the validator checks that the value is a list, and Pydantic's typing validates each item · **Where:** [`src/hscaffold/model/module/setup/interview/panel/question/question.py:73-88`](../../../src/hscaffold/model/module/setup/interview/panel/question/question.py#L73-L88) and [`src/hscaffold/model/module/setup/interview/panel/answer/answer.py:26-41`](../../../src/hscaffold/model/module/setup/interview/panel/answer/answer.py#L26-L41) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ List check only | An item's own exceptions pass through unchanged | A number as an item raises `ValidationError`, not the field's `SE` exception |
| Validate and wrap each item, as `PanelProposal` does | One exception type per field | Hides the item's exception |

**Trade-off:** a less uniform error for a malformed item. The count and order of the options stay ruled by `PanelProposal`.

**Revisit when:** a caller needs the field's `SE` exception for any bad item.

## <a id="d8"></a>📜 D8: A call that ends with no answer

**Chosen:** check `call.answer`, log at `ERROR` and raise the class's error · **Where:** [`src/hscaffold/module/spec/duplicate/agent/agent.py:114-116`](../../../src/hscaffold/module/spec/duplicate/agent/agent.py#L114-L116) · **Source:** K11, K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Explicit check | Narrows the `Optional` type for mypy and follows `TriageAgent` | Should be unreachable after a successful execute |
| `assert` that the answer is set | Shorter | Gives no error of the class's family |
| A cast or a mypy ignore | No extra branch | Hides a type error |
| Keep the pair possible without raising | No failure to handle | The caller could not count the failure |

**Trade-off:** a few lines of dead branch for a typed return.

**Revisit when:** the engine returns a non-optional answer.

## <a id="d9"></a>📜 D9: Turning panel questions into proposals

**Chosen:** a sync helper `_proposals`, called outside the guarded coroutine · **Where:** [`src/hscaffold/module/setup/interview/facilitation/agent/headless/headless.py:120-154`](../../../src/hscaffold/module/setup/interview/facilitation/agent/headless/headless.py#L120-L154) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Outside the guard | The guard covers only the engine call; the helper raises the class's error itself | A `try` of its own |
| Inside `_ask` | `SEFacilitationAgentFailed` would pass through the guard unchanged | Mixes the call and the conversion |

**Trade-off:** two places raise the family's error.

**Revisit when:** the proposals are validated by the answer model itself.

## <a id="d10"></a>📜 D10: The interviewer's author

**Chosen:** `_author(ask)` returns the author and its brief, used by `brief()` and the task id · **Where:** [`src/hscaffold/module/setup/interview/facilitation/agent/headless/headless.py:98-118`](../../../src/hscaffold/module/setup/interview/facilitation/agent/headless/headless.py#L98-L118) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ One helper | The missing-author rule is written once | `_ask` looks the author up twice per call |
| Work it out separately in `brief()` and `_ask()` | No second lookup | The rule is written twice |

**Trade-off:** a second lookup of two small mappings.

**Revisit when:** finding the author becomes costly.

## <a id="d11"></a>📜 D11: The private coroutines that make the calls

**Chosen:** `DuplicateAgent` passes the filled brief and the number to its guarded helper, and the generation agents have one coroutine per role · **Where:** [`src/hscaffold/module/spec/generation/agent/agent.py:133-186`](../../../src/hscaffold/module/spec/generation/agent/agent.py#L133-L186) · **Source:** K13, K15

| Option | For | Against |
| --- | --- | --- |
| ✅ One coroutine per role; brief and number as arguments | Precise signatures, and only the reviewer's answer is checked and returned | The factory construction is written twice |
| One generic coroutine taking kind, model and folder | Written once | Looser signature |
| Pass the pair and both texts to the helper (K13) | The helper fills the brief | `review()` already turns the judgement into a status |

**Trade-off:** some repetition for clear types.

**Revisit when:** a third role is added to the generation agents.

## <a id="d12"></a>📜 D12: Keeping shared files out of the real home

**Chosen:** an autouse fixture that moves `HOME` and `USERPROFILE` · **Where:** [`tests/module/spec/duplicate/conftest.py:10-17`](../../../tests/module/spec/duplicate/conftest.py#L10-L17), [`tests/module/spec/generation/conftest.py:14-20`](../../../tests/module/spec/generation/conftest.py#L14-L20), [`tests/module/spec/mockup/conftest.py:25-37`](../../../tests/module/spec/mockup/conftest.py#L25-L37) · **Source:** K04, K05, K06

| Option | For | Against |
| --- | --- | --- |
| ✅ A folder-level autouse fixture | Credit, throttle and journal files default under `Path.home()`; `GenerationAgents` exposes no parameter for throttle or credit | Also covers tests that do not need it |
| A fixture in each test file (K04) | Only where needed | Repeated |
| Pass the folders to each call (K06) | Explicit | Not possible without new parameters |
| Move `HOME` only in tests that start an agent (K05) | Narrower | Easy to miss one |

**Trade-off:** in the mock-up tests, the fake home comes from `tmp_path_factory`, not below `tmp_path`, so assertions on `tmp_path` stay unchanged, and `PLAYWRIGHT_BROWSERS_PATH` is set to the real cache on Linux and macOS. Deriving it from the Chromium executable path was not chosen. A cache moved by `XDG_CACHE_HOME` needs the variable set by hand.

**Revisit when:** the call takes its folders as parameters.

## <a id="d13"></a>📜 D13: Recording requests in tests

**Chosen:** reuse or extend the existing stand-in adapters · **Where:** [`tests/module/spec/duplicate/agent/test_agent.py:27`](../../../tests/module/spec/duplicate/agent/test_agent.py#L27), [`tests/module/spec/data/model/agent/headless/test_headless.py:29`](../../../tests/module/spec/data/model/agent/headless/test_headless.py#L29), [`tests/module/setup/interview/facilitation/agent/headless/conftest.py:17`](../../../tests/module/setup/interview/facilitation/agent/headless/conftest.py#L17), [`tests/module/spec/generation/agent/stand_in_tool.py:56-62`](../../../tests/module/spec/generation/agent/stand_in_tool.py#L56-L62) · **Source:** K03 to K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse the engine's or the QA tests' recording adapter; subclass or extend the folder's own stand-in | Real processes, no duplicate class where one already fits; the mock-up stand-in serves two sets of tests | Some tests depend on another folder's helpers; the stand-ins grow switches and attributes |
| A new recording adapter in the folder | Self-contained | Duplicates a class (the interview tests chose this to avoid importing from a `conftest.py`) |
| Check only through the tool script | No adapter change | The request's `agent_kind` and `tools` cannot be seen |
| `StandInAiToolAdapter` with inline scripts (K05) | No change to the stand-in | A second way of doing the same thing in the mock-up tests |

**Trade-off:** the folders do not all follow one pattern: some import from another folder, the interview tests subclass locally.

**Revisit when:** a recording adapter is moved to a shared test helper.

## <a id="d14"></a>📜 D14: Observing what the agent saw and how often it ran

**Chosen:** the tool script records its working folder and listing, and attempts are read from the call journal · **Where:** [`tests/module/setup/interview/facilitation/agent/headless/test_headless.py:223-229`](../../../tests/module/setup/interview/facilitation/agent/headless/test_headless.py#L223-L229), [`tests/module/spec/duplicate/agent/test_agent.py:45-51`](../../../tests/module/spec/duplicate/agent/test_agent.py#L45-L51) · **Source:** K03, K04, K07, K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Script records, journal counts | Observes the real engine, also when no script runs (missing executable) | Tied to the journal record |
| Count requests built | Simple | A missing executable may never reach the command builder |
| Count runs with a marker file, or patch the factory | Direct | No marker when nothing starts; patching is a mock |
| Inspect only the request's worktree path | No runs file | Does not show that the folder was empty |
| An assert inside the script | No runs file | Shows up only as a failed run |

**Trade-off:** the empty-folder checks need a file outside the throwaway folder. The interview test that no answer is written compares every project file before and after, which is independent of the record's format but says nothing about writes outside the project.

**Revisit when:** the journal no longer records attempts.

## <a id="d15"></a>📜 D15: How strict the model tests are

**Chosen:** the six tests per model, one file per model, with nested refusals asserted as `SEInvalidModelException` · **Where:** [`tests/model/module/setup/interview/panel/answer/test_answer.py:56-63`](../../../tests/model/module/setup/interview/panel/answer/test_answer.py#L56-L63) · **Source:** K01, K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Root exception for nested items | Holds whether the nested exception is passed through or wrapped | Looser |
| Assert the exact nested class, or `SEPanelAnswerInvalidProposals` | Tighter | Would pin an implementation detail |
| A shared parametrised test over both judgement models ([`tests/model/module/spec/duplicate/judgement/test_judgement.py:20`](../../../tests/model/module/spec/duplicate/judgement/test_judgement.py#L20)) | Less duplication | Breaks one `Test<Model>` per mirrored file |
| For the handback, leave out `test_none_becomes_the_default` or assert that `model_fields` is empty | The name fits a model with no field only loosely | Loses one of the six tests, or tests structure; the chosen test checks that `None` is refused ([`tests/model/module/spec/generation/handback/test_handback.py:20-22`](../../../tests/model/module/spec/generation/handback/test_handback.py#L20-L22)) |
| Leave the option count and order untested | Less to change later | The rule that they stay `PanelProposal`'s would not be pinned ([`tests/model/module/setup/interview/panel/question/test_question.py:106-111`](../../../tests/model/module/setup/interview/panel/question/test_question.py#L106-L111)) |

**Trade-off:** adding the option rules to `PanelQuestion` later means changing its test.

**Revisit when:** the option rules move to `PanelQuestion`.

## <a id="d16"></a>📜 D16: Narrowing types in tests

**Chosen:** `assert agent.journal is not None`, and annotated locals for the one-option list · **Where:** [`tests/module/spec/data/model/agent/headless/test_headless.py:213`](../../../tests/module/spec/data/model/agent/headless/test_headless.py#L213), [`tests/module/setup/interview/facilitation/agent/headless/test_headless.py:207-208`](../../../tests/module/setup/interview/facilitation/agent/headless/test_headless.py#L207-L208) · **Source:** K07, K08

| Option | For | Against |
| --- | --- | --- |
| ✅ `assert` and annotated locals | The type check stays in force; the assert also checks that the agent keeps its journal | One extra line |
| Keep a separate `CallJournal` in the test | No assert | Changes the shared `_agent` helper |
| `# type: ignore`, `typing.cast` or a wider return type of `_item()` | No extra line | Silences or weakens the check |

**Trade-off:** one line per case.

**Revisit when:** the helper returns the journal it builds.

## <a id="d17"></a>📜 D17: Shape of the READMEs

**Chosen:** one section with a diagram and a table for the shared mechanism, one subsection for the answer models, and existing diagrams extended · **Where:** [`src/hscaffold/module/spec/README.md:611-663`](../../../src/hscaffold/module/spec/README.md#L611-L663), [`src/hscaffold/model/module/spec/README.md:913-946`](../../../src/hscaffold/model/module/spec/README.md#L913-L946) · **Source:** K17, K18

| Option | For | Against |
| --- | --- | --- |
| ✅ One section, pointed to from each flow | The mechanism is written once | The reader follows a link; the kind table duplicates `app.yaml` |
| Explain `OneShotAgent` in every flow section, or one bullet per model | Self-contained sections | Repeated several times |
| Only edit the agent nodes of each diagram | Smallest change | Nowhere explains the folders |
| A separate README for the answer models, or a new panel section | More room | More headings for two classes |

The contradiction step names the `spec-judge` entry of `agent-kinds` for its 300-second timeout ([`src/hscaffold/module/spec/README.md:718-719`](../../../src/hscaffold/module/spec/README.md#L718-L719)) instead of the removed `TIMEOUT_S` or a bare number, so it stays true if the value changes. The setup README describes one `interviewer` with no tool for every ask, the panel included. The structure trees list only the new answer folders under `generation/`.

**Trade-off:** the table goes stale if the catalogue changes.

**Revisit when:** the kinds or their tools change in `app.yaml`.

## 🧐 Assumptions behind the choices

None.
