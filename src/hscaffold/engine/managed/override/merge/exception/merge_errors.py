from __future__ import annotations

from hscaffold.core.exception import SEError


class SEMergeError(SEError):
    """Base class for every error raised while merging an overridden file three ways or keeping its base."""


class SEMergeBaseUnreadable(SEMergeError):
    """Raised when a base leaves its folder, cannot be read or is not UTF-8."""


class SEMergeBaseUnwritable(SEMergeError):
    """Raised when a base leaves its folder or cannot be written."""


class SEMergeChoicesInvalid(SEMergeError):
    """Raised when a resolution holds more overlap choices than the merge has overlaps."""
