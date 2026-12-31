from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.engine.managed.layer.base.exception import (
    SEPackBaseInvalidName,
    SEPackBaseInvalidRange,
    SEPackBaseInvalidText,
)
from hscaffold.model.extension.registry.source.range.exception import SEEngineRangeInvalidText
from hscaffold.model.extension.registry.source.range.range import EngineRange


class PackBase(BaseModel):
    """The base an extension names, written ``<name>@<range>``.

    Attributes:
        SEPARATOR (ClassVar[str]): The character between the name and the range.
        NAME_PATTERN (ClassVar[str]): The pattern of a pack name, kebab-case.
        name (str): The base pack's name, in kebab-case.
        range (str): The range of versions of the base, as ``EngineRange`` normalises it.
    """

    SEPARATOR: ClassVar[str] = "@"
    NAME_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"

    model_config = ConfigDict(extra="forbid", frozen=True)

    name: str = Field(description="The base pack's name, in kebab-case.")
    range: str = Field(description="The range of versions of the base, such as >=1,<2.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @model_validator(mode="before")
    def validate_text(cls, value: Union[JsonValue, PackBase]) -> Union[Dict[str, JsonValue], PackBase]:
        """Split a text ``<name>@<range>`` into its name and its range.

        Args:
            value (Union[JsonValue, PackBase]): The raw input, a text, a mapping or a base.

        Returns:
            Union[Dict[str, JsonValue], PackBase]: The mapping or the base.

        Raises:
            SEPackBaseInvalidText: If the value is none of them, or a text without ``@``.
        """
        if isinstance(value, (dict, PackBase)):
            return value
        if isinstance(value, str) and cls.SEPARATOR in value:
            name, _, versions = value.partition(cls.SEPARATOR)
            return {"name": name, "range": versions}
        raise SEPackBaseInvalidText(f"Invalid text: {value!r}.", "Must be <name>@<range>, as in default@>=1,<2.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that ``name`` is kebab-case and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEPackBaseInvalidName: If the value is no string or is not kebab-case.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.match(cls.NAME_PATTERN, text):
            raise SEPackBaseInvalidName(
                f"Invalid name: {value!r}.", "Must be lower-case words of letters and digits joined by hyphens."
            )
        return text

    @field_validator("range", mode="before")
    def validate_range(cls, value: JsonValue) -> str:
        """Check that ``range`` is a range of versions and normalise it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The range text, as ``EngineRange`` normalises it.

        Raises:
            SEPackBaseInvalidRange: If the value is not a valid range.
        """
        try:
            return EngineRange.model_validate({"text": value}).text
        except SEEngineRangeInvalidText as error:
            raise SEPackBaseInvalidRange(
                f"Invalid range: {value!r}.", "Must be a range of versions, as in >=1,<2."
            ) from error

    @property
    def text(self) -> str:
        """Return the base as its text.

        Returns:
            str: The name, ``@`` and the range.
        """
        return f"{self.name}{self.SEPARATOR}{self.range}"

    def contains(self, version: str) -> bool:
        """Check that a version of the base is in the range.

        Args:
            version (str): The version of the base.

        Returns:
            bool: ``True`` when the version meets every clause of the range.
        """
        return EngineRange(text=self.range).contains(version)
