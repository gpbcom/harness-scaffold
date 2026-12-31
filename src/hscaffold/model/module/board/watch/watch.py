from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from re import ASCII, fullmatch
from typing import ClassVar, List, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.extension.adapter.git.enums import CheckState, ReviewState
from hscaffold.model.module.board.watch.comment.comment import WatchedComment
from hscaffold.model.module.board.watch.enums import MergeStatus
from hscaffold.model.module.board.watch.exception import (
    SEPullRequestWatchDuplicateComment,
    SEPullRequestWatchInvalidAutomerge,
    SEPullRequestWatchInvalidBase,
    SEPullRequestWatchInvalidChecks,
    SEPullRequestWatchInvalidComments,
    SEPullRequestWatchInvalidDraft,
    SEPullRequestWatchInvalidFailedChecks,
    SEPullRequestWatchInvalidHead,
    SEPullRequestWatchInvalidHeadSha,
    SEPullRequestWatchInvalidMerge,
    SEPullRequestWatchInvalidNumber,
    SEPullRequestWatchInvalidReadAt,
    SEPullRequestWatchInvalidReview,
    SEPullRequestWatchInvalidRound,
    SEPullRequestWatchInvalidTicket,
    SEPullRequestWatchInvalidTitle,
    SEPullRequestWatchInvalidUrl,
    SEPullRequestWatchRoundUnknownComment,
)
from hscaffold.model.module.board.watch.round.round import FixRound


