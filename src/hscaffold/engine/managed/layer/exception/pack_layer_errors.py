from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEError


class SEPackLayerError(SEError):
    """Base class for every error raised while layering a pack on its base."""


class SEPackLayerBaseMissingError(SEPackLayerError):
    """Raised when a base names no pack known."""


class SEPackLayerBaseRangeError(SEPackLayerError):
    """Raised when the version of the base is outside the range of ``extends``."""


class SEPackLayerChangeError(SEPackLayerError):
    """Raised when a change is not allowed by the kind of pack, or does not apply."""


class SEPackLayerControlError(SEPackLayerError):
    """Raised when a change removes or weakens a control of the person, or widens read-only tools.

    Notes:
        - The controls of the person are those of BR-F5-12.
        - The read-only tools are those of the planner and the reviewer.
    """


class SEPackLayerLoopError(SEPackLayerError):
    """Raised when a chain of extensions comes back to a pack."""


class SEPackLayerTooDeepError(SEPackLayerError):
    """Raised when a chain is longer than three extensions."""


class SEPackLayerUnreadableError(SEPackLayerError):
    """Raised when an extension file cannot be read, is not UTF-8 or is not YAML."""
