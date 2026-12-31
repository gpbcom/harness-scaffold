from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict

# Third-party imports
from pydantic import Field, JsonValue, SerializerFunctionWrapHandler, field_validator, model_serializer

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.personal.exception import (
    SEPersonalSettingsInvalidMethod,
    SEPersonalSettingsInvalidTeam,
)
from hscaffold.model.core.config.personal.method.method import PersonalMethod
from hscaffold.model.core.config.personal.team.team import PersonalTeam


class PersonalSettings(HarnessSection):
    """The personal settings of the person at the machine, kept outside the repository.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the model, empty at the root.
        team (PersonalTeam): The personal ``team`` section.
        method (PersonalMethod): The personal ``method`` section.
    """

    SECTION: ClassVar[str] = ""

    team: PersonalTeam = Field(default=PersonalTeam(), description="The personal team section.")
    method: PersonalMethod = Field(default=PersonalMethod(), description="The personal method section.")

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

    @field_validator("method", mode="before")
    def validate_method(cls, value: JsonValue) -> JsonValue:
        """Check that the method is a mapping, a PersonalMethod or ``None``.

        Args:
            value (JsonValue): The raw method.

        Returns:
            JsonValue: The value, or an empty mapping, so the default method, for ``None``.

        Raises:
            SEPersonalSettingsInvalidMethod: If the value is none of these.
        """
        if value is None:
            return {}
        if isinstance(value, (dict, PersonalMethod)):
            return value
        raise SEPersonalSettingsInvalidMethod(
            f"Invalid method: a {type(value).__name__} where a mapping is expected.",
            "Use a mapping with the keys workflow, overrides-dir and rules.",
        )

    @model_serializer(mode="wrap")
    def serialize_settings(self, handler: SerializerFunctionWrapHandler) -> Dict[str, JsonValue]:
        """Leave the ``method`` key out while the person set nothing of it.

        Args:
            handler (Callable): The default serialiser.

        Returns:
            Dict[str, JsonValue]: The dump, without an empty ``method`` section.
        """
        data = handler(self)
        return {key: item for key, item in data.items() if key != "method" or not self.method.empty}
