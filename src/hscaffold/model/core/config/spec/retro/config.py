from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.spec.retro.exception import (
    SESpecsRetroConfigInvalidFolder,
    SESpecsRetroConfigInvalidGate,
)


class SpecsRetroConfig(HarnessSection):
    """The ``specs.retro`` section of harness.yaml, which says where the retro-specs go and whether they gate.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``specs.retro``.
        UNSAFE_PATH (ClassVar[re.Pattern[str]]): Matches an absolute path, a drive letter, a backslash or a ``..``
            segment.
        folder (str): The folder of the retro-specs, relative to the project root, with ``/`` separators and no
            trailing ``/``.
        gate (bool): Whether the code a change adds must be specified.
    """

    SECTION: ClassVar[str] = "specs.retro"
    UNSAFE_PATH: ClassVar[re.Pattern[str]] = re.compile(r"^/|^[A-Za-z]:|\\|(^|/)\.\.(/|$)")

    folder: str = Field(default="docs/harness/retro-specs", description="The folder of the retro-specs.")
    gate: bool = Field(default=True, description="Whether the code a change adds must be specified.")

    @field_validator("folder", mode="before")
    def validate_folder(cls, value: JsonValue) -> JsonValue:
        """Check that the folder is a safe relative path, and give ``None`` the default.

        Args:
            value (JsonValue): The raw folder.

        Returns:
            JsonValue: The stripped path, or the default for ``None``.

        Raises:
            SESpecsRetroConfigInvalidFolder: If the value is not a safe relative path without a trailing slash.
        """
        if value is None:
            return cls.model_fields["folder"].default
        if (
            isinstance(value, str)
            and value.strip()
            and cls.UNSAFE_PATH.search(value.strip()) is None
            and not value.strip().endswith("/")
        ):
            return value.strip()
        raise SESpecsRetroConfigInvalidFolder(
            f"Invalid folder: {value!r}.",
            "Give a relative path inside the repository, without '..', backslashes or a trailing '/'.",
        )

    @field_validator("gate", mode="before")
    def validate_gate(cls, value: JsonValue) -> JsonValue:
        """Check that ``gate`` is a boolean, and give ``None`` the default.

        Args:
            value (JsonValue): The raw flag.

        Returns:
            JsonValue: The boolean, or the default for ``None``.

        Raises:
            SESpecsRetroConfigInvalidGate: If the value is not a boolean.
        """
        if value is None:
            return cls.model_fields["gate"].default
        if isinstance(value, bool):
            return value
        raise SESpecsRetroConfigInvalidGate(f"Invalid gate: {value!r}.", "Give true or false.")
