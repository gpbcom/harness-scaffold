from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List, Optional, Type, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_serializer, field_validator

# First-party imports
from hscaffold.model.core.entry.value.value import JsonEntry
from hscaffold.model.engine.managed.settings.part.exception import (
    SESettingsPartInvalidData,
    SESettingsPartInvalidPath,
)


class SettingsPart(BaseModel):
    """The harness's part of one key-managed file.

    Attributes:
        PATH_SEPARATOR (ClassVar[str]): The separator of the segments of a path.
        DRIVE_PATTERN (ClassVar[str]): The pattern of a path that starts with a drive letter and a colon.
        path (str): The path of the file, relative, with ``/`` separators.
        data (List[JsonEntry]): The keys the harness writes in the file, with their values, written as a mapping.
    """

    PATH_SEPARATOR: ClassVar[str] = "/"
    DRIVE_PATTERN: ClassVar[str] = r"^[A-Za-z]:"

    model_config = ConfigDict(extra="forbid", frozen=True)

    path: str = Field(description="The path of the file, relative, with / separators.")
    data: List[JsonEntry] = Field(
        default_factory=list, description="The keys the harness writes in the file, with their values."
    )

    ############################
    # Internal Helpers Methods #
    ############################

    def _relative(self: Union[SettingsPart, Type[SettingsPart]], value: JsonValue) -> Optional[str]:
        """Read a relative path, a backslash read as a slash.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The path with ``/`` separators, or ``None`` when it is no string, is empty, is absolute,
                starts with a drive letter, or has an empty, ``.`` or ``..`` segment.
        """
        if not isinstance(value, str):
            return None
        text = value.strip().replace("\\", self.PATH_SEPARATOR)
        if re.match(self.DRIVE_PATTERN, text):
            return None
        if any(segment in ("", ".", "..") for segment in text.split(self.PATH_SEPARATOR)):
            return None
        return text

    ############################
    # Publicly Exposed Methods #
    ############################

    def value(self, key: str) -> JsonValue:
        """Give the value of a top-level key.

        Args:
            key (str): The key.

        Returns:
            JsonValue: Its value, ``None`` when it is absent.
        """
        return next((entry.value for entry in self.data if entry.key == key), None)

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is relative and read it with ``/`` separators.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SESettingsPartInvalidPath: If the value is not a relative path.
        """
        text = SettingsPart._relative(cls, value)
        if text is None:
            raise SESettingsPartInvalidPath(
                f"Invalid path: {value!r}.", "Must be a relative path that stays inside root."
            )
        return text

    @field_validator("data", mode="before")
    def validate_data(cls, value: JsonValue) -> List[JsonValue]:
        """Check that ``data`` is a mapping with string keys, or a list of entries.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[JsonValue]: The entries still to be validated, in the input's order, empty for ``None``.

        Raises:
            SESettingsPartInvalidData: If the value is no mapping or list of entries, holds a key that is no
                non-empty string, or gives a key twice.
        """
        if value is None:
            return []
        items: Optional[List[JsonValue]] = None
        if isinstance(value, dict):
            items = [{"key": key, "value": held} for key, held in value.items()]
        elif isinstance(value, list):
            items = [item.model_dump() if isinstance(item, JsonEntry) else item for item in value]
        keys = [item.get("key") for item in items or [] if isinstance(item, dict) and set(item) <= {"key", "value"}]
        if (
            items is None
            or len(keys) != len(items)
            or not all(isinstance(key, str) and key for key in keys)
            or len(set(keys)) != len(keys)
        ):
            raise SESettingsPartInvalidData(f"Invalid data: {value!r}.", "Must be a mapping with string keys.")
        return items

    @field_serializer("data")
    def serialize_data(self, entries: List[JsonEntry]) -> Dict[str, JsonValue]:
        """Write ``data`` back as the mapping it is read from.

        Args:
            entries (List[JsonEntry]): The entries.

        Returns:
            Dict[str, JsonValue]: The values by key, in the list's order.
        """
        return {entry.key: entry.value for entry in entries}
