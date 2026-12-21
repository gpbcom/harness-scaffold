from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class UnreadFileReason(StrEnum):
    """Why a configuration file the linter step found was not read.

    Attributes:
        NO_READER: A pack's pattern matches the file and no reader of the pack reads it.
        UNPARSABLE: A reader could not parse the file.
    """

    NO_READER = "no-reader"
    UNPARSABLE = "unparsable"
