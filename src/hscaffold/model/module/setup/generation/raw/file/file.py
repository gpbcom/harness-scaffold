from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.module.setup.generation.raw.file.exception import (
    SERawFileInvalidKind,
    SERawFileInvalidPath,
    SERawFileInvalidTemplate,
    SERawFileInvalidText,
    SERawFileInvalidTool,
)


class RawFile(BaseModel):
    """One managed file rendered before any override, with its origin.

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        path (str): The relative POSIX path of the file.
        text (str): The rendered content, kept byte for byte.
        tool (str): The id of the AI coding tool adapter or of the Git host.
        template (str): The id of the template.
        kind (ManagedFileKind): The kind of managed file.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    path: str = Field(description="The relative POSIX path of the file.")
    text: str = Field(description="The rendered content, kept byte for byte.")
    tool: str = Field(description="The id of the AI coding tool adapter or of the Git host.")
    template: str = Field(description="The id of the template.")
    kind: ManagedFileKind = Field(description="The kind of managed file.")

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is a relative POSIX path and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SERawFileInvalidPath: If the value is no string, is empty, is absolute or holds a backslash.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text or text.startswith("/") or "\\" in text:
            raise SERawFileInvalidPath(f"Invalid path: {value!r}.", "Must be a relative POSIX path.")
        return text

    @field_validator("text", mode="before")
    def validate_text(cls, value: JsonValue) -> str:
        """Check that ``text`` is a string, empty or not, and keep it as it is.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The text, never stripped.

        Raises:
            SERawFileInvalidText: If the value is no string.
        """
        if not isinstance(value, str):
            raise SERawFileInvalidText(f"Invalid text: {value!r}.", "Must be a string.")
        return value

    @field_validator("tool", mode="before")
    def validate_tool(cls, value: JsonValue) -> str:
        """Check that ``tool`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SERawFileInvalidTool: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SERawFileInvalidTool(f"Invalid tool: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("template", mode="before")
    def validate_template(cls, value: JsonValue) -> str:
        """Check that ``template`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped id.

        Raises:
            SERawFileInvalidTemplate: If the value is no string or is empty.
        """
        if not isinstance(value, str) or not value.strip():
            raise SERawFileInvalidTemplate(f"Invalid template: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> ManagedFileKind:
        """Check that ``kind`` is a kind of managed file or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ManagedFileKind: The kind.

        Raises:
            SERawFileInvalidKind: If the value is no kind of managed file.
        """
        if isinstance(value, str) and value in [kind.value for kind in ManagedFileKind]:
            return ManagedFileKind(value)
        raise SERawFileInvalidKind(
            f"Invalid kind: {value!r}.",
            f"Must be one of {', '.join(kind.value for kind in ManagedFileKind)}.",
        )
