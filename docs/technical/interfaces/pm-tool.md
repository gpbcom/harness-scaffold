# Project-management tool interface

The interface every project-management tool adapter implements, the `ProjectToolAdapter` class (I-T04-01). It is the
seam between the engine's board, claims and filed issues and one tool, such as GitHub Projects or Linear. The
specification is [I-T04-01](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md),
the class is [`src/hscaffold/extension/adapter/pm/tool.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/extension/adapter/pm/tool.py).

## Operations

Every operation of `OPERATIONS` is a method of the class. Version 2 of I-T04-01 (D65) makes every operation that calls
the tool a coroutine, which the caller awaits: the 22 operations of the signature block marked `async` await the client's
`_send_async`, with no thread. `describe` and `board_url` stay synchronous, and so do the checks that call nothing and the
degradations. An operation the tool cannot do returns a `Degradation`, and a failure raises an `SEProjectToolError` (see
[Errors](#errors)).

| Operation | What it does |
| --- | --- |
| `describe` | Returns the tool id, the interface version and the capabilities of the adapter. |
| `check_access` | Checks that the credential reaches the project and has the permissions it needs. |
| `ensure_project` | Returns the project board, creating it when the tool allows. |
| `columns` | Lists the columns or statuses of the board. |
| `check_columns` | Lists the ticket states whose mapped column is missing from the board. |
| `create_item` | Creates one board item for a roadmap ticket, once per roadmap id. |
| `update_item` | Changes the title, the body and the labels of an item. |
| `read_item` | Reads one item by its tool id. |
| `list_items` | Lists every item of the board. |
| `link` | Links two items as a parent, or as blocked by another. |
| `move_item` | Moves an item to the column the mapping gives for a ticket state. |
| `close_item` | Closes an item. |
| `ensure_milestone` | Creates a milestone when it is missing. |
| `close_milestone` | Closes a milestone. |
| `ensure_labels` | Creates the labels that are missing. |
| `assign` | Sets the assignee of an item to a tool account. |
| `unassign` | Removes the assignee of an item. |
| `find_account` | Finds a tool account from its handle. |
| `remove_label` | Removes one label from an item. |
| `file_issue` | Files an issue once for a fingerprint, and returns the same issue on a second call. |
| `board_url` | Returns the address of the board, or nothing when the tool has none. |

`assignee` is not one of the 21 operations of the contract. It is a concrete read of `ProjectToolAdapter` that every
adapter gets from `read_item`: it returns the `ToolAccount` holding the item, `None` when the item has none, or the
`Degradation` of the read. `assign` refuses an item another account holds and names that holder, and `update_item`,
`move_item`, `close_item` and `link` never clear an assignee ([REQ-T04-07](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)).

### Comments

`comment` and `comments` are the two optional operations of the interface. They are concrete methods of
`ProjectToolAdapter`, and they are not in `OPERATIONS`, so an adapter that has no comments is still a complete adapter.

- `comment(tool_id, body)` writes one comment on an item. It returns `None` once the comment is written, or a
  `Degradation` when the tool has no comments.
- `comments(tool_id)` reads the comments of an item, oldest first, as their bodies. It returns the list, or a
  `Degradation` when the tool has no comments.

**Default degradation:** the base class degrades both operations, with the operation names `comment` and `comments`,
so that every adapter works without them. An adapter that writes or reads comments overrides the method. The
GitHub Projects adapter overrides both: it writes through the REST comments endpoint of the issue and reads every page
of 100 comments, so `comments` never degrades there.

**What the start rule does:** the start rule of a ticket publishes the ticket's areas and plan files as a comment on
its item, and reads the comments of the other people's items to see their locks
([UC-F9-04](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md),
[BR-F9-04](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md)).
When `comment` degrades, the start is refused, since the other people could not see the lock. When `comments` degrades,
the other people's locks cannot be read; the specification does not settle what the rule does then, so the rule
reports the degradation and holds the start, the most conservative choice, until a person decides.

## Signatures

The class and its compared methods, as the source states them, with bodies left out.

```python
class ProjectToolAdapter(ABC):
    def __init__(
        self,
        project: Optional[ProjectManagementConfig] = None,
        mapping: Optional[ColumnMapping] = None,
        logger: Optional[Logger] = None,
    ) -> None: ...

    def describe(self) -> ToolDescription: ...

    async def check_access(self) -> Union[AccessCheck, Degradation]: ...

    async def ensure_project(self) -> Union[ProjectBoard, Degradation]: ...

    async def columns(self) -> Union[List[str], Degradation]: ...

    async def check_columns(self, mapping: ColumnMapping) -> List[TicketState]: ...

    async def create_item(
        self, kind: BoardItemKind, roadmap_id: str, title: str, body: str, labels: List[str], milestone: Optional[str]
    ) -> Union[BoardItem, Degradation]: ...

    async def update_item(
        self, tool_id: str, title: str, body: str, labels: List[str]
    ) -> Union[BoardItem, Degradation]: ...

    async def read_item(self, tool_id: str) -> Union[BoardItem, Degradation]: ...

    async def list_items(self) -> List[BoardItem]: ...

    async def link(self, kind: LinkKind, from_id: str, to_id: str) -> Union[ItemLink, Degradation]: ...

    async def move_item(self, tool_id: str, state: TicketState) -> Union[BoardItem, Degradation]: ...

    async def close_item(self, tool_id: str) -> Union[BoardItem, Degradation]: ...

    async def ensure_milestone(self, name: str) -> Optional[Degradation]: ...

    async def close_milestone(self, name: str) -> Optional[Degradation]: ...

    async def ensure_labels(self, labels: List[str]) -> Optional[Degradation]: ...

    async def assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]: ...

    async def unassign(self, tool_id: str) -> Optional[Degradation]: ...

    async def assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]: ...

    async def find_account(self, handle: str) -> Optional[ToolAccount]: ...

    async def remove_label(self, tool_id: str, label: str) -> Optional[Degradation]: ...

    async def file_issue(
        self, title: str, body: str, labels: List[str], fingerprint: str, kind: FiledIssueKind
    ) -> Union[FiledIssue, Degradation]: ...

    async def comment(self, tool_id: str, body: str) -> Optional[Degradation]: ...

    async def comments(self, tool_id: str) -> Union[List[str], Degradation]: ...

    def board_url(self) -> Optional[str]: ...
