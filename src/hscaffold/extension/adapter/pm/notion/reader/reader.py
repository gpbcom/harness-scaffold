from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.entry.value.value import JsonEntry
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, LinkKind, TicketState
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolRefusedError
from hscaffold.model.extension.adapter.pm.notion.database.database import NotionDatabase
from hscaffold.model.extension.adapter.pm.notion.page.page import NotionPage
from hscaffold.model.extension.adapter.pm.notion.paragraph.paragraph import NotionParagraph
from hscaffold.model.extension.adapter.pm.notion.property.enums import NotionPropertyKind
from hscaffold.model.extension.adapter.pm.notion.property.property import NotionProperty
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount


class NotionReader:
    """The schema of a Notion database and the translation of its pages (API 2022-06-28), with no call made.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The id of the adapter, ``notion``.
        ROADMAP_ID_PATTERN (ClassVar[str]): The pattern of the roadmap ID that starts a title.
        PARAGRAPH_BREAK (ClassVar[str]): The pattern of a blank line between two paragraphs.
        TEXT_LENGTH_MAX (ClassVar[int]): The most characters Notion accepts in one text chunk.
        TITLE_PROPERTY_DEFAULT (ClassVar[str]): The title property name when the database has none.
        STATUS_PROPERTY (ClassVar[str]): The name of a ``select`` property used as the status.
        KIND_PROPERTY (ClassVar[str]): The name of the ``select`` property holding the kind of an item.
        LABELS_PROPERTY (ClassVar[str]): The name of the ``multi_select`` property holding the labels.
        PARENT_PROPERTY (ClassVar[str]): The name of the relation property of the parent link.
        BLOCKED_BY_PROPERTY (ClassVar[str]): The name of the relation property of the blocked-by link.
        tool_id (str): The id of the database.
        name (str): The title of the database, empty when it has none.
        url (Optional[str]): The URL of the database.
        title_property (str): The name of the title property.
        status_property (Optional[str]): The name of the status property.
        status_type (Optional[str]): The type of the status property, ``status`` or ``select``.
        status_options (List[str]): The option names of the status property.
        people_property (Optional[str]): The name of the first people property.
        kind_property (Optional[str]): The name of the kind property, when it exists.
        labels_property (Optional[str]): The name of the labels property, when it exists.
        label_options (List[str]): The option names of the labels property.
        relation_properties (Dict[LinkKind, str]): The relation property of each link kind that exists.
        mapping (Optional[ColumnMapping]): The columns of the ticket states, ``None`` when unknown.
        logger (Logger): Logger of the class.

    Notes:
        - The property values are read defensively: a missing key gives an empty value, never an error.
    """

    ADAPTER_ID: ClassVar[str] = "notion"
    ROADMAP_ID_PATTERN: ClassVar[str] = r"^(?:P\d+|E\d+\.\d+|T\d+\.\d+)(?=\W|$)"
    PARAGRAPH_BREAK: ClassVar[str] = r"\n\s*\n"
    TEXT_LENGTH_MAX: ClassVar[int] = 2000
    TITLE_PROPERTY_DEFAULT: ClassVar[str] = "Name"
    STATUS_PROPERTY: ClassVar[str] = "Status"
    KIND_PROPERTY: ClassVar[str] = "Kind"
    LABELS_PROPERTY: ClassVar[str] = "Labels"
    PARENT_PROPERTY: ClassVar[str] = "Parent"
    BLOCKED_BY_PROPERTY: ClassVar[str] = "Blocked by"

    def __init__(
        self,
        database: NotionDatabase,
        mapping: Optional[ColumnMapping] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Read the schema of a database.

        Args:
            database (NotionDatabase): The database.
            mapping (Optional[ColumnMapping]): The columns of the ticket states.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.mapping = mapping
        self.logger = logger if logger else getLogger(__name__)
        properties = database.properties
        self.tool_id: str = database.id or ""
        self.name: str = database.name or ""
        self.url: Optional[str] = database.url
        self.title_property: str = self._first_of_type(properties, "title") or self.TITLE_PROPERTY_DEFAULT
        self.status_property: Optional[str] = self._first_of_type(properties, "status")
        self.status_type: Optional[str] = "status" if self.status_property else None
        if self.status_property is None and self._has_type(properties, self.STATUS_PROPERTY, "select"):
            self.status_property = self.STATUS_PROPERTY
            self.status_type = "select"
        self.status_options: List[str] = (
            self._options(properties, self.status_property, self.status_type) if self.status_property else []
        )
        self.people_property: Optional[str] = self._first_of_type(properties, "people")
        self.kind_property: Optional[str] = (
            self.KIND_PROPERTY if self._has_type(properties, self.KIND_PROPERTY, "select") else None
        )
        self.labels_property: Optional[str] = (
            self.LABELS_PROPERTY if self._has_type(properties, self.LABELS_PROPERTY, "multi_select") else None
        )
        self.label_options: List[str] = (
            self._options(properties, self.labels_property, "multi_select") if self.labels_property else []
        )
        self.relation_properties: Dict[LinkKind, str] = {}
        for kind, name in (
            (LinkKind.PARENT, self.PARENT_PROPERTY),
            (LinkKind.BLOCKED_BY, self.BLOCKED_BY_PROPERTY),
        ):
            if self._has_type(properties, name, "relation"):
                self.relation_properties[kind] = name

    ############################
    # Internal Helpers Methods #
    ############################

    def _entry_of(self, properties: List[JsonEntry], name: str) -> JsonValue:
        """Return the value of the property of a name.

        Args:
            properties (List[JsonEntry]): The properties of a database or a page.
            name (str): The name of the property.

        Returns:
            JsonValue: The value, ``None`` when no property has that name.
        """
        return next((entry.value for entry in properties if entry.key == name), None)

    def _type_of(self, properties: List[JsonEntry], name: str) -> Optional[str]:
        """Return the type of a property.

        Args:
            properties (List[JsonEntry]): The properties of the database.
            name (str): The name of the property.

        Returns:
            Optional[str]: The type, ``None`` when the property is missing.
        """
        entry = self._entry_of(properties, name)
        if isinstance(entry, dict) and isinstance(entry.get("type"), str):
            return str(entry["type"])
        self.logger.debug("Property %s has no type.", name)
        return None

    def _has_type(self, properties: List[JsonEntry], name: str, type_name: str) -> bool:
        """Tell whether a property exists with a type.

        Args:
            properties (List[JsonEntry]): The properties of the database.
            name (str): The name of the property.
            type_name (str): The expected type.

        Returns:
            bool: Whether the property exists with that type.
        """
        return self._type_of(properties, name) == type_name

    def _first_of_type(self, properties: List[JsonEntry], type_name: str) -> Optional[str]:
        """Return the name of the first property of a type.

        Args:
            properties (List[JsonEntry]): The properties of the database.
            type_name (str): The type looked for.

        Returns:
            Optional[str]: The name, ``None`` when no property has that type.
        """
        for name in [entry.key for entry in properties]:
            if self._type_of(properties, name) == type_name:
                self.logger.debug("Property %s has the type %s.", name, type_name)
                return name
        self.logger.debug("No property has the type %s.", type_name)
        return None

    def _options(self, properties: List[JsonEntry], name: str, type_name: Optional[str]) -> List[str]:
        """Return the option names of a property.

        Args:
            properties (List[JsonEntry]): The properties of the database.
            name (str): The name of the property.
            type_name (Optional[str]): The type of the property, which holds its options.

        Returns:
            List[str]: The option names, in payload order.
        """
        entry = self._entry_of(properties, name)
        if not isinstance(entry, dict) or type_name is None:
            return []
        detail = entry.get(type_name)
        options = detail.get("options") if isinstance(detail, dict) else None
        if not isinstance(options, list):
            self.logger.debug("Property %s has no options.", name)
            return []
        names = [option.get("name") for option in options if isinstance(option, dict)]
        return [option for option in names if isinstance(option, str)]

    def _property(self, page: NotionPage, name: Optional[str]) -> JsonValue:
        """Return the value of a page property, under its type.

        Args:
            page (NotionPage): The page.
            name (Optional[str]): The name of the property.

        Returns:
            JsonValue: The value, ``None`` when the property or its value is missing.
        """
        entry = self._entry_of(page.properties, name) if name else None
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

    def _kind_of(self, page: NotionPage, roadmap_id: str) -> BoardItemKind:
        """Return the kind of an item.

        Args:
            page (NotionPage): The page.
            roadmap_id (str): The roadmap ID of the page.

        Returns:
            BoardItemKind: The kind of the kind property when set and valid, else the one of the ID prefix.
        """
        name = self._name_of(self._property(page, self.kind_property))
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

    def _assignee(self, page: NotionPage) -> Optional[ToolAccount]:
        """Return the first person of the people property.

        Args:
            page (NotionPage): The page.

        Returns:
            Optional[ToolAccount]: The account, ``None`` when nobody is set.
        """
        for person in self._entries(self._property(page, self.people_property)):
            account_id = person.get("id")
            name = person.get("name")
            if isinstance(account_id, str) and account_id:
                display = name if isinstance(name, str) and name else account_id
                return ToolAccount(id=account_id, display_name=display, handle=None)
        self.logger.debug("The page has no assignee.")
        return None

    def _column_of(self, page: NotionPage) -> Optional[TicketState]:
        """Return the state of the status of a page.

        Args:
            page (NotionPage): The page.

        Returns:
            Optional[TicketState]: The state, ``None`` without a mapping, a status or a mapped column.
        """
        status = self._name_of(self._property(page, self.status_property))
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

    def relation_property(self, kind: LinkKind) -> Optional[str]:
        """Return the relation property of a link kind.

        Args:
            kind (LinkKind): The link kind.

        Returns:
            Optional[str]: The property name, ``None`` when it is missing.
        """
        return self.relation_properties.get(kind)

    def missing_relations(self) -> List[str]:
        """Return the relation properties the database lacks.

        Returns:
            List[str]: The parent then blocked-by property names, each when it is not a relation property.
        """
        names = [(LinkKind.PARENT, self.PARENT_PROPERTY), (LinkKind.BLOCKED_BY, self.BLOCKED_BY_PROPERTY)]
        missing = [name for kind, name in names if kind not in self.relation_properties]
        self.logger.debug("Missing relation properties: %s.", missing)
        return missing

    def missing_statuses(self, mapping: ColumnMapping) -> List[TicketState]:
        """Return the states whose mapped column is not a status option.

        Args:
            mapping (ColumnMapping): The columns of the ticket states.

        Returns:
            List[TicketState]: The missing states, in board order, all of them without a status property.
        """
        missing: List[TicketState] = []
        for state in ColumnMapping.STATES:
            if mapping.column_for(state) not in self.status_options:
                self.logger.warning(
                    "The state %s has no status %s in the property %s.",
                    state.value,
                    mapping.column_for(state),
                    self.status_property,
                )
                missing.append(state)
        return missing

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

    def title_of(self, page: NotionPage) -> str:
        """Return the plain text of the title of a page.

        Args:
            page (NotionPage): The page.

        Returns:
            str: The title, empty when there is none.
        """
        parts = [entry.get("plain_text") for entry in self._entries(self._property(page, self.title_property))]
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

    def related_ids(self, page: NotionPage, kind: LinkKind) -> List[str]:
        """Return the page ids of a relation property.

        Args:
            page (NotionPage): The page.
            kind (LinkKind): The link kind.

        Returns:
            List[str]: The page ids in order, empty when the database lacks the relation.
        """
        name = self.relation_property(kind)
        ids = [entry.get("id") for entry in self._entries(self._property(page, name))]
        self.logger.debug("The relation %s holds %d pages.", name, len(ids))
        return [page_id for page_id in ids if isinstance(page_id, str)]

    def item(self, page: NotionPage, roadmap_ids: Optional[Dict[str, str]] = None) -> BoardItem:
        """Read a page as a board item.

        Args:
            page (NotionPage): The page.
            roadmap_ids (Optional[Dict[str, str]]): The roadmap ID of each known page id.

        Returns:
            BoardItem: The item.

        Raises:
            SEProjectToolRefusedError: If the title holds no roadmap ID.
        """
        known = roadmap_ids or {}
        title = self.title_of(page)
        roadmap_id = self.roadmap_id_of(title)
        if roadmap_id is None:
            self.logger.error("The page title %r holds no roadmap ID.", title)
            raise SEProjectToolRefusedError(
                self.ADAPTER_ID,
                "read_item",
                f"The page title {title!r} holds no roadmap ID.",
                "Start the title with a roadmap ID such as T4.14.",
            )
        parents = [known[page_id] for page_id in self.related_ids(page, LinkKind.PARENT) if page_id in known]
        blocked_by = [known[page_id] for page_id in self.related_ids(page, LinkKind.BLOCKED_BY) if page_id in known]
        column = self._column_of(page)
        labels = [
            name
            for name in (self._name_of(entry) for entry in self._entries(self._property(page, self.labels_property)))
            if name is not None
        ]
        self.logger.debug("Read the page %s as %s.", page.id, roadmap_id)
        return BoardItem(
            roadmap_id=roadmap_id,
            kind=self._kind_of(page, roadmap_id),
            title=title,
            tool_id=page.id,
            url=page.url,
            parent=parents[0] if parents else None,
            blocked_by=blocked_by,
            column=column,
            closed=page.archived or column == TicketState.DONE,
            assignee=self._assignee(page),
            labels=labels,
            milestone=None,
            pull_request=None,
        )

    def title_value(self, title: str) -> NotionProperty:
        """Build the title property of a page.

        Args:
            title (str): The title of the page.

        Returns:
            NotionProperty: The title property.
        """
        return NotionProperty(name=self.title_property, kind=NotionPropertyKind.TITLE, values=[title])

    def properties(self, kind: BoardItemKind, title: str, labels: List[str]) -> List[NotionProperty]:
        """Build the properties of a page to create.

        Args:
            kind (BoardItemKind): The kind of the item.
            title (str): The title of the page.
            labels (List[str]): The labels of the item.

        Returns:
            List[NotionProperty]: The title, the kind when the database has one, and the labels when there are some.
        """
        properties = [self.title_value(title)]
        if self.kind_property:
            properties.append(
                NotionProperty(name=self.kind_property, kind=NotionPropertyKind.SELECT, values=[kind.value])
            )
        self.logger.debug("Built the properties of %s with %d labels.", kind.value, len(labels))
        if labels:
            properties.extend(self.labels(labels))
        return properties

    def status(self, column: str) -> List[NotionProperty]:
        """Build the status property of a column.

        Args:
            column (str): The name of the column.

        Returns:
            List[NotionProperty]: The property, empty without a status property.
        """
        name = self.status_property
        type_name = self.status_type
        if name is None or type_name is None:
            self.logger.debug("The database has no status property.")
            return []
        return [NotionProperty(name=name, kind=NotionPropertyKind(type_name), values=[column])]

    def people(self, account_ids: List[str]) -> List[NotionProperty]:
        """Build the people property of some accounts.

        Args:
            account_ids (List[str]): The ids of the accounts.

        Returns:
            List[NotionProperty]: The property, empty without a people property.
        """
        name = self.people_property
        if name is None:
            self.logger.debug("The database has no people property.")
            return []
        return [NotionProperty(name=name, kind=NotionPropertyKind.PEOPLE, values=account_ids)]

    def relation(self, kind: LinkKind, page_ids: List[str]) -> List[NotionProperty]:
        """Build the relation property of a link kind.

        Args:
            kind (LinkKind): The link kind.
            page_ids (List[str]): The ids of the related pages.

        Returns:
            List[NotionProperty]: The property, empty when the relation is missing.
        """
        name = self.relation_property(kind)
        if name is None:
            self.logger.debug("The database has no relation property for %s.", kind.value)
            return []
        return [NotionProperty(name=name, kind=NotionPropertyKind.RELATION, values=page_ids)]

    def labels(self, names: List[str]) -> List[NotionProperty]:
        """Build the labels property.

        Args:
            names (List[str]): The label names.

        Returns:
            List[NotionProperty]: The property, empty without a labels property.
        """
        name = self.labels_property
        if name is None:
            self.logger.debug("The database has no labels property.")
            return []
        return [NotionProperty(name=name, kind=NotionPropertyKind.MULTI_SELECT, values=names)]

    def paragraphs(self, body: str) -> List[NotionParagraph]:
        """Build the paragraphs of a body.

        Args:
            body (str): The body, its paragraphs split by blank lines.

        Returns:
            List[NotionParagraph]: One per non-empty paragraph, empty for an empty body.
        """
        texts = [paragraph.strip() for paragraph in re.split(self.PARAGRAPH_BREAK, body)]
        paragraphs = [NotionParagraph(chunks=self._chunks(text)) for text in texts if text]
        self.logger.debug("Built %d paragraphs.", len(paragraphs))
        return paragraphs
