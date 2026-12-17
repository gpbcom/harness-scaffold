from __future__ import annotations

from hscaffold.core.exception import SEError


class SEOverrideError(SEError):
    """Base class for every error raised while reading or merging an override."""


class SEOverrideInvalid(SEOverrideError):
    """Raised when an override leaves its folder, is not UTF-8, cannot be read, is not valid or breaks its target."""
