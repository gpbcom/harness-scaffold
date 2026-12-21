from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional, Tuple

# First-party imports
from hscaffold.core.instruction.reader import InstructionReader


class CursorInstructionReader(InstructionReader):
    """The reading of the instruction files of Cursor.

    Attributes:
        TOOL_ID (ClassVar[str]): ``cursor``.
        FILE_SUFFIXES (ClassVar[Tuple[str, ...]]): The suffixes of the files a folder is expanded to.
        INCLUDE_PATTERN (ClassVar[Optional[str]]): ``None``, the tool follows no include.
    """

    TOOL_ID: ClassVar[str] = "cursor"
    FILE_SUFFIXES: ClassVar[Tuple[str, ...]] = (".md", ".mdc")
    INCLUDE_PATTERN: ClassVar[Optional[str]] = None
