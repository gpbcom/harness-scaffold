from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.model import PmModel
from hscaffold.model.extension.adapter.pm.notion.property.enums import NotionPropertyKind
from hscaffold.model.extension.adapter.pm.notion.property.exception import (
    SENotionPropertyInvalidKind,
    SENotionPropertyInvalidName,
    SENotionPropertyInvalidValues,
)


class NotionProperty(PmModel):
    """One property value of a page that the adapter sets.

    Attributes:
        name (str): The database's property name.
        kind (NotionPropertyKind): The kind of the property.
        values (List[str]): The text, option name, ids or label names to set.
    """

    name: str = Field(description="The database's property name.")
    kind: NotionPropertyKind = Field(description="The kind of the property.")
    values: List[str] = Field(default_factory=list, description="The text, option name, ids or label names to set.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that the name is a non-empty string.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The stripped name.

        Raises:
            SENotionPropertyInvalidName: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SENotionPropertyInvalidName(
                f"Invalid name: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> NotionPropertyKind:
        """Check that the kind is a Notion property kind or its value.

        Args:
            value (JsonValue): The raw kind.

        Returns:
            NotionPropertyKind: The kind.

        Raises:
            SENotionPropertyInvalidKind: If the value is no kind of Notion property.
        """
        if not isinstance(value, str) or value not in [member.value for member in NotionPropertyKind]:
            raise SENotionPropertyInvalidKind(
                f"Invalid kind: {value!r}.",
                "Must be a Notion property kind.",
            )
        return NotionPropertyKind(value)

    @field_validator("values", mode="before")
    def validate_values(cls, value: JsonValue) -> List[str]:
        """Check that the values are non-empty strings, ``None`` becoming an empty list.

        Args:
            value (JsonValue): The raw values.

        Returns:
            List[str]: The stripped values.

        Raises:
            SENotionPropertyInvalidValues: If the value is no list or an item is no string or is empty.
        """
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SENotionPropertyInvalidValues(
                f"Invalid values: {value!r}.",
                "Must be a list of non-empty strings.",
            )
        return [str(item).strip() for item in value]

    @model_validator(mode="after")
    def validate_value_count(self) -> NotionProperty:  # noqa: N804
        """Check that a title, a status and a select hold exactly one value.

        Returns:
            NotionProperty: The property, unchanged.

        Raises:
            SENotionPropertyInvalidValues: If a single-valued kind holds no value or several.
        """
        match self.kind:
            case NotionPropertyKind.SELECT | NotionPropertyKind.STATUS | NotionPropertyKind.TITLE:
                if len(self.values) != 1:
                    raise SENotionPropertyInvalidValues(
                        f"Invalid values: {self.values!r}.",
                        f"Must hold exactly one value for a {self.kind.value} property.",
                    )
        return self
