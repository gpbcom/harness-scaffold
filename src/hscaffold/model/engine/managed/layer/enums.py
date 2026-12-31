from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class LayerOperation(StrEnum):
    """What one change of an extension does to the item of its base.

    Attributes:
        ADD: Add a new item.
        APPEND: Append text to fields of an item.
        CHANGE: Change fields of an item.
        OFF: Switch an item off, with a reason.
        REMOVE: Remove an item.
        REPLACE: Replace an item.
    """

    ADD = "add"
    APPEND = "append"
    CHANGE = "change"
    OFF = "off"
    REMOVE = "remove"
    REPLACE = "replace"


@unique
class OverlapChoice(StrEnum):
    """Which side wins when an extension and a newer base change the same setting.

    Attributes:
        KEEP_EXTENSION: Keep what the extension says.
        TAKE_BASE: Take what the base says.
    """

    KEEP_EXTENSION = "keep-extension"
    TAKE_BASE = "take-base"
