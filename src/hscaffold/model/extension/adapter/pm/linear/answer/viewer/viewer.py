from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.linear.account.account import LinearAccount
from hscaffold.model.extension.adapter.pm.linear.answer.answer import LinearAnswer
from hscaffold.model.extension.adapter.pm.linear.answer.viewer.exception import SELinearViewerAnswerInvalidViewer


class LinearViewerAnswer(LinearAnswer):
    """The ``data`` of ``Viewer`` (``LinearGraphqlClient.VIEWER``): ``{ viewer { id name displayName email } }``.

    Attributes:
        viewer (LinearAccount): The user the token belongs to.
    """

    viewer: LinearAccount = Field(description="The user the token belongs to.")

    @field_validator("viewer", mode="before")
    def validate_viewer(cls, value: JsonValue) -> LinearAccount:
        """Check that the viewer is a ``LinearAccount`` or its mapping.

        Args:
            value (JsonValue): The raw viewer.

        Returns:
            LinearAccount: The viewer.

        Raises:
            SELinearViewerAnswerInvalidViewer: If the value is neither a ``LinearAccount`` nor a mapping.
        """
        if isinstance(value, LinearAccount):
            return value
        if isinstance(value, dict):
            return LinearAccount.model_validate(value)
        raise SELinearViewerAnswerInvalidViewer(
            f"Invalid viewer: {value!r}.",
            "Must be an account.",
        )
