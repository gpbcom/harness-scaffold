# 🎫 T4.09: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The adapter implements the project-management interface and keeps the folder at five Python files at most (AGENT.md, "File shape").
- A constructor sends nothing and never raises, and a move is a few requests (the brief of the plan, [`PLAN.md`](PLAN.md)).
- Branching on an enum uses `match`/`case`, every raise is logged, and no `unittest.mock` is used (AGENT.md).
- The token comes from the credential store and appears nowhere in an error or a log; its scopes are documented per feature ([`TICKET.md`](TICKET.md), REQ-T08-05).
- The contract suite must run on Windows, macOS and Linux, against a recorded GitHub API ([`TICKET.md`](TICKET.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | One adapter class with typed JSON accessors | A single `GitHubProjectAdapter` with `_obj`, `_arr`, `_text`, `_nodes` | Extra mapper and pagination classes | Length is the cost. |
| [📜 D2](#d2) | Caching the project, Status field and repository ids | Cached on the adapter | Re-read them on each call | Stale cache over extra requests. |
| [📜 D3](#d3) | Finding the project | Filter the Projects answer on the exact title; send Repository and CreateProject only when none matches | Always send Repository first, as the pinned interface lists it | A small departure from the pinned order. |
| [📜 D4](#d4) | Logging before a raise | An explicit `self.logger.error(...)` before each `raise self._error(...)` | Raise through a helper named `_unsupported`, which the `raise-log` scanner exempts | A duplicated log line. |
| [📜 D5](#d5) | When the client is built | At first use, from `project.site`, with the site checked before any request | Build the client in `__init__` | Late failure. |
| [📜 D6](#d6) | Branching on the link kind | `match`/`case` on `LinkKind`, delegating to `_link_parent` and `_link_blocked` | An `if`/`elif` chain | None. |
| [📜 D7](#d7) | Paging of labels, projects and milestones | An `$after` cursor and `pageInfo` on the existing Repository and Projects documents, read through `_paged`; milestones read with `page=N&per_page=100` until a short page | New GraphQL documents | Some repeated fields and a spare request. |
| [📜 D8](#d8) | Label name comparison | Case-insensitive, in the adapter and in the stand-in | Exact-case comparison | Half done: one place is still exact. |
| [📜 D9](#d9) | Reusing the label ids of the issue in `update_item` | Look up only the requested labels the issue does not hold | Look every name up again through `_label_ids` | More branching. |
| [📜 D10](#d10) | The stand-in pages its answers | `seed_labels`, `seed_projects`, `seed_milestones` and paging in the stand-in | Mock the paged answers inside each test | A larger stand-in. |
| [📜 D11](#d11) | Typing in the tests | Narrow `JsonValue` and `Optional` with `isinstance` and `is not None` asserts, and the `ProjectManagementTool.GITHUB_PROJECTS` enum | `typing.cast` | Longer tests. |
| [📜 D12](#d12) | Documentation page of scopes | A separate page `github-projects.md` with a per-feature table, listed in [`mkdocs.yml`](../../../mkdocs.yml) above `github.md` | Add the scopes to `github.md`, which covers the Git host adapter | Two pages and a manual mapping. |
| [📜 D13](#d13) | README and move-cost claims | Three cases for a move (3, 4, more requests), a refused sub-issue is an `ItemLink` with `task-list` and `exact` false, and the diagram draws `client --> library` | Keep 'at most three calls' with a footnote | README and docstrings disagree for now. |
| [📜 D14](#d14) | Scope of README and graph edits | The container README changed only on the GitHub Projects lines; the `tests/contract` README gained step 22 and a tree block; its graph was redrawn with `readmes.py graph` | Rewrite the whole pm README | A merge to resolve with T4.10. |

## <a id="d1"></a>📜 D1: One adapter class with typed JSON accessors

**Chosen:** A single `GitHubProjectAdapter` with `_obj`, `_arr`, `_text`, `_nodes` · **Where:** [`src/hscaffold/adapter/pm/github/project/project.py:32`](../../../src/hscaffold/adapter/pm/github/project/project.py#L32) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ A single `GitHubProjectAdapter` with `_obj`, `_arr`, `_text`, `_nodes` | No new file, in a folder capped at five Python files; no new model dependency surface | One file of about 1,150 lines |
| Extra mapper and pagination classes; Pydantic models for GitHub's answers | The option named by the worker or the review | Extra classes would need files the folder limit and the brief do not allow; models add a layer for little gain |

**Trade-off:** Length is the cost.

**Revisit when:** the file keeps growing or the folder limit is lifted.

## <a id="d2"></a>📜 D2: Caching the project, Status field and repository ids

**Chosen:** Cached on the adapter · **Where:** [`src/hscaffold/adapter/pm/github/project/project.py:371`](../../../src/hscaffold/adapter/pm/github/project/project.py#L371) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Cached on the adapter | A move stays at three requests, as the brief states | A project or Status field changed during the adapter's life is not seen |
| Re-read them on each call; cache them in the client | The option named by the worker or the review | Re-reading costs requests on every move; the client does not know what a project is |

**Trade-off:** Stale cache over extra requests.

**Revisit when:** an adapter lives long enough for a board to change under it.

## <a id="d3"></a>📜 D3: Finding the project

**Chosen:** Filter the Projects answer on the exact title; send Repository and CreateProject only when none matches · **Where:** [`src/hscaffold/adapter/pm/github/project/project.py:412`](../../../src/hscaffold/adapter/pm/github/project/project.py#L412) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Filter the Projects answer on the exact title; send Repository and CreateProject only when none matches | GitHub's query is a fuzzy search, so only the exact title is safe; saves one request on a first move | Departs from the order the interface lists |
| Always send Repository first, as the pinned interface lists it | The option named by the worker or the review | Same result, one request fewer |

**Trade-off:** A small departure from the pinned order.

**Revisit when:** the interface order is made binding.

## <a id="d4"></a>📜 D4: Logging before a raise

**Chosen:** An explicit `self.logger.error(...)` before each `raise self._error(...)` · **Where:** [`src/hscaffold/adapter/pm/github/project/project.py:182`](../../../src/hscaffold/adapter/pm/github/project/project.py#L182) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ An explicit `self.logger.error(...)` before each `raise self._error(...)` | The `raise-log` convention test passes with no exemption | The failure is logged twice |
| Raise through a helper named `_unsupported`, which the `raise-log` scanner exempts; change the scanner | The option named by the worker or the review | The other two hide the rule or weaken it |

**Trade-off:** A duplicated log line.

**Revisit when:** the scanner learns that `_error` logs.

## <a id="d5"></a>📜 D5: When the client is built

**Chosen:** At first use, from `project.site`, with the site checked before any request · **Where:** [`src/hscaffold/adapter/pm/github/project/project.py:206`](../../../src/hscaffold/adapter/pm/github/project/project.py#L206) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ At first use, from `project.site`, with the site checked before any request | The brief requires that nothing is sent and the constructor never raises | A missing site shows only when an operation runs |
| Build the client in `__init__` | The option named by the worker or the review | A constructor that raises is refused by the brief |

**Trade-off:** Late failure.

**Revisit when:** the engine validates the site at configuration time.

## <a id="d6"></a>📜 D6: Branching on the link kind

**Chosen:** `match`/`case` on `LinkKind`, delegating to `_link_parent` and `_link_blocked` · **Where:** [`src/hscaffold/adapter/pm/github/project/project.py:875`](../../../src/hscaffold/adapter/pm/github/project/project.py#L875) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ `match`/`case` on `LinkKind`, delegating to `_link_parent` and `_link_blocked` | AGENT.md asks for `match`/`case` on enums, and mypy checks it is exhaustive | None found |
| An `if`/`elif` chain | The option named by the worker or the review | The chain breaks the AGENT.md rule |

**Trade-off:** None.

**Revisit when:** never.

## <a id="d7"></a>📜 D7: Paging of labels, projects and milestones

**Chosen:** An `$after` cursor and `pageInfo` on the existing Repository and Projects documents, read through `_paged`; milestones read with `page=N&per_page=100` until a short page · **Where:** [`src/hscaffold/adapter/pm/github/project/project.py:574`](../../../src/hscaffold/adapter/pm/github/project/project.py#L574) · **Source:** fix of K08, K07, K01, K03, K02

| Option | For | Against |
| --- | --- | --- |
| ✅ An `$after` cursor and `pageInfo` on the existing Repository and Projects documents, read through `_paged`; milestones read with `page=N&per_page=100` until a short page | No new document, so the 18-name list of [`test_library.py`](../../../tests/contract/pm/github/project/query/test_library.py) is unchanged; the client needs no header parsing | Repository is re-read once per label page; one extra request when the milestones are a multiple of 100 |
| New GraphQL documents; a larger `first:` limit; following the REST Link header for milestones | The option named by the worker or the review | A larger limit still truncates; the Link header needs parsing in the client |

**Trade-off:** Some repeated fields and a spare request.

**Revisit when:** a repository's labels or milestones are counted in thousands.

## <a id="d8"></a>📜 D8: Label name comparison

**Chosen:** Case-insensitive, in the adapter and in the stand-in · **Where:** [`src/hscaffold/adapter/pm/github/project/project.py:455`](../../../src/hscaffold/adapter/pm/github/project/project.py#L455) · **Source:** fix of K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Case-insensitive, in the adapter and in the stand-in | Matches GitHub, where label names are unique whatever their case | `remove_label` still compares with case (follow-up) |
| Exact-case comparison | The option named by the worker or the review | Exact case would create a duplicate GitHub refuses |

**Trade-off:** Half done: one place is still exact.

**Revisit when:** the follow-up on `remove_label` is taken.

## <a id="d9"></a>📜 D9: Reusing the label ids of the issue in `update_item`

**Chosen:** Look up only the requested labels the issue does not hold · **Where:** [`src/hscaffold/adapter/pm/github/project/project.py:813`](../../../src/hscaffold/adapter/pm/github/project/project.py#L813) · **Source:** fix of K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Look up only the requested labels the issue does not hold | An update that adds no label makes no Repository request | Slightly more code |
| Look every name up again through `_label_ids` | The option named by the worker or the review | Re-lookup costs a request each time |

**Trade-off:** More branching.

**Revisit when:** never expected.

## <a id="d10"></a>📜 D10: The stand-in pages its answers

**Chosen:** `seed_labels`, `seed_projects`, `seed_milestones` and paging in the stand-in · **Where:** [`tests/contract/pm/github/project/recording/board.py:1`](../../../tests/contract/pm/github/project/recording/board.py#L1) · **Source:** fix of K08

| Option | For | Against |
| --- | --- | --- |
| ✅ `seed_labels`, `seed_projects`, `seed_milestones` and paging in the stand-in | Every test using the stand-in sees paging as GitHub gives it | The stand-in is more complex |
| Mock the paged answers inside each test | The option named by the worker or the review | Per-test mocks repeat and drift; `unittest.mock` is not used in this repository |

**Trade-off:** A larger stand-in.

**Revisit when:** the stand-in becomes harder to read than the adapter.

## <a id="d11"></a>📜 D11: Typing in the tests

**Chosen:** Narrow `JsonValue` and `Optional` with `isinstance` and `is not None` asserts, and the `ProjectManagementTool.GITHUB_PROJECTS` enum · **Where:** [`tests/contract/pm/github/project/test_move.py:1`](../../../tests/contract/pm/github/project/test_move.py#L1) · **Source:** K02 to K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Narrow `JsonValue` and `Optional` with `isinstance` and `is not None` asserts, and the `ProjectManagementTool.GITHUB_PROJECTS` enum | Mypy passes with no suppression, and a wrong shape fails with a clear assertion | A few more assert lines |
| `typing.cast`; `type: ignore` comments | The option named by the worker or the review | Casts and ignores hide a wrong shape |

**Trade-off:** Longer tests.

**Revisit when:** never expected.

## <a id="d12"></a>📜 D12: Documentation page of scopes

**Chosen:** A separate page `github-projects.md` with a per-feature table, listed in [`mkdocs.yml`](../../../mkdocs.yml) above `github.md` · **Where:** [`docs/technical/adapters/github-projects.md:1`](../../../docs/technical/adapters/github-projects.md#L1) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ A separate page `github-projects.md` with a per-feature table, listed in [`mkdocs.yml`](../../../mkdocs.yml) above `github.md` | A separate page matches the test's file name and the planned navigation; the sorted-name test requires the nav order | Two adapter pages to keep in step; the operations column is a hand-made mapping that may go stale |
| Add the scopes to `github.md`, which covers the Git host adapter; list only features and scopes; put the entry below `github.md` | The option named by the worker or the review | `github.md` is the Git host adapter, a different subject |

**Trade-off:** Two pages and a manual mapping.

**Revisit when:** the adapter's methods change, or the nav test is relaxed.

## <a id="d13"></a>📜 D13: README and move-cost claims

**Chosen:** Three cases for a move (3, 4, more requests), a refused sub-issue is an `ItemLink` with `task-list` and `exact` false, and the diagram draws `client --> library` · **Where:** [`src/hscaffold/adapter/pm/github/project/README.md:1`](../../../src/hscaffold/adapter/pm/github/project/README.md#L1) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Three cases for a move (3, 4, more requests), a refused sub-issue is an `ItemLink` with `task-list` and `exact` false, and the diagram draws `client --> library` | The README follows the code as it is, in [`move_item`](../../../src/hscaffold/adapter/pm/github/project/project.py#L892) | Longer prose; the class docstrings still say three (follow-up) |
| Keep 'at most three calls' with a footnote; change `project.py` so `link` returns a `Degradation`; keep `adapter --> library` | The option named by the worker or the review | Changing the code is outside this ticket's files |

**Trade-off:** README and docstrings disagree for now.

**Revisit when:** the follow-up on the docstrings is done.

## <a id="d14"></a>📜 D14: Scope of README and graph edits

**Chosen:** The container README changed only on the GitHub Projects lines; the `tests/contract` README gained step 22 and a tree block; its graph was redrawn with `readmes.py graph` · **Where:** [`tests/contract/README.md:1`](../../../tests/contract/README.md#L1) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ The container README changed only on the GitHub Projects lines; the `tests/contract` README gained step 22 and a tree block; its graph was redrawn with `readmes.py graph` | A minimal diff, one README for the whole contract suite, and the harness's own command for the graphs | The README grows; T4.10 edits the same lines (follow-up) |
| Rewrite the whole pm README; a separate README under `tests/contract/pm/github/project/`; edit the graphs by hand; leave the graph stale | The option named by the worker or the review | A stale graph fails `done_when` |

**Trade-off:** A merge to resolve with T4.10.

**Revisit when:** the pm README is written as a whole.

## 🧐 Assumptions behind the choices

- `hscaffold doctor` does not call `check_access` and `check_columns` yet, as the approved plan leaves that to P6 (T6.02, T6.08): supports [D5](#d5), which keeps the adapter free of any wiring at construction.
