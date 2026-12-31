# 🎫 T9.29: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A wave agent starts only when its share (one request, no tokens) of the routed provider is free, and gives it back whatever the outcome ([TICKET.md](TICKET.md), criteria 1 and 2; [REQ-T06-22](../../specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)).
- Two sessions draw on one budget held in lock files, and the report shows a waiting agent with its provider and why (criteria 3 and 4; [REQ-T06-09](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md), [D41](../../specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md)).
- With no `orchestrator.credit`, today's behaviour is unchanged (criterion 5).
- A running agent is never stopped (TICKET.md assumptions, plan).
- A failure is never silent ([reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md), NFR-REL-07), and the tests run on Windows, macOS and Linux.
- AGENT.md: no mocks in tests, async methods after sync ones, five Python files per folder at most, a log just before each raise ([`AGENT.md`](../../../AGENT.md)).
- Two READMEs and the journal tests were also touched by the open ticket T9.30, which held them ([PLAN.md](PLAN.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where a wait is kept for the report | A `credit-wait` field in the run journal | Only the check's memory | Changes in three layers outside the row's areas |
| [📜 D2](#d2) | Order of share and slot | Share first, then slot | Slot first, then share | A share is held while waiting for a slot |
| [📜 D3](#d3) | How `_worker` cleans up | Two nested `try`/`finally` | One `finally` with a flag | One more level of indentation |
| [📜 D4](#d4) | Where the credit check is built | In the wave, from `harness.yaml` | Passed down from the factory | The wave reads configuration |
| [📜 D5](#d5) | Throttle slot and 429 report | Neither is added | Add them for wave agents | A wave agent's own 429 is not reported |
| [📜 D6](#d6) | How `take` waits | Its own `try_take` loop | `CreditCheck.take` | A short loop is written twice |
| [📜 D7](#d7) | How the wait is cleared | One `try`/`finally` | Clear on grant and on cancellation | None of note |
| [📜 D8](#d8) | A journal that refuses the wait | Counted as recorded | Retry at each poll | A transient failure is not retried |
| [📜 D9](#d9) | A wait on a plan adopted again | Kept with the entry | Dropped | A stale wait can survive |
| [📜 D10](#d10) | Refusing a running task | The existing `_refuse` helper | A dedicated message | A general hint |
| [📜 D11](#d11) | Logging in `task_waiting` | Its own `INFO` line | Rely on `_commit` | Two `INFO` lines per call |
| [📜 D12](#d12) | How the model validates a wait | Instance, mapping, else refuse | Pass anything to `model_validate` | One more type check than the sibling |
| [📜 D13](#d13) | Where the report looks the wait up | In `case _` of the existing `match` | A helper or a guard | The entry is read twice |
| [📜 D14](#d14) | Where the README text goes | Inside existing sections | New sections | The story is spread over three folders |
| [📜 D15](#d15) | The new file in the README tree | Listed | Prose only | One more line to keep in step |
| [📜 D16](#d16) | Feeding the model test | Journal keys (`credit-wait`) | The Python name | Tests go through the alias |
| [📜 D17](#d17) | Checking kept fields | Compare the whole dump | One assertion per field | A failure shows a dictionary diff |
| [📜 D18](#d18) | Asserting journal logs | Not asserted | `caplog` | Log wording is untested |
| [📜 D19](#d19) | Setting up a wait for the report test | Write `state.json` | Call `task_waiting` | The write path is not exercised there |
| [📜 D20](#d20) | Expected report text | Literal strings | `CreditWait.summary` | Three strings repeated |
| [📜 D21](#d21) | Testing the provider branches | `monkeypatch` of a class attribute | A real adapter or a new stand-in | Depends on the class attribute |
| [📜 D22](#d22) | Proving a wait is written once | `state.json` modification time | Count writes | Depends on timestamp resolution |
| [📜 D23](#d23) | Making give back fail | Replace the credit folder with a file | A raising subclass | Depends on the ledger layout |
| [📜 D24](#d24) | Testing an unwritable journal | Added | Only the listed cases | One more test |
| [📜 D25](#d25) | Counting running agents | Marker files per process | A counter in the adapter | A script prefix and a stderr mark |
| [📜 D26](#d26) | Showing each worker holds a share | Read live shares at each start | Poll from the test | Relies on one call per start |
| [📜 D27](#d27) | Proving criterion 6 is not vacuous | A control test | Only the zero rate-limit test | Depends on overlapping sleeps |
| [📜 D28](#d28) | Provoking a raising worker | A file where the worktree folder should be | Missing task or raising adapter | Depends on the folder layout |
| [📜 D29](#d29) | Place of the new tests | New `credit/` folders and `test_credit.py` files | Move files or extend existing ones | More folders |

## <a id="d1"></a>📜 D1: Where a wait is kept for the report

**Chosen:** an optional `credit_wait` on the journal task, with `task_waiting` and a line in the progress source · **Where:** [`src/hscaffold/engine/orchestrator/run/journal/journal.py:789`](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py#L789) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ A field in the journal | The report reads only the journal; it can be read from another process | Touches the model, the recorder and the progress source, outside the row's areas |
| Keep the waits in `CreditCheck` only | No model change | The waits are in memory, so a report cannot see them |

**Trade-off:** a wider change for criterion 4, which cannot be met otherwise. The plan states the widening.

**Revisit when:** the report gets another source of live agent state.

## <a id="d2"></a>📜 D2: Order of share and slot

**Chosen:** the share is taken before the slot · **Where:** [`src/hscaffold/module/ticket/run/wave/wave.py:440`](../../../src/hscaffold/module/ticket/run/wave/wave.py#L440) · **Source:** plan, review

| Option | For | Against |
| --- | --- | --- |
| ✅ Share first | An agent waiting for credit holds no slot; it matches the one-off call, which takes credit before its throttle slot | An agent waiting for a slot holds a share that counts against other sessions |
| Slot first | No share is held while waiting for a slot | An agent waiting for credit would hold a slot |

**Trade-off:** budget can be held idle. No deadlock is possible, as whoever holds a slot already holds its share.

**Revisit when:** slots become the scarce resource across sessions (first follow-up).

## <a id="d3"></a>📜 D3: How `_worker` cleans up

**Chosen:** the outer `finally` gives the share back and covers the wait for a slot; the inner one lowers the running count · **Where:** [`src/hscaffold/module/ticket/run/wave/wave.py:441-458`](../../../src/hscaffold/module/ticket/run/wave/wave.py#L441-L458) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Two nested `try`/`finally` | A cancellation while waiting for a slot cannot leak the share; the count is lowered only if raised | One more indentation level |
| One `finally` with a flag | Flatter | A flag to keep right |
| A helper method for slot and worker | Shorter `_worker` | More indirection for two steps |
| A `try` around the worker only | Simplest | A cancellation in the slot wait would leak the share |

**Trade-off:** depth for safety.

**Revisit when:** `_worker` gains a third resource.

## <a id="d4"></a>📜 D4: Where the credit check is built

**Chosen:** `TicketWave` accepts a check, else `WaveCredit` builds one from `orchestrator.credit` at first use · **Where:** [`src/hscaffold/module/ticket/run/wave/credit/credit.py:122-131`](../../../src/hscaffold/module/ticket/run/wave/credit/credit.py#L122-L131) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Built in the wave when none is passed | `run.py`, held by T9.30, stays unchanged; tests pass their own check | The wave reads `harness.yaml` |
| Passed down by `TicketRunFactory` | Configuration read in one place | Needs files held by T9.30 |

**Trade-off:** a second reader of the configuration.

**Revisit when:** a later ticket passes the check down from the factory.

## <a id="d5"></a>📜 D5: Throttle slot and rate-limit report

**Chosen:** credit share only, one request and no tokens · **Where:** [`src/hscaffold/module/ticket/run/wave/credit/credit.py:36-41`](../../../src/hscaffold/module/ticket/run/wave/credit/credit.py#L36-L41) · **Source:** plan, TICKET.md assumptions

| Option | For | Against |
| --- | --- | --- |
| ✅ Credit share only | It is what the roadmap row states; the share is the one of [REQ-T06-22](../../specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md), still proposed | A wave agent's own 429 does not hold other agents |
| Also a throttle slot and a 429 report | Nearer the one-off call | Not stated for wave agents; the rate-limit answer of each tool is T9.20 |

**Trade-off:** the conservative option (TKT-8).

**Revisit when:** T9.20 delivers rate-limit answers, or the owner confirms REQ-T06-22.

## <a id="d6"></a>📜 D6: How `take` waits

**Chosen:** its own `try_take` loop that records each new wait · **Where:** [`src/hscaffold/module/ticket/run/wave/credit/credit.py:172-183`](../../../src/hscaffold/module/ticket/run/wave/credit/credit.py#L172-L183) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Own loop | The caller sees each `CreditWait`, so it can write it in the journal | Repeats a short loop |
| `CreditCheck.take`, as the one-off call does ([`src/hscaffold/engine/orchestrator/run/agent/call/call.py:377`](../../../src/hscaffold/engine/orchestrator/run/agent/call/call.py#L377)) | No duplication | It never hands the wait to its caller |

**Trade-off:** a few repeated lines.

**Revisit when:** `CreditCheck.take` offers a callback for each wait.

## <a id="d7"></a>📜 D7: How the wait is cleared

**Chosen:** one `try`/`finally` around the loop · **Where:** [`src/hscaffold/module/ticket/run/wave/credit/credit.py:184-186`](../../../src/hscaffold/module/ticket/run/wave/credit/credit.py#L184-L186) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ One `finally` | Covers every exit; cancellation propagates by itself | Nothing of note |
| Clear on the grant branch and in an `except asyncio.CancelledError` that raises again | Each exit is explicit | Longer, and other errors would leave a stale wait |

**Trade-off:** none of note.

**Revisit when:** an exit must keep the wait.

## <a id="d8"></a>📜 D8: A journal that refuses the wait

**Chosen:** the wait counts as recorded once the write is attempted · **Where:** [`src/hscaffold/module/ticket/run/wave/credit/credit.py:180-182`](../../../src/hscaffold/module/ticket/run/wave/credit/credit.py#L180-L182) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Count it once attempted | No `WARNING` at every poll, and the wait goes on | A transient failure is not retried until the wait changes |
| Count it only after success and retry | Self-healing | A `WARNING` at every poll |

**Trade-off:** the report may miss a wait after a transient failure.

**Revisit when:** journal writes are seen to fail transiently.

## <a id="d9"></a>📜 D9: A wait on a plan adopted again

**Chosen:** a kept task entry keeps its wait · **Where:** [`src/hscaffold/engine/orchestrator/run/journal/journal.py:354`](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py#L354) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Keep it | The kept entry stays whole | An out-of-date wait can survive until the task starts, ends or is cleared; no test covers it |
| Drop it | No stale wait | A live wave would have to write it again |

**Trade-off:** a possible stale line in the report.

**Revisit when:** the follow-up on `adopt_plan` is taken up.

## <a id="d10"></a>📜 D10: Refusing a running task

**Chosen:** the existing `_refuse` helper · **Where:** [`src/hscaffold/engine/orchestrator/run/journal/journal.py:811-812`](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py#L811-L812) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ `_refuse` | No duplicated log and raise, as the brief asks | Its hint about start, end and integrate is general, not about waiting |
| A dedicated log and raise | A precise hint | More code |

**Trade-off:** a less precise message.

**Revisit when:** a person meets this refusal and is misled.

## <a id="d11"></a>📜 D11: Logging in `task_waiting`

**Chosen:** its own `INFO` line (cleared, or reason and provider) · **Where:** [`src/hscaffold/engine/orchestrator/run/journal/journal.py:826-835`](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py#L826-L835) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Own line | Says why; `_commit` is unchanged | Two `INFO` lines per call |
| Rely on `_commit` | One line | It names only the task state |
| Add a message parameter to `_commit` | One precise line | Changes a method every transition uses |

**Trade-off:** a little log noise.

**Revisit when:** the log becomes too noisy in long waits.

## <a id="d12"></a>📜 D12: How the model validates a wait

**Chosen:** return an instance, validate a mapping, refuse every other type · **Where:** [`src/hscaffold/model/engine/orchestrator/run/journal/task/task.py:306-317`](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/task.py#L306-L317) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Explicit type check | Accepts exactly the types of the interface, and refuses the rest without relying on Pydantic | One check more than the sibling validator |
| Pass anything to `model_validate`, as `validate_shaping` does | Same shape as [`src/hscaffold/model/engine/orchestrator/run/journal/task/task.py:272-290`](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/task.py#L272-L290) | Accepted types depend on Pydantic |

**Trade-off:** two sibling validators differ.

**Revisit when:** the validators of this model are unified.

## <a id="d13"></a>📜 D13: Where the report looks the wait up

**Chosen:** inside `case _` of the existing `match` on the state · **Where:** [`src/hscaffold/engine/orchestrator/run/progress/source/journal/journal.py:245-250`](../../../src/hscaffold/engine/orchestrator/run/progress/source/journal/journal.py#L245-L250) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ In `case _` | Running and failed tasks ignore an old wait by construction | The entry is read a second time, a short in-memory scan |
| A guarded `case` or a helper | One place for the waiting text | More code |
| Check before the `match` | One lookup | An old wait could override a running or failed line |

**Trade-off:** a second lookup.

**Revisit when:** a plan has so many tasks that the scan shows.

## <a id="d14"></a>📜 D14: Where the README text goes

**Chosen:** prose inside the existing sections of three READMEs · **Where:** [`src/hscaffold/module/ticket/README.md:587-591`](../../../src/hscaffold/module/ticket/README.md#L587-L591) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Existing sections | Small edits, easier to merge with T9.30 | The story is spread over three folders |
| A new section per feature, or a credit README | Read in one place | Larger edits to files T9.30 also changes |

**Trade-off:** a reader follows links.

**Revisit when:** the credit check gets more callers to document.

## <a id="d15"></a>📜 D15: The new file in the README tree

**Chosen:** list `wave/credit/credit.py` · **Where:** [`src/hscaffold/module/ticket/README.md:1611`](../../../src/hscaffold/module/ticket/README.md#L1611) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ List it | The tree shows the folder | One more line to keep in step |
| Prose only | Nothing to maintain | The tree would be incomplete |

**Trade-off:** maintenance of one line.

**Revisit when:** the tree is generated.

## <a id="d16"></a>📜 D16: Feeding the model test

**Chosen:** the journal key `credit-wait` through `model_validate` · **Where:** [`tests/model/engine/orchestrator/run/journal/task/test_credit.py:43`](../../../tests/model/engine/orchestrator/run/journal/task/test_credit.py#L43) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Journal key | The model refuses the Python name (`validate_by_name=False`); matches the existing shaping tests | The test goes through the alias |
| Build with `credit_wait` | Reads more plainly | The model refuses it |

**Trade-off:** none of note.

**Revisit when:** the model accepts field names.

## <a id="d17"></a>📜 D17: Checking that other fields are kept

**Chosen:** compare the whole task dump without `credit_wait`, on an ended task with a tool and a shaping · **Where:** [`tests/engine/orchestrator/run/journal/journal/test_credit.py:100`](../../../tests/engine/orchestrator/run/journal/journal/test_credit.py#L100) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Whole dump | Covers every field, later ones included | A failure shows a dictionary diff |
| One assertion per field | A failure names the field | A new field is not covered |

**Trade-off:** coverage over readability. `started`, `ended`, `handoff`, `tool` and `shaping` are only meaningful on the ended case.

**Revisit when:** failures are hard to read.

## <a id="d18"></a>📜 D18: Asserting the journal's logs

**Chosen:** the `INFO` and `ERROR` lines of `task_waiting` are not asserted · **Where:** [`tests/engine/orchestrator/run/journal/journal/test_credit.py`](../../../tests/engine/orchestrator/run/journal/journal/test_credit.py) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Not asserted | Tests are not tied to wording; the convention tests and review cover logging | A wrong message goes unnoticed |
| Check with `caplog` | Pins the messages | Brittle |

**Trade-off:** wording is untested.

**Revisit when:** something parses these lines.

## <a id="d19"></a>📜 D19: Setting up a wait for the report test

**Chosen:** write `credit-wait` into `state.json` after a real recorder built the run · **Where:** [`tests/engine/orchestrator/run/progress/source/journal/test_credit.py:49`](../../../tests/engine/orchestrator/run/progress/source/journal/test_credit.py#L49) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Write the file | Needs only the model task (K06), so K08 passes without K07 in the same wave | The write path is left to the recorder's tests |
| Call `task_waiting` | Real path | Depends on K07, which runs in the same wave |

**Trade-off:** the two halves are tested apart.

**Revisit when:** the journal format changes.

## <a id="d20"></a>📜 D20: Expected report text

**Chosen:** literal strings · **Where:** [`tests/engine/orchestrator/run/progress/source/journal/test_credit.py:68`](../../../tests/engine/orchestrator/run/progress/source/journal/test_credit.py#L68) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Literal | Pins what the person reads | Repeats the three strings the model owns |
| Compare with `CreditWait.summary` | No repetition | A wrong summary would still pass |

**Trade-off:** two places to edit on a wording change.

**Revisit when:** the wording changes often.

## <a id="d21"></a>📜 D21: Testing the provider branches

**Chosen:** `monkeypatch` of the stand-in adapter's class attribute · **Where:** [`tests/module/ticket/run/wave/credit/test_credit.py:110`](../../../tests/module/ticket/run/wave/credit/test_credit.py#L110) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ `monkeypatch` | No extra file; one adapter covers both branches | Depends on `CATALOG_PROVIDER` being a class attribute |
| A real adapter such as the Claude one | No patching | Brings a real tool into a unit test |
| A stand-in subclass in a new helper file | Explicit | One more file |

**Trade-off:** coupling to an attribute.

**Revisit when:** the provider becomes an instance value.

## <a id="d22"></a>📜 D22: Proving an unchanged wait is written once

**Chosen:** compare the modification time of `state.json` over several polls · **Where:** [`tests/module/ticket/run/wave/credit/test_credit.py:143`](../../../tests/module/ticket/run/wave/credit/test_credit.py#L143) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Modification time | Uses the real recorder | Needs a timestamp finer than the 0.1 s watched |
| Count writes through a recorder subclass | Deterministic | A test-only recorder |
| Do not test it | Simplest | The once-only rule is unprotected |

**Trade-off:** possible flakiness on slow runners (follow-up).

**Revisit when:** the test flakes on Windows or macOS.

## <a id="d23"></a>📜 D23: Making give back fail

**Chosen:** replace the provider's credit folder with a file · **Where:** [`tests/module/ticket/run/wave/credit/test_credit.py:255`](../../../tests/module/ticket/run/wave/credit/test_credit.py#L255) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ A file for the folder | A real failure that also works as root | Depends on the ledger's layout |
| A `CreditCheck` subclass that raises | Independent of layout | A fake failure |
| Change folder permissions | Real | Does not fail as root |

**Trade-off:** coupling to the layout.

**Revisit when:** the ledger's layout changes.

## <a id="d24"></a>📜 D24: Testing an unwritable journal

**Chosen:** also test it, with a recorder that never began · **Where:** [`tests/module/ticket/run/wave/credit/test_credit.py:221`](../../../tests/module/ticket/run/wave/credit/test_credit.py#L221) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Add the test | Protects a behaviour the pinned interface states | One more test |
| Only the brief's cases | Smaller | The `WARNING` path is untested |

**Trade-off:** none of note.

**Revisit when:** not expected.

## <a id="d25"></a>📜 D25: Counting the agents that run at once

**Chosen:** one marker file per agent process, in a folder shared by every instance · **Where:** [`tests/module/ticket/run/wave/credit/share/limited_tool.py:35`](../../../tests/module/ticket/run/wave/credit/share/limited_tool.py#L35) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Marker files | Counts processes that really overlap, across both waves, with no shared Python state | Needs a script prefix and a stderr mark |
| A counter raised at command build and lowered at output | Simple | Counts calls, not processes |
| A class variable shared by instances | No files | Shared mutable state |

**Trade-off:** a more elaborate stand-in.

**Revisit when:** the stand-in adapter supports limits itself.

## <a id="d26"></a>📜 D26: Showing each worker holds a share when it starts

**Chosen:** the stand-in reads the live shares at each agent start · **Where:** [`tests/module/ticket/run/wave/credit/share/limited_tool.py:67`](../../../tests/module/ticket/run/wave/credit/share/limited_tool.py#L67) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Read at start | Deterministic, no sleeps, covers reruns | Relies on `_headless_command` being called once per start |
| Poll from the test while agents sleep | Independent of the adapter | Timing dependent |
| Only assert no share is left | Simplest | Does not show a share was held |

**Trade-off:** coupling to the adapter's call pattern.

**Revisit when:** the adapter builds its command more than once.

## <a id="d27"></a>📜 D27: Proving criterion 6 is not vacuous

**Chosen:** a control test shows the stand-in answers with a rate limit with no budget · **Where:** [`tests/module/ticket/run/wave/credit/share/test_limit.py:75`](../../../tests/module/ticket/run/wave/credit/share/test_limit.py#L75) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Control test | The zero-429 test cannot pass by chance of the stand-in never limiting | Depends on 1.5 s sleeps overlapping; one more run of two waves |
| Only the zero-429 test | Faster | Could pass vacuously |

**Trade-off:** run time and a timing risk.

**Revisit when:** the test flakes on a slow runner.

## <a id="d28"></a>📜 D28: Provoking a raising worker

**Chosen:** a real file where the worktree folder should be, so the worker raises `NotADirectoryError` · **Where:** [`tests/module/ticket/run/wave/credit/share/test_share.py:184`](../../../tests/module/ticket/run/wave/credit/share/test_share.py#L184) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ A file in the way | A real failure, independent of when the journal is written | Depends on the worktree layout |
| A task missing from the journal | No file trick | Depends on when `WaveCredit` writes to the journal |
| An adapter that raises when it builds its command | Explicit | A made-up failure |

**Trade-off:** coupling to the layout.

**Revisit when:** the worktree layout changes.

## <a id="d29"></a>📜 D29: Place of the new tests

**Chosen:** new folders `tests/module/ticket/run/wave/credit/` and `credit/share/`, and separate `test_credit.py` files · **Where:** [`tests/module/ticket/run/wave/credit/share/test_share.py:36`](../../../tests/module/ticket/run/wave/credit/share/test_share.py#L36) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ New folders and files | The `wave` test folder already holds five Python files; `test_journal.py` is held by T9.30 | More folders |
| Move the existing tests, or add to existing files | Fewer folders | Churn, or a clash with T9.30 |

**Trade-off:** a deeper test tree.

**Revisit when:** the wave tests are reorganised.

## 🧐 Assumptions behind the choices

- A live share counts against the requests-per-minute budget until given back, the existing behaviour of `CreditCheck`: supports [D2](#d2).
- No throttle slot is added and no wave-agent 429 is reported: supports [D5](#d5).
- `AgentKind(task.agent)` adds no failure mode for any worker: supports [D2](#d2).
- A running or integrated task is refused even when clearing, and the caller catches every journal error: supports [D8](#d8) and [D10](#d10).
- The model adds no rule against a wait on a running or failed task: supports [D13](#d13).
- `CreditCheck.waits` is left as it is on cancellation: supports [D7](#d7).
- `task_waiting` does not check that `wait.task` equals the task id: supports [D1](#d1).
