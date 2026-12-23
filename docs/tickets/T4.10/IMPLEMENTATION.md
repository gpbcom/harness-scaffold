# 🎫 T4.10: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- One issue per phase, epic and ticket, and no second one on a repeat (criterion 2 of [TICKET.md](TICKET.md)).
- A move finds the transition or walks several, and a forbidden one is reported, never a crash (criteria 4 and 5).
- Credentials come from the store and no value appears in an answer, a log line or an error; the permissions are documented and checked (criterion 8, REQ-T08-03, REQ-T08-05).
- The suite passes on Windows, macOS and Linux (criterion 1), so the adapter uses the standard library only, as [`src/hscaffold/adapter/pm/jira/client/client.py:12`](../../../src/hscaffold/adapter/pm/jira/client/client.py#L12) does with `urllib`.
- A pack or adapter never imports another (AGENT.md, layout rule), and `ColumnMapping` is a shared model other adapters use.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the case-blind status match lives | `IssueFields.state_of` | Change `ColumnMapping.state_of` | One more public method in the adapter |
| [📜 D2](#d2) | How a 403 learns the permissions | `needs` argument of `request` | Give the client the whole map | One extra argument per call |
| [📜 D3](#d3) | The permissions declared | Conservative: all that a path may use | Only those a given call uses | `check_access` may report a permission a call would not use |
| [📜 D4](#d4) | How the stand-in refuses | Route table tied to `granted` | A separate forced-403 option | A routing table in the stand-in |
| [📜 D5](#d5) | A phase with no type above an epic | A version plus a degradation | Fail | The label is carried by its children |
| [📜 D6](#d6) | Idempotence of creation | List the project and compare roadmap IDs | Search for the one ID | Many requests on a large board |

## <a id="d1"></a>📜 D1: Where the case-blind status match lives

**Chosen:** public `IssueFields.state_of(mapping, status_name)` · **Where:** [`src/hscaffold/adapter/pm/jira/issue/fields.py:365`](../../../src/hscaffold/adapter/pm/jira/issue/fields.py#L365) · **Source:** FIX-K09+K02+K07 and K12

| Option | For | Against |
| --- | --- | --- |
| ✅ `IssueFields.state_of` | `IssueFields` already holds the Jira reading rules; `to_item` and the walk ([`src/hscaffold/adapter/pm/jira/jira.py:502`](../../../src/hscaffold/adapter/pm/jira/jira.py#L502)) share one place; the shared model is untouched | The adapter depends on one more public method |
| Make `ColumnMapping.state_of` case-insensitive | One place for every adapter | It is a shared model and other adapters may rely on its exact match |
| Normalise at each call site | No new method | The rule would be written twice |

**Trade-off:** a Jira-only helper beside the shared model, to keep other adapters' behaviour.

**Revisit when:** another adapter needs the same case-blind match.

## <a id="d2"></a>📜 D2: How a 403 learns the permissions

**Chosen:** `JiraAdapter._call` passes `PERMISSIONS[operation]` to `request` through an optional `needs` · **Where:** [`src/hscaffold/adapter/pm/jira/client/client.py:245`](../../../src/hscaffold/adapter/pm/jira/client/client.py#L245) and [`src/hscaffold/adapter/pm/jira/jira.py:232`](../../../src/hscaffold/adapter/pm/jira/jira.py#L232) · **Source:** FIX-K12+K11+K08+K01+K04+K13

| Option | For | Against |
| --- | --- | --- |
| ✅ `needs` argument | The client knows nothing of the adapter; existing callers are unchanged | Each call carries one more argument |
| The whole map at construction | No per-call argument | The client would know every operation of the adapter |
| Catch in the adapter and rebuild the error | Client untouched | The error is built twice |

**Trade-off:** the 403 names every permission of the operation, not the missing one (a follow-up points it to `check_access`).

**Revisit when:** a second adapter's client needs the same message.

## <a id="d3"></a>📜 D3: The permissions declared

**Chosen:** `create_item` lists `ADMINISTER_PROJECTS` and `RESOLVE_ISSUES` beside `BROWSE_PROJECTS` and `CREATE_ISSUES`; `find_account` lists `USER_PICKER`; `NEEDED` holds nine sorted entries · **Where:** [`src/hscaffold/adapter/pm/jira/jira.py:81-119`](../../../src/hscaffold/adapter/pm/jira/jira.py#L81-119) · **Source:** FIX-K12+K11+K08+K01+K04+K13

| Option | For | Against |
| --- | --- | --- |
| ✅ All a path may use | `check_access` cannot miss a permission a call needs (round 1 finding) | May report one a given call would not use |
| Per case, when the milestone or fix version is used | Exact | `check_access` runs before the call and cannot know the case |

**Trade-off:** conservative, as TKT-8 asks. `USER_PICKER` and `RESOLVE_ISSUES` come from knowledge of Jira Cloud and were not confirmed against Atlassian's pages.

**Revisit when:** the permission pages are checked, or a project needs a narrower token.

## <a id="d4"></a>📜 D4: How the stand-in refuses

**Chosen:** a route table that maps each route to its permission and answers 403 when it is not granted · **Where:** [`tests/contract/pm/jira/api/server.py:330`](../../../tests/contract/pm/jira/api/server.py#L330) · **Source:** FIX-K12+K11+K08+K01+K04+K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Route table | One option, `granted`, drives `/mypermissions` and the refusals, like Jira | A table to keep in step with the adapter |
| A separate forced-403 option | Simple | Two options could disagree |

**Trade-off:** the stand-in grows by a table. **Revisit when:** the recorded API changes.

## <a id="d5"></a>📜 D5: A phase with no issue type above an epic

**Chosen:** create a version and return a degradation · **Where:** [`src/hscaffold/adapter/pm/jira/jira.py:644-648`](../../../src/hscaffold/adapter/pm/jira/jira.py#L644-648) · **Source:** read from the diff, criterion 3

| Option | For | Against |
| --- | --- | --- |
| ✅ Version and degradation | Criterion 3 and REQ-T04-03 ask for it; the command reports it | Jira has no label without an issue, so the label rides on the epics and tickets |
| Refuse | Simple | The board could not be made on such a project |

**Trade-off:** the degradation text still says "create the version" after creating it (a follow-up). **Revisit when:** REQ-T04-03 is no longer Proposed.

## <a id="d6"></a>📜 D6: Idempotence of creation

**Chosen:** list the project's items and compare roadmap IDs · **Where:** [`src/hscaffold/adapter/pm/jira/jira.py:637`](../../../src/hscaffold/adapter/pm/jira/jira.py#L637) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ List then compare | Simple; reuses `list_items`; the stand-in proves it | A board of 500 items costs thousands of requests; `/search/jql` lags on Jira Cloud |
| Search the one ID, or remember keys | Fewer requests | Not chosen; the reason is not recorded (open point) |

**Trade-off:** correctness on the stand-in over scale. **Revisit when:** a real board is created, as the follow-up says.

## 🧐 Assumptions behind the choices

- One `jira` credential holds `<email>:<api-token>`: supports [D2](#d2).
- `USER_PICKER` and `RESOLVE_ISSUES` are Jira Cloud permissions: supports [D3](#d3).
- A phase's label is carried by its epics and tickets: supports [D5](#d5).
