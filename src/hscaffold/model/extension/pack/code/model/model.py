from __future__ import annotations

# Standard library imports
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.pack.code.model.enums import CodeModelKind
from hscaffold.model.extension.pack.code.model.exception import (
    SECodeModelInvalidFields,
    SECodeModelInvalidFile,
    SECodeModelInvalidKind,
    SECodeModelInvalidLine,
    SECodeModelInvalidName,
)


class CodeModel(BaseModel):
    """One data model found in the code, as a language pack reads it.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        LINE_MIN (int): The smallest line number.
        kind (CodeModelKind): The kind of model.
        name (str): The class name, or the table name of a migration.
        file (str): The relative POSIX path of the file.
        line (int): The line the model starts on.
        fields (List[str]): The names of its fields.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    LINE_MIN: ClassVar[int] = 1

    kind: CodeModelKind = Field(description="The kind of model.")
    name: str = Field(description="The class name, or the table name of a migration.")
    file: str = Field(description="The relative POSIX path of the file.")
    line: int = Field(description="The line the model starts on.")
    fields: List[str] = Field(default=[], description="The names of its fields.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that ``name`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SECodeModelInvalidName: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SECodeModelInvalidName(f"Invalid name: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("file", mode="before")
    def validate_file(cls, value: JsonValue) -> str:
        """Check that ``file`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SECodeModelInvalidFile: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SECodeModelInvalidFile(f"Invalid file: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("fields", mode="before")
    def validate_fields(cls, value: JsonValue) -> List[str]:
        """Check that ``fields`` is a list of non-empty strings, strip them, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped items.

        Raises:
            SECodeModelInvalidFields: If the value is no list or an item is no string or is empty or repeats a name.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SECodeModelInvalidFields(f"Invalid fields: {value!r}.", "Must be a list of non-empty strings.")
        items = [item.strip() if isinstance(item, str) else "" for item in value]
        if not all(items):
            raise SECodeModelInvalidFields(f"Invalid fields: {value!r}.", "Must be a list of non-empty strings.")
        if len(set(items)) != len(items):
            raise SECodeModelInvalidFields(f"Invalid fields: {value!r}.", "Must list each name once.")
        return items

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> CodeModelKind:
        """Check that ``kind`` is a CodeModelKind or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            CodeModelKind: The member.

        Raises:
            SECodeModelInvalidKind: If the value is no CodeModelKind.
        """
        if isinstance(value, CodeModelKind):
            return value
        allowed = [member.value for member in CodeModelKind]
        text = value.strip() if isinstance(value, str) else None
        if text in allowed:
            return CodeModelKind(text)
        raise SECodeModelInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("line", mode="before")
    def validate_line(cls, value: JsonValue) -> int:
        """Check that ``line`` is an integer of at least ``LINE_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The line number.

        Raises:
            SECodeModelInvalidLine: If the value is a bool, no integer or below ``LINE_MIN``.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.LINE_MIN:
            raise SECodeModelInvalidLine(f"Invalid line: {value!r}.", f"Must be an integer of at least {cls.LINE_MIN}.")
        return value
