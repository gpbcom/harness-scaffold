from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class AgentToolSet(StrEnum):
    """The set of tools an agent kind is given (REQ-T06-21).

    Attributes:
        NONE: No tool at all.
        READ_ONLY: The tools that read and search.
        EDITING: The tools that read, search, edit, write and run a shell.
    """

    NONE = "none"
    READ_ONLY = "read-only"
    EDITING = "editing"
