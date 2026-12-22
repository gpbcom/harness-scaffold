from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.personal.exception import SEPersonalSettingsInvalidTeam
from hscaffold.model.core.config.personal.team.team import PersonalTeam


class PersonalSettings(HarnessSection):
    """The personal settings of the person at the machine, kept outside the repository.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the model, empty at the root.
        team (PersonalTeam): The personal ``team`` section.
    """

    SECTION: ClassVar[str] = ""

    team: PersonalTeam = Field(default=PersonalTeam(), description="The personal team section.")

    @field_validator("team", mode="before")
    def validate_team(cls, value: JsonValue) -> JsonValue:
        """Check that the team is a mapping, a PersonalTeam or ``None``.

        Args:
            value (JsonValue): The raw team.

        Returns:
            JsonValue: The value, or an empty mapping, so the default team, for ``None``.

        Raises:
            SEPersonalSettingsInvalidTeam: If the value is none of these.
        """
        if value is None:
            return {}
        if isinstance(value, (dict, PersonalTeam)):
            return value
        raise SEPersonalSettingsInvalidTeam(
            f"Invalid team: a {type(value).__name__} where a mapping is expected.",
            "Use a mapping with the key me.",
        )
