from __future__ import annotations

# Standard library imports
from datetime import datetime
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.extension.adapter.git.review.comment.exception import (
    SEReviewCommentInvalidAuthor,
    SEReviewCommentInvalidBody,
    SEReviewCommentInvalidChangedAt,
    SEReviewCommentInvalidEdited,
    SEReviewCommentInvalidId,
    SEReviewCommentInvalidLine,
    SEReviewCommentInvalidPath,
    SEReviewCommentInvalidPostedAt,
    SEReviewCommentInvalidThread,
    SEReviewCommentLineWithoutPath,
)


class ReviewComment(BaseModel):
    """One comment of a pull request.

    Attributes:
        LINE_MIN (int): The least line of an inline comment.
        id (str): The host's id of the comment.
        author (str): The login of the comment's author.
        body (str): The text as written, which is untrusted.
        path (Optional[str]): The file of an inline comment.
        line (Optional[int]): The line of an inline comment.
        thread (str): The id of the thread the comment belongs to.
        posted_at (datetime): When the comment was posted.
        edited (bool): Whether the comment was changed after it was posted.
        changed_at (Optional[datetime]): When the comment was last changed, if the host gives it.
    """

    LINE_MIN: ClassVar[int] = 1

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str = Field(description="The host's id of the comment.")
    author: str = Field(description="The login of the comment's author.")
    body: str = Field(default="", description="The text as written, which is untrusted.")
    path: Optional[str] = Field(default=None, description="The file of an inline comment.")
    line: Optional[int] = Field(default=None, description="The line of an inline comment.")
    thread: str = Field(description="The id of the thread the comment belongs to.")
    posted_at: datetime = Field(description="When the comment was posted.")
    edited: bool = Field(default=False, description="Whether the comment was changed after it was posted.")
    changed_at: Optional[datetime] = Field(
        default=None, description="When the comment was last changed, if the host gives it."
    )

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that the id is an integer or a non-empty string.

        Args:
            value (JsonValue): The raw id.

        Returns:
            str: The id as stripped text.

        Raises:
            SEReviewCommentInvalidId: If the value is neither an integer nor a non-empty string.
        """
        if isinstance(value, int) and not isinstance(value, bool):
            return str(value)
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SEReviewCommentInvalidId(
            f"Invalid id: {value!r}.",  # noqa: E501
            "Must be an integer or a non-empty string.",
        )

    @field_validator("author", mode="before")
    def validate_author(cls, value: JsonValue) -> str:
        """Check that the author is a non-empty string.

        Args:
            value (JsonValue): The raw author.

        Returns:
            str: The stripped login.

        Raises:
            SEReviewCommentInvalidAuthor: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEReviewCommentInvalidAuthor(
                f"Invalid author: {value!r}.",  # noqa: E501
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("body", mode="before")
    def validate_body(cls, value: JsonValue) -> str:
        """Check that the body is a string, and keep it as written.

        Args:
            value (JsonValue): The raw body.

        Returns:
            str: The body, or an empty string for ``None``.

        Raises:
            SEReviewCommentInvalidBody: If the value is not a string.
        """
        if value is None:
            return ""
        if not isinstance(value, str):
            raise SEReviewCommentInvalidBody(
                f"Invalid body: {value!r}.",  # noqa: E501
                "Must be a string.",
            )
        return value

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> Optional[str]:
        """Check that the path is ``None`` or a non-empty string.

        Args:
            value (JsonValue): The raw path.

        Returns:
            Optional[str]: The stripped path, or ``None``.

        Raises:
            SEReviewCommentInvalidPath: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEReviewCommentInvalidPath(
                f"Invalid path: {value!r}.",  # noqa: E501
                "Must be None or a non-empty string.",
            )
        return value.strip()

    @field_validator("line", mode="before")
    def validate_line(cls, value: JsonValue) -> Optional[int]:
        """Check that the line is ``None`` or an integer of at least the minimum.

        Args:
            value (JsonValue): The raw line.

        Returns:
            Optional[int]: The line, or ``None``.

        Raises:
            SEReviewCommentInvalidLine: If the value is neither ``None`` nor an integer of at least ``LINE_MIN``.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.LINE_MIN:
            raise SEReviewCommentInvalidLine(
                f"Invalid line: {value!r}.",  # noqa: E501
                f"Must be None or an integer of at least {cls.LINE_MIN}.",
            )
        return value

    @field_validator("thread", mode="before")
    def validate_thread(cls, value: JsonValue) -> str:
        """Check that the thread id is an integer or a non-empty string.

        Args:
            value (JsonValue): The raw thread.

        Returns:
            str: The thread as stripped text.

        Raises:
            SEReviewCommentInvalidThread: If the value is neither an integer nor a non-empty string.
        """
        if isinstance(value, int) and not isinstance(value, bool):
            return str(value)
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SEReviewCommentInvalidThread(
            f"Invalid thread: {value!r}.",  # noqa: E501
            "Must be an integer or a non-empty string.",
        )

    @field_validator("posted_at", mode="before")
    def validate_posted_at(cls, value: JsonValue) -> datetime:
        """Check that the posting date is a ``datetime`` or an ISO 8601 string.

        Args:
            value (JsonValue): The raw posted_at.

        Returns:
            datetime: The date.

        Raises:
            SEReviewCommentInvalidPostedAt: If the value is not a date.
        """
        if isinstance(value, datetime):
            return value
        if isinstance(value, str):
            try:
                return datetime.fromisoformat(value)
            except ValueError as error:
                raise SEReviewCommentInvalidPostedAt(
                    f"Invalid posted_at: {value!r}.",  # noqa: E501
                    "Must be a datetime or an ISO 8601 string.",
                ) from error
        raise SEReviewCommentInvalidPostedAt(
            f"Invalid posted_at: {value!r}.",  # noqa: E501
            "Must be a datetime or an ISO 8601 string.",
        )

    @field_validator("edited", mode="before")
    def validate_edited(cls, value: JsonValue) -> bool:
        """Check that the edited flag is a boolean.

        Args:
            value (JsonValue): The raw edited flag.

        Returns:
            bool: The flag, or ``False`` for ``None``.

        Raises:
            SEReviewCommentInvalidEdited: If the value is not a boolean.
        """
        if value is None:
            return False
        if not isinstance(value, bool):
            raise SEReviewCommentInvalidEdited(
                f"Invalid edited: {value!r}.",  # noqa: E501
                "Must be True or False.",
            )
        return value

    @field_validator("changed_at", mode="before")
    def validate_changed_at(cls, value: JsonValue) -> Optional[datetime]:
        """Check that the change date is ``None``, a ``datetime`` or an ISO 8601 string.

        Args:
            value (JsonValue): The raw changed_at.

        Returns:
            Optional[datetime]: The date, or ``None``.

        Raises:
            SEReviewCommentInvalidChangedAt: If the value is neither ``None`` nor a date.
        """
        if value is None:
            return None
        if isinstance(value, datetime):
            return value
        if isinstance(value, str):
            try:
                return datetime.fromisoformat(value)
            except ValueError as error:
                raise SEReviewCommentInvalidChangedAt(
                    f"Invalid changed_at: {value!r}.",  # noqa: E501
                    "Must be None, a datetime or an ISO 8601 string.",
                ) from error
        raise SEReviewCommentInvalidChangedAt(
            f"Invalid changed_at: {value!r}.",  # noqa: E501
            "Must be None, a datetime or an ISO 8601 string.",
        )

    @model_validator(mode="after")
    def validate_inline(self) -> ReviewComment:  # noqa: N804
        """Check that a comment with a line also names its file.

        Returns:
            ReviewComment: The comment.

        Raises:
            SEReviewCommentLineWithoutPath: If a line is given without a path.
        """
        if self.line is not None and self.path is None:
            raise SEReviewCommentLineWithoutPath(
                f"Invalid line: {self.line!r}.",  # noqa: E501
                "Must be None when path is None.",
            )
        return self
