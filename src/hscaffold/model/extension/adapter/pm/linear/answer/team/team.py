from __future__ import annotations

# Standard library imports
from typing import Type

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.linear.answer.answer import LinearAnswer
from hscaffold.model.extension.adapter.pm.linear.answer.team.exception import (
    SELinearTeamAnswerInvalidOrganization,
    SELinearTeamAnswerInvalidTeams,
)
from hscaffold.model.extension.adapter.pm.linear.connection.connection import LinearConnection
from hscaffold.model.extension.adapter.pm.linear.organization.organization import LinearOrganization
from hscaffold.model.extension.adapter.pm.linear.team.team import LinearTeam


class LinearTeamAnswer(LinearAnswer):
    """The ``data`` of ``Team`` (``LinearGraphqlClient.TEAM``): ``{ organization { urlKey } teams { nodes { ...team } } }``.

    Attributes:
        organization(LinearOrganization): The organisation of the token.
        teams (LinearConnection[LinearTeam]): The teams the document selects.
    """  # noqa: E501

    organization: LinearOrganization = Field(description="The organisation of the token.")
    teams: LinearConnection[LinearTeam] = Field(description="The teams the document selects.")

    @field_validator("organization", mode="before")
    def validate_organization(cls, value: JsonValue) -> LinearOrganization:
        """Check that the organisation is a ``LinearOrganization`` or its mapping.

        Args:
            value (JsonValue): The raw organisation.

        Returns:
            LinearOrganization: The organisation.

        Raises:
            SELinearTeamAnswerInvalidOrganization: If the value is neither a ``LinearOrganization`` nor a mapping.
        """
        if isinstance(value, LinearOrganization):
            return value
        if isinstance(value, dict):
            return LinearOrganization.model_validate(value)
        raise SELinearTeamAnswerInvalidOrganization(
            f"Invalid organization: {value!r}.",
            "Must be an organisation.",
        )

    @field_validator("teams", mode="before")
    def validate_teams(cls, value: JsonValue) -> LinearConnection[LinearTeam]:
        """Check that the teams is a ``LinearConnection[LinearTeam]`` or its mapping.

        Args:
            value (JsonValue): The raw teams.

        Returns:
            LinearConnection[LinearTeam]: The teams.

        Raises:
            SELinearTeamAnswerInvalidTeams: If the value is neither a ``LinearConnection[LinearTeam]`` nor a mapping.
        """
        model: Type[LinearConnection[LinearTeam]] = LinearConnection[LinearTeam]
        if isinstance(value, model):
            return value
        if isinstance(value, dict):
            return LinearConnection[LinearTeam].model_validate(value)
        raise SELinearTeamAnswerInvalidTeams(
            f"Invalid teams: {value!r}.",
            "Must be a connection of teams.",
        )
