from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class CommandKind(StrEnum):
    """Who runs a command of the harness, and so whether it is a skill (D40).

    Attributes:
        PERSON: A command a person runs, rendered as a skill.
        TERMINAL: A command that runs before any skill exists, never a skill.
    """

    PERSON = "person"
    TERMINAL = "terminal"
