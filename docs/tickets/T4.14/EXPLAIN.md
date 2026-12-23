# 🎫 T4.14: Notion adapter

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- A project that sets `project-management.tool: notion` gets one page of a Notion database per phase, epic and ticket, titled with its roadmap ID and never created twice.
- A page is moved between statuses, assigned, labelled and linked to its epic and prerequisites through relation properties. What the database cannot hold is reported as a degradation, and a missing status is reported without a crash.
- The token is read from the credential store, never written to a file or a log, and a missing one is named without its value.
- The contract suite of the interface passes against a recorded Notion API served by a local stand-in, and a project without Notion sees no change.

## 🏗️ How it works

1. **Registration:** the adapter is a `hscaffold.pm_tools` entry point, so the project-management lookup builds it for `notion`, in [`pyproject.toml:33`](../../../pyproject.toml#L33).
2. **The client reads the token:** each call asks the store for the `notion` credential and refuses with a named, value-free error when it is missing, in [`client.py:145`](../../../src/hscaffold/adapter/pm/notion/client/client.py#L145).
3. **One call is sent:** [`_send`](../../../src/hscaffold/adapter/pm/notion/client/client.py#L166) uses `urllib.request`, reads the body of an `HTTPError`, and turns any `OSError` or truncated answer into an "unreachable" error that names only the exception class.
4. **Statuses are handled and retried:** [`request`](../../../src/hscaffold/adapter/pm/notion/client/client.py#L230) returns a 2xx answer decoded by [`_decode`](../../../src/hscaffold/adapter/pm/notion/client/client.py#L203), refuses 401 and 403 as unauthorised, refuses other 4xx with Notion's message, and waits and retries after a 429 or a 5xx before raising the rate-limit or unreachable error.
5. **The adapter finds its database:** `project-management.project` is the database id, and a missing value is refused with the setting to fill, in [`notion.py:91`](../../../src/hscaffold/adapter/pm/notion/notion.py#L91).
6. **The schema is read once:** [`_schema`](../../../src/hscaffold/adapter/pm/notion/notion.py#L111) escapes the id in the address and caches a [`NotionDatabase`](../../../src/hscaffold/adapter/pm/notion/database/database.py#L15), which finds the status, kind, label, people and relation properties by their fixed names and lists the missing statuses and relations.
7. **Pages are queried:** [`_query`](../../../src/hscaffold/adapter/pm/notion/notion.py#L179) follows the cursor of every result page.
8. **Items are created and read:** [`create_item`](../../../src/hscaffold/adapter/pm/notion/notion.py#L455) looks for a title starting with the roadmap ID before it posts. [`NotionPage`](../../../src/hscaffold/adapter/pm/notion/page/page.py#L20) builds the property payloads and reads a page back as a board item, with its relations shown as roadmap IDs.
9. **Links:** [`link`](../../../src/hscaffold/adapter/pm/notion/notion.py#L546) rewrites the relation property from the page read, or returns a degradation when the property is missing.
10. **Moves:** [`move_item`](../../../src/hscaffold/adapter/pm/notion/notion.py#L571) maps the state to a column, refuses a status the database lacks with a column error, and turns a refusal of the PATCH into a transition error.
11. **Assignees:** [`find_account`](../../../src/hscaffold/adapter/pm/notion/notion.py#L744) matches a handle on name, email or the part of the email before the `@`, and an unknown handle gives `None` and a warning.
12. **Access:** [`check_access`](../../../src/hscaffold/adapter/pm/notion/notion.py#L398) reads the bot user and the schema, and reports the four capabilities of [`NEEDED`](../../../src/hscaffold/adapter/pm/notion/notion.py#L64) as needed, since it cannot read the grants.

```mermaid
flowchart LR
    Lookup[pm_tools entry point] --> Adapter[NotionAdapter]
    Adapter --> Database[NotionDatabase]
    Adapter --> Page[NotionPage]
    Adapter --> Client[NotionClient]
    Client --> Store[credential store]
    Client --> API[Notion API or stand-in server]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`pyproject.toml`](../../../pyproject.toml) | Modified | [34](../../../pyproject.toml#L34) | +1 | −0 |
| [`src/hscaffold/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +409 | −451 |
| [`src/hscaffold/.graphify/graph.svg`](../../../src/hscaffold/.graphify/graph.svg) | Modified | 🔄 generated | +200433 | −195002 |
| [`src/hscaffold/adapter/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/adapter/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +35 | −31 |
| [`src/hscaffold/adapter/.graphify/graph.svg`](../../../src/hscaffold/adapter/.graphify/graph.svg) | Modified | 🔄 generated | +32088 | −26387 |
| [`src/hscaffold/adapter/pm/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/adapter/pm/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +31 | −27 |
| [`src/hscaffold/adapter/pm/.graphify/graph.svg`](../../../src/hscaffold/adapter/pm/.graphify/graph.svg) | Modified | 🔄 generated | +11375 | −5674 |
| [`src/hscaffold/adapter/pm/README.md`](../../../src/hscaffold/adapter/pm/README.md) | Modified | [55](../../../src/hscaffold/adapter/pm/README.md#L55), [130](../../../src/hscaffold/adapter/pm/README.md#L130), [140-141](../../../src/hscaffold/adapter/pm/README.md#L140), [156](../../../src/hscaffold/adapter/pm/README.md#L156) | +5 | −2 |
| [`src/hscaffold/adapter/pm/notion/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/adapter/pm/notion/.graphify/GRAPH_REPORT.md) | Added | 🔄 generated | +64 | −0 |
| [`src/hscaffold/adapter/pm/notion/.graphify/graph.svg`](../../../src/hscaffold/adapter/pm/notion/.graphify/graph.svg) | Added | 🔄 generated | +6163 | −0 |
| [`src/hscaffold/adapter/pm/notion/README.md`](../../../src/hscaffold/adapter/pm/notion/README.md) | Added | [1-224](../../../src/hscaffold/adapter/pm/notion/README.md#L1) | +224 | −0 |
| [`src/hscaffold/adapter/pm/notion/__init__.py`](../../../src/hscaffold/adapter/pm/notion/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/adapter/pm/notion/client/__init__.py`](../../../src/hscaffold/adapter/pm/notion/client/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/adapter/pm/notion/client/client.py`](../../../src/hscaffold/adapter/pm/notion/client/client.py) | Added | [1-332](../../../src/hscaffold/adapter/pm/notion/client/client.py#L1) | +332 | −0 |
| [`src/hscaffold/adapter/pm/notion/database/__init__.py`](../../../src/hscaffold/adapter/pm/notion/database/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/adapter/pm/notion/database/database.py`](../../../src/hscaffold/adapter/pm/notion/database/database.py) | Added | [1-250](../../../src/hscaffold/adapter/pm/notion/database/database.py#L1) | +250 | −0 |
| [`src/hscaffold/adapter/pm/notion/notion.py`](../../../src/hscaffold/adapter/pm/notion/notion.py) | Added | [1-850](../../../src/hscaffold/adapter/pm/notion/notion.py#L1) | +850 | −0 |
| [`src/hscaffold/adapter/pm/notion/page/__init__.py`](../../../src/hscaffold/adapter/pm/notion/page/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/adapter/pm/notion/page/page.py`](../../../src/hscaffold/adapter/pm/notion/page/page.py) | Added | [1-392](../../../src/hscaffold/adapter/pm/notion/page/page.py#L1) | +392 | −0 |
| [`src/hscaffold/model/config/README.md`](../../../src/hscaffold/model/config/README.md) | Modified | [134](../../../src/hscaffold/model/config/README.md#L134) | +1 | −1 |
| [`tests/adapter/pm/notion/client/conftest.py`](../../../tests/adapter/pm/notion/client/conftest.py) | Added | [1-45](../../../tests/adapter/pm/notion/client/conftest.py#L1) | +45 | −0 |
| [`tests/adapter/pm/notion/client/test_client.py`](../../../tests/adapter/pm/notion/client/test_client.py) | Added | [1-209](../../../tests/adapter/pm/notion/client/test_client.py#L1) | +209 | −0 |
| [`tests/adapter/pm/notion/database/test_database.py`](../../../tests/adapter/pm/notion/database/test_database.py) | Added | [1-222](../../../tests/adapter/pm/notion/database/test_database.py#L1) | +222 | −0 |
| [`tests/adapter/pm/notion/page/test_page.py`](../../../tests/adapter/pm/notion/page/test_page.py) | Added | [1-334](../../../tests/adapter/pm/notion/page/test_page.py#L1) | +334 | −0 |
| [`tests/contract/README.md`](../../../tests/contract/README.md) | Modified | [228-232](../../../tests/contract/README.md#L228), [328-339](../../../tests/contract/README.md#L328), [417-418](../../../tests/contract/README.md#L417), [501-508](../../../tests/contract/README.md#L501) | +27 | −1 |
| [`tests/contract/pm/notion/conftest.py`](../../../tests/contract/pm/notion/conftest.py) | Added | [1-74](../../../tests/contract/pm/notion/conftest.py#L1) | +74 | −0 |
| [`tests/contract/pm/notion/recording/bot.json`](../../../tests/contract/pm/notion/recording/bot.json) | Added | [1-13](../../../tests/contract/pm/notion/recording/bot.json#L1) | +13 | −0 |
| [`tests/contract/pm/notion/recording/database-without-relation.json`](../../../tests/contract/pm/notion/recording/database-without-relation.json) | Added | [1-58](../../../tests/contract/pm/notion/recording/database-without-relation.json#L1) | +58 | −0 |
| [`tests/contract/pm/notion/recording/database.json`](../../../tests/contract/pm/notion/recording/database.json) | Added | [1-121](../../../tests/contract/pm/notion/recording/database.json#L1) | +121 | −0 |
| [`tests/contract/pm/notion/recording/forbidden-move.json`](../../../tests/contract/pm/notion/recording/forbidden-move.json) | Added | [1-6](../../../tests/contract/pm/notion/recording/forbidden-move.json#L1) | +6 | −0 |
| [`tests/contract/pm/notion/recording/not-found.json`](../../../tests/contract/pm/notion/recording/not-found.json) | Added | [1-6](../../../tests/contract/pm/notion/recording/not-found.json#L1) | +6 | −0 |
| [`tests/contract/pm/notion/recording/rate-limited.json`](../../../tests/contract/pm/notion/recording/rate-limited.json) | Added | [1-6](../../../tests/contract/pm/notion/recording/rate-limited.json#L1) | +6 | −0 |
| [`tests/contract/pm/notion/recording/unauthorized.json`](../../../tests/contract/pm/notion/recording/unauthorized.json) | Added | [1-6](../../../tests/contract/pm/notion/recording/unauthorized.json#L1) | +6 | −0 |
| [`tests/contract/pm/notion/recording/users.json`](../../../tests/contract/pm/notion/recording/users.json) | Added | [1-45](../../../tests/contract/pm/notion/recording/users.json#L1) | +45 | −0 |
| [`tests/contract/pm/notion/recording/validation-error.json`](../../../tests/contract/pm/notion/recording/validation-error.json) | Added | [1-6](../../../tests/contract/pm/notion/recording/validation-error.json#L1) | +6 | −0 |
| [`tests/contract/pm/notion/server/handler.py`](../../../tests/contract/pm/notion/server/handler.py) | Added | [1-256](../../../tests/contract/pm/notion/server/handler.py#L1) | +256 | −0 |
| [`tests/contract/pm/notion/server/server.py`](../../../tests/contract/pm/notion/server/server.py) | Added | [1-60](../../../tests/contract/pm/notion/server/server.py#L1) | +60 | −0 |
| [`tests/contract/pm/notion/test_board.py`](../../../tests/contract/pm/notion/test_board.py) | Added | [1-253](../../../tests/contract/pm/notion/test_board.py#L1) | +253 | −0 |
| [`tests/contract/pm/notion/test_contract.py`](../../../tests/contract/pm/notion/test_contract.py) | Added | [1-31](../../../tests/contract/pm/notion/test_contract.py#L1) | +31 | −0 |
| [`tests/contract/pm/notion/test_failures.py`](../../../tests/contract/pm/notion/test_failures.py) | Added | [1-158](../../../tests/contract/pm/notion/test_failures.py#L1) | +158 | −0 |
| [`tests/contract/pm/notion/test_registration.py`](../../../tests/contract/pm/notion/test_registration.py) | Added | [1-62](../../../tests/contract/pm/notion/test_registration.py#L1) | +62 | −0 |
| **41 files** | | | **+254651** | **−227576** |
<!-- /changes -->

- [`pyproject.toml`](../../../pyproject.toml), line [`33`](../../../pyproject.toml#L33): registers the adapter under `hscaffold.pm_tools`.
- [`src/hscaffold/adapter/pm/notion/client/client.py`](../../../src/hscaffold/adapter/pm/notion/client/client.py): the HTTP client, its token, retries and errors (see steps 2 to 4).
- [`src/hscaffold/adapter/pm/notion/database/database.py`](../../../src/hscaffold/adapter/pm/notion/database/database.py): the schema reader.
- [`src/hscaffold/adapter/pm/notion/page/page.py`](../../../src/hscaffold/adapter/pm/notion/page/page.py): the page payloads and the reading of a page.
- [`src/hscaffold/adapter/pm/notion/notion.py`](../../../src/hscaffold/adapter/pm/notion/notion.py): the adapter with every operation of the interface (steps 5 to 12).
- The `__init__.py` files of [`notion`](../../../src/hscaffold/adapter/pm/notion/__init__.py), [`client`](../../../src/hscaffold/adapter/pm/notion/client/__init__.py), [`database`](../../../src/hscaffold/adapter/pm/notion/database/__init__.py) and [`page`](../../../src/hscaffold/adapter/pm/notion/page/__init__.py): package markers.
- [`src/hscaffold/adapter/pm/notion/README.md`](../../../src/hscaffold/adapter/pm/notion/README.md) and [`src/hscaffold/adapter/pm/README.md`](../../../src/hscaffold/adapter/pm/README.md): the mapping, degradations, errors and least-privilege token, with the pm README now naming Notion.
- [`src/hscaffold/model/config/README.md`](../../../src/hscaffold/model/config/README.md): the `project` row names the Notion database, as Proposed in REQ-T04-10.
- The `.graphify` reports and graphs of [`src/hscaffold`](../../../src/hscaffold/.graphify/GRAPH_REPORT.md), [`adapter`](../../../src/hscaffold/adapter/.graphify/GRAPH_REPORT.md), [`adapter/pm`](../../../src/hscaffold/adapter/pm/.graphify/GRAPH_REPORT.md), [`adapter/pm/notion`](../../../src/hscaffold/adapter/pm/notion/.graphify/GRAPH_REPORT.md) and [`tests/contract`](../../../tests/contract/.graphify/GRAPH_REPORT.md): redrawn by the README rule (TKT-29).
- [`tests/adapter/pm/notion/client/test_client.py`](../../../tests/adapter/pm/notion/client/test_client.py), [`conftest.py`](../../../tests/adapter/pm/notion/client/conftest.py), [`database/test_database.py`](../../../tests/adapter/pm/notion/database/test_database.py) and [`page/test_page.py`](../../../tests/adapter/pm/notion/page/test_page.py): unit tests of the client, schema and page, including a one-shot socket server for a truncated answer.
- [`tests/contract/pm/notion/server/server.py`](../../../tests/contract/pm/notion/server/server.py) and [`handler.py`](../../../tests/contract/pm/notion/server/handler.py): the local stand-in that answers the recorded JSON of the [`recording/`](../../../tests/contract/pm/notion/recording/database.json) folder (database, bot, users, and the failures: unauthorised, not found, rate limited, validation error, forbidden move, database without relations).
- [`tests/contract/pm/notion/conftest.py`](../../../tests/contract/pm/notion/conftest.py), [`test_contract.py`](../../../tests/contract/pm/notion/test_contract.py), [`test_board.py`](../../../tests/contract/pm/notion/test_board.py), [`test_failures.py`](../../../tests/contract/pm/notion/test_failures.py) and [`test_registration.py`](../../../tests/contract/pm/notion/test_registration.py): the contract suite, the board behaviour, the failures and the entry point.
- [`tests/contract/README.md`](../../../tests/contract/README.md): the Notion suite added to the flow, the tree and the list of adapters.

## 🧪 How to test it

```bash
uv run pytest tests/contract/pm/notion -n 2
uv run pytest tests/adapter/pm/notion -n 2
uv run pytest tests -n 2 --ignore=tests/harness --ignore=tests/ci
```

The first runs the contract suite on the recorded API, the second the unit tests, the third the whole suite.

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 12,960 passed, 16 skipped.
- [pytest of the harness](tests-evidences/pytest-harness.txt): passed.
- [mypy](tests-evidences/mypy.txt), [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): clean.
- [The ticket merged onto develop](tests-evidences/onto-develop.txt), [the structure check with open tickets](tests-evidences/structure-with-open-tickets.txt) and [the reference check](tests-evidences/ticket-refs.txt).
- [The plan view](tests-evidences/plan-view.txt), [the planner's facts](tests-evidences/planner-facts.md) and [the verdict](tests-evidences/verdict.json).

## 🧐 Assumptions accepted

- The recorded Notion API is a local stand-in server answering recorded JSON: accepted, AGENT.md prefers real local servers to mocks and CI must not call Notion.
- `project-management.project` holds the database id, and the adapter never creates a database: accepted, Proposed in REQ-T04-10 and the conservative reading.
- Property names are fixed (Status, Kind, Labels, Parent, Blocked by, and the first people property): accepted, no specification gives a configuration key.
- A missing relation property degrades, and `add_relation_properties()` is called only after a confirmation that P6 brings: accepted.
- The capabilities of the integration are reported as needed and not read: accepted, the adapter guesses nothing (REQ-T08-05).
- The doctor command is wired to `check_columns` and `check_access` in P6: accepted, and the README says so.
- The three systems are Windows, macOS and Linux: accepted, they are those of the CI matrix.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`notion.py`](../../../src/hscaffold/adapter/pm/notion/notion.py), [`README.md`](../../../src/hscaffold/adapter/pm/notion/README.md), [`handler.py`](../../../tests/contract/pm/notion/server/handler.py), [`test_board.py`](../../../tests/contract/pm/notion/test_board.py) | `update_item` drops the new body silently: no degradation, no log line, nothing in the README. UC-F6-01 3a updates every item whose title or body differs. Replace the page's blocks, or at least log it at WARNING and document it, before P6 builds board refresh. |
| [`client.py`](../../../src/hscaffold/adapter/pm/notion/client/client.py), [`test_client.py`](../../../tests/adapter/pm/notion/client/test_client.py), [`handler.py`](../../../tests/contract/pm/notion/server/handler.py), [`server.py`](../../../tests/contract/pm/notion/server/server.py) | A 403 (restricted_resource) means a capability is missing, not a bad token. Quote Notion's message and name the capabilities to grant, beside the credential's name. No test covers a 403 today. |
| [`notion.py`](../../../src/hscaffold/adapter/pm/notion/notion.py), [`test_failures.py`](../../../tests/contract/pm/notion/test_failures.py) | Every refusal of the PATCH becomes a forbidden transition, a 409 conflict included. The error gives the current status as "unknown" when it maps to no state, and the allowed statuses include the target just refused. Read the status name from the page, leave the target out of the list, and convert only a 400 validation error. |
| [`notion.py`](../../../src/hscaffold/adapter/pm/notion/notion.py), [`test_board.py`](../../../tests/contract/pm/notion/test_board.py) | `find_account` returns the first person whose name, email or email local part equals the handle, so two people sharing a display name or a local part give a silent wrong assignment. Prefer an exact email, and report an ambiguous handle. |
| [`notion.py`](../../../src/hscaffold/adapter/pm/notion/notion.py), [`test_board.py`](../../../tests/contract/pm/notion/test_board.py), [`handler.py`](../../../tests/contract/pm/notion/server/handler.py) | A page read returns at most 25 entries of a relation, so `link` would lose the rest for an item with more than 25 prerequisites (the largest here is 20, T9.08). Page through the property when `has_more` is true. A second parent link is also appended rather than replacing the first. |
| [`notion.py`](../../../src/hscaffold/adapter/pm/notion/notion.py), [`client.py`](../../../src/hscaffold/adapter/pm/notion/client/client.py), [`test_board.py`](../../../tests/contract/pm/notion/test_board.py) | A POST to `/v1/pages` is sent again after a 5xx, which may duplicate a page Notion had created. Query the title again before retrying a creation. A body of more than 100 paragraphs is likely refused, as Notion limits the children of one request: send the rest in later calls. |
| [`notion.py`](../../../src/hscaffold/adapter/pm/notion/notion.py) | The link degradation tells a person to call `add_relation_properties`, a Python method name. Name only what the person can do: add the Parent or Blocked by relation property in Notion. |
| [`test_client.py`](../../../tests/adapter/pm/notion/client/test_client.py), [`tests/contract/README.md`](../../../tests/contract/README.md), [`README.md`](../../../src/hscaffold/adapter/pm/notion/README.md) | The two body tests never check the body, and the 404 test checks only "404". The contract README places the missing-relation tests in `test_failures.py` while they are in `test_board.py`, and its tree draws `notion/` after a closing branch. The Notion README promises a list of its Proposed items that it does not give. |
| [`client.py`](../../../src/hscaffold/adapter/pm/notion/client/client.py), [`test_client.py`](../../../tests/adapter/pm/notion/client/test_client.py) | **First to do:** the store strips only the ends of a token. A token with a line break in its middle makes `http.client` raise a `ValueError` whose text quotes the Authorization header, token included, and `_send` does not catch it. Refuse such a token in `_token` without quoting it or chaining the cause, add a test, and check whether `CredentialToken` is the better place for every adapter. |
| [`README.md`](../../../src/hscaffold/adapter/pm/notion/README.md) | "Today `hscaffold doctor` checks the Git host only" is too narrow: doctor also checks the overrides, the drift and the AI tool adapters. Say that, of the Git host and the project-management tool, it checks only the Git host today. |
| [`README.md`](../../../src/hscaffold/adapter/pm/notion/README.md) | The errors table has no row for `SEProjectToolUnreachableError` (no network, a truncated answer, a body that is not JSON, a 5xx after the retries). Add it, with "check the network and the status of Notion". |
| [`test_client.py`](../../../tests/adapter/pm/notion/client/test_client.py) | The server thread is not a daemon and its `accept()` has no timeout, so a client that fails before connecting could hold the pytest process. Set a timeout on the listener or make the thread a daemon. |
