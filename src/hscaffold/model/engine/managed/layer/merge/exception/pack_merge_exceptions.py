from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPackMergeException(SEInvalidModelException):
    """Exception raised when an invalid PackMerge is provided."""


class SEPackMergeDuplicateItem(SEInvalidPackMergeException):
    """Exception raised when two items of a merge have one key."""


class SEPackMergeInvalidItems(SEInvalidPackMergeException):
    """Exception raised when an invalid ``items`` is provided."""


class SEPackMergeInvalidOverlaps(SEInvalidPackMergeException):
    """Exception raised when an invalid ``overlaps`` is provided."""
