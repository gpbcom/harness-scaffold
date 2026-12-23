# 🎫 T4.09: GitHub Projects adapter

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Puts the roadmap on a GitHub project: one issue per phase, epic and ticket, titled with its roadmap ID, labelled and given a milestone, then moved between the columns of the project's Status field.
- Creating the board twice creates nothing twice, and a move leaves the assignee of a claimed item as it is.
- Links a parent natively as a sub-issue (a task-list line when GitHub refuses) and a prerequisite as a "Blocked by" mention.
- Reads the token from the credential store, documents the scopes each feature needs, and offers an access check and a column check that `hscaffold doctor` will call in P6.

## 🏗️ How it works

1. **The adapter is built, and sends nothing:** the constructor only stores the configuration and the credential store; a missing site is refused when an operation runs, in [`project.py:182`](../../../src/hscaffold/adapter/pm/github/project/project.py#L182).
2. **The client is made at first use:** `_api` picks api.github.com for github.com, else the enterprise `/api/graphql` and `/api/v3`, in [`project.py:206`](../../../src/hscaffold/adapter/pm/github/project/project.py#L206).
3. **A GraphQL document is read from the library:** the `.graphql` files of [`query/`](../../../src/hscaffold/adapter/pm/github/project/query) are loaded by name in [`query/library.py:68`](../../../src/hscaffold/adapter/pm/github/project/query/library.py#L68) and sent through [`project.py:227`](../../../src/hscaffold/adapter/pm/github/project/project.py#L227).
4. **The request is sent with the token:** the token comes from the credential store and is never put in an error, in [`api/client.py:229`](../../../src/hscaffold/adapter/pm/github/project/api/client.py#L229); `_send` and `_attempt` do the HTTP call and the retries in [`api/client.py:308`](../../../src/hscaffold/adapter/pm/github/project/api/client.py#L308) and [`api/client.py:257`](../../../src/hscaffold/adapter/pm/github/project/api/client.py#L257); `_rate_wait` decides the wait after a rate limit in [`api/client.py:147`](../../../src/hscaffold/adapter/pm/github/project/api/client.py#L147).
5. **The answer becomes a typed failure or a value:** [`api/client.py:172`](../../../src/hscaffold/adapter/pm/github/project/api/client.py#L172) and [`api/client.py:200`](../../../src/hscaffold/adapter/pm/github/project/api/client.py#L200) turn an HTTP or GraphQL error into a project-tool error; `graphql` and `rest` are the two public calls, in [`api/client.py:372`](../../../src/hscaffold/adapter/pm/github/project/api/client.py#L372) and [`api/client.py:392`](../../../src/hscaffold/adapter/pm/github/project/api/client.py#L392).
6. **The project is found, or created:** `_find_project` filters the Projects answer on the exact title and reads it page by page through `_paged`; Repository and CreateProject are sent only when none matches, in [`project.py:412`](../../../src/hscaffold/adapter/pm/github/project/project.py#L412) and [`project.py:574`](../../../src/hscaffold/adapter/pm/github/project/project.py#L574).
7. **An item is created once:** `create_item` looks for an existing item or issue with the roadmap ID before creating one, then adds it to the project, in [`project.py:763`](../../../src/hscaffold/adapter/pm/github/project/project.py#L763); labels and milestones are resolved by `_label_ids` and `_milestones`, in [`project.py:455`](../../../src/hscaffold/adapter/pm/github/project/project.py#L455) and [`project.py:483`](../../../src/hscaffold/adapter/pm/github/project/project.py#L483).
8. **A link is made:** `link` branches with `match` on the kind, in [`project.py:875`](../../../src/hscaffold/adapter/pm/github/project/project.py#L875), to the sub-issue call, with the task-list fallback, in [`project.py:656`](../../../src/hscaffold/adapter/pm/github/project/project.py#L656), or to the "Blocked by" line in [`project.py:683`](../../../src/hscaffold/adapter/pm/github/project/project.py#L683).
9. **A move sets the Status option:** `move_item` maps the state to a column, adds the issue to the project if needed, and names a missing column instead of crashing, in [`project.py:892`](../../../src/hscaffold/adapter/pm/github/project/project.py#L892). Assignees are changed only by `assign` and `unassign`, in [`project.py:1003`](../../../src/hscaffold/adapter/pm/github/project/project.py#L1003).
10. **The doctor operations:** `check_access` reads the token's scopes in [`project.py:708`](../../../src/hscaffold/adapter/pm/github/project/project.py#L708), and `check_columns` lists the states whose column the Status field lacks, in [`project.py:749`](../../../src/hscaffold/adapter/pm/github/project/project.py#L749).

The contract suite runs the same flow against a recording stand-in of the two APIs, in [`recording/api.py`](../../../tests/contract/pm/github/project/recording/api.py) and [`recording/board.py`](../../../tests/contract/pm/github/project/recording/board.py).

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`docs/technical/adapters/github-projects.md`](../../../docs/technical/adapters/github-projects.md) | Added | [1-53](../../../docs/technical/adapters/github-projects.md#L1) | +53 | −0 |
| [`docs/technical/index.md`](../../../docs/technical/index.md) | Modified | [8](../../../docs/technical/index.md#L8) | +1 | −0 |
| [`mkdocs.yml`](../../../mkdocs.yml) | Modified | [55](../../../mkdocs.yml#L55) | +1 | −0 |
| [`pyproject.toml`](../../../pyproject.toml) | Modified | [35](../../../pyproject.toml#L35) | +1 | −0 |
| [`src/hscaffold/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +403 | −434 |
| [`src/hscaffold/.graphify/graph.svg`](../../../src/hscaffold/.graphify/graph.svg) | Modified | 🔄 generated | +190584 | −185611 |
| [`src/hscaffold/adapter/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/adapter/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +34 | −33 |
| [`src/hscaffold/adapter/.graphify/graph.svg`](../../../src/hscaffold/adapter/.graphify/graph.svg) | Modified | 🔄 generated | +34073 | −28950 |
| [`src/hscaffold/adapter/pm/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/adapter/pm/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +33 | −31 |
| [`src/hscaffold/adapter/pm/.graphify/graph.svg`](../../../src/hscaffold/adapter/pm/.graphify/graph.svg) | Modified | 🔄 generated | +13238 | −8099 |
| [`src/hscaffold/adapter/pm/README.md`](../../../src/hscaffold/adapter/pm/README.md) | Modified | [20-21](../../../src/hscaffold/adapter/pm/README.md#L20), [54](../../../src/hscaffold/adapter/pm/README.md#L54), [127](../../../src/hscaffold/adapter/pm/README.md#L127) | +4 | −3 |
| [`src/hscaffold/adapter/pm/github/project/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/adapter/pm/github/project/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +40 | −7 |
| [`src/hscaffold/adapter/pm/github/project/.graphify/graph.svg`](../../../src/hscaffold/adapter/pm/github/project/.graphify/graph.svg) | Modified | 🔄 generated | +5555 | −16 |
| [`src/hscaffold/adapter/pm/github/project/README.md`](../../../src/hscaffold/adapter/pm/github/project/README.md) | Modified | [1-3](../../../src/hscaffold/adapter/pm/github/project/README.md#L1), [5-10](../../../src/hscaffold/adapter/pm/github/project/README.md#L5), [12-214](../../../src/hscaffold/adapter/pm/github/project/README.md#L12) | +212 | −3 |
| [`src/hscaffold/adapter/pm/github/project/api/__init__.py`](../../../src/hscaffold/adapter/pm/github/project/api/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/adapter/pm/github/project/api/client.py`](../../../src/hscaffold/adapter/pm/github/project/api/client.py) | Added | [1-406](../../../src/hscaffold/adapter/pm/github/project/api/client.py#L1) | +406 | −0 |
| [`src/hscaffold/adapter/pm/github/project/project.py`](../../../src/hscaffold/adapter/pm/github/project/project.py) | Added | [1-1150](../../../src/hscaffold/adapter/pm/github/project/project.py#L1) | +1150 | −0 |
| [`src/hscaffold/adapter/pm/github/project/query/__init__.py`](../../../src/hscaffold/adapter/pm/github/project/query/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/adapter/pm/github/project/query/add-assignees.graphql`](../../../src/hscaffold/adapter/pm/github/project/query/add-assignees.graphql) | Added | [1-36](../../../src/hscaffold/adapter/pm/github/project/query/add-assignees.graphql#L1) | +36 | −0 |
| [`src/hscaffold/adapter/pm/github/project/query/add-project-item.graphql`](../../../src/hscaffold/adapter/pm/github/project/query/add-project-item.graphql) | Added | [1-7](../../../src/hscaffold/adapter/pm/github/project/query/add-project-item.graphql#L1) | +7 | −0 |
| [`src/hscaffold/adapter/pm/github/project/query/add-sub-issue.graphql`](../../../src/hscaffold/adapter/pm/github/project/query/add-sub-issue.graphql) | Added | [1-10](../../../src/hscaffold/adapter/pm/github/project/query/add-sub-issue.graphql#L1) | +10 | −0 |
| [`src/hscaffold/adapter/pm/github/project/query/close-issue.graphql`](../../../src/hscaffold/adapter/pm/github/project/query/close-issue.graphql) | Added | [1-34](../../../src/hscaffold/adapter/pm/github/project/query/close-issue.graphql#L1) | +34 | −0 |
| [`src/hscaffold/adapter/pm/github/project/query/create-issue.graphql`](../../../src/hscaffold/adapter/pm/github/project/query/create-issue.graphql) | Added | [1-34](../../../src/hscaffold/adapter/pm/github/project/query/create-issue.graphql#L1) | +34 | −0 |
| [`src/hscaffold/adapter/pm/github/project/query/create-label.graphql`](../../../src/hscaffold/adapter/pm/github/project/query/create-label.graphql) | Added | [1-8](../../../src/hscaffold/adapter/pm/github/project/query/create-label.graphql#L1) | +8 | −0 |
| [`src/hscaffold/adapter/pm/github/project/query/create-project.graphql`](../../../src/hscaffold/adapter/pm/github/project/query/create-project.graphql) | Added | [1-18](../../../src/hscaffold/adapter/pm/github/project/query/create-project.graphql#L1) | +18 | −0 |
| [`src/hscaffold/adapter/pm/github/project/query/issue.graphql`](../../../src/hscaffold/adapter/pm/github/project/query/issue.graphql) | Added | [1-47](../../../src/hscaffold/adapter/pm/github/project/query/issue.graphql#L1) | +47 | −0 |
| [`src/hscaffold/adapter/pm/github/project/query/library.py`](../../../src/hscaffold/adapter/pm/github/project/query/library.py) | Added | [1-100](../../../src/hscaffold/adapter/pm/github/project/query/library.py#L1) | +100 | −0 |
| [`src/hscaffold/adapter/pm/github/project/query/project-items.graphql`](../../../src/hscaffold/adapter/pm/github/project/query/project-items.graphql) | Added | [1-52](../../../src/hscaffold/adapter/pm/github/project/query/project-items.graphql#L1) | +52 | −0 |
| [`src/hscaffold/adapter/pm/github/project/query/projects.graphql`](../../../src/hscaffold/adapter/pm/github/project/query/projects.graphql) | Added | [1-26](../../../src/hscaffold/adapter/pm/github/project/query/projects.graphql#L1) | +26 | −0 |
| [`src/hscaffold/adapter/pm/github/project/query/remove-assignees.graphql`](../../../src/hscaffold/adapter/pm/github/project/query/remove-assignees.graphql) | Added | [1-36](../../../src/hscaffold/adapter/pm/github/project/query/remove-assignees.graphql#L1) | +36 | −0 |
| [`src/hscaffold/adapter/pm/github/project/query/remove-labels.graphql`](../../../src/hscaffold/adapter/pm/github/project/query/remove-labels.graphql) | Added | [1-5](../../../src/hscaffold/adapter/pm/github/project/query/remove-labels.graphql#L1) | +5 | −0 |
| [`src/hscaffold/adapter/pm/github/project/query/repository-issues.graphql`](../../../src/hscaffold/adapter/pm/github/project/query/repository-issues.graphql) | Added | [1-40](../../../src/hscaffold/adapter/pm/github/project/query/repository-issues.graphql#L1) | +40 | −0 |
| [`src/hscaffold/adapter/pm/github/project/query/repository.graphql`](../../../src/hscaffold/adapter/pm/github/project/query/repository.graphql) | Added | [1-18](../../../src/hscaffold/adapter/pm/github/project/query/repository.graphql#L1) | +18 | −0 |
| [`src/hscaffold/adapter/pm/github/project/query/set-status.graphql`](../../../src/hscaffold/adapter/pm/github/project/query/set-status.graphql) | Added | [1-9](../../../src/hscaffold/adapter/pm/github/project/query/set-status.graphql#L1) | +9 | −0 |
| [`src/hscaffold/adapter/pm/github/project/query/update-issue.graphql`](../../../src/hscaffold/adapter/pm/github/project/query/update-issue.graphql) | Added | [1-34](../../../src/hscaffold/adapter/pm/github/project/query/update-issue.graphql#L1) | +34 | −0 |
| [`src/hscaffold/adapter/pm/github/project/query/user.graphql`](../../../src/hscaffold/adapter/pm/github/project/query/user.graphql) | Added | [1-7](../../../src/hscaffold/adapter/pm/github/project/query/user.graphql#L1) | +7 | −0 |
| [`src/hscaffold/adapter/pm/github/project/query/viewer.graphql`](../../../src/hscaffold/adapter/pm/github/project/query/viewer.graphql) | Added | [1-7](../../../src/hscaffold/adapter/pm/github/project/query/viewer.graphql#L1) | +7 | −0 |
| [`tests/contract/README.md`](../../../tests/contract/README.md) | Modified | [234-239](../../../tests/contract/README.md#L234), [352-368](../../../tests/contract/README.md#L352), [544-562](../../../tests/contract/README.md#L544), [622-625](../../../tests/contract/README.md#L622), [645](../../../tests/contract/README.md#L645) | +47 | −0 |
| [`tests/contract/pm/github/project/api/test_client.py`](../../../tests/contract/pm/github/project/api/test_client.py) | Added | [1-252](../../../tests/contract/pm/github/project/api/test_client.py#L1) | +252 | −0 |
| [`tests/contract/pm/github/project/conftest.py`](../../../tests/contract/pm/github/project/conftest.py) | Added | [1-53](../../../tests/contract/pm/github/project/conftest.py#L1) | +53 | −0 |
| [`tests/contract/pm/github/project/query/test_library.py`](../../../tests/contract/pm/github/project/query/test_library.py) | Added | [1-74](../../../tests/contract/pm/github/project/query/test_library.py#L1) | +74 | −0 |
| [`tests/contract/pm/github/project/recording/answers.json`](../../../tests/contract/pm/github/project/recording/answers.json) | Added | [1-38](../../../tests/contract/pm/github/project/recording/answers.json#L1) | +38 | −0 |
| [`tests/contract/pm/github/project/recording/api.py`](../../../tests/contract/pm/github/project/recording/api.py) | Added | [1-160](../../../tests/contract/pm/github/project/recording/api.py#L1) | +160 | −0 |
| [`tests/contract/pm/github/project/recording/board.py`](../../../tests/contract/pm/github/project/recording/board.py) | Added | [1-464](../../../tests/contract/pm/github/project/recording/board.py#L1) | +464 | −0 |
| [`tests/contract/pm/github/project/recording/handler.py`](../../../tests/contract/pm/github/project/recording/handler.py) | Added | [1-31](../../../tests/contract/pm/github/project/recording/handler.py#L1) | +31 | −0 |
| [`tests/contract/pm/github/project/scope/test_page.py`](../../../tests/contract/pm/github/project/scope/test_page.py) | Added | [1-51](../../../tests/contract/pm/github/project/scope/test_page.py#L1) | +51 | −0 |
| [`tests/contract/pm/github/project/test_board.py`](../../../tests/contract/pm/github/project/test_board.py) | Added | [1-231](../../../tests/contract/pm/github/project/test_board.py#L1) | +231 | −0 |
| [`tests/contract/pm/github/project/test_contract.py`](../../../tests/contract/pm/github/project/test_contract.py) | Added | [1-38](../../../tests/contract/pm/github/project/test_contract.py#L1) | +38 | −0 |
| [`tests/contract/pm/github/project/test_link.py`](../../../tests/contract/pm/github/project/test_link.py) | Added | [1-148](../../../tests/contract/pm/github/project/test_link.py#L1) | +148 | −0 |
| [`tests/contract/pm/github/project/test_move.py`](../../../tests/contract/pm/github/project/test_move.py) | Added | [1-222](../../../tests/contract/pm/github/project/test_move.py#L1) | +222 | −0 |
| [`tests/contract/pm/github/project/test_token.py`](../../../tests/contract/pm/github/project/test_token.py) | Added | [1-182](../../../tests/contract/pm/github/project/test_token.py#L1) | +182 | −0 |
| **51 files** | | | **+248307** | **−223187** |
<!-- /changes -->

- [`project.py`](../../../src/hscaffold/adapter/pm/github/project/project.py): the adapter class, lines [`32-1150`](../../../src/hscaffold/adapter/pm/github/project/project.py#L32-L1150), with its scopes and constants at [`64-84`](../../../src/hscaffold/adapter/pm/github/project/project.py#L64-L84).
- [`api/client.py`](../../../src/hscaffold/adapter/pm/github/project/api/client.py): the HTTP client, token, retries and failure mapping.
- [`query/library.py`](../../../src/hscaffold/adapter/pm/github/project/query/library.py) and the 18 `.graphql` documents beside it: the queries and mutations, kept as data.
- [`README.md`](../../../src/hscaffold/adapter/pm/github/project/README.md), [`../../README.md`](../../../src/hscaffold/adapter/pm/README.md) and [`tests/contract/README.md`](../../../tests/contract/README.md): the README of the adapter, the status of the container and the new suite; the `.graphify` graphs were redrawn.
- [`docs/technical/adapters/github-projects.md`](../../../docs/technical/adapters/github-projects.md), [`docs/technical/index.md`](../../../docs/technical/index.md) and [`mkdocs.yml`](../../../mkdocs.yml): the page of scopes per feature (REQ-T08-05) and its navigation entry.
- [`pyproject.toml`](../../../pyproject.toml): the project configuration, adjusted for the new package.
- [`tests/contract/pm/github/project/`](../../../tests/contract/pm/github/project): the contract test, one test file per area (board, move, link, token, client, library, scope page), its [`conftest.py`](../../../tests/contract/pm/github/project/conftest.py) and the recording stand-in.

## 🧪 How to test it

```bash
uv run pytest tests/contract/pm/github/project -n 2
uv run mypy src tests/contract
python3 .claude/scripts/tickets/ticket_tree.py docs --ticket T4.09
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 12,954 passed, 16 skipped on the changes merged onto `origin/develop`.
- [pytest of the harness](tests-evidences/pytest-harness.txt): 3,386 passed.
- [mypy](tests-evidences/mypy.txt), [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt): clean.
- [Merge onto develop](tests-evidences/onto-develop.txt), [structure with open tickets](tests-evidences/structure-with-open-tickets.txt), [ticket references](tests-evidences/ticket-refs.txt), [verdict](tests-evidences/verdict.json), [plan view](tests-evidences/plan-view.txt) and [planner facts](tests-evidences/planner-facts.md).

## 🧐 Assumptions accepted

- Wiring `check_access()` and `check_columns()` into the output of `hscaffold doctor` is left to P6 (T6.02, T6.08), as the approved plan says: this ticket delivers and tests the two operations doctor will call.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`api/client.py`](../../../src/hscaffold/adapter/pm/github/project/api/client.py), [`api/test_client.py`](../../../tests/contract/pm/github/project/api/test_client.py) | Owner K07. With no Retry-After header, `_rate_wait` returns 0.0, so the four requests go out back to back. Read X-RateLimit-Reset, and wait at least one second when GitHub says nothing, as the Git host adapter does. The 0 second wait is pinned by the approved plan. |
| [`api/client.py`](../../../src/hscaffold/adapter/pm/github/project/api/client.py) | Owner K07. `TIMEOUT_S` is 30 s where the Proposed figure for a move is 10 s. The Git host adapters also use 30 s: settle one value for every adapter. |
| [`api/client.py`](../../../src/hscaffold/adapter/pm/github/project/api/client.py), [`api/test_client.py`](../../../tests/contract/pm/github/project/api/test_client.py) | Owner K07. `_attempt` catches HTTPError and OSError only; `http.client.HTTPException` escapes as a raw exception. Catch it as the two Git host clients do. |
| [`project.py`](../../../src/hscaffold/adapter/pm/github/project/project.py), [`test_link.py`](../../../tests/contract/pm/github/project/test_link.py), [`test_board.py`](../../../tests/contract/pm/github/project/test_board.py) | Owner K08. `update_item` replaces the whole body, so the "Blocked by" lines, task-list lines and fingerprint marker are lost until `link()` runs again. Carry them over, or state that the caller must link again (T6.01). |
| [`project.py`](../../../src/hscaffold/adapter/pm/github/project/project.py) | Owner K08. Each `create_item` reads every page of items, issues, labels and milestones, so creating a board costs the square of its size. Keep an index of roadmap IDs for the length of a run, best with T6.01. |
| [`project.py`](../../../src/hscaffold/adapter/pm/github/project/project.py), [`test_board.py`](../../../tests/contract/pm/github/project/test_board.py) | Owner K08. `create_item` adopts any issue whose first word is the roadmap ID. Prefer one that holds the kind marker, and report when one without it is adopted. |
| [`project_tool.py`](../../../src/hscaffold/adapter/pm/project_tool.py), [`project.py`](../../../src/hscaffold/adapter/pm/github/project/project.py) | The T4.08 interface has no reserved operation, so `remove_label` removes the approval label for anyone. Add the guard to `ProjectToolAdapter` before an agent can reach it (T6.07). |
| [`doctor.py`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py) | `hscaffold doctor` does not call `check_access` or `check_columns` yet. Name in the roadmap the ticket that wires it in. |
| [`docs/technical/README.md`](../../../docs/technical/README.md) | Owner K09. The status callout, tree and page list still name only the GitHub and GitLab adapters. Add `adapters/github-projects.md`. |
| [`project.py:455-469`](../../../src/hscaffold/adapter/pm/github/project/project.py#L455-L469), [`test_board.py`](../../../tests/contract/pm/github/project/test_board.py) | Owner K08. `_label_ids` reads the first page of Repository twice, so every `create_item` and `file_issue` sends one request more. Take the ids from the first page `_paged` reads, or use the cached repository id. |
| [`project.py`](../../../src/hscaffold/adapter/pm/github/project/project.py), [`README.md`](../../../src/hscaffold/adapter/pm/github/project/README.md) | Owners K08 and K10. The class Notes and the `move_item` summary still say "at most three requests". Give the cases (four when the issue is not on the project, more when it is missing, one more per further 20 matching projects) in the docstrings, README step 7 and the first Limits bullet. |
| [`project.py`](../../../src/hscaffold/adapter/pm/github/project/project.py), [`test_board.py`](../../../tests/contract/pm/github/project/test_board.py) | Owner K08. `remove_label` compares names with their case, while `_label_ids` and `update_item` ignore it. `_label_ids` also returns an id twice when two names differ only in case. Compare in lower case in both. |
| [`adapter/pm/README.md`](../../../src/hscaffold/adapter/pm/README.md) | Owner K10. T4.10 (commit c9441fd8) rewrites the same status callout and adapters row. Whichever merges second must keep both: GitHub Projects and Jira built, only GitLab to come. |
| [`README.md:68`](../../../src/hscaffold/adapter/pm/github/project/README.md#L68) | Owner K10. The corrected sentence makes a line of 131 characters in a paragraph that wraps at 120. Rewrap it. |
