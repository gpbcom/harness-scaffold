from __future__ import annotations

# Standard library imports
from typing import ClassVar, Tuple

# First-party imports
from hscaffold.core.instruction.setting.setting import SettingReader


class StandInSettingReader(SettingReader):
    """A setting reader of a made-up tool with one settings file of hooks.

    Attributes:
        TOOL_ID (ClassVar[str]): The id it reads as.
        SETTING_PATHS (ClassVar[Tuple[str, ...]]): Its settings file.
        HOOK_PATHS (ClassVar[Tuple[str, ...]]): The key path of its hook commands.
    """

    TOOL_ID: ClassVar[str] = "stand-in"
    SETTING_PATHS: ClassVar[Tuple[str, ...]] = ("tool/settings.json",)
    HOOK_PATHS: ClassVar[Tuple[str, ...]] = ("hooks.*[].command",)
