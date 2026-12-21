from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.instruction.reader import InstructionReader


class StandInReader(InstructionReader):
    """A reader of a stand-in tool that follows ``@path`` includes.

    Attributes:
        TOOL_ID (ClassVar[str]): ``stand-in``.
        INCLUDE_PATTERN (ClassVar[Optional[str]]): The ``@path`` include pattern.
    """

    TOOL_ID: ClassVar[str] = "stand-in"
    INCLUDE_PATTERN: ClassVar[Optional[str]] = InstructionReader.AT_INCLUDE_PATTERN
