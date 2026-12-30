from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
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
        data (Dict[str, JsonValue]): The keys the harness writes in the file, with their values.
    """

    PATH_SEPARATOR: ClassVar[str] = "/"
    DRIVE_PATTERN: ClassVar[str] = r"^[A-Za-z]:"

    model_config = ConfigDict(extra="forbid", frozen=True)

    path: str = Field(description="The path of the file, relative, with / separators.")
    data: Dict[str, JsonValue] = Field(
        default_factory=dict, description="The keys the harness writes in the file, with their values."
    )

    ############################
    # Internal Helpers Methods #
    ############################

    def _relative(self, value: JsonValue) -> Optional[str]:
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
        text = cls._relative(cls, value)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SESettingsPartInvalidPath(
                f"Invalid path: {value!r}.", "Must be a relative path that stays inside root."
            )
        return text

    @field_validator("data", mode="before")
    def validate_data(cls, value: JsonValue) -> Dict[str, JsonValue]:
        """Check that ``data`` is a mapping with string keys.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Dict[str, JsonValue]: The mapping, empty when the value is ``None``.

        Raises:
            SESettingsPartInvalidData: If the value is no mapping with string keys.
        """
        if value is None:
            return {}
        if isinstance(value, dict) and all(isinstance(key, str) for key in value):
            return value
        raise SESettingsPartInvalidData(f"Invalid data: {value!r}.", "Must be a mapping with string keys.")
