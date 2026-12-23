# 🎫 T4.15: Shortcut adapter

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- A project can choose Shortcut with `project-management.tool: shortcut`: each phase, epic and ticket becomes one story, found again by its roadmap ID.
- A roadmap epic is also a Shortcut epic holding its tickets, a prerequisite is a "blocks" story link, and a phase is an objective (or a label, reported, when objectives are refused).
- A move sets the workflow state of the mapped column. A missing state or a forbidden move raises an error of the interface that names the states.
- The token comes from the credential store, never appears in a log, an answer or an error, and rate limits are retried within a limit.
- A project that does not choose Shortcut sees no change.

## 🏗️ How it works

1. **Registration:** the adapter is an entry point of the `hscaffold.pm_tools` group, in [`pyproject.toml`](../../../pyproject.toml), so the lookup finds it by its tool name.
2. **The adapter is built:** [`shortcut.py:83`](../../../src/hscaffold/adapter/pm/shortcut/shortcut.py#L83) takes the project, the client and the story reader.
3. **Every call goes through one HTTP client:** [`client.py:219`](../../../src/hscaffold/adapter/pm/shortcut/rest/client.py#L219) sends the request in a bounded loop and retries a 429.
4. **The token is read once:** [`client.py:103`](../../../src/hscaffold/adapter/pm/shortcut/rest/client.py#L103) reads the store at the first request and caches it.
5. **One send, standard library only:** [`client.py:148`](../../../src/hscaffold/adapter/pm/shortcut/rest/client.py#L148) catches the HTTP error to read the status and body, and [`client.py:186`](../../../src/hscaffold/adapter/pm/shortcut/rest/client.py#L186) turns the status into an error of the interface.
6. **The team and workflow are looked up once:** [`shortcut.py:249`](../../../src/hscaffold/adapter/pm/shortcut/shortcut.py#L249) finds the team named by `project-management.project` and its workflow.
7. **A story becomes a board item:** [`shortcut.py:404`](../../../src/hscaffold/adapter/pm/shortcut/shortcut.py#L404) fetches the context (states, members, epics, story links) and [`reader.py:178`](../../../src/hscaffold/adapter/pm/shortcut/story/reader.py#L178) builds the item from it. The roadmap ID is read from the title at [`reader.py:148`](../../../src/hscaffold/adapter/pm/shortcut/story/reader.py#L148).
8. **Creating an item:** [`shortcut.py:697`](../../../src/hscaffold/adapter/pm/shortcut/shortcut.py#L697) returns the existing story of that roadmap ID, else posts one; an epic item also gets its Shortcut epic ([`shortcut.py:519`](../../../src/hscaffold/adapter/pm/shortcut/shortcut.py#L519)).
9. **Links:** [`shortcut.py:780`](../../../src/hscaffold/adapter/pm/shortcut/shortcut.py#L780) dispatches on the link kind: a parent link ([`shortcut.py:595`](../../../src/hscaffold/adapter/pm/shortcut/shortcut.py#L595)) sets the Shortcut epic, a blocked-by link ([`shortcut.py:622`](../../../src/hscaffold/adapter/pm/shortcut/shortcut.py#L622)) posts a "blocks" link from the blocker.
10. **Phases:** [`shortcut.py:875`](../../../src/hscaffold/adapter/pm/shortcut/shortcut.py#L875) makes an objective, falling back to a label with a degradation when objectives are refused.
11. **Moves:** [`shortcut.py:800`](../../../src/hscaffold/adapter/pm/shortcut/shortcut.py#L800) sets the state of the column's name; a missing state is reported by [`shortcut.py:679`](../../../src/hscaffold/adapter/pm/shortcut/shortcut.py#L679) and refused at the move.
12. **Assignees:** [`shortcut.py:987`](../../../src/hscaffold/adapter/pm/shortcut/shortcut.py#L987) finds the member by mention name, email or email local part; [`shortcut.py:942`](../../../src/hscaffold/adapter/pm/shortcut/shortcut.py#L942) refuses a story held by another account.
13. **Filing an issue:** [`shortcut.py:1030`](../../../src/hscaffold/adapter/pm/shortcut/shortcut.py#L1030) searches with descriptions ([`shortcut.py:364`](../../../src/hscaffold/adapter/pm/shortcut/shortcut.py#L364)) and compares the fingerprint with whole lines, so one fingerprint gives one story.

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`pyproject.toml`](../../../pyproject.toml) | Modified | [34](../../../pyproject.toml#L34) | +1 | −0 |
| [`src/hscaffold/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +439 | −476 |
| [`src/hscaffold/.graphify/graph.svg`](../../../src/hscaffold/.graphify/graph.svg) | Modified | 🔄 generated | +187536 | −183060 |
| [`src/hscaffold/adapter/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/adapter/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +36 | −33 |
| [`src/hscaffold/adapter/.graphify/graph.svg`](../../../src/hscaffold/adapter/.graphify/graph.svg) | Modified | 🔄 generated | +31088 | −26397 |
| [`src/hscaffold/adapter/pm/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/adapter/pm/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +29 | −26 |
| [`src/hscaffold/adapter/pm/.graphify/graph.svg`](../../../src/hscaffold/adapter/pm/.graphify/graph.svg) | Modified | 🔄 generated | +10423 | −5732 |
| [`src/hscaffold/adapter/pm/shortcut/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/adapter/pm/shortcut/.graphify/GRAPH_REPORT.md) | Added | 🔄 generated | +59 | −0 |
| [`src/hscaffold/adapter/pm/shortcut/.graphify/graph.svg`](../../../src/hscaffold/adapter/pm/shortcut/.graphify/graph.svg) | Added | 🔄 generated | +5121 | −0 |
| [`src/hscaffold/adapter/pm/shortcut/README.md`](../../../src/hscaffold/adapter/pm/shortcut/README.md) | Added | [1-194](../../../src/hscaffold/adapter/pm/shortcut/README.md#L1) | +194 | −0 |
| [`src/hscaffold/adapter/pm/shortcut/__init__.py`](../../../src/hscaffold/adapter/pm/shortcut/__init__.py) | Added | [1](../../../src/hscaffold/adapter/pm/shortcut/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/adapter/pm/shortcut/rest/__init__.py`](../../../src/hscaffold/adapter/pm/shortcut/rest/__init__.py) | Added | [1](../../../src/hscaffold/adapter/pm/shortcut/rest/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/adapter/pm/shortcut/rest/client.py`](../../../src/hscaffold/adapter/pm/shortcut/rest/client.py) | Added | [1-269](../../../src/hscaffold/adapter/pm/shortcut/rest/client.py#L1) | +269 | −0 |
| [`src/hscaffold/adapter/pm/shortcut/shortcut.py`](../../../src/hscaffold/adapter/pm/shortcut/shortcut.py) | Added | [1-1074](../../../src/hscaffold/adapter/pm/shortcut/shortcut.py#L1) | +1074 | −0 |
| [`src/hscaffold/adapter/pm/shortcut/story/__init__.py`](../../../src/hscaffold/adapter/pm/shortcut/story/__init__.py) | Added | [1](../../../src/hscaffold/adapter/pm/shortcut/story/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/adapter/pm/shortcut/story/reader.py`](../../../src/hscaffold/adapter/pm/shortcut/story/reader.py) | Added | [1-225](../../../src/hscaffold/adapter/pm/shortcut/story/reader.py#L1) | +225 | −0 |
| [`tests/adapter/pm/shortcut/rest/test_client.py`](../../../tests/adapter/pm/shortcut/rest/test_client.py) | Added | [1-193](../../../tests/adapter/pm/shortcut/rest/test_client.py#L1) | +193 | −0 |
| [`tests/adapter/pm/shortcut/story/test_reader.py`](../../../tests/adapter/pm/shortcut/story/test_reader.py) | Added | [1-205](../../../tests/adapter/pm/shortcut/story/test_reader.py#L1) | +205 | −0 |
| [`tests/adapter/pm/shortcut/test_shortcut.py`](../../../tests/adapter/pm/shortcut/test_shortcut.py) | Added | [1-138](../../../tests/adapter/pm/shortcut/test_shortcut.py#L1) | +138 | −0 |
| [`tests/contract/README.md`](../../../tests/contract/README.md) | Modified | [33](../../../tests/contract/README.md#L33), [83](../../../tests/contract/README.md#L83), [230-238](../../../tests/contract/README.md#L230), [334-345](../../../tests/contract/README.md#L334), [506-518](../../../tests/contract/README.md#L506), [572-576](../../../tests/contract/README.md#L572), [585](../../../tests/contract/README.md#L585) | +42 | −0 |
| [`tests/contract/pm/shortcut/conftest.py`](../../../tests/contract/pm/shortcut/conftest.py) | Added | [1-54](../../../tests/contract/pm/shortcut/conftest.py#L1) | +54 | −0 |
| [`tests/contract/pm/shortcut/fake/handler.py`](../../../tests/contract/pm/shortcut/fake/handler.py) | Added | [1-51](../../../tests/contract/pm/shortcut/fake/handler.py#L1) | +51 | −0 |
| [`tests/contract/pm/shortcut/fake/server.py`](../../../tests/contract/pm/shortcut/fake/server.py) | Added | [1-67](../../../tests/contract/pm/shortcut/fake/server.py#L1) | +67 | −0 |
| [`tests/contract/pm/shortcut/fake/workspace.py`](../../../tests/contract/pm/shortcut/fake/workspace.py) | Added | [1-252](../../../tests/contract/pm/shortcut/fake/workspace.py#L1) | +252 | −0 |
| [`tests/contract/pm/shortcut/recording/workspace.json`](../../../tests/contract/pm/shortcut/recording/workspace.json) | Added | [1-122](../../../tests/contract/pm/shortcut/recording/workspace.json#L1) | +122 | −0 |
| [`tests/contract/pm/shortcut/test_assignee.py`](../../../tests/contract/pm/shortcut/test_assignee.py) | Added | [1-138](../../../tests/contract/pm/shortcut/test_assignee.py#L1) | +138 | −0 |
| [`tests/contract/pm/shortcut/test_board.py`](../../../tests/contract/pm/shortcut/test_board.py) | Added | [1-420](../../../tests/contract/pm/shortcut/test_board.py#L1) | +420 | −0 |
| [`tests/contract/pm/shortcut/test_contract.py`](../../../tests/contract/pm/shortcut/test_contract.py) | Added | [1-38](../../../tests/contract/pm/shortcut/test_contract.py#L1) | +38 | −0 |
| [`tests/contract/pm/shortcut/test_move.py`](../../../tests/contract/pm/shortcut/test_move.py) | Added | [1-186](../../../tests/contract/pm/shortcut/test_move.py#L1) | +186 | −0 |
| [`tests/contract/pm/shortcut/test_token.py`](../../../tests/contract/pm/shortcut/test_token.py) | Added | [1-152](../../../tests/contract/pm/shortcut/test_token.py#L1) | +152 | −0 |
| **30 files** | | | **+238555** | **−215724** |
<!-- /changes -->

- [`pyproject.toml`](../../../pyproject.toml): the `shortcut` entry point.
- [`../../../src/hscaffold/adapter/pm/shortcut/shortcut.py`](../../../src/hscaffold/adapter/pm/shortcut/shortcut.py): the adapter, every operation of the interface.
- [`../../../src/hscaffold/adapter/pm/shortcut/rest/client.py`](../../../src/hscaffold/adapter/pm/shortcut/rest/client.py): the HTTP client with token and retry, lines [`219-260`](../../../src/hscaffold/adapter/pm/shortcut/rest/client.py#L219) for the loop.
- [`../../../src/hscaffold/adapter/pm/shortcut/story/reader.py`](../../../src/hscaffold/adapter/pm/shortcut/story/reader.py): converts a story and its context to a board item.
- [`../../../src/hscaffold/adapter/pm/shortcut/README.md`](../../../src/hscaffold/adapter/pm/shortcut/README.md): the folder's README and its graph.
- [`tests/adapter/pm/shortcut/`](../../../tests/adapter/pm/shortcut/test_shortcut.py): unit tests of the adapter, [client](../../../tests/adapter/pm/shortcut/rest/test_client.py) and [reader](../../../tests/adapter/pm/shortcut/story/test_reader.py).
- [`tests/contract/pm/shortcut/`](../../../tests/contract/pm/shortcut/test_contract.py): the contract suite against a stand-in server ([`fake/workspace.py`](../../../tests/contract/pm/shortcut/fake/workspace.py), [`recording/workspace.json`](../../../tests/contract/pm/shortcut/recording/workspace.json)), with [board](../../../tests/contract/pm/shortcut/test_board.py), [move](../../../tests/contract/pm/shortcut/test_move.py), [assignee](../../../tests/contract/pm/shortcut/test_assignee.py) and [token](../../../tests/contract/pm/shortcut/test_token.py) tests.
- [`tests/contract/README.md`](../../../tests/contract/README.md): the Shortcut suite added to the page.
- The `.graphify/` reports and graphs of [`src/hscaffold`](../../../src/hscaffold/.graphify/GRAPH_REPORT.md), [`adapter`](../../../src/hscaffold/adapter/.graphify/GRAPH_REPORT.md), [`adapter/pm`](../../../src/hscaffold/adapter/pm/.graphify/GRAPH_REPORT.md), [`shortcut`](../../../src/hscaffold/adapter/pm/shortcut/.graphify/GRAPH_REPORT.md) and [`tests/contract`](../../../tests/contract/.graphify/GRAPH_REPORT.md) are redrawn.

## 🧪 How to test it

```bash
uv run pytest tests/contract/pm/shortcut tests/adapter/pm/shortcut -n 2
uv run mypy src/hscaffold/adapter/pm/shortcut
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 12966 passed, 16 skipped.
- [pytest-harness](tests-evidences/pytest-harness.txt): the harness tests pass.
- [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt) and [mypy](tests-evidences/mypy.txt): pass.
- [onto-develop](tests-evidences/onto-develop.txt), [verdict](tests-evidences/verdict.json), [ticket-refs](tests-evidences/ticket-refs.txt), [structure-with-open-tickets](tests-evidences/structure-with-open-tickets.txt) (skipped, no other ticket open) and [plan-view](tests-evidences/plan-view.txt).

## 🧐 Assumptions accepted

- `project-management.project` is the name or mention name of a Shortcut team: Proposed in REQ-T04-11, and an unknown team is refused by name.
- The credential is an API token of the person, read from the credential store or `HSCAFFOLD_SHORTCUT_TOKEN`: Proposed in REQ-T04-11 and consistent with REQ-T08-05.
- A phase is an objective, or a label with a reported degradation when the workspace refuses objectives (criterion 4).
- A prerequisite is a "blocks" story link made from the blocker: Proposed in REQ-T04-11, to be confirmed against the live API.
- `POST /stories/search` leaves the description out unless `includes_description` is true: not checked against the live API; the stand-in enforces it.
- The three systems are Windows, macOS and Linux, as the Platforms page states. Only the local run is in the evidence; the CI matrix covers the others.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`shortcut.py`](../../../src/hscaffold/adapter/pm/shortcut/shortcut.py), [`test_board.py`](../../../tests/contract/pm/shortcut/test_board.py) | Owner K14. `_link_parent` ([line 595](../../../src/hscaffold/adapter/pm/shortcut/shortcut.py#L595)) validates only `to_id`: call `_story_path('link', from_id)` first, as `_link_blocked_by` does, and test it. |
| [`shortcut.py`](../../../src/hscaffold/adapter/pm/shortcut/shortcut.py), [`test_board.py`](../../../tests/contract/pm/shortcut/test_board.py) | Owner K14. `create_item` ([line 716](../../../src/hscaffold/adapter/pm/shortcut/shortcut.py#L716)) keeps the title when it starts with the roadmap ID, but the reader wants a space, a colon or the end after it; test `self.reader.roadmap_id(title) == roadmap_id` instead. |
| [`shortcut.py`](../../../src/hscaffold/adapter/pm/shortcut/shortcut.py), [`workspace.py`](../../../tests/contract/pm/shortcut/fake/workspace.py), [`test_board.py`](../../../tests/contract/pm/shortcut/test_board.py) | Owner K14. `link` always posts and relies on the server to ignore a duplicate: read `story_links` first, or record the assumption to confirm on the live API. |
| [`client.py`](../../../src/hscaffold/adapter/pm/shortcut/rest/client.py), [`test_client.py`](../../../tests/adapter/pm/shortcut/rest/test_client.py) | Owner K12. `_send` ([line 148](../../../src/hscaffold/adapter/pm/shortcut/rest/client.py#L148)) catches `OSError` only, not `http.client.HTTPException`; a 429 waits a fixed 2 s and ignores `Retry-After`. |
| [`shortcut.py`](../../../src/hscaffold/adapter/pm/shortcut/shortcut.py), [`test_move.py`](../../../tests/contract/pm/shortcut/test_move.py) | Owner K14. `move_item` ([line 800](../../../src/hscaffold/adapter/pm/shortcut/shortcut.py#L800)) reports every refusal as a workflow refusal and lists the refused target among the allowed states: quote the reason and leave the target out. |
| [`src/hscaffold/adapter/pm/README.md`](../../../src/hscaffold/adapter/pm/README.md) | Add the Shortcut row, tree line and T4.15 status. |
| [`shortcut.py`](../../../src/hscaffold/adapter/pm/shortcut/shortcut.py), [`test_board.py`](../../../tests/contract/pm/shortcut/test_board.py) | Owner K14. `check_access` ([line 643](../../../src/hscaffold/adapter/pm/shortcut/shortcut.py#L643)) always grants read and write: read the member's role, or say in the README that rights are not checked. |
| [`README.md`](../../../src/hscaffold/adapter/pm/shortcut/README.md) | Owner K15. Label the status edges "below 400" and "any other status", and keep one sentence on the token. |
| [`test_board.py`](../../../tests/contract/pm/shortcut/test_board.py) | Owner K07. Assert that `file_issue`'s search sends `includes_description` and `list_items`'s does not. |
| [`project_tool.py`](../../../src/hscaffold/adapter/pm/project_tool.py) | No module outside `adapter/pm/` calls `check_columns`, so `doctor` does not report a missing state yet. Record which ticket wires it. |
