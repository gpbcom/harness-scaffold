from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.query.user.exception import (
    SEUserAnswerInvalidUser,
)
from hscaffold.model.extension.adapter.pm.github.node.user.user import UserNode


class UserAnswer(GitHubAnswer):
    """The answer to the User document: the user of a login, None when GitHub has none.

    Attributes:
        DOCUMENT (ClassVar[str]): The operation name of the document.
        user (Optional[UserNode]): The user of the login, None when GitHub has none.
    """

    DOCUMENT: ClassVar[str] = "User"

    user: Optional[UserNode] = Field(default=None, description="The user of the login.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("user", mode="before")
    def validate_user(cls, value: JsonValue) -> JsonValue:
        """Check that the user is absent or an object.

        Args:
            value (JsonValue): The raw user.

        Returns:
            JsonValue: ``None`` when it is absent or an empty object, else the object unchanged, for pydantic to build.

        Raises:
            SEUserAnswerInvalidUser: If the value is neither ``None`` nor a UserNode object.

        Notes:
            - GitHub answers an empty object for a node of a type the fragment does not select, so it becomes ``None``.
        """
        if value is None or value == {}:
            return None
        if not isinstance(value, (dict, UserNode)):
            raise SEUserAnswerInvalidUser(
                f"Invalid user: {value!r}.",
                "Must be a UserNode object or null.",
            )
        return value
