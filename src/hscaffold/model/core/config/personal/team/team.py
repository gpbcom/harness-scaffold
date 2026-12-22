from __future__ import annotations

# Standard library imports
from re import fullmatch
from typing import ClassVar, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.personal.team.exception import SEPersonalTeamInvalidMe


class PersonalTeam(HarnessSection):
    """The ``team`` section of the personal settings: who the person at this machine is.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``team``.
        ID_PATTERN (ClassVar[str]): The pattern an id of a person matches.
        me (Optional[str]): The id of a person of ``team.people``, or ``None`` when none is recorded.
    """

    SECTION: ClassVar[str] = "team"
    ID_PATTERN: ClassVar[str] = r"^[a-z0-9-]+$"

    me: Optional[str] = Field(default=None, description="The id of the person at this machine, in team.people.")

    @field_validator("me", mode="before")
    def validate_me(cls, value: JsonValue) -> JsonValue:
        """Check that the id is ``None`` or matches the pattern of an id.

        Args:
            value (JsonValue): The raw id.

        Returns:
            JsonValue: ``None``, or the stripped id.

        Raises:
            SEPersonalTeamInvalidMe: If the value is neither ``None`` nor a string that matches the pattern.
        """
        if value is None:
            return None
        if isinstance(value, str) and fullmatch(cls.ID_PATTERN, value.strip()):
            return value.strip()
        raise SEPersonalTeamInvalidMe(
            "Invalid team.me: not the id of a person.",
            "Give an id of lower-case letters, digits and hyphens, as in team.people.",
        )
