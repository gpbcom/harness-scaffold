from __future__ import annotations

# Standard library imports
from typing import Dict, Union

# Third-party imports
from pydantic import ConfigDict, Field, JsonValue, ValidationError, field_serializer, field_validator

# First-party imports
from hscaffold.model.module.setup.interview.model import InterviewModel
from hscaffold.model.module.setup.interview.panel.brief.exception import (
    SEPanelBriefsInvalidRoles,
    SEPanelBriefsInvalidTechniques,
)
from hscaffold.model.module.setup.interview.panel.brief.role.exception import SEInvalidPanelRoleBriefsException
from hscaffold.model.module.setup.interview.panel.brief.role.role import PanelRoleBriefs
from hscaffold.model.module.setup.interview.panel.brief.technique.exception import (
    SEInvalidPanelTechniqueBriefsException,
)
from hscaffold.model.module.setup.interview.panel.brief.technique.technique import PanelTechniqueBriefs


class PanelBriefs(InterviewModel):
    """The brief each role agent and each technique agent is given.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        roles (PanelRoleBriefs): The brief of every role.
        techniques (PanelTechniqueBriefs): The brief of every technique.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    roles: PanelRoleBriefs = Field(description="The brief of every role.")
    techniques: PanelTechniqueBriefs = Field(description="The brief of every technique.")

    @field_validator("roles", mode="before")
    def validate_roles(cls, value: Union[JsonValue, PanelRoleBriefs]) -> PanelRoleBriefs:
        """Check that ``roles`` holds one non-empty brief for every role, and strip them.

        Args:
            value (Union[JsonValue, PanelRoleBriefs]): The raw input.

        Returns:
            PanelRoleBriefs: The stripped briefs.

        Raises:
            SEPanelBriefsInvalidRoles: If the value is no mapping, a key is no role, a brief is empty or a role has
                none.
        """
        refusal = SEPanelBriefsInvalidRoles(
            f"Invalid roles: {value!r}.",  # noqa: E501
            "Must give one non-empty brief to each role, and no other key.",
        )
        try:
            return PanelRoleBriefs.model_validate(value)
        except (SEInvalidPanelRoleBriefsException, ValidationError) as error:
            raise refusal from error

    @field_serializer("roles")
    def serialize_roles(self, roles: PanelRoleBriefs) -> Dict[str, str]:
        """Write ``roles`` back as the mapping of role to brief.

        Args:
            roles (PanelRoleBriefs): The briefs.

        Returns:
            Dict[str, str]: The brief of each role.
        """
        return roles.model_dump(mode="json", by_alias=True)

    @field_validator("techniques", mode="before")
    def validate_techniques(cls, value: Union[JsonValue, PanelTechniqueBriefs]) -> PanelTechniqueBriefs:
        """Check that ``techniques`` holds one non-empty brief for every technique, and strip them.

        Args:
            value (Union[JsonValue, PanelTechniqueBriefs]): The raw input.

        Returns:
            PanelTechniqueBriefs: The stripped briefs.

        Raises:
            SEPanelBriefsInvalidTechniques: If the value is no mapping, a key is no technique, a brief is empty or a
                technique has none.
        """
        refusal = SEPanelBriefsInvalidTechniques(
            f"Invalid techniques: {value!r}.",  # noqa: E501
            "Must give one non-empty brief to each technique, and no other key.",
        )
        try:
            return PanelTechniqueBriefs.model_validate(value)
        except (SEInvalidPanelTechniqueBriefsException, ValidationError) as error:
            raise refusal from error

    @field_serializer("techniques")
    def serialize_techniques(self, techniques: PanelTechniqueBriefs) -> Dict[str, str]:
        """Write ``techniques`` back as the mapping of technique to brief.

        Args:
            techniques (PanelTechniqueBriefs): The briefs.

        Returns:
            Dict[str, str]: The brief of each technique.
        """
        return techniques.model_dump(mode="json", by_alias=True)
