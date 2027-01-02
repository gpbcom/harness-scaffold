from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional, Tuple

# First-party imports
from hscaffold.core.instruction.reader import InstructionReader
from hscaffold.core.instruction.setting.setting import SettingReader
from hscaffold.extension.adapter.ai.cursor.instruction.setting import CursorSettingReader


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

    ############################
    # Publicly Exposed Methods #
    ############################

    def setting_reader(self) -> Optional[SettingReader]:
        """Give the reader of the settings and hook files of Cursor.

        Returns:
            Optional[SettingReader]: A new ``CursorSettingReader``.
        """
        return CursorSettingReader()
