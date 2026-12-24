from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.linear.answer.answer import LinearAnswer
from hscaffold.model.extension.adapter.pm.linear.answer.project.create.exception import (
    SELinearProjectCreateAnswerInvalidProjectCreate,
)
from hscaffold.model.extension.adapter.pm.linear.payload.project.project import LinearProjectPayload


class LinearProjectCreateAnswer(LinearAnswer):
    """The ``data`` of ``ProjectCreate`` (``LinearGraphqlClient.PROJECT_CREATE``): ``{ projectCreate { success project { id name state } } }``.

    Attributes:
        project_create (LinearProjectPayload): The payload of the mutation.
    """  # noqa: E501

    project_create: LinearProjectPayload = Field(description="The payload of the mutation.")

    @field_validator("project_create", mode="before")
    def validate_project_create(cls, value: JsonValue) -> LinearProjectPayload:
        """Check that the payload is a ``LinearProjectPayload`` or its mapping.

        Args:
            value (JsonValue): The raw payload.

        Returns:
            LinearProjectPayload: The payload.

        Raises:
            SELinearProjectCreateAnswerInvalidProjectCreate: If the value is neither a ``LinearProjectPayload``
                nor a mapping.
        """
        if isinstance(value, LinearProjectPayload):
            return value
        if isinstance(value, dict):
            return LinearProjectPayload.model_validate(value)
        raise SELinearProjectCreateAnswerInvalidProjectCreate(
            f"Invalid project create: {value!r}.",
            "Must be a project payload.",
        )
