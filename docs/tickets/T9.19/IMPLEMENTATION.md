# 🎫 T9.19: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- One engine path for every one-off agent call, with a typed answer and its own errors ([D59](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md), [REQ-T06-20](../../specs/03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md), [acceptance criteria 1 to 6](TICKET.md)).
- Credit share, throttle slot, journal line and cost for every call, the cost never estimated ([REQ-T06-22](../../specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md), [acceptance criteria 7 to 13](TICKET.md)).
- No brief, prompt, answer or credential in a log or a journal ([REQ-T08-03](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md), [security](../../specs/05-non-functional/security.md#measure)).
- Temporary areas removed even on failure, and a failure never silent ([reliability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)).
- Tests pass on Windows, macOS and Linux ([platforms](../../specs/05-non-functional/platforms.md#measure)).
- Layers, one class per file, a running class is an `AsyncRunnable` built by a factory, and `src/` passes no logger to the classes it creates ([`AGENT.md`](../../../AGENT.md)).
- No limit on tokens or money, since it is still open ([Q11](../../specs/07-questions/q11-cost-limits-of-agent-runs.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where a call is recorded | A journal of its own, in the Git folder or under home | The run journal of a ticket | A linked worktree writes under home |
| [📜 D2](#d2) | Fields of a run's output | `rate_limited` and `cost_usd` on `AgentOutput` | Wait for the adapters | No adapter fills them yet |
| [📜 D3](#d3) | Pricing tokens with no split | Only when both prices are equal | A blended estimate | Many costs are not known |
| [📜 D4](#d4) | Where the budget is configured | `orchestrator.credit` as a `CreditPolicy` | No key | One more optional key |
| [📜 D5](#d5) | When the line is written | In `close()` | At the end of `run()` | A record build that raises hides the outcome |
| [📜 D6](#d6) | A journal that cannot be written | `WARNING`, outcome unchanged | Raise | A call can be missing |
| [📜 D7](#d7) | When the share is taken | For each attempt | Once per call | A retry can wait again |
| [📜 D8](#d8) | A rate-limited run | Report a hold, raise `SEAgentNotDone` | Stop without retry | The hold uses the default back-off |
| [📜 D9](#d9) | Setting `agent_kind` | `model_copy` of the built request | Change the builder | The copy is not re-validated |
| [📜 D10](#d10) | Collaborators of a call | Optional constructor arguments | Built inside only | A long constructor |
| [📜 D11](#d11) | Collaborators from the factory | Passed as given | Built once and shared | Each call builds its own |
| [📜 D12](#d12) | Logger of a call | The call makes its own | The factory passes its own | An injected logger does not reach calls |
| [📜 D13](#d13) | Field of a refused answer | From the exception's type name | Parse the message | A generic `answer` for odd names |
| [📜 D14](#d14) | The `status` key of a result | Dropped unless the model has it | Let the model refuse it | The call edits the result |
| [📜 D15](#d15) | Record with no adapter | `provider` and `model` empty | Ask the routing again | Less detail |
| [📜 D16](#d16) | Failing bookkeeping | Log at `WARNING` | Let it leave `execute()` | The fault shows only in logs |
| [📜 D17](#d17) | State of the meter | A list of outputs | Running totals | Summed again on each read |
| [📜 D18](#d18) | Finding a price | A map of single prices | Check inside the sum | Unused models are filtered too |
| [📜 D19](#d19) | Reading the journal | No lock | Hold the lock | A partial line may be read |
| [📜 D20](#d20) | Splitting the journal | On line feeds only | `str.splitlines()` | None stated |
| [📜 D21](#d21) | Errors of a read | All turned into `SECallJournalUnreadable` | Only `ValidationError` | A wider `except` |
| [📜 D22](#d22) | Line ending | Always `\n` | The platform's | No CRLF on Windows |
| [📜 D23](#d23) | Docstring of `catalog` | `catalog(Type)` | Rename or change the scanner | Unusual layout |
| [📜 D24](#d24) | Unknown figures in the README | Name `not-known` | Write `null` | None stated |
| [📜 D25](#d25) | Wait key in the README | `waited-s` | Rename the output | None stated |
| [📜 D26](#d26) | Meaning of `waited_s` | The wait for the credit share | Throttle slot wording | The throttle wait is not recorded |
| [📜 D27](#d27) | Documenting the call record | A section of the journal README | A README in `call/` | The new folder has none |
| [📜 D28](#d28) | Documenting the retry change | Prose and table row, errors linked | A note only | A link from `conf/` into `src/` |
| [📜 D29](#d29) | Documenting `orchestrator.credit` | Table row and prose | Table row only | A longer item |
| [📜 D30](#d30) | Documenting the call | A subsection of the orchestrator README | A README for the folder | A longer page |
| [📜 D31](#d31) | Marking Proposed items | One closing list | Inline | The mark is away from the behaviour |
| [📜 D32](#d32) | The structure tree | Add the new files | Prose only | None stated |
| [📜 D33](#d33) | Stand-in answer model | Reuse `StandInVerdict` | A second model | A file name unlike the brief |
| [📜 D34](#d34) | Narrowing a config section | `isinstance` assertions | `cast` or ignore | A few more lines |
| [📜 D35](#d35) | Narrowing `config.orchestrator` | `assert` | `cast` or ignore | One line per helper |
| [📜 D36](#d36) | Budget of the child process | `model_validate` | `CreditBudget` objects | Keys checked only at run time |
| [📜 D37](#d37) | Tiers of the test catalogue | `AgentTier` keys | String keys | Tiers not written literally |
| [📜 D38](#d38) | An aware datetime in a test | Merged dictionary | Widen the helper | One test differs |
| [📜 D39](#d39) | Catalogue test of new errors | Branches on parameter names | Default arguments | A branch per new signature |

## <a id="d1"></a>📜 D1: Where a call is recorded

**Chosen:** its own JSON-lines journal · **Where:** [`call.py:66`](../../../src/hscaffold/engine/orchestrator/run/journal/call/call.py#L66) · **Source:** plan (K14)

| Option | For | Against |
| --- | --- | --- |
| ✅ `calls.jsonl` in the project's Git folder when it has one, else under home by a digest of the path | [Criteria 10 and 11](TICKET.md); a line is appended under a lock, so several commands can write | A linked worktree, which has a Git file and no Git folder, writes under home |
| The run journal of a ticket | Already exists | A call need not belong to a ticket's run, and criterion 10 names its own file |

**Trade-off:** calls made in a linked worktree are not beside the main checkout's journal.

**Revisit when:** a reader needs the calls of every worktree of a project in one file.

## <a id="d2"></a>📜 D2: Fields of a run's output

**Chosen:** `rate_limited: bool = False` and `cost_usd: Optional[float]` · **Where:** [`output.py:43-46`](../../../src/hscaffold/model/extension/adapter/ai/run/output/output.py#L43-L46) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Add both now, with defaults that mean not marked | The existing adapters keep working; [T9.20](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s30) marks the rate limit | No adapter fills them yet, so tests use a stand-in output |
| Leave them to the adapter ticket | No unused field | The call could not report a hold or take a reported cost |

**Trade-off:** until an adapter fills them, no rate limit is seen and no cost is a reported one.

**Revisit when:** T9.20 marks the field, or a tool reports a delay the hold should use.

## <a id="d3"></a>📜 D3: Pricing tokens that have no input and output split

**Chosen:** a price applies only when a model's input and output prices are known and equal · **Where:** [`usage.py:65-72`](../../../src/hscaffold/engine/orchestrator/run/agent/call/usage/usage.py#L65-L72) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Equal prices only, else not known | [Criterion 12](TICKET.md): never an estimate | A model with different prices gives no computed cost |
| A blended or one-sided price | A figure for more calls | It is an estimate, which the criterion forbids |

**Trade-off:** fewer computed costs, in return for no invented figure.

**Revisit when:** an output gives input and output tokens apart.

## <a id="d4"></a>📜 D4: Where the budget of the calls is configured

**Chosen:** `orchestrator.credit`, read as a `CreditPolicy` · **Where:** [`config.py:351-372`](../../../src/hscaffold/model/core/config/orchestrator/config.py#L351-L372) · **Source:** plan (K11)

| Option | For | Against |
| --- | --- | --- |
| ✅ A key of the orchestrator section | REQ-T06-22 criterion 1 proposes it; the section forbids extra keys, so without it the file would be refused | One more optional key, still Proposed |
| No key, so calls take no budget | Nothing to configure | The ticket's criterion 8 needs the budget |

**Trade-off:** a Proposed key is taken as written.

**Revisit when:** the owner changes the Proposed key.

## <a id="d5"></a>📜 D5: When the journal line is written

**Chosen:** in `close()` · **Where:** [`call.py:496-507`](../../../src/hscaffold/engine/orchestrator/run/agent/call/call.py#L496-L507) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ `close()`, once | `execute()` always closes, so a failed start (`attempts` 0) and a cancelled call are recorded before the error leaves | A record that cannot be built hides the error of the run (see the follow-ups of [EXPLAIN.md](EXPLAIN.md)) |
| At the end of `run()` | The outcome is at hand | A failure of `initialize()` would leave no line |

**Trade-off:** the guard on building the record is still to be written.

**Revisit when:** the follow-up is taken.

## <a id="d6"></a>📜 D6: A journal that cannot be written

**Chosen:** log at `WARNING` and keep the outcome · **Where:** [`call.py:334-337`](../../../src/hscaffold/engine/orchestrator/run/agent/call/call.py#L334-L337) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Warn and go on | The answer of a paid run is not lost; the failure is not silent | The journal misses the call |
| Raise from `close()` | Every missing line is seen at once | A done call would fail for bookkeeping |

**Trade-off:** completeness of the journal gives way to the outcome of the call.

**Revisit when:** the journal becomes a source a later step depends on.

## <a id="d7"></a>📜 D7: When the credit share is taken

**Chosen:** for each attempt, given back when its agent ends · **Where:** [`call.py:374-395`](../../../src/hscaffold/engine/orchestrator/run/agent/call/call.py#L374-L395) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ One share per attempt | Each agent is one request, and a retry waits in the check where a rate-limit hold is applied | A retry can wait again |
| One share for the whole call | One wait | A retry would start without passing the check, so it would not wait for a hold ([criterion 9](TICKET.md)) |

**Trade-off:** more waiting for a retried call.

**Revisit when:** a budget counts calls and not requests.

## <a id="d8"></a>📜 D8: What a rate-limited run does

**Chosen:** report a hold with no delay, then raise `SEAgentNotDone` · **Where:** [`call.py:420-423`](../../../src/hscaffold/engine/orchestrator/run/agent/call/call.py#L420-L423) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Hold and retry | The policy retries the error, and the retry waits for the hold ([criterion 9](TICKET.md)) | The output carries no delay, so the check's own back-off applies |
| Fail without a retry | No second request | The specification asks that the retry wait for the hold |

**Trade-off:** the hold lasts as long as the back-off, not what the provider said.

**Revisit when:** an output carries the delay.

## <a id="d9"></a>📜 D9: How the request gets its agent kind

**Chosen:** `model_copy` of the built request · **Where:** [`call.py:389`](../../../src/hscaffold/engine/orchestrator/run/agent/call/call.py#L389) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Copy with `agent_kind` | [`request.py`](../../../src/hscaffold/engine/orchestrator/run/agent/request.py), outside the ticket's areas, is not changed | A copy skips the validators; the value is already an `AgentKind` |
| Set it in the builder | The request is built whole | It changes a file the ticket does not own |

**Trade-off:** other users of the builder leave the field empty.

**Revisit when:** a ticket owns the builder and every run should name its kind.

## <a id="d10"></a>📜 D10: How a call gets its collaborators

**Chosen:** optional constructor arguments, with `project` and the journal's `ticket` and `command` added to the contract · **Where:** [`call.py:95-112`](../../../src/hscaffold/engine/orchestrator/run/agent/call/call.py#L95-L112) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Injectable routing, requests, throttle, credit and journal | Tests use real stand-ins, with no mocks; the caller still passes no tier, tool or adapter | A long constructor, longer than [I-T06-01](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md) lists |
| Build them inside only | A short signature | The limits and the journal could not be pointed at a test folder |

**Trade-off:** the signature repeats in the factory.

**Revisit when:** the callers of T9.21 to T9.23 show which arguments they use.

## <a id="d11"></a>📜 D11: What the factory passes on

**Chosen:** the collaborators as given, `None` included · **Where:** [`factory.py:92-101`](../../../src/hscaffold/engine/orchestrator/run/agent/call/factory/factory.py#L92-L101) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Store and pass as given | The defaults stay in one place, the call's constructor | Each call builds its own objects |
| Build the defaults once and share them | Fewer objects | The defaults would be defined twice |

**Trade-off:** repeated construction.

**Revisit when:** building one of them becomes costly.

## <a id="d12"></a>📜 D12: Which logger a call has

**Chosen:** its own · **Where:** [`factory.py:110-125`](../../../src/hscaffold/engine/orchestrator/run/agent/call/factory/factory.py#L110-L125) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ No logger passed | [`AGENT.md`](../../../AGENT.md): `src/` never passes a logger when it creates a class | A logger injected into the factory does not reach its calls |
| `logger=self.logger` | One injected logger for all | Breaks the `logger-not-passed` convention test |

**Trade-off:** a test reads the module's logger.

**Revisit when:** the convention changes.

## <a id="d13"></a>📜 D13: Naming the field of a refused answer

**Chosen:** from the exception's type name, else `answer` · **Where:** [`call.py:216-234`](../../../src/hscaffold/engine/orchestrator/run/agent/call/call.py#L216-L234) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Match `Invalid` plus the field's name | The message, which can quote the answer, is never read | A name outside the convention gives only `answer` |
| Parse the message | It could name more fields | The text can hold the answer |
| Always `answer` | Simplest | [Criterion 3](TICKET.md) asks for the first field refused |

**Trade-off:** less detail for oddly named exceptions.

**Revisit when:** the model exceptions carry their field.

## <a id="d14"></a>📜 D14: The `status` key of a structured result

**Chosen:** drop it unless the answer model has a field of that name · **Where:** [`call.py:268-270`](../../../src/hscaffold/engine/orchestrator/run/agent/call/call.py#L268-L270) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Drop it | `AgentRun` reads that key, and answer models forbid extra keys | The call edits the result before validating |
| Keep it | The result is validated untouched | A model without the field would refuse a good answer |

**Trade-off:** none beyond the edit.

**Revisit when:** the run separates its status from the result.

## <a id="d15"></a>📜 D15: The record of a call that never found an adapter

**Chosen:** `provider` and `model` empty · **Where:** [`call.py:322-323`](../../../src/hscaffold/engine/orchestrator/run/agent/call/call.py#L322-L323) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Leave them empty | The original error is kept | The line has less detail |
| Call `provider_for` again in `close()` | A provider on the line | It would raise again and hide the original error |

**Trade-off:** detail for a clear error.

**Revisit when:** the routing can answer without raising.

## <a id="d16"></a>📜 D16: A grant or a catalogue that fails

**Chosen:** log at `WARNING`, leave cost or model empty · **Where:** [`call.py:182-214`](../../../src/hscaffold/engine/orchestrator/run/agent/call/call.py#L182-L214) and [`call.py:347-361`](../../../src/hscaffold/engine/orchestrator/run/agent/call/call.py#L347-L361) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Warn and go on | Bookkeeping never hides the outcome of the run | The fault shows only in the logs |
| Let the errors leave `execute()` | Faults are loud | A done run would fail |

**Trade-off:** a quiet fault, though logged.

**Revisit when:** a missing price must stop a call.

## <a id="d17"></a>📜 D17: What the meter keeps

**Chosen:** each attempt's output, summed when read · **Where:** [`usage.py:109-118`](../../../src/hscaffold/engine/orchestrator/run/agent/call/usage/usage.py#L109-L118) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ A list of outputs | `add()` is trivial, `usage()` repeats safely, the cost order sits in one place | A few outputs are held and summed again |
| Running totals and a count of reported costs | Nothing summed twice | The rules are split between `add()` and `usage()` |

**Trade-off:** repeated sums over very few items.

**Revisit when:** a call has many attempts.

## <a id="d18"></a>📜 D18: Finding the price of a model

**Chosen:** one map of model to single price; a model missing from it makes the cost not known · **Where:** [`usage.py:59-72`](../../../src/hscaffold/engine/orchestrator/run/agent/call/usage/usage.py#L59-L72) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ The map | The rule for applying a price is stated once | Unused models are filtered too |
| Look up each token model and check inside the sum | Only used models are read | The rule is mixed into the sum |

**Trade-off:** a little unneeded filtering.

**Revisit when:** catalogues grow large.

## <a id="d19"></a>📜 D19: Locking a read

**Chosen:** `read()` takes no lock · **Where:** [`call.py:111`](../../../src/hscaffold/engine/orchestrator/run/journal/call/call.py#L111) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ No lock | A reader never waits for a writer; the test that reads while the lock is held stays true | A read during an append may see a partial line, which raises |
| Hold the `FileLock` while reading | No partial line | A reader waits for writers |

**Trade-off:** a rare failed read during an append.

**Revisit when:** a command reads the journal while calls are running.

## <a id="d20"></a>📜 D20: Splitting the journal into lines

**Chosen:** on line feeds only · **Where:** [`call.py:126`](../../../src/hscaffold/engine/orchestrator/run/journal/call/call.py#L126) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ `split("\n")` | Keeps a record that holds U+2028 unescaped in one piece | None stated |
| `str.splitlines()` | Handles every line ending | It also splits on U+2028 and similar, cutting a valid record in two |

**Trade-off:** none stated.

**Revisit when:** the file is written by something else.

## <a id="d21"></a>📜 D21: Which errors a read turns into its own

**Chosen:** `OSError`, `UnicodeDecodeError`, `ValidationError` and `SEInvalidModelException` · **Where:** [`call.py:130`](../../../src/hscaffold/engine/orchestrator/run/journal/call/call.py#L130) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ All four become `SECallJournalUnreadable` | The record's validators raise `SE` exceptions that are not `ValueError` | A wider `except` clause |
| `ValidationError` only | Narrow | The others would escape |

**Trade-off:** none beyond the width.

**Revisit when:** the model exceptions become `ValueError`s.

## <a id="d22"></a>📜 D22: The line ending of the journal

**Chosen:** `newline="\n"` · **Where:** [`call.py:99`](../../../src/hscaffold/engine/orchestrator/run/journal/call/call.py#L99) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Always a line feed | The same bytes on every system | No CRLF on Windows |
| The platform's default | Native files | The bytes differ by system |

**Trade-off:** native endings on Windows.

**Revisit when:** a Windows tool needs CRLF.

## <a id="d23"></a>📜 D23: Documenting the `catalog` argument

**Chosen:** `catalog(Optional[ProviderCatalog])`, with no space · **Where:** [`usage.py:17`](../../../src/hscaffold/engine/orchestrator/run/agent/call/usage/usage.py#L17) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ No space | The form already used in [`creation.py`](../../../src/hscaffold/module/spec/page/creation.py) and [`icon.py`](../../../src/hscaffold/module/document/icon/icon.py); the British-English scanner reads it as code | Differs from the usual `name (Type)` |
| Rename to `catalogue` | Usual layout | The interface and tests pin `catalog` |
| Change the scanner | Fixes the cause | Outside the worker's files (TKT-19) |

**Trade-off:** an odd layout in two entries.

**Revisit when:** a ticket teaches the scanner the spaced form.

## <a id="d24"></a>📜 D24: How the README writes unknown figures

**Chosen:** name `not-known` · **Where:** [orchestrator README:956-957](../../../src/hscaffold/engine/orchestrator/README.md#L956-L957) · **Source:** review fix

| Option | For | Against |
| --- | --- | --- |
| ✅ Change the README | The code already writes [`NOT_KNOWN`](../../../src/hscaffold/model/engine/orchestrator/run/journal/call/call.py#L75) | None stated |
| Make the code write `null` | A JSON native value | It changes the journal format |
| Leave the README | No work | It was false |

**Trade-off:** none stated.

**Revisit when:** the journal format changes.

## <a id="d25"></a>📜 D25: The wait key in the README

**Chosen:** `waited-s` · **Where:** [orchestrator README:962](../../../src/hscaffold/engine/orchestrator/README.md#L962) · **Source:** review fix

| Option | For | Against |
| --- | --- | --- |
| ✅ Name the key as written | Matches the [alias generator](../../../src/hscaffold/model/engine/orchestrator/run/journal/call/call.py#L86) and the kebab-case rule of [`AGENT.md`](../../../AGENT.md) | None stated |
| Rename the output key to `waited_s` | Matches the Python name | Against the kebab-case rule and the specification |

**Trade-off:** none stated.

**Revisit when:** the key naming rule changes.

## <a id="d26"></a>📜 D26: What `waited_s` measures

**Chosen:** the wait for the credit share only · **Where:** [`call.py:104`](../../../src/hscaffold/model/engine/orchestrator/run/journal/call/call.py#L104) and [`call.py:375-379`](../../../src/hscaffold/engine/orchestrator/run/agent/call/call.py#L375-L379) · **Source:** plan and review fix

| Option | For | Against |
| --- | --- | --- |
| ✅ Credit share | Matches REQ-T06-22 criterion 5 and the plan | The wait for a throttle slot is not on the line |
| Also count the throttle slot | A fuller wait time | The field would no longer mean what the specification says |

**Trade-off:** throttle waits are not recorded.

**Revisit when:** the specification asks for them.

## <a id="d27"></a>📜 D27: Where the call record is documented

**Chosen:** a section of the journal models README · **Where:** [journal README:256](../../../src/hscaffold/model/engine/orchestrator/run/journal/README.md#L256) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ A section with a Mermaid flowchart and a `call/` tree | One README for the folder | The new folder has no README of its own |
| A README inside `call/` | A page per package | It would need its own code graph entry |
| A table row only | Short | No diagram |

**Trade-off:** `call/` is described in its parent.

**Revisit when:** the folder grows into a package with its own page.

## <a id="d28"></a>📜 D28: Documenting the retry change

**Chosen:** prose and table row naming the errors, with their module linked · **Where:** [`conf/README.md:194`](../../../src/hscaffold/conf/README.md#L194) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ Prose and row | A reader finds the error types | A data folder links into `src/` |
| A note only | Smaller change | The table would be wrong |
| Names with no link | No cross-folder link | Harder to find |

**Trade-off:** one cross-folder link.

**Revisit when:** the error module moves.

## <a id="d29"></a>📜 D29: Documenting `orchestrator.credit`

**Chosen:** a table row and item 6 of How it works, marked Proposed · **Where:** [configuration README:611-615](../../../src/hscaffold/model/core/config/README.md#L611-L615) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ Row and prose naming the policy module | Says where the budget rules live | A longer item |
| Row only | Short | No explanation |
| Link the configuration model instead | Stays in the folder | The budget rules are in the policy |

**Trade-off:** a longer page.

**Revisit when:** the key is confirmed or changed.

## <a id="d30"></a>📜 D30: Documenting the call

**Chosen:** a subsection of the orchestrator README, before The errors · **Where:** [orchestrator README:885](../../../src/hscaffold/engine/orchestrator/README.md#L885) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Subsection with its flowchart | One page for the folder, as the readme skill asks | A longer page |
| A README for the call's folder | A short page per part | A second page to keep true |
| Under the retry section | Near the retries | The call is more than a retry |

**Trade-off:** length.

**Revisit when:** the page is split.

## <a id="d31"></a>📜 D31: Marking the Proposed items

**Chosen:** one closing list of six items · **Where:** [orchestrator README:968-983](../../../src/hscaffold/engine/orchestrator/README.md#L968-L983) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ One list | One place to read the open confirmations | The mark is away from the behaviour |
| Inline marks | Beside each behaviour | Harder to read |

**Trade-off:** readability over proximity.

**Revisit when:** the owner confirms the items.

## <a id="d32"></a>📜 D32: The structure tree

**Chosen:** add the call and journal files with their sub-folders · **Where:** [orchestrator README:1070-1073](../../../src/hscaffold/engine/orchestrator/README.md#L1070-L1073) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Tree lines | The tree stays a true map | None stated |
| Prose only | Shorter tree | The map would be incomplete |

**Trade-off:** none stated.

**Revisit when:** the folders move.

## <a id="d33"></a>📜 D33: The stand-in answer model of the tests

**Chosen:** reuse the existing `StandInVerdict` · **Where:** [`conftest.py:26`](../../../tests/engine/orchestrator/run/agent/call/call/conftest.py#L26) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Import [`stand_in_verdict.py`](../../../tests/engine/orchestrator/run/agent/call/verdict/stand_in_verdict.py) | One model shared with the limit and factory tests | The file name differs from the brief's |
| A second stand-in model, as the brief words it | Follows the brief | A duplicate |

**Trade-off:** the brief's name.

**Revisit when:** the tests need different answers.

## <a id="d34"></a>📜 D34: Narrowing a configuration section in the tests

**Chosen:** `isinstance` assertions · **Where:** [`conftest.py:179`](../../../tests/engine/orchestrator/run/agent/call/call/conftest.py#L179) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Assertions | The shape is checked at run time, nothing suppressed | A few more lines |
| `typing.cast` or `type: ignore` | Shorter | No check |
| A Pydantic model or `TypeAdapter` | Full validation | Open point: the worker gave no reason for not choosing it |

**Trade-off:** lines.

**Revisit when:** the section gets a model of its own.

## <a id="d35"></a>📜 D35: Narrowing `config.orchestrator`

**Chosen:** `assert` in the two limit test helpers · **Where:** [`test_limit.py:58`](../../../tests/engine/orchestrator/run/agent/call/call/test_limit.py#L58) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ `assert` | Also checks that the test configuration has its section | One line per helper |
| `typing.cast` or `type: ignore` | No extra line | No check |

**Trade-off:** one line.

**Revisit when:** the section stops being optional.

## <a id="d36"></a>📜 D36: The child process's budget

**Chosen:** `CreditPolicy.model_validate` from the raw budgets the configuration uses · **Where:** [`stand_in_child.py:54`](../../../tests/engine/orchestrator/run/agent/call/stand_in_child.py#L54) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ `model_validate` | One dictionary feeds both, no extra import | Keys checked only at run time |
| Construct `CreditBudget` objects | Typed | A second way to write the budgets |

**Trade-off:** static checking of keys.

**Revisit when:** the budgets get complex.

## <a id="d37"></a>📜 D37: Tiers of the test catalogue

**Chosen:** `AgentTier` keys built by a comprehension · **Where:** [`test_usage.py`](../../../tests/engine/orchestrator/run/agent/call/usage/test_usage.py) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ One comprehension over `AgentTier` | Typed as the catalogue declares, follows a new tier | The tiers are not written out |
| String keys with `type: ignore` | Literal | Suppresses a check |
| The three members written out | Readable | A new tier would be missed |

**Trade-off:** literalness.

**Revisit when:** tiers need different models in a test.

## <a id="d38"></a>📜 D38: Passing an aware datetime in a model test

**Chosen:** a merged dictionary given to `model_validate` · **Where:** [`test_call.py:274`](../../../tests/model/engine/orchestrator/run/journal/call/test_call.py#L274) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Merge | The helper types stay narrow; a datetime object and a string are both covered | This test builds its input unlike its neighbours |
| Widen the helper's type | One style | A looser type everywhere |
| Two ISO 8601 strings | Simple | No longer tests a datetime object |

**Trade-off:** one test differs.

**Revisit when:** more tests need datetime objects.

## <a id="d39"></a>📜 D39: Building the new errors in the catalogue test

**Chosen:** two branches chosen by parameter names · **Where:** [`test_catalog.py:47-50`](../../../tests/core/exception/test_catalog.py#L47-L50) · **Source:** fix task

| Option | For | Against |
| --- | --- | --- |
| ✅ Branches by parameter names | The existing style; every class is checked against all the rules | A new signature needs a branch |
| Defaults or a short signature on the errors | No test change | The approved plan pins the signatures, and it is outside the task's files |
| Branch on the class | Explicit | Ties the test to class names |
| Report the task as blocked | No work outside the brief | The test would stay failing |

**Trade-off:** more branches over time.

**Revisit when:** the error constructors are unified.

## 🧐 Assumptions behind the choices

None.
