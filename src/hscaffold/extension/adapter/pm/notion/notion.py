from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, FrozenSet, List, Optional, Tuple, Union
from urllib.parse import quote

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.pm.notion.client.client import NotionClient
from hscaffold.extension.adapter.pm.notion.reader.database.database import NotionDatabase
from hscaffold.extension.adapter.pm.notion.reader.reader import NotionPage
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
from hscaffold.model.extension.adapter.pm.project.board.board import ProjectBoard
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount


class NotionAdapter(ProjectToolAdapter):
    """The Notion project-management adapter: the operations of I-T04-01 on one Notion database (REQ-T04-10).

    Attributes:
        ID (ClassVar[str]): The id of the adapter, ``notion``.
        DISPLAY_NAME (ClassVar[str]): The name shown to people.
        CAPABILITIES (ClassVar[FrozenSet[PmCapability]]): What Notion does natively.
        NEEDED (ClassVar[Tuple[str, ...]]): The capabilities of the integration the adapter needs.
        PAGE_PATH (ClassVar[str]): The path of one page, to format with its id.
        client (NotionClient): The client of the Notion API.
        database (Optional[NotionDatabase]): The schema of the database, ``None`` until first read.
        logger (Logger): Logger of the adapter.

    Notes:
        - The database id is ``project-management.project``, and its schema is read once per instance.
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
    PAGE_PATH: ClassVar[str] = "/v1/pages/{}"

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
        self.database: Optional[NotionDatabase] = None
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

    def _schema(self, operation: str) -> NotionDatabase:
        """Return the schema of the database, read once per instance.

        Args:
            operation (str): The operation that needs it.

        Returns:
            NotionDatabase: The schema.
        """
        if self.database is None:
            database_id = self._database_id(operation)
            self.database = NotionDatabase(self.client.get(operation, f"/v1/databases/{quote(database_id, safe='')}"))
            self.logger.debug("Read the schema of the database %s.", database_id)
        return self.database

    def _pages(self, operation: str) -> NotionPage:
        """Return the translation of the pages of the database.

        Args:
            operation (str): The operation that needs it.

        Returns:
            NotionPage: The translation, on the cached schema and the mapping.
        """
        return NotionPage(self._schema(operation), self.mapping)

    def _entries(self, value: JsonValue) -> List[Dict[str, JsonValue]]:
        """Return the objects of a JSON list.

        Args:
            value (JsonValue): The JSON value.

        Returns:
            List[Dict[str, JsonValue]]: The objects, empty when the value is not a list.
        """
        if not isinstance(value, list):
            self.logger.debug("The value is not a list.")
            return []
        return [entry for entry in value if isinstance(entry, dict)]

    def _text(self, payload: Dict[str, JsonValue], key: str) -> Optional[str]:
        """Return a string of a payload.

        Args:
            payload (Dict[str, JsonValue]): The JSON object.
            key (str): The key of the string.

        Returns:
            Optional[str]: The string, ``None`` when it is missing.
        """
        value = payload.get(key)
        self.logger.debug("Read the key %s of a payload.", key)
        return value if isinstance(value, str) else None

    def _title_property(self, schema: NotionDatabase, title: str) -> Dict[str, JsonValue]:
        """Build the title property of a page.

        Args:
            schema (NotionDatabase): The schema of the database.
            title (str): The title.

        Returns:
            Dict[str, JsonValue]: The title property.
        """
        content: List[JsonValue] = [{"type": "text", "text": {"content": title}}]
        self.logger.debug("Built the title property %s.", schema.title_property)
        return {schema.title_property: {"title": content}}

    def _query(self, operation: str, criteria: Optional[Dict[str, JsonValue]] = None) -> List[Dict[str, JsonValue]]:
        """Query the database, following the cursor of every page of results.

        Args:
            operation (str): The operation that needs it.
            criteria (Optional[Dict[str, JsonValue]]): The ``filter`` of the query, none for every page.

        Returns:
            List[Dict[str, JsonValue]]: The pages in order.
        """
        path = f"/v1/databases/{quote(self._database_id(operation), safe='')}/query"
        pages: List[Dict[str, JsonValue]] = []
        cursor: Optional[str] = None
        while True:
            body: Dict[str, JsonValue] = {}
            if criteria is not None:
                body["filter"] = criteria
            if cursor is not None:
                body["start_cursor"] = cursor
            answer = self.client.post(operation, path, body)
            pages.extend(self._entries(answer.get("results")))
            cursor = self._text(answer, "next_cursor")
            if answer.get("has_more") is not True or cursor is None:
                break
        self.logger.debug("The query of %s found %d pages.", operation, len(pages))
        return pages

    def _title_filter(self, schema: NotionDatabase, condition: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
        """Build the filter of a title condition.

        Args:
            schema (NotionDatabase): The schema of the database.
            condition (Dict[str, JsonValue]): The condition, such as ``{"starts_with": "T4.14"}``.

        Returns:
            Dict[str, JsonValue]: The filter.
        """
        return {"property": schema.title_property, "title": condition}

    def _read_page(self, operation: str, tool_id: str) -> Dict[str, JsonValue]:
        """Read one page.

        Args:
            operation (str): The operation that needs it.
            tool_id (str): The id of the page.

        Returns:
            Dict[str, JsonValue]: The JSON of the page.
        """
        return self.client.get(operation, self.PAGE_PATH.format(tool_id))

    def _patch_page(self, operation: str, tool_id: str, properties: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
        """Patch the properties of one page.

        Args:
            operation (str): The operation that needs it.
            tool_id (str): The id of the page.
            properties (Dict[str, JsonValue]): The properties to set.

        Returns:
            Dict[str, JsonValue]: The JSON of the page after the patch.
        """
        self.logger.debug("Patching %d properties of the page %s.", len(properties), tool_id)
        return self.client.patch(operation, self.PAGE_PATH.format(tool_id), {"properties": properties})

    def _roadmap_ids(self, operation: str, pages: NotionPage, payloads: List[Dict[str, JsonValue]]) -> Dict[str, str]:
        """Resolve the page ids of some pages and of their relations to roadmap IDs.

        Args:
            operation (str): The operation that needs it.
            pages (NotionPage): The translation of the pages.
            payloads (List[Dict[str, JsonValue]]): The pages.

        Returns:
            Dict[str, str]: The roadmap ID of each page id found, the related pages read one by one.
        """
        known: Dict[str, str] = {}
        for payload in payloads:
            page_id = self._text(payload, "id")
            roadmap_id = pages.roadmap_id_of(pages.title_of(payload))
            if page_id is not None and roadmap_id is not None:
                known[page_id] = roadmap_id
        related = [page_id for payload in payloads for kind in LinkKind for page_id in pages.related_ids(payload, kind)]
        for page_id in dict.fromkeys(related):
            if page_id not in known:
                roadmap_id = pages.roadmap_id_of(pages.title_of(self._read_page(operation, page_id)))
                if roadmap_id is not None:
                    known[page_id] = roadmap_id
        self.logger.debug("Resolved %d roadmap IDs.", len(known))
        return known

    def _item(self, operation: str, payload: Dict[str, JsonValue]) -> BoardItem:
        """Read a page as a board item, its relations given as roadmap IDs.

        Args:
            operation (str): The operation that needs it.
            payload (Dict[str, JsonValue]): The JSON of the page.

        Returns:
            BoardItem: The item.
        """
        pages = self._pages(operation)
        self.logger.debug("Reading a page as an item for %s.", operation)
        return pages.item(payload, self._roadmap_ids(operation, pages, [payload]))

    def _link_name(self, kind: LinkKind) -> str:
        """Return the relation property name of a link kind.

        Args:
            kind (LinkKind): The link kind.

        Returns:
            str: ``Parent`` or ``Blocked by``.
        """
        match kind:
            case LinkKind.PARENT:
                return NotionDatabase.PARENT_PROPERTY
            case LinkKind.BLOCKED_BY:
                return NotionDatabase.BLOCKED_BY_PROPERTY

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

    def _set_status(self, operation: str, tool_id: str, column: str) -> BoardItem:
        """Set the status of a page to a column.

        Args:
            operation (str): The operation that needs it.
            tool_id (str): The id of the page.
            column (str): The status to set.

        Returns:
            BoardItem: The item read from the answer.
        """
        self.logger.debug("Setting the status of %s to %s.", tool_id, column)
        answer = self._patch_page(operation, tool_id, self._pages(operation).status(column))
        return self._item(operation, answer)

    def _match(self, user: Dict[str, JsonValue], wanted: str, handle: str) -> Optional[ToolAccount]:
        """Match a Notion user against a handle.

        Args:
            user (Dict[str, JsonValue]): The JSON of the user.
            wanted (str): The handle in case-folded form.
            handle (str): The handle as given.

        Returns:
            Optional[ToolAccount]: The account when the user is a person whose name, email or email local part is
                the handle, else ``None``.
        """
        account_id = self._text(user, "id")
        name = self._text(user, "name")
        details = user.get("person")
        email = self._text(details, "email") if isinstance(details, dict) else None
        names = [value.casefold() for value in (name, email) if value]
        if email:
            names.append(email.split("@")[0].casefold())
        if user.get("type") != "person" or account_id is None or wanted not in names:
            self.logger.debug("The user %s does not match the handle.", account_id)
            return None
        return ToolAccount(id=account_id, display_name=name if name else account_id, handle=handle)

    def _create_issue(
        self, schema: NotionDatabase, pages: NotionPage, title: str, body: str, labels: List[str], kind: FiledIssueKind
    ) -> Dict[str, JsonValue]:
        """Create the page of a filed issue.

        Args:
            schema (NotionDatabase): The schema of the database.
            pages (NotionPage): The translation of the pages.
            title (str): The title, fingerprint included.
            body (str): The body.
            labels (List[str]): The labels.
            kind (FiledIssueKind): The kind of issue, added as a label when the database has labels.

        Returns:
            Dict[str, JsonValue]: The JSON of the created page.
        """
        properties = self._title_property(schema, title)
        properties.update(pages.labels(list(dict.fromkeys([*labels, kind.value]))))
        children: List[JsonValue] = list(pages.paragraphs(body))
        self.logger.debug("Creating the issue page %s.", title)
        return self.client.post(
            "file_issue",
            "/v1/pages",
            {"parent": {"database_id": schema.tool_id}, "properties": properties, "children": children},
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def check_access(self) -> Union[AccessCheck, Degradation]:
        """Check the token against the bot user and the database.

        Returns:
            Union[AccessCheck, Degradation]: The bot account, no granted capability and the needed ones.

        Raises:
            SEProjectToolUnauthorizedError: When the token is missing or refused.
        """
        bot = self.client.get("check_access", "/v1/users/me")
        self._schema("check_access")
        account_id = self._text(bot, "id")
        name = self._text(bot, "name")
        account = ToolAccount(id=account_id, display_name=name if name else account_id) if account_id else None
        self.logger.info("Checked the access of the Notion integration %s.", name)
        return AccessCheck(account=account, granted=[], needed=list(self.NEEDED))

    def ensure_project(self) -> Union[ProjectBoard, Degradation]:
        """Find the database, never creating it.

        Returns:
            Union[ProjectBoard, Degradation]: The database as the board.

        Raises:
            SEProjectToolRefusedError: When the database is not found or not shared with the integration.
        """
        schema = self._schema("ensure_project")
        self.logger.info("Found the database %s.", schema.tool_id)
        return ProjectBoard(tool_id=schema.tool_id, name=schema.name if schema.name else schema.tool_id, url=schema.url)

    def columns(self) -> Union[List[str], Degradation]:
        """List the status options in order.

        Returns:
            Union[List[str], Degradation]: The options, a degradation when there is no status property.
        """
        schema = self._schema("columns")
        self.logger.debug("The database has %d statuses.", len(schema.status_options))
        if schema.status_property is None:
            return self._degrade(
                "columns",
                "The database has no status property.",
                "Add a status property to the database in Notion.",
            )
        return list(schema.status_options)

    def check_columns(self, mapping: ColumnMapping) -> List[TicketState]:
        """Find the states whose status is missing, each logged at ``WARNING`` by the schema.

        Args:
            mapping (ColumnMapping): The columns of the ticket states.

        Returns:
            List[TicketState]: The states whose status is missing.
        """
        return self._schema("check_columns").missing_statuses(mapping)

    def create_item(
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
        schema = self._schema("create_item")
        pages = self._pages("create_item")
        criteria = self._title_filter(schema, {"starts_with": roadmap_id})
        for payload in self._query("create_item", criteria):
            if pages.roadmap_id_of(pages.title_of(payload)) == roadmap_id:
                self.logger.debug("The page of %s exists already.", roadmap_id)
                return self._item("create_item", payload)
        if milestone is not None:
            self.logger.debug("The milestone %s is ignored: Notion has no milestones.", milestone)
        if kind == BoardItemKind.PHASE and schema.kind_property is None:
            self.logger.info("The phase %s is kept by its ID, as the database has no Kind property.", roadmap_id)
        properties = pages.properties(kind, pages.page_title(roadmap_id, title), labels)
        if self.mapping is not None and self.mapping.backlog in schema.status_options:
            properties.update(pages.status(self.mapping.backlog))
        children: List[JsonValue] = list(pages.paragraphs(body))
        answer = self.client.post(
            "create_item",
            "/v1/pages",
            {"parent": {"database_id": schema.tool_id}, "properties": properties, "children": children},
        )
        self.logger.info("Created the page of %s.", roadmap_id)
        return self._item("create_item", answer)

    def update_item(self, tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation]:
        """Update the title and the labels of one page, never its assignee, status or body.

        Args:
            tool_id (str): The id of the page.
            title (str): The title.
            body (str): Ignored, as the body is never changed.
            labels (List[str]): The labels to add to the existing ones.

        Returns:
            Union[BoardItem, Degradation]: The item.
        """
        schema = self._schema("update_item")
        pages = self._pages("update_item")
        current = self._item("update_item", self._read_page("update_item", tool_id))
        properties = self._title_property(schema, pages.page_title(current.roadmap_id, title))
        properties.update(pages.labels([*current.labels, *(label for label in labels if label not in current.labels)]))
        answer = self._patch_page("update_item", tool_id, properties)
        self.logger.info("Updated the page of %s.", current.roadmap_id)
        return self._item("update_item", answer)

    def read_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        """Read one page.

        Args:
            tool_id (str): The id of the page.

        Returns:
            Union[BoardItem, Degradation]: The item, its relations given as roadmap IDs.

        Raises:
            SEProjectToolRefusedError: When the page is not found.
        """
        return self._item("read_item", self._read_page("read_item", tool_id))

    def list_items(self) -> List[BoardItem]:
        """List the pages of the database that hold a roadmap ID.

        Returns:
            List[BoardItem]: The items, the filed issues left out.

        Raises:
            SEProjectToolUnreachableError: When Notion cannot be reached.
        """
        pages = self._pages("list_items")
        payloads = [
            payload for payload in self._query("list_items") if pages.roadmap_id_of(pages.title_of(payload)) is not None
        ]
        known = self._roadmap_ids("list_items", pages, payloads)
        self.logger.debug("Listed %d items.", len(payloads))
        return [pages.item(payload, known) for payload in payloads]

    def link(self, kind: LinkKind, from_id: str, to_id: str) -> Union[ItemLink, Degradation]:
        """Link two pages through a relation property.

        Args:
            kind (LinkKind): The kind of link.
            from_id (str): The id of the page the link starts from.
            to_id (str): The id of the page the link points to.

        Returns:
            Union[ItemLink, Degradation]: The link, a degradation when the relation property is missing.
        """
        name = self._schema("link").relation_property(kind)
        if name is None:
            return self._degrade(
                "link",
                f"The database has no {self._link_name(kind)} relation property.",
                "Add the relation property by hand, or call add_relation_properties once you confirm.",
            )
        pages = self._pages("link")
        existing = pages.related_ids(self._read_page("link", from_id), kind)
        if to_id not in existing:
            self._patch_page("link", from_id, pages.relation(kind, [*existing, to_id]))
        self.logger.info("Linked %s to %s through %s.", from_id, to_id, name)
        return ItemLink(kind=kind, from_id=from_id, to_id=to_id, tool_link=name, exact=True)

    def move_item(self, tool_id: str, state: TicketState) -> Union[BoardItem, Degradation]:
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
        schema = self._schema("move_item")
        column = self.mapping.column_for(state)
        if column not in schema.status_options:
            cause = f"The status {column!r} of the state {state.value} does not exist."
            self.logger.error("%s failed %s: %s", self.ID, "move_item", cause)
            raise SEProjectToolColumnError(
                self.ID,
                "move_item",
                cause,
                "Add the status to the database in Notion, or map the state to another status.",
            )
        before = self._item("move_item", self._read_page("move_item", tool_id)).column
        current = self.mapping.column_for(before) if before is not None else "unknown"
        try:
            item = self._set_status("move_item", tool_id, column)
        except SEProjectToolRefusedError as error:
            cause = f"Notion refuses the move from {current!r} to {column!r}."
            self.logger.error("%s failed %s: %s", self.ID, "move_item", cause)
            raise SEProjectToolTransitionError(
                self.ID,
                "move_item",
                cause,
                f"Move the page to one of the allowed statuses: {', '.join(schema.status_options)}.",
            ) from error
        self.logger.info("Moved %s from %s to %s.", tool_id, current, column)
        return item

    def close_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        """Close one page by setting its status to the done column, keeping the assignee.

        Args:
            tool_id (str): The id of the page.

        Returns:
            Union[BoardItem, Degradation]: The item, closed.

        Raises:
            SEProjectToolRefusedError: When there is no mapping or the done status is missing.
        """
        schema = self._schema("close_item")
        if self.mapping is None or self.mapping.done not in schema.status_options:
            cause = "The done status does not exist in the database."
            self.logger.error("%s failed %s: %s", self.ID, "close_item", cause)
            raise SEProjectToolRefusedError(
                self.ID,
                "close_item",
                cause,
                "Add the done status to the database in Notion, or set the done column in harness.yaml.",
            )
        item = self._set_status("close_item", tool_id, self.mapping.done)
        self.logger.info("Closed %s.", tool_id)
        return item

    def ensure_milestone(self, name: str) -> Optional[Degradation]:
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

    def close_milestone(self, name: str) -> Optional[Degradation]:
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

    def ensure_labels(self, labels: List[str]) -> Optional[Degradation]:
        """Add the missing options to the Labels property, and nothing else.

        Args:
            labels (List[str]): The labels.

        Returns:
            Optional[Degradation]: ``None`` when done, a degradation without a Labels property.
        """
        schema = self._schema("ensure_labels")
        if schema.labels_property is None:
            return self._no_labels("ensure_labels")
        missing = [label for label in dict.fromkeys(labels) if label not in schema.label_options]
        if not missing:
            self.logger.debug("Every label exists already.")
            return None
        options: List[JsonValue] = [{"name": name} for name in [*schema.label_options, *missing]]
        self.client.patch(
            "ensure_labels",
            f"/v1/databases/{schema.tool_id}",
            {"properties": {schema.labels_property: {"multi_select": {"options": options}}}},
        )
        self.database = None
        self.logger.info("Added %d labels to the database.", len(missing))
        return None

    def assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]:
        """Assign one page to an account, refusing a page another account holds.

        Args:
            tool_id (str): The id of the page.
            account (ToolAccount): The account to assign.

        Returns:
            Union[BoardItem, Degradation]: The item, the same one when the account holds it already.

        Raises:
            SEProjectToolClaimedError: When another account holds the page.
        """
        pages = self._pages("assign")
        if self._schema("assign").people_property is None:
            return self._no_people("assign")
        payload = self._read_page("assign", tool_id)
        holder = self._item("assign", payload).assignee
        if holder is not None and holder.id != account.id:
            cause = f"The page is assigned to {holder.display_name} ({holder.id})."
            self.logger.error("%s failed %s: %s", self.ID, "assign", cause)
            raise SEProjectToolClaimedError(
                self.ID, "assign", cause, "Ask the holder to release it, or work on another item."
            )
        if holder is not None:
            self.logger.debug("The page %s is assigned to the account already.", tool_id)
            return self._item("assign", payload)
        answer = self._patch_page("assign", tool_id, pages.people([account.id]))
        self.logger.info("Assigned %s to %s.", tool_id, account.display_name)
        return self._item("assign", answer)

    def unassign(self, tool_id: str) -> Optional[Degradation]:
        """Remove the assignee of one page.

        Args:
            tool_id (str): The id of the page.

        Returns:
            Optional[Degradation]: ``None`` when done, a degradation without a people property.
        """
        if self._schema("unassign").people_property is None:
            return self._no_people("unassign")
        self._patch_page("unassign", tool_id, self._pages("unassign").people([]))
        self.logger.info("Removed the assignee of %s.", tool_id)
        return None

    def find_account(self, handle: str) -> Optional[ToolAccount]:
        """Find the person whose name, email or email local part is the handle.

        Args:
            handle (str): The handle, compared without case.

        Returns:
            Optional[ToolAccount]: The account, ``None`` when no person matches.
        """
        wanted = handle.casefold()
        path = "/v1/users"
        while True:
            answer = self.client.get("find_account", path)
            for user in self._entries(answer.get("results")):
                account = self._match(user, wanted, handle)
                if account is not None:
                    self.logger.debug("Found the account of %s.", handle)
                    return account
            cursor = self._text(answer, "next_cursor")
            if answer.get("has_more") is not True or cursor is None:
                break
            path = f"/v1/users?start_cursor={cursor}"
        self.logger.warning("No Notion user matches the handle %s.", handle)
        return None

    def remove_label(self, tool_id: str, label: str) -> Optional[Degradation]:
        """Remove one label from one page.

        Args:
            tool_id (str): The id of the page.
            label (str): The label to remove.

        Returns:
            Optional[Degradation]: ``None`` when done, a degradation without a Labels property.
        """
        if self._schema("remove_label").labels_property is None:
            return self._no_labels("remove_label")
        current = self._item("remove_label", self._read_page("remove_label", tool_id)).labels
        if label not in current:
            self.logger.debug("The page %s has no label %s.", tool_id, label)
            return None
        self._patch_page(
            "remove_label", tool_id, self._pages("remove_label").labels([name for name in current if name != label])
        )
        self.logger.info("Removed the label %s from %s.", label, tool_id)
        return None

    def file_issue(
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
        schema = self._schema("file_issue")
        pages = self._pages("file_issue")
        found = self._query("file_issue", self._title_filter(schema, {"contains": f"[{fingerprint}]"}))
        payload = (
            found[0] if found else self._create_issue(schema, pages, f"{title} [{fingerprint}]", body, labels, kind)
        )
        tool_id = self._text(payload, "id")
        if tool_id is None:
            cause = "Notion answered with a page that has no id."
            self.logger.error("%s failed %s: %s", self.ID, "file_issue", cause)
            raise SEProjectToolRefusedError(self.ID, "file_issue", cause, "Try again, and report it if it persists.")
        self.logger.info("Filed the issue %s as %s.", fingerprint, tool_id)
        return FiledIssue(tool_id=tool_id, url=self._text(payload, "url"), fingerprint=fingerprint, kind=kind)

    def board_url(self) -> Optional[str]:
        """Return the address of the database.

        Returns:
            Optional[str]: The URL of the database.
        """
        return self._schema("board_url").url

    def add_relation_properties(self) -> List[str]:
        """Add the relation properties the database lacks, once the person confirmed.

        Returns:
            List[str]: The names added, empty when none was missing.
        """
        schema = self._schema("add_relation_properties")
        missing = schema.missing_relations()
        if not missing:
            self.logger.debug("Both relation properties exist already.")
            return []
        self.client.patch(
            "add_relation_properties",
            f"/v1/databases/{schema.tool_id}",
            {"properties": schema.relation_schema()},
        )
        self.database = None
        self._schema("add_relation_properties")
        self.logger.info("Added the relation properties %s.", missing)
        return missing
