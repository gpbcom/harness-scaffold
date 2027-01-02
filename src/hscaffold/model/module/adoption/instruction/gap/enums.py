from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class InstructionGapReason(StrEnum):
    """Reason an instruction file was not read, or an include not followed.

    Attributes:
        BINARY: The file holds binary content.
        ENCODING: The file is not valid UTF-8 text.
        MISSING_INCLUDE: An include points to a file that does not exist.
        OUTSIDE_PROJECT: An include points outside the project.
        TOO_LARGE: The file is larger than the engine reads.
        UNCLAIMED: Found by an adapter that reads no instruction, never parsed.
        UNPARSABLE: A settings, hook or enforcers file that is not valid JSON or TOML, or not of the shape its
            reader expects.
        UNREADABLE: Permission or any other OS error.
    """

    BINARY = "binary"
    ENCODING = "encoding"
    MISSING_INCLUDE = "missing-include"
    OUTSIDE_PROJECT = "outside-project"
    TOO_LARGE = "too-large"
    UNCLAIMED = "unclaimed"
    UNPARSABLE = "unparsable"
    UNREADABLE = "unreadable"
