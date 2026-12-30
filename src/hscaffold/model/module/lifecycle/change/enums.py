from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class ChangeKind(StrEnum):
    """Kind of change an upgrade or an uninstall shows for one managed file.

    Attributes:
        ADDED: The file does not exist yet and will be written.
        CHANGED: The file exists and will be rewritten with new content.
        DRIFTED: The file was edited by hand and differs from the manifest.
        KEPT: The team owns the file, so the engine leaves it as it is.
        ORPHAN: The file is no longer generated but still exists.
        REMOVED: The file will be deleted.
        UNCHANGED: The file already holds the expected content.
    """

    ADDED = "added"
    CHANGED = "changed"
    DRIFTED = "drifted"
    KEPT = "kept"
    ORPHAN = "orphan"
    REMOVED = "removed"
    UNCHANGED = "unchanged"
