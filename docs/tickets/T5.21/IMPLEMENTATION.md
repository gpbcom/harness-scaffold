# 🎫 T5.21: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Three lenses run at once, counted against `orchestrator.max-agents`, and give one merged list ([TICKET.md](TICKET.md), criterion 1; NFR-PERF-07 in [performance](../../specs/05-non-functional/performance.md#measure)).
- With the `default` pack one specifications reviewer runs and the T5.09 tests pass unchanged ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md); NFR-MAINT-10 in [maintainability](../../specs/05-non-functional/maintainability.md#measure)).
- The person's code review still comes before any commit or push ([BR-F5-07](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)).
- Layers only call downwards, data names are kebab-case, one class per file, at most five Python files per folder, folder names singular ([`AGENT.md`](../../../AGENT.md)).
- No file another running ticket holds: the README of `conf/` was held by T6.16 ([PLAN.md](PLAN.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the pack sets lenses | Optional `lenses` on the reviewer step | Allow it on any agent step | One more placement rule |
| [📜 D2](#d2) | Lens names in the prompts | Templates unchanged | Add a `lens` placeholder now | Every lens asks the same question |
| [📜 D3](#d3) | The default pack | Left unchanged | Write `lenses` in it | The default is implicit |
| [📜 D4](#d4) | Who sets a finding's lens | The engine | Trust the reviewer's answer | The reviewer's own label is lost |
| [📜 D5](#d5) | Where the enum lives | Pack model | Ticket review model | Module models import it from the engine models |
| [📜 D6](#d6) | Where the work lives | Two new classes | Grow `TicketReview` or `TicketRun` | Two more folders |
| [📜 D7](#d7) | Confirm rounds | Only lenses with open findings | Run every lens again | A fix may go unseen by another lens |
| [📜 D8](#d8) | Failing lens | Wait for all, raise the first | `asyncio.TaskGroup` | Tokens spent, one error reported |
| [📜 D9](#d9) | Agent limit | One semaphore per call | Semaphore on the instance | Two verdicts are not bounded together |
| [📜 D10](#d10) | Running one lens | An async helper | Nested coroutine or new class | A long parameter list |
| [📜 D11](#d11) | Duplicate findings | Keep them all | Remove duplicates | Possible repeated fixes |
| [📜 D12](#d12) | Unknown lens in a confirm round | First lens | Drop the finding | Fails on an empty lens list |
| [📜 D13](#d13) | Order of a confirm round | `dict.fromkeys` | Sort or two loops | A repeated lens is paired once |
| [📜 D14](#d14) | Type of a finding's lens | Stays a string | Make it `ReviewLens` | Unknown values are possible |
| [📜 D15](#d15) | Progress events | None new | Record the lenses | Lenses only in logs |
| [📜 D16](#d16) | Empty lenses in a dump | Left out | Always dumped | One serialiser more |
| [📜 D17](#d17) | Misplaced-lenses check | Separate condition | Extend `AGENT_FIELDS` | A second check |
| [📜 D18](#d18) | When lenses are read | Before the first event | Inside `_ask` | One more configuration read |
| [📜 D19](#d19) | How `_ask` gets them | Parameter | Instance attribute | One more argument |
| [📜 D20](#d20) | Logging the lenses in the review | One `INFO` line | Per round | Not the subset that runs |
| [📜 D21](#d21) | Logging the lens in the reviewer | A new `DEBUG` line and lens in messages | Change `INFO` only | One more line |
| [📜 D22](#d22) | Finding the review step | `next()` then one branch | Loop with early return | A few more lines |
| [📜 D23](#d23) | Serialiser docstring type | `Callable` | Full pydantic name | Less precise |
| [📜 D24](#d24) | Test of the bad-value message | Whole first sentence and values | Prefix only | Brittle to rewording |
| [📜 D25](#d25) | Misplaced-lenses cases | Built from the enums | Hand-written list | Less explicit |
| [📜 D26](#d26) | Importing the new enum in tests | Module import | By name | Less usual style |
| [📜 D27](#d27) | Other lenses in agent tests | Parametrised strings | Enum members | Values written out |
| [📜 D28](#d28) | Pack with no review step | Tested | Skipped | Relies on the model accepting it |
| [📜 D29](#d29) | Test packs | Derived from the shipped pack | Hand-written | Tied to the step `review` |
| [📜 D30](#d30) | Typing the dumped pack | `isinstance` checks | `cast` or `TypeAdapter` | Two lines per test |
| [📜 D31](#d31) | Proving error order | Per-lens delays | Equal sleeps | One more attribute |
| [📜 D32](#d32) | Shared record of the panel stand-in | On the first stand-in | Record class | Unused attributes on siblings |
| [📜 D33](#d33) | Panel test configuration | Copy of `a_config()` | Sample repository | Depends on another folder |
| [📜 D34](#d34) | Stand-in script types | `Mapping` and `Sequence` | `Dict` and `List` | Departs from the brief |
| [📜 D35](#d35) | Siblings of the review stand-in | One script and tally | Barrier or timestamps | A short sleep |
| [📜 D36](#d36) | Comparing concurrent results | Sorted | Assert the order | Order changes unseen there |
| [📜 D37](#d37) | The review test builder | Lenses or a choice | A second builder | A `Union` argument |
| [📜 D38](#d38) | Place of the choice stand-in | Its own folder | Flat or renamed | One more level |
| [📜 D39](#d39) | Place of the review tests | A `lensed/` sub-folder | The existing folder | One more level |

## <a id="d1"></a>📜 D1: Where the pack sets the lenses

**Chosen:** an optional kebab-case `lenses` key, only on a `run-agent` step of the `reviewer` agent · **Where:** [`src/hscaffold/model/engine/orchestrator/pack/step/step.py:408`](../../../src/hscaffold/model/engine/orchestrator/pack/step/step.py#L408) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Reviewer step only | A lens means nothing elsewhere, so a mistake is refused ([D43](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)) | One more placement rule |
| Any step that runs an agent | Same rule as the other agent fields | A lens on an implementer step would be silently ignored |

**Trade-off:** a dedicated check in exchange for refusing a meaningless key. The key's name and format are not stated by the specifications ([TICKET.md](TICKET.md), assumptions).

**Revisit when:** the specifications name the key or give lenses to another agent kind.

## <a id="d2"></a>📜 D2: Naming the lens in the prompts

**Chosen:** the templates and the five placeholder values stay as they are · **Where:** [`src/hscaffold/module/ticket/review/agent/agent.py:125`](../../../src/hscaffold/module/ticket/review/agent/agent.py#L125) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Unchanged templates | No file held by T6.16 is touched, and the T5.09 test of the five keys passes | Every lens is told it reviews through `specifications` ([`src/hscaffold/conf/templates/ticket/review/full.md:5`](../../../src/hscaffold/conf/templates/ticket/review/full.md#L5)) |
| A `lens` placeholder now | Each reviewer would look through its own lens | Needs the README of `conf/`, so the ticket would wait for T6.16 |

**Trade-off:** several lenses currently give the same specifications review under different labels. The plan put this to the person, who approved it.

**Revisit when:** T6.16 releases the README of `conf/` (first follow-up).

## <a id="d3"></a>📜 D3: The default pack

**Chosen:** the shipped pack in [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml) is not changed; no key means the specifications lens · **Where:** [`src/hscaffold/model/engine/orchestrator/pack/step/step.py:441`](../../../src/hscaffold/model/engine/orchestrator/pack/step/step.py#L441) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ No key, default in the model | T5.15 round-trip and parity tests pass unchanged; a project's own pack without the key keeps today's review ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)) | The default is not visible in the data |
| `lenses: [specifications]` in the pack | The data states the default | Changes `conf/`, which needs the README held by T6.16, and the model still needs a default for other packs |

**Trade-off:** an implicit default in code.

**Revisit when:** the `quick` and `thorough` packs of T5.18 list their lenses.

## <a id="d4"></a>📜 D4: Who sets a finding's lens

**Chosen:** the engine overwrites it with the lens of the reviewer · **Where:** [`src/hscaffold/module/ticket/review/panel/panel.py:178`](../../../src/hscaffold/module/ticket/review/panel/panel.py#L178) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ The engine | Every finding names a known lens, so a confirm round can route it; the templates still ask for `specifications` (D2) | A label the reviewer chose is lost |
| Keep the answer's lens | No copy | With today's templates every finding would say `specifications` |

**Trade-off:** the reviewer has no say on the lens.

**Revisit when:** one reviewer is ever asked to cover several lenses.

## <a id="d5"></a>📜 D5: Where `ReviewLens` lives

**Chosen:** beside `StepKind` in the pack model · **Where:** [`src/hscaffold/model/engine/orchestrator/pack/enums.py:8`](../../../src/hscaffold/model/engine/orchestrator/pack/enums.py#L8) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ `model/engine` | The pack sets the lenses, and `model/engine` never imports `model/module` (D54) | The review's module code imports from the engine's models |
| `model/module/ticket/review` | Near the findings | The pack model would import a layer above it |

**Trade-off:** the enum sits with the pack, not with the review.

**Revisit when:** not expected while the pack is the source of the lenses.

## <a id="d6"></a>📜 D6: Where the choice and the fan-out live

**Chosen:** `ReviewLensChoice` and `ReviewPanel`, built by `TicketReview`; `TicketRun` is untouched · **Where:** [`src/hscaffold/module/ticket/review/review.py:87`](../../../src/hscaffold/module/ticket/review/review.py#L87) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Two classes, in `choice/` and `panel/` | Each tested alone; the flow of `TicketReview` barely changes | Two folders; the folder could not be named `lens`, which `folder-names` reads as a plural |
| Methods of `TicketReview`, or lenses passed in by `TicketRun` | No new class | A larger review class, or a change to `TicketRun` and its tests |

**Trade-off:** more classes for smaller ones.

**Revisit when:** another command needs the panel or the choice.

## <a id="d7"></a>📜 D7: Which lenses run a confirm round

**Chosen:** only those with an open blocking finding, each given its own · **Where:** [`src/hscaffold/module/ticket/review/panel/panel.py:101`](../../../src/hscaffold/module/ticket/review/panel/panel.py#L101) · **Source:** plan, ticket assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Owners only | A confirm round only confirms ([TKT-12](../../harness/rules/tkt-12.md)); fewer agents | A fix that breaks something another lens judges is not looked at again |
| Every lens | Would see such a break | Reopens the full review |

**Trade-off:** the narrower, most conservative reading (TKT-8). The specifications do not say.

**Revisit when:** the specifications say which reviewers confirm.

## <a id="d8"></a>📜 D8: What happens when a lens fails

**Chosen:** `gather(return_exceptions=True)`, then the first `BaseException` in assignment order is logged and raised unchanged · **Where:** [`src/hscaffold/module/ticket/review/panel/panel.py:163-177`](../../../src/hscaffold/module/ticket/review/panel/panel.py#L163-L177) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Wait for all | The caller gets the same exception types as before; a predictable error | Other lenses spend their tokens; only one error is reported |
| `asyncio.TaskGroup` | Cancels the other lenses at once | Wraps errors in an `ExceptionGroup` |
| Check only `Exception` | Simpler to read | A captured cancellation would be treated as an answer |

**Trade-off:** tokens for a stable error.

**Revisit when:** reviewer cost makes early cancellation worth it.

## <a id="d9"></a>📜 D9: How the agent limit is held

**Chosen:** one `asyncio.Semaphore` per `verdict` call · **Where:** [`src/hscaffold/module/ticket/review/panel/panel.py:162`](../../../src/hscaffold/module/ticket/review/panel/panel.py#L162) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Per call | The limit is read from the configuration of each call | Two verdicts at once are not bounded together |
| On the instance, made in `__init__` | Bounds every verdict of one panel | The configuration is not known at construction |

**Trade-off:** the limit holds per review, not across tickets.

**Revisit when:** tickets share one global agent limit (NFR-PERF-07, fourth follow-up).

## <a id="d10"></a>📜 D10: Running one lens under the limit

**Chosen:** an async internal helper, `_review` · **Where:** [`src/hscaffold/module/ticket/review/panel/panel.py:43`](../../../src/hscaffold/module/ticket/review/panel/panel.py#L43) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Helper method | The slot is held for exactly one reviewer call | A long parameter list |
| Nested coroutine in `verdict` | Closes over the arguments | [`AGENT.md`](../../../AGENT.md) forbids it, as the worker read it |
| A class for one lens run | Holds the arguments | A second file for a few lines |

**Trade-off:** parameters for a flat class.

**Revisit when:** the run of one lens gains steps of its own.

## <a id="d11"></a>📜 D11: Two lenses reporting the same problem

**Chosen:** keep every finding with its lens · **Where:** [`src/hscaffold/module/ticket/review/panel/panel.py:178`](../../../src/hscaffold/module/ticket/review/panel/panel.py#L178) · **Source:** ticket assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Keep all | Nothing is lost, and each lens can confirm its own | The fixer may see one problem twice |
| Remove duplicates | A shorter list | Needs a rule of sameness that no page gives |

**Trade-off:** possible repetition.

**Revisit when:** the specifications say how to treat duplicates.

## <a id="d12"></a>📜 D12: A saved finding with an unknown lens

**Chosen:** the first lens of the pack confirms it · **Where:** [`src/hscaffold/module/ticket/review/panel/panel.py:105`](../../../src/hscaffold/module/ticket/review/panel/panel.py#L105) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ First lens | No blocking finding is ever dropped | Indexes `lenses[0]`, so an empty list would fail |
| Drop it | No fallback needed | A blocking finding would vanish unconfirmed |

**Trade-off:** the method assumes a non-empty list, which `review_lenses` guarantees for its caller.

**Revisit when:** another caller passes lenses (third follow-up).

## <a id="d13"></a>📜 D13: Ordering the lenses of a confirm round

**Chosen:** `dict.fromkeys` over the given lenses then every `ReviewLens` · **Where:** [`src/hscaffold/module/ticket/review/panel/panel.py:107-108`](../../../src/hscaffold/module/ticket/review/panel/panel.py#L107-L108) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ `dict.fromkeys` | One line keeps both orders | A lens given twice is paired once, while a full review follows the list as given |
| Sort with an index key | Explicit order | More code |
| Two loops | Easy to follow | More code |

**Trade-off:** brevity; a pack cannot give a lens twice anyway.

**Revisit when:** the order starts to matter beyond the merge.

## <a id="d14"></a>📜 D14: The type of a finding's lens

**Chosen:** `ReviewFinding.lens` stays a free string · **Where:** [`src/hscaffold/model/module/ticket/review/finding/finding.py:50`](../../../src/hscaffold/model/module/ticket/review/finding/finding.py#L50) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ String | The T5.09 model and its saved records are unchanged | An unknown value is possible (D12) |
| `ReviewLens` | Refuses unknown values | Changes the T5.09 model, and an old record could be refused |

**Trade-off:** looser typing for compatibility.

**Revisit when:** the record format is versioned or changed.

## <a id="d15"></a>📜 D15: Progress events for the lenses

**Chosen:** no new event; lenses are only logged · **Where:** [`src/hscaffold/module/ticket/review/review.py:162`](../../../src/hscaffold/module/ticket/review/review.py#L162) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ No event | The T5.09 tests of events pass unchanged | The progress file does not say which lenses ran |
| Record the lenses | Visible to the person | Changes today's events under the `default` pack (NFR-MAINT-10) |

**Trade-off:** less visibility. The record still names each finding's lens.

**Revisit when:** the progress states of a ticket include the lenses.

## <a id="d16"></a>📜 D16: An empty `lenses` in a dump

**Chosen:** a wrap serialiser leaves it out · **Where:** [`src/hscaffold/model/engine/orchestrator/pack/step/step.py:416-429`](../../../src/hscaffold/model/engine/orchestrator/pack/step/step.py#L416-L429) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Leave it out | The T5.15 round trip, which compares the whole dump, passes unchanged | One more serialiser |
| Always dump it | No code | Every dumped step gains `lenses: []` |

**Trade-off:** code for an unchanged output.

**Revisit when:** dumps are no longer compared as a whole.

## <a id="d17"></a>📜 D17: The misplaced-lenses check

**Chosen:** a separate condition after the `AGENT_FIELDS` loop · **Where:** [`src/hscaffold/model/engine/orchestrator/pack/step/step.py:408`](../../../src/hscaffold/model/engine/orchestrator/pack/step/step.py#L408) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Separate | `AGENT_FIELDS` and its messages stay; one message covers the wrong kind and the wrong agent | Two checks of a similar shape |
| Add to `AGENT_FIELDS` plus a reviewer check | One list of agent fields | Two messages for one mistake, and the brief asked to keep the list |

**Trade-off:** a small repetition.

**Revisit when:** another field is limited to one agent kind.

## <a id="d18"></a>📜 D18: When the review reads the lenses

**Chosen:** after the saved record, before the review event, once per review · **Where:** [`src/hscaffold/module/ticket/review/review.py:161`](../../../src/hscaffold/module/ticket/review/review.py#L161) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Before the event | A broken pack or refused configuration stops before any event is written | `harness()` is called once more than the number of asks |
| Just before the first ask | Closer to its use | The event is already written when it fails |
| In `_ask` each round | No parameter | Breaks the once-per-review rule of the brief |

**Trade-off:** one extra configuration read.

**Revisit when:** reading the configuration becomes costly.

## <a id="d19"></a>📜 D19: How `_ask` gets the lenses

**Chosen:** a parameter · **Where:** [`src/hscaffold/module/ticket/review/review.py:114`](../../../src/hscaffold/module/ticket/review/review.py#L114) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Parameter | No state left between two calls of `review` | One more argument |
| Instance attribute | Shorter signature | State set by one method and read by another |

**Trade-off:** a longer signature.

**Revisit when:** `_ask` needs more per-review values.

## <a id="d20"></a>📜 D20: Logging the lenses in the review

**Chosen:** one `INFO` line in `review` · **Where:** [`src/hscaffold/module/ticket/review/review.py:162`](../../../src/hscaffold/module/ticket/review/review.py#L162) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Once | Says what the review is configured with | Not the subset of a confirm round, which the panel logs at `DEBUG` |
| On the line of `_ask` | Per round | Would still list the configured lenses, not the running ones |
| Rely on the choice and panel logs | No extra line | The review's own trace would not say them |

**Trade-off:** one line that does not follow confirm rounds.

**Revisit when:** the running subset is needed at `INFO`.

## <a id="d21"></a>📜 D21: Logging the lens in the reviewer

**Chosen:** a new `DEBUG` line before the first attempt, and the lens in the info, warning and error messages · **Where:** [`src/hscaffold/module/ticket/review/agent/agent.py:161`](../../../src/hscaffold/module/ticket/review/agent/agent.py#L161) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ New line and all messages | Every outcome of a parallel review is traced to its lens | One more line per review |
| Only the info message | Smaller change | A failure could not be traced to a lens |
| Lens in the `DEBUG` line of `_template` | No new line | That line is about the template |

**Trade-off:** slightly more log.

**Revisit when:** not expected.

## <a id="d22"></a>📜 D22: Finding the review step

**Chosen:** `next()` over the steps, then one branch with a `DEBUG` line each, one `INFO`, one return · **Where:** [`src/hscaffold/module/ticket/review/choice/choice.py:58-66`](../../../src/hscaffold/module/ticket/review/choice/choice.py#L58-L66) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ `next()` and a branch | The log says whether a review step was found and which | A few more lines |
| Loop with early return | Plain | Two exits to log |
| Conditional expression | Shortest | One log line that cannot say which case |

**Trade-off:** lines for a clearer log. Only the first reviewer step counts.

**Revisit when:** a pack has several reviewer steps with different lenses.

## <a id="d23"></a>📜 D23: The serialiser's argument type in its docstring

**Chosen:** `handler (Callable)`, the signature keeps `SerializerFunctionWrapHandler` · **Where:** [`src/hscaffold/model/engine/orchestrator/pack/step/step.py:421`](../../../src/hscaffold/model/engine/orchestrator/pack/step/step.py#L421) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ `Callable` | Matches the other wrap serialisers of the core configuration model | Less precise than the annotation |
| The type name in double backticks | Precise | Differs from those serialisers |
| The full pydantic name | Precise | Fails `british-english` on "Serializer" |

**Trade-off:** precision in the docstring only.

**Revisit when:** the scanner accepts library type names.

## <a id="d24"></a>📜 D24: Testing the bad-value message

**Chosen:** the first sentence with the value, then the five values in order · **Where:** [`tests/model/engine/orchestrator/pack/step/test_lens.py:62`](../../../tests/model/engine/orchestrator/pack/step/test_lens.py#L62) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Full check | Pins the interface's message | Any rewording breaks it |
| Prefix only | Robust | Would miss a wrong list of values |

**Trade-off:** brittleness for a pinned contract.

**Revisit when:** the message changes on purpose.

## <a id="d25"></a>📜 D25: The misplaced-lenses cases

**Chosen:** built from `StepKind` and `AgentKind` · **Where:** [`tests/model/engine/orchestrator/pack/step/test_lens.py:85`](../../../tests/model/engine/orchestrator/pack/step/test_lens.py#L85) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ From the enums | A kind added later is covered | Cases are less explicit to read |
| Hand-written list | Readable | Covers only a few |

**Trade-off:** readability for coverage.

**Revisit when:** a new kind is allowed to hold lenses.

## <a id="d26"></a>📜 D26: Importing the new enum in the agent tests

**Chosen:** import the `enums` module and write `enums.ReviewLens` · **Where:** [`tests/module/ticket/review/agent/test_lens.py:10`](../../../tests/module/ticket/review/agent/test_lens.py#L10) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Module import | Tests written first are collected and fail one by one (TKT-4) | Less direct than the usual import |
| Import by name | The usual style | The whole file fails at collection until the enum exists |

**Trade-off:** style; it can be changed now that the enum exists.

**Revisit when:** the file is next edited.

## <a id="d27"></a>📜 D27: The non-default lenses in the agent tests

**Chosen:** parametrise by string value and build the member in the test · **Where:** [`tests/module/ticket/review/agent/test_lens.py:23-25`](../../../tests/module/ticket/review/agent/test_lens.py#L23-L25) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Strings | Covers every other lens without the enum at collection | The values are written out |
| Enum members | Follows the enum | Needs it at collection |
| One other lens only | Short | Covers less |

**Trade-off:** a list to keep in step.

**Revisit when:** a lens is added.

## <a id="d28"></a>📜 D28: The pack with no review step

**Chosen:** test it by dropping the reviewer step from the dumped default pack · **Where:** [`tests/module/ticket/review/choice/test_choice.py:57`](../../../tests/module/ticket/review/choice/test_choice.py#L57) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Test it | The fallback of the choice is covered | Relies on the pack model accepting a pack with no review step |
| Skip, as the brief allowed if no such pack is valid | No reliance | The fallback goes untested |

**Trade-off:** coupling to the pack's order rules.

**Revisit when:** the pack model starts requiring a review step.

## <a id="d29"></a>📜 D29: Building the test packs

**Chosen:** dump the shipped default pack, change it and write it under `tmp_path` · **Where:** [`tests/module/ticket/review/choice/test_choice.py:23-32`](../../../tests/module/ticket/review/choice/test_choice.py#L23-L32) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ From the shipped pack | Stays valid as the schema changes | Depends on a step named `review` |
| A small hand-written pack | Self-contained | Breaks when the schema changes |

**Trade-off:** a dependency on the shipped data.

**Revisit when:** the shipped pack renames its steps.

## <a id="d30"></a>📜 D30: Typing the dumped pack

**Chosen:** `Dict[str, JsonValue]`, narrowed with `isinstance` · **Where:** [`tests/module/ticket/review/choice/test_choice.py:42-43`](../../../tests/module/ticket/review/choice/test_choice.py#L42-L43) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ `isinstance` | Real checks at run time, pack edited in place | Two more lines per test |
| `typing.cast` | Short | Checks nothing |
| pydantic `TypeAdapter` | Validates | Adds a copy and write-back step |

**Trade-off:** verbosity for real checks.

**Revisit when:** many more tests edit packs.

## <a id="d31"></a>📜 D31: Proving which error wins

**Chosen:** a per-lens `delays_s` map, the first assigned lens failing last · **Where:** [`tests/module/ticket/review/panel/panel/test_verdict.py:88`](../../../tests/module/ticket/review/panel/panel/test_verdict.py#L88), [`tests/module/ticket/review/panel/panel/stand_in_lens_reviewer.py:63`](../../../tests/module/ticket/review/panel/panel/stand_in_lens_reviewer.py#L63) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Per-lens delays | Tells assignment order from completion order | One more attribute on the stand-in |
| The same sleep for all | Simpler | An implementation raising the first to fail would also pass |

**Trade-off:** a little stand-in code.

**Revisit when:** not expected.

## <a id="d32"></a>📜 D32: The shared record of the panel stand-in

**Chosen:** plain attributes on the first stand-in, written by its siblings · **Where:** [`tests/module/ticket/review/panel/panel/stand_in_lens_reviewer.py:40`](../../../tests/module/ticket/review/panel/panel/stand_in_lens_reviewer.py#L40) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ On the first stand-in | The folder stays at five files | Siblings carry unused attributes |
| A record class | Cleaner | A sixth Python file, over the folder limit |

**Trade-off:** tidiness for the limit.

**Revisit when:** the folder is split anyway.

## <a id="d33"></a>📜 D33: The configuration of the panel tests

**Chosen:** `a_config()` of the run tests' helpers with `model_copy` · **Where:** [`tests/module/ticket/review/panel/panel/helpers.py:21-24`](../../../tests/module/ticket/review/panel/panel/helpers.py#L21-L24) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Copy of `a_config()` | No files written, faster | Depends on another test folder's helper |
| Build a sample repository and load its configuration file | Self-contained | Slower and writes files |

**Trade-off:** a cross-folder dependency.

**Revisit when:** that helper changes shape.

## <a id="d34"></a>📜 D34: Typing the stand-in scripts

**Chosen:** `Mapping` in the panel stand-in, `Mapping` of `Sequence` in the review stand-in, which copies the script into its own lists · **Where:** [`tests/module/ticket/review/panel/panel/stand_in_lens_reviewer.py:34`](../../../tests/module/ticket/review/panel/panel/stand_in_lens_reviewer.py#L34), [`tests/module/ticket/review/review/lensed/stand_in_lens_agent.py:33`](../../../tests/module/ticket/review/review/lensed/stand_in_lens_agent.py#L33), [`tests/module/ticket/review/review/lensed/helpers.py:34`](../../../tests/module/ticket/review/review/lensed/helpers.py#L34) · **Source:** K04, K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Covariant types | Callers pass plain lists with no annotation; one signature change covers them | Departs from the brief's `Dict` spelling; the script is copied before being consumed |
| Annotate each script in the tests, or `cast` or `type: ignore` | Keeps `Dict` | Repeated annotations or silenced checks |
| `Mapping` with a `List` value | Smaller change | Still rejected, as `List` is invariant |

**Trade-off:** test-only typing, with no change at run time.

**Revisit when:** not expected.

## <a id="d35"></a>📜 D35: How sibling stand-ins share their state

**Chosen:** one script, one call record and one running and peak tally, with a 0.02 s pause per review; every sibling pops from the record holder's copy · **Where:** [`tests/module/ticket/review/review/lensed/stand_in_lens_agent.py:59-64`](../../../tests/module/ticket/review/review/lensed/stand_in_lens_agent.py#L59-L64) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Shared record and short sleep | A plain assertion on the peak | A short sleep; each sibling builds a copy it never reads |
| `asyncio.Barrier` sized to the lenses | No sleep | Would hang rather than fail if reviews ran one after the other |
| Start and end timestamps | No shared tally | Depends more on timing |

**Trade-off:** a few milliseconds per test.

**Revisit when:** these tests prove flaky.

## <a id="d36"></a>📜 D36: Comparing concurrent calls and findings

**Chosen:** sort by text or lens before comparing; the merge order is asserted on the record · **Where:** [`tests/module/ticket/review/review/lensed/helpers.py:45`](../../../tests/module/ticket/review/review/lensed/helpers.py#L45) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Sorted | Does not fix a scheduling order the interface does not promise | These tests would not catch a change of order |
| Assert the order | Stricter | Constrains what is left open |

**Trade-off:** looser assertions here; [`tests/module/ticket/review/panel/panel/test_verdict.py:27`](../../../tests/module/ticket/review/panel/panel/test_verdict.py#L27) pins the merge order of the panel.

**Revisit when:** an order between lenses is promised.

## <a id="d37"></a>📜 D37: The builder of the lensed review tests

**Chosen:** `a_lensed_review` takes a list of lenses or a `ReviewLensChoice` · **Where:** [`tests/module/ticket/review/review/lensed/helpers.py:40`](../../../tests/module/ticket/review/review/lensed/helpers.py#L40) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Either | One builder also serves the real default pack | A `Union` argument |
| Build `TicketReview` by hand in the default-pack test | Simple builder | Repeats the set-up |
| A second builder | Clear types | Duplicate code |

**Trade-off:** a wider argument.

**Revisit when:** the two uses diverge.

## <a id="d38"></a>📜 D38: Where the choice stand-in goes

**Chosen:** its own folder, `lensed/choice/`, keeping the class and file names of the brief · **Where:** [`tests/module/ticket/review/review/lensed/choice/stand_in_lens_choice.py:12`](../../../tests/module/ticket/review/review/lensed/choice/stand_in_lens_choice.py#L12) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Own entity folder | `one-class-per-entity` passes with no exemption | One more level for one file |
| Beside the stand-in reviewer | The brief's flat path | Fails the convention rule |
| Rename or merge the stand-ins | Stays flat | Changes a pinned name only to pass a scanner, or merges subclasses of two different bases |

**Trade-off:** depth for unchanged names and scanners.

**Revisit when:** not expected.

## <a id="d39"></a>📜 D39: Where the new review tests go

**Chosen:** `tests/module/ticket/review/review/lensed/` · **Where:** [`tests/module/ticket/review/review/lensed/test_full.py`](../../../tests/module/ticket/review/review/lensed/test_full.py) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Sub-folder | The parent is already at five Python files | One more level |
| The existing folder | Beside the T5.09 tests | Breaks `files-per-folder` |

**Trade-off:** depth for the limit.

**Revisit when:** the review tests are reorganised.

## 🧐 Assumptions behind the choices

- `lenses` is an optional kebab-case key of the review step, limited to the five named lenses, absent meaning the specifications lens: supports [D1](#d1), [D3](#d3).
- A confirm round runs one reviewer per lens that has an open blocking finding: supports [D7](#d7).
- Every finding is kept with its own lens, duplicates included: supports [D11](#d11).
- A confirm finding with an unknown lens goes to `lenses[0]`: supports [D12](#d12).
- Lenses are read once per review, before the first event: supports [D18](#d18).
- `StandInLensChoice` in `lensed/choice/`: supports [D38](#d38).
- Per-lens `delays_s` on the stand-in: supports [D31](#d31).
- `Mapping` and `Sequence` in the stand-ins' signatures: supports [D34](#d34).
