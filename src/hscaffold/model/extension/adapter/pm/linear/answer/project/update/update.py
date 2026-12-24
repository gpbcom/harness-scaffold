from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.linear.answer.answer import LinearAnswer
from hscaffold.model.extension.adapter.pm.linear.answer.project.update.exception import (
    SELinearProjectUpdateAnswerInvalidProjectUpdate,
)
from hscaffold.model.extension.adapter.pm.linear.payload.project.project import LinearProjectPayload


class LinearProjectUpdateAnswer(LinearAnswer):
    """The ``data`` of ``ProjectUpdate`` (``LinearGraphqlClient.PROJECT_UPDATE``): ``{ projectUpdate { success project { id name state } } }``.

    Attributes:
        project_update (LinearProjectPayload): The payload of the mutation.
    """  # noqa: E501

    project_update: LinearProjectPayload = Field(description="The payload of the mutation.")

    @field_validator("project_update", mode="before")
    def validate_project_update(cls, value: JsonValue) -> LinearProjectPayload:
        """Check that the payload is a ``LinearProjectPayload`` or its mapping.

        Args:
            value (JsonValue): The raw payload.

        Returns:
            LinearProjectPayload: The payload.

        Raises:
            SELinearProjectUpdateAnswerInvalidProjectUpdate: If the value is neither a ``LinearProjectPayload``
                nor a mapping.
        """
        if isinstance(value, LinearProjectPayload):
            return value
        if isinstance(value, dict):
            return LinearProjectPayload.model_validate(value)
        raise SELinearProjectUpdateAnswerInvalidProjectUpdate(
            f"Invalid project update: {value!r}.",
            "Must be a project payload.",
        )
