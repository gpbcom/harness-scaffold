from __future__ import annotations

# Standard library imports
from typing import ClassVar, List

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.board.watch.exception import (
    SEBoardWatchConfigInvalidMaxComments,
    SEBoardWatchConfigInvalidMaxFiles,
    SEBoardWatchConfigInvalidMaxLines,
    SEBoardWatchConfigInvalidReviewBots,
)
from hscaffold.model.core.config.harness_section import HarnessSection


class BoardWatchConfig(HarnessSection):
    """The ``board.watch`` section of harness.yaml.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``board.watch``.
        MAX_COMMENTS_MIN (ClassVar[int]): The smallest ``max-comments``.
        MAX_COMMENTS_MAX (ClassVar[int]): The largest ``max-comments``.
        MAX_FILES_MIN (ClassVar[int]): The smallest ``max-files``.
        MAX_FILES_MAX (ClassVar[int]): The largest ``max-files``.
        MAX_LINES_MIN (ClassVar[int]): The smallest ``max-lines``.
        MAX_LINES_MAX (ClassVar[int]): The largest ``max-lines``.
        review_bots (List[str]): The logins of the review bots, each once whatever its case, none by default.
        max_comments (int): The ``max-comments`` setting, ``5`` by default.
        max_files (int): The ``max-files`` setting, ``2`` by default.
        max_lines (int): The ``max-lines`` setting, ``20`` by default.
    """

    SECTION: ClassVar[str] = "board.watch"
    MAX_COMMENTS_MIN: ClassVar[int] = 1
    MAX_COMMENTS_MAX: ClassVar[int] = 10
    MAX_FILES_MIN: ClassVar[int] = 1
    MAX_FILES_MAX: ClassVar[int] = 5
    MAX_LINES_MIN: ClassVar[int] = 1
    MAX_LINES_MAX: ClassVar[int] = 50

    review_bots: List[str] = Field(default_factory=list, description="The logins of the review bots.")
    max_comments: int = Field(default=5, description="The max-comments setting.")
    max_files: int = Field(default=2, description="The max-files setting.")
    max_lines: int = Field(default=20, description="The max-lines setting.")

    @field_validator("review_bots", mode="before")
    def validate_review_bots(cls, value: JsonValue) -> List[str]:
        """Check the logins of the review bots.

        Args:
            value (JsonValue): The raw list, or ``None``.

        Returns:
            List[str]: An empty list for ``None``, else the logins stripped.

        Raises:
            SEBoardWatchConfigInvalidReviewBots: If it is not a list of non-empty logins, each once whatever its case.
        """
        if value is None:
            return []
        action = "Must be a list of logins, none empty and each once whatever its case."
        message = f"Invalid board.watch.review-bots: {value!r}."
        if not isinstance(value, list):
            raise SEBoardWatchConfigInvalidReviewBots(message, action)
        logins: List[str] = []
        for login in value:
            if not isinstance(login, str) or not login.strip():
                raise SEBoardWatchConfigInvalidReviewBots(message, action)
            logins.append(login.strip())
        if len({login.casefold() for login in logins}) != len(logins):
            raise SEBoardWatchConfigInvalidReviewBots(message, action)
        return logins

    @field_validator("max_comments", mode="before")
    def validate_max_comments(cls, value: JsonValue) -> int:
        """Check ``max-comments``.

        Args:
            value (JsonValue): The raw value.

        Returns:
            int: The value, or the default.

        Raises:
            SEBoardWatchConfigInvalidMaxComments: If it is not an integer in range.
        """
        if value is None:
            return 5
        if (
            isinstance(value, int)
            and not isinstance(value, bool)
            and BoardWatchConfig.MAX_COMMENTS_MIN <= value <= BoardWatchConfig.MAX_COMMENTS_MAX
        ):
            return value
        raise SEBoardWatchConfigInvalidMaxComments(
            f"Invalid board.watch.max-comments: {value!r}.",
            f"Must be an integer from {cls.MAX_COMMENTS_MIN} to {cls.MAX_COMMENTS_MAX}.",
        )

    @field_validator("max_files", mode="before")
    def validate_max_files(cls, value: JsonValue) -> int:
        """Check ``max-files``.

        Args:
            value (JsonValue): The raw value.

        Returns:
            int: The value, or the default.

        Raises:
            SEBoardWatchConfigInvalidMaxFiles: If it is not an integer in range.
        """
        if value is None:
            return 2
        if (
            isinstance(value, int)
            and not isinstance(value, bool)
            and BoardWatchConfig.MAX_FILES_MIN <= value <= BoardWatchConfig.MAX_FILES_MAX
        ):
            return value
        raise SEBoardWatchConfigInvalidMaxFiles(
            f"Invalid board.watch.max-files: {value!r}.",
            f"Must be an integer from {cls.MAX_FILES_MIN} to {cls.MAX_FILES_MAX}.",
        )

    @field_validator("max_lines", mode="before")
    def validate_max_lines(cls, value: JsonValue) -> int:
        """Check ``max-lines``.

        Args:
            value (JsonValue): The raw value.

        Returns:
            int: The value, or the default.

        Raises:
            SEBoardWatchConfigInvalidMaxLines: If it is not an integer in range.
        """
        if value is None:
            return 20
        if (
            isinstance(value, int)
            and not isinstance(value, bool)
            and BoardWatchConfig.MAX_LINES_MIN <= value <= BoardWatchConfig.MAX_LINES_MAX
        ):
            return value
        raise SEBoardWatchConfigInvalidMaxLines(
            f"Invalid board.watch.max-lines: {value!r}.",
            f"Must be an integer from {cls.MAX_LINES_MIN} to {cls.MAX_LINES_MAX}.",
        )
