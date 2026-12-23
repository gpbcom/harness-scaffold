# 🎫 T4.13: Trello adapter

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- `project-management.tool: trello` now selects a Trello adapter: one card per phase, epic and ticket on the board named by `project-management.project`.
- A card is moved to the list of the mapped column. A list the board lacks is named and never created.
- Links, assignees and claims work as the interface requires, with Trello's missing links reported as degradations.
- The key and the token are read from the credential store, checked, and never shown in an answer, a log line or an error.
- A recorded Trello API and a stand-in server run the contract suite of the interface.

## 🏗️ How it works

1. **Registration:** the `trello` entry point maps to the adapter class, in [`pyproject.toml:35`](../../../pyproject.toml#L35).
2. **Credentials:** `TrelloApi` reads the key and the token once, through [`_credentials`](../../../src/hscaffold/adapter/pm/trello/api/api.py#L179), and refuses a secret with a line break, control or non-ASCII character in [`_checked`](../../../src/hscaffold/adapter/pm/trello/api/api.py#L155), before any call.
3. **A call:** [`request`](../../../src/hscaffold/adapter/pm/trello/api/api.py#L380) puts the key and token in an `Authorization` header, sends the parameters in the query of a GET or in the form body of a POST or PUT (so long text is not part of the address), and retries a 429 up to the attempt limit.
4. **One HTTP exchange:** [`_send`](../../../src/hscaffold/adapter/pm/trello/api/api.py#L274) wraps `urlopen`, and [`_parse`](../../../src/hscaffold/adapter/pm/trello/api/api.py#L306) and [`_refuse`](../../../src/hscaffold/adapter/pm/trello/api/api.py#L336) turn a cut answer, non-JSON or a refusal into the interface's own errors, with the credentials masked by [`_reason`](../../../src/hscaffold/adapter/pm/trello/api/api.py#L197).
5. **The board:** [`TrelloBoard`](../../../src/hscaffold/adapter/pm/trello/board/board.py#L17) finds the board by name ([`find`](../../../src/hscaffold/adapter/pm/trello/board/board.py#L99)), and reads its open lists, labels and members.
6. **The description block:** [`CardDescription`](../../../src/hscaffold/adapter/pm/trello/card/description.py#L8) keeps the item's kind and its parent and blocked-by links in a block after `--- hscaffold ---` at the end of the description.
7. **Recognising a card:** [`ROADMAP_ID`](../../../src/hscaffold/adapter/pm/trello/trello.py#L69) matches a roadmap ID at the start of a name, and [`_id_of`](../../../src/hscaffold/adapter/pm/trello/trello.py#L146) uses it. Cards with no such ID are left out of the listing.
8. **Creating:** [`create_item`](../../../src/hscaffold/adapter/pm/trello/trello.py#L456) returns the card whose name already starts with the ID, or posts a new one in the backlog list ([`_create_list`](../../../src/hscaffold/adapter/pm/trello/trello.py#L325)) with its labels. A milestone travels as a label ([`ensure_milestone`](../../../src/hscaffold/adapter/pm/trello/trello.py#L646) reports the degradation).
9. **Links:** [`link`](../../../src/hscaffold/adapter/pm/trello/trello.py#L556) writes the link in the description block, attaches the target card's URL, and returns a degradation naming the closest link.
10. **Moving:** [`move_item`](../../../src/hscaffold/adapter/pm/trello/trello.py#L592) looks up the list of the mapped column with [`_list_id`](../../../src/hscaffold/adapter/pm/trello/trello.py#L290), which raises a column error naming a missing list, then puts `idList`. A refusal becomes a transition error.
11. **Closing and claiming:** [`close_item`](../../../src/hscaffold/adapter/pm/trello/trello.py#L631) sets Trello's complete mark. [`assign`](../../../src/hscaffold/adapter/pm/trello/trello.py#L697) refuses a card another member holds, and [`unassign`](../../../src/hscaffold/adapter/pm/trello/trello.py#L739) removes every member.
12. **Access check:** [`check_access`](../../../src/hscaffold/adapter/pm/trello/trello.py#L395) reads the account and, through [`permissions`](../../../src/hscaffold/adapter/pm/trello/api/api.py#L439), the rights the token grants.

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`pyproject.toml`](../../../pyproject.toml) | Modified | [38](../../../pyproject.toml#L38) | +1 | −0 |
| [`src/hscaffold/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +403 | −511 |
| [`src/hscaffold/.graphify/graph.svg`](../../../src/hscaffold/.graphify/graph.svg) | Modified | 🔄 generated | +199308 | −194520 |
| [`src/hscaffold/adapter/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/adapter/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +31 | −27 |
| [`src/hscaffold/adapter/.graphify/graph.svg`](../../../src/hscaffold/adapter/.graphify/graph.svg) | Modified | 🔄 generated | +45513 | −40536 |
| [`src/hscaffold/adapter/pm/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/adapter/pm/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +27 | −23 |
| [`src/hscaffold/adapter/pm/.graphify/graph.svg`](../../../src/hscaffold/adapter/pm/.graphify/graph.svg) | Modified | 🔄 generated | +21958 | −16971 |
| [`src/hscaffold/adapter/pm/trello/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/adapter/pm/trello/.graphify/GRAPH_REPORT.md) | Added | 🔄 generated | +64 | −0 |
| [`src/hscaffold/adapter/pm/trello/.graphify/graph.svg`](../../../src/hscaffold/adapter/pm/trello/.graphify/graph.svg) | Added | 🔄 generated | +5476 | −0 |
| [`src/hscaffold/adapter/pm/trello/README.md`](../../../src/hscaffold/adapter/pm/trello/README.md) | Added | [1-195](../../../src/hscaffold/adapter/pm/trello/README.md#L1) | +195 | −0 |
| [`src/hscaffold/adapter/pm/trello/__init__.py`](../../../src/hscaffold/adapter/pm/trello/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/adapter/pm/trello/api/__init__.py`](../../../src/hscaffold/adapter/pm/trello/api/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/adapter/pm/trello/api/api.py`](../../../src/hscaffold/adapter/pm/trello/api/api.py) | Added | [1-458](../../../src/hscaffold/adapter/pm/trello/api/api.py#L1) | +458 | −0 |
| [`src/hscaffold/adapter/pm/trello/board/__init__.py`](../../../src/hscaffold/adapter/pm/trello/board/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/adapter/pm/trello/board/board.py`](../../../src/hscaffold/adapter/pm/trello/board/board.py) | Added | [1-276](../../../src/hscaffold/adapter/pm/trello/board/board.py#L1) | +276 | −0 |
| [`src/hscaffold/adapter/pm/trello/card/__init__.py`](../../../src/hscaffold/adapter/pm/trello/card/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/adapter/pm/trello/card/description.py`](../../../src/hscaffold/adapter/pm/trello/card/description.py) | Added | [1-146](../../../src/hscaffold/adapter/pm/trello/card/description.py#L1) | +146 | −0 |
| [`src/hscaffold/adapter/pm/trello/trello.py`](../../../src/hscaffold/adapter/pm/trello/trello.py) | Added | [1-850](../../../src/hscaffold/adapter/pm/trello/trello.py#L1) | +850 | −0 |
| [`tests/adapter/pm/trello/api/conftest.py`](../../../tests/adapter/pm/trello/api/conftest.py) | Added | [1-34](../../../tests/adapter/pm/trello/api/conftest.py#L1) | +34 | −0 |
| [`tests/adapter/pm/trello/api/test_api.py`](../../../tests/adapter/pm/trello/api/test_api.py) | Added | [1-291](../../../tests/adapter/pm/trello/api/test_api.py#L1) | +291 | −0 |
| [`tests/adapter/pm/trello/board/conftest.py`](../../../tests/adapter/pm/trello/board/conftest.py) | Added | [1-40](../../../tests/adapter/pm/trello/board/conftest.py#L1) | +40 | −0 |
| [`tests/adapter/pm/trello/board/test_board.py`](../../../tests/adapter/pm/trello/board/test_board.py) | Added | [1-141](../../../tests/adapter/pm/trello/board/test_board.py#L1) | +141 | −0 |
| [`tests/adapter/pm/trello/card/test_description.py`](../../../tests/adapter/pm/trello/card/test_description.py) | Added | [1-124](../../../tests/adapter/pm/trello/card/test_description.py#L1) | +124 | −0 |
| [`tests/adapter/pm/trello/trello/conftest.py`](../../../tests/adapter/pm/trello/trello/conftest.py) | Added | [1-116](../../../tests/adapter/pm/trello/trello/conftest.py#L1) | +116 | −0 |
| [`tests/adapter/pm/trello/trello/test_assignees.py`](../../../tests/adapter/pm/trello/trello/test_assignees.py) | Added | [1-107](../../../tests/adapter/pm/trello/trello/test_assignees.py#L1) | +107 | −0 |
| [`tests/adapter/pm/trello/trello/test_credentials.py`](../../../tests/adapter/pm/trello/trello/test_credentials.py) | Added | [1-197](../../../tests/adapter/pm/trello/trello/test_credentials.py#L1) | +197 | −0 |
| [`tests/adapter/pm/trello/trello/test_items.py`](../../../tests/adapter/pm/trello/trello/test_items.py) | Added | [1-257](../../../tests/adapter/pm/trello/trello/test_items.py#L1) | +257 | −0 |
| [`tests/adapter/pm/trello/trello/test_links.py`](../../../tests/adapter/pm/trello/trello/test_links.py) | Added | [1-117](../../../tests/adapter/pm/trello/trello/test_links.py#L1) | +117 | −0 |
| [`tests/adapter/pm/trello/trello/test_moves.py`](../../../tests/adapter/pm/trello/trello/test_moves.py) | Added | [1-105](../../../tests/adapter/pm/trello/trello/test_moves.py#L1) | +105 | −0 |
| [`tests/contract/README.md`](../../../tests/contract/README.md) | Modified | [34-35](../../../tests/contract/README.md#L34), [258-264](../../../tests/contract/README.md#L258), [416-431](../../../tests/contract/README.md#L416), [648-659](../../../tests/contract/README.md#L648), [731-734](../../../tests/contract/README.md#L731), [738-739](../../../tests/contract/README.md#L738) | +43 | −0 |
| [`tests/contract/pm/trello/conftest.py`](../../../tests/contract/pm/trello/conftest.py) | Added | [1-48](../../../tests/contract/pm/trello/conftest.py#L1) | +48 | −0 |
| [`tests/contract/pm/trello/recording/trello-api.json`](../../../tests/contract/pm/trello/recording/trello-api.json) | Added | [1-49](../../../tests/contract/pm/trello/recording/trello-api.json#L1) | +49 | −0 |
| [`tests/contract/pm/trello/server/handler.py`](../../../tests/contract/pm/trello/server/handler.py) | Added | [1-253](../../../tests/contract/pm/trello/server/handler.py#L1) | +253 | −0 |
| [`tests/contract/pm/trello/server/server.py`](../../../tests/contract/pm/trello/server/server.py) | Added | [1-118](../../../tests/contract/pm/trello/server/server.py#L1) | +118 | −0 |
| [`tests/contract/pm/trello/server/test_server.py`](../../../tests/contract/pm/trello/server/test_server.py) | Added | [1-278](../../../tests/contract/pm/trello/server/test_server.py#L1) | +278 | −0 |
| [`tests/contract/pm/trello/test_contract.py`](../../../tests/contract/pm/trello/test_contract.py) | Added | [1-38](../../../tests/contract/pm/trello/test_contract.py#L1) | +38 | −0 |
| [`tests/contract/pm/trello/test_registration.py`](../../../tests/contract/pm/trello/test_registration.py) | Added | [1-49](../../../tests/contract/pm/trello/test_registration.py#L1) | +49 | −0 |
| [`tests/contract/pm/trello/test_secret.py`](../../../tests/contract/pm/trello/test_secret.py) | Added | [1-92](../../../tests/contract/pm/trello/test_secret.py#L1) | +92 | −0 |
| [`tests/contract/pm/trello/test_workflow.py`](../../../tests/contract/pm/trello/test_workflow.py) | Added | [1-81](../../../tests/contract/pm/trello/test_workflow.py#L1) | +81 | −0 |
| **39 files** | | | **+277284** | **−252588** |
<!-- /changes -->

- [`pyproject.toml`](../../../pyproject.toml), line [`35`](../../../pyproject.toml#L35): the `trello` entry point.
- [`src/hscaffold/adapter/pm/trello/trello.py`](../../../src/hscaffold/adapter/pm/trello/trello.py): the adapter, on the interface of T4.08.
- [`src/hscaffold/adapter/pm/trello/api/api.py`](../../../src/hscaffold/adapter/pm/trello/api/api.py): the HTTP client, credentials and errors.
- [`src/hscaffold/adapter/pm/trello/board/board.py`](../../../src/hscaffold/adapter/pm/trello/board/board.py): the board, its lists, labels and members.
- [`src/hscaffold/adapter/pm/trello/card/description.py`](../../../src/hscaffold/adapter/pm/trello/card/description.py): the block kept in a description.
- [`src/hscaffold/adapter/pm/trello/README.md`](../../../src/hscaffold/adapter/pm/trello/README.md) and the `.graphify` files of `src/hscaffold/` and `adapter/pm/`: the folder's documentation and graphs (TKT-29).
- [`tests/adapter/pm/trello/`](../../../tests/adapter/pm/trello/api/test_api.py): unit tests of the client, board, description and adapter (items, links, moves, assignees, credentials).
- [`tests/contract/pm/trello/`](../../../tests/contract/pm/trello/test_contract.py): the contract suite, the secret test, the workflow that forbids a move, the stand-in server and the recording [`trello-api.json`](../../../tests/contract/pm/trello/recording/trello-api.json).
- [`tests/contract/README.md`](../../../tests/contract/README.md): the Trello suite added to the contract README.

## 🧪 How to test it

```bash
uv run pytest tests/adapter/pm/trello -n 2
uv run pytest tests/contract/pm/trello -n 2
uv run pytest tests -q -n 2 --ignore=tests/harness --ignore=tests/ci
```

The first two run the adapter and the contract suite against the stand-in. The third shows that nothing else changed.

## 🧾 Evidence

- [Project tests](tests-evidences/pytest.txt): 13,402 passed, 16 skipped.
- [Harness tests](tests-evidences/pytest-harness.txt): 3,386 passed.
- [Ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt) and [mypy](tests-evidences/mypy.txt).
- [Merged onto develop](tests-evidences/onto-develop.txt), [ticket references](tests-evidences/ticket-refs.txt) and [structure with open tickets](tests-evidences/structure-with-open-tickets.txt).
- [Review findings](tests-evidences/review-findings.json), [verdict](tests-evidences/verdict.json), [plan view](tests-evidences/plan-view.txt) and [planner facts](tests-evidences/planner-facts.md).

## 🧐 Assumptions accepted

- A phase is a card, a milestone is a label, and closing a card sets Trello's complete mark: these points are Proposed in REQ-T04-09.
- A 401 names both credentials, since Trello does not say which one it refused.
- The token needs the read and write permissions only.
- The stand-in follows Trello's public reference, since no account was available.
- The smaller reading and naming choices of K06, K11, K12 and K13, accepted in the previous round.
- A credential with a non-ASCII character is refused like one with a line break: the conservative choice, with an error that says what to do.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/adapter/pm/trello/trello.py`](../../../src/hscaffold/adapter/pm/trello/trello.py#L69), [`tests/adapter/pm/trello/trello/test_items.py`](../../../tests/adapter/pm/trello/trello/test_items.py) | K13 (tests K06). `ROADMAP_ID` accepts any capitals and digits, so a person's card such as `Q3 planning` or `V2 launch` is still listed as a ticket. The Jira adapter accepts only `P<n>`, `E<n>.<n>` and `T<n>.<n>`. Use the same shapes, and add such a card to the listing test. |
| [`src/hscaffold/adapter/pm/trello/api/api.py`](../../../src/hscaffold/adapter/pm/trello/api/api.py#L197), [`tests/adapter/pm/trello/api/test_api.py`](../../../tests/adapter/pm/trello/api/test_api.py) | K11 (tests K04). `_reason` masks the raw token only, while `permissions` sends it percent-encoded in the path. Mask `urllib.parse.quote(secret, safe='')` as well. |
| [`tests/adapter/pm/trello/api/test_api.py`](../../../tests/adapter/pm/trello/api/test_api.py), [`tests/contract/pm/trello/server/handler.py`](../../../tests/contract/pm/trello/server/handler.py) | K04 and K01. The stand-in cuts only 200 answers, so `_error_body` (a cut error answer) has no test. Let it cut a refused answer too, and assert `SEProjectToolUnreachableError`. |
| [`src/hscaffold/adapter/pm/trello/api/api.py`](../../../src/hscaffold/adapter/pm/trello/api/api.py#L216), [`tests/adapter/pm/trello/api/test_api.py`](../../../tests/adapter/pm/trello/api/test_api.py) | K11 (tests K04). `_wait` has no upper bound on `Retry-After`, so a large value blocks the command. Cap the wait. Carried over. |
| [`src/hscaffold/adapter/pm/README.md`](../../../src/hscaffold/adapter/pm/README.md) | K14. The status note, the table of adapters and the structure tree do not mention `trello/`. Add it to all three. Carried over. |
| [`tests/contract/README.md`](../../../tests/contract/README.md) | K15. Add a blank line between step 26 and the heading `### The headless suite`. Say that the Trello recording was written from Trello's public reference, not captured from a live board. The second point is carried over. |
| [`src/hscaffold/adapter/pm/trello/trello.py`](../../../src/hscaffold/adapter/pm/trello/trello.py), [`tests/adapter/pm/trello/trello/test_moves.py`](../../../tests/adapter/pm/trello/trello/test_moves.py), [`tests/adapter/pm/trello/trello/test_assignees.py`](../../../tests/adapter/pm/trello/trello/test_assignees.py) | K13 (tests K06). Carried over: quote Trello's own reason when a move is refused, end the adapter's error messages with full stops, check the members again after a claim so that two simultaneous claims cannot both succeed, and read the board less often in `create_item` and `move_item`. |
