# 🎫 T4.14: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The adapter implements the interface of T4.08 and passes its contract suite on a recorded API, never the real Notion in CI ([TICKET.md](TICKET.md), acceptance criteria 1 and 2).
- Standard library only for the HTTP client, no new dependency (brief of K07, [`PLAN.md`](PLAN.md)).
- The token is never written to a file, a log or an error, and a missing one is named (acceptance criterion 7, REQ-T08-03).
- Nothing in the specifications names the database, the property names or the placement of a phase: the most conservative reading is taken and recorded as an assumption (TKT-8).
- The raise-log convention: log at `ERROR` just before each `raise` ([`AGENT.md`](../../../AGENT.md), `raise-log`).
- One class per file and at most five files per folder ([`AGENT.md`](../../../AGENT.md), File shape).
- A project that does not choose Notion sees no change (acceptance criterion 8).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How the client talks HTTP | `urllib.request`, `HTTPError` caught first | `http.client` or a new library | More status-handling code |
| [📜 D2](#d2) | Where errors are logged | At each raise site | Inside the error builders | A few repeated log lines |
| [📜 D3](#d3) | What an unreachable error quotes | The exception class name | The OS error text | Less detail on the cause |
| [📜 D4](#d4) | Which failures count as unreachable | One outer `try` over `OSError` and `HTTPException` | A narrower catch | A deeper nest |
| [📜 D5](#d5) | How project-tool errors are raised | Explicit log then `raise` | `raise self._error(...)` | A few lines per site |
| [📜 D6](#d6) | The schema of the database | Cached, reset after a PATCH of the database | Read before every operation | A stale schema if edited during a run |
| [📜 D7](#d7) | The database id in a path | `quote(..., safe="")` in `_schema` and `_query` | Escape in `NotionClient.request` | The escaping is written twice |
| [📜 D8](#d8) | Relations as roadmap IDs | Read each related page not in the batch | Show raw page ids | One extra GET per related page |
| [📜 D9](#d9) | Creating a page | One POST, status only when the backlog option exists | Always set the status, or create then PATCH | A page may carry no status |
| [📜 D10](#d10) | Shared private helpers | `_query`, `_read_page`, `_patch_page`, `_item`... | Inline calls or a second class | A long file |
| [📜 D11](#d11) | Typing of option lists in tests | `List[JsonValue]` | `cast` or `type: ignore` | None noted |
| [📜 D12](#d12) | The truncated-answer test | A one-shot raw socket server | A mode in the stand-in | Socket code in the test |
| [📜 D13](#d13) | How the READMEs document the adapter | Tables, the real messages, capabilities as needed | Prose lists, or claiming the grants are read | Text can drift from the code |

## <a id="d1"></a>📜 D1: How the client talks HTTP

**Chosen:** `urllib.request`, with `HTTPError` caught first and its body and `Retry-After` read from it · **Where:** [`client.py:166`](../../../src/hscaffold/adapter/pm/notion/client/client.py#L166) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ `urllib.request` | Standard library only, as the brief requires | More code to read a status from an `HTTPError` |
| `http.client` | Standard library | Lower level, so more code again (no reason beyond this was given) |
| A new HTTP library | Less code | A new dependency, which the brief forbids |

**Trade-off:** a little more status handling for no dependency.

**Revisit when:** another adapter needs the same client and a shared one is worth a dependency.

## <a id="d2"></a>📜 D2: Where errors are logged

**Chosen:** the builders [`_unauthorised`](../../../src/hscaffold/adapter/pm/notion/client/client.py#L83) and [`_unreachable`](../../../src/hscaffold/adapter/pm/notion/client/client.py#L97) do not log, and each raise site logs at `ERROR` just before it · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Log at the raise site | The `raise-log` scanner wants the log directly before each `raise` | Repeated log lines |
| Log inside the builders | One line of logging | The scanner would flag every `raise` |

**Trade-off:** repeated lines for a passing convention test.

**Revisit when:** the scanner learns to accept a logging builder.

## <a id="d3"></a>📜 D3: What an unreachable error quotes

**Chosen:** only the exception class name for an `OSError` cause, in [`_send`](../../../src/hscaffold/adapter/pm/notion/client/client.py#L166) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Class name | Nothing token-related can leak (REQ-T08-03) | The cause is less detailed |
| The OS error text | More detail | Could quote something sensitive |

**Trade-off:** less diagnostic detail for safety. The review found a case this does not cover, a token with a line break whose `ValueError` quotes the header (first follow-up).

**Revisit when:** the token check of the follow-up is added.

## <a id="d4"></a>📜 D4: Which failures count as unreachable

**Chosen:** one outer `try` around both the `urlopen` call and the read of the `HTTPError` body, catching `(OSError, HTTPException)` · **Where:** [`client.py:192-201`](../../../src/hscaffold/adapter/pm/notion/client/client.py#L192-L201) · **Source:** fix after round 1 of the review

| Option | For | Against |
| --- | --- | --- |
| ✅ One outer `try` | One place raises the unreachable error, and a truncated error body is covered | A deeper nest |
| A separate `except` on the inner `try` | Flatter | Two places raise the same error |
| Catch only `IncompleteRead` and `BadStatusLine` | Narrow | A truncated answer of another kind would still escape |

**Trade-off:** depth for one raise site.

**Revisit when:** the client is split.

## <a id="d5"></a>📜 D5: How project-tool errors are raised

**Chosen:** an explicit `self.logger.error` then `raise`, not the base `_error` helper · **Where:** [`notion.py:91`](../../../src/hscaffold/adapter/pm/notion/notion.py#L91) and [`move_item`](../../../src/hscaffold/adapter/pm/notion/notion.py#L571) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Log then raise | The `raise-log` scanner exempts only `_unsupported`, and the failure is logged once | A few lines per site |
| `raise self._error(...)` as the brief suggested | Shorter | Left 7 raises flagged, and logging each failure twice |
| Wrap in a helper named `_unsupported` | Passes the scanner | Misleading name |

**Trade-off:** lines for a clean scan.

**Revisit when:** the scanner exempts the base helper.

## <a id="d6"></a>📜 D6: The schema of the database

**Chosen:** the schema is cached in `self.database` and reset to `None` after a PATCH of the database (`ensure_labels`, `add_relation_properties`) · **Where:** [`notion.py:111`](../../../src/hscaffold/adapter/pm/notion/notion.py#L111) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Cache and reset | One GET per instance, a fresh read after a change | Stale if someone edits the database during a run |
| Read before every operation | Never stale | A GET per operation |
| Build from the PATCH answer | No second GET | Not chosen: no reason was recorded beyond the cache (open point) |

**Trade-off:** a possible stale schema for fewer calls, which matter with Notion's rate limit.

**Revisit when:** a run is long enough for people to edit the database under it.

## <a id="d7"></a>📜 D7: The database id in a path

**Chosen:** `quote(database_id, safe="")` in `_schema` and `_query` · **Where:** [`notion.py:121`](../../../src/hscaffold/adapter/pm/notion/notion.py#L121), [`notion.py:188`](../../../src/hscaffold/adapter/pm/notion/notion.py#L188) · **Source:** fix after round 1 of the review

| Option | For | Against |
| --- | --- | --- |
| ✅ Escape at the two sites | A setting such as `My roadmap` reaches Notion, which refuses it and the person gets `SEProjectToolRefusedError` | Written twice |
| Escape in `NotionClient.request` for every path | Once | Would touch paths already built |
| Reject ids with spaces in `_database_id` | Early | The adapter would decide what is valid, not Notion |

**Trade-off:** duplication so that Notion judges the id.

**Revisit when:** a third call uses the id.

## <a id="d8"></a>📜 D8: Relations as roadmap IDs

**Chosen:** [`_roadmap_ids`](../../../src/hscaffold/adapter/pm/notion/notion.py#L244) reads each related page not already in the batch · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Resolve by reading | The item shows roadmap IDs | `read_item` makes one GET per related page, `list_items` none for pages in the batch |
| Raw page ids | No extra call | Meaningless to the person and to the contract suite |
| Query the whole database for every read | One path | Heavy on every read |

**Trade-off:** extra GETs on a single read.

**Revisit when:** items have many relations (see the 25-entry follow-up).

## <a id="d9"></a>📜 D9: Creating a page

**Chosen:** `create_item` and `file_issue` send properties, children and parent body in one POST, with the status set only when the backlog option exists · **Where:** [`notion.py:455`](../../../src/hscaffold/adapter/pm/notion/notion.py#L455) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ One POST | Single call, no write lost when the backlog status is missing | A page can carry no status |
| Always set the status | Uniform | Refused when the option is missing |
| Create, then PATCH the status | Simple | Two calls, and a crash between them leaves a page with no status |

**Trade-off:** a page may have no status instead of failing.

**Revisit when:** creation is retried safely (see the duplicate follow-up).

## <a id="d10"></a>📜 D10: Shared private helpers

**Chosen:** `_query` (cursor loop), `_read_page`, `_patch_page`, `_roadmap_ids`, `_item` and `_set_status` keep each public operation short · **Where:** [`notion.py:179`](../../../src/hscaffold/adapter/pm/notion/notion.py#L179) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Helpers in the class | Operations of a few lines, one class per file holds | About 800 lines with docstrings |
| Inline each call | Fewer methods | Repeated cursor and error handling |
| A separate helper class | Shorter file | Each class would need its own entity and folder ([`AGENT.md`](../../../AGENT.md), entity folders) |

**Trade-off:** a long file. `NotionDatabase` and `NotionPage` were already split out as entities.

**Revisit when:** the file passes what a reviewer can read in one sitting.

## <a id="d11"></a>📜 D11: Typing of option lists in tests

**Chosen:** `List[JsonValue]`, building the list under an explicit annotation · **Where:** [`test_database.py:20`](../../../tests/adapter/pm/notion/database/test_database.py#L20) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ `List[JsonValue]` | `List` is invariant, so `List[Dict]` is not a `JsonValue`; no cast or ignore needed | None noted |
| `cast(...)` or `type: ignore` | Quick | Hides the typing |

**Trade-off:** none worth noting. The same applies to `ProjectManagementTool.NOTION` rather than `"notion"` in [`conftest.py:52`](../../../tests/contract/pm/notion/conftest.py#L52) (K05).

**Revisit when:** `JsonValue` becomes covariant in its lists.

## <a id="d12"></a>📜 D12: The truncated-answer test

**Chosen:** a raw one-shot socket server in a thread, its handler a private method · **Where:** [`test_client.py`](../../../tests/adapter/pm/notion/client/test_client.py) (`_serve_once`) · **Source:** fix after round 1 of the review

| Option | For | Against |
| --- | --- | --- |
| ✅ Own socket server | Self-contained, since the stand-in file belongs to another task | Socket code in a test, and no timeout or daemon (follow-up) |
| A mode in the stand-in | Reuses the server | That file was not this task's |
| A nested function as thread target | Short | Forbidden by convention |

**Trade-off:** independence for a thread that could hold the run if the test fails.

**Revisit when:** the stand-in gains a failure mode, or with the timeout follow-up.

## <a id="d13"></a>📜 D13: How the READMEs document the adapter

**Chosen:** tables for the mapping and errors, the real 401 and 403 messages quoted, the token as four capabilities reported as needed and not read, doctor described as wired by P6, and the graph's connected nodes counted from the redraw · **Where:** [`README.md`](../../../src/hscaffold/adapter/pm/notion/README.md) · **Source:** K10, K11, K12 and the fixes

| Option | For | Against |
| --- | --- | --- |
| ✅ Exact to the code | Honest about what `check_access` sees ([`notion.py:398`](../../../src/hscaffold/adapter/pm/notion/notion.py#L398)) and about P6 | The person checks grants in Notion by hand, and text can drift from the code |
| Prose lists as in the `none` README | Shorter | Harder to compare rows |
| Claim the grants are read back | Reassuring | False (REQ-T08-05, nothing guessed) |

K11 named the database in the existing `project` row of [`model/config/README.md`](../../../src/hscaffold/model/config/README.md), with a link to REQ-T04-10 and the word Proposed, instead of a new paragraph or row, to keep the table shape. K12 added item 22, a clause in the `AdapterSuite` sentence, the Notion nodes in the existing flowchart and a `pm/notion/` block in the tree of [`tests/contract/README.md`](../../../tests/contract/README.md), rather than rewriting its paragraph, a new diagram or a file-by-file tree.

**Trade-off:** more text to keep in step with the code. Follow-ups list the README gaps found.

**Revisit when:** P6 wires `doctor`.

## 🧐 Assumptions behind the choices

- The recorded API is a local stand-in server: supports [D12](#d12) and the contract tests.
- `project-management.project` holds the database id and the adapter never creates one: supports [D5](#d5) and [D7](#d7).
- Property names are fixed: supports [D6](#d6) and [D9](#d9).
- Missing relation properties degrade and are added only after a confirmation that P6 brings: supports [D6](#d6).
- Capabilities are reported as needed, not read: supports [D13](#d13).
- `doctor` is wired in P6: supports [D13](#d13).
- The three systems are Windows, macOS and Linux: supports the contract suite on the CI matrix.
