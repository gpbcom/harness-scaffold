from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class PackHookEvent(StrEnum):
    """Tool-neutral moment at which a hook of a pack runs (D43).

    Attributes:
        AFTER_EDIT: After a file is edited.
        AGENT_END: When an agent ends.
        BEFORE_TOOL: Before a tool is used.
        SESSION_START: When a session starts.
    """

    AFTER_EDIT = "after-edit"
    AGENT_END = "agent-end"
    BEFORE_TOOL = "before-tool"
    SESSION_START = "session-start"


@unique
class PackHookShape(StrEnum):
    """Shape of the hook settings an AI tool reads.

    Attributes:
        FLAT: Each event lists its commands directly.
        NESTED: Each event lists matchers, each with its own commands.
    """

    FLAT = "flat"
    NESTED = "nested"
