from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.pm.github.comment.exception import SECommentResourceInvalidBody
from hscaffold.model.extension.adapter.pm.model import PmModel


class CommentResource(PmModel):
    """A comment of an issue as GitHub's REST API gives it, holding only the key the adapter reads.

    Attributes:
        body (str): The text of the comment, as sent, empty when GitHub gives none.

    Notes:
        - It answers ``GET`` and ``POST`` of ``/repos/{owner}/{repo}/issues/{number}/comments``.
        - The transport builds it with ``CommentResource.model_validate(value, extra="ignore")``, as
          ``MilestoneResource`` is built.
        - The body is neither stripped nor refused when empty: it is Markdown a person wrote, read back exactly.
    """

    body: str = Field(default="", description="The text of the comment.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("body", mode="before")
    def validate_body(cls, value: JsonValue) -> str:
        """Check that the body is a string or absent.

        Args:
            value (JsonValue): The raw body.

        Returns:
            str: The body unchanged, empty for ``None``.

        Raises:
            SECommentResourceInvalidBody: If the value is neither ``None`` nor a string.
        """
        if value is None:
            return ""
        if not isinstance(value, str):
            raise SECommentResourceInvalidBody(
                f"Invalid body: {type(value).__name__}.",
                "Must be a string or null.",
            )
        return value
