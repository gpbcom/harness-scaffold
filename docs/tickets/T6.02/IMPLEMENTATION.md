# 🎫 T6.02: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A move never changes a tracked file ([BR-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md), acceptance criterion 2 of [TICKET.md](TICKET.md)).
- A tool that is down never stops a run, and the move is reported once, kept and replayed ([UC-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md), acceptance criterion 3).
- Every adapter reads one column mapping ([BR-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md), [REQ-T04-05](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md)).
- A second run changes nothing and every call has a time limit ([reliability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)); the same bytes on every system ([platforms](../../specs/05-non-functional/platforms.md#measure)); no credential logged or cached ([security](../../specs/05-non-functional/security.md#measure)).
- Pydantic models with no `@classmethod`, the layer order and at most five Python files per folder ([AGENT.md](../../../AGENT.md)).
- A file held by another ticket is not touched (TKT-16), which the plan applied to the ticket module's README.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How the ticket commands reach the board | One `BoardMove.step` call, not yet wired | Wire the four calls in this ticket | No card moves in real use yet |
| [📜 D2](#d2) | Where the column, closed flag and pending moves live | Untracked cache in the Git folder | A file in the working tree | State is local to a clone |
| [📜 D3](#d3) | How the cache file code is shared with the claims file | Its own Git folder lookup in `BoardCacheFile` | A shared base class | The lookup exists twice |
| [📜 D4](#d4) | What a failed move does to a run | Never raise: an outcome and a queued move | Raise to the ticket command | The caller must read the outcome to know |
| [📜 D5](#d5) | When pending moves are replayed | By the next move | A `board sync` command | A move waits until another one happens |
| [📜 D6](#d6) | The column of an epic and of a phase | Computed from the children's cached states | Running as soon as any child has left Backlog | An unknown child counts as Backlog |
| [📜 D7](#d7) | What decides that a parent is closed | The closed flags in the cache | Ask the tool | A partial cache leaves parents open |
| [📜 D8](#d8) | How a missing column is detected | `check_columns` before each move, and the column error too | Only catch the error of `move_item` | One more adapter call per move |
| [📜 D9](#d9) | A degraded move and a repeated move | Record a degraded move as made; skip a repeat | Queue a degraded move | The cache may say a state the tool does not show |
| [📜 D10](#d10) | The shape of the new settings | Two optional sections, absent unless written | Sections always filled with defaults | Callers handle `None` |
| [📜 D11](#d11) | The time limit of a move | The adapters' client limits | A timer in `BoardMove` | `BoardMove` does not enforce the 10 s itself |
| [📜 D12](#d12) | Narrowing `Optional` from `register.find` in tests | `assert record is not None` | A helper that returns a record | Two repeated lines per test |
| [📜 D13](#d13) | Checking that the write error quotes no content | Remove the cache path, then check | Change the error message | A leak equal to part of the path is missed |

## <a id="d1"></a>📜 D1: How the ticket commands reach the board

**Chosen:** a single entry point, `step(ticket_id, TicketStep)`, with the four named steps; the calls are left to later · **Where:** [`src/hscaffold/module/board/move/move.py:299-311`](../../../src/hscaffold/module/board/move/move.py#L299-L311) · **Source:** plan, approved by the person

| Option | For | Against |
| --- | --- | --- |
| ✅ One call, wiring deferred | Keeps off [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md), which T5.24 holds (TKT-16, TKT-29) | AC1 and AC3 are proved at module level only, and no run-journal entry is written |
| Wire `TicketPlanning`, `TicketRun` and the finish now | Meets the ticket's deliverable in full | A task may not take a file another ticket holds |

**Trade-off:** the feature is built but inert until the calls are added. Only the four steps named by the ticket exist, and a new item's first column is not set.

**Revisit when:** T5.24 has merged.

## <a id="d2"></a>📜 D2: Where the column, closed flag and pending moves live

**Chosen:** `<git-dir>/hscaffold/board-items.json`, following a worktree's `gitdir:` line · **Where:** [`src/hscaffold/module/board/move/cache/cache.py:50-80`](../../../src/hscaffold/module/board/move/cache/cache.py#L50-L80) · **Source:** specifications (Proposed), plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Cache in the Git folder | Git can never track it (BR-F6-02, AC2); same place and lookup as the claims file ([`src/hscaffold/module/board/claim/file/file.py:49`](../../../src/hscaffold/module/board/claim/file/file.py#L49)) | Each clone has its own view; the code follows `gitdir:` to the worktree's own Git folder, so worktrees do not share the cache |
| A git-ignored file in the working tree | Visible to the person | Relies on an ignore entry staying right, so one mistake breaks BR-F6-02 |
| Columns in the tracked board file | Shared by every clone | BR-F6-02 forbids a move changing a tracked file |

**Trade-off:** a fresh clone or another worktree knows no column, which shows in D7.

**Revisit when:** `board sync` is built and can rebuild the cache (UC-F6-02 5a), or worktrees must share one cache.

## <a id="d3"></a>📜 D3: How the cache file code is shared with the claims file

**Chosen:** a second copy of the Git folder lookup · **Where:** [`src/hscaffold/module/board/move/cache/cache.py:50-68`](../../../src/hscaffold/module/board/move/cache/cache.py#L50-L68) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ A copy in `BoardCacheFile` | No change to T6.09's claim code; the plan says the folder is found as `ClaimFile` finds it | AGENT.md asks for similar logic to be written once, and [`src/hscaffold/module/board/claim/file/file.py:49`](../../../src/hscaffold/module/board/claim/file/file.py#L49) holds the same lookup |
| A base class for both file classes | Follows that AGENT.md rule | Would change the claim files of another ticket |

**Trade-off:** duplicated code. The reason for not sharing it was not recorded, so it is an open point.

**Revisit when:** A third class needs the Git folder, or either lookup needs a fix.

## <a id="d4"></a>📜 D4: What a failed move does to a run

**Chosen:** `move` returns a `BoardMoveOutcome` and reports on the console · **Where:** [`src/hscaffold/module/board/move/move.py:188-232`](../../../src/hscaffold/module/board/move/move.py#L188-L232) · **Source:** UC-F6-02 4a and 4b, plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Return an outcome | A run is never stopped (AC3); one line per failed move | A caller that ignores the result learns nothing beyond the console line |
| Raise and let each command catch | Errors cannot be ignored silently | Each of the four call sites would repeat the handling, and a missed one stops a run |

**Trade-off:** failures are soft by design.

**Revisit when:** A command needs to act on a failure, for example to write the run-journal entry.

## <a id="d5"></a>📜 D5: When pending moves are replayed

**Chosen:** each move first replays the others, one pending move per id, the latest winning · **Where:** [`src/hscaffold/module/board/move/replay/replay.py:65-80`](../../../src/hscaffold/module/board/move/replay/replay.py#L65-L80) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Replay at the next move | Needs no new command; the roadmap row names only the moves | If no further move happens, it stays pending; the replay does not follow parents or close (follow-up) |
| Build `hscaffold board sync` | Also repairs a missing cache and refused closes | No roadmap row names it (TKT-8) |

**Trade-off:** eventual, not immediate, consistency. A failed replay is logged at WARNING and not printed again.

**Revisit when:** A ticket is given `board sync`, or the replay follow-up is done.

## <a id="d6"></a>📜 D6: The column of an epic and of a phase

**Chosen:** Done when all are Done; else Running when one is planned, running or in review, or some are Done; else Ready when one is Ready; else Backlog · **Where:** [`src/hscaffold/module/board/column/parent/parent.py:35-57`](../../../src/hscaffold/module/board/column/parent/parent.py#L35-L57) · **Source:** plan, BR-F6-06

| Option | For | Against |
| --- | --- | --- |
| ✅ The rule above | A parent whose children only wait never shows Running (AC6) | A child with no cache entry counts as Backlog ([`src/hscaffold/module/board/move/parent/parent.py:95`](../../../src/hscaffold/module/board/move/parent/parent.py#L95)), which can understate progress |
| Running as soon as any child is not in Backlog | Simpler | Would show a parent with only Ready children as Running, against AC6 |

**Trade-off:** a conservative column on a clone with a partial cache.

**Revisit when:** `sync` can read the real states from the tool.

## <a id="d7"></a>📜 D7: What decides that a parent is closed

**Chosen:** a parent is closed only when every child is marked closed in this cache; a refused close is reported and not queued · **Where:** [`src/hscaffold/module/board/move/closing/closing.py:84-104`](../../../src/hscaffold/module/board/move/closing/closing.py#L84-L104) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Closed flags of the cache | No extra call to the tool; a second run does not close twice | A sibling closed from another clone is not known here, so the parent stays open |
| Read the children's state from the tool | Right on any clone | More calls per move; no reason for rejecting it was recorded, so this is an open point |

**Trade-off:** simplicity and fewer calls over completeness across clones.

**Revisit when:** Several clones close tickets of one epic, or `sync` is built.

## <a id="d8"></a>📜 D8: How a missing column is detected

**Chosen:** check first, and treat `SEProjectToolColumnError` of `move_item` the same way · **Where:** [`src/hscaffold/module/board/column/column.py:58-77`](../../../src/hscaffold/module/board/column/column.py#L58-L77) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Check, then move | No move is attempted and the message names state and column (AC4) | An extra call per move |
| Only catch the error | One call less | Depends on each adapter raising it before changing anything |

**Trade-off:** one call for a clear refusal. The parent moves do not make this check (follow-up).

**Revisit when:** The call count matters under a tool's rate limit.

## <a id="d9"></a>📜 D9: A degraded move and a repeated move

**Chosen:** a `Degradation` records the state and prints one warning; the same state with nothing pending makes no call · **Where:** [`src/hscaffold/module/board/move/move.py:226-230`](../../../src/hscaffold/module/board/move/move.py#L226-L230) · **Source:** plan, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Record it as moved | A tool that cannot make transitions is not retried for ever | The cached column may differ from the tool's |
| Queue it as pending | The cache stays truthful | Every later move would retry an operation the tool cannot do |

**Trade-off:** the person makes the move by hand from the warning. The skip of a repeat ([`src/hscaffold/module/board/move/move.py:338-342`](../../../src/hscaffold/module/board/move/move.py#L338-L342)) meets the reliability budget, but does not repair a card moved by hand on the tool.

**Revisit when:** `sync` compares the cache with the tool.

## <a id="d10"></a>📜 D10: The shape of the new settings

**Chosen:** `project-management.columns` and `board` are `Optional`, with the defaults applied where they are read · **Where:** [`src/hscaffold/module/board/column/column.py:43-46`](../../../src/hscaffold/module/board/column/column.py#L43-L46) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Optional sections | Existing `harness.yaml` files load and are written unchanged, as `rules`, `specs` and `team` do | `None` handling in [`src/hscaffold/module/board/column/column.py:43-46`](../../../src/hscaffold/module/board/column/column.py#L43-L46) and [`src/hscaffold/module/board/move/move.py:257`](../../../src/hscaffold/module/board/move/move.py#L257) |
| Always present with defaults | No `None` checks | Would change what is written for existing files |

**Trade-off:** two `None` checks for unchanged files.

**Revisit when:** A third reader of either section appears.

## <a id="d11"></a>📜 D11: The time limit of a move

**Chosen:** no timer of its own, since the adapter interface is synchronous · **Where:** [`src/hscaffold/module/board/move/move.py:213`](../../../src/hscaffold/module/board/move/move.py#L213) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Rely on the adapters | No thread or cancellation around a synchronous call | The 10 s of UC-F6-02 depends on each adapter's client, and no test measures it |
| A limit inside `BoardMove` | One place to hold the budget | A synchronous call cannot be cancelled without extra machinery |

**Trade-off:** the budget lives in the adapters.

**Revisit when:** An adapter is found to exceed it, or the interface becomes asynchronous.

## <a id="d12"></a>📜 D12: Narrowing `Optional` from `register.find` in tests

**Chosen:** a local variable and an assert in each test · **Where:** [`tests/module/board/move/closing/test_closing.py:23-24`](../../../tests/module/board/move/closing/test_closing.py#L23-L24), [`tests/module/board/move/parent/test_parent.py:26-27`](../../../tests/module/board/move/parent/test_parent.py#L26-L27) · **Source:** worker K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Local record and assert | No new file, a clear failure, no type check switched off | Repeated lines |
| A helper method or a `helpers.py` function | Written once | A new function, and a `helpers.py` is one more file in the folder |
| `typing.cast` | One line | Switches the check off and hides a missing record |
| Index `register.items` by position | No `Optional` | Ties the test to the order of the items |

**Trade-off:** repetition for explicit failures.

**Revisit when:** Many more tests need the same record.

## <a id="d13"></a>📜 D13: Checking that the write error quotes no content

**Chosen:** strip the path from the message before looking for content · **Where:** [`tests/module/board/move/cache/test_cache.py:118-120`](../../../tests/module/board/move/cache/test_cache.py#L118-L120) · **Source:** worker K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Strip the path first | Independent of where pytest puts `tmp_path`, which contained `T6.02`; both contents still checked | The blind spot above |
| Use an id unlikely to be in a path | No message handling | Only makes a clash less likely |
| Drop the `T6.02` assertion | Simpler | The cache content would no longer be checked |
| Change the message so it names no path | No clash | Breaks the pinned interface and loses useful information |

**Trade-off:** a negligible blind spot.

**Revisit when:** The message gains anything built from the content.

## 🧐 Assumptions behind the choices

- The calls from the ticket commands and the run-journal entry are not wired, and the person approved the plan with this marked: supports [D1](#d1).
- Only four ticket steps exist and a new item's first column is not built: supports [D1](#d1).
- The cache path, column keys, default names, `close-done` and the 10 s limit are Proposed in the specifications and followed as written: supports [D2](#d2), [D10](#d10) and [D11](#d11).
- A missing or damaged cache starts empty, with a warning: supports [D2](#d2).
- "Reported once" is one console line per failed move: supports [D4](#d4) and [D5](#d5).
- `hscaffold board sync` is not built: supports [D5](#d5).
- A child with no cache entry counts as Backlog: supports [D6](#d6).
- A ticket whose Done move is pending is not closed, and a refused close is not queued: supports [D7](#d7).
- `check_columns` runs before each move: supports [D8](#d8).
- A `Degradation` is recorded as moved, and a repeat makes no call: supports [D9](#d9).
- `assert record is not None` adds no file and switches off no check: supports [D12](#d12).
- The error names the cache path and never the content: supports [D13](#d13).
