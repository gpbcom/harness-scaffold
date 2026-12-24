from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.project.item.exception import (
    SEAddProjectItemAnswerInvalidAddProjectV2ItemById,
)
from hscaffold.model.extension.adapter.pm.github.payload.item.item import ItemPayload


class AddProjectItemAnswer(GitHubAnswer):
    """The answer to the AddProjectItem document: the project item of the issue.

    Attributes:
        DOCUMENT (ClassVar[str]): The operation name of the document.
        add_project_v2_item_by_id (ItemPayload): The project item of the issue.
    """

    DOCUMENT: ClassVar[str] = "AddProjectItem"

    add_project_v2_item_by_id: ItemPayload = Field(description="The project item of the issue.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("add_project_v2_item_by_id", mode="before")
    def validate_add_project_v2_item_by_id(cls, value: JsonValue) -> JsonValue:
        """Check that the add project v2 item by id is an object.

        Args:
            value (JsonValue): The raw add project v2 item by id.

        Returns:
            JsonValue: The object unchanged, for pydantic to build.

        Raises:
            SEAddProjectItemAnswerInvalidAddProjectV2ItemById: If the value is not a ItemPayload object.
        """
        if not isinstance(value, (dict, ItemPayload)):
            raise SEAddProjectItemAnswerInvalidAddProjectV2ItemById(
                f"Invalid add project v2 item by id: {value!r}.",
                "Must be a ItemPayload object.",
            )
        return value
