from __future__ import annotations

# Standard library imports
from re import fullmatch
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.board.watch.comment.exception import (
    SEWatchedCommentInvalidAllowed,
    SEWatchedCommentInvalidAuthor,
    SEWatchedCommentInvalidBodySha,
    SEWatchedCommentInvalidFixSha,
    SEWatchedCommentInvalidId,
    SEWatchedCommentInvalidLine,
    SEWatchedCommentInvalidOutcome,
    SEWatchedCommentInvalidPath,
    SEWatchedCommentInvalidReason,
    SEWatchedCommentInvalidVerdict,
    SEWatchedCommentLineWithoutPath,
    SEWatchedCommentVerdictMissing,
)
from hscaffold.model.module.board.watch.enums import CommentOutcome, CommentVerdict


class WatchedComment(BaseModel):
    """One comment of a watched pull request, without its body (E-F6-04, REQ-T08-08).

    Attributes:
        LINE_MIN (ClassVar[int]): The first line of a file.
        BODY_SHA_PATTERN (ClassVar[str]): The shape of a SHA-256 in hexadecimal.
        FIX_SHA_PATTERN (ClassVar[str]): The shape of a commit id.
        model_config (ConfigDict): Forbids extra keys, freezes the model and reads aliases and field names.
        id (str): The id of the comment on the host.
        author (str): The account that wrote it.
        allowed (bool): Whether its author may ask for changes.
        path (Optional[str]): The file it is on.
        line (Optional[int]): The line it is on.
        body_sha (str): The SHA-256 of its body.
        verdict (Optional[CommentVerdict]): How it is classified.
        reason (str): Why it has its verdict.
        outcome (CommentOutcome): What became of it.
        fix_sha (Optional[str]): The commit that fixes it.
    """

    LINE_MIN: ClassVar[int] = 1
    BODY_SHA_PATTERN: ClassVar[str] = r"^[0-9a-f]{64}$"
    FIX_SHA_PATTERN: ClassVar[str] = r"^[0-9a-f]{7,40}$"

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)

    id: str = Field(description="The id of the comment on the host.")
    author: str = Field(description="The account that wrote it.")
    allowed: bool = Field(description="Whether its author may ask for changes.")
    path: Optional[str] = Field(default=None, description="The file it is on.")
    line: Optional[int] = Field(default=None, description="The line it is on.")
    body_sha: str = Field(alias="body-sha", description="The SHA-256 of its body.")
    verdict: Optional[CommentVerdict] = Field(default=None, description="How it is classified.")
    reason: str = Field(default="", description="Why it has its verdict.")
    outcome: CommentOutcome = Field(default=CommentOutcome.PENDING, description="What became of it.")
    fix_sha: Optional[str] = Field(default=None, alias="fix-sha", description="The commit that fixes it.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that ``id`` is a non-empty string or an integer, and give its stripped text.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The id as text.

        Raises:
            SEWatchedCommentInvalidId: If the value is refused.
        """
        if isinstance(value, int) and not isinstance(value, bool):
            return str(value)
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEWatchedCommentInvalidId(f"Invalid id: {value!r}.", "Must be a non-empty string or an integer.")
        return text

    @field_validator("author", mode="before")
    def validate_author(cls, value: JsonValue) -> str:
        """Check that ``author`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEWatchedCommentInvalidAuthor: If the value is refused.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEWatchedCommentInvalidAuthor(f"Invalid author: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("allowed", mode="before")
    def validate_allowed(cls, value: JsonValue) -> bool:
        """Check that ``allowed`` is a boolean.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The boolean.

        Raises:
            SEWatchedCommentInvalidAllowed: If the value is refused.
        """
        if not isinstance(value, bool):
            raise SEWatchedCommentInvalidAllowed(f"Invalid allowed: {value!r}.", "Must be true or false.")
        return value

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> Optional[str]:
        """Check that ``path`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEWatchedCommentInvalidPath: If the value is refused.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEWatchedCommentInvalidPath(f"Invalid path: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("line", mode="before")
    def validate_line(cls, value: JsonValue) -> Optional[int]:
        """Check that ``line`` is an integer of at least ``LINE_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[int]: The line, or ``None``.

        Raises:
            SEWatchedCommentInvalidLine: If the value is refused.
        """
        if value is None:
            return None
        if not isinstance(value, int) or isinstance(value, bool) or value < cls.LINE_MIN:
            raise SEWatchedCommentInvalidLine(
                f"Invalid line: {value!r}.", f"Must be an integer of at least {cls.LINE_MIN}."
            )
        return value

    @field_validator("body_sha", mode="before")
    def validate_body_sha(cls, value: JsonValue) -> str:
        """Check that ``body_sha`` matches ``BODY_SHA_PATTERN`` and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEWatchedCommentInvalidBodySha: If the value is refused.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not fullmatch(cls.BODY_SHA_PATTERN, text):
            raise SEWatchedCommentInvalidBodySha(
                f"Invalid body_sha: {value!r}.", "Must be 64 lowercase hexadecimal characters."
            )
        return text

    @field_validator("verdict", mode="before")
    def validate_verdict(cls, value: JsonValue) -> Optional[CommentVerdict]:
        """Check that ``verdict`` is a ``CommentVerdict`` or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[CommentVerdict]: The member.

        Raises:
            SEWatchedCommentInvalidVerdict: If the value is refused.
        """
        if value is None:
            return None
        allowed = [member.value for member in CommentVerdict]
        if isinstance(value, str) and value in allowed:
            return CommentVerdict(value)
        raise SEWatchedCommentInvalidVerdict(f"Invalid verdict: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("reason", mode="before")
    def validate_reason(cls, value: JsonValue) -> str:
        """Check that ``reason`` is a string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text, which may be empty.

        Raises:
            SEWatchedCommentInvalidReason: If the value is refused.
        """
        if value is None:
            return ""
        if not isinstance(value, str):
            raise SEWatchedCommentInvalidReason(f"Invalid reason: {value!r}.", "Must be a string.")
        return value.strip()

    @field_validator("outcome", mode="before")
    def validate_outcome(cls, value: JsonValue) -> CommentOutcome:
        """Check that ``outcome`` is a ``CommentOutcome`` or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            CommentOutcome: The member.

        Raises:
            SEWatchedCommentInvalidOutcome: If the value is refused.
        """
        if value is None:
            return CommentOutcome.PENDING
        allowed = [member.value for member in CommentOutcome]
        if isinstance(value, str) and value in allowed:
            return CommentOutcome(value)
        raise SEWatchedCommentInvalidOutcome(f"Invalid outcome: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("fix_sha", mode="before")
    def validate_fix_sha(cls, value: JsonValue) -> Optional[str]:
        """Check that ``fix_sha`` matches ``FIX_SHA_PATTERN`` and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEWatchedCommentInvalidFixSha: If the value is refused.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not fullmatch(cls.FIX_SHA_PATTERN, text):
            raise SEWatchedCommentInvalidFixSha(
                f"Invalid fix_sha: {value!r}.", "Must be 7 to 40 lowercase hexadecimal characters."
            )
        return text

    @model_validator(mode="after")
    def validate_consistency(self) -> WatchedComment:  # noqa: N804
        """Check that a line comes with a path, and that only a pending comment has no verdict.

        Returns:
            WatchedComment: The model.

        Raises:
            SEWatchedCommentLineWithoutPath: If there is a line and no path.
            SEWatchedCommentVerdictMissing: If there is no verdict and the outcome is not pending.
        """
        if self.line is not None and self.path is None:
            raise SEWatchedCommentLineWithoutPath(f"Invalid line: {self.line!r}.", "Must come with a path.")
        if self.verdict is None and self.outcome is not CommentOutcome.PENDING:
            raise SEWatchedCommentVerdictMissing(
                f"Invalid verdict of the comment {self.id!r}: None.",
                f"Must be set when the outcome is {self.outcome.value}.",
            )
        return self
