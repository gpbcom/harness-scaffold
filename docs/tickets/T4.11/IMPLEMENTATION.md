# 🎫 T4.11: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The seven acceptance criteria of REQ-T04-04, and the 21 operations of I-T04-01, both in [TICKET.md](TICKET.md).
- One class and one file per entity, and at most five Python files per folder ([`AGENT.md`](../../../AGENT.md)), which is why the adapter is split in four parts under [`src/hscaffold/extension/adapter/pm/gitlab`](../../../src/hscaffold/extension/adapter/pm/gitlab/gitlab.py).
- A move is one write, and a missing label is created once, so two runs duplicate nothing (criterion 7, BR-F6-06).
- The tests use no mock and run against a local stand-in on every system ([PLAN.md](PLAN.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How the board gets its lists | `ensure_project` passes the mapping to `ensure`, which adds the missing lists | Keep `_fresh_mapping` | A board a person set up gets the missing lists too |
| [📜 D2](#d2) | How `ensure` knows the lists | It reads the boards again first | Reset `found` after a failure, or a separate GET | One extra GET per `ensure` with a mapping |
| [📜 D3](#d3) | When `update_item` refuses | It reads and refuses before the PUT | Check the title only, refuse after the write | One more read of the links before a write |
| [📜 D4](#d4) | The registry in the wizard test | A real `Registry` over an empty folder | Another tool with no adapter, a stub, `unittest.mock` | The test takes the `tmp_path` fixture |
| [📜 D5](#d5) | The parent link | A group epic, else `relates_to` reported as not exact | Always `relates_to` | An epic needs a group and a paid tier |
| [📜 D6](#d6) | A mapped column | Used word for word as a label, the previous one removed by the adapter | Scoped labels left exclusive | One more field to remove on each move |

## <a id="d1"></a>📜 D1: How the board gets its lists

**Chosen:** `ensure_project` passes `self.mapping` to the board, and `_fresh_mapping` is deleted · **Where:** [`src/hscaffold/extension/adapter/pm/gitlab/gitlab.py:423`](../../../src/hscaffold/extension/adapter/pm/gitlab/gitlab.py#L423) · **Source:** FIX-K14+K12+K07+K08+K04+K15+K16 (review round 1)

| Option | For | Against |
| --- | --- | --- |
| ✅ Pass the mapping always | One list per mapped column, found or created, as the approved interface says. A run stopped half-way is completed by the next | A board a person set up under the name `Roadmap` with some mapped lists now gets the missing ones |
| Keep `_fresh_mapping` and make it complete a partly filled board | Leaves a person's board alone | More code for the same result, and it did not meet the interface |

**Trade-off:** nothing is deleted and boards of another name are left alone, so the cost is only added lists.

**Revisit when:** a person asks that the adapter never touch a board it did not create.

## <a id="d2"></a>📜 D2: How `ensure` knows the lists

**Chosen:** `ensure` calls `_search` before it computes the missing lists · **Where:** [`src/hscaffold/extension/adapter/pm/gitlab/board/board.py:258`](../../../src/hscaffold/extension/adapter/pm/gitlab/board/board.py#L258) · **Source:** FIX-K14+K12+K07+K08+K04+K15+K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Read the boards again | Removes the stale `lists: []` of the creation answer, so a retry on the same object posts no list twice | One extra `GET /boards` per `ensure` with a mapping |
| Reset `found` only after a failure | No extra read | The failure path is not the only stale case |
| A separate GET of the lists | Explicit | An extra call as well, and a second place that knows the board |

**Trade-off:** one cheap read per run, for a retry that creates nothing twice (criterion 7).

**Revisit when:** a roadmap is made of so many runs that the extra read shows in the time of a run.

## <a id="d3"></a>📜 D3: When `update_item` refuses

**Chosen:** `update_item` calls `_read` before the PUT and takes the current ID from the item · **Where:** [`src/hscaffold/extension/adapter/pm/gitlab/gitlab.py:508`](../../../src/hscaffold/extension/adapter/pm/gitlab/gitlab.py#L508), [`_read` at `gitlab.py:190`](../../../src/hscaffold/extension/adapter/pm/gitlab/gitlab.py#L190) · **Source:** FIX-K14+K12+K07+K08+K04+K15+K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Read and refuse before writing | Matches `move_item`, `close_item` and the Jira adapter, and a filed issue keeps its fingerprint marker | One more read of the links before a write |
| Check the title only, refuse after the write | Fewer calls | The description of a filed issue was already overwritten, with its marker, when the refusal came |

**Trade-off:** a read per update, to refuse before any write.

**Revisit when:** the engine batches its updates and the reads become a cost.

## <a id="d4"></a>📜 D4: The registry in the wizard test

**Chosen:** `Registry(paths=[str(tmp_path)])` over an empty folder · **Where:** [`tests/module/setup/wizard/step/management/test_step.py:66-68`](../../../tests/module/setup/wizard/step/management/test_step.py#L66-L68) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ A real `Registry` over an empty folder | Independent of which adapters exist, and no mock | The test takes the `tmp_path` fixture |
| Another tool with no adapter | No fixture | Breaks again once that adapter is built |
| A stub registry class | No fixture | A second class that can drift from the real one |
| `unittest.mock` | Short | Tests use no mock ([`AGENT.md`](../../../AGENT.md)) |

**Trade-off:** one fixture, for a test that no longer depends on the adapters built.

**Revisit when:** the registry gains a way to be built empty.

## <a id="d5"></a>📜 D5: The parent link

**Chosen:** a group epic marked in its description, else `relates_to` with `exact=False` and a warning · **Where:** [`src/hscaffold/extension/adapter/pm/gitlab/link/link.py:199`](../../../src/hscaffold/extension/adapter/pm/gitlab/link/link.py#L199) · **Source:** PLAN.md assumptions, read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Epic, else the closest link | Meets criterion 4, and keeps one issue per phase, epic and ticket (criterion 2) beside the GitLab epic | The epic needs a group, and the tier is not checked on a live instance |
| Always `relates_to` | Works on every tier | Never gives the exact parent that GitLab can |

**Trade-off:** a first refusal on an instance without epics is asked again at each link and logged (follow-up).

**Revisit when:** a live GitLab is recorded, or the refusal is remembered.

## <a id="d6"></a>📜 D6: A mapped column

**Chosen:** a mapped column is a label word for word, and the adapter removes the previous column label · **Where:** [`src/hscaffold/extension/adapter/pm/gitlab/reader/reader.py:285`](../../../src/hscaffold/extension/adapter/pm/gitlab/reader/reader.py#L285), [`src/hscaffold/extension/adapter/pm/gitlab/gitlab.py:581`](../../../src/hscaffold/extension/adapter/pm/gitlab/gitlab.py#L581) · **Source:** PLAN.md assumptions

| Option | For | Against |
| --- | --- | --- |
| ✅ Label word for word, stale ones removed in the same PUT | Follows the example of BR-F6-06, and works where scoped labels are not exclusive (the stand-in does not make them so, on purpose) | Each move sends `remove_labels` |
| Rely on scoped labels being exclusive | Fewer fields | Not true on every tier |

**Trade-off:** the column is read from the mapped label, whatever its name.

**Revisit when:** the specification gives default columns for GitLab (REQ-T04-05).

## 🧐 Assumptions behind the choices

- A mapped column is used word for word as a GitLab label, and Open and Closed never become labels: supports [D6](#d6).
- Missing labels are created by the writing operations while `move_item` refuses a column that is not a list: supports [D1](#d1) and [D6](#d6).
- The recorded GitLab API is a stand-in with no live instance, so epics and scoped labels are unverified: supports [D5](#d5) and [D6](#d6).
- The interface and its error names are Proposed: supports [D3](#d3).
