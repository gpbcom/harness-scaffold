from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Optional, Sequence, Union

# Third-party imports
from pydantic import Field, JsonValue, SerializerFunctionWrapHandler, field_validator, model_serializer

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.language.exception import (
    SELanguageConfigInvalidId,
    SELanguageConfigInvalidToolchain,
    SELanguageConfigUnknownToolchain,
)


class LanguageConfig(HarnessSection):
    """One entry of the ``languages`` section of harness.yaml.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``languages``.
        id (str): The id of the language pack.
        toolchain (Optional[str]): The toolchain of the pack, or ``None`` for the pack's default.

    Notes:
        - An entry without a toolchain is written back as the bare pack id.
    """

    SECTION: ClassVar[str] = "languages"

    id: str = Field(description="The id of the language pack.")
    toolchain: Optional[str] = Field(default=None, description="The toolchain of the pack, or none for its default.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> JsonValue:
        """Check that the id is a non-empty string.

        Args:
            value (JsonValue): The raw id.

        Returns:
            JsonValue: The stripped id.

        Raises:
            SELanguageConfigInvalidId: If the value is not a non-empty string.
        """
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SELanguageConfigInvalidId(
            f"Invalid languages.id: {value!r}.",
            "Give the id of an installed language pack.",
        )

    @field_validator("toolchain", mode="before")
    def validate_toolchain(cls, value: JsonValue) -> JsonValue:
        """Check that the toolchain is ``None`` or a non-empty string.

        Args:
            value (JsonValue): The raw toolchain.

        Returns:
            JsonValue: ``None``, or the stripped toolchain.

        Raises:
            SELanguageConfigInvalidToolchain: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SELanguageConfigInvalidToolchain(
            f"Invalid languages.toolchain: {value!r}.",
            "Give the name of a toolchain of the pack, or leave it out for the default.",
        )

    @model_serializer(mode="wrap")
    def serialize_entry(self, handler: SerializerFunctionWrapHandler) -> Union[str, Dict[str, JsonValue]]:
        """Write the entry as its bare id, or as a mapping when it has a toolchain.

        Args:
            handler (Callable): The default serialiser, unused.

        Returns:
            Union[str, Dict[str, JsonValue]]: The id, or ``{id, toolchain}``.
        """
        if self.toolchain is None:
            return self.id
        return {"id": self.id, "toolchain": self.toolchain}

    ############################
    # Publicly Exposed Methods #
    ############################

    def check_toolchain(self, toolchains: Sequence[str]) -> None:
        """Check that the toolchain is one its pack declares.

        Args:
            toolchains (Sequence[str]): The toolchains the pack declares.

        Raises:
            SELanguageConfigUnknownToolchain: If the toolchain is set and not declared.
        """
        if self.toolchain is None or self.toolchain in toolchains:
            return
        raise SELanguageConfigUnknownToolchain(
            f"Invalid languages.toolchain: {self.toolchain!r} for the pack {self.id!r}.",
            f"Use one of the toolchains of {self.id}: {', '.join(toolchains)}.",
        )

    def without_default_toolchain(self, toolchains: Sequence[str]) -> LanguageConfig:
        """Drop the toolchain when it is the first the pack declares, its default.

        Args:
            toolchains (Sequence[str]): The toolchains the pack declares, the default first.

        Returns:
            LanguageConfig: A copy without a toolchain for the default, else this entry.
        """
        if toolchains and self.toolchain == toolchains[0]:
            return self.model_copy(update={"toolchain": None})
        return self
