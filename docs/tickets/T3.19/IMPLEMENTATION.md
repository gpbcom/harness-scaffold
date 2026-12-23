# 🎫 T3.19: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A move that blocks nothing changes the board as before, and the existing tests pass unchanged (D47, [TICKET.md](TICKET.md)).
- Moving a card never changes a tracked file (BR-F6-02), so pending moves cannot be written to [`.claude/github.json`](../../../.claude/github.json).
- The extra moves are paced and none is dropped (BR-F6-07).
- No module-level code, one class per file and the harness typing rules apply to the new code and tests (AGENT.md: `JsonTypes.Object`, no `Any` or `object`).
- The full `sync` stays as the repair for a missed move ([TICKET.md](TICKET.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where refused writes are kept | `pending` in the local cache | The tracked file | A pending move is lost with the cache, `sync` repairs it |
| [📜 D2](#d2) | Reaction to a refused extra write | Stop at the first refusal, keep the rest pending | Retry each write | Later writes wait for the next move |
| [📜 D3](#d3) | Reaction to a refused own move | Record pending, re-raise unchanged | Wrap it, or swallow it | A pending own move brings no dependents yet |
| [📜 D4](#d4) | Who picks the extra moves | New pure `DependentMoves` class | Logic inside `Board` | One more file and class |
| [📜 D5](#d5) | Which dependents move | Only cards cached in Backlog | Every Ready dependent | A missed card waits for `sync` |
| [📜 D6](#d6) | Order of the extra parent moves | Epics, then phases, in a list | Per ticket, or a set | Linear lookup |
| [📜 D7](#d7) | How `pending` is stored in `BoardState` | A key of `data`, popped on save | A separate attribute | `save` must remember to drop it |
| [📜 D8](#d8) | How the tests are built | Real `board.py` child processes with `gh` stand-ins | Reuse `recording_gh` | A second stand-in |
| [📜 D9](#d9) | Test helpers | Private methods, module functions in one file | `helpers.py` or `conftest.py` | Follow-up tidying |
| [📜 D10](#d10) | Where the rule is described | Folded into TKT-17's Rule bullet | A new bullet | A longer bullet |

## <a id="d1"></a>📜 D1: Where refused writes are kept

**Chosen:** `pending` in the local cache [`.git/erp/board-items.json`](../../../.git/erp/board-items.json) · **Where:** [`board_state.py:121-128`](../../../.claude/scripts/bootstrap_harness/github/board/state/board_state.py#L121-L128), [`board_state.py:155`](../../../.claude/scripts/bootstrap_harness/github/board/state/board_state.py#L155) · **Source:** K05, plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Local cache | BR-F6-02 forbids a tracked change, and columns already live there | Lost if the cache is deleted |
| Tracked [`.claude/github.json`](../../../.claude/github.json) | Survives a clone | A move would change a tracked file |

**Trade-off:** a lost cache loses the pending list, but `sync` recomputes every column.

**Revisit when:** BR-F6-02 changes.

## <a id="d2"></a>📜 D2: Reaction to a refused extra write

**Chosen:** `_follow` stops at the first refusal and keeps that move and the rest pending · **Where:** [`board.py:157-181`](../../../.claude/scripts/bootstrap_harness/github/board/board.py#L157-L181) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Stop and keep pending | No further write against a throttled tool, one report | The rest waits for the next move or `sync` |
| Retry inside `_follow` | Fewer pending moves | GithubClient already waits on its throttle, so a retry would add waiting |
| Catch around the whole loop | Simpler | Loses the moves left unless they are listed |

**Trade-off:** a late card, never a lost one.

**Revisit when:** the follow-up on a second `_follow` call after a stop is done.

## <a id="d3"></a>📜 D3: Reaction to a refused own move

**Chosen:** record it pending, save, log ERROR and re-raise the `SystemExit` · **Where:** [`board.py:582-589`](../../../.claude/scripts/bootstrap_harness/github/board/board.py#L582-L589) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Record and re-raise | Exit code and message stay as before (D47) | The dependents of a replayed Done move do not follow |
| Wrap in a new exception | A richer message | Changes the exit contract |
| Swallow it | Calm | Hides a failure the person must see |

**Trade-off:** the failure stays visible and the move is not lost.

**Revisit when:** the follow-up on parent writes is done.

## <a id="d4"></a>📜 D4: Who picks the extra moves

**Chosen:** a pure `DependentMoves` class, with no I/O · **Where:** [`dependent_moves.py:11-98`](../../../.claude/scripts/bootstrap_harness/github/board/dependents/dependent_moves.py#L11-L98) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ New class | Testable alone ([`test_dependent_moves.py`](../../../tests/harness/board/dependents/test_dependent_moves.py)), one class per file | One more file |
| Inside `Board` | No new file | `board.py` is already long, and the choice would need GitHub calls to test |

**Trade-off:** a small extra class for isolated tests. The reason for rejecting the alternative is inferred from the layout, not stated by a worker.

**Revisit when:** the selection needs data the class does not hold.

## <a id="d5"></a>📜 D5: Which dependents move

**Chosen:** a dependent moves only if the judge computes Ready and the cache holds Backlog · **Where:** [`dependent_moves.py:82`](../../../.claude/scripts/bootstrap_harness/github/board/dependents/dependent_moves.py#L82) · **Source:** plan, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Backlog only | Leaves a hand move alone, as D47 asks, and `sync` still repairs it | A card missed earlier stays until `sync` |
| Every Ready dependent | Repairs more | Overwrites a person's hand move |

**Trade-off:** safety over completeness. **Revisit when:** a hand move proves rare and missed cards common.

## <a id="d6"></a>📜 D6: Order of the extra parent moves

**Chosen:** epics of all moved tickets, then phases, de-duplicated in a list; dependents read from the roadmap rows · **Where:** [`dependent_moves.py:88-96`](../../../.claude/scripts/bootstrap_harness/github/board/dependents/dependent_moves.py#L88-L96) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ List, epics then phases | Deterministic, matches the tests | Linear lookup, fine at this size |
| A set | Fast | Loses order |
| Per ticket, epic then phase | Close to `move` | Another order, no specification fixes either |

**Trade-off:** no specification fixes the order, so this one is a choice. **Revisit when:** a specification sets one.

## <a id="d7"></a>📜 D7: How `pending` is stored in `BoardState`

**Chosen:** `data["pending"]`, popped from the copy written to the tracked file · **Where:** [`board_state.py:59`](../../../.claude/scripts/bootstrap_harness/github/board/state/board_state.py#L59), [`board_state.py:155`](../../../.claude/scripts/bootstrap_harness/github/board/state/board_state.py#L155) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Key of `data` | A live view like the other properties | `save` must drop the key |
| A separate attribute | No leak risk | Differs from the other views |

**Trade-off:** one line in `save`, pinned by `test_the_tracked_file_never_holds_pending`. **Revisit when:** more local-only keys appear.

## <a id="d8"></a>📜 D8: How the tests are built

**Chosen:** `board.py` run as a child process against `gh` stand-ins that log `<time> <json>`, and fail by a flag file or by item ids · **Where:** [`helpers.py:61-108`](../../../tests/harness/board/unblocking/helpers.py#L61-L108) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ New stand-ins | Timestamps for the spacing test, deterministic refusals, no `GithubClient.THROTTLED` wait | A second stand-in |
| Reuse `recording_gh` | Nothing new | No timestamps |
| Fail after N calls, or by an environment variable | Simple | Less deterministic than item ids |

**Trade-off:** more helper code for real flows, as the repository prefers real things to mocks. **Revisit when:** the two stand-ins can be merged.

## <a id="d9"></a>📜 D9: Test helpers and layout

**Chosen:** the fixture is built by private methods and class attributes ([`test_dependent_moves.py:15`](../../../tests/harness/board/dependents/test_dependent_moves.py#L15)); `a_config` and `write_cache` are module functions ([`test_board_state.py:14-22`](../../../tests/harness/board/state/test_board_state.py#L14-L22)); the unblocking tests share [`helpers.py`](../../../tests/harness/board/unblocking/helpers.py) · **Source:** K01, K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Inside the file | A single file needs no sharing, and K02 could change only its own file | Module-level functions, flagged by the review |
| `helpers.py` or `conftest.py` | Cleaner | K02 was not allowed to add one |
| Module constants | Short | Nothing at module level is allowed |

**Trade-off:** tidiness for scope. **Revisit when:** the tidying follow-up is done.

## <a id="d10"></a>📜 D10: Where the rule is described

**Chosen:** folded into the existing Rule bullet of TKT-17 and the Check names the folder · **Where:** [`tkt-17.md:14-22`](../../../docs/harness/rules/tkt-17.md#L14-L22), [`tkt-17.md:40-42`](../../../docs/harness/rules/tkt-17.md#L40-L42) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Extend the bullet | Page shape unchanged | A longer bullet |
| A new bullet | Easier to read | Changes the shape |

**Trade-off:** length for stability. **Revisit when:** the bullet grows further.

## 🧐 Assumptions behind the choices

- K04: parents are ordered epics then phases: supports [D6](#d6).
- K05: `data['pending']` always exists: supports [D7](#d7).
- K06: replay reads `board-items.json`, so a refused extra move is not lost: supports [D2](#d2) and [D3](#d3).
- K03: Done is made by committing on develop, as `test_board_sync` does: supports [D8](#d8).
- K07: the Rule text matches `board.py` and `GithubClient`: supports [D10](#d10).
