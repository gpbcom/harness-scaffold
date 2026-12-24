from __future__ import annotations

# Standard library imports
from typing import Type

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.linear.account.user.user import LinearUser
from hscaffold.model.extension.adapter.pm.linear.answer.answer import LinearAnswer
from hscaffold.model.extension.adapter.pm.linear.answer.user.exception import SELinearUsersAnswerInvalidUsers
from hscaffold.model.extension.adapter.pm.linear.connection.page.page import LinearPage


class LinearUsersAnswer(LinearAnswer):
    """The ``data`` of ``Users`` (``LinearGraphqlClient.USERS``): ``{ users { nodes { id name displayName email active } pageInfo { ... } } }``.

    Attributes:
        users (LinearPage[LinearUser]): One page of the users of the workspace.
    """  # noqa: E501

    users: LinearPage[LinearUser] = Field(description="One page of the users of the workspace.")

    @field_validator("users", mode="before")
    def validate_users(cls, value: JsonValue) -> LinearPage[LinearUser]:
        """Check that the users is a ``LinearPage[LinearUser]`` or its mapping.

        Args:
            value (JsonValue): The raw users.

        Returns:
            LinearPage[LinearUser]: The users.

        Raises:
            SELinearUsersAnswerInvalidUsers: If the value is neither a ``LinearPage[LinearUser]`` nor a mapping.
        """
        model: Type[LinearPage[LinearUser]] = LinearPage[LinearUser]
        if isinstance(value, model):
            return value
        if isinstance(value, dict):
            return LinearPage[LinearUser].model_validate(value)
        raise SELinearUsersAnswerInvalidUsers(
            f"Invalid users: {value!r}.",
            "Must be a page of users.",
        )
