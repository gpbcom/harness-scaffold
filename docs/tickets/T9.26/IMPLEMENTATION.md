# 🎫 T9.26: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Every operation that calls the tool is a coroutine, the others stay synchronous, and callers await with no thread or nested loop (criteria 1 and 2 of [TICKET.md](TICKET.md)).
- One asynchronous path for every request ([D59](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)).
- The interface change lands before 1.0.0 ([D65](../../specs/06-decisions/distribution/d65-the-first-published-release-is-1-0-0-with-every-p9-epic.md)).
- A project that sets nothing sees today's behaviour, retries and waits included ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- No retry loop or hand-written error mapping in the sink ([REQ-T01-09](../../specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md)).
- Async methods come after sync ones in each class section ([`AGENT.md`](../../../AGENT.md)).
- A ticket changes only its own files while others run (TKT-16, [`PLAN.md`](PLAN.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Which interface versions to support | Version 2 only | Keep version 1 beside version 2 | A third-party version 1 adapter is refused |
| [📜 D2](#d2) | Which operations become coroutines | Those that call the tool, `check_columns` included | Make every operation a coroutine | The reader must know which methods to await |
| [📜 D3](#d3) | How callers reach the coroutines | Await them on the command's one loop, the forced start included | Keep synchronous methods run in a thread with loops of their own | Small local file work runs on the loop |
| [📜 D4](#d4) | What happens to the HTTP client's synchronous path | Remove `_send`, keep the name `_send_async` | Rename `_send_async` to `_send` | The `_async` suffix remains |
| [📜 D5](#d5) | How the bug sink retries | Two stacked `AsyncCallGuard`s with a `RetryPolicy` built in code | A `call-retry` entry in `conf/app.yaml` | The policy is not configurable |
| [📜 D6](#d6) | Where the person's questions are asked | In a thread, the rest of `ensure` on the loop | Ask them on the event loop | Two `to_thread` calls stay in a project-tool caller |
| [📜 D7](#d7) | Protecting the assignee's results from concurrent calls | An `asyncio.Lock` around `ensure` | Result lists local to each call | Concurrent calls run one after the other |
| [📜 D8](#d8) | The `asyncio.run` left in `board/view` and `board/activity` | Leave them in place | Move them into the commands | The two modules still start a loop |
| [📜 D9](#d9) | How the tests forbid threads around project-tool calls | Extend the existing syntax-tree test | A second test for `rule.force` | It matches by name |
| [📜 D10](#d10) | Whether to test `StartTeam` and `StartRule` by their source | Behaviour tests only | Source tests rejecting `asyncio.run` | A nested loop on an untested path would pass |
| [📜 D11](#d11) | Where the README describes the forced start | In the existing await-chain section | A new section | A generic node for the comments |
| [📜 D12](#d12) | Which caller the QA diagram names | `QaReplay`, with its own `read_item` node | Keep `QaReplayRun` and relabel it | One more diagram node |
| [📜 D13](#d13) | What the ticket README says about threads | Only `_leave` and `_confirm` are threaded | Move the writes into a thread to match the old prose | File writes block the loop briefly |

## <a id="d1"></a>📜 D1: Which interface versions to support

**Chosen:** version 1 is dropped outright · **Where:** [`src/hscaffold/extension/adapter/pm/tool.py:81`](../../../src/hscaffold/extension/adapter/pm/tool.py#L81) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Version 2 only | No version of the engine was ever published, and D65 merges this change before 1.0.0, so no published interface breaks (criterion 3). One set of callers. | An adapter written against version 1 is refused at registration. |
| Support versions 1 and 2 | An existing third-party adapter would keep working. | Callers would need a synchronous and an asynchronous path, against D59's one path, for a version nobody was given. |

**Trade-off:** Compatibility with an interface that was never published is given up.

**Revisit when:** an interface change is needed after 1.0.0 has been published.

## <a id="d2"></a>📜 D2: Which operations become coroutines

**Chosen:** every operation that calls the tool; `describe`, `board_url` and the degradations stay synchronous · **Where:** [`src/hscaffold/extension/adapter/pm/tool.py:144-207`](../../../src/hscaffold/extension/adapter/pm/tool.py#L144-L207) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Only those that call the tool | REQ-T01-10 keeps `describe`, the checks and the degradations synchronous. `check_columns` is a coroutine because Jira's reads the columns from the tool ([`src/hscaffold/extension/adapter/pm/jira/jira.py:667`](../../../src/hscaffold/extension/adapter/pm/jira/jira.py#L667)). `board_url` returns a cached or configured address. | The specifications do not list the operations one by one, so the split comes from what the adapters do today. |
| Make every operation a coroutine | One rule for every method. | REQ-T01-10 says the others stay synchronous. |
| Keep `check_columns` synchronous | A smaller change in callers. | Jira would need a nested event loop to read its columns. |

**Trade-off:** A mixed interface, documented on the interface page, in exchange for following what each method really does.

**Revisit when:** an adapter needs to call the tool in `board_url` or `describe`.

## <a id="d3"></a>📜 D3: How callers reach the coroutines

**Chosen:** every caller awaits; `StartRule.force` is a coroutine, with its synchronous file work · **Where:** [`src/hscaffold/module/ticket/start/rule/rule.py:348`](../../../src/hscaffold/module/ticket/start/rule/rule.py#L348), [`src/hscaffold/module/ticket/group/run/run.py:339`](../../../src/hscaffold/module/ticket/group/run/run.py#L339) · **Source:** K28, review round 1 and plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Coroutines awaited on the caller's loop | Criterion 2: no `to_thread` or `asyncio.run` around a project-tool call. The forced-start path has no nested event loop and no thread, so the project tool is used on one loop only. | The progress-page writes and the plan reads of the forced start now run on the loop, as `judge` already does. |
| Keep `force` synchronous and run it in a thread with event loops of its own | No caller signature changes. | Leaves the thread and nested loop the criterion removes; review round 1 found this blocking. |
| Move only the file writes to `asyncio.to_thread` | The loop would never block on the disk. | More code for small local writes. |

**Trade-off:** A short block of the loop on local files, for one loop and no thread.

**Revisit when:** the loop runs several tickets for which the file writes become measurably slow.

## <a id="d4"></a>📜 D4: What happens to the HTTP client's synchronous path

**Chosen:** `_send` is removed and `_send_async` keeps its name · **Where:** [`src/hscaffold/extension/adapter/http/client.py:411`](../../../src/hscaffold/extension/adapter/http/client.py#L411) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Remove `_send`, keep `_send_async` | D59 and criterion 6: one asynchronous path. The Git hosts of T9.25 already call `_send_async`. | The suffix now distinguishes nothing. |
| Rename it to `_send` | A shorter name, with no suffix. | It would change [`src/hscaffold/extension/adapter/http/git.py`](../../../src/hscaffold/extension/adapter/http/git.py), outside this ticket's areas (TKT-16). |

**Trade-off:** A slightly odd name, to stay inside the ticket's files.

**Revisit when:** a ticket owns both the HTTP client and the Git host base.

## <a id="d5"></a>📜 D5: How the bug sink retries

**Chosen:** `AsyncCallGuard` with a policy of 3 attempts and linear waits built in code · **Where:** [`src/hscaffold/module/qa/bug/sink/tool/tool.py:80-133`](../../../src/hscaffold/module/qa/bug/sink/tool/tool.py#L80-L133) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Guard with a policy in code | REQ-T01-09 criterion 12: no retry loop and no error mapping by hand. Keeps today's 3 attempts and waits (D47). `app.yaml` was held by T9.32 at planning. | A wait the tool asks for would now replace the delay (capped), and `factor=2.0` gives linear waits only while there are 3 attempts. |
| A `call-retry` entry in `app.yaml` | A project could tune it. | REQ-T01-09 names no entry for the sink, and no criterion asks for a setting. |
| Keep the hand-written loop with `asyncio.sleep` | No change in behaviour at all. | Criterion 4 forbids a retry loop in the sink. |

**Trade-off:** Tuning is given up, and the behaviour holds only because the client's final error carries no `wait_s` (see the follow-ups).

**Revisit when:** the attempts go above 3, or a project needs to change them.

## <a id="d6"></a>📜 D6: Where the person's questions are asked

**Chosen:** `_leave` and `_confirm` run through `asyncio.to_thread` · **Where:** [`src/hscaffold/module/ticket/assignee/assignee.py:392-394`](../../../src/hscaffold/module/ticket/assignee/assignee.py#L392-L394) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Ask in a thread | A group run is not blocked while the person answers. No project-tool call goes through these threads. | Criterion 2 speaks of no `to_thread` left in those callers: this is a reading for the person to confirm. |
| Ask on the loop | No thread at all in the caller. | Waiting for an answer would block every other ticket of a group run. |
| Move the prompts to a runnable | Matches the runnable rules. | Left to a later ticket (T9.28's runnable rules). |

**Trade-off:** A literal reading of the criterion, for a loop that keeps running while the person thinks.

**Revisit when:** T9.28 lands its runnable rules.

## <a id="d7"></a>📜 D7: Protecting the assignee's results from concurrent calls

**Chosen:** a lock held for the whole of `ensure` · **Where:** [`src/hscaffold/module/ticket/assignee/assignee.py:461`](../../../src/hscaffold/module/ticket/assignee/assignee.py#L461) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Lock | One ticket's read, question and claim do not interleave with another's, and the public attributes `assigned`, `kept` and `others` keep their shape. | No test covers it, and it is not in the plan's interface. |
| Results local to each call | Calls could run in parallel. | The attributes callers read would have to change, and two questions could be asked at once. |

**Trade-off:** Parallel claims are given up for a simple guarantee.

**Revisit when:** claiming becomes a measurable part of a group run.

## <a id="d8"></a>📜 D8: The `asyncio.run` left in `board/view` and `board/activity`

**Chosen:** left as they are · **Where:** [`src/hscaffold/module/board/view/view.py:224`](../../../src/hscaffold/module/board/view/view.py#L224), [`src/hscaffold/module/board/activity/activity.py:159`](../../../src/hscaffold/module/board/activity/activity.py#L159) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Leave them | Each runs a whole command flow once and wraps no project-tool call, so criterion 2 is read as not covering them. Their caller was held by T9.32 at planning. | A reader may expect no `asyncio.run` in `module/`. |
| Move them into the command classes | The same shape as board creation. | Changes a file another ticket held, for no behaviour. |

**Trade-off:** Consistency of where the loop starts.

**Revisit when:** a ticket changes the board commands.

## <a id="d9"></a>📜 D9: How the tests forbid threads around project-tool calls

**Chosen:** the group-run test also rejects `to_thread` around a call naming `force`, and is renamed to say so · **Where:** [`tests/module/ticket/group/run/test_assignee.py:132`](../../../tests/module/ticket/group/run/test_assignee.py#L132) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Extend the existing test | One test covers both the claim and the forced-start calls, and still allows unrelated threaded work. | It matches by name, so a renamed alias of `force` would slip through. |
| A second test dedicated to `rule.force` | A failure would name the forced start alone. | Two tests parsing the same module. |
| A substring check that the module holds no `to_thread` | The simplest check. | It would forbid unrelated threaded work. |

**Trade-off:** Some strictness for a test that does not block other threaded work.

**Revisit when:** the call is renamed or wrapped.

## <a id="d10"></a>📜 D10: Whether to test `StartTeam` and `StartRule` by their source

**Chosen:** no source-reading test; the awaited behaviour tests cover it · **Where:** [`tests/module/ticket/start/rule/team/team/test_forced.py:42`](../../../tests/module/ticket/start/rule/team/team/test_forced.py#L42) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Behaviour tests | Awaiting `forced` and `force` from `asyncio.run` already fails if either starts a nested event loop on the tested path, without tying tests to the source text. | Only covers the paths the tests take. |
| Source tests that reject `asyncio.run` in both modules | Covers every path. | Ties the tests to the source text. |

**Trade-off:** Coverage of untested paths.

**Revisit when:** a new branch of the forced start is added.

## <a id="d11"></a>📜 D11: Where the README describes the forced start

**Chosen:** the await-chain section of the ticket README, with a diagram edge from the group run to `StartRule.force` and `StartTeam.forced` · **Where:** [`src/hscaffold/module/ticket/README.md:1580-1582`](../../../src/hscaffold/module/ticket/README.md#L1580-L1582) · **Source:** K30

| Option | For | Against |
| --- | --- | --- |
| ✅ The existing section | Keeps the single await-chain section the readme skill expects. | The node for the comments is generic: the writer did not trace the tool call behind the private `_tell`. |
| A new section for the forced start | More room. | Splits the await chain in two. |
| Prose only, diagram unchanged | Less to maintain. | The diagram would miss part of the chain (TKT-29). |

**Trade-off:** Some detail in the diagram.

**Revisit when:** the forced start gains steps.

## <a id="d12"></a>📜 D12: Which caller the QA diagram names

**Chosen:** `QaReplay` as the start, and a separate `ProjectToolAdapter.read_item` node · **Where:** [`src/hscaffold/module/qa/README.md:807-808`](../../../src/hscaffold/module/qa/README.md#L807-L808) · **Source:** K30

| Option | For | Against |
| --- | --- | --- |
| ✅ Name `QaReplay` | It is the class that awaits `ReplayItem.fingerprint` ([`src/hscaffold/module/qa/replay/replay.py:157`](../../../src/hscaffold/module/qa/replay/replay.py#L157)). | Adds a node. |
| Keep the `QaReplayRun` name and relabel its text | No new node. | It would name a class that does not make this call. |
| Point the item edge at the existing `file_issue` node | No new node. | The replay calls `read_item`, not `file_issue`. |

**Trade-off:** A slightly larger diagram that is true.

**Revisit when:** the replay chain changes.

## <a id="d13"></a>📜 D13: What the ticket README says about threads

**Chosen:** state that only the two questions run in a thread, and that the claim and page writes run on the loop · **Where:** [`src/hscaffold/module/ticket/README.md:1587`](../../../src/hscaffold/module/ticket/README.md#L1587) · **Source:** K30, review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Describe the code as it is | The README matches [`src/hscaffold/module/ticket/assignee/assignee.py:364-400`](../../../src/hscaffold/module/ticket/assignee/assignee.py#L364-L400). | A small blocking cost is now stated. |
| Move the claim and page writes into `to_thread` | The earlier prose would stay true. | Changes code to fit a document, for small local writes. |
| Drop the thread sentence | Nothing to keep up to date. | A reader would not know why threads remain. |

**Trade-off:** A small blocking write on the loop.

**Revisit when:** the writes become slow enough to matter.

## 🧐 Assumptions behind the choices

None.
