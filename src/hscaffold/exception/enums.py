from __future__ import annotations

# Standard library imports
from enum import IntEnum, unique


@unique
class ExitCode(IntEnum):
    """Exit code of a command.

    Attributes:
        CANCELLED (int): The person cancelled the command with Ctrl+C, and nothing was written.
        FAILURE (int): The work failed or a check found a problem.
        SUCCESS (int): The command did what it was asked.
        USAGE (int): The input is invalid, such as a configuration, an option or a folder.
    """

    CANCELLED = 130
    FAILURE = 1
    SUCCESS = 0
    USAGE = 2
