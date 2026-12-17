from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.pm.notion.reader.database.database import NotionDatabase
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, LinkKind, TicketState
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolRefusedError
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount


class NotionPage:
    """The translation between Notion pages (API 2022-06-28) and board items, with no call made.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The id of the adapter, ``notion``.
        ROADMAP_ID_PATTERN (ClassVar[str]): The pattern of the roadmap ID that starts a title.
        PARAGRAPH_BREAK (ClassVar[str]): The pattern of a blank line between two paragraphs.
        TEXT_LENGTH_MAX (ClassVar[int]): The most characters Notion accepts in one text chunk.
        database (NotionDatabase): The schema of the database the pages belong to.
        mapping (Optional[ColumnMapping]): The columns of the ticket states, ``None`` when unknown.
        logger (Logger): Logger of the page translation.

    Notes:
        - The payloads are read defensively: a missing key gives an empty value, never an error.
    """

    ADAPTER_ID: ClassVar[str] = "notion"
    ROADMAP_ID_PATTERN: ClassVar[str] = r"^(?:P\d+|E\d+\.\d+|T\d+\.\d+)(?=\W|$)"
    PARAGRAPH_BREAK: ClassVar[str] = r"\n\s*\n"
    TEXT_LENGTH_MAX: ClassVar[int] = 2000

    def __init__(
        self,
        database: NotionDatabase,
        mapping: Optional[ColumnMapping] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the translation for a database.

        Args:
            database (NotionDatabase): The schema of the database.
            mapping (Optional[ColumnMapping]): The columns of the ticket states.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.database = database
        self.mapping = mapping
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _property(self, payload: Dict[str, JsonValue], name: Optional[str]) -> JsonValue:
        """Return the value of a page property, under its type.

        Args:
            payload (Dict[str, JsonValue]): The JSON of the page.
            name (Optional[str]): The name of the property.

        Returns:
            JsonValue: The value, ``None`` when the property or its value is missing.
        """
        properties = payload.get("properties")
        entry = properties.get(name) if isinstance(properties, dict) and name else None
        if not isinstance(entry, dict):
            self.logger.debug("The page has no property %s.", name)
            return None
        type_name = entry.get("type")
        return entry.get(type_name) if isinstance(type_name, str) else None

    def _name_of(self, value: JsonValue) -> Optional[str]:
        """Return the name of a status or select value.

        Args:
            value (JsonValue): The value, such as ``{"name": "Ready"}``.

        Returns:
            Optional[str]: The name, ``None`` when there is none.
        """
        name = value.get("name") if isinstance(value, dict) else None
        self.logger.debug("The value is named %r.", name)
        return name if isinstance(name, str) and name else None

    def _entries(self, value: JsonValue) -> List[Dict[str, JsonValue]]:
        """Return the objects of a list value.

        Args:
            value (JsonValue): The value.

        Returns:
            List[Dict[str, JsonValue]]: The objects of the list, empty when it is not a list.
        """
        if not isinstance(value, list):
            self.logger.debug("The value is not a list.")
            return []
        return [entry for entry in value if isinstance(entry, dict)]

    def _kind_of(self, payload: Dict[str, JsonValue], roadmap_id: str) -> BoardItemKind:
        """Return the kind of an item.

        Args:
            payload (Dict[str, JsonValue]): The JSON of the page.
            roadmap_id (str): The roadmap ID of the page.

        Returns:
            BoardItemKind: The kind of the kind property when set and valid, else the one of the ID prefix.
        """
        name = self._name_of(self._property(payload, self.database.kind_property))
        if name is not None:
            try:
                return BoardItemKind(name)
            except ValueError:
                self.logger.warning("The kind %s is unknown, the roadmap ID %s decides.", name, roadmap_id)
        if roadmap_id.startswith("P"):
            return BoardItemKind.PHASE
        if roadmap_id.startswith("E"):
            return BoardItemKind.EPIC
        return BoardItemKind.TICKET

    def _assignee(self, payload: Dict[str, JsonValue]) -> Optional[ToolAccount]:
        """Return the first person of the people property.

        Args:
            payload (Dict[str, JsonValue]): The JSON of the page.

        Returns:
            Optional[ToolAccount]: The account, ``None`` when nobody is set.
        """
        for person in self._entries(self._property(payload, self.database.people_property)):
            account_id = person.get("id")
            name = person.get("name")
            if isinstance(account_id, str) and account_id:
                display = name if isinstance(name, str) and name else account_id
                return ToolAccount(id=account_id, display_name=display, handle=None)
        self.logger.debug("The page has no assignee.")
        return None

    def _column_of(self, payload: Dict[str, JsonValue]) -> Optional[TicketState]:
        """Return the state of the status of a page.

        Args:
            payload (Dict[str, JsonValue]): The JSON of the page.

        Returns:
            Optional[TicketState]: The state, ``None`` without a mapping, a status or a mapped column.
        """
        status = self._name_of(self._property(payload, self.database.status_property))
        if self.mapping is None or status is None:
            return None
        state = self.mapping.state_of(status)
        if state is None:
            self.logger.debug("The status %s maps to no state.", status)
        return state

    def _chunks(self, text: str) -> List[str]:
        """Cut a text into chunks of at most the maximum length.

        Args:
            text (str): The text.

        Returns:
            List[str]: The chunks, in order.
        """
        size = self.TEXT_LENGTH_MAX
        self.logger.debug("Cut %d characters into chunks of %d.", len(text), size)
        return [text[start : start + size] for start in range(0, len(text), size)]

    ############################
    # Publicly Exposed Methods #
    ############################

    def roadmap_id_of(self, title: str) -> Optional[str]:
        """Return the roadmap ID that starts a title.

        Args:
            title (str): The title.

        Returns:
            Optional[str]: The roadmap ID, ``None`` when the title does not start with one.
        """
        match = re.match(self.ROADMAP_ID_PATTERN, title)
        self.logger.debug("The title %r %s a roadmap ID.", title, "starts with" if match else "holds no")
        return match.group(0) if match else None

    def title_of(self, payload: Dict[str, JsonValue]) -> str:
        """Return the plain text of the title of a page.

        Args:
            payload (Dict[str, JsonValue]): The JSON of the page.

        Returns:
            str: The title, empty when there is none.
        """
        parts = [
            entry.get("plain_text") for entry in self._entries(self._property(payload, self.database.title_property))
        ]
        self.logger.debug("The page has %d title parts.", len(parts))
        return "".join(text for text in parts if isinstance(text, str))

    def page_title(self, roadmap_id: str, title: str) -> str:
        """Return the title a page holds for a roadmap ID.

        Args:
            roadmap_id (str): The roadmap ID.
            title (str): The title of the item.

        Returns:
            str: The title when it already starts with the ID, else the ID, a colon and the title.
        """
        return title if title.startswith(roadmap_id) else f"{roadmap_id}: {title}"

    def related_ids(self, payload: Dict[str, JsonValue], kind: LinkKind) -> List[str]:
        """Return the page ids of a relation property.

        Args:
            payload (Dict[str, JsonValue]): The JSON of the page.
            kind (LinkKind): The link kind.

        Returns:
            List[str]: The page ids in order, empty when the database lacks the relation.
        """
        name = self.database.relation_property(kind)
        ids = [entry.get("id") for entry in self._entries(self._property(payload, name))]
        self.logger.debug("The relation %s holds %d pages.", name, len(ids))
        return [page_id for page_id in ids if isinstance(page_id, str)]

    def item(self, payload: Dict[str, JsonValue], roadmap_ids: Optional[Dict[str, str]] = None) -> BoardItem:
        """Read a page as a board item.

        Args:
            payload (Dict[str, JsonValue]): The JSON of the page.
            roadmap_ids (Optional[Dict[str, str]]): The roadmap ID of each known page id.

        Returns:
            BoardItem: The item.

        Raises:
            SEProjectToolRefusedError: If the title holds no roadmap ID.
        """
        known = roadmap_ids or {}
        title = self.title_of(payload)
        roadmap_id = self.roadmap_id_of(title)
        if roadmap_id is None:
            self.logger.error("The page title %r holds no roadmap ID.", title)
            raise SEProjectToolRefusedError(
                self.ADAPTER_ID,
                "read_item",
                f"The page title {title!r} holds no roadmap ID.",
                "Start the title with a roadmap ID such as T4.14.",
            )
        parents = [known[page_id] for page_id in self.related_ids(payload, LinkKind.PARENT) if page_id in known]
        blocked_by = [known[page_id] for page_id in self.related_ids(payload, LinkKind.BLOCKED_BY) if page_id in known]
        column = self._column_of(payload)
        labels = [
            name
            for name in (
                self._name_of(entry) for entry in self._entries(self._property(payload, self.database.labels_property))
            )
            if name is not None
        ]
        tool_id = payload.get("id")
        url = payload.get("url")
        self.logger.debug("Read the page %s as %s.", tool_id, roadmap_id)
        return BoardItem(
            roadmap_id=roadmap_id,
            kind=self._kind_of(payload, roadmap_id),
            title=title,
            tool_id=tool_id if isinstance(tool_id, str) else None,
            url=url if isinstance(url, str) else None,
            parent=parents[0] if parents else None,
            blocked_by=blocked_by,
            column=column,
            closed=payload.get("archived") is True or column == TicketState.DONE,
            assignee=self._assignee(payload),
            labels=labels,
            milestone=None,
            pull_request=None,
        )

    def properties(self, kind: BoardItemKind, title: str, labels: List[str]) -> Dict[str, JsonValue]:
        """Build the properties of a page to create.

        Args:
            kind (BoardItemKind): The kind of the item.
            title (str): The title of the page.
            labels (List[str]): The labels of the item.

        Returns:
            Dict[str, JsonValue]: The title, the kind when the database has one, and the labels when there are some.
        """
        properties: Dict[str, JsonValue] = {
            self.database.title_property: {"title": [{"type": "text", "text": {"content": title}}]}
        }
        if self.database.kind_property:
            properties[self.database.kind_property] = {"select": {"name": kind.value}}
        self.logger.debug("Built the properties of %s with %d labels.", kind.value, len(labels))
        if labels:
            properties.update(self.labels(labels))
        return properties

    def status(self, column: str) -> Dict[str, JsonValue]:
        """Build the status property of a column.

        Args:
            column (str): The name of the column.

        Returns:
            Dict[str, JsonValue]: The property, empty without a status property.
        """
        name = self.database.status_property
        type_name = self.database.status_type
        if name is None or type_name is None:
            self.logger.debug("The database has no status property.")
            return {}
        return {name: {type_name: {"name": column}}}

    def people(self, account_ids: List[str]) -> Dict[str, JsonValue]:
        """Build the people property of some accounts.

        Args:
            account_ids (List[str]): The ids of the accounts.

        Returns:
            Dict[str, JsonValue]: The property, empty without a people property.
        """
        name = self.database.people_property
        if name is None:
            self.logger.debug("The database has no people property.")
            return {}
        users: List[JsonValue] = [{"object": "user", "id": account_id} for account_id in account_ids]
        return {name: {"people": users}}

    def relation(self, kind: LinkKind, page_ids: List[str]) -> Dict[str, JsonValue]:
        """Build the relation property of a link kind.

        Args:
            kind (LinkKind): The link kind.
            page_ids (List[str]): The ids of the related pages.

        Returns:
            Dict[str, JsonValue]: The property, empty when the relation is missing.
        """
        name = self.database.relation_property(kind)
        if name is None:
            self.logger.debug("The database has no relation property for %s.", kind.value)
            return {}
        related: List[JsonValue] = [{"id": page_id} for page_id in page_ids]
        return {name: {"relation": related}}

    def labels(self, names: List[str]) -> Dict[str, JsonValue]:
        """Build the labels property.

        Args:
            names (List[str]): The label names.

        Returns:
            Dict[str, JsonValue]: The property, empty without a labels property.
        """
        name = self.database.labels_property
        if name is None:
            self.logger.debug("The database has no labels property.")
            return {}
        options: List[JsonValue] = [{"name": label} for label in names]
        return {name: {"multi_select": options}}

    def paragraphs(self, body: str) -> List[Dict[str, JsonValue]]:
        """Build the paragraph blocks of a body.

        Args:
            body (str): The body, its paragraphs split by blank lines.

        Returns:
            List[Dict[str, JsonValue]]: One block per non-empty paragraph, empty for an empty body.
        """
        blocks: List[Dict[str, JsonValue]] = []
        for paragraph in re.split(self.PARAGRAPH_BREAK, body):
            text = paragraph.strip()
            if not text:
                continue
            rich_text: List[JsonValue] = [{"type": "text", "text": {"content": chunk}} for chunk in self._chunks(text)]
            blocks.append({"object": "block", "type": "paragraph", "paragraph": {"rich_text": rich_text}})
        self.logger.debug("Built %d paragraph blocks.", len(blocks))
        return blocks