```

## Models

The models the operations take and return. Each is a Pydantic model of the engine's models layer.

| Model | Module |
| --- | --- |
| `AccessCheck` | `hscaffold.model.extension.adapter.pm.access.check.check` |
| `BoardItem` | `hscaffold.model.extension.adapter.pm.board.item.item` |
| `ColumnMapping` | `hscaffold.model.extension.adapter.pm.column.mapping.mapping` |
| `Degradation` | `hscaffold.model.extension.adapter.pm.degradation.degradation` |
| `FiledIssue` | `hscaffold.model.extension.adapter.pm.filed.issue.issue` |
| `ItemLink` | `hscaffold.model.extension.adapter.pm.item.link.link` |
| `ProjectBoard` | `hscaffold.model.extension.adapter.pm.project.board.board` |
| `ToolAccount` | `hscaffold.model.extension.adapter.pm.tool.account.account` |
| `ToolDescription` | `hscaffold.model.extension.adapter.pm.description.description` |

## Errors

A failure raises one of these errors. Each carries the adapter's id, the operation and a cause and an action. An error
is logged just before it is raised.

- **Degradations, not errors:** a tool that lacks a feature returns a `Degradation` that names the operation, the
  reason and what a person does instead. A tool that lacks a feature is never an error.
- **Claimed item:** `SEProjectToolClaimedError` is raised when an item is already assigned to another account, and
  `assign` names that account.
- **Transition errors:** `SEProjectToolTransitionError` is raised when the workflow of the tool forbids a move made by
  `move_item` or `close_item`. It names the current status, the target and the moves the tool allows, and the
  harness does not crash.
- **Column errors:** `SEProjectToolColumnError` is raised when a mapped column or status does not exist.

| Error | Module |
| --- | --- |
| `SEProjectToolError` | `hscaffold.model.extension.adapter.pm.exception.project_tool_errors` |
| `SEProjectToolClaimedError` | `hscaffold.model.extension.adapter.pm.exception.project_tool_errors` |
| `SEProjectToolColumnError` | `hscaffold.model.extension.adapter.pm.exception.project_tool_errors` |
| `SEProjectToolRateLimitedError` | `hscaffold.model.extension.adapter.pm.exception.project_tool_errors` |
| `SEProjectToolRefusedError` | `hscaffold.model.extension.adapter.pm.exception.project_tool_errors` |
| `SEProjectToolTransitionError` | `hscaffold.model.extension.adapter.pm.exception.project_tool_errors` |
| `SEProjectToolUnauthorizedError` | `hscaffold.model.extension.adapter.pm.exception.project_tool_errors` |
| `SEProjectToolUnreachableError` | `hscaffold.model.extension.adapter.pm.exception.project_tool_errors` |

## Registration

An adapter is found through the entry-point group `hscaffold.pm_tools` (`RegistryKind.PM_TOOL.group`), so that a
third-party adapter is registered like the first-party ones
([REQ-T01-05](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)).
The package declares the adapter in its `pyproject.toml`:

```toml
[project.entry-points."hscaffold.pm_tools"]
github-projects = "hscaffold_github_projects.tool:GithubProjectsToolAdapter"
```

## Contract tests

The contract suite in [`tests/contract/pm/`](https://github.com/gpbcom/harness-scaffold/tree/develop/tests/contract/pm/) runs on every registered adapter. Its
[`test_contract.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/tests/contract/pm/test_contract.py) checks that each operation exists, that `create_item`
twice gives one item, that `move_item` uses only the mapping, that a forbidden transition returns
`SEProjectToolTransitionError` without a crash, that an assignee survives a move, that `file_issue` with one fingerprint
twice gives one issue, and that a token never appears in an answer, a log line or an error. Its
[`test_registration.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/tests/contract/pm/test_registration.py) checks the registration.

Run it with `uv run pytest tests/contract/pm -n 2`.
