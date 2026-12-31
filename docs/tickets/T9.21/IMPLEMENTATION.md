# 🎫 T9.21: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The five classes keep only their brief, their answer model and the decorator that maps the call's errors, and none builds an `AgentRequest`, creates an `AgentRun` or catches `SEAgentRunError` ([`REQ-T06-20`](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md), [`D59`](../../../docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md), acceptance criterion 1 of [`TICKET.md`](../../../docs/tickets/T9.21/TICKET.md)).
- No `TIER`, no `AgentTier` or `AgentTool`, no retry loop of their own ([`REQ-T06-21`](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md), criterion 2 of [`TICKET.md`](../../../docs/tickets/T9.21/TICKET.md)).
- The drawing and the inference no longer record the project before and after a run ([`REQ-T06-23`](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md), criterion 3 of [`TICKET.md`](../../../docs/tickets/T9.21/TICKET.md)).
- Messages and exit codes of the commands stay as before, and the existing tests pass on the three systems (criteria 4 and 5 of [`TICKET.md`](../../../docs/tickets/T9.21/TICKET.md)).
- Models are Pydantic, frozen, `extra="forbid"`, with `SE` exceptions; public names and layers follow [`AGENT.md`](../../../AGENT.md).
- The one-shot call of T9.19 is taken as it is: one `agent.default` retry policy, no per-call timeout, no validation context ([`src/hscaffold/engine/orchestrator/run/agent/call/call.py:93`](../../../src/hscaffold/engine/orchestrator/run/agent/call/call.py#L93)).
- T9.30 held the orchestrator and configuration READMEs, so the plan changed neither ([`PLAN.md`](../../../docs/tickets/T9.21/PLAN.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How many attempts each class makes | The call's `agent.default` policy, two attempts, for all five | An `agent.<kind>` retry entry per kind | The drawing and the compiler can now run twice |
| [📜 D2](#d2) | Persona and triage lose the retry prompt that quoted the refusal | Retry with the same brief, inside the call | Keep a loop in the class that adds the refusal to the prompt | The agent is not told why it was refused |
| [📜 D3](#d3) | The persona agent asks for a structured result, not YAML | A structured result validated as `PersonaAnswer` | Keep parsing a YAML mapping from the text | The prompt and the answer format changed |
| [📜 D4](#d4) | Answer models forbid extra keys | `extra="forbid"` on the three new models | Ignore extra keys, as the drawing and inference did | An answer with an extra key is refused and retried |
| [📜 D5](#d5) | The write check is the call's alone | Drop the before and after record of the project; the call refuses a write | Keep the classes' own digests and snapshots | The inference's write message is now the call's |
| [📜 D6](#d6) | A triage answer is also checked after the call | `_checked` compares the candidate and the cited IDs, with no retry | Pass the known IDs into the call's validation | These two refusals are never retried |
| [📜 D7](#d7) | Adoption builds the smallest configuration for the call | A minimal `HarnessConfig` that lists the chosen tool, routed to its adapter | Change the call so that it needs no configuration | A configuration with placeholder values is made in code |
| [📜 D8](#d8) | The host of that configuration | `GitHost.PLAIN` | The literal `github`, as a test helper does | None of note |
| [📜 D9](#d9) | Where that configuration is built | A private helper, `_harness`, using `model_validate` | Inline in `infer`, or each section model by hand | One more method |
| [📜 D10](#d10) | Timeouts come from the agent kind | The catalogue's 1800 s for each kind | A per-call timeout from `InferenceConfig.timeout_s` | `timeout_s` of the inference no longer has an effect |
| [📜 D11](#d11) | Callers route their test or given adapter through `AgentRouting` | `drawing.py` and `flow.py` build an `AgentRouting` with the adapter under the kind's tool | New constructor parameters on `ScreenDrawing` and `PersonaFlow` | A routing is built twice in the drawing |
| [📜 D12](#d12) | `ScenarioCompilerAgent` and `TriageAgent` take an optional project | The project defaults to their folder | Make the callers pass the project root | The journal and worktree root at the folder when omitted |
| [📜 D13](#d13) | Who drives the drawing tool choice | `AgentRouting` picks the adapter of `screen-drawer` | Keep picking only project-scope tools | A global-scope tool may now be picked |
| [📜 D14](#d14) | Messages that differ in edge cases | Accept three different messages with the same exit codes | Keep the old message in each case | A few messages are not word for word as before |
| [📜 D15](#d15) | Decorate the call with one guard per message (drawing) | Four nested `AsyncCallGuard`s around `call.execute` | A `try`/`except` per error, or one guard over `SEAgentRunError` | Four guard objects per call |
| [📜 D16](#d16) | The inference maps each error, then words the skip reason | Four guards in `infer`, each followed by its own `except` | `except` clauses directly on the call's errors, or a mapping table | `infer` is long |
| [📜 D17](#d17) | How the inference decides to skip | `call.answer is None`, after the `except` clauses set the reason | Return from each clause, or raise when there is no answer | One shared check |
| [📜 D18](#d18) | A drawing call with no answer | Log at `ERROR` and raise the 'answered no page' error | `assert`, or a typing cast | A branch that should not be reached |
| [📜 D19](#d19) | `_agent_body` receives the configuration | The parameter replaces the adapter | Add `config` beside the unused adapter, or store it on `ScreenDrawing` | One private signature changed beyond the brief |
| [📜 D20](#d20) | Scenario guards are built in `ask` around `_call` | Three `AsyncCallGuard` instances built per call | `@AsyncCallGuard` on the method with a fixed cause, or `try`/`except` | The guards' own `ERROR` line has no item ID |
| [📜 D21](#d21) | The scenario call sits in a private helper | The factory and `execute()` in `_call` | A nested closure, or guarding `execute` and reading the answer in `ask` | One more method |
| [📜 D22](#d22) | Triage guards are applied inline | Two guards around `call.execute` | `try`/`except` in `ask`, or class-level decorators on a helper | A less usual call form |
| [📜 D23](#d23) | The post-call triage checks have their own method | `_checked` | Inline them in `ask` | One more method |
| [📜 D24](#d24) | The persona error maps through one guard | `_answer` sets `attempts` in a `finally`; `draw` wraps it in one guard | A `try`/`except` in `draw`, or two guards as the compiler has | The retry policy is read before every call |
| [📜 D25](#d25) | The number of attempts in the persona report | Read from `RetryPolicyFile` for `OneShotAgent.POLICY` | The attempts the call actually made, or a constant | The number may differ from the runs made |
| [📜 D26](#d26) | `PersonaAnswer` does not reuse `QaModel` | A `BaseModel` that checks its own lists | Subclass `QaModel` and reuse `QaModel._texts` | A few lines of list checking repeated |
| [📜 D27](#d27) | Narrowing the `denied` items | Keep the strings and compare the counts | An `all(isinstance(...))` guard with a cast or type ignore | One extra local variable |
| [📜 D28](#d28) | Persona error messages quote the refused value | `!r`, as `PersonaDraw` does | Name only the value's type | The message can repeat record contents or a denied path |
| [📜 D29](#d29) | Refusing a bad drawing page | One `isinstance` and blank check, one message | A separate branch and message for `None` or `bool` | The message does not name the kind of bad value |
| [📜 D30](#d30) | What the inference answer accepts as a list | Only a list or a tuple, returned as a list | Any other non-string iterable, or Pydantic's own `List` check | Other iterables are refused |
| [📜 D31](#d31) | Documenting the retry in the READMEs | State the policy `agent.default`, two attempts, and quote the exact report | A prose count, or 'retries once' with no policy key | A policy change needs a README update |
| [📜 D32](#d32) | The adoption README's account of the inference retry | The call's `agent.default` policy, two attempts | The old `RETRIES=1` wording, or a list of the exact failures retried | The README does not say which failures are retried |
| [📜 D33](#d33) | The adoption READMEs drop the snapshot wording | Describe the call's write refusal | Keep the snapshot wording, or say the digest is still used | None of note |
| [📜 D34](#d34) | How far the QA module README was edited | A targeted edit of the three agents | Rewrite the whole README, or only add the model entry | Some older wording stays |
| [📜 D35](#d35) | Where `PersonaAnswer` sits in the model README | Step 0 of 'Personas and scenarios', with an overview row and a tree entry | A new top-level section, or the Status callout only | An odd step number 0 |
| [📜 D36](#d36) | Extra tests for `DrawingAnswer` | Six model tests plus stripping, frozenness and the exception hierarchy | Only the six model tests | Three more short tests |
| [📜 D37](#d37) | Extra tests for `InferenceAnswer` | Items untouched, empty list, tuple to list, frozen | Fold them into `test_full_valid_construction`, or leave frozen untested | A few more lines |
| [📜 D38](#d38) | `PersonaAnswer` keeps to the six tests | Tuple input and stripping folded into the six | Separate tests, including frozenness | No test asserts `frozen=True` |
| [📜 D39](#d39) | The drawing tests list a tool only when needed | `list_tool` adds `claude-code` only with a stand-in and a graphical interface | Always list it in the config writer, or in `DrawingProject.tool()` | `draw()` edits the project's configuration |
| [📜 D40](#d40) | Redirecting home in the drawing tests | An autouse fixture sets `HOME` and `USERPROFILE` under `tmp_path` | Use the real `~/.hscaffold`, or add constructor parameters | Redirection through the environment |
| [📜 D41](#d41) | Asserting two agent processes on a run not done | The test counts exactly 2 | Assert only the error and its cause | Depends on `agent.default` having 2 attempts |
| [📜 D42](#d42) | Typing the `ai-tools` entries in a test | `List[JsonValue]` | `cast()`, `Sequence`, or no annotation | Less precise element type |
| [📜 D43](#d43) | Testing the inference timeout with a real process | Patch `timeout_for` to 2 s and let the stand-in sleep | A stand-in that raises `SEAgentTimeout`, or wait 1800 s | One engine method is patched |
| [📜 D44](#d44) | A `wait-s` key in the existing stand-in | Add the key to the plan of `StandInTool` | A second stand-in class in a new file | Every answer carries one more key |
| [📜 D45](#d45) | Where the inference tests keep throttle, credit and journal | One helper puts them under `tmp_path/state`; one test covers a given routing | Pass the stand-in through `routing` in every test | Most tests use the default routing |
| [📜 D46](#d46) | One persona fake for every failure | It parses its child's output into `AgentOutput.result`, with `UNREADABLE` and `writes` switches | A class per failure, or a fake that sets the result directly | Two test-only switches |
| [📜 D47](#d47) | Persona tests drive real collaborators | Real routing, throttle, credit and journal under `tmp_path`, on a folder outside Git | Double the factory, or use a Git project | Slower, and worktree isolation is left to the engine's tests |
| [📜 D48](#d48) | Redirecting home in the persona flow tests | An autouse fixture sets `HOME` and `USERPROFILE` | Default home folders, or constructor parameters on `PersonaFlow` | One environment override |
| [📜 D49](#d49) | One `an_agent()` helper for the scenario tests | It passes the stand-in through `routing=` and puts everything under `tmp_path` | A fixture per collaborator, or their defaults | A helper with several responsibilities |
| [📜 D50](#d50) | Provoking the pass-through errors for real | A missing executable, an empty output and a script that writes | A stand-in call that raises them, or no test | A timeout cannot be provoked this way |
| [📜 D51](#d51) | A missing tool in the scenario tests | `RecordingAdapter` takes an optional executable | A second stand-in class | A small change to a helper |
| [📜 D52](#d52) | Checking nothing sensitive is logged (scenario) | `caplog` at `DEBUG` with marker strings, for done and refused answers | Check only the agent's own logger | Engine log lines are covered too |
| [📜 D53](#d53) | Triage tests use a run folder beside the collaborators | `tmp_path/run`, with credit, throttle and journal under `tmp_path` | Default collaborators, or everything inside the run folder | More set-up |
| [📜 D54](#d54) | Testing the triage errors that pass through | `SEAgentUnavailable` and `SEAgentWriteRefused`, with `attempts` 1 | Only the listed cases, or also timeout and unreadable output | Timeout and unreadable are not tested here |
| [📜 D55](#d55) | Checking nothing sensitive is logged (triage) | Marker strings in the evidence name and answer, at `DEBUG` | Look for the whole prompt, or only an accepted answer | Only fields with a marker are caught |
| [📜 D56](#d56) | Typing the unknown `spec-refs` override | Bind it to a `Dict[str, JsonValue]` variable, then unpack into `a_bug` | A dict display without unpacking, widening `a_bug`, or `type: ignore` | One extra line |

## <a id="d1"></a>📜 D1: How many attempts each class makes

**Chosen:** The call's `agent.default` policy, two attempts, for all five · **Where:** [`src/hscaffold/engine/orchestrator/run/agent/call/call.py:93`](../../../src/hscaffold/engine/orchestrator/run/agent/call/call.py#L93), [`src/hscaffold/conf/app.yaml:8477-8482`](../../../src/hscaffold/conf/app.yaml#L8477-L8482), [`src/hscaffold/engine/orchestrator/run/agent/call/call.py:487-489`](../../../src/hscaffold/engine/orchestrator/run/agent/call/call.py#L487-L489) · **Source:** plan (assumption), reviewer follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ `agent.default` for every kind | No engine or configuration change. No wait on the files T9.30 held | The drawing and the compiler never retried before. [`TICKET.md`](../../../docs/tickets/T9.21/TICKET.md) assumption 3 prefers a per-kind policy |
| `agent.<kind>` entries in `call-retry` | [`REQ-T06-21`](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md) criterion 3; keeps each kind's old number of attempts | [`OneShotAgent`](../../../src/hscaffold/engine/orchestrator/run/agent/call/call.py#L256) reads only `agent.default`, so the engine and [`app.yaml`](../../../src/hscaffold/conf/app.yaml) would both change |

**Trade-off:** Exit codes and messages are unchanged, but a failing run of two of the five classes may now cost a second agent run.

**Revisit when:** T9.30 has merged: add the per-kind entries.

## <a id="d2"></a>📜 D2: Persona and triage lose the retry prompt that quoted the refusal

**Chosen:** Retry with the same brief, inside the call · **Where:** [`src/hscaffold/module/qa/persona/agent/agent.py:163-169`](../../../src/hscaffold/module/qa/persona/agent/agent.py#L163-L169), [`src/hscaffold/module/qa/verdict/triage/agent/agent.py:199-213`](../../../src/hscaffold/module/qa/verdict/triage/agent/agent.py#L199-L213), [`src/hscaffold/module/qa/README.md:376-379`](../../../src/hscaffold/module/qa/README.md#L376-L379) · **Source:** plan (assumption), reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ The call's retry, same brief | [`D59`](../../../docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md): the classes keep only their brief and answer model. [`REQ-T06-20`](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md): no own retry loop | A second attempt has no hint about what was wrong. UC-F8-01 and UC-F8-04 still say to retry with the errors |
| A loop of the class's own that quotes the refusal | Matches the two use cases as written | Forbidden by acceptance criterion 2 of [`TICKET.md`](../../../docs/tickets/T9.21/TICKET.md) |

**Trade-off:** Simplicity and one engine path at the price of a less informed retry.

**Revisit when:** the use cases and D59 are reconciled, or OneShotAgent learns to feed the refusal back.

## <a id="d3"></a>📜 D3: The persona agent asks for a structured result, not YAML

**Chosen:** A structured result validated as `PersonaAnswer` · **Where:** [`src/hscaffold/module/qa/persona/agent/agent.py:52-61`](../../../src/hscaffold/module/qa/persona/agent/agent.py#L52-L61), [`src/hscaffold/model/module/qa/persona/answer/answer.py:17-72`](../../../src/hscaffold/model/module/qa/persona/answer/answer.py#L17-L72) · **Source:** plan (assumption)

| Option | For | Against |
| --- | --- | --- |
| ✅ Structured result | The call validates only structured results ([`REQ-T06-20`](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md) criterion 3) | The agent's answer format differs from before, and the use case still speaks of YAML |
| YAML in the answer text | No change to the prompt | The one-shot call could not validate it, so the class would keep its own parsing and retries |

**Trade-off:** A format change in exchange for using the common call.

**Revisit when:** a tool cannot return structured results.

## <a id="d4"></a>📜 D4: Answer models forbid extra keys

**Chosen:** `extra="forbid"` on the three new models · **Where:** [`src/hscaffold/model/module/adoption/screen/answer/answer.py:18`](../../../src/hscaffold/model/module/adoption/screen/answer/answer.py#L18), [`src/hscaffold/model/module/adoption/inference/answer/answer.py:25`](../../../src/hscaffold/model/module/adoption/inference/answer/answer.py#L25), [`src/hscaffold/model/module/qa/persona/answer/answer.py:25`](../../../src/hscaffold/model/module/qa/persona/answer/answer.py#L25) · **Source:** plan (assumption), rule

| Option | For | Against |
| --- | --- | --- |
| ✅ Forbid extra keys | [`AGENT.md`](../../../AGENT.md) requires it of Pydantic models | Today the drawing and the inference tolerated extra keys; `status` alone is removed by the call ([`src/hscaffold/engine/orchestrator/run/agent/call/call.py:268-270`](../../../src/hscaffold/engine/orchestrator/run/agent/call/call.py#L268-L270)) |
| Ignore extra keys | Same tolerance as before | Breaks the model rule of [`AGENT.md`](../../../AGENT.md) |

**Trade-off:** Stricter answers, possibly one more attempt for a chatty tool.

**Revisit when:** real tools often add keys.

## <a id="d5"></a>📜 D5: The write check is the call's alone

**Chosen:** Drop the before and after record of the project; the call refuses a write · **Where:** [`src/hscaffold/module/adoption/screen/spec/agent/agent.py:149-151`](../../../src/hscaffold/module/adoption/screen/spec/agent/agent.py#L149-L151), [`src/hscaffold/module/adoption/inference/inference/inference.py:139-143`](../../../src/hscaffold/module/adoption/inference/inference/inference.py#L139-L143), [`src/hscaffold/engine/orchestrator/run/agent/call/call.py:424-425`](../../../src/hscaffold/engine/orchestrator/run/agent/call/call.py#L424-L425) · **Source:** plan, [`TICKET.md`](../../../docs/tickets/T9.21/TICKET.md)

| Option | For | Against |
| --- | --- | --- |
| ✅ The call's check | [`REQ-T06-23`](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md) criterion 8 asks it. Removes `InferenceRequest` and two errors nothing raises | The inference now surfaces `SEAgentWriteRefused` in place of `SEInferenceFolderChangedError`; the drawing keeps its message class through a guard |
| Keep the classes' own snapshots | Same messages as before | Two checks of one thing, and against criterion 3 of [`TICKET.md`](../../../docs/tickets/T9.21/TICKET.md) |

**Trade-off:** One check, at the price of a different message for the inference.

**Revisit when:** a caller needs the old inference message.

## <a id="d6"></a>📜 D6: A triage answer is also checked after the call

**Chosen:** `_checked` compares the candidate and the cited IDs, with no retry · **Where:** [`src/hscaffold/module/qa/verdict/triage/agent/agent.py:103-137`](../../../src/hscaffold/module/qa/verdict/triage/agent/agent.py#L103-L137), [`src/hscaffold/module/qa/verdict/triage/agent/agent.py:219`](../../../src/hscaffold/module/qa/verdict/triage/agent/agent.py#L219) · **Source:** plan (assumption), K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Check after the call | The call has no way to pass a validation context | A wrong candidate or unknown ID fails at once: the candidate becomes `triage-failed` |
| Validate inside the call | Such an answer would be retried | [`OneShotAgent._validated`](../../../src/hscaffold/engine/orchestrator/run/agent/call/call.py#L271-L272) takes no context, so the engine would change |

**Trade-off:** Fewer retries for two rare cases, no engine change.

**Revisit when:** the call accepts a validation context.

## <a id="d7"></a>📜 D7: Adoption builds the smallest configuration for the call

**Chosen:** A minimal `HarnessConfig` that lists the chosen tool, routed to its adapter · **Where:** [`src/hscaffold/module/adoption/inference/inference/inference.py:107-123`](../../../src/hscaffold/module/adoption/inference/inference/inference.py#L107-L123), [`src/hscaffold/module/adoption/inference/inference/inference.py:154`](../../../src/hscaffold/module/adoption/inference/inference/inference.py#L154) · **Source:** plan (assumption)

| Option | For | Against |
| --- | --- | --- |
| ✅ Build the configuration in `_harness` | Adoption has no harness.yaml yet, and the tool choice of UC-F2-05 is kept | The project name, git host and project-management tool are placeholders |
| Make the call accept no configuration | No placeholder values | It is an engine change outside the ticket's areas ([`TICKET.md`](../../../docs/tickets/T9.21/TICKET.md), assumption 2) |

**Trade-off:** Placeholder values that the call does not read for this use.

**Revisit when:** adoption writes a `harness.yaml` before the inference.

## <a id="d8"></a>📜 D8: The host of that configuration

**Chosen:** `GitHost.PLAIN` · **Where:** [`src/hscaffold/module/adoption/inference/inference/inference.py:117`](../../../src/hscaffold/module/adoption/inference/inference/inference.py#L117) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ `GitHost.PLAIN` | Claims no host features, and the call never reads the git section | None found |
| The literal `github` | Same as the test helper `a_routing` | [`test_neutrality.py`](../../../tests/module/adoption/scan/test_neutrality.py) refuses a registered adapter name as a string in adoption code |

**Trade-off:** None of note.

**Revisit when:** the call starts to read the git section.

## <a id="d9"></a>📜 D9: Where that configuration is built

**Chosen:** A private helper, `_harness`, using `model_validate` · **Where:** [`src/hscaffold/module/adoption/inference/inference/inference.py:107-123`](../../../src/hscaffold/module/adoption/inference/inference/inference.py#L107-L123) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Private helper | Keeps `infer` readable | One more method |
| Inline in `infer` | No extra method | Lengthens an already long method |
| Section models by hand | Typed construction | More imports for placeholder data |

**Trade-off:** One method for readability.

**Revisit when:** the configuration gains a second caller.

## <a id="d10"></a>📜 D10: Timeouts come from the agent kind

**Chosen:** The catalogue's 1800 s for each kind · **Where:** [`src/hscaffold/engine/orchestrator/run/agent/call/call.py:386`](../../../src/hscaffold/engine/orchestrator/run/agent/call/call.py#L386), [`src/hscaffold/conf/app.yaml:7483`](../../../src/hscaffold/conf/app.yaml#L7483), [`src/hscaffold/conf/app.yaml:7493`](../../../src/hscaffold/conf/app.yaml#L7493), [`src/hscaffold/model/module/adoption/inference/config/config.py:48`](../../../src/hscaffold/model/module/adoption/inference/config/config.py#L48) · **Source:** plan (assumption), reviewer follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ Kind catalogue timeout | No engine change | A configuration key is now read by nothing |
| Per-call timeout | Keeps the setting of the user | OneShotAgent offers no per-call timeout |

**Trade-off:** A silent setting until a follow-up removes it or wires it in.

**Revisit when:** someone sets `timeout_s` and expects it to apply.

## <a id="d11"></a>📜 D11: Callers route their test or given adapter through `AgentRouting`

**Chosen:** `drawing.py` and `flow.py` build an `AgentRouting` with the adapter under the kind's tool · **Where:** [`src/hscaffold/module/adoption/screen/spec/drawing/drawing.py:345-350`](../../../src/hscaffold/module/adoption/screen/spec/drawing/drawing.py#L345-L350), [`src/hscaffold/module/qa/persona/flow.py:124-132`](../../../src/hscaffold/module/qa/persona/flow.py#L124-L132) · **Source:** plan (assumption)

| Option | For | Against |
| --- | --- | --- |
| ✅ Route through `AgentRouting` | The smallest change [`TICKET.md`](../../../docs/tickets/T9.21/TICKET.md) assumption 2 allows; the constructors are unchanged | The configuration is routed once to find the tool and again to override it |
| Change the constructors | Callers could inject the routing | Wider change than the ticket's areas |

**Trade-off:** A little duplication for unchanged public constructors.

**Revisit when:** the runs are moved onto runnables with their own factories.

## <a id="d12"></a>📜 D12: `ScenarioCompilerAgent` and `TriageAgent` take an optional project

**Chosen:** The project defaults to their folder · **Where:** [`src/hscaffold/module/qa/scenario/agent/agent.py:61`](../../../src/hscaffold/module/qa/scenario/agent/agent.py#L61), [`src/hscaffold/module/qa/scenario/agent/agent.py:82`](../../../src/hscaffold/module/qa/scenario/agent/agent.py#L82), [`src/hscaffold/module/qa/verdict/triage/agent/agent.py:192-193`](../../../src/hscaffold/module/qa/verdict/triage/agent/agent.py#L192-L193) · **Source:** plan (assumption)

| Option | For | Against |
| --- | --- | --- |
| ✅ Optional `project` | `ScenarioRun`, `VerdictRun` and `TriageStep` keep their code | Without it, the call's journal and checks sit at the folder |
| Pass the root from the callers | One project root everywhere | Their callers do not know the root, so more files would change |

**Trade-off:** A fallback that is less precise than the project root.

**Revisit when:** a caller knows the root.

## <a id="d13"></a>📜 D13: Who drives the drawing tool choice

**Chosen:** `AgentRouting` picks the adapter of `screen-drawer` · **Where:** [`src/hscaffold/module/adoption/screen/spec/agent/agent.py:86-102`](../../../src/hscaffold/module/adoption/screen/spec/agent/agent.py#L86-L102) · **Source:** read from the diff, reviewer follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ Follow the routing | One routing rule for every kind, as [`REQ-T06-21`](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md) states | It may pick a tool of global scope, where it picked only project-scope tools |
| Keep the exclusion | Same behaviour as before | A second selection rule beside the routing |

**Trade-off:** A change of behaviour that the reviewer asks the person to confirm.

**Revisit when:** the person says the exclusion must stay.

## <a id="d14"></a>📜 D14: Messages that differ in edge cases

**Chosen:** Accept three different messages with the same exit codes · **Where:** [`src/hscaffold/module/adoption/inference/inference/inference.py:165-180`](../../../src/hscaffold/module/adoption/inference/inference/inference.py#L165-L180), [`src/hscaffold/module/adoption/screen/spec/agent/agent.py:137-142`](../../../src/hscaffold/module/adoption/screen/spec/agent/agent.py#L137-L142), [`src/hscaffold/module/adoption/inference/inference/inference.py:139-143`](../../../src/hscaffold/module/adoption/inference/inference/inference.py#L139-L143) · **Source:** plan, reviewer follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ Accept them | The call raises one error per case, so no extra parsing | A plain-text answer to the inference now skips with 'The run of X failed...' instead of 'not structured data'. A drawing run done with no structured result says 'did not finish' instead of 'answered no page'. An inference write shows the message of `SEAgentWriteRefused` instead of that of `SEInferenceFolderChangedError` |
| Keep the old messages | Acceptance criterion 4 of [`TICKET.md`](../../../docs/tickets/T9.21/TICKET.md) to the letter | The classes would have to tell the cases apart themselves |

**Trade-off:** Criterion 4 is met for exit codes; three edge-case messages moved, which the plan accepted.

**Revisit when:** a script or a user depends on one of these messages.

## <a id="d15"></a>📜 D15: Decorate the call with one guard per message (drawing)

**Chosen:** Four nested `AsyncCallGuard`s around `call.execute` · **Where:** [`src/hscaffold/module/adoption/screen/spec/agent/agent.py:131-151`](../../../src/hscaffold/module/adoption/screen/spec/agent/agent.py#L131-L151) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Four guards with disjoint types | Each message and exit code stays; no error handling in `draw`. The write guard passes no cause, so the call's own is kept | Four objects built per call |
| `try`/`except` in `draw` | Familiar form | [`REQ-T06-20`](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md) asks each class to keep the decorator that maps the errors |
| One guard with a generic message | Less code | Loses the specific messages |

**Trade-off:** Allocation per call for exact messages.

**Revisit when:** the guard learns to choose a cause from the error type.

## <a id="d16"></a>📜 D16: The inference maps each error, then words the skip reason

**Chosen:** Four guards in `infer`, each followed by its own `except` · **Where:** [`src/hscaffold/module/adoption/inference/inference/inference.py:159-177`](../../../src/hscaffold/module/adoption/inference/inference/inference.py#L159-L177) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Guards plus `except` | Explicit and matches the brief; other errors such as `SEAgentWriteRefused` pass unchanged | A long method |
| `except` on `SEAgent*` directly | Shorter | Leaves no inference error family, which [`REQ-T06-20`](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md) criterion 6 asks for |
| A table from error type to sentence | Compact | Not chosen; no reason recorded beyond explicitness |

**Trade-off:** Length for clarity.

**Revisit when:** a fifth error is added.

## <a id="d17"></a>📜 D17: How the inference decides to skip

**Chosen:** `call.answer is None`, after the `except` clauses set the reason · **Where:** [`src/hscaffold/module/adoption/inference/inference/inference.py:178-181`](../../../src/hscaffold/module/adoption/inference/inference/inference.py#L178-L181) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Test `call.answer` | One skip path, one warning, and it narrows the type for mypy | The reason has a fallback text for a case that should not occur |
| Return from each `except` | Direct | Four copies of the warning and return |
| Raise `SEInferenceRunFailedError` | Treats it as a failure | The step must skip, not fail |

**Trade-off:** A defensive fallback.

**Revisit when:** the call guarantees an answer on success.

## <a id="d18"></a>📜 D18: A drawing call with no answer

**Chosen:** Log at `ERROR` and raise the 'answered no page' error · **Where:** [`src/hscaffold/module/adoption/screen/spec/agent/agent.py:152-154`](../../../src/hscaffold/module/adoption/screen/spec/agent/agent.py#L152-L154) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Explicit check | Fails with a harness error and satisfies mypy | A branch that should be unreachable |
| `assert` | Short | Gives an `AssertionError`, and is removed with `-O` |
| Cast | No branch | Would fail later with an `AttributeError` |

**Trade-off:** A few lines of defence.

**Revisit when:** the call's return type is made non-optional.

## <a id="d19"></a>📜 D19: `_agent_body` receives the configuration

**Chosen:** The parameter replaces the adapter · **Where:** [`src/hscaffold/module/adoption/screen/spec/drawing/drawing.py:251-258`](../../../src/hscaffold/module/adoption/screen/spec/drawing/drawing.py#L251-L258) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Replace the parameter | No dead parameter; the constructor is unchanged | Touches a line the brief did not name |
| Add beside | Fewer edits | Leaves a dead parameter |
| Store on the object | Shorter signatures | State on the object for one method |

**Trade-off:** A slightly wider diff.

**Revisit when:** `ScreenDrawing` is reworked.

## <a id="d20"></a>📜 D20: Scenario guards are built in `ask` around `_call`

**Chosen:** Three `AsyncCallGuard` instances built per call · **Where:** [`src/hscaffold/module/qa/scenario/agent/agent.py:181-201`](../../../src/hscaffold/module/qa/scenario/agent/agent.py#L181-L201) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Built inside `ask` | The causes name the specification item, known only at run time | Rebuilt per call; each logs without the item ID |
| Decorator syntax | Built once | Cannot state the item in the cause |
| `try`/`except` | Familiar | Not the decorator form of [`REQ-T06-20`](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md) |

**Trade-off:** Per-call allocation for precise causes.

**Revisit when:** the guard can format a cause from the arguments.

## <a id="d21"></a>📜 D21: The scenario call sits in a private helper

**Chosen:** The factory and `execute()` in `_call` · **Where:** [`src/hscaffold/module/qa/scenario/agent/agent.py:92-124`](../../../src/hscaffold/module/qa/scenario/agent/agent.py#L92-L124) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Private helper | The guards cover the whole call, its closing step included | One more method |
| Closure in `ask` | Local | Nested functions are forbidden |
| Guard only `execute` | Less code | The closing step could raise the missing-tool error outside the mapping |

**Trade-off:** One method.

**Revisit when:** none foreseen.

## <a id="d22"></a>📜 D22: Triage guards are applied inline

**Chosen:** Two guards around `call.execute` · **Where:** [`src/hscaffold/module/qa/verdict/triage/agent/agent.py:199-215`](../../../src/hscaffold/module/qa/verdict/triage/agent/agent.py#L199-L215) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Inline guards | The cause names the candidate; messages are unchanged and no `except` is needed | Unusual `equipped(answered(call.execute))()` form |
| `try`/`except` | Familiar | Not the decorator form of [`REQ-T06-20`](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md) |
| Class-level decorator | Built once | Cannot name the candidate |

**Trade-off:** Readability for exact causes.

**Revisit when:** the guard can format a cause from the arguments.

## <a id="d23"></a>📜 D23: The post-call triage checks have their own method

**Chosen:** `_checked` · **Where:** [`src/hscaffold/module/qa/verdict/triage/agent/agent.py:103-137`](../../../src/hscaffold/module/qa/verdict/triage/agent/agent.py#L103-L137) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Private helper | `ask` holds only the call and its error mapping | One more method |
| Inline | One method | `ask` would mix mapping and checking |

**Trade-off:** One method.

**Revisit when:** the checks move into the answer model.

## <a id="d24"></a>📜 D24: The persona error maps through one guard

**Chosen:** `_answer` sets `attempts` in a `finally`; `draw` wraps it in one guard · **Where:** [`src/hscaffold/module/qa/persona/agent/agent.py:104-139`](../../../src/hscaffold/module/qa/persona/agent/agent.py#L104-L139), [`src/hscaffold/module/qa/persona/agent/agent.py:163-169`](../../../src/hscaffold/module/qa/persona/agent/agent.py#L163-L169) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ One guard | Both mapped errors give the same report | The policy is read to build the cause even on success |
| `try`/`except` in `draw` | No eager read | Not the decorator form of [`REQ-T06-20`](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md) |
| Two guards | Distinct causes | Two identical causes here |

**Trade-off:** A small eager read.

**Revisit when:** the two errors need different reports.

## <a id="d25"></a>📜 D25: The number of attempts in the persona report

**Chosen:** Read from `RetryPolicyFile` for `OneShotAgent.POLICY` · **Where:** [`src/hscaffold/module/qa/persona/agent/agent.py:94-102`](../../../src/hscaffold/module/qa/persona/agent/agent.py#L94-L102) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ From the policy | Follows the configuration, as the interface asks | May differ from the runs if the policy stops early |
| Attempts made | Exact | Not available when the cause is built, before the call |
| A constant | Simple | Goes stale when the policy changes |

**Trade-off:** Accuracy in a rare case.

**Revisit when:** the guard builds its cause after the failure.

## <a id="d26"></a>📜 D26: `PersonaAnswer` does not reuse `QaModel`

**Chosen:** A `BaseModel` that checks its own lists · **Where:** [`src/hscaffold/model/module/qa/persona/answer/answer.py:16-35`](../../../src/hscaffold/model/module/qa/persona/answer/answer.py#L16-L35) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ `BaseModel` | As the interface says; blank paths are dropped | Repeats list checking |
| `QaModel` | Reuse | `_texts` refuses blank strings, which this model must drop |

**Trade-off:** Some repetition.

**Revisit when:** another model needs the same drop-blank rule.

## <a id="d27"></a>📜 D27: Narrowing the `denied` items

**Chosen:** Keep the strings and compare the counts · **Where:** [`src/hscaffold/model/module/qa/persona/answer/answer.py:68-72`](../../../src/hscaffold/model/module/qa/persona/answer/answer.py#L68-L72) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Count comparison | mypy narrows without a cast or ignore | One extra local |
| `all` guard and cast | Reads more directly | Needs a cast or an ignore |

**Trade-off:** One variable.

**Revisit when:** mypy narrows through `all`.

## <a id="d28"></a>📜 D28: Persona error messages quote the refused value

**Chosen:** `!r`, as `PersonaDraw` does · **Where:** [`src/hscaffold/model/module/qa/persona/answer/answer.py:49-50`](../../../src/hscaffold/model/module/qa/persona/answer/answer.py#L49-L50), [`src/hscaffold/model/module/qa/persona/answer/answer.py:70-71`](../../../src/hscaffold/model/module/qa/persona/answer/answer.py#L70-L71) · **Source:** K11, reviewer follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ Quote with `!r` | Easier to diagnose | Contents can reach a traceback, though the call does not log them |
| Type name only | Nothing sensitive in the chain | Harder to diagnose |

**Trade-off:** Diagnosis over secrecy of messages that are not logged.

**Revisit when:** an exception chain reaches a log or a report.

## <a id="d29"></a>📜 D29: Refusing a bad drawing page

**Chosen:** One `isinstance` and blank check, one message · **Where:** [`src/hscaffold/model/module/adoption/screen/answer/answer.py:39-41`](../../../src/hscaffold/model/module/adoption/screen/answer/answer.py#L39-L41) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ One check | Short | Only the `repr` tells what was wrong |
| Separate branches | Clearer messages | More code for one outcome |

**Trade-off:** Brevity.

**Revisit when:** users report the message as unclear.

## <a id="d30"></a>📜 D30: What the inference answer accepts as a list

**Chosen:** Only a list or a tuple, returned as a list · **Where:** [`src/hscaffold/model/module/adoption/inference/answer/answer.py:47-50`](../../../src/hscaffold/model/module/adoption/inference/answer/answer.py#L47-L50) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Allow-list | Raises the model's own `SE` exception for every other value | Refuses sets and generators, which structured JSON never holds |
| Any iterable | More tolerant | Accepts values JSON cannot hold |
| Pydantic's check | No validator | No `SE` exception |

**Trade-off:** Strictness with no practical loss.

**Revisit when:** a non-JSON source feeds the model.

## <a id="d31"></a>📜 D31: Documenting the retry in the READMEs

**Chosen:** State the policy `agent.default`, two attempts, and quote the exact report · **Where:** [`src/hscaffold/module/qa/README.md:290-296`](../../../src/hscaffold/module/qa/README.md#L290-L296), [`src/hscaffold/module/qa/README.md:376-379`](../../../src/hscaffold/module/qa/README.md#L376-L379) · **Source:** K18, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Name the policy | Matches the call path in the code | Tied to the configuration value |
| Keep the old wording with a new outcome | Less editing | It describes a re-run that no longer exists |
| 'Retries once' | Survives a change of key | Cannot be checked against the code |

**Trade-off:** Upkeep for accuracy. The clause about other retried errors is a follow-up.

**Revisit when:** the policy changes.

## <a id="d32"></a>📜 D32: The adoption README's account of the inference retry

**Chosen:** The call's `agent.default` policy, two attempts · **Where:** [`src/hscaffold/module/adoption/README.md:670-675`](../../../src/hscaffold/module/adoption/README.md#L670-L675) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Name the policy | Matches the configuration that exists | Does not say which failures are retried, which the task did not verify |
| Keep `RETRIES=1` | No edit | False after the change |
| List the failures | Complete | Not verified by the task |

**Trade-off:** Less detail, nothing unverified.

**Revisit when:** the list is verified against [`the retried list`](../../../src/hscaffold/conf/app.yaml#L8482).

## <a id="d33"></a>📜 D33: The adoption READMEs drop the snapshot wording

**Chosen:** Describe the call's write refusal · **Where:** [`src/hscaffold/module/adoption/README.md:397-400`](../../../src/hscaffold/module/adoption/README.md#L397-L400), [`src/hscaffold/module/adoption/README.md:649-651`](../../../src/hscaffold/module/adoption/README.md#L649-L651), [`src/hscaffold/model/module/adoption/README.md:97`](../../../src/hscaffold/model/module/adoption/README.md#L97) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Describe the refusal | Follows the code | The digest remains only in the orchestrator's throwaway area, which the model README says |
| Keep the old wording | No edit | False after the change |

**Trade-off:** None of note.

**Revisit when:** the digest model moves (out of scope, see [`TICKET.md`](../../../docs/tickets/T9.21/TICKET.md)).

## <a id="d34"></a>📜 D34: How far the QA module README was edited

**Chosen:** A targeted edit of the three agents · **Where:** [`src/hscaffold/module/qa/README.md:89-91`](../../../src/hscaffold/module/qa/README.md#L89-L91), [`src/hscaffold/module/qa/README.md:370-379`](../../../src/hscaffold/module/qa/README.md#L370-L379), [`src/hscaffold/module/qa/README.md:488-489`](../../../src/hscaffold/module/qa/README.md#L488-L489) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Targeted edit | A 74 KB file stays stable and quick to review | Older wording remains, such as the Mermaid label and line 489 |
| Rewrite | Consistent | Large diff to review |
| Only the model entry | Smallest | Agent sections would be false |

**Trade-off:** Some leftover wording.

**Revisit when:** the module README is next rewritten.

## <a id="d35"></a>📜 D35: Where `PersonaAnswer` sits in the model README

**Chosen:** Step 0 of 'Personas and scenarios', with an overview row and a tree entry · **Where:** [`src/hscaffold/model/module/qa/README.md:48`](../../../src/hscaffold/model/module/qa/README.md#L48), [`src/hscaffold/model/module/qa/README.md:191-194`](../../../src/hscaffold/model/module/qa/README.md#L191-L194), [`src/hscaffold/model/module/qa/README.md:368`](../../../src/hscaffold/model/module/qa/README.md#L368) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Step 0 | Kept with the other persona models | Numbered 0 |
| New section | Clean numbering | Splits the persona models |
| Status callout only | Small | Not discoverable |

**Trade-off:** A numbering quirk, listed as a follow-up.

**Revisit when:** the steps are renumbered.

## <a id="d36"></a>📜 D36: Extra tests for `DrawingAnswer`

**Chosen:** Six model tests plus stripping, frozenness and the exception hierarchy · **Where:** [`tests/model/module/adoption/screen/answer/test_answer.py:37`](../../../tests/model/module/adoption/screen/answer/test_answer.py#L37), [`tests/model/module/adoption/screen/answer/test_answer.py:61-74`](../../../tests/model/module/adoption/screen/answer/test_answer.py#L61-L74) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Extra tests | Pin the frozen config and base classes the interface states | Three more tests |
| Six only | The minimum [`AGENT.md`](../../../AGENT.md) asks | Leaves frozen and the hierarchy unpinned |

**Trade-off:** A few lines.

**Revisit when:** none foreseen.

## <a id="d37"></a>📜 D37: Extra tests for `InferenceAnswer`

**Chosen:** Items untouched, empty list, tuple to list, frozen · **Where:** [`tests/model/module/adoption/inference/answer/test_answer.py:56-66`](../../../tests/model/module/adoption/inference/answer/test_answer.py#L56-L66) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Named tests | Each behaviour has a test | More lines |
| Fold in | Shorter | One failure hides which behaviour broke |
| Skip frozen | Shorter | The interface's frozen config is unpinned |

**Trade-off:** A few lines.

**Revisit when:** none foreseen.

## <a id="d38"></a>📜 D38: `PersonaAnswer` keeps to the six tests

**Chosen:** Tuple input and stripping folded into the six · **Where:** [`tests/model/module/qa/persona/answer/test_answer.py:20`](../../../tests/model/module/qa/persona/answer/test_answer.py#L20), [`tests/model/module/qa/persona/answer/test_answer.py:27`](../../../tests/model/module/qa/persona/answer/test_answer.py#L27) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Six tests | Matches the brief exactly | `frozen=True` is not tested |
| Separate tests | Pins every behaviour | Beyond the brief |

**Trade-off:** One untested setting.

**Revisit when:** the model is changed.

## <a id="d39"></a>📜 D39: The drawing tests list a tool only when needed

**Chosen:** `list_tool` adds `claude-code` only with a stand-in and a graphical interface · **Where:** [`tests/module/adoption/screen/spec/drawing/drawing/helpers.py:137-147`](../../../tests/module/adoption/screen/spec/drawing/drawing/helpers.py#L137-L147), [`tests/module/adoption/screen/spec/drawing/drawing/helpers.py:205-208`](../../../tests/module/adoption/screen/spec/drawing/drawing/helpers.py#L205-L208) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Conditional in `draw()` | Skeleton tests keep no adapter | Edits configuration during a test helper |
| Always list | Simple | Gives skeleton tests the real claude-code adapter |
| In `tool()` | Close to the stand-in | Changes file stamps taken before the call |

**Trade-off:** A helper with a side effect.

**Revisit when:** the drawing takes a routing.

## <a id="d40"></a>📜 D40: Redirecting home in the drawing tests

**Chosen:** An autouse fixture sets `HOME` and `USERPROFILE` under `tmp_path` · **Where:** [`tests/module/adoption/screen/spec/drawing/drawing/conftest.py:13-21`](../../../tests/module/adoption/screen/spec/drawing/drawing/conftest.py#L13-L21) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Environment fixture | The user's home stays untouched and constructors unchanged | Indirect |
| Real home | Nothing to set | Writes to the user's files |
| Constructor parameters | Explicit | Changes `ScreenDrawing` |

**Trade-off:** Indirection.

**Revisit when:** the constructors take the collaborators.

## <a id="d41"></a>📜 D41: Asserting two agent processes on a run not done

**Chosen:** The test counts exactly 2 · **Where:** [`tests/module/adoption/screen/spec/agent/test_agent.py:139`](../../../tests/module/adoption/screen/spec/agent/test_agent.py#L139) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Count runs | Proves the retries are the call's and the guard adds none | Tied to the policy value |
| Error only | Independent of the policy | Would not catch an extra loop |

**Trade-off:** Coupling to configuration.

**Revisit when:** the policy changes.

## <a id="d42"></a>📜 D42: Typing the `ai-tools` entries in a test

**Chosen:** `List[JsonValue]` · **Where:** [`tests/module/adoption/screen/spec/agent/test_agent.py:62`](../../../tests/module/adoption/screen/spec/agent/test_agent.py#L62) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ `List[JsonValue]` | Satisfies `List` invariance without a cast or suppression | Less precise |
| `cast()` | Precise type | A cast |
| `Sequence` or none | Short | Not chosen; no reason recorded |

**Trade-off:** Precision.

**Revisit when:** the config helper gets a typed model.

## <a id="d43"></a>📜 D43: Testing the inference timeout with a real process

**Chosen:** Patch `timeout_for` to 2 s and let the stand-in sleep · **Where:** [`tests/module/adoption/inference/inference/test_refusal.py:81-84`](../../../tests/module/adoption/inference/inference/test_refusal.py#L81-L84) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Patch and sleep | The whole timeout path is real | Patches an engine method, as no parameter exists and `AgentRequest` is frozen |
| Raising stand-in | No patch | Skips the real kill |
| Wait out 1800 s | No patch | Far too slow |

**Trade-off:** One patch.

**Revisit when:** the call takes a per-call timeout.

## <a id="d44"></a>📜 D44: A `wait-s` key in the existing stand-in

**Chosen:** Add the key to the plan of `StandInTool` · **Where:** [`tests/module/adoption/inference/fake/tool.py:49`](../../../tests/module/adoption/inference/fake/tool.py#L49), [`tests/module/adoption/inference/fake/tool.py:65-66`](../../../tests/module/adoption/inference/fake/tool.py#L65-L66) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Extend | No new file | Default key everywhere |
| Second class | Isolated | One more file in a folder capped at five |

**Trade-off:** One default key.

**Revisit when:** the stand-in grows more modes.

## <a id="d45"></a>📜 D45: Where the inference tests keep throttle, credit and journal

**Chosen:** One helper puts them under `tmp_path/state`; one test covers a given routing · **Where:** [`tests/module/adoption/inference/inference/helpers.py:64`](../../../tests/module/adoption/inference/inference/helpers.py#L64), [`tests/module/adoption/inference/inference/helpers.py:78`](../../../tests/module/adoption/inference/inference/helpers.py#L78), [`tests/module/adoption/inference/inference/test_proposal.py:33`](../../../tests/module/adoption/inference/inference/test_proposal.py#L33) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Helper plus one routing test | Exercises the default routing the inference builds | Only one test covers a given routing |
| Routing everywhere | Uniform | The default path would be untested |

**Trade-off:** Thin cover of one path.

**Revisit when:** callers start to pass a routing.

## <a id="d46"></a>📜 D46: One persona fake for every failure

**Chosen:** It parses its child's output into `AgentOutput.result`, with `UNREADABLE` and `writes` switches · **Where:** [`tests/module/qa/persona/fake/adapter.py:35`](../../../tests/module/qa/persona/fake/adapter.py#L35), [`tests/module/qa/persona/fake/adapter.py:63-68`](../../../tests/module/qa/persona/fake/adapter.py#L63-L68), [`tests/module/qa/persona/fake/adapter.py:108-114`](../../../tests/module/qa/persona/fake/adapter.py#L108-L114) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ One fake | Covers done, refused, no result, unreadable and write-refused runs through the real `OneShotAgent` | Test-only switches |
| Class per failure | Simple classes | Many files |
| Set result without parsing | Shorter | Unreadable output could not be tested |

**Trade-off:** Switches in test code.

**Revisit when:** the fake grows further.

## <a id="d47"></a>📜 D47: Persona tests drive real collaborators

**Chosen:** Real routing, throttle, credit and journal under `tmp_path`, on a folder outside Git · **Where:** [`tests/module/qa/persona/agent/test_agent.py:75-85`](../../../tests/module/qa/persona/agent/test_agent.py#L75-L85) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Real collaborators | Checks the real request, retry policy and write refusal | Slower |
| Factory double | Fast | Proves little about the call |
| Git project | Uses a real worktree | Repeats the engine's tests |

**Trade-off:** Speed.

**Revisit when:** the tests become too slow.

## <a id="d48"></a>📜 D48: Redirecting home in the persona flow tests

**Chosen:** An autouse fixture sets `HOME` and `USERPROFILE` · **Where:** [`tests/module/qa/persona/flow/conftest.py:44-50`](../../../tests/module/qa/persona/flow/conftest.py#L44-L50) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Fixture | The user's home stays untouched | Indirect |
| Default home | Nothing to set | Writes to the user's files |
| Constructor parameters | Explicit | Ruled out by the brief |

**Trade-off:** Indirection.

**Revisit when:** the flow takes the collaborators.

## <a id="d49"></a>📜 D49: One `an_agent()` helper for the scenario tests

**Chosen:** It passes the stand-in through `routing=` and puts everything under `tmp_path` · **Where:** [`tests/module/qa/scenario/agent/test_agent.py:73-91`](../../../tests/module/qa/scenario/agent/test_agent.py#L73-L91) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ One helper | One line of set-up per test | Dense helper |
| Fixtures | Composable | More code |
| Defaults | None | Would write under the user's home |

**Trade-off:** A dense helper.

**Revisit when:** tests need to vary one collaborator often.

## <a id="d50"></a>📜 D50: Provoking the pass-through errors for real

**Chosen:** A missing executable, an empty output and a script that writes · **Where:** [`tests/module/qa/scenario/agent/test_agent.py:43-45`](../../../tests/module/qa/scenario/agent/test_agent.py#L43-L45), [`tests/module/qa/scenario/agent/test_agent.py:195-214`](../../../tests/module/qa/scenario/agent/test_agent.py#L195-L214) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Real objects | No mocks | Depends on the engine's behaviour; no timeout case |
| Raising stand-in | Covers every error | Not real |
| No test | None | Pass-through unpinned |

**Trade-off:** One error type uncovered here.

**Revisit when:** the call takes a timeout parameter.

## <a id="d51"></a>📜 D51: A missing tool in the scenario tests

**Chosen:** `RecordingAdapter` takes an optional executable · **Where:** [`tests/module/qa/scenario/agent/stand_in_adapter.py:15-16`](../../../tests/module/qa/scenario/agent/stand_in_adapter.py#L15-L16) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Parameter | No new file | Slightly wider helper |
| Second class | Isolated | One more file |

**Trade-off:** None of note.

**Revisit when:** none foreseen.

## <a id="d52"></a>📜 D52: Checking nothing sensitive is logged (scenario)

**Chosen:** `caplog` at `DEBUG` with marker strings, for done and refused answers · **Where:** [`tests/module/qa/scenario/agent/test_agent.py:216-228`](../../../tests/module/qa/scenario/agent/test_agent.py#L216-L228) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ All loggers | An engine leak would also fail the test | Can fail for another module's change |
| Own logger | Stable | Misses engine leaks |

**Trade-off:** Broader coupling.

**Revisit when:** none foreseen.

## <a id="d53"></a>📜 D53: Triage tests use a run folder beside the collaborators

**Chosen:** `tmp_path/run`, with credit, throttle and journal under `tmp_path` · **Where:** [`tests/module/qa/verdict/triage/agent/test_agent.py:74-90`](../../../tests/module/qa/verdict/triage/agent/test_agent.py#L74-L90), [`tests/module/qa/verdict/triage/test_triage.py:61-74`](../../../tests/module/qa/verdict/triage/test_triage.py#L61-L74) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Separate folder | Nothing written to the user's home, and the read-only check does not see the call's own files | More set-up |
| Defaults | Shorter | Writes to the home |
| All inside | One folder | The write check would see the call's files |

**Trade-off:** Set-up lines.

**Revisit when:** none foreseen.

## <a id="d54"></a>📜 D54: Testing the triage errors that pass through

**Chosen:** `SEAgentUnavailable` and `SEAgentWriteRefused`, with `attempts` 1 · **Where:** [`tests/module/qa/verdict/triage/agent/test_agent.py:190`](../../../tests/module/qa/verdict/triage/agent/test_agent.py#L190), [`tests/module/qa/verdict/triage/agent/test_agent.py:196`](../../../tests/module/qa/verdict/triage/agent/test_agent.py#L196) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Two extra cases | Pins the pass-through and the count | Not exhaustive |
| Only listed | Less code | Pass-through unpinned |
| Timeout too | Complete | Needs a changed request catalogue, which the constructor does not accept |

**Trade-off:** Partial cover.

**Revisit when:** the constructor accepts a catalogue.

## <a id="d55"></a>📜 D55: Checking nothing sensitive is logged (triage)

**Chosen:** Marker strings in the evidence name and answer, at `DEBUG` · **Where:** [`tests/module/qa/verdict/triage/agent/test_agent.py:217`](../../../tests/module/qa/verdict/triage/agent/test_agent.py#L217) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Markers | Catch partial quoting, for accepted and refused answers | Only marked fields |
| Whole prompt | Simple | Misses a partial quote |
| Accepted only | Shorter | Misses the refusal path |

**Trade-off:** Partial cover.

**Revisit when:** the prompt gains new fields.

## <a id="d56"></a>📜 D56: Typing the unknown `spec-refs` override

**Chosen:** Bind it to a `Dict[str, JsonValue]` variable, then unpack into `a_bug` · **Where:** [`tests/module/qa/verdict/triage/agent/test_agent.py:178-179`](../../../tests/module/qa/verdict/triage/agent/test_agent.py#L178-L179) · **Source:** K08 (two reports; the code holds the variable)

| Option | For | Against |
| --- | --- | --- |
| ✅ Annotated variable | No suppression, helper unchanged | One line |
| Dict display `{**a_bug(), ...}` | Also needs no ignore | Bypasses the helper's `changes` parameter; not what the current file holds |
| Widen `a_bug` | No local variable | Loosens a helper signature |
| `type: ignore` | One line less | Suppresses the check |

**Trade-off:** One line.

**Revisit when:** none foreseen.

## 🧐 Assumptions behind the choices

None.