class PullRequestWatch(BaseModel):
    """What the engine read of one open pull request (E-F6-04).

    Attributes:
        NUMBER_MIN (ClassVar[int]): The first number of a pull request.
        TICKET_PATTERN (ClassVar[str]): The shape of a ticket ID.
        SHA_PATTERN (ClassVar[str]): The shape of a commit id.
        model_config (ConfigDict): Forbids extra keys, freezes the model and reads aliases and field names.
        number (int): The number of the pull request.
        url (str): Its address.
        title (Optional[str]): Its title.
        ticket (Optional[str]): The ticket it delivers.
        head (str): The branch to merge.
        base (str): The branch it merges into.
        head_sha (Optional[str]): The last commit of its head.
        draft (bool): Whether it is a draft.
        automerge (bool): Whether it merges by itself.
        checks (CheckState): The state of its checks.
        failed_checks (List[str]): The names of the checks that failed.
        review (ReviewState): Its review decision.
        merge (MergeStatus): Whether it will merge, or what holds it.
        comments (List[WatchedComment]): Its comments.
        round (Optional[FixRound]): The current round of fixes.
        read_at (datetime): When it was read, in UTC.
    """

    NUMBER_MIN: ClassVar[int] = 1
    TICKET_PATTERN: ClassVar[str] = r"^T\d+\.\d+$"
    SHA_PATTERN: ClassVar[str] = r"^[0-9a-f]{7,40}$"

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)

    number: int = Field(description="The number of the pull request.")
    url: str = Field(description="Its address.")
    title: Optional[str] = Field(default=None, description="Its title.")
    ticket: Optional[str] = Field(default=None, description="The ticket it delivers.")
    head: str = Field(description="The branch to merge.")
    base: str = Field(description="The branch it merges into.")
    head_sha: Optional[str] = Field(default=None, alias="head-sha", description="The last commit of its head.")
    draft: bool = Field(description="Whether it is a draft.")
    automerge: bool = Field(description="Whether it merges by itself.")
    checks: CheckState = Field(description="The state of its checks.")
    failed_checks: List[str] = Field(
        default_factory=list, alias="failed-checks", description="The names of the checks that failed."
    )
    review: ReviewState = Field(description="Its review decision.")
    merge: MergeStatus = Field(description="Whether it will merge, or what holds it.")
    comments: List[WatchedComment] = Field(default_factory=list, description="Its comments.")
    round: Optional[FixRound] = Field(default=None, description="The current round of fixes.")
    read_at: datetime = Field(alias="read-at", description="When it was read, in UTC.")

    @field_validator("number", mode="before")
    def validate_number(cls, value: JsonValue) -> int:
        """Check that ``number`` is an integer of at least ``NUMBER_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The number.

        Raises:
            SEPullRequestWatchInvalidNumber: If the value is refused.
        """
        if not isinstance(value, int) or isinstance(value, bool) or value < cls.NUMBER_MIN:
            raise SEPullRequestWatchInvalidNumber(
                f"Invalid number: {value!r}.", f"Must be an integer of at least {cls.NUMBER_MIN}."
            )
        return value

    @field_validator("url", mode="before")
    def validate_url(cls, value: JsonValue) -> str:
        """Check that ``url`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEPullRequestWatchInvalidUrl: If the value is refused.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEPullRequestWatchInvalidUrl(f"Invalid url: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("title", mode="before")
    def validate_title(cls, value: JsonValue) -> Optional[str]:
        """Check that ``title`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEPullRequestWatchInvalidTitle: If the value is refused.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEPullRequestWatchInvalidTitle(f"Invalid title: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("ticket", mode="before")
    def validate_ticket(cls, value: JsonValue) -> Optional[str]:
        """Check that ``ticket`` matches ``TICKET_PATTERN`` and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEPullRequestWatchInvalidTicket: If the value is refused.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not fullmatch(cls.TICKET_PATTERN, text, ASCII):
            raise SEPullRequestWatchInvalidTicket(f"Invalid ticket: {value!r}.", "Must be a ticket ID.")
        return text

    @field_validator("head", mode="before")
    def validate_head(cls, value: JsonValue) -> str:
        """Check that ``head`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEPullRequestWatchInvalidHead: If the value is refused.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEPullRequestWatchInvalidHead(f"Invalid head: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("base", mode="before")
    def validate_base(cls, value: JsonValue) -> str:
        """Check that ``base`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEPullRequestWatchInvalidBase: If the value is refused.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEPullRequestWatchInvalidBase(f"Invalid base: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("head_sha", mode="before")
    def validate_head_sha(cls, value: JsonValue) -> Optional[str]:
        """Check that ``head_sha`` matches ``SHA_PATTERN`` and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The stripped text, or ``None``.

        Raises:
            SEPullRequestWatchInvalidHeadSha: If the value is refused.
        """
        if value is None:
            return None
        text = value.strip() if isinstance(value, str) else ""
        if not fullmatch(cls.SHA_PATTERN, text):
            raise SEPullRequestWatchInvalidHeadSha(
                f"Invalid head_sha: {value!r}.", "Must be 7 to 40 lowercase hexadecimal characters."
            )
        return text

    @field_validator("draft", mode="before")
    def validate_draft(cls, value: JsonValue) -> bool:
        """Check that ``draft`` is a boolean.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The boolean.

        Raises:
            SEPullRequestWatchInvalidDraft: If the value is refused.
        """
        if not isinstance(value, bool):
            raise SEPullRequestWatchInvalidDraft(f"Invalid draft: {value!r}.", "Must be true or false.")
        return value

    @field_validator("automerge", mode="before")
    def validate_automerge(cls, value: JsonValue) -> bool:
        """Check that ``automerge`` is a boolean.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The boolean.

        Raises:
            SEPullRequestWatchInvalidAutomerge: If the value is refused.
        """
        if not isinstance(value, bool):
            raise SEPullRequestWatchInvalidAutomerge(f"Invalid automerge: {value!r}.", "Must be true or false.")
        return value

    @field_validator("checks", mode="before")
    def validate_checks(cls, value: JsonValue) -> CheckState:
        """Check that ``checks`` is a ``CheckState`` or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            CheckState: The member.

        Raises:
            SEPullRequestWatchInvalidChecks: If the value is refused.
        """
        allowed = [member.value for member in CheckState]
        if isinstance(value, str) and value in allowed:
            return CheckState(value)
        raise SEPullRequestWatchInvalidChecks(f"Invalid checks: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("failed_checks", mode="before")
    def validate_failed_checks(cls, value: JsonValue) -> List[str]:
        """Check that ``failed_checks`` is a list of non-empty strings and strip each.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped texts.

        Raises:
            SEPullRequestWatchInvalidFailedChecks: If the value is refused.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)):
            raise SEPullRequestWatchInvalidFailedChecks(
                f"Invalid failed_checks: {value!r}.", "Must be a list of non-empty strings."
            )
        texts = [item.strip() for item in value if isinstance(item, str) and item.strip()]
        if len(texts) != len(value):
            raise SEPullRequestWatchInvalidFailedChecks(
                f"Invalid failed_checks: {value!r}.", "Must be a list of non-empty strings."
            )
        return texts

    @field_validator("review", mode="before")
    def validate_review(cls, value: JsonValue) -> ReviewState:
        """Check that ``review`` is a ``ReviewState`` or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            ReviewState: The member.

        Raises:
            SEPullRequestWatchInvalidReview: If the value is refused.
        """
        allowed = [member.value for member in ReviewState]
        if isinstance(value, str) and value in allowed:
            return ReviewState(value)
        raise SEPullRequestWatchInvalidReview(f"Invalid review: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("merge", mode="before")
    def validate_merge(cls, value: JsonValue) -> MergeStatus:
        """Check that ``merge`` is a ``MergeStatus`` or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            MergeStatus: The member.

        Raises:
            SEPullRequestWatchInvalidMerge: If the value is refused.
        """
        allowed = [member.value for member in MergeStatus]
        if isinstance(value, str) and value in allowed:
            return MergeStatus(value)
        raise SEPullRequestWatchInvalidMerge(f"Invalid merge: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("comments", mode="before")
    def validate_comments(cls, value: JsonValue) -> JsonValue:
        """Check that ``comments`` is a list of comments or their mappings.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The items, for Pydantic to build.

        Raises:
            SEPullRequestWatchInvalidComments: If the value is refused.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (dict, WatchedComment)) for item in value):
            raise SEPullRequestWatchInvalidComments(f"Invalid comments: {value!r}.", "Must be a list of comments.")
        return list(value)

    @field_validator("round", mode="before")
    def validate_round(cls, value: JsonValue) -> JsonValue:
        """Check that ``round`` is a fix round or its mapping.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The round, for Pydantic to build, or ``None``.

        Raises:
            SEPullRequestWatchInvalidRound: If the value is refused.
        """
        if value is not None and not isinstance(value, (dict, FixRound)):
            raise SEPullRequestWatchInvalidRound(f"Invalid round: {value!r}.", "Must be a fix round.")
        return value

    @field_validator("read_at", mode="before")
    def validate_read_at(cls, value: JsonValue) -> datetime:
        """Check that ``read_at`` is a timezone-aware time and convert it to UTC.

        Args:
            value (JsonValue): The raw input.

        Returns:
            datetime: The time in UTC.

        Raises:
            SEPullRequestWatchInvalidReadAt: If the value is refused.
        """
        parsed: Union[JsonValue, datetime] = value
        if isinstance(value, str):
            try:
                parsed = datetime.fromisoformat(value.strip())
            except ValueError:
                parsed = None
        if not isinstance(parsed, datetime) or parsed.utcoffset() is None:
            raise SEPullRequestWatchInvalidReadAt(f"Invalid read_at: {value!r}.", "Must be a time with its timezone.")
        return parsed.astimezone(UTC)

    @model_validator(mode="after")
    def validate_consistency(self) -> PullRequestWatch:  # noqa: N804
        """Check that the comments have distinct ids, and that the round names only comments of the watch.

        Returns:
            PullRequestWatch: The model.

        Raises:
            SEPullRequestWatchDuplicateComment: If two comments share an id.
            SEPullRequestWatchRoundUnknownComment: If the round names an id no comment has.
        """
        ids = [comment.id for comment in self.comments]
        if len(set(ids)) != len(ids):
            raise SEPullRequestWatchDuplicateComment(f"Invalid comments: {ids!r}.", "Every id must appear once.")
        unknown = [name for name in self.round.comments if name not in ids] if self.round else []
        if unknown:
            raise SEPullRequestWatchRoundUnknownComment(
                f"Invalid round, it names unknown comments: {unknown!r}.",
                "Every comment of a round must be a comment of the watch.",
            )
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    def comment(self, comment_id: str) -> Optional[WatchedComment]:
        """Find a comment of the watch.

        Args:
            comment_id (str): The id to look for.

        Returns:
            Optional[WatchedComment]: The comment, or ``None``.
        """
        return next((item for item in self.comments if item.id == comment_id), None)
