from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import LinkKind, TicketState


class NotionDatabase:
    """The schema of a Notion database, read from its JSON (API 2022-06-28), with no call made.

    Attributes:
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
        logger (Logger): Logger of the database.

    Notes:
        - The payload is read defensively: a missing key gives an empty value, never an error.
    """

    TITLE_PROPERTY_DEFAULT: ClassVar[str] = "Name"
    STATUS_PROPERTY: ClassVar[str] = "Status"
    KIND_PROPERTY: ClassVar[str] = "Kind"
    LABELS_PROPERTY: ClassVar[str] = "Labels"
    PARENT_PROPERTY: ClassVar[str] = "Parent"
    BLOCKED_BY_PROPERTY: ClassVar[str] = "Blocked by"

    def __init__(self, payload: Dict[str, JsonValue], logger: Optional[Logger] = None) -> None:
        """Read the schema of a database.

        Args:
            payload (Dict[str, JsonValue]): The JSON of ``GET /v1/databases/{id}``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)
        properties = self._properties(payload)
        tool_id = payload.get("id")
        url = payload.get("url")
        self.tool_id: str = tool_id if isinstance(tool_id, str) else ""
        self.name: str = self._plain_text(payload.get("title"))
        self.url: Optional[str] = url if isinstance(url, str) and url else None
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

    def _properties(self, payload: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
        """Return the properties of a payload.

        Args:
            payload (Dict[str, JsonValue]): The JSON of the database.

        Returns:
            Dict[str, JsonValue]: The properties, empty when there are none.
        """
        properties = payload.get("properties")
        if isinstance(properties, dict):
            return properties
        self.logger.debug("The database payload has no properties.")
        return {}

    def _plain_text(self, rich_text: JsonValue) -> str:
        """Join the plain text of a rich text list.

        Args:
            rich_text (JsonValue): The rich text list.

        Returns:
            str: The joined plain text, empty when there is none.
        """
        if not isinstance(rich_text, list):
            self.logger.debug("The rich text is not a list.")
            return ""
        parts = [part.get("plain_text") for part in rich_text if isinstance(part, dict)]
        return "".join(text for text in parts if isinstance(text, str))

    def _type_of(self, properties: Dict[str, JsonValue], name: str) -> Optional[str]:
        """Return the type of a property.

        Args:
            properties (Dict[str, JsonValue]): The properties of the database.
            name (str): The name of the property.

        Returns:
            Optional[str]: The type, ``None`` when the property is missing.
        """
        entry = properties.get(name)
        if isinstance(entry, dict) and isinstance(entry.get("type"), str):
            return str(entry["type"])
        self.logger.debug("Property %s has no type.", name)
        return None

    def _has_type(self, properties: Dict[str, JsonValue], name: str, type_name: str) -> bool:
        """Tell whether a property exists with a type.

        Args:
            properties (Dict[str, JsonValue]): The properties of the database.
            name (str): The name of the property.
            type_name (str): The expected type.

        Returns:
            bool: Whether the property exists with that type.
        """
        return self._type_of(properties, name) == type_name

    def _first_of_type(self, properties: Dict[str, JsonValue], type_name: str) -> Optional[str]:
        """Return the name of the first property of a type.

        Args:
            properties (Dict[str, JsonValue]): The properties of the database.
            type_name (str): The type looked for.

        Returns:
            Optional[str]: The name, ``None`` when no property has that type.
        """
        for name in properties:
            if self._type_of(properties, name) == type_name:
                self.logger.debug("Property %s has the type %s.", name, type_name)
                return name
        self.logger.debug("No property has the type %s.", type_name)
        return None

    def _options(self, properties: Dict[str, JsonValue], name: str, type_name: Optional[str]) -> List[str]:
        """Return the option names of a property.

        Args:
            properties (Dict[str, JsonValue]): The properties of the database.
            name (str): The name of the property.
            type_name (Optional[str]): The type of the property, which holds its options.

        Returns:
            List[str]: The option names, in payload order.
        """
        entry = properties.get(name)
        if not isinstance(entry, dict) or type_name is None:
            return []
        detail = entry.get(type_name)
        options = detail.get("options") if isinstance(detail, dict) else None
        if not isinstance(options, list):
            self.logger.debug("Property %s has no options.", name)
            return []
        names = [option.get("name") for option in options if isinstance(option, dict)]
        return [option for option in names if isinstance(option, str)]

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

    def relation_schema(self) -> Dict[str, JsonValue]:
        """Return the body that adds the missing relation properties.

        Returns:
            Dict[str, JsonValue]: The ``properties`` body of ``PATCH /v1/databases/{id}``, empty when none is missing.
        """
        schema: Dict[str, JsonValue] = {}
        for name in self.missing_relations():
            self.logger.debug("Adding the relation property %s.", name)
            schema[name] = {"relation": {"database_id": self.tool_id, "single_property": {}}}
        return schema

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
