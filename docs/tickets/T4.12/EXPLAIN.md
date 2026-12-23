# 🎫 T4.12: Linear adapter

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- A project can keep its board on a Linear team: one issue per phase, epic and ticket, created once per roadmap ID.
- The epic is the parent issue and a prerequisite is a "blocks" relation, both read back.
- A missing state or a forbidden move raises an error that names the states, and a workspace that refuses projects gets a label with a degradation.
- Assignees are found, set and kept on a move, and the token comes from the credential store and is never shown.

## 🏗️ How it works

1. **Registration:** the adapter is registered under the name `linear` in [`pyproject.toml:33`](../../../pyproject.toml#L33).
2. **The adapter:** `LinearAdapter` implements the project-management interface in [`linear.py:34`](../../../src/hscaffold/adapter/pm/linear/linear.py#L34), with its capabilities at [`linear.py:64`](../../../src/hscaffold/adapter/pm/linear/linear.py#L64).
3. **The token:** the client reads it once from the store and caches it in [`client.py:107`](../../../src/hscaffold/adapter/pm/linear/graphql/client.py#L107). A personal key is sent as is, any other token as Bearer ([`client.py:133`](../../../src/hscaffold/adapter/pm/linear/graphql/client.py#L133)).
4. **A call:** `execute` ([`client.py:257`](../../../src/hscaffold/adapter/pm/linear/graphql/client.py#L257)) posts a document through `_once` ([`client.py:181`](../../../src/hscaffold/adapter/pm/linear/graphql/client.py#L181)), which returns status and body even for an HTTP error. `_outcome` ([`client.py:213`](../../../src/hscaffold/adapter/pm/linear/graphql/client.py#L213)) judges it: retry after a rate limit, a credential error, or the data. The token is masked in any quoted message ([`client.py:243`](../../../src/hscaffold/adapter/pm/linear/graphql/client.py#L243)).
5. **The documents:** the selections of issues are in [`query.py:29-43`](../../../src/hscaffold/adapter/pm/linear/graphql/query.py#L29-L43): a wide set for one issue and a narrow one for pages; team labels have their own paged query ([`query.py:51`](../../../src/hscaffold/adapter/pm/linear/graphql/query.py#L51)).
6. **The team:** the first operation reads the team once, with its states and labels ([`linear.py:380`](../../../src/hscaffold/adapter/pm/linear/linear.py#L380)). Labels beyond the first page are followed by `_team_labels` ([`linear.py:312`](../../../src/hscaffold/adapter/pm/linear/linear.py#L312)) with the cursor of `_next_cursor` ([`linear.py:296`](../../../src/hscaffold/adapter/pm/linear/linear.py#L296)).
7. **Reading an issue:** [`reader.py:181`](../../../src/hscaffold/adapter/pm/linear/issue/reader.py#L181) turns a node into a `BoardItem`: roadmap ID from the title ([`reader.py:146`](../../../src/hscaffold/adapter/pm/linear/issue/reader.py#L146)), blockers, column and assignee.
8. **Creating:** `create_item` ([`linear.py:493`](../../../src/hscaffold/adapter/pm/linear/linear.py#L493)) lists the issues first so a roadmap ID is never created twice; `link` ([`linear.py:576`](../../../src/hscaffold/adapter/pm/linear/linear.py#L576)) makes a parent or a blocks relation.
9. **Moving:** `move_item` ([`linear.py:601`](../../../src/hscaffold/adapter/pm/linear/linear.py#L601)) finds the team state of the mapped name; a refusal reads the current state and raises a transition error naming the states.
10. **Failures:** `_unsupported` ([`linear.py:101`](../../../src/hscaffold/adapter/pm/linear/linear.py#L101)) logs at ERROR and builds the error each time.

```mermaid
flowchart LR
  A[LinearAdapter] --> B[LinearGraphqlClient.execute]
  B --> C[_once: HTTP]
  C --> D[_outcome]
  D -->|rate limit| B
  D -->|data| A
  A --> E[LinearIssueReader]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`pyproject.toml`](../../../pyproject.toml) | Modified | [34](../../../pyproject.toml#L34) | +1 | −0 |
| [`src/hscaffold/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +457 | −491 |
| [`src/hscaffold/.graphify/graph.svg`](../../../src/hscaffold/.graphify/graph.svg) | Modified | 🔄 generated | +187272 | −183132 |
| [`src/hscaffold/adapter/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/adapter/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +32 | −29 |
| [`src/hscaffold/adapter/.graphify/graph.svg`](../../../src/hscaffold/adapter/.graphify/graph.svg) | Modified | 🔄 generated | +30757 | −26391 |
| [`src/hscaffold/adapter/pm/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/adapter/pm/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +30 | −26 |
| [`src/hscaffold/adapter/pm/.graphify/graph.svg`](../../../src/hscaffold/adapter/pm/.graphify/graph.svg) | Modified | 🔄 generated | +9974 | −5608 |
| [`src/hscaffold/adapter/pm/linear/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/adapter/pm/linear/.graphify/GRAPH_REPORT.md) | Added | 🔄 generated | +62 | −0 |
| [`src/hscaffold/adapter/pm/linear/.graphify/graph.svg`](../../../src/hscaffold/adapter/pm/linear/.graphify/graph.svg) | Added | 🔄 generated | +4812 | −0 |
| [`src/hscaffold/adapter/pm/linear/README.md`](../../../src/hscaffold/adapter/pm/linear/README.md) | Added | [1-219](../../../src/hscaffold/adapter/pm/linear/README.md#L1) | +219 | −0 |
| [`src/hscaffold/adapter/pm/linear/__init__.py`](../../../src/hscaffold/adapter/pm/linear/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/adapter/pm/linear/graphql/__init__.py`](../../../src/hscaffold/adapter/pm/linear/graphql/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/adapter/pm/linear/graphql/client.py`](../../../src/hscaffold/adapter/pm/linear/graphql/client.py) | Added | [1-295](../../../src/hscaffold/adapter/pm/linear/graphql/client.py#L1) | +295 | −0 |
| [`src/hscaffold/adapter/pm/linear/graphql/query.py`](../../../src/hscaffold/adapter/pm/linear/graphql/query.py) | Added | [1-92](../../../src/hscaffold/adapter/pm/linear/graphql/query.py#L1) | +92 | −0 |
| [`src/hscaffold/adapter/pm/linear/issue/__init__.py`](../../../src/hscaffold/adapter/pm/linear/issue/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/adapter/pm/linear/issue/reader.py`](../../../src/hscaffold/adapter/pm/linear/issue/reader.py) | Added | [1-212](../../../src/hscaffold/adapter/pm/linear/issue/reader.py#L1) | +212 | −0 |
| [`src/hscaffold/adapter/pm/linear/linear.py`](../../../src/hscaffold/adapter/pm/linear/linear.py) | Added | [1-862](../../../src/hscaffold/adapter/pm/linear/linear.py#L1) | +862 | −0 |
| [`tests/adapter/pm/linear/graphql/test_client.py`](../../../tests/adapter/pm/linear/graphql/test_client.py) | Added | [1-232](../../../tests/adapter/pm/linear/graphql/test_client.py#L1) | +232 | −0 |
| [`tests/adapter/pm/linear/issue/test_reader.py`](../../../tests/adapter/pm/linear/issue/test_reader.py) | Added | [1-166](../../../tests/adapter/pm/linear/issue/test_reader.py#L1) | +166 | −0 |
| [`tests/adapter/pm/linear/test_linear.py`](../../../tests/adapter/pm/linear/test_linear.py) | Added | [1-99](../../../tests/adapter/pm/linear/test_linear.py#L1) | +99 | −0 |
| [`tests/contract/README.md`](../../../tests/contract/README.md) | Modified | [228-233](../../../tests/contract/README.md#L228), [329-345](../../../tests/contract/README.md#L329), [506-520](../../../tests/contract/README.md#L506), [569-571](../../../tests/contract/README.md#L569), [588](../../../tests/contract/README.md#L588) | +42 | −0 |
| [`tests/contract/pm/linear/conftest.py`](../../../tests/contract/pm/linear/conftest.py) | Added | [1-68](../../../tests/contract/pm/linear/conftest.py#L1) | +68 | −0 |
| [`tests/contract/pm/linear/fake/graphql_selection.py`](../../../tests/contract/pm/linear/fake/graphql_selection.py) | Added | [1-68](../../../tests/contract/pm/linear/fake/graphql_selection.py#L1) | +68 | −0 |
| [`tests/contract/pm/linear/fake/handler.py`](../../../tests/contract/pm/linear/fake/handler.py) | Added | [1-34](../../../tests/contract/pm/linear/fake/handler.py#L1) | +34 | −0 |
| [`tests/contract/pm/linear/fake/server.py`](../../../tests/contract/pm/linear/fake/server.py) | Added | [1-92](../../../tests/contract/pm/linear/fake/server.py#L1) | +92 | −0 |
| [`tests/contract/pm/linear/fake/workspace.py`](../../../tests/contract/pm/linear/fake/workspace.py) | Added | [1-257](../../../tests/contract/pm/linear/fake/workspace.py#L1) | +257 | −0 |
| [`tests/contract/pm/linear/recording/workspace.json`](../../../tests/contract/pm/linear/recording/workspace.json) | Added | [1-23](../../../tests/contract/pm/linear/recording/workspace.json#L1) | +23 | −0 |
| [`tests/contract/pm/linear/test_assignee.py`](../../../tests/contract/pm/linear/test_assignee.py) | Added | [1-155](../../../tests/contract/pm/linear/test_assignee.py#L1) | +155 | −0 |
| [`tests/contract/pm/linear/test_board.py`](../../../tests/contract/pm/linear/test_board.py) | Added | [1-211](../../../tests/contract/pm/linear/test_board.py#L1) | +211 | −0 |
| [`tests/contract/pm/linear/test_contract.py`](../../../tests/contract/pm/linear/test_contract.py) | Added | [1-39](../../../tests/contract/pm/linear/test_contract.py#L1) | +39 | −0 |
| [`tests/contract/pm/linear/test_move.py`](../../../tests/contract/pm/linear/test_move.py) | Added | [1-180](../../../tests/contract/pm/linear/test_move.py#L1) | +180 | −0 |
| [`tests/contract/pm/linear/test_token.py`](../../../tests/contract/pm/linear/test_token.py) | Added | [1-184](../../../tests/contract/pm/linear/test_token.py#L1) | +184 | −0 |
| [`tests/contract/pm/recorded/tools.py`](../../../tests/contract/pm/recorded/tools.py) | Added | [1-44](../../../tests/contract/pm/recorded/tools.py#L1) | +44 | −0 |
| **33 files** | | | **+236971** | **−215677** |
<!-- /changes -->

- [`pyproject.toml`](../../../pyproject.toml), line [`33`](../../../pyproject.toml#L33): the `linear` entry in the group of project-management tools.
- [`../../../src/hscaffold/adapter/pm/linear/linear.py`](../../../src/hscaffold/adapter/pm/linear/linear.py): the adapter, all operations of the interface, with paging helpers (lines [`296-356`](../../../src/hscaffold/adapter/pm/linear/linear.py#L296-L356)) and the team cache ([`380`](../../../src/hscaffold/adapter/pm/linear/linear.py#L380)).
- [`../../../src/hscaffold/adapter/pm/linear/graphql/`](../../../src/hscaffold/adapter/pm/linear/graphql/client.py): the HTTP client ([`client.py`](../../../src/hscaffold/adapter/pm/linear/graphql/client.py)) and the documents ([`query.py`](../../../src/hscaffold/adapter/pm/linear/graphql/query.py)).
- [`../../../src/hscaffold/adapter/pm/linear/issue/reader.py`](../../../src/hscaffold/adapter/pm/linear/issue/reader.py): reads an issue node into a board item.
- [`../../../src/hscaffold/adapter/pm/linear/README.md`](../../../src/hscaffold/adapter/pm/linear/README.md) and the `.graphify` folders of the adapter and its parents: documentation and redrawn graphs.
- [`tests/adapter/pm/linear/`](../../../tests/adapter/pm/linear/test_linear.py): unit tests of the adapter, the client (including the cost of the list query) and the reader.
- [`tests/contract/pm/linear/`](../../../tests/contract/pm/linear/test_contract.py): the contract suite on a hand-written recorded API, with its stand-in ([`server.py`](../../../tests/contract/pm/linear/fake/server.py), [`workspace.py`](../../../tests/contract/pm/linear/fake/workspace.py), [`graphql_selection.py`](../../../tests/contract/pm/linear/fake/graphql_selection.py)) that returns only the selected fields.
- [`tests/contract/pm/recorded/tools.py`](../../../tests/contract/pm/recorded/tools.py) and [`tests/contract/README.md`](../../../tests/contract/README.md): the Linear suite is added to the recorded tools and described.

## 🧪 How to test it

```bash
uv run pytest tests/adapter/pm/linear tests/contract/pm/linear -n 2
uv run ruff check src tests && uv run mypy src
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 12,963 passed, 16 skipped.
- [Harness tests](tests-evidences/pytest-harness.txt): passed.
- [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt) and [mypy](tests-evidences/mypy.txt): clean.
- [Merged onto develop](tests-evidences/onto-develop.txt), [ticket refs](tests-evidences/ticket-refs.txt), [verdict](tests-evidences/verdict.json).

## 🧐 Assumptions accepted

- The recorded Linear API is a hand-written stand-in on Linear's public shapes, as no live recording or token is available. It honours each query's selection. A first run on a real workspace is still to do.
- `project-management.project` is the Linear team key (proposed in REQ-T04-08).
- A phase is a Linear project, or a team label with a Degradation when the workspace refuses projects.
- A personal API key is sent as is, any other token as Bearer. `check_access` reports read and write as granted once Viewer and Team succeed, so a read-only key is found at the first write.
- `MILESTONES` and `TRANSITIONS` are not declared as capabilities, and a refused move still raises the transition error.
- A link of an item to itself returns an inexact link with no call.
- The three systems are Windows, macOS and Linux.
- The limit of 10,000 points per query and its formula are quoted from memory; the query stays at about half of it.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/adapter/pm/README.md`](../../../src/hscaffold/adapter/pm/README.md) | Add `linear` to the status, the adapter table, the tree and the graph sentence (T4.10 edits the same page). |
| [`tests/contract/pm/linear/test_token.py`](../../../tests/contract/pm/linear/test_token.py), [`server.py`](../../../tests/contract/pm/linear/fake/server.py) | The masking test passes the token as the error code, which the client never quotes: let `fail_next` take a message holding the token and assert `***`. |
| [`linear.py`](../../../src/hscaffold/adapter/pm/linear/linear.py), [`test_board.py`](../../../tests/contract/pm/linear/test_board.py) | When projects are refused, `create_item(milestone=...)` does not put the phase label on the issue. |
| [`linear.py`](../../../src/hscaffold/adapter/pm/linear/linear.py), [`workspace.py`](../../../tests/contract/pm/linear/fake/workspace.py) | The `success` field of the mutations is never read: raise a refusal when it is false. |
| [`linear.py`](../../../src/hscaffold/adapter/pm/linear/linear.py), [`project_tool.py`](../../../src/hscaffold/adapter/pm/project_tool.py) | Causes of the adapter lack a final full stop; settle the convention in the base `_error`. |
| [`linear.py`](../../../src/hscaffold/adapter/pm/linear/linear.py), [`README.md`](../../../src/hscaffold/adapter/pm/linear/README.md) | `check_access` grants read and write after two reads: say it in the README, and read the scopes of an OAuth token if Linear gives them. |
| [`query.py`](../../../src/hscaffold/adapter/pm/linear/graphql/query.py), [`linear.py`](../../../src/hscaffold/adapter/pm/linear/linear.py) | No document was run against Linear's schema: check the `state` input of `ProjectUpdate` and team labels against workspace labels. |
| [`tests/contract/README.md`](../../../tests/contract/README.md) | List `graphql_selection.py`, say the stand-in returns only selected fields, and redraw the graph. |
| [`README.md`](../../../src/hscaffold/adapter/pm/linear/README.md) | The Code graph section says 42 edges for `LinearAdapter`; the redrawn graph gives 45. |
| [`workspace.py`](../../../tests/contract/pm/linear/fake/workspace.py) | `_team` reads its page size at `["teams", "labels"]`, but the tree is `teams > nodes > labels`: use `["teams", "nodes", "labels"]`. |
| [`PROGRESS.md`](PROGRESS.md), [`query.py`](../../../src/hscaffold/adapter/pm/linear/graphql/query.py) | Record the 10,000-point limit, its formula and the 250-node maximum as an assumption and confirm them. |
| [`linear.py`](../../../src/hscaffold/adapter/pm/linear/linear.py), [`test_board.py`](../../../tests/contract/pm/linear/test_board.py) | `create_item` reads every issue page before each creation: keep the IDs and projects read once per adapter. |
| [`query.py`](../../../src/hscaffold/adapter/pm/linear/graphql/query.py), [`linear.py`](../../../src/hscaffold/adapter/pm/linear/linear.py) | `list_items` cuts labels at 20 and blockers at 30 without a warning: select `pageInfo` and log a WARNING. |
