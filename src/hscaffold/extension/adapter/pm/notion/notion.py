from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, FrozenSet, List, Optional, Tuple, Union

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.pm.notion.client.client import NotionClient
from hscaffold.extension.adapter.pm.notion.reader.reader import NotionReader
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.extension.adapter.pm.access.check.check import AccessCheck
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.enums import (
    BoardItemKind,
    FiledIssueKind,
    LinkKind,
    PmCapability,
    TicketState,
)
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolClaimedError,
    SEProjectToolColumnError,
    SEProjectToolRefusedError,
    SEProjectToolTransitionError,
)
from hscaffold.model.extension.adapter.pm.filed.issue.issue import FiledIssue
from hscaffold.model.extension.adapter.pm.item.link.link import ItemLink
from hscaffold.model.extension.adapter.pm.notion.page.page import NotionPage
from hscaffold.model.extension.adapter.pm.notion.user.user import NotionUser
from hscaffold.model.extension.adapter.pm.project.board.board import ProjectBoard
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount


class NotionAdapter(ProjectToolAdapter):
    """The Notion project-management adapter: the operations of I-T04-01 on one Notion database (REQ-T04-10).

    Attributes:
        ID (ClassVar[str]): The id of the adapter, ``notion``.
        DISPLAY_NAME (ClassVar[str]): The name shown to people.
        CAPABILITIES (ClassVar[FrozenSet[PmCapability]]): What Notion does natively.
        NEEDED (ClassVar[Tuple[str, ...]]): The capabilities of the integration the adapter needs.
        client (NotionClient): The client of the Notion API.
        reader (Optional[NotionReader]): The reader of the database and its pages, ``None`` until the schema is read.
        stale (bool): Whether the schema changed since the reader read it.
        logger (Logger): Logger of the adapter.

    Notes:
        - The database id is ``project-management.project``, and its schema is read once per instance, and
          again after a change of it.
        - **Notion does not expose the capabilities of an integration**, so ``check_access`` lists none as granted.
        - No error, log line or answer holds the token: the client alone reads it.
    """

    ID: ClassVar[str] = "notion"
    DISPLAY_NAME: ClassVar[str] = "Notion"
    CAPABILITIES: ClassVar[FrozenSet[PmCapability]] = frozenset(
        {
            PmCapability.ASSIGNEES,
            PmCapability.BLOCKED_BY_LINKS,
            PmCapability.LABELS,
            PmCapability.PARENT_LINKS,
            PmCapability.TRANSITIONS,
        }
    )
    NEEDED: ClassVar[Tuple[str, ...]] = ("read-content", "update-content", "insert-content", "read-user-information")

    def __init__(
        self,
        project: Optional[ProjectManagementConfig] = None,
        mapping: Optional[ColumnMapping] = None,
        client: Optional[NotionClient] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the adapter.

        Args:
            project (Optional[ProjectManagementConfig]): The project-management configuration.
            mapping (Optional[ColumnMapping]): The columns of the ticket states.
            client (Optional[NotionClient]): The client to use, a default one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__(project, mapping)
        self.client = client if client else NotionClient()
        self.reader: Optional[NotionReader] = None
        self.stale = False
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _database_id(self, operation: str) -> str:
        """Return the id of the database.

        Args:
            operation (str): The operation that needs it.

        Returns:
            str: The value of ``project-management.project``.

        Raises:
            SEProjectToolRefusedError: When the setting is missing.
        """
        if self.project is None or self.project.project is None:
            cause = "No Notion database is set in project-management.project."
            self.logger.error("%s failed %s: %s", self.ID, operation, cause)
            raise SEProjectToolRefusedError(
                self.ID, operation, cause, "Set project-management.project to the id of the database in harness.yaml."
            )
        return self.project.project

    def _title_filter(self, reader: NotionReader, condition: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
        """Build the filter of a title condition.

        Args:
            reader (NotionReader): The reader of the database.
            condition (Dict[str, JsonValue]): The condition, such as ``{"starts_with": "T4.14"}``.

        Returns:
            Dict[str, JsonValue]: The filter.
        """
        return {"property": reader.title_property, "title": condition}

    def _link_name(self, kind: LinkKind) -> str:
        """Return the relation property name of a link kind.

        Args:
            kind (LinkKind): The link kind.

        Returns:
            str: ``Parent`` or ``Blocked by``.
        """
        match kind:
            case LinkKind.PARENT:
                return NotionReader.PARENT_PROPERTY
            case LinkKind.BLOCKED_BY:
                return NotionReader.BLOCKED_BY_PROPERTY

    def _no_people(self, operation: str) -> Degradation:
        """Report that the database has no people property.

        Args:
            operation (str): The operation that degrades.

        Returns:
            Degradation: The degradation.
        """
        return self._degrade(
            operation,
            "The database has no people property.",
            "Add a people property to the database in Notion to keep assignees.",
        )

    def _no_labels(self, operation: str) -> Degradation:
        """Report that the database has no labels property.

        Args:
            operation (str): The operation that degrades.

        Returns:
            Degradation: The degradation.
        """
        return self._degrade(
            operation,
            "The database has no Labels property.",
            "Add a multi-select property named Labels to the database in Notion.",
        )

    def _match(self, user: NotionUser, wanted: str, handle: str) -> Optional[ToolAccount]:
        """Match a Notion user against a handle.

        Args:
            user (NotionUser): The user.
            wanted (str): The handle in case-folded form.
            handle (str): The handle as given.

        Returns:
            Optional[ToolAccount]: The account when the user is a person whose name, email or email local part is
                the handle, else ``None``.
        """
        names = [value.casefold() for value in (user.name, user.email) if value]
        if user.email:
            names.append(user.email.split("@")[0].casefold())
        if not user.person or wanted not in names:
            self.logger.debug("The user %s does not match the handle.", user.id)
            return None
        return ToolAccount(id=user.id, display_name=user.name if user.name else user.id, handle=handle)

    async def _reader(self, operation: str) -> NotionReader:
        """Return the reader of the database and its pages, its schema read once per instance.

        Args:
            operation (str): The operation that needs it.

        Returns:
            NotionReader: The reader.
        """
        if self.reader is None or self.stale:
            database_id = self._database_id(operation)
            self.reader = NotionReader(await self.client.database(operation, database_id), self.mapping)
            self.stale = False
            self.logger.debug("Read the schema of the database %s.", database_id)
        return self.reader

    async def _roadmap_ids(self, operation: str, reader: NotionReader, pages: List[NotionPage]) -> Dict[str, str]:
        """Resolve the page ids of some pages and of their relations to roadmap IDs.

        Args:
            operation (str): The operation that needs it.
            reader (NotionReader): The reader of the database.
            pages (List[NotionPage]): The pages.

        Returns:
            Dict[str, str]: The roadmap ID of each page id found, the related pages read one by one.
        """
        known: Dict[str, str] = {}
        for page in pages:
            roadmap_id = reader.roadmap_id_of(reader.title_of(page))
            if page.id is not None and roadmap_id is not None:
                known[page.id] = roadmap_id
        related = [page_id for page in pages for kind in LinkKind for page_id in reader.related_ids(page, kind)]
        for page_id in dict.fromkeys(related):
            if page_id not in known:
                roadmap_id = reader.roadmap_id_of(reader.title_of(await self.client.page(operation, page_id)))
                if roadmap_id is not None:
                    known[page_id] = roadmap_id
        self.logger.debug("Resolved %d roadmap IDs.", len(known))
        return known

    async def _item(self, operation: str, page: NotionPage) -> BoardItem:
        """Read a page as a board item, its relations given as roadmap IDs.

        Args:
            operation (str): The operation that needs it.
            page (NotionPage): The page.

        Returns:
            BoardItem: The item.
        """
        reader = await self._reader(operation)
        self.logger.debug("Reading a page as an item for %s.", operation)
        return reader.item(page, await self._roadmap_ids(operation, reader, [page]))

    async def _set_status(self, operation: str, tool_id: str, column: str) -> BoardItem:
        """Set the status of a page to a column.

        Args:
            operation (str): The operation that needs it.
            tool_id (str): The id of the page.
            column (str): The status to set.

        Returns:
            BoardItem: The item read from the answer.
        """
        self.logger.debug("Setting the status of %s to %s.", tool_id, column)
        page = await self.client.update_page(operation, tool_id, (await self._reader(operation)).status(column))
        return await self._item(operation, page)

    async def _create_issue(
        self, reader: NotionReader, title: str, body: str, labels: List[str], kind: FiledIssueKind
    ) -> NotionPage:
        """Create the page of a filed issue.

        Args:
            reader (NotionReader): The reader of the database.
            title (str): The title, fingerprint included.
            body (str): The body.
            labels (List[str]): The labels.
            kind (FiledIssueKind): The kind of issue, added as a label when the database has labels.

        Returns:
            NotionPage: The created page.
        """
        properties = [reader.title_value(title), *reader.labels(list(dict.fromkeys([*labels, kind.value])))]
        self.logger.debug("Creating the issue page %s.", title)
        return await self.client.create_page("file_issue", reader.tool_id, properties, reader.paragraphs(body))

    ############################
    # Publicly Exposed Methods #
    ############################

    def board_url(self) -> Optional[str]:
        """Return the address of the database.

        Returns:
            Optional[str]: The URL of the database, ``None`` before its schema is read.

        Notes:
            - It sends no request: it gives the address of the schema read last.
        """
        self.logger.debug("Giving the address of the database.")
        return self.reader.url if self.reader else None

    async def check_access(self) -> Union[AccessCheck, Degradation]:
        """Check the token against the bot user and the database.

        Returns:
            Union[AccessCheck, Degradation]: The bot account, no granted capability and the needed ones.

        Raises:
            SEProjectToolUnauthorizedError: When the token is missing or refused.
        """
        bot = await self.client.bot("check_access")
        await self._reader("check_access")
        account = ToolAccount(id=bot.id, display_name=bot.name if bot.name else bot.id) if bot else None
        self.logger.info("Checked the access of the Notion integration %s.", bot.name if bot else None)
        return AccessCheck(account=account, granted=[], needed=list(self.NEEDED))

    async def ensure_project(self) -> Union[ProjectBoard, Degradation]:
        """Find the database, never creating it.

        Returns:
            Union[ProjectBoard, Degradation]: The database as the board.

        Raises:
            SEProjectToolRefusedError: When the database is not found or not shared with the integration.
        """
        reader = await self._reader("ensure_project")
        self.logger.info("Found the database %s.", reader.tool_id)
        return ProjectBoard(tool_id=reader.tool_id, name=reader.name if reader.name else reader.tool_id, url=reader.url)

    async def columns(self) -> Union[List[str], Degradation]:
        """List the status options in order.

        Returns:
            Union[List[str], Degradation]: The options, a degradation when there is no status property.
        """
        reader = await self._reader("columns")
        self.logger.debug("The database has %d statuses.", len(reader.status_options))
        if reader.status_property is None:
            return self._degrade(
                "columns",
                "The database has no status property.",
                "Add a status property to the database in Notion.",
            )
        return list(reader.status_options)

    async def check_columns(self, mapping: ColumnMapping) -> List[TicketState]:
        """Find the states whose status is missing, each logged at ``WARNING`` by the schema.

        Args:
            mapping (ColumnMapping): The columns of the ticket states.

        Returns:
            List[TicketState]: The states whose status is missing.
        """
        return (await self._reader("check_columns")).missing_statuses(mapping)

    async def create_item(
        self, kind: BoardItemKind, roadmap_id: str, title: str, body: str, labels: List[str], milestone: Optional[str]
    ) -> Union[BoardItem, Degradation]:
        """Create one page, unless one whose title starts with the roadmap ID exists.

        Args:
            kind (BoardItemKind): The kind of item.
            roadmap_id (str): The roadmap ID.
            title (str): The title.
            body (str): The body.
            labels (List[str]): The labels.
            milestone (Optional[str]): Ignored, as Notion has no milestones.

        Returns:
            Union[BoardItem, Degradation]: The item, the existing one when there is one.
        """
        reader = await self._reader("create_item")
        criteria = self._title_filter(reader, {"starts_with": roadmap_id})
        for page in await self.client.query("create_item", self._database_id("create_item"), criteria):
            if reader.roadmap_id_of(reader.title_of(page)) == roadmap_id:
                self.logger.debug("The page of %s exists already.", roadmap_id)
                return await self._item("create_item", page)
        if milestone is not None:
            self.logger.debug("The milestone %s is ignored: Notion has no milestones.", milestone)
        if kind == BoardItemKind.PHASE and reader.kind_property is None:
            self.logger.info("The phase %s is kept by its ID, as the database has no Kind property.", roadmap_id)
        properties = reader.properties(kind, reader.page_title(roadmap_id, title), labels)
        if self.mapping is not None and self.mapping.backlog in reader.status_options:
            properties.extend(reader.status(self.mapping.backlog))
        created = await self.client.create_page("create_item", reader.tool_id, properties, reader.paragraphs(body))
        self.logger.info("Created the page of %s.", roadmap_id)
        return await self._item("create_item", created)

    async def update_item(
        self, tool_id: str, title: str, body: str, labels: List[str]
    ) -> Union[BoardItem, Degradation]:
        """Update the title and the labels of one page, never its assignee, status or body.

        Args:
            tool_id (str): The id of the page.
            title (str): The title.
            body (str): Ignored, as the body is never changed.
            labels (List[str]): The labels to add to the existing ones.

        Returns:
            Union[BoardItem, Degradation]: The item.
        """
        reader = await self._reader("update_item")
        current = await self._item("update_item", await self.client.page("update_item", tool_id))
        kept = [*current.labels, *(label for label in labels if label not in current.labels)]
        properties = [reader.title_value(reader.page_title(current.roadmap_id, title)), *reader.labels(kept)]
        updated = await self.client.update_page("update_item", tool_id, properties)
        self.logger.info("Updated the page of %s.", current.roadmap_id)
        return await self._item("update_item", updated)

    async def read_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        """Read one page.

        Args:
            tool_id (str): The id of the page.

        Returns:
            Union[BoardItem, Degradation]: The item, its relations given as roadmap IDs.

        Raises:
            SEProjectToolRefusedError: When the page is not found.
        """
        return await self._item("read_item", await self.client.page("read_item", tool_id))

    async def list_items(self) -> List[BoardItem]:
        """List the pages of the database that hold a roadmap ID.

        Returns:
            List[BoardItem]: The items, the filed issues left out.

        Raises:
            SEProjectToolUnreachableError: When Notion cannot be reached.
        """
        reader = await self._reader("list_items")
        pages = [
            page
            for page in await self.client.query("list_items", self._database_id("list_items"))
            if reader.roadmap_id_of(reader.title_of(page)) is not None
        ]
        known = await self._roadmap_ids("list_items", reader, pages)
        self.logger.debug("Listed %d items.", len(pages))
        return [reader.item(page, known) for page in pages]

    async def link(self, kind: LinkKind, from_id: str, to_id: str) -> Union[ItemLink, Degradation]:
        """Link two pages through a relation property.

        Args:
            kind (LinkKind): The kind of link.
            from_id (str): The id of the page the link starts from.
            to_id (str): The id of the page the link points to.

        Returns:
            Union[ItemLink, Degradation]: The link, a degradation when the relation property is missing.
        """
        name = (await self._reader("link")).relation_property(kind)
        if name is None:
            return self._degrade(
                "link",
                f"The database has no {self._link_name(kind)} relation property.",
                "Add the relation property by hand, or call add_relation_properties once you confirm.",
            )
        reader = await self._reader("link")
        existing = reader.related_ids(await self.client.page("link", from_id), kind)
        if to_id not in existing:
            await self.client.update_page("link", from_id, reader.relation(kind, [*existing, to_id]))
        self.logger.info("Linked %s to %s through %s.", from_id, to_id, name)
        return ItemLink(kind=kind, from_id=from_id, to_id=to_id, tool_link=name, exact=True)

    async def move_item(self, tool_id: str, state: TicketState) -> Union[BoardItem, Degradation]:
        """Move one page to the status of a state, keeping the assignee.

        Args:
            tool_id (str): The id of the page.
            state (TicketState): The state to move to.

        Returns:
            Union[BoardItem, Degradation]: The item read from the answer.

        Raises:
            SEProjectToolColumnError: When there is no mapping or the status does not exist.
            SEProjectToolTransitionError: When the workflow of the database forbids the move.
        """
        if self.mapping is None:
            cause = "The adapter has no column mapping."
            self.logger.error("%s failed %s: %s", self.ID, "move_item", cause)
            raise SEProjectToolColumnError(self.ID, "move_item", cause, "Set the board columns in harness.yaml.")
        reader = await self._reader("move_item")
        column = self.mapping.column_for(state)
        if column not in reader.status_options:
            cause = f"The status {column!r} of the state {state.value} does not exist."
            self.logger.error("%s failed %s: %s", self.ID, "move_item", cause)
            raise SEProjectToolColumnError(
                self.ID,
                "move_item",
                cause,
                "Add the status to the database in Notion, or map the state to another status.",
            )
        before = (await self._item("move_item", await self.client.page("move_item", tool_id))).column
        current = self.mapping.column_for(before) if before is not None else "unknown"
        try:
            item = await self._set_status("move_item", tool_id, column)
        except SEProjectToolRefusedError as error:
            cause = f"Notion refuses the move from {current!r} to {column!r}."
            self.logger.error("%s failed %s: %s", self.ID, "move_item", cause)
            raise SEProjectToolTransitionError(
                self.ID,
                "move_item",
                cause,
                f"Move the page to one of the allowed statuses: {', '.join(reader.status_options)}.",
            ) from error
        self.logger.info("Moved %s from %s to %s.", tool_id, current, column)
        return item

    async def close_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        """Close one page by setting its status to the done column, keeping the assignee.

        Args:
            tool_id (str): The id of the page.

        Returns:
            Union[BoardItem, Degradation]: The item, closed.

        Raises:
            SEProjectToolRefusedError: When there is no mapping or the done status is missing.
        """
        reader = await self._reader("close_item")
        if self.mapping is None or self.mapping.done not in reader.status_options:
            cause = "The done status does not exist in the database."
            self.logger.error("%s failed %s: %s", self.ID, "close_item", cause)
            raise SEProjectToolRefusedError(
                self.ID,
                "close_item",
                cause,
                "Add the done status to the database in Notion, or set the done column in harness.yaml.",
            )
        item = await self._set_status("close_item", tool_id, self.mapping.done)
        self.logger.info("Closed %s.", tool_id)
        return item

    async def ensure_milestone(self, name: str) -> Optional[Degradation]:
        """Report that Notion has no milestones.

        Args:
            name (str): The name of the milestone.

        Returns:
            Optional[Degradation]: Always a degradation.
        """
        return self._degrade(
            "ensure_milestone",
            f"Notion has no milestones, so {name} is not created.",
            "Keep the milestone in the roadmap files.",
        )

    async def close_milestone(self, name: str) -> Optional[Degradation]:
        """Report that Notion has no milestones.

        Args:
            name (str): The name of the milestone.

        Returns:
            Optional[Degradation]: Always a degradation.
        """
        return self._degrade(
            "close_milestone",
            f"Notion has no milestones, so {name} is not closed.",
            "Keep the milestone in the roadmap files.",
        )

    async def ensure_labels(self, labels: List[str]) -> Optional[Degradation]:
        """Add the missing options to the Labels property, and nothing else.

        Args:
            labels (List[str]): The labels.

        Returns:
            Optional[Degradation]: ``None`` when done, a degradation without a Labels property.
        """
        reader = await self._reader("ensure_labels")
        if reader.labels_property is None:
            return self._no_labels("ensure_labels")
        missing = [label for label in dict.fromkeys(labels) if label not in reader.label_options]
        if not missing:
            self.logger.debug("Every label exists already.")
            return None
        await self.client.set_options(
            "ensure_labels", reader.tool_id, reader.labels_property, [*reader.label_options, *missing]
        )
        self.stale = True
        self.logger.info("Added %d labels to the database.", len(missing))
        return None

    async def assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]:
        """Assign one page to an account, refusing a page another account holds.

        Args:
            tool_id (str): The id of the page.
            account (ToolAccount): The account to assign.

        Returns:
            Union[BoardItem, Degradation]: The item, the same one when the account holds it already.

        Raises:
            SEProjectToolClaimedError: When another account holds the page.
        """
        reader = await self._reader("assign")
        if reader.people_property is None:
            return self._no_people("assign")
        page = await self.client.page("assign", tool_id)
        holder = (await self._item("assign", page)).assignee
        if holder is not None and holder.id != account.id:
            cause = f"The page is assigned to {holder.display_name} ({holder.id})."
            self.logger.error("%s failed %s: %s", self.ID, "assign", cause)
            raise SEProjectToolClaimedError(
                self.ID, "assign", cause, "Ask the holder to release it, or work on another item."
            )
        if holder is not None:
            self.logger.debug("The page %s is assigned to the account already.", tool_id)
            return await self._item("assign", page)
        updated = await self.client.update_page("assign", tool_id, reader.people([account.id]))
        self.logger.info("Assigned %s to %s.", tool_id, account.display_name)
        return await self._item("assign", updated)

    async def unassign(self, tool_id: str) -> Optional[Degradation]:
        """Remove the assignee of one page.

        Args:
            tool_id (str): The id of the page.

        Returns:
            Optional[Degradation]: ``None`` when done, a degradation without a people property.
        """
        if (await self._reader("unassign")).people_property is None:
            return self._no_people("unassign")
        await self.client.update_page("unassign", tool_id, (await self._reader("unassign")).people([]))
        self.logger.info("Removed the assignee of %s.", tool_id)
        return None

    async def find_account(self, handle: str) -> Optional[ToolAccount]:
        """Find the person whose name, email or email local part is the handle.

        Args:
            handle (str): The handle, compared without case.

        Returns:
            Optional[ToolAccount]: The account, ``None`` when no person matches.
        """
        wanted = handle.casefold()
        async for user in self.client.users("find_account"):
            account = self._match(user, wanted, handle)
            if account is not None:
                self.logger.debug("Found the account of %s.", handle)
                return account
        self.logger.warning("No Notion user matches the handle %s.", handle)
        return None

    async def remove_label(self, tool_id: str, label: str) -> Optional[Degradation]:
        """Remove one label from one page.

        Args:
            tool_id (str): The id of the page.
            label (str): The label to remove.

        Returns:
            Optional[Degradation]: ``None`` when done, a degradation without a Labels property.
        """
        if (await self._reader("remove_label")).labels_property is None:
            return self._no_labels("remove_label")
        current = (await self._item("remove_label", await self.client.page("remove_label", tool_id))).labels
        if label not in current:
            self.logger.debug("The page %s has no label %s.", tool_id, label)
            return None
        await self.client.update_page(
            "remove_label",
            tool_id,
            (await self._reader("remove_label")).labels([name for name in current if name != label]),
        )
        self.logger.info("Removed the label %s from %s.", label, tool_id)
        return None

    async def file_issue(
        self, title: str, body: str, labels: List[str], fingerprint: str, kind: FiledIssueKind
    ) -> Union[FiledIssue, Degradation]:
        """File one page for a fingerprint, once.

        Args:
            title (str): The title.
            body (str): The body.
            labels (List[str]): The labels.
            fingerprint (str): The fingerprint of the issue.
            kind (FiledIssueKind): The kind of issue.

        Returns:
            Union[FiledIssue, Degradation]: The issue, the existing one when the fingerprint was filed.

        Raises:
            SEProjectToolRefusedError: When Notion answers with a page that has no id.
        """
        reader = await self._reader("file_issue")
        criteria = self._title_filter(reader, {"contains": f"[{fingerprint}]"})
        found = await self.client.query("file_issue", self._database_id("file_issue"), criteria)
        page = found[0] if found else await self._create_issue(reader, f"{title} [{fingerprint}]", body, labels, kind)
        tool_id = page.id
        if tool_id is None:
            cause = "Notion answered with a page that has no id."
            self.logger.error("%s failed %s: %s", self.ID, "file_issue", cause)
            raise SEProjectToolRefusedError(self.ID, "file_issue", cause, "Try again, and report it if it persists.")
        self.logger.info("Filed the issue %s as %s.", fingerprint, tool_id)
        return FiledIssue(tool_id=tool_id, url=page.url, fingerprint=fingerprint, kind=kind)

    async def add_relation_properties(self) -> List[str]:
        """Add the relation properties the database lacks, once the person confirmed.

        Returns:
            List[str]: The names added, empty when none was missing.
        """
        reader = await self._reader("add_relation_properties")
        missing = reader.missing_relations()
        if not missing:
            self.logger.debug("Both relation properties exist already.")
            return []
        await self.client.add_relations("add_relation_properties", reader.tool_id, missing)
        self.stale = True
        await self._reader("add_relation_properties")
        self.logger.info("Added the relation properties %s.", missing)
        return missing
