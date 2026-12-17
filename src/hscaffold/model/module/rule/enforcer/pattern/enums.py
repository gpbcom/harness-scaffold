from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class PatternPresence(StrEnum):
    """Whether a pattern must not, or must, appear.

    Attributes:
        FORBIDDEN: The pattern must not appear.
        REQUIRED: The pattern must appear.
    """

    FORBIDDEN = "forbidden"
    REQUIRED = "required"


@unique
class PatternTarget(StrEnum):
    """What a pattern is searched in.

    Attributes:
        PATH: The file's path.
        TEXT: The file's text.
    """

    PATH = "path"
    TEXT = "text"
