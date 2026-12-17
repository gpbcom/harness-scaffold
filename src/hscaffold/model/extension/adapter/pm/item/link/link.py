from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.enums import LinkKind
from hscaffold.model.extension.adapter.pm.item.link.exception import (
    SEItemLinkInvalidExact,
    SEItemLinkInvalidFromId,
    SEItemLinkInvalidKind,
    SEItemLinkInvalidToId,
    SEItemLinkInvalidToolLink,
)
from hscaffold.model.extension.adapter.pm.model import PmModel


class ItemLink(PmModel):
    """The link that ``link()`` made.

    Attributes:
        kind (LinkKind): The kind of link asked for.
        from_id (str): The ID of the item the link starts from.
        to_id (str): The ID of the item the link points to.
        tool_link (str): The tool's own name of the link it made.
        exact (bool): False when ``tool_link`` is the closest equivalent.
    """

    kind: LinkKind = Field(description="The kind of link asked for.")
    from_id: str = Field(description="The ID of the item the link starts from.")
    to_id: str = Field(description="The ID of the item the link points to.")
    tool_link: str = Field(description="The tool's own name of the link it made.")
    exact: bool = Field(default=True, description="False when ``tool_link`` is the closest equivalent.")

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> LinkKind:
        """Check that the kind is a ``LinkKind`` or its string value.

        Args:
            value (JsonValue): The raw kind.

        Returns:
            LinkKind: The kind.

        Raises:
            SEItemLinkInvalidKind: If the value is not a ``LinkKind``.
        """
        if isinstance(value, LinkKind):
            return value
        if isinstance(value, str) and value in {member.value for member in LinkKind}:
            return LinkKind(value)
        raise SEItemLinkInvalidKind(
            f"Invalid kind: {value!r}.",
            f"Must be one of {', '.join(member.value for member in LinkKind)}.",
        )

    @field_validator("from_id", mode="before")
    def validate_from_id(cls, value: JsonValue) -> str:
        """Check that the from id is a non-empty string.

        Args:
            value (JsonValue): The raw from id.

        Returns:
            str: The stripped from id.

        Raises:
            SEItemLinkInvalidFromId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEItemLinkInvalidFromId(
                f"Invalid from_id: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("to_id", mode="before")
    def validate_to_id(cls, value: JsonValue) -> str:
        """Check that the to id is a non-empty string.

        Args:
            value (JsonValue): The raw to id.

        Returns:
            str: The stripped to id.

        Raises:
            SEItemLinkInvalidToId: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEItemLinkInvalidToId(
                f"Invalid to_id: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("tool_link", mode="before")
    def validate_tool_link(cls, value: JsonValue) -> str:
        """Check that the tool link is a non-empty string.

        Args:
            value (JsonValue): The raw tool link.

        Returns:
            str: The stripped tool link.

        Raises:
            SEItemLinkInvalidToolLink: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEItemLinkInvalidToolLink(
                f"Invalid tool_link: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("exact", mode="before")
    def validate_exact(cls, value: JsonValue) -> bool:
        """Check that the exact is a boolean.

        Args:
            value (JsonValue): The raw exact.

        Returns:
            bool: The exact, ``True`` if none.

        Raises:
            SEItemLinkInvalidExact: If the value is not a boolean.
        """
        if value is None:
            return True
        if not isinstance(value, bool):
            raise SEItemLinkInvalidExact(
                f"Invalid exact: {value!r}.",
                "Must be a boolean.",
            )
        return value
