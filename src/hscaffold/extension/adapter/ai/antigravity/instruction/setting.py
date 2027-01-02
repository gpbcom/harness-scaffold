from __future__ import annotations

# Standard library imports
from typing import ClassVar, Tuple

# First-party imports
from hscaffold.core.instruction.setting.setting import SettingReader


class AntigravitySettingReader(SettingReader):
    """The reading of the settings and hook files of Antigravity CLI.

    Attributes:
        TOOL_ID (ClassVar[str]): ``antigravity``.
        SETTING_PATHS (ClassVar[Tuple[str, ...]]): ``.agents/hooks.json``.
        DENY_LISTS (ClassVar[Tuple[str, ...]]): None, the tool writes no list of denied actions.
        DENY_MAPS (ClassVar[Tuple[str, ...]]): The tables of denied actions, none.
        HOOK_PATHS (ClassVar[Tuple[str, ...]]): The hook commands, the commands of each event of ``hooks``.
    """

    TOOL_ID: ClassVar[str] = "antigravity"
    SETTING_PATHS: ClassVar[Tuple[str, ...]] = (".agents/hooks.json",)
    DENY_LISTS: ClassVar[Tuple[str, ...]] = ()
    DENY_MAPS: ClassVar[Tuple[str, ...]] = ()
    HOOK_PATHS: ClassVar[Tuple[str, ...]] = ("hooks.*[].hooks[].command",)
