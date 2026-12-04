from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class AgentTier(StrEnum):
    """Capability tier an agent run is asked for, mapped to a model by each adapter.

    Attributes:
        LIGHT: The cheapest tier, for mechanical work.
        MID: The middle tier, for most coding work.
        STRONG: The most capable tier, for planning and review.
    """

    STRONG = "strong"
    MID = "mid"
    LIGHT = "light"


@unique
class AgentTool(StrEnum):
    """Generic tool an agent run may be allowed to use, mapped to each AI tool's own names by its adapter.

    Attributes:
        EDIT: Change part of an existing file.
        READ: Read a file.
        SEARCH: Search files by name or content.
        SHELL: Run a shell command.
        WRITE: Write a whole file.
    """

    READ = "read"
    SEARCH = "search"
    EDIT = "edit"
    WRITE = "write"
    SHELL = "shell"
