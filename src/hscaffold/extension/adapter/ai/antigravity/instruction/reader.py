from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional, Tuple

# First-party imports
from hscaffold.core.instruction.reader import InstructionReader
from hscaffold.core.instruction.setting.setting import SettingReader
from hscaffold.extension.adapter.ai.antigravity.instruction.setting import AntigravitySettingReader


class AntigravityInstructionReader(InstructionReader):
    """The reading of the instruction files of Antigravity CLI.

    Attributes:
        TOOL_ID (ClassVar[str]): ``antigravity``.
        FILE_SUFFIXES (ClassVar[Tuple[str, ...]]): The suffixes of the files a folder is expanded to.
        INCLUDE_PATTERN (ClassVar[Optional[str]]): ``None``, the tool follows no include.
    """

    TOOL_ID: ClassVar[str] = "antigravity"
    FILE_SUFFIXES: ClassVar[Tuple[str, ...]] = (".md",)
    INCLUDE_PATTERN: ClassVar[Optional[str]] = None

    ############################
    # Publicly Exposed Methods #
    ############################

    def setting_reader(self) -> Optional[SettingReader]:
        """Give the reader of the settings and hook files of the tool.

        Returns:
            Optional[SettingReader]: A new ``AntigravitySettingReader``.
        """
        return AntigravitySettingReader()
