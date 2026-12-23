# 🎫 T4.12: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Implement the interface of T4.08 on Linear, with no crash on a missing state or forbidden move ([TICKET.md](TICKET.md)).
- Log at ERROR just before each raise, with the raise-log scanner accepting only a helper named `_unsupported` ([`AGENT.md`](../../../AGENT.md)).
- Data in catalogues, one class per file, one entity per folder, no `@classmethod` ([`AGENT.md`](../../../AGENT.md)).
- The token is never in an answer, a log line or an error ([TICKET.md](TICKET.md)).
- Linear's query cost limit, 10,000 points as quoted from memory.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Two field sets for issues | Wide single read, narrow list | One narrow set | Two constants |
| [📜 D2](#d2) | HTTP errors in the client | `_once` returns status and body | Raise on HTTPError | A None return means retry |
| [📜 D3](#d3) | Raising errors | `_unsupported` helper | Inline `logger.error` | One more method per class |
| [📜 D4](#d4) | Team labels | Own paged query | `labels(first: 250)` | One more document |
| [📜 D5](#d5) | Paging cursor | Shared `_next_cursor` | Repeat in each loop | Four loops remain |
| [📜 D6](#d6) | Stand-in fidelity | Parses the selection tree | Fixed fields | Small parser, no fragments |
| [📜 D7](#d7) | Documents | Single-line ClassVars | Multi-line or YAML | Lower readability |
| [📜 D8](#d8) | Token | Read once, cached | Read per call | A rotated token needs a new client |
| [📜 D9](#d9) | Team cache | Public attributes, first use | Query per operation or in `__init__` | Stale labels |
| [📜 D10](#d10) | Refused move | Read current state and names | Name only the target | One read on failure |
| [📜 D11](#d11) | Return types | Narrowed | Base unions | Ties adapter to no degradation |
| [📜 D12](#d12) | Link branching | `match` on `LinkKind` | `if/elif` | None noted |
| [📜 D13](#d13) | Test typing | Assertions and wider ignores | cast or typed dict | Broad ignores |
| [📜 D14](#d14) | Cost test | Parses the ISSUES tree | Assert text only | Depends on the remembered model |
| [📜 D15](#d15) | Stand-in class name | `GraphqlSelection` | `LinearSelection` | Name less tied to Linear |
| [📜 D16](#d16) | Documentation | Flowchart, token table, item 22 | Sequence or class diagram | Less call order detail |

## <a id="d1"></a>📜 D1: Two field sets for issues

**Chosen:** wide `ISSUE_FIELDS` and narrow `ISSUE_LIST_FIELDS` · **Where:** [`query.py:29-43`](../../../src/hscaffold/adapter/pm/linear/graphql/query.py#L29-L43) · **Source:** fix of round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Two sets | List stays well under the cost limit; single read keeps all labels so an update sending `labelIds` drops none | Two constants |
| One narrow set | Simpler | Updates could drop labels |
| Labels in a separate query | Small queries | More calls |

**Trade-off:** two constants for safety of updates and a bounded list cost.

**Revisit when:** the limit is confirmed on a real workspace.

## <a id="d2"></a>📜 D2: HTTP errors in the client

**Chosen:** `_once` returns status and body, `_outcome` judges · **Where:** [`client.py:181`](../../../src/hscaffold/adapter/pm/linear/graphql/client.py#L181) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Return status and body | GraphQL error bodies come on non-200 statuses, one classification path | None as the retry signal is implicit |
| Raise on HTTPError | Familiar | Two classification paths |
| `http.client` directly | Control | More code |

**Trade-off:** an implicit None for retry.

**Revisit when:** a second GraphQL adapter needs the same client.

## <a id="d3"></a>📜 D3: Raising errors through `_unsupported`

**Chosen:** a helper that logs at ERROR and builds the error, in the client ([`client.py:90`](../../../src/hscaffold/adapter/pm/linear/graphql/client.py#L90)) and the adapter ([`linear.py:101`](../../../src/hscaffold/adapter/pm/linear/linear.py#L101)) · **Source:** K12, K14

| Option | For | Against |
| --- | --- | --- |
| ✅ `_unsupported` | One log site, guarantees adapter and operation, accepted by the raise-log scanner, no double ERROR | One extra method |
| Inline `logger.error` | Explicit | Repeated, easy to forget |
| `raise self._error(...)` | Shorter | The scanner refuses it |

**Trade-off:** a one-line wrapper in the adapter.

**Revisit when:** the scanner learns the base helper's name.

## <a id="d4"></a>📜 D4: Team labels paged by their own query

**Chosen:** `TEAM_LABELS` ([`query.py:51`](../../../src/hscaffold/adapter/pm/linear/graphql/query.py#L51)) followed from `_team_labels` ([`linear.py:312`](../../../src/hscaffold/adapter/pm/linear/linear.py#L312)) · **Source:** fix of round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Own paged query | Correct beyond 250 labels | One more document and stand-in operation |
| `labels(first: 250)` in TEAM | Simple | Wrong beyond 250 |
| Page the whole TEAM query | One query | Pages states too |

**Trade-off:** one more document.

**Revisit when:** Linear changes label limits.

## <a id="d5"></a>📜 D5: Shared cursor helper

**Chosen:** `_next_cursor` ([`linear.py:296`](../../../src/hscaffold/adapter/pm/linear/linear.py#L296)) used by four loops · **Source:** fix of round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Helper | Paging rule in one place | The four loops are still written four times |
| Repeat reading | Local | Four copies of the rule |

**Trade-off:** loops stay duplicated.

**Revisit when:** a generic paged reader is wanted (AGENT.md asks similar logic to be written once).

## <a id="d6"></a>📜 D6: The stand-in parses the selection

**Chosen:** [`graphql_selection.py`](../../../tests/contract/pm/linear/fake/graphql_selection.py) keeps only selected fields and honours `first` · **Source:** fix of round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Parse the document | A field missing from a query fails a test, no new dependency | Handles no fragments or aliases |
| Fixed fields | Simple | Hid the gap of round 1 |
| A GraphQL library | Complete | A new dependency |

**Trade-off:** a small parser to maintain.

**Revisit when:** the adapter's documents use fragments or aliases.

## <a id="d7"></a>📜 D7: Single-line documents

**Chosen:** single-line string ClassVars built from a fragment · **Where:** [`query.py`](../../../src/hscaffold/adapter/pm/linear/graphql/query.py) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ ClassVars | Compact, shared selection | Lower readability; the data-in-catalogues rule is read as not covering protocol documents |
| Multi-line | Readable | Longer |
| YAML catalogues | Follows the data rule | Splits a document from its use |

**Trade-off:** readability.

**Revisit when:** a reviewer reads the rule as covering documents.

## <a id="d8"></a>📜 D8: Token read once

**Chosen:** cached on the client ([`client.py:107`](../../../src/hscaffold/adapter/pm/linear/graphql/client.py#L107)) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Read once | One keyring access per client | A rotated token needs a new client |
| Read per call | Always fresh | Many keyring accesses |
| Lazy store creation | Nothing at construction | Not chosen; reason not recorded |

**Trade-off:** rotation needs a new client.

**Revisit when:** a long-lived process meets a rotated token.

## <a id="d9"></a>📜 D9: Team cached in public attributes

**Chosen:** `team`, `url_key`, `labels` filled on first use ([`linear.py:380`](../../../src/hscaffold/adapter/pm/linear/linear.py#L380)) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Cache | One Team call per adapter, `__init__` call-free, no underscore per AGENT.md | Stale if labels change outside |
| Query each time | Fresh | Many calls |
| Query in `__init__` | Simple | Calls at construction |

**Trade-off:** a stale label cache.

**Revisit when:** labels are managed by another tool at the same time.

## <a id="d10"></a>📜 D10: Refused move names the states

**Chosen:** read the issue's current state and team states on failure ([`linear.py:601`](../../../src/hscaffold/adapter/pm/linear/linear.py#L601)) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Read on failure | Names the current state as the brief requires; happy path unchanged | One extra read on failure |
| Name only the target | No read | Incomplete message |
| Cached item state | No read | May be stale |

**Trade-off:** one read on the failure path.

**Revisit when:** never needed on the happy path.

## <a id="d11"></a>📜 D11: Narrowed return types

**Chosen:** concrete types where the operation never degrades ([`linear.py:442-851`](../../../src/hscaffold/adapter/pm/linear/linear.py#L442-L851)) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Narrow | Valid covariance for mypy, no `isinstance` for callers | Ties the adapter to never degrading there |
| Base unions | Same as base | Callers must check |

**Trade-off:** a later degradation changes the signature.

**Revisit when:** one of those operations needs a degradation.

## <a id="d12"></a>📜 D12: `match` on `LinkKind`

**Chosen:** `match` in `link` ([`linear.py:576`](../../../src/hscaffold/adapter/pm/linear/linear.py#L576)) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ `match` | AGENT.md prefers it on enums, mypy checks exhaustiveness | None noted |
| `if/elif` | Familiar | Not checked for exhaustiveness |

**Trade-off:** none worth noting.

**Revisit when:** not expected.

## <a id="d13"></a>📜 D13: Typing of the contract tests

**Chosen:** `assert ... is not None` in [`test_assignee.py:24`](../../../tests/contract/pm/linear/test_assignee.py#L24), and wider `type: ignore` codes in [`test_board.py`](../../../tests/contract/pm/linear/test_board.py) · **Source:** K09, K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Assertion and wider ignores | Minimal, the assertion also fails clearly | The ignores stay broad |
| `cast` or typed dict, a JSON walker | Precise | More code in tests |
| Optional return type | No assertion | Changes the contract |

**Trade-off:** broad ignores in tests.

**Revisit when:** the tests are refactored on a typed response model.

## <a id="d14"></a>📜 D14: The cost test

**Chosen:** estimate points from the parsed ISSUES tree, with explicit `first` and a total under 10,000 ([`test_client.py`](../../../tests/adapter/pm/linear/graphql/test_client.py)) · **Source:** fix of round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Parse and estimate | Checks the limit, not only syntax | Depends on a cost model quoted from memory |
| Assert `first` in the text | Simple | Misses the real cost |

**Trade-off:** relies on an unconfirmed model.

**Revisit when:** the limits are confirmed (see the follow-up).

## <a id="d15"></a>📜 D15: Name of the selection class

**Chosen:** `GraphqlSelection` · **Source:** fix of round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ `GraphqlSelection` | Passes the one-class-per-entity test | Less specific |
| `LinearSelection` | Specific | Refused beside `LinearWorkspace` |

**Trade-off:** a general name.

**Revisit when:** the scanner changes.

## <a id="d16"></a>📜 D16: Documentation shape

**Chosen:** flowchart and token table in the adapter README, Linear as item 22 of [`tests/contract/README.md`](../../../tests/contract/README.md) and a redrawn graph · **Source:** K15, K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Flowchart, table, item 22 | Retry loop and store read in one picture; pm items 16 to 18 untouched | Less on call order and the OAuth flow |
| Sequence or class diagram | Order of calls | Longer to read |
| Folding Linear into 16 to 18 | Fewer items | Alters the groundwork text |

**Trade-off:** the graph was drawn before the last fix (follow-up).

**Revisit when:** the READMEs are next redrawn.

## 🧐 Assumptions behind the choices

- The recorded API is hand-written on Linear's public shapes: supports [D6](#d6).
- The 10,000-point limit and its formula are quoted from memory: supports [D1](#d1) and [D14](#d14).
- `check_access` grants read and write after two reads: supports [D9](#d9).
- A phase is a project or a label: supports [D4](#d4).
