from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.file.exception import (
    SEManagedFileInvalidKind,
    SEManagedFileInvalidLayers,
    SEManagedFileInvalidOverride,
    SEManagedFileInvalidPath,
    SEManagedFileInvalidTemplate,
    SEManagedFileInvalidTool,
)
from hscaffold.model.engine.managed.override.layer.layer import OverrideLayer


class ManagedFile(BaseModel):
    """One file the tool generates in a scope, without its hash.

    Attributes:
        PATH_SEPARATOR (ClassVar[str]): The separator of the segments of a path.
        DRIVE_PATTERN (ClassVar[str]): The pattern of a path that starts with a drive letter and a colon.
        path (str): The path of the file, relative to ``root``.
        tool (str): The AI tool that the file is generated for.
        kind (ManagedFileKind): The kind of the file.
        template (str): The template the file is rendered from.
        override (Optional[str]): The path of the project's own file that replaces the template, if any.
        layers (Optional[List[OverrideLayer]]): The override files merged into the file with their hashes, the
            company's first, then the project's.

    Notes:
        - A ``None`` ``layers`` is left out of the manifest, so a manifest without it keeps its bytes (D47).
    """

    PATH_SEPARATOR: ClassVar[str] = "/"
    DRIVE_PATTERN: ClassVar[str] = r"^[A-Za-z]:"

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    path: str = Field(description="The path of the file, relative to root.")
    tool: str = Field(description="The AI tool that the file is generated for.")
    kind: ManagedFileKind = Field(description="The kind of the file.")
    template: str = Field(description="The template the file is rendered from.")
    override: Optional[str] = Field(
        default=None, description="The path of the project's own file that replaces the template, if any."
    )
    layers: Optional[List[OverrideLayer]] = Field(
        default=None,
        exclude_if=lambda value: value is None,
        description="The override files merged into the file with their hashes, company then project.",
    )

    ############################
    # Internal Helpers Methods #
    ############################

    def _stripped(self, value: JsonValue) -> Optional[str]:
        """Strip a string and refuse anything else.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped string, or ``None`` when it is no string or is empty once stripped.
        """
        if not isinstance(value, str):
            return None
        return value.strip() or None

    def _inside_root(self, value: JsonValue) -> Optional[str]:
        """Strip a path and refuse any that would leave ``root``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped path, or ``None`` when it is no string, is empty, holds a backslash, is
                absolute, starts with a drive letter, or has an empty, ``.`` or ``..`` segment.
        """
        text = self._stripped(self, value)  # type: ignore[call-arg,arg-type]
        if text is None:
            return None
        if "\\" in text or text.startswith(self.PATH_SEPARATOR) or re.match(self.DRIVE_PATTERN, text):
            return None
        if any(segment in ("", ".", "..") for segment in text.split(self.PATH_SEPARATOR)):
            return None
        return text

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` stays inside ``root`` and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEManagedFileInvalidPath: If the value is not a relative path inside ``root``.
        """
        text = cls._inside_root(cls, value)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SEManagedFileInvalidPath(
                f"Invalid path: {value!r}.",
                "Must be a relative path with forward slashes that stays inside root.",
            )
        return text

    @field_validator("tool", mode="before")
    def validate_tool(cls, value: JsonValue) -> str:
        """Check that ``tool`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped tool.

        Raises:
            SEManagedFileInvalidTool: If the value is no string or is empty.
        """
        text = cls._stripped(cls, value)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SEManagedFileInvalidTool(f"Invalid tool: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> ManagedFileKind:
        """Check that ``kind`` is a managed file kind or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ManagedFileKind: The kind.

        Raises:
            SEManagedFileInvalidKind: If the value is no kind.
        """
        if isinstance(value, ManagedFileKind):
            return value
        allowed = [kind.value for kind in ManagedFileKind]
        text = value.strip() if isinstance(value, str) else None
        if text is not None and text in allowed:
            return ManagedFileKind(text)
        raise SEManagedFileInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("template", mode="before")
    def validate_template(cls, value: JsonValue) -> str:
        """Check that ``template`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped template.

        Raises:
            SEManagedFileInvalidTemplate: If the value is no string or is empty.
        """
        text = cls._stripped(cls, value)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SEManagedFileInvalidTemplate(f"Invalid template: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("override", mode="before")
    def validate_override(cls, value: JsonValue) -> Optional[str]:
        """Keep ``None`` and check that any other ``override`` stays inside ``root``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: ``None``, or the stripped path.

        Raises:
            SEManagedFileInvalidOverride: If the value is neither ``None`` nor a relative path inside ``root``.
        """
        if value is None:
            return None
        text = cls._inside_root(cls, value)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SEManagedFileInvalidOverride(
                f"Invalid override: {value!r}.",
                "Must be None or a relative path with forward slashes that stays inside root.",
            )
        return text

    @field_validator("layers", mode="before")
    def validate_layers(cls, value: JsonValue) -> Optional[List[OverrideLayer]]:
        """Keep ``None`` and check that any other ``layers`` is a list of override layers or their mappings.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[List[OverrideLayer]]: ``None``, or the layers in their order.

        Raises:
            SEManagedFileInvalidLayers: If the value is neither ``None`` nor a list of layers.
        """
        if value is None:
            return None
        if not isinstance(value, list) or not all(isinstance(item, (OverrideLayer, dict)) for item in value):
            raise SEManagedFileInvalidLayers(
                f"Invalid layers: {value!r}.", "Must be None or a list of override layers."
            )
        return [OverrideLayer.model_validate(item) for item in value]
