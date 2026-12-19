from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.interface.picture.exception import SEPictureConfigInvalidFolder


class PictureConfig(HarnessSection):
    """The folder of one kind of picture of the graphical interfaces, mock-ups or screenshots.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``gui`` for the base, set by each subclass.
        UNSAFE_PATH (ClassVar[re.Pattern[str]]): Matches an absolute path, a drive letter, a backslash or a ``..``
            segment.
        folder (Optional[str]): The folder, relative to the repository, or ``None`` for the default below the
            specifications folder.
    """

    SECTION: ClassVar[str] = "gui"
    UNSAFE_PATH: ClassVar[re.Pattern[str]] = re.compile(r"^/|^[A-Za-z]:|\\|(^|/)\.\.(/|$)")

    folder: Optional[str] = Field(
        default=None, description="The folder, relative to the repository, or the default below the specifications."
    )

    @field_validator("folder", mode="before")
    def validate_folder(cls, value: JsonValue) -> JsonValue:
        """Check that the folder is a safe relative path, and give ``None`` the default.

        Args:
            value (JsonValue): The raw folder.

        Returns:
            JsonValue: The stripped folder, or ``None``.

        Raises:
            SEPictureConfigInvalidFolder: If the value is not a safe, non-empty relative path.
        """
        if value is None:
            return None
        if isinstance(value, str) and value.strip() and cls.UNSAFE_PATH.search(value.strip()) is None:
            return value.strip()
        raise SEPictureConfigInvalidFolder(
            f"Invalid {cls.SECTION}.folder: {value!r}.",
            "Give a relative path inside the repository, without '..' or backslashes.",
        )
