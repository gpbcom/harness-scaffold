from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional, Tuple

# First-party imports
from hscaffold.core.instruction.reader import InstructionReader


class ClaudeCodeInstructionReader(InstructionReader):
    """The reading of the instruction files of Claude Code.

    Attributes:
        TOOL_ID (ClassVar[str]): ``claude-code``.
        FILE_SUFFIXES (ClassVar[Tuple[str, ...]]): The suffixes of the files a folder is expanded to.
        INCLUDE_PATTERN (ClassVar[Optional[str]]): The ``@path`` include pattern.
    """

    TOOL_ID: ClassVar[str] = "claude-code"
    FILE_SUFFIXES: ClassVar[Tuple[str, ...]] = (".md",)
    INCLUDE_PATTERN: ClassVar[Optional[str]] = InstructionReader.AT_INCLUDE_PATTERN
