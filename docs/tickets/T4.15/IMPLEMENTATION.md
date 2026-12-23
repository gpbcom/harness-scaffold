# 🎫 T4.15: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The adapter implements the interface of [`project_tool.py`](../../../src/hscaffold/adapter/pm/project_tool.py) and reports what a tool lacks as a degradation or an error of the interface ([TICKET.md](TICKET.md), criteria 5, 6 and 9).
- The contract suite passes on a recorded API on Windows, macOS and Linux ([TICKET.md](TICKET.md), criterion 1).
- No token in a log, an answer or an error ([TICKET.md](TICKET.md), criterion 8).
- A project that does not choose Shortcut sees no change ([TICKET.md](TICKET.md), criterion 10).
- AGENT.md: raise-log, one class per file, no private attributes in the cases named, `match`/`case` on enums.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | The error helper of the client only builds the error | `_error` builds, each raise site logs at ERROR | A helper that logs and builds, as `ProjectTool._error` does | A little repetition at each raise site. |
| [📜 D2](#d2) | How a 429 is retried | One request loop with an attempt counter | Recursion | `request()` is a little long. The wait is fixed and `Retry-After` is ignored (follow-up). |
| [📜 D3](#d3) | The HTTP library | Standard library `urllib.request`, `HTTPError` caught for status and body | `requests` | The status handling is manual, and only `OSError` is caught (follow-up). |
| [📜 D4](#d4) | Where the token is held | A public attribute `token`, read from the store at the first request | Reading the store on every request | The secret sits in memory on the client; the conventions do not allow a private attribute. |
| [📜 D5](#d5) | How the adapter raises its errors | One private `NoReturn` helper `_fail` that logs at ERROR then raises | Log and raise at each of about 20 sites | The base `_error` also logs, so one ERROR line is duplicated. `move_item` logs and raises inline because it needs `from error`. |
| [📜 D6](#d6) | How the team and workflow are cached | `self.team` and `self.workflow`, empty dicts meaning not loaded | Optional attributes | Not loaded is expressed by falsiness. |
| [📜 D7](#d7) | How context is read | One `_convert` helper fetches states, members, epics and team stories for every read | Cache members and epics on the adapter | Several GETs per read. |
| [📜 D8](#d8) | How enums are branched on | `match`/`case` on `BoardItemKind`, `LinkKind` and `FiledIssueKind` | `if`/`elif` chains | None found. |
| [📜 D9](#d9) | How refused objectives are detected | Catch `SEProjectToolRefusedError` around the objective lookup; a label fallback in `ensure_milestone`, a degradation in `close_milestone` | Probe `/objectives` once and cache the result | Each milestone call repeats the GET. |
| [📜 D10](#d10) | How a filed issue is found again | `includes_description` sent only by `file_issue`, and the marker compared with whole lines | Always send the flag | Relies on the marker being on a line of its own, which `file_issue` guarantees. The stand-in now drops descriptions without the flag, so the flag is checked only against the stand-in. |
| [📜 D11](#d11) | How the tests narrow a union result | `isinstance` asserts, in typed helpers where the same narrowing repeats | `typing.cast` | One line or helper per use. |
| [📜 D12](#d12) | How the documents are written | The README describes the `rest/` and `story/` sub-packages, documents refusals as raised errors, and the contract README gets its own Shortcut sub-graph, with its graph redrawn | List only the top module | Longer pages that must follow the code. |

## <a id="d1"></a>📜 D1: The error helper of the client only builds the error

**Chosen:** `_error` builds, each raise site logs at ERROR · **Where:** [`src/hscaffold/adapter/pm/shortcut/rest/client.py:87`](../../../src/hscaffold/adapter/pm/shortcut/rest/client.py#L87) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ `_error` builds, each raise site logs at ERROR | The raise-log scanner accepts the sites that log themselves; a helper that logs and builds fails that scan. | A little repetition at each raise site. |
| A helper that logs and builds, as `projecttool._error` does | Named by the worker. | Not chosen. The worker gave no further reason, see the trade-off. |

**Trade-off:** A little repetition at each raise site.

**Revisit when:** The scanner accepts a logging helper.

## <a id="d2"></a>📜 D2: How a 429 is retried

**Chosen:** One request loop with an attempt counter · **Where:** [`src/hscaffold/adapter/pm/shortcut/rest/client.py:219`](../../../src/hscaffold/adapter/pm/shortcut/rest/client.py#L219) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ One request loop with an attempt counter | Simple and bounded at `RETRY_COUNT + 1` requests. | `request()` is a little long. The wait is fixed and `Retry-After` is ignored (follow-up). |
| Recursion | Named by the worker. | Not chosen. The worker gave no further reason, see the trade-off. |
| A retry helper class | Named by the worker. | Not chosen. The worker gave no further reason, see the trade-off. |

**Trade-off:** `request()` is a little long. The wait is fixed and `Retry-After` is ignored (follow-up).

**Revisit when:** The workspace is large enough to meet per-minute limits.

## <a id="d3"></a>📜 D3: The HTTP library

**Chosen:** Standard library `urllib.request`, `HTTPError` caught for status and body · **Where:** [`src/hscaffold/adapter/pm/shortcut/rest/client.py:148`](../../../src/hscaffold/adapter/pm/shortcut/rest/client.py#L148) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Standard library `urllib.request`, `HTTPError` caught for status and body | No new dependency, as the Platforms page asks. | The status handling is manual, and only `OSError` is caught (follow-up). |
| `requests` | Named by the worker. | Not chosen. The worker gave no further reason, see the trade-off. |
| `httpx` | Named by the worker. | Not chosen. The worker gave no further reason, see the trade-off. |

**Trade-off:** The status handling is manual, and only `OSError` is caught (follow-up).

**Revisit when:** A dependency is already present for the other clients.

## <a id="d4"></a>📜 D4: Where the token is held

**Chosen:** A public attribute `token`, read from the store at the first request · **Where:** [`src/hscaffold/adapter/pm/shortcut/rest/client.py:103`](../../../src/hscaffold/adapter/pm/shortcut/rest/client.py#L103) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ A public attribute `token`, read from the store at the first request | One keyring read per client, as the tests require. | The secret sits in memory on the client; the conventions do not allow a private attribute. |
| Reading the store on every request | Named by the worker. | Not chosen. The worker gave no further reason, see the trade-off. |
| A private attribute | Named by the worker. | Not chosen. The worker gave no further reason, see the trade-off. |

**Trade-off:** The secret sits in memory on the client; the conventions do not allow a private attribute.

**Revisit when:** The conventions allow private attributes.

## <a id="d5"></a>📜 D5: How the adapter raises its errors

**Chosen:** One private `NoReturn` helper `_fail` that logs at ERROR then raises · **Where:** [`src/hscaffold/adapter/pm/shortcut/shortcut.py:109`](../../../src/hscaffold/adapter/pm/shortcut/shortcut.py#L109) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ One private `NoReturn` helper `_fail` that logs at ERROR then raises | The raise-log scan wants an explicit ERROR log before each raise, and one helper keeps the sites short. | The base `_error` also logs, so one ERROR line is duplicated. `move_item` logs and raises inline because it needs `from error`. |
| Log and raise at each of about 20 sites | Named by the worker. | Not chosen. The worker gave no further reason, see the trade-off. |
| Raise the error class directly and skip the base `_error` | Named by the worker. | Not chosen. The worker gave no further reason, see the trade-off. |

**Trade-off:** The base `_error` also logs, so one ERROR line is duplicated. `move_item` logs and raises inline because it needs `from error`.

**Revisit when:** The scanner exempts a logging helper.

## <a id="d6"></a>📜 D6: How the team and workflow are cached

**Chosen:** `self.team` and `self.workflow`, empty dicts meaning not loaded · **Where:** [`src/hscaffold/adapter/pm/shortcut/shortcut.py:249`](../../../src/hscaffold/adapter/pm/shortcut/shortcut.py#L249) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ `self.team` and `self.workflow`, empty dicts meaning not loaded | The lookup runs once per adapter, as specified, with no `Optional` narrowing. | Not loaded is expressed by falsiness. |
| Optional attributes | Named by the worker. | Not chosen. The worker gave no further reason, see the trade-off. |
| A lookup on every call | Named by the worker. | Not chosen. The worker gave no further reason, see the trade-off. |

**Trade-off:** Not loaded is expressed by falsiness.

**Revisit when:** Never needed so far.

## <a id="d7"></a>📜 D7: How context is read

**Chosen:** One `_convert` helper fetches states, members, epics and team stories for every read · **Where:** [`src/hscaffold/adapter/pm/shortcut/shortcut.py:404`](../../../src/hscaffold/adapter/pm/shortcut/shortcut.py#L404) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ One `_convert` helper fetches states, members, epics and team stories for every read | Data is always fresh (blockers, assignee, parent). | Several GETs per read. |
| Cache members and epics on the adapter | Named by the worker. | Not chosen. The worker gave no further reason, see the trade-off. |
| Read only the story | Named by the worker. | Not chosen. The worker gave no further reason, see the trade-off. |

**Trade-off:** Several GETs per read.

**Revisit when:** A large roadmap meets a rate limit (see the follow-up on the client).

## <a id="d8"></a>📜 D8: How enums are branched on

**Chosen:** `match`/`case` on `BoardItemKind`, `LinkKind` and `FiledIssueKind` · **Where:** [`src/hscaffold/adapter/pm/shortcut/shortcut.py:780`](../../../src/hscaffold/adapter/pm/shortcut/shortcut.py#L780) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ `match`/`case` on `BoardItemKind`, `LinkKind` and `FiledIssueKind` | Follows AGENT.md, and mypy checks exhaustiveness for `LinkKind`. | None found. |
| `if`/`elif` chains | Named by the worker. | Not chosen. The worker gave no further reason, see the trade-off. |

**Trade-off:** None found.

**Revisit when:** Never.

## <a id="d9"></a>📜 D9: How refused objectives are detected

**Chosen:** Catch `SEProjectToolRefusedError` around the objective lookup; a label fallback in `ensure_milestone`, a degradation in `close_milestone` · **Where:** [`src/hscaffold/adapter/pm/shortcut/shortcut.py:875`](../../../src/hscaffold/adapter/pm/shortcut/shortcut.py#L875) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Catch `SEProjectToolRefusedError` around the objective lookup; a label fallback in `ensure_milestone`, a degradation in `close_milestone` | Stateless and simple. | Each milestone call repeats the GET. |
| Probe `/objectives` once and cache the result | Named by the worker. | Not chosen. The worker gave no further reason, see the trade-off. |

**Trade-off:** Each milestone call repeats the GET.

**Revisit when:** Many milestones make the repeated GET costly.

## <a id="d10"></a>📜 D10: How a filed issue is found again

**Chosen:** `includes_description` sent only by `file_issue`, and the marker compared with whole lines · **Where:** [`src/hscaffold/adapter/pm/shortcut/shortcut.py:1030`](../../../src/hscaffold/adapter/pm/shortcut/shortcut.py#L1030) · **Source:** FIX-K14+K02+K07 (review round 1)

| Option | For | Against |
| --- | --- | --- |
| ✅ `includes_description` sent only by `file_issue`, and the marker compared with whole lines | Other callers keep lighter answers; whole-line comparison needs no regex and keeps `fp-1` from matching `fp-10`. | Relies on the marker being on a line of its own, which `file_issue` guarantees. The stand-in now drops descriptions without the flag, so the flag is checked only against the stand-in. |
| Always send the flag | Named by the worker. | Not chosen. The worker gave no further reason, see the trade-off. |
| Fetch each story with get | Named by the worker. | Not chosen. The worker gave no further reason, see the trade-off. |
| A regex or substring test | Named by the worker. | Not chosen. The worker gave no further reason, see the trade-off. |

**Trade-off:** Relies on the marker being on a line of its own, which `file_issue` guarantees. The stand-in now drops descriptions without the flag, so the flag is checked only against the stand-in.

**Revisit when:** The flag is checked on the live API.

## <a id="d11"></a>📜 D11: How the tests narrow a union result

**Chosen:** `isinstance` asserts, in typed helpers where the same narrowing repeats · **Where:** [`tests/contract/pm/shortcut/test_board.py:25`](../../../tests/contract/pm/shortcut/test_board.py#L25) · **Source:** K04, K07, K08, K10

| Option | For | Against |
| --- | --- | --- |
| ✅ `isinstance` asserts, in typed helpers where the same narrowing repeats | An assert also proves the adapter did not degrade, and nothing is suppressed. `ProjectManagementTool.SHORTCUT` is used rather than the string for the same reason. | One line or helper per use. |
| `typing.cast` | Named by the worker. | Not chosen. The worker gave no further reason, see the trade-off. |
| `type: ignore` | Named by the worker. | Not chosen. The worker gave no further reason, see the trade-off. |

**Trade-off:** One line or helper per use.

**Revisit when:** Never.

## <a id="d12"></a>📜 D12: How the documents are written

**Chosen:** The README describes the `rest/` and `story/` sub-packages, documents refusals as raised errors, and the contract README gets its own Shortcut sub-graph, with its graph redrawn · **Where:** [`src/hscaffold/adapter/pm/shortcut/README.md:1`](../../../src/hscaffold/adapter/pm/shortcut/README.md#L1) · **Source:** K15, K16

| Option | For | Against |
| --- | --- | --- |
| ✅ The README describes the `rest/` and `story/` sub-packages, documents refusals as raised errors, and the contract README gets its own Shortcut sub-graph, with its graph redrawn | The README matches what the code raises and what `GRAPH_REPORT.md` says; the Shortcut flow stays readable. | Longer pages that must follow the code. |
| List only the top module | Named by the worker. | Not chosen. The worker gave no further reason, see the trade-off. |
| Describe every refusal as a degradation | Named by the worker. | Not chosen. The worker gave no further reason, see the trade-off. |
| Leave the diagram and god nodes unchanged | Named by the worker. | Not chosen. The worker gave no further reason, see the trade-off. |

**Trade-off:** Longer pages that must follow the code.

**Revisit when:** The code of a refusal changes.

## 🧐 Assumptions behind the choices

- `POST /stories/search` leaves the description out unless `includes_description` is true, not checked on the live API: supports [D10](#d10).
- A phase is an objective, or a label when the workspace refuses objectives: supports [D9](#d9).
- A prerequisite is a "blocks" link from the blocker, to be confirmed on the live API: supports [D7](#d7).
