from __future__ import annotations

# Standard library imports
from typing import ClassVar, Tuple

# First-party imports
from hscaffold.core.instruction.setting.setting import SettingReader


class StandInSettingReader(SettingReader):
    """A reader of the settings and hook files of a stand-in tool.

    Attributes:
        TOOL_ID (ClassVar[str]): ``stand-in``.
        SETTING_PATHS (ClassVar[Tuple[str, ...]]): Two files and a folder, one file listed again inside the folder.
        DENY_LISTS (ClassVar[Tuple[str, ...]]): The deny lists of its JSON and TOML files.
        DENY_MAPS (ClassVar[Tuple[str, ...]]): The table whose ``deny`` leaves are denied actions.
        HOOK_PATHS (ClassVar[Tuple[str, ...]]): Nested and flat hooks of an event, and a hook of no event.
    """

    TOOL_ID: ClassVar[str] = "stand-in"
    SETTING_PATHS: ClassVar[Tuple[str, ...]] = (
        ".stand-in/settings.json",
        ".stand-in/hooks",
        ".stand-in/hooks/a.json",
        ".stand-in/config.toml",
    )
    DENY_LISTS: ClassVar[Tuple[str, ...]] = ("permissions.deny[]", "permission.deny[]")
    DENY_MAPS: ClassVar[Tuple[str, ...]] = ("permission",)
    HOOK_PATHS: ClassVar[Tuple[str, ...]] = ("hooks.*[].hooks[].command", "hooks.*[].command", "notify.command")
