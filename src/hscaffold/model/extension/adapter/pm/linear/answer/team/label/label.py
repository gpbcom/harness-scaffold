from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.linear.answer.answer import LinearAnswer
from hscaffold.model.extension.adapter.pm.linear.answer.team.label.exception import SELinearTeamLabelsAnswerInvalidTeam
from hscaffold.model.extension.adapter.pm.linear.label.holder.holder import LinearLabelHolder


class LinearTeamLabelsAnswer(LinearAnswer):
    """The ``data`` of ``TeamLabels`` (``LinearGraphqlClient.TEAM_LABELS``): ``{ team { labels { nodes pageInfo } } }``.

    Attributes:
        team (Optional[LinearLabelHolder]): The team and one page of its labels.

    Notes:
        ``team`` is ``None`` when no team has the id (the stand-in answers ``{"team": null}``).
    """

    team: Optional[LinearLabelHolder] = Field(default=None, description="The team and one page of its labels.")

    @field_validator("team", mode="before")
    def validate_team(cls, value: JsonValue) -> Optional[LinearLabelHolder]:
        """Check that the team is ``None``, a ``LinearLabelHolder`` or its mapping.

        Args:
            value (JsonValue): The raw team.

        Returns:
            Optional[LinearLabelHolder]: The team, or ``None``.

        Raises:
            SELinearTeamLabelsAnswerInvalidTeam: If the value is neither ``None``, a ``LinearLabelHolder``
                nor a mapping.
        """
        if value is None:
            return None
        if isinstance(value, LinearLabelHolder):
            return value
        if isinstance(value, dict):
            return LinearLabelHolder.model_validate(value)
        raise SELinearTeamLabelsAnswerInvalidTeam(
            f"Invalid team: {value!r}.",
            "Must be a label holder.",
        )
