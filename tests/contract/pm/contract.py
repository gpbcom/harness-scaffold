from __future__ import annotations

# Standard library imports
import asyncio
from typing import List, NoReturn, Optional, Sequence, Tuple, Type, Union

# Third-party imports
from pydantic import BaseModel

# First-party imports
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.description.description import ToolDescription
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, FiledIssueKind, LinkKind, PmCapability
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolClaimedError, SEProjectToolTransitionError
from hscaffold.model.extension.adapter.pm.item.link.link import ItemLink
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount


class PmAdapterContract:
    """The checks every project-management adapter passes, first-party and third-party alike.

    Each ``check_*`` method raises ``AssertionError`` with a message that names the adapter and the operation.
    """

    ACCOUNT_A = ToolAccount(id="account-a", display_name="Account A")
    ACCOUNT_B = ToolAccount(id="account-b", display_name="Account B")
    CAPABILITY_OF = {
        "ensure_milestone": PmCapability.MILESTONES,
        "close_milestone": PmCapability.MILESTONES,
        "ensure_labels": PmCapability.LABELS,
        "assign": PmCapability.ASSIGNEES,
        "unassign": PmCapability.ASSIGNEES,
        "link": PmCapability.PARENT_LINKS,
    }

    def _name(self, adapter_class: type) -> str:
        return str(getattr(adapter_class, "ID", adapter_class.__name__))

    def _fail(self, adapter_class: type, problem: str) -> NoReturn:
        raise AssertionError(f"Project-management adapter {self._name(adapter_class)!r}: {problem}")

    def _require(self, adapter_class: type, condition: bool, problem: str) -> None:
        if not condition:
            self._fail(adapter_class, problem)

    def _declares(self, adapter: ProjectToolAdapter, capability: PmCapability) -> bool:
        return capability in adapter.describe().capabilities

    def check_operations(self, adapter_class: type) -> None:
        """Check that each operation is present, callable and not abstract."""
        for operation in ProjectToolAdapter.OPERATIONS:
            method = getattr(adapter_class, operation, None)
            self._require(adapter_class, method is not None, f"the operation {operation!r} is missing.")
            self._require(adapter_class, callable(method), f"the operation {operation!r} is not callable.")
            self._require(
                adapter_class,
                not getattr(method, "__isabstractmethod__", False),
                f"the operation {operation!r} is abstract.",
            )

    def check_interface_version(self, adapter: ProjectToolAdapter) -> None:
        """Check that describe gives the adapter's ID and a version the contract accepts."""
        kind = type(adapter)
        description = adapter.describe()
        self._require(kind, isinstance(description, ToolDescription), "describe returns no ToolDescription.")
        self._require(kind, description.tool_id == adapter.ID, f"describe() says tool {description.tool_id!r}.")
        self._require(
            kind,
            description.interface_version in ProjectToolAdapter.CONTRACT.interface_versions,
            f"describe() says version {description.interface_version!r}, no accepted version.",
        )

    def check_create_twice(self, adapter: ProjectToolAdapter) -> None:
        """Check that creating one roadmap ID twice gives one item, or two degradations."""
        asyncio.run(self._check_create_twice(adapter))

    def check_link(self, adapter: ProjectToolAdapter) -> None:
        """Check that each kind of link gives an ItemLink of its kind with a tool link, or a degradation."""
        asyncio.run(self._check_link(adapter))

    def check_move_uses_mapping(self, adapter: ProjectToolAdapter) -> None:
        """Check that the item sits in the column of each state in turn, a refused transition being accepted."""
        asyncio.run(self._check_move_uses_mapping(adapter))

    def check_assignee(self, adapter: ProjectToolAdapter) -> None:
        """Check that the assignee is read back and survives move_item and close_item."""
        asyncio.run(self._check_assignee(adapter))

    def check_second_claim(self, adapter: ProjectToolAdapter) -> None:
        """Check that a second account is refused with SEProjectToolClaimedError, and the first one accepted again."""
        asyncio.run(self._check_second_claim(adapter))

    def check_file_issue_twice(self, adapter: ProjectToolAdapter) -> None:
        """Check that one fingerprint gives one issue, or two degradations."""
        asyncio.run(self._check_file_issue_twice(adapter))

    def check_degradations(self, adapter: ProjectToolAdapter) -> None:
        """Check that every degradation names the adapter and the operation, and none hides a declared capability."""
        asyncio.run(self._check_degradations(adapter))

    def check_all(self, adapter_class: Type[ProjectToolAdapter], mapping: ColumnMapping) -> None:
        """Run every check, each on a fresh adapter."""
        self.check_operations(adapter_class)
        self.check_interface_version(adapter_class(mapping=mapping))
        self.check_create_twice(adapter_class(mapping=mapping))
        self.check_link(adapter_class(mapping=mapping))
        self.check_move_uses_mapping(adapter_class(mapping=mapping))
        self.check_assignee(adapter_class(mapping=mapping))
        self.check_second_claim(adapter_class(mapping=mapping))
        self.check_file_issue_twice(adapter_class(mapping=mapping))
        self.check_degradations(adapter_class(mapping=mapping))

    async def _create(self, adapter: ProjectToolAdapter, roadmap_id: str = "T9.01") -> Union[BoardItem, Degradation]:
        return await adapter.create_item(BoardItemKind.TICKET, roadmap_id, "A title", "A body", [], None)

    async def _tool_id(self, adapter: ProjectToolAdapter, roadmap_id: str = "T9.01") -> str:
        created = await self._create(adapter, roadmap_id)
        if isinstance(created, BoardItem) and created.tool_id:
            return created.tool_id
        return "unknown-item"

    async def _assignee_of(self, adapter: ProjectToolAdapter, tool_id: str, operation: str) -> Optional[ToolAccount]:
        item = await adapter.read_item(tool_id)
        self._require(type(adapter), isinstance(item, BoardItem), f"read_item degraded after {operation}.")
        return item.assignee if isinstance(item, BoardItem) else None

    async def _check_create_twice(self, adapter: ProjectToolAdapter) -> None:
        kind = type(adapter)
        first, second = await self._create(adapter), await self._create(adapter)
        if isinstance(first, Degradation) and isinstance(second, Degradation):
            return
        self._require(
            kind,
            isinstance(first, BoardItem) and isinstance(second, BoardItem),
            "create_item degraded once and not twice.",
        )
        if isinstance(first, BoardItem) and isinstance(second, BoardItem):
            self._require(kind, first.tool_id == second.tool_id, "create_item created the same roadmap ID twice.")
            listed = [item for item in await adapter.list_items() if item.roadmap_id == first.roadmap_id]
            self._require(kind, len(listed) == 1, f"create_item left {len(listed)} items for one roadmap ID.")

    async def _check_link(self, adapter: ProjectToolAdapter) -> None:
        source, target = await self._tool_id(adapter, "T9.01"), await self._tool_id(adapter, "T9.02")
        for kind in LinkKind:
            link = await adapter.link(kind, source, target)
            if isinstance(link, Degradation):
                continue
            self._require(type(adapter), isinstance(link, ItemLink), f"link {kind.value} returns no ItemLink.")
            self._require(type(adapter), link.kind == kind, f"link {kind.value} returns a link of kind {link.kind}.")
            self._require(type(adapter), bool(link.tool_link), f"link {kind.value} has an empty tool link.")

    async def _check_move_uses_mapping(self, adapter: ProjectToolAdapter) -> None:
        kind = type(adapter)
        tool_id = await self._tool_id(adapter)
        for state in ColumnMapping.STATES:
            try:
                moved = await adapter.move_item(tool_id, state)
            except SEProjectToolTransitionError as error:
                self._require(
                    kind, error.adapter_id == adapter.ID, f"move_item refused with the adapter {error.adapter_id!r}."
                )
                continue
            except Exception as error:
                self._fail(kind, f"move_item to {state.value} raised {type(error).__name__}.")
            if isinstance(moved, Degradation):
                continue
            item = await adapter.read_item(tool_id)
            column = item.column if isinstance(item, BoardItem) else None
            self._require(kind, column == state, f"move_item to {state.value} left the item in {column!r}.")

    async def _check_assignee(self, adapter: ProjectToolAdapter) -> None:
        kind = type(adapter)
        tool_id = await self._tool_id(adapter)
        assigned = await adapter.assign(tool_id, self.ACCOUNT_A)
        if isinstance(assigned, Degradation):
            self._require(
                kind,
                not self._declares(adapter, PmCapability.ASSIGNEES),
                "assign degraded although ASSIGNEES is declared.",
            )
            return
        self._require(
            kind, await self._assignee_of(adapter, tool_id, "assign") == self.ACCOUNT_A, "assign lost the account."
        )
        await adapter.move_item(tool_id, ColumnMapping.STATES[1])
        self._require(
            kind,
            await self._assignee_of(adapter, tool_id, "move_item") == self.ACCOUNT_A,
            "move_item dropped the assignee.",
        )
        await adapter.close_item(tool_id)
        self._require(
            kind,
            await self._assignee_of(adapter, tool_id, "close_item") == self.ACCOUNT_A,
            "close_item dropped the assignee.",
        )

    async def _check_second_claim(self, adapter: ProjectToolAdapter) -> None:
        kind = type(adapter)
        tool_id = await self._tool_id(adapter)
        if isinstance(await adapter.assign(tool_id, self.ACCOUNT_A), Degradation):
            return
        await adapter.assign(tool_id, self.ACCOUNT_A)
        try:
            await adapter.assign(tool_id, self.ACCOUNT_B)
        except SEProjectToolClaimedError as error:
            self._require(
                kind, error.adapter_id == adapter.ID, f"assign refused with the adapter {error.adapter_id!r}."
            )
            self._require(kind, error.operation == "assign", f"assign refused with the operation {error.operation!r}.")
            text = str(error)
            self._require(
                kind,
                self.ACCOUNT_A.id in text or self.ACCOUNT_A.display_name in text,
                "assign refused without naming the claimant.",
            )
        else:
            self._fail(kind, "assign let a second account take an item that is claimed.")

    async def _check_file_issue_twice(self, adapter: ProjectToolAdapter) -> None:
        kind = type(adapter)
        arguments: Tuple[str, str, List[str], str, FiledIssueKind] = ("A bug", "Body", [], "abc", FiledIssueKind.BUG)
        first, second = await adapter.file_issue(*arguments), await adapter.file_issue(*arguments)
        if isinstance(first, Degradation) and isinstance(second, Degradation):
            return
        self._require(
            kind,
            not isinstance(first, Degradation) and not isinstance(second, Degradation),
            "file_issue degraded once and not twice.",
        )
        if not isinstance(first, Degradation) and not isinstance(second, Degradation):
            self._require(kind, first.tool_id == second.tool_id, "file_issue filed one fingerprint twice.")

    async def _check_degradations(self, adapter: ProjectToolAdapter) -> None:
        kind = type(adapter)
        tool_id = await self._tool_id(adapter)
        mapping = (
            adapter.mapping
            if adapter.mapping
            else ColumnMapping(
                backlog="Backlog",
                ready="Ready",
                planned="Planned",
                running="Running",
                in_review="In review",
                done="Done",
            )
        )
        calls: List[Tuple[str, Union[BaseModel, Sequence[BaseModel], Sequence[str], str, None], Optional[LinkKind]]] = [
            ("describe", adapter.describe(), None),
            ("check_access", await adapter.check_access(), None),
            ("ensure_project", await adapter.ensure_project(), None),
            ("columns", await adapter.columns(), None),
            ("check_columns", await adapter.check_columns(mapping), None),
            ("create_item", await self._create(adapter, "T9.03"), None),
            ("update_item", await adapter.update_item(tool_id, "A title", "A body", []), None),
            ("read_item", await adapter.read_item(tool_id), None),
            ("list_items", await adapter.list_items(), None),
            ("link", await adapter.link(LinkKind.PARENT, tool_id, tool_id), LinkKind.PARENT),
            ("link", await adapter.link(LinkKind.BLOCKED_BY, tool_id, tool_id), LinkKind.BLOCKED_BY),
            ("move_item", await adapter.move_item(tool_id, ColumnMapping.STATES[1]), None),
            ("ensure_milestone", await adapter.ensure_milestone("M1"), None),
            ("close_milestone", await adapter.close_milestone("M1"), None),
            ("ensure_labels", await adapter.ensure_labels(["a-label"]), None),
            ("assign", await adapter.assign(tool_id, self.ACCOUNT_A), None),
            ("unassign", await adapter.unassign(tool_id), None),
            ("find_account", await adapter.find_account("nobody"), None),
            ("remove_label", await adapter.remove_label(tool_id, "a-label"), None),
            ("file_issue", await adapter.file_issue("A bug", "Body", [], "xyz", FiledIssueKind.BUG), None),
            ("close_item", await adapter.close_item(tool_id), None),
            ("board_url", adapter.board_url(), None),
        ]
        for operation, result, link_kind in calls:
            if not isinstance(result, Degradation):
                continue
            self._require(
                kind, result.adapter == adapter.ID, f"{operation} degraded under the adapter {result.adapter!r}."
            )
            self._require(
                kind, result.operation == operation, f"{operation} degraded under the operation {result.operation!r}."
            )
            self._require(kind, bool(result.reason), f"{operation} degraded with no reason.")
            self._require(kind, bool(result.instead), f"{operation} degraded with no instead.")
            capability = self.CAPABILITY_OF.get(operation)
            if operation == "link" and link_kind != LinkKind.PARENT:
                capability = None
            if capability is not None:
                self._require(
                    kind,
                    not self._declares(adapter, capability),
                    f"{operation} degraded although {capability.name} is declared.",
                )
