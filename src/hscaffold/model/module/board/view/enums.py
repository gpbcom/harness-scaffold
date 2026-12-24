from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class BoardDataSource(StrEnum):
    """Where the columns of the board screen come from.

    Attributes:
        CACHE: The cached columns of the project-management tool.
        FILES: The tracked files of the project.
        LIVE: The tool, read for this screen.
    """

    CACHE = "cache"
    FILES = "files"
    LIVE = "live"


@unique
class PullRequestCell(StrEnum):
    """What the pull request cell of a ticket shows.

    Attributes:
        FOUND: A pull request was found.
        NONE: There is no pull request.
        PLAIN_GIT: The project has no code host, so the branch is shown.
        UNKNOWN: The pull request could not be read.
    """

    FOUND = "found"
    NONE = "none"
    PLAIN_GIT = "plain-git"
    UNKNOWN = "unknown"
