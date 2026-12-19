from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, Union

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.spec.enums import SpecChangeFormat
from hscaffold.model.core.config.spec.exception import (
    SESpecsConfigInvalidChangeFormat,
    SESpecsConfigInvalidOwners,
    SESpecsConfigInvalidRetro,
)
from hscaffold.model.core.config.spec.retro.config import SpecsRetroConfig


class SpecsConfig(HarnessSection):
    """The ``specs`` section of harness.yaml, with the owners of the code folders and the retro-spec settings.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``specs``.
        OWNER_PATTERN (ClassVar[re.Pattern[str]]): Matches a feature owner (``F3``) or a technical owner (``T07``).
        UNSAFE_PATH (ClassVar[re.Pattern[str]]): Matches an absolute path, a drive letter or a ``..`` segment.
        owners (Dict[str, str]): Each code folder, relative to the project root with ``/`` separators and no
            trailing ``/``, to its owner.
        retro (SpecsRetroConfig): The retro-spec settings, under the key ``retro``.
        change_format (SpecChangeFormat): How a change to a specification is proposed, under the key
            ``change-format``: ``in-place`` by default, or ``delta``.
    """

    SECTION: ClassVar[str] = "specs"
    OWNER_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"^(F[1-9][0-9]*|T[0-9]{2})$")
    UNSAFE_PATH: ClassVar[re.Pattern[str]] = re.compile(r"^/|^[A-Za-z]:|(^|/)\.\.(/|$)")

    owners: Dict[str, str] = Field(default_factory=dict, description="The owner of each code folder.")
    retro: SpecsRetroConfig = Field(default_factory=SpecsRetroConfig, description="The retro-spec settings.")
    change_format: SpecChangeFormat = Field(
        default=SpecChangeFormat.IN_PLACE, description="How a change to a specification is proposed."
    )

    @field_validator("owners", mode="before")
    def validate_owners(cls, value: JsonValue) -> JsonValue:
        """Check that the owners map safe code folders to owners, normalise the folders, and give ``None`` the default.

        Args:
            value (JsonValue): The raw owners.

        Returns:
            JsonValue: The owners with each folder written with ``/`` separators and no trailing ``/``, or an empty
                mapping for ``None``.

        Raises:
            SESpecsConfigInvalidOwners: If the value is not a mapping, a folder is empty or unsafe, appears twice
                once normalised, or an owner does not match ``OWNER_PATTERN``.
        """
        action = "Give a mapping of code folders, relative to the project root, to owners such as F3 or T07."
        if value is None:
            return {}
        if not isinstance(value, dict):
            raise SESpecsConfigInvalidOwners(f"Invalid owners: {value!r}.", action)
        owners: Dict[str, JsonValue] = {}
        for folder, owner in value.items():
            normal = folder.strip().replace("\\", "/").rstrip("/") if isinstance(folder, str) else ""
            if (
                not normal
                or cls.UNSAFE_PATH.search(normal) is not None
                or normal in owners
                or not isinstance(owner, str)
                or cls.OWNER_PATTERN.match(owner) is None
            ):
                raise SESpecsConfigInvalidOwners(f"Invalid owners: {value!r}.", action)
            owners[normal] = owner
        return owners

    @field_validator("retro", mode="before")
    def validate_retro(cls, value: Union[JsonValue, SpecsRetroConfig]) -> Union[JsonValue, SpecsRetroConfig]:
        """Check that the retro section is a mapping, and give ``None`` the default.

        Args:
            value (Union[JsonValue, SpecsRetroConfig]): The raw retro section.

        Returns:
            Union[JsonValue, SpecsRetroConfig]: The mapping, or a default section for ``None``.

        Raises:
            SESpecsConfigInvalidRetro: If the value is not a mapping.
        """
        if value is None:
            return SpecsRetroConfig()
        if isinstance(value, (dict, SpecsRetroConfig)):
            return value
        raise SESpecsConfigInvalidRetro(f"Invalid retro: {value!r}.", "Give a mapping with the keys folder and gate.")

    @field_validator("change_format", mode="before")
    def validate_change_format(cls, value: JsonValue) -> Union[JsonValue, SpecChangeFormat]:
        """Check that the change format is ``in-place`` or ``delta``, and give ``None`` the default.

        Args:
            value (JsonValue): The raw change format.

        Returns:
            Union[JsonValue, SpecChangeFormat]: The default format for ``None``, else the format.

        Raises:
            SESpecsConfigInvalidChangeFormat: If the value is not a string holding a format.
        """
        if value is None:
            return SpecChangeFormat.IN_PLACE
        if isinstance(value, SpecChangeFormat):
            return value
        if isinstance(value, str) and value.strip() in {change.value for change in SpecChangeFormat}:
            return SpecChangeFormat(value.strip())
        raise SESpecsConfigInvalidChangeFormat(f"Invalid change-format: {value!r}.", "Give in-place or delta.")
