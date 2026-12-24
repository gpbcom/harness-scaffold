from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.query.viewer.exception import (
    SEViewerAnswerInvalidViewer,
)
from hscaffold.model.extension.adapter.pm.github.node.user.user import UserNode


class ViewerAnswer(GitHubAnswer):
    """The answer to the Viewer document: the account of the token.

    Attributes:
        DOCUMENT (ClassVar[str]): The operation name of the document.
        viewer (UserNode): The account of the token.
    """

    DOCUMENT: ClassVar[str] = "Viewer"

    viewer: UserNode = Field(description="The account of the token.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("viewer", mode="before")
    def validate_viewer(cls, value: JsonValue) -> JsonValue:
        """Check that the viewer is a UserNode object.

        Args:
            value (JsonValue): The raw viewer.

        Returns:
            JsonValue: The object unchanged, for pydantic to build.

        Raises:
            SEViewerAnswerInvalidViewer: If the value is not a UserNode object.
        """
        if not isinstance(value, (dict, UserNode)):
            raise SEViewerAnswerInvalidViewer(
                f"Invalid viewer: {value!r}.",
                "Must be a UserNode object.",
            )
        return value
