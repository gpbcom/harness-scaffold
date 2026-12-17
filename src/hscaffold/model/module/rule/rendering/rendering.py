from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.rule.rendering.exception import (
    SERuleRenderingInvalidBytesMax,
    SERuleRenderingInvalidCut,
    SERuleRenderingInvalidPath,
    SERuleRenderingInvalidText,
    SERuleRenderingInvalidTool,
)


class RuleRendering(BaseModel):
    """What the rules render to for one AI coding tool: the file, its text and the rules left out.

    Attributes:
        BYTES_MAX_MIN (ClassVar[int]): The smallest tool limit, in UTF-8 bytes.
        tool (str): The adapter ID of the tool, such as ``claude-code``.
        path (str): The POSIX path of the file, relative to the project root.
        text (str): The whole text of the file, kept byte for byte.
        cut (List[str]): The keys of the rules left out, in index order.
        bytes_max (Optional[int]): The tool's limit in UTF-8 bytes, ``None`` when it has none.
    """

    BYTES_MAX_MIN: ClassVar[int] = 1

    model_config = ConfigDict(extra="forbid", frozen=True)

    tool: str = Field(description="The adapter ID of the tool, such as claude-code.")
    path: str = Field(description="The POSIX path of the file, relative to the project root.")
    text: str = Field(description="The whole text of the file, kept byte for byte.")
    cut: List[str] = Field(default_factory=list, description="The keys of the rules left out, in index order.")
    bytes_max: Optional[int] = Field(default=None, description="The tool's limit in UTF-8 bytes.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("tool", mode="before")
    def validate_tool(cls, value: JsonValue) -> str:
        """Check that ``tool`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped adapter ID.

        Raises:
            SERuleRenderingInvalidTool: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SERuleRenderingInvalidTool(f"Invalid tool: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is a relative POSIX path that stays in the project, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SERuleRenderingInvalidPath: If the value is no string, is empty, is absolute, holds a backslash,
                holds a ``..`` segment or starts with a drive letter.
        """
        text = value.strip() if isinstance(value, str) else ""
        valid = (
            bool(text)
            and not text.startswith("/")
            and "\\" not in text
            and ".." not in text.split("/")
            and not (len(text) >= 2 and text[0].isascii() and text[0].isalpha() and text[1] == ":")
        )
        if not valid:
            raise SERuleRenderingInvalidPath(
                f"Invalid path: {value!r}.",
                "Must be a relative POSIX path inside the project root.",
            )
        return text

    @field_validator("text", mode="before")
    def validate_text(cls, value: JsonValue) -> str:
        """Check that ``text`` is a string, which is kept as it is.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The text, unchanged.

        Raises:
            SERuleRenderingInvalidText: If the value is no string.
        """
        if not isinstance(value, str):
            raise SERuleRenderingInvalidText(f"Invalid text: {value!r}.", "Must be a string.")
        return value

    @field_validator("cut", mode="before")
    def validate_cut(cls, value: JsonValue) -> List[str]:
        """Check that ``cut`` is a list of non-empty strings, ``None`` giving an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped keys.

        Raises:
            SERuleRenderingInvalidCut: If the value is no list or an item is no non-empty string.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SERuleRenderingInvalidCut(f"Invalid cut: {value!r}.", "Must be a list of non-empty strings.")
        keys: List[str] = []
        for item in value:
            key = item.strip() if isinstance(item, str) else ""
            if not key:
                raise SERuleRenderingInvalidCut(f"Invalid cut: {value!r}.", "Must be a list of non-empty strings.")
            keys.append(key)
        return keys

    @field_validator("bytes_max", mode="before")
    def validate_bytes_max(cls, value: JsonValue) -> Optional[int]:
        """Check that ``bytes_max`` is an integer of at least ``BYTES_MAX_MIN``, ``None`` staying ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[int]: The limit.

        Raises:
            SERuleRenderingInvalidBytesMax: If the value is a boolean, no integer or below ``BYTES_MAX_MIN``.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.BYTES_MAX_MIN:
            raise SERuleRenderingInvalidBytesMax(
                f"Invalid bytes_max: {value!r}.",
                f"Must be an integer of at least {cls.BYTES_MAX_MIN}.",
            )
        return value
