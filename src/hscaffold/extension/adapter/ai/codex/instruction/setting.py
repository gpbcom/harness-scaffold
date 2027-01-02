from __future__ import annotations

# Standard library imports
from typing import ClassVar, Tuple

# First-party imports
from hscaffold.core.instruction.setting.setting import SettingReader


class CodexSettingReader(SettingReader):
    """The reading of the settings and hook files of Codex.

    Attributes:
        TOOL_ID (ClassVar[str]): ``codex``.
        SETTING_PATHS (ClassVar[Tuple[str, ...]]): The settings and hook files, relative to the project root.
        DENY_LISTS (ClassVar[Tuple[str, ...]]): The key paths of the lists of denied actions.
        DENY_MAPS (ClassVar[Tuple[str, ...]]): None, the tool has no table of denied actions.
        HOOK_PATHS (ClassVar[Tuple[str, ...]]): The key paths of the hook commands.
    """

    TOOL_ID: ClassVar[str] = "codex"
    SETTING_PATHS: ClassVar[Tuple[str, ...]] = (".codex/config.toml", ".codex/hooks.json")
    DENY_LISTS: ClassVar[Tuple[str, ...]] = ()
    DENY_MAPS: ClassVar[Tuple[str, ...]] = ()
    HOOK_PATHS: ClassVar[Tuple[str, ...]] = ("hooks.*[].command",)
