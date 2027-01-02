from __future__ import annotations

# Standard library imports
from typing import ClassVar, Tuple

# First-party imports
from hscaffold.core.instruction.setting.setting import SettingReader


class OpenCodeSettingReader(SettingReader):
    """The reading of the settings and hook files of OpenCode.

    Attributes:
        TOOL_ID (ClassVar[str]): ``opencode``.
        SETTING_PATHS (ClassVar[Tuple[str, ...]]): ``opencode.json``.
        DENY_LISTS (ClassVar[Tuple[str, ...]]): None, the tool writes no list of denied actions.
        DENY_MAPS (ClassVar[Tuple[str, ...]]): The tables of denied actions, ``permission``.
        HOOK_PATHS (ClassVar[Tuple[str, ...]]): The hook commands, none.
    """

    TOOL_ID: ClassVar[str] = "opencode"
    SETTING_PATHS: ClassVar[Tuple[str, ...]] = ("opencode.json",)
    DENY_LISTS: ClassVar[Tuple[str, ...]] = ()
    DENY_MAPS: ClassVar[Tuple[str, ...]] = ("permission",)
    HOOK_PATHS: ClassVar[Tuple[str, ...]] = ()
