# 🎫 T6.14: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A done ticket makes the tickets that waited only on it Ready in the same move, the writes stay under a limit and none is dropped ([BR-F6-07](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-07-a-card-move-updates-the-tickets-that-waited-on-it.md), criteria 1 to 5 of [TICKET.md](TICKET.md)).
- A move or a sync changes no tracked file ([BR-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md)).
- A second run changes nothing ([reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md)).
- Today's behaviour is unchanged ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- The adapter interface [`src/hscaffold/extension/adapter/pm/tool.py`](../../../src/hscaffold/extension/adapter/pm/tool.py) was held by another ticket, T6.10 ([PLAN.md](PLAN.md)).
- At most five Python files per folder, one class per file, and no logic in a command class ([AGENT.md](../../../AGENT.md)).
- The person gave `hscaffold board sync` to this ticket on 2026-12-23 ([TICKET.md](TICKET.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the write limit lives | A pace in the move module | A limit declared by each adapter | Production has no limit today |
| [📜 D2](#d2) | Where the sync reads states | The repository only | Ask the Git host | An open pull request is seen only through the cache |
| [📜 D3](#d3) | Order of commit and cached column | Commit first | Cached column first | A cached Running is dropped once a commit exists |
| [📜 D4](#d4) | Which cached columns are kept | Running and In review | Recompute all | A stale engine column can stay |
| [📜 D5](#d5) | What Planned means | Plan written | Plan approved | Differs from the words of A1 |
| [📜 D6](#d6) | What Running means | Run journal exists | Only while tasks remain | A finished run stays Running |
| [📜 D7](#d7) | When a ticket is Ready in a sync | Every prerequisite merged | Only tickets with prerequisites | Wider than the move's rule |
| [📜 D8](#d8) | Which waiting cards may move | Backlog or no column, read first | Trust the cache | One read per ready ticket |
| [📜 D9](#d9) | When unblocking runs | Only on Done, before closing | On every move | Parents of the waiting tickets lag |
| [📜 D10](#d10) | Failure during waiting moves | Stop, queue the rest, one line | Try each | Later tickets wait for the next move |
| [📜 D11](#d11) | Where the tool error is caught | In `unblock` | In `_move` | `_move` relies on its caller |
| [📜 D12](#d12) | When the ready list is built | Once, before moving | In the loop | None observed |
| [📜 D13](#d13) | Spacing algorithm | Fixed minimum interval | Token bucket or sliding window | No bursts |
| [📜 D14](#d14) | What time a write is recorded at | Fresh reading after the sleep | Add one interval | Small drift |
| [📜 D15](#d15) | Shape of the Done branch | One `if`, nested setting | Two `if` blocks | One nesting level |
| [📜 D16](#d16) | Building the recomputed cache | One construction | `moved()` per record | Sort written twice |
| [📜 D17](#d17) | Parents in the recompute | One loop over kind pairs | Two blocks or `ParentMove` | Order of pairs matters |
| [📜 D18](#d18) | Shape of the column choice | Ordered chain | Read journals first | Sequential reads |
| [📜 D19](#d19) | Cards needing no write | One `_settle` helper | A predicate and two branches | `None` carries a meaning |
| [📜 D20](#d20) | Tool failure in alignment | One local variable | Instance state or signals | Three branches |
| [📜 D21](#d21) | Finding listed items | Dictionary by `tool_id` | Linear search | One more dictionary |
| [📜 D22](#d22) | Closed items in a sync | Never written or reopened | Move them | A wrong column stays |
| [📜 D23](#d23) | Cache of a sync | Rebuilt, written when changed | Update in place | Old pending moves replaced |
| [📜 D24](#d24) | Pace and closes in a sync | No limit, closes unpaced | Pace everything | Relies on the adapter |
| [📜 D25](#d25) | Dry run scope | Reads the tool, writes nothing | Offline preview | Fails with the tool down |
| [📜 D26](#d26) | Dry run and `close-done` | Honours it | List every closable record | Extra condition |
| [📜 D27](#d27) | Structure of `BoardSync` | `sync` plus `_sync_board` | One method | Steps in two places |
| [📜 D28](#d28) | Counting closes | Compare before and after | `BoardClosing` returns a count | Milestones not counted |
| [📜 D29](#d29) | Where the sync lives | `sync/` folders beside the others | Inside existing folders | Outside the roadmap row's area |
| [📜 D30](#d30) | Module README: waiting step | Numbered step 4 | Separate subsection | Renumbering |
| [📜 D31](#d31) | Module README: sync | Own subsection and diagram | Fold into card moves | Longer page |
| [📜 D32](#d32) | Command README diagram | Flowchart | Sequence or class diagram | No step order inside the module |
| [📜 D33](#d33) | Command README graph | No graph yet | Draw now | No graph until the phase ends |
| [📜 D34](#d34) | Exit codes text | As the code behaves | As the brief's draft | Tool failure code unstated in the table |
| [📜 D35](#d35) | Command README links | Existing targets | Pages that do not exist | Anchor depends on a heading |
| [📜 D36](#d36) | Test of write spacing | Times read in the test | `last_write_s` or `zip` | A tolerance |
| [📜 D37](#d37) | Invalid limits under mypy | `cast(int, ...)` | Change types or ignore | An untrue hint on one line |
| [📜 D38](#d38) | `WaitingMove` test data | In-memory register in the class | Helpers or board file | Helpers not shared |
| [📜 D39](#d39) | `WaitingMove` test failures | Stand-in switches | A new stand-in | Rate limit not named |
| [📜 D40](#d40) | Test lookup of items | `tool_id` and `moves_of` | Hard-coded ids | Two test methods |
| [📜 D41](#d41) | End-to-end fixtures | Own rows fixture and factories | Extend parent fixtures | Git set-up copied |
| [📜 D42](#d42) | Negative end-to-end cases | Also assert another moved | Assert no move only | Tests check more than named |
| [📜 D43](#d43) | End-to-end spacing | Stand-in timestamps | Fake clock | About one second of sleeping |
| [📜 D44](#d44) | State test layout | `tmp_path/checkout` | Another temporary folder | One more path level |
| [📜 D45](#d45) | State test cases | Parametrised per item | One whole comparison | Recompute per case |
| [📜 D46](#d46) | Extra column error case | Patch `move_item` | Leave untested | One extra test |
| [📜 D47](#d47) | Extra unlisted item case | `read_item` unreachable | Only `move_item` | One extra test |
| [📜 D48](#d48) | Card test data | One `_tool` helper | Items by hand or fixture | Defaults implied |
| [📜 D49](#d49) | Git history in sync tests | `commit-tree` and `update-ref` | Check out branches | Less familiar commands |
| [📜 D50](#d50) | Sync test table | One `ROWS` table | Two lists | Input and expectation mixed |
| [📜 D51](#d51) | Adapters covered | Only repair parametrised | All sync tests | One adapter elsewhere |
| [📜 D52](#d52) | Shared constants in tests | Import from move conftest | Copy | Coupled tests |
| [📜 D53](#d53) | Queued move test | Through real `BoardMove` | Write the cache file | Depends on `BoardMove` |
| [📜 D54](#d54) | Command help test | Match command rows | Search for the word | Depends on help layout |
| [📜 D55](#d55) | Missing configuration test | Non-zero and not unknown command | Assert the message | Message not pinned |

## <a id="d1"></a>📜 D1: Where the write limit lives

**Chosen:** `WritePace` in the move module, with no limit unless one is passed · **Where:** [`src/hscaffold/module/board/move/move.py:112`](../../../src/hscaffold/module/board/move/move.py#L112) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Pace in the move module | Changes no adapter, and the adapter's wait-and-retry still applies (I-T04-01) | In production nothing is spaced by the engine |
| A limit each adapter declares | BR-F6-07 says the pace follows the tool's own limit | The adapter interface was held by T6.10, and no specification gives a number |

**Trade-off:** the pace is tested but only the tests give it a limit. It was accepted in review and is a follow-up in [EXPLAIN.md](EXPLAIN.md).

**Revisit when:** the adapters can declare their write limit.

## <a id="d2"></a>📜 D2: Where the sync reads states

**Chosen:** the repository only · **Where:** [`src/hscaffold/module/board/sync/state/state.py:148-153`](../../../src/hscaffold/module/board/sync/state/state.py#L148-L153) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Repository and local cache | No call to the Git host; Done uses the start rule's definition of a merge | An open pull request is seen only through the engine's own cached In review |
| Read pull requests from the host | A1 names an open pull request | A second remote dependency and another failure path |

**Trade-off:** a pull request opened outside the engine with no local or remote commit for the ticket is not seen.

**Revisit when:** tickets are often opened or reviewed outside the engine.

## <a id="d3"></a>📜 D3: Order of commit and cached column

**Chosen:** test for a commit before the cached Running or In review column · **Where:** [`src/hscaffold/module/board/sync/state/state.py:91-96`](../../../src/hscaffold/module/board/sync/state/state.py#L91-L96) · **Source:** fix of K12, K08 and K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Commit first | Smallest change; a cached In review is still kept and nothing moves backwards | A cached Running no longer holds once a commit exists on any branch |
| Replay pending moves before recomputing | Keeps the previous order | A larger change to `BoardSync` |
| Drop only Running when committed | Narrow | A separate condition |

**Trade-off:** the commit is trusted over a cached Running.

**Revisit when:** a commit no longer means the ticket is ready for review.

## <a id="d4"></a>📜 D4: Which cached columns are kept

**Chosen:** Running and In review are kept until the ticket is merged · **Where:** [`src/hscaffold/module/board/sync/state/state.py:42`](../../../src/hscaffold/module/board/sync/state/state.py#L42) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Keep both | Today's behaviour of the bootstrap harness (D47); the cache holds only engine moves, so hand moves are still repaired | A stale engine column stays until the merge |
| Recompute everything | Simpler rule | In review would be lost for an open pull request with no local commit (see [D2](#d2)) |

**Trade-off:** the cache is partly an input, not only an output.

**Revisit when:** the sync reads pull requests from the host.

## <a id="d5"></a>📜 D5: What Planned means

**Chosen:** the plan is written, approved or not · **Where:** [`src/hscaffold/module/board/sync/state/state.py:112-121`](../../../src/hscaffold/module/board/sync/state/state.py#L112-L121) · **Source:** plan, confirmed by the person on 2026-12-23

| Option | For | Against |
| --- | --- | --- |
| ✅ Written | Matches FL-F6-01 step 3, T6.02's move and the bootstrap sync | A1 of UC-F6-02 says "approved" |
| Approved | Follows A1 literally | The sync would move a card back from Planned to Ready just after a move set it |

**Trade-off:** one sentence of A1 is not followed literally.

**Revisit when:** UC-F6-02 and FL-F6-01 are aligned on approval.

## <a id="d6"></a>📜 D6: What Running means

**Chosen:** the run journal exists · **Where:** [`src/hscaffold/module/board/sync/state/state.py:97-98`](../../../src/hscaffold/module/board/sync/state/state.py#L97-L98) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Journal exists | Follows FL-F6-01 steps 4 and 5 | A finished run stays Running until its commit |
| Only while tasks are not integrated | Shows work actually in progress | Those steps do not describe it |

**Trade-off:** the column does not tell a finished uncommitted run from a live one.

**Revisit when:** the flow gains a state between Running and In review.

## <a id="d7"></a>📜 D7: When a ticket is Ready in a sync

**Chosen:** every prerequisite merged, a ticket with none included · **Where:** [`src/hscaffold/module/board/sync/state/state.py:101-104`](../../../src/hscaffold/module/board/sync/state/state.py#L101-L104) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Every prerequisite, none included | A1 says so, and the bootstrap sync does it | The move step moves only tickets that had a prerequisite |
| Only tickets with prerequisites | Same rule as `WaitingMove` | A ticket with none would stay in Backlog |

**Trade-off:** the two rules differ on tickets with no prerequisite.

**Revisit when:** the specifications give one definition of Ready for both.

## <a id="d8"></a>📜 D8: Which waiting cards may move

**Chosen:** read the item first and move only from Backlog or no column, never a closed one · **Where:** [`src/hscaffold/module/board/move/waiting/waiting.py:80-83`](../../../src/hscaffold/module/board/move/waiting/waiting.py#L80-L83) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Read first | A card moved by hand is left as it is (BR-F6-07) | One extra call per ready ticket |
| Trust the local cache | Fewer calls | A hand move would be overwritten |

**Trade-off:** more reads. A degraded read falls back to the cache.

**Revisit when:** reads count against a tool's limit that matters.

## <a id="d9"></a>📜 D9: When unblocking runs

**Chosen:** only on Done, after the parents and before the closing, when the card was moved or degraded · **Where:** [`src/hscaffold/module/board/move/move.py:264-269`](../../../src/hscaffold/module/board/move/move.py#L264-L269) · **Source:** plan and read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Only on Done | Follows UC-F6-02 steps 6 and 7; only Done can complete a prerequisite | Parents of the unblocked tickets are not recomputed in the same move, and a Done move replayed later does not unblock |
| Recompute after every move | No lag | Extra calls that can change nothing |

**Trade-off:** parents catch up at their next move or a sync; the sync repairs a missed unblock.

**Revisit when:** BR-F6-07 names the parents of the blocked tickets.

## <a id="d10"></a>📜 D10: Failure during waiting moves

**Chosen:** stop at the first failure, queue that ticket and the later ready ones, print one line · **Where:** [`src/hscaffold/module/board/move/waiting/waiting.py:151-161`](../../../src/hscaffold/module/board/move/waiting/waiting.py#L151-L161) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Stop and queue | "Reported once"; the existing `PendingReplay` replays them | One ticket-specific refusal holds back the rest |
| Try every ticket | Others may succeed | One warning per ticket and more calls to a tool that is down |

**Trade-off:** later tickets wait for the next move.

**Revisit when:** refusals of single items become common.

## <a id="d11"></a>📜 D11: Where the tool error is caught

**Chosen:** `_move` lets it propagate and `unblock` catches it · **Where:** [`src/hscaffold/module/board/move/waiting/waiting.py:152-154`](../../../src/hscaffold/module/board/move/waiting/waiting.py#L152-L154) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ One catch in `unblock` | One place stops, queues and prints | `_move` is not safe without it |
| Catch in the helper and return a flag | The helper is self-contained | A flag to carry with the cache |

**Trade-off:** a contract between two methods of one class.

**Revisit when:** `_move` gains a second caller.

## <a id="d12"></a>📜 D12: When the ready list is built

**Chosen:** once, before any card moves · **Where:** [`src/hscaffold/module/board/move/waiting/waiting.py:145-149`](../../../src/hscaffold/module/board/move/waiting/waiting.py#L145-L149) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Once | Moving to Ready never makes a prerequisite Done, so the result is the same, and the tickets to keep pending are a slice | The list uses the cache as it was before the moves |
| Call `ready()` in the loop | Always current | No different result, and the slice is lost |

**Trade-off:** none with today's rules.

**Revisit when:** a move in this loop can change another ticket's readiness.

## <a id="d13"></a>📜 D13: Spacing algorithm

**Chosen:** a fixed minimum interval of 60 s divided by the limit · **Where:** [`src/hscaffold/module/board/move/pace/pace.py:60-73`](../../../src/hscaffold/module/board/move/pace/pace.py#L60-L73) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Fixed interval | One timestamp of state, never exceeds the limit | A small move cannot burst |
| Token bucket | Allows bursts | More state |
| Sliding window of the last minute | Uses the limit fully | Keeps a list of write times |

**Trade-off:** a move can take longer than the limit strictly needs.

**Revisit when:** large moves become too slow.

## <a id="d14"></a>📜 D14: What time a write is recorded at

**Chosen:** a fresh monotonic reading after any sleep · **Where:** [`src/hscaffold/module/board/move/pace/pace.py:72`](../../../src/hscaffold/module/board/move/pace/pace.py#L72) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Fresh reading | Two writes are never closer than the interval | A late wake-up adds drift |
| Previous time plus one interval | No drift | A late wake-up could bring two writes closer |

**Trade-off:** a little drift.

**Revisit when:** throughput near the limit matters.

## <a id="d15"></a>📜 D15: Shape of the Done branch

**Chosen:** one `if state == TicketState.DONE`, the `close-done` setting nested · **Where:** [`src/hscaffold/module/board/move/move.py:264-269`](../../../src/hscaffold/module/board/move/move.py#L264-L269) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ One block | Done is tested once, the order reads directly, unblocking ignores `close-done` | One nesting level |
| Two `if` blocks | Flat | Done tested twice |

**Trade-off:** one level of nesting.

**Revisit when:** more steps depend on Done with their own settings.

## <a id="d16"></a>📜 D16: Building the recomputed cache

**Chosen:** one `BoardCache` built from a dictionary of states · **Where:** [`src/hscaffold/module/board/sync/state/state.py:169-171`](../../../src/hscaffold/module/board/sync/state/state.py#L169-L171) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ One construction | One validation | The sort is written here as well as in `BoardCache` |
| `BoardCache.moved()` per record | Sorting stays in the model | A rebuild and sort per record |

**Trade-off:** duplicated sorting.

**Revisit when:** `BoardCache` changes its ordering.

## <a id="d17"></a>📜 D17: Parents in the recompute

**Chosen:** one loop over (epic, ticket) then (phase, epic) · **Where:** [`src/hscaffold/module/board/sync/state/state.py:154-167`](../../../src/hscaffold/module/board/sync/state/state.py#L154-L167) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ One loop | No repeated code; reuses `ParentColumn` | The order of the pairs matters |
| Two separate blocks | Order is explicit | Repetition |
| Reuse `ParentMove.follow` | Existing code | It calls the project tool and lives in the move folder |

**Trade-off:** an ordering dependency in a tuple.

**Revisit when:** the hierarchy gains a level.

## <a id="d18"></a>📜 D18: Shape of the column choice

**Chosen:** one ordered `if`/`elif` chain in an async helper · **Where:** [`src/hscaffold/module/board/sync/state/state.py:89-106`](../../../src/hscaffold/module/board/sync/state/state.py#L89-L106) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Lazy chain | The journal is read only when no earlier state applies | Reads are sequential and the helper is async |
| Read every started ticket first | The choice stays pure | More journal reads |

**Trade-off:** sequential reads.

**Revisit when:** a sync over a large board is slow.

## <a id="d19"></a>📜 D19: Cards needing no write

**Chosen:** one `_settle` helper returning `None` when a move is needed · **Where:** [`src/hscaffold/module/board/sync/card/card.py:141-173`](../../../src/hscaffold/module/board/sync/card/card.py#L141-L173) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ One helper | Rules written once, for the normal path and after a failure | The `Optional` return means "a move is needed" |
| A predicate plus recording branches | Explicit names | The rules appear twice |

**Trade-off:** a meaning carried by `None`.

**Revisit when:** a third outcome appears.

## <a id="d20"></a>📜 D20: Tool failure in alignment

**Chosen:** the first error is a local variable of `align`, caught around `_align_card`; refused reads and missing columns are caught nearer the call · **Where:** [`src/hscaffold/module/board/sync/card/card.py:279-309`](../../../src/hscaffold/module/board/sync/card/card.py#L279-L309) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Local variable | No state carries between alignments beyond the counters | The loop has three branches |
| Instance state | Shorter helpers signatures | State to reset |
| A control-flow signal | Flat loop | More types for one use |

**Trade-off:** a longer loop.

**Revisit when:** the loop needs another case.

## <a id="d21"></a>📜 D21: Finding listed items

**Chosen:** a dictionary by `tool_id`, once per alignment · **Where:** [`src/hscaffold/module/board/sync/card/card.py:279`](../../../src/hscaffold/module/board/sync/card/card.py#L279) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Dictionary | Constant-time lookup on a board of hundreds of records | One more structure |
| Linear search | Nothing extra | Quadratic over the board |

**Trade-off:** negligible memory.

**Revisit when:** not expected.

## <a id="d22"></a>📜 D22: Closed items in a sync

**Chosen:** a closed item is never written or reopened · **Where:** [`src/hscaffold/module/board/sync/card/card.py:161-165`](../../../src/hscaffold/module/board/sync/card/card.py#L161-L165) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Leave it | FL-F6-01: "without reopening it" | A closed card in a wrong column stays there |
| Move closed items too | The board matches the repository fully | It writes to an item the flow treats as finished |

**Trade-off:** the column of a closed card is not repaired.

**Revisit when:** the flow allows editing closed items.

## <a id="d23"></a>📜 D23: Cache of a sync

**Chosen:** rebuilt from an empty cache, written only when it differs · **Where:** [`src/hscaffold/module/board/sync/sync.py:250`](../../../src/hscaffold/module/board/sync/sync.py#L250) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Rebuild, compare, write | A damaged cache is repaired (UC-F6-02 5a); a second run changes no file, not even its time | Old pending moves are replaced by what the run finds |
| Update the old cache | Keeps history | A wrong entry could survive |

**Trade-off:** pending entries are recomputed, not preserved.

**Revisit when:** the cache holds data the repository and tool cannot give back.

## <a id="d24"></a>📜 D24: Pace and closes in a sync

**Chosen:** moves use a `WritePace` with no limit, closes use `BoardClosing` unpaced · **Where:** [`src/hscaffold/module/board/sync/sync.py:107`](../../../src/hscaffold/module/board/sync/sync.py#L107) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ As a Done move does today | No change to `BoardClosing`; the adapter retries within its limit | A large sync can hit the tool's limit |
| Pace the closes and give a number | Respects a limit | No specification gives one |

**Trade-off:** relies on the adapter.

**Revisit when:** adapters declare limits ([D1](#d1)).

## <a id="d25"></a>📜 D25: Dry run scope

**Chosen:** it reads the tool and writes nothing, and lists moves and item closes but not milestone closes · **Where:** [`src/hscaffold/module/board/sync/sync.py:254-256`](../../../src/hscaffold/module/board/sync/sync.py#L254-L256) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Read the tool | The preview compares with real cards | Fails when the tool is down |
| Offline preview from the cache | Works without the tool | The cache does not hold hand moves |

**Trade-off:** milestone closes are not previewed.

**Revisit when:** a preview of milestones is asked for.

## <a id="d26"></a>📜 D26: Dry run and close-done

**Chosen:** the dry run lists no close when `board.close-done` is off · **Where:** [`src/hscaffold/module/board/sync/sync.py:253-255`](../../../src/hscaffold/module/board/sync/sync.py#L253-L255) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Honour the setting | The preview matches a real run | A condition the interface states only for the real run; no test covers it |
| List every closable record | Reads step 7 literally | Shows closes that would not happen |

**Trade-off:** a small departure from the interface.

**Revisit when:** the interface states the dry run's rule.

## <a id="d27"></a>📜 D27: Structure of BoardSync

**Chosen:** `sync` loads and exits early, `_sync_board` does the work · **Where:** [`src/hscaffold/module/board/sync/sync.py:226-266`](../../../src/hscaffold/module/board/sync/sync.py#L226-L266) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Two methods | Both stay short | The numbered steps are split |
| One method | Steps in one place | A long method |

**Trade-off:** readers follow two methods.

**Revisit when:** more steps are added.

## <a id="d28"></a>📜 D28: Counting closes

**Chosen:** compare `is_closed` over the register before and after · **Where:** [`src/hscaffold/module/board/sync/sync.py:193-200`](../../../src/hscaffold/module/board/sync/sync.py#L193-L200) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Compare | `BoardClosing` unchanged; cascaded epics and phases are counted | Milestones are not counted |
| `BoardClosing` returns a count | Direct | Changes an unchanged file |
| Count adapter calls | Exact | Needs a wrapper around the adapter |

**Trade-off:** milestones are left out of the count.

**Revisit when:** `BoardClosing` changes anyway.

## <a id="d29"></a>📜 D29: Where the sync lives

**Chosen:** [`src/hscaffold/module/board/sync/sync.py`](../../../src/hscaffold/module/board/sync/sync.py) beside the move, and [`src/hscaffold/command/board/sync/sync.py`](../../../src/hscaffold/command/board/sync/sync.py) · **Where:** [`src/hscaffold/command/board/sync/sync.py:16`](../../../src/hscaffold/command/board/sync/sync.py#L16) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ New sub-folders | `command/board/` already held five Python files | Outside the roadmap row's area |
| Add to the existing folders | Fewer packages | Breaks the five-file rule |

**Trade-off:** the ticket touches more than its roadmap row, as the person's decision implies.

**Revisit when:** not expected.

## <a id="d30"></a>📜 D30: Module README, the waiting step

**Chosen:** step 4 of "How a card moves", later steps renumbered · **Where:** [`src/hscaffold/module/board/README.md:259-270`](../../../src/hscaffold/module/board/README.md#L259-L270) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Numbered step | Steps in the order they run | Renumbering |
| Separate subsection | Smaller change | The order is harder to see |

**Trade-off:** renumbered list.

**Revisit when:** not expected.

## <a id="d31"></a>📜 D31: Module README, the sync

**Chosen:** its own "How the sync works" subsection with a diagram · **Where:** [`src/hscaffold/module/board/README.md:288-319`](../../../src/hscaffold/module/board/README.md#L288-L319) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Own subsection | The sync is a full recompute, not one move | A longer page |
| Fold into card moves | One place | Two different flows mixed |

**Trade-off:** length.

**Revisit when:** the page is split.

## <a id="d32"></a>📜 D32: Command README diagram

**Chosen:** a flowchart from the command to its collaborators · **Where:** [`src/hscaffold/command/board/sync/README.md:75-85`](../../../src/hscaffold/command/board/sync/README.md#L75-L85) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Flowchart | Shows the call chain and three collaborators at a glance | No order of steps inside `BoardSync` |
| Sequence diagram | Shows order | Longer |
| Class diagram | Shows structure | The module README has the classes |

**Trade-off:** order is left to the text.

**Revisit when:** the order becomes hard to follow from the text.

## <a id="d33"></a>📜 D33: Command README graph

**Chosen:** the no-graph line, no graph file · **Where:** [`src/hscaffold/command/board/sync/README.md:106-108`](../../../src/hscaffold/command/board/sync/README.md#L106-L108) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ No graph yet | TKT-29: graphs are drawn when a phase ends | No graph meanwhile |
| Draw now | Complete page | Stale before the phase ends |

**Trade-off:** none beyond the wait.

**Revisit when:** P6 ends.

## <a id="d34"></a>📜 D34: Exit codes text

**Chosen:** exit 1 for a pending move or an unwritable cache; a refused close keeps exit 0 · **Where:** [`src/hscaffold/command/board/sync/README.md:97-105`](../../../src/hscaffold/command/board/sync/README.md#L97-L105) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ As the code behaves | Matches the code and the refused-close test | The code for a tool failure is not in the table |
| The brief's draft, with a failed close under 1 | Follows the brief | Wrong |
| Only the enum names | Short | Says nothing about causes |

**Trade-off:** the tool failure is described in prose only.

**Revisit when:** the README states the tool failure's code.

## <a id="d35"></a>📜 D35: Command README links

**Chosen:** link the group to its class and the module to the module README anchor · **Where:** [`src/hscaffold/command/board/sync/README.md:141-150`](../../../src/hscaffold/command/board/sync/README.md#L141-L150) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Existing targets | Links work now | The anchor depends on a heading |
| READMEs for the folders | Natural targets | Those pages do not exist |

**Trade-off:** a heading rename breaks the anchor.

**Revisit when:** those READMEs are written.

## <a id="d36"></a>📜 D36: Test of write spacing

**Chosen:** monotonic times read after each `wait()`, paired with `itertools.pairwise` · **Where:** [`tests/module/board/move/pace/test_pace.py:31-40`](../../../tests/module/board/move/pace/test_pace.py#L31-L40) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Own readings and `pairwise` | Checks observable spacing; passes ruff RUF007 and B905 | Needs a 0.02 s tolerance |
| `zip` of the list and its tail | Familiar | Ruff asks for `pairwise` |
| Read `last_write_s` | No clock in the test | Checks the pace's own bookkeeping |

**Trade-off:** a tolerance.

**Revisit when:** the test is unstable on a slow runner.

## <a id="d37"></a>📜 D37: Invalid limits under mypy

**Chosen:** `cast(int, writes_per_minute)` on the refused values · **Where:** [`tests/module/board/move/pace/test_pace.py:52`](../../../tests/module/board/move/pace/test_pace.py#L52) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Cast | Runtime values unchanged, confined to one line | Tells the type checker something untrue |
| Annotate the parameter `int` | No cast | False for 1.5 |
| `type: ignore` | Short | Silences the line |
| Widen the interface | No cast | Departs from the pinned interface |

**Trade-off:** one deliberate untruth.

**Revisit when:** the interface changes.

## <a id="d38"></a>📜 D38: WaitingMove test data

**Chosen:** the class builds its register in memory over the existing stand-in · **Where:** [`tests/module/board/move/waiting/test_waiting.py:22-79`](../../../tests/module/board/move/waiting/test_waiting.py#L22-L79) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Private helpers | One file, no disk or Git | Helpers cannot be shared |
| A helpers or conftest file | Shared | A new file |
| `make_root` with a board file | Real file | Needs disk and Git |

**Trade-off:** no sharing.

**Revisit when:** another class needs the same data.

## <a id="d39"></a>📜 D39: WaitingMove test failures

**Chosen:** the stand-in's unreachable and unauthorised switches, and removing an item · **Where:** [`tests/module/board/move/waiting/test_waiting.py:215-264`](../../../tests/module/board/move/waiting/test_waiting.py#L215-L264) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Existing switches | Real stand-in behaviour, including a failure on the second ticket | The rate-limit error is not exercised by name |
| A stand-in raising the rate-limit error | Names it | A new class |
| Change the existing stand-in | Small | The brief forbids it |

**Trade-off:** rate limiting is covered only as a tool error.

**Revisit when:** rate limits get their own handling.

## <a id="d40"></a>📜 D40: Test lookup of items

**Chosen:** `tool_id(roadmap_id)` and `moves_of(roadmap_id)` on the paced stand-in · **Where:** [`tests/module/board/move/move/waiting/stand_in_paced.py:28-40`](../../../tests/module/board/move/move/waiting/stand_in_paced.py#L28-L40) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Two methods | Readable, no dependency on row order | Test-only methods |
| Hard-coded tool ids | Nothing extra | Break when rows change |
| A helpers file | Shared | Not among the task's files |

**Trade-off:** more stand-in code.

**Revisit when:** not expected.

## <a id="d41"></a>📜 D41: End-to-end fixtures

**Chosen:** a rows fixture feeding the project and tool factories · **Where:** [`tests/module/board/move/move/waiting/conftest.py:23-34`](../../../tests/module/board/move/move/waiting/conftest.py#L23-L34) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Own factories | The spacing test passes its own rows | The Git set-up of the parent is copied |
| Extend the parent fixtures | No copy | Outside the task's files |
| Module constants | Simple | Rows could not be varied |

**Trade-off:** duplicated set-up.

**Revisit when:** the parent fixtures are next changed.

## <a id="d42"></a>📜 D42: Negative end-to-end cases

**Chosen:** also assert that another waiting ticket became Ready · **Where:** [`tests/module/board/move/move/waiting/test_ready.py:27-48`](../../../tests/module/board/move/move/waiting/test_ready.py#L27-L48) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Also assert a move | Fails before the feature exists and cannot pass by moving nothing | Checks more than the name says |
| Assert only no move | Focused | Passes with no feature |

**Trade-off:** broader tests.

**Revisit when:** not expected.

## <a id="d43"></a>📜 D43: End-to-end spacing

**Chosen:** the stand-in's monotonic timestamps, waiting moves only, 0.02 s tolerance, one adapter · **Where:** [`tests/module/board/move/move/waiting/test_spacing.py:18-46`](../../../tests/module/board/move/move/waiting/test_spacing.py#L18-L46) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Real timestamps | Uses the pinned interface | About one second of real sleeping |
| Inject a fake clock | Fast and exact | Not in the pinned interface |
| Time the whole call | Simple | Does not show the spacing of writes |

**Trade-off:** a slower test.

**Revisit when:** `WritePace` takes a clock.

## <a id="d44"></a>📜 D44: State test layout

**Chosen:** the checkout in `tmp_path/checkout`, the bare case in a sibling · **Where:** [`tests/module/board/sync/state/conftest.py:39`](../../../tests/module/board/sync/state/conftest.py#L39) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Sub-folders | Neither folder is inside the other | One more path level |
| Use `tmp_path` and another temporary folder | Shorter paths | A second fixture |

**Trade-off:** none of note.

**Revisit when:** not expected.

## <a id="d45"></a>📜 D45: State test cases

**Chosen:** one case per ticket and per parent · **Where:** [`tests/module/board/sync/state/test_state.py:41-54`](../../../tests/module/board/sync/state/test_state.py#L41-L54) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Parametrised | A failure names the ticket whose rule broke | Recompute runs once per case |
| One mapping comparison | Faster | Less precise failure |

**Trade-off:** test time.

**Revisit when:** the file is slow.

## <a id="d46"></a>📜 D46: Extra column error case

**Chosen:** patch `move_item` on the stand-in instance to raise the column error · **Where:** [`tests/module/board/sync/card/test_card.py:155-175`](../../../tests/module/board/sync/card/test_card.py#L155-L175) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Add the case | Covers behaviour the pinned interface states | Beyond the brief's list |
| Leave it untested | Follows the list | A branch with no test |
| Add a switch to the stand-in | No patching | The brief forbids it |

**Trade-off:** one extra test.

**Revisit when:** the stand-in gains that switch.

## <a id="d47"></a>📜 D47: Extra unlisted item case

**Chosen:** `read_item` fails as unreachable, and that and the later records are kept pending · **Where:** [`tests/module/board/sync/card/test_card.py:236-252`](../../../tests/module/board/sync/card/test_card.py#L236-L252) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Add the case | Pins the read branch the listed cases do not reach | One extra test |
| Test pending through `move_item` only | Fewer tests | The read branch is untested |

**Trade-off:** one extra test.

**Revisit when:** not expected.

## <a id="d48"></a>📜 D48: Card test data

**Chosen:** a `_tool` helper that puts every card in its target, each test naming the differences · **Where:** [`tests/module/board/sync/card/test_card.py:68-93`](../../../tests/module/board/sync/card/test_card.py#L68-L93) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ One helper | Shorter tests | Defaults implied by `TARGETS` |
| Items by hand in each test | Explicit | Repetition |
| A conftest fixture | Shared | Outside the task's files |

**Trade-off:** implied defaults.

**Revisit when:** not expected.

## <a id="d49"></a>📜 D49: Git history in sync tests

**Chosen:** `commit-tree` and `update-ref`, with `main` staying checked out · **Where:** [`tests/module/board/sync/sync/conftest.py:40-44`](../../../tests/module/board/sync/sync/conftest.py#L40-L44) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Plumbing | The working tree is never touched, so `git status` assertions hold | Less familiar |
| Check out branches and commit | Familiar | Disturbs the working tree |

**Trade-off:** readability.

**Revisit when:** not expected.

## <a id="d50"></a>📜 D50: Sync test table

**Chosen:** one `ROWS` table for records, items and expected columns · **Where:** [`tests/module/board/sync/sync/conftest.py:23`](../../../tests/module/board/sync/sync/conftest.py#L23) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ One table | The two cannot drift apart | Mixes input and expectation |
| Separate lists | Clear roles | Can drift |

**Trade-off:** mixed table.

**Revisit when:** not expected.

## <a id="d51"></a>📜 D51: Adapters covered

**Chosen:** `adapter_id` defaults to one adapter, only the repair tests run over the list · **Where:** [`tests/module/board/sync/sync/test_repair.py:23`](../../../tests/module/board/sync/sync/test_repair.py#L23) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Repair only | Faster, and criterion 9 asks for each adapter on the hand-moved card | Other behaviours run with one adapter id |
| Parametrise the fixture | Full coverage | Every sync test runs seven times |

**Trade-off:** narrower coverage elsewhere.

**Revisit when:** adapters differ in behaviour the sync depends on.

## <a id="d52"></a>📜 D52: Shared constants in tests

**Chosen:** import `HARNESS_YAML` and `ADAPTER_IDS` from the move tests' conftest · **Where:** [`tests/module/board/sync/sync/conftest.py:19`](../../../tests/module/board/sync/sync/conftest.py#L19) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Import | No duplication | A change there affects these tests |
| Copy | Independent | Duplication |

**Trade-off:** coupling.

**Revisit when:** the two suites need different values.

## <a id="d53"></a>📜 D53: Queued move test

**Chosen:** queue the In review move through the real `BoardMove` with an unreachable stand-in, over a cached Running · **Where:** [`tests/module/board/sync/sync/test_repair.py:74-89`](../../../tests/module/board/sync/sync/test_repair.py#L74-L89) · **Source:** fix of K12, K08 and K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Real move | Reproduces the real failure path and asserts the pending entry first | Depends on `BoardMove` |
| Write the cache file | Isolated | Not the path that failed |

**Trade-off:** coupling to the move.

**Revisit when:** not expected.

## <a id="d54"></a>📜 D54: Command help test

**Chosen:** match the command rows of `board --help` with a regular expression · **Where:** [`tests/command/board/sync/test_sync.py:11-18`](../../../tests/command/board/sync/test_sync.py#L11-L18) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Match rows | Cannot pass on the `--sync` option alone | Depends on the help layout |
| Search for the word | As the `create` test does | Already passed without the feature |

**Trade-off:** sensitive to layout.

**Revisit when:** Typer changes its help layout.

## <a id="d55"></a>📜 D55: Missing configuration test

**Chosen:** non-zero exit and no "No such command" in the output · **Where:** [`tests/command/board/sync/test_sync.py:45-51`](../../../tests/command/board/sync/test_sync.py#L45-L51) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Both checks | An unknown command cannot pass it | The message is not asserted |
| Exit code only | Short | Already passed for an unknown command |
| Assert the refusal message or exception | Exact | The brief does not pin how it is shown |

**Trade-off:** a looser assertion.

**Revisit when:** the output of a refusal is specified.

## 🧐 Assumptions behind the choices

None.
