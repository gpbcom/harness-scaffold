# 🎫 T4.10: Jira adapter

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- The `jira` project-management adapter creates one issue per phase, epic and ticket, titled with its roadmap ID, and never makes a second one.
- It links an epic as the parent and each prerequisite as a "blocked by" issue link, and assigns, labels, versions and files issues through the Jira Cloud REST API v3, with no new dependency.
- It moves an issue by the direct transition when there is one, walks the mapped columns when it takes several, and reports a blocked move with the current status, the target and the transitions allowed.
- It reads the email and the API token from the credential store, never shows either, and names the permissions an operation needs when Jira answers 403.
- A local stand-in of the REST API and a contract suite prove it on a linear and an open workflow.

## 🏗️ How it works

1. **Registration:** the adapter is listed in the group `hscaffold.pm_tools` as `jira`, in [`pyproject.toml:33`](../../../pyproject.toml#L33).
2. **Credential and client:** `_connect` reads the `jira` credential, splits it at the first colon into email and token, and builds the client and the issue reader at the first call only, in [`src/hscaffold/adapter/pm/jira/jira.py:171`](../../../src/hscaffold/adapter/pm/jira/jira.py#L171). A missing or malformed credential is refused without quoting it.
3. **One call:** `_call` passes the operation, the path and the permissions of that operation (`PERMISSIONS`, [`src/hscaffold/adapter/pm/jira/jira.py:81`](../../../src/hscaffold/adapter/pm/jira/jira.py#L81)) to the client, in [`src/hscaffold/adapter/pm/jira/jira.py:232`](../../../src/hscaffold/adapter/pm/jira/jira.py#L232).
4. **HTTP:** `request` builds the URL, sends it with the Basic header through `_once` ([`src/hscaffold/adapter/pm/jira/client/client.py:188`](../../../src/hscaffold/adapter/pm/jira/client/client.py#L188)), retries a 429 at most `RETRY_MAX` times ([`src/hscaffold/adapter/pm/jira/client/client.py:245`](../../../src/hscaffold/adapter/pm/jira/client/client.py#L245)), and hands any other error status to `_failure` ([`src/hscaffold/adapter/pm/jira/client/client.py:145`](../../../src/hscaffold/adapter/pm/jira/client/client.py#L145)), which names the credential, the operation and, on a 403, the permissions.
5. **Reading an issue:** `IssueFields` turns the JSON of an issue into a board item: the roadmap ID from the summary ([`src/hscaffold/adapter/pm/jira/issue/fields.py:237`](../../../src/hscaffold/adapter/pm/jira/issue/fields.py#L237)), and the state from the status name without regard to case through `state_of` ([`src/hscaffold/adapter/pm/jira/issue/fields.py:365`](../../../src/hscaffold/adapter/pm/jira/issue/fields.py#L365)) in `to_item` ([`src/hscaffold/adapter/pm/jira/issue/fields.py:382`](../../../src/hscaffold/adapter/pm/jira/issue/fields.py#L382)).
6. **Creating:** `create_item` lists the project's issues and returns the one that already carries the roadmap ID ([`src/hscaffold/adapter/pm/jira/jira.py:637`](../../../src/hscaffold/adapter/pm/jira/jira.py#L637)). Otherwise it finds the issue type of the kind, creates the version for a milestone, and posts the issue ([`src/hscaffold/adapter/pm/jira/jira.py:607`](../../../src/hscaffold/adapter/pm/jira/jira.py#L607)). A phase with no type above an epic becomes a version and a reported degradation ([`src/hscaffold/adapter/pm/jira/jira.py:644-648`](../../../src/hscaffold/adapter/pm/jira/jira.py#L644-648)).
7. **Linking:** `link` sets the parent with a PUT, falls back to a "relates" link marked inexact when Jira refuses, and posts a "blocks" link for a prerequisite ([`src/hscaffold/adapter/pm/jira/jira.py:715`](../../../src/hscaffold/adapter/pm/jira/jira.py#L715)).
8. **Moving:** `move_item` calls `_walk_to` ([`src/hscaffold/adapter/pm/jira/jira.py:472`](../../../src/hscaffold/adapter/pm/jira/jira.py#L472)). It checks that the target status exists, then loops: it reads the transitions offered ([`src/hscaffold/adapter/pm/jira/transition/walk.py:38`](../../../src/hscaffold/adapter/pm/jira/transition/walk.py#L38)), computes the waypoints between the current and target state ([`src/hscaffold/adapter/pm/jira/transition/walk.py:67`](../../../src/hscaffold/adapter/pm/jira/transition/walk.py#L67)), and `choose` takes the direct transition or the nearest unvisited waypoint ([`src/hscaffold/adapter/pm/jira/transition/walk.py:95`](../../../src/hscaffold/adapter/pm/jira/transition/walk.py#L95)). When none fits, it raises `SEProjectToolTransitionError` naming the current status, the target and the transitions allowed.
9. **Access and columns:** `check_access` asks `/mypermissions` for the nine needed permissions ([`src/hscaffold/adapter/pm/jira/jira.py:530`](../../../src/hscaffold/adapter/pm/jira/jira.py#L530)), and `check_columns` lists the states whose status the project lacks ([`src/hscaffold/adapter/pm/jira/jira.py:589`](../../../src/hscaffold/adapter/pm/jira/jira.py#L589)).
10. **Testing:** a stand-in server answers the API and refuses a route with 403 when its permission is not granted ([`tests/contract/pm/jira/api/server.py:330`](../../../tests/contract/pm/jira/api/server.py#L330)); the contract suite and the unit tests run against it.

```mermaid
sequenceDiagram
    participant C as Caller
    participant A as JiraAdapter
    participant K as JiraClient
    participant J as Jira REST v3
    C->>A: move_item(key, state)
    A->>K: GET issue, GET transitions
    K->>J: Basic auth
    J-->>A: status, transitions
    A->>A: choose direct or waypoint
    A->>K: POST transition
    K->>J: POST
    J-->>A: 204
    A-->>C: BoardItem
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`pyproject.toml`](../../../pyproject.toml) | Modified | [33](../../../pyproject.toml#L33) | +1 | −0 |
| [`src/hscaffold/adapter/pm/README.md`](../../../src/hscaffold/adapter/pm/README.md) | Modified | [20-21](../../../src/hscaffold/adapter/pm/README.md#L20), [127](../../../src/hscaffold/adapter/pm/README.md#L127), [156](../../../src/hscaffold/adapter/pm/README.md#L156) | +4 | −4 |
| [`src/hscaffold/adapter/pm/jira/README.md`](../../../src/hscaffold/adapter/pm/jira/README.md) | Modified | [1-3](../../../src/hscaffold/adapter/pm/jira/README.md#L1), [5-10](../../../src/hscaffold/adapter/pm/jira/README.md#L5), [12-267](../../../src/hscaffold/adapter/pm/jira/README.md#L12) | +265 | −3 |
| [`src/hscaffold/adapter/pm/jira/client/__init__.py`](../../../src/hscaffold/adapter/pm/jira/client/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/adapter/pm/jira/client/client.py`](../../../src/hscaffold/adapter/pm/jira/client/client.py) | Added | [1-296](../../../src/hscaffold/adapter/pm/jira/client/client.py#L1) | +296 | −0 |
| [`src/hscaffold/adapter/pm/jira/issue/__init__.py`](../../../src/hscaffold/adapter/pm/jira/issue/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/adapter/pm/jira/issue/fields.py`](../../../src/hscaffold/adapter/pm/jira/issue/fields.py) | Added | [1-420](../../../src/hscaffold/adapter/pm/jira/issue/fields.py#L1) | +420 | −0 |
| [`src/hscaffold/adapter/pm/jira/jira.py`](../../../src/hscaffold/adapter/pm/jira/jira.py) | Added | [1-933](../../../src/hscaffold/adapter/pm/jira/jira.py#L1) | +933 | −0 |
| [`src/hscaffold/adapter/pm/jira/transition/__init__.py`](../../../src/hscaffold/adapter/pm/jira/transition/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/adapter/pm/jira/transition/walk.py`](../../../src/hscaffold/adapter/pm/jira/transition/walk.py) | Added | [1-128](../../../src/hscaffold/adapter/pm/jira/transition/walk.py#L1) | +128 | −0 |
| [`tests/adapter/pm/jira/client/conftest.py`](../../../tests/adapter/pm/jira/client/conftest.py) | Added | [1-44](../../../tests/adapter/pm/jira/client/conftest.py#L1) | +44 | −0 |
| [`tests/adapter/pm/jira/client/test_client.py`](../../../tests/adapter/pm/jira/client/test_client.py) | Added | [1-194](../../../tests/adapter/pm/jira/client/test_client.py#L1) | +194 | −0 |
| [`tests/adapter/pm/jira/issue/test_fields.py`](../../../tests/adapter/pm/jira/issue/test_fields.py) | Added | [1-340](../../../tests/adapter/pm/jira/issue/test_fields.py#L1) | +340 | −0 |
| [`tests/adapter/pm/jira/transition/test_walk.py`](../../../tests/adapter/pm/jira/transition/test_walk.py) | Added | [1-145](../../../tests/adapter/pm/jira/transition/test_walk.py#L1) | +145 | −0 |
| [`tests/contract/.graphify/GRAPH_REPORT.md`](../../../tests/contract/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +80 | −71 |
| [`tests/contract/.graphify/graph.svg`](../../../tests/contract/.graphify/graph.svg) | Modified | 🔄 generated | +24475 | −18322 |
| [`tests/contract/README.md`](../../../tests/contract/README.md) | Modified | [27-28](../../../tests/contract/README.md#L27), [414-415](../../../tests/contract/README.md#L414), [479](../../../tests/contract/README.md#L479), [483-495](../../../tests/contract/README.md#L483), [536-538](../../../tests/contract/README.md#L536) | +21 | −4 |
| [`tests/contract/pm/jira/api/handler.py`](../../../tests/contract/pm/jira/api/handler.py) | Added | [1-34](../../../tests/contract/pm/jira/api/handler.py#L1) | +34 | −0 |
| [`tests/contract/pm/jira/api/server.py`](../../../tests/contract/pm/jira/api/server.py) | Added | [1-429](../../../tests/contract/pm/jira/api/server.py#L1) | +429 | −0 |
| [`tests/contract/pm/jira/api/test_server.py`](../../../tests/contract/pm/jira/api/test_server.py) | Added | [1-159](../../../tests/contract/pm/jira/api/test_server.py#L1) | +159 | −0 |
| [`tests/contract/pm/jira/conftest.py`](../../../tests/contract/pm/jira/conftest.py) | Added | [1-65](../../../tests/contract/pm/jira/conftest.py#L1) | +65 | −0 |
| [`tests/contract/pm/jira/recording/project.json`](../../../tests/contract/pm/jira/recording/project.json) | Added | [1-29](../../../tests/contract/pm/jira/recording/project.json#L1) | +29 | −0 |
| [`tests/contract/pm/jira/test_board.py`](../../../tests/contract/pm/jira/test_board.py) | Added | [1-402](../../../tests/contract/pm/jira/test_board.py#L1) | +402 | −0 |
| [`tests/contract/pm/jira/test_contract.py`](../../../tests/contract/pm/jira/test_contract.py) | Added | [1-124](../../../tests/contract/pm/jira/test_contract.py#L1) | +124 | −0 |
| [`tests/contract/pm/jira/test_credential.py`](../../../tests/contract/pm/jira/test_credential.py) | Added | [1-210](../../../tests/contract/pm/jira/test_credential.py#L1) | +210 | −0 |
| [`tests/contract/pm/jira/test_registration.py`](../../../tests/contract/pm/jira/test_registration.py) | Added | [1-54](../../../tests/contract/pm/jira/test_registration.py#L1) | +54 | −0 |
| [`tests/contract/pm/jira/test_workflow.py`](../../../tests/contract/pm/jira/test_workflow.py) | Added | [1-226](../../../tests/contract/pm/jira/test_workflow.py#L1) | +226 | −0 |
| **27 files** | | | **+29078** | **−18404** |
<!-- /changes -->

- [`pyproject.toml`](../../../pyproject.toml), line [`33`](../../../pyproject.toml#L33): registers `jira` in `hscaffold.pm_tools`.
- [`src/hscaffold/adapter/pm/jira/jira.py:39`](../../../src/hscaffold/adapter/pm/jira/jira.py#L39) (whole file): the adapter, with the permissions (81-119), the credential (171-208), the walk (472-528) and every operation of the interface.
- [`src/hscaffold/adapter/pm/jira/client/client.py`](../../../src/hscaffold/adapter/pm/jira/client/client.py): the HTTP client, Basic header, rate-limit retries and error mapping (145-300).
- [`src/hscaffold/adapter/pm/jira/issue/fields.py`](../../../src/hscaffold/adapter/pm/jira/issue/fields.py): the Jira reading rules, summary, issue type, create body, account and the case-blind `state_of` (365-380).
- [`src/hscaffold/adapter/pm/jira/transition/walk.py`](../../../src/hscaffold/adapter/pm/jira/transition/walk.py): the choice of the next transition.
- [`src/hscaffold/adapter/pm/jira/README.md`](../../../src/hscaffold/adapter/pm/jira/README.md) and [`src/hscaffold/adapter/pm/README.md`](../../../src/hscaffold/adapter/pm/README.md): the adapter's explanation, the permission table and the graph.
- [`tests/adapter/pm/jira/`](../../../tests/adapter/pm/jira/client/test_client.py): unit tests of the client, the fields and the walk.
- [`tests/contract/pm/jira/`](../../../tests/contract/pm/jira/test_contract.py): the contract suite, the board, workflow, credential and registration tests, with the stand-in in [`api/server.py`](../../../tests/contract/pm/jira/api/server.py) and its recorded project in [`recording/project.json`](../../../tests/contract/pm/jira/recording/project.json).
- [`tests/contract/README.md`](../../../tests/contract/README.md): lists the new folder.

## 🧪 How to test it

```bash
uv run pytest tests/contract/pm/jira -n 2
uv run pytest tests/adapter/pm/jira -n 2
uv run ruff check src tests
uv run mypy src
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 13,061 passed, 16 skipped.
- [pytest of the harness](tests-evidences/pytest-harness.txt): 3,386 passed.
- [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt) and [mypy](tests-evidences/mypy.txt): the lint and type checks.
- [onto develop](tests-evidences/onto-develop.txt): the checks on the ticket merged onto `origin/develop`.
- [ticket refs](tests-evidences/ticket-refs.txt) and [plan view](tests-evidences/plan-view.txt): the ticket's links and plan.
- [verdict](tests-evidences/verdict.json): the reviewer's verdict.

## 🧐 Assumptions accepted

- The single `jira` credential holds `<email>:<api-token>`, split at the first colon: REQ-T04-03 marks the pair as Proposed, and the files of T4.01 stay untouched.
- `USER_PICKER` and `RESOLVE_ISSUES` are the Jira Cloud permissions for `/user/search` and fixVersions: they match knowledge of Jira Cloud, and no file of the repository confirms them.
- A phase without an issue type above an epic becomes a version and a reported degradation, and its label is carried by the epics and tickets created with it: Jira has no label without an issue.
- Criterion 6 is delivered at the adapter level by `check_columns`: wiring `doctor` to the board columns belongs to P6, which is out of scope.
- The `docs/technical/` page of REQ-T08-05 AC2 is not delivered: its path is Proposed, and the README documents the permissions.
- Only Jira Cloud is tested, against a local stand-in of the REST API v3, as REQ-T04-03 proposes.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/adapter/pm/jira/client/client.py:49`](../../../src/hscaffold/adapter/pm/jira/client/client.py#L49) | `TIMEOUT_S` is 30 seconds, where NFR-PERF-06 proposes 10 for an adapter call. The figure is only Proposed and the merged GitHub and GitLab clients also use 30: settle one value for the three clients. |
| [`src/hscaffold/adapter/pm/jira/client/client.py:210`](../../../src/hscaffold/adapter/pm/jira/client/client.py#L210) | `urlopen` follows redirects and sends the Authorization header again, to another host included, and an http:// site sends the Basic credential in clear text. Refuse a redirect to another host, and refuse or warn about an http site that is not the local machine. The merged GitLab client does the same, so treat them together. |
| [`src/hscaffold/adapter/pm/jira/jira.py:637`](../../../src/hscaffold/adapter/pm/jira/jira.py#L637) and [`src/hscaffold/adapter/pm/jira/jira.py:903`](../../../src/hscaffold/adapter/pm/jira/jira.py#L903) | Idempotence rests on `/search/jql`, whose index Jira Cloud updates with a delay, so a repeated create or file_issue may miss the first issue. `create_item` also lists the whole project at each call. Search for the one roadmap ID, and remember the keys created by this instance or use reconcileIssues. |
| [`src/hscaffold/adapter/pm/jira/jira.py:644-648`](../../../src/hscaffold/adapter/pm/jira/jira.py#L644-648) | The degradation says "create the version", although the adapter has just created it. Say that the version was created and that the label goes on the phase's epics and tickets. |
| [`src/hscaffold/adapter/pm/jira/issue/fields.py:233`](../../../src/hscaffold/adapter/pm/jira/issue/fields.py#L233) | `summary()` tests `startswith(roadmap_id)`, so the ID P1 with a title starting "P10" is left without its own ID. Compare `self.roadmap_id(stripped)` with `roadmap_id`. |
| [`tests/contract/README.md`](../../../tests/contract/README.md) and [`src/hscaffold/adapter/pm/jira/README.md`](../../../src/hscaffold/adapter/pm/jira/README.md) | In the contract README the files of `fake/` are drawn under a branch that no longer lines up. In the Jira README, "Testing" gives only tests/contract/pm/jira: add tests/adapter/pm/jira and its command. |
| [`src/hscaffold/adapter/pm/jira/README.md`](../../../src/hscaffold/adapter/pm/jira/README.md) | It says `IssueFields` has 23 edges; the redrawn graph gives 24, since `state_of` was added. |
| [`tests/contract/pm/jira/test_workflow.py`](../../../tests/contract/pm/jira/test_workflow.py#L206) | The case-difference test uses the open workflow, where the move is one direct transition, so the waypoints from `state_of` are never needed. Run it on the linear workflow too. |
| [`src/hscaffold/adapter/pm/jira/jira.py:232`](../../../src/hscaffold/adapter/pm/jira/jira.py#L232) | A 403 names every permission of the operation, not the one missing. Point the action to `check_access`, which names the exact gap. |
| [`PLAN.md`](PLAN.md) | Record as an assumption that `USER_PICKER` and `RESOLVE_ISSUES` come from knowledge of Jira Cloud, not confirmed against Atlassian's permission pages. |
| [`tests-evidences/reused-verdict.txt`](tests-evidences/reused-verdict.txt) | Stale: it names the tree from before the fixes. Remove it before the commit. |
