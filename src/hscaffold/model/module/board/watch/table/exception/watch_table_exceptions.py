from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidWatchTableException(SEInvalidModelException):
    """Exception raised when an invalid WatchTable is provided."""


class SEWatchTableInvalidClosed(SEInvalidWatchTableException):
    """Exception raised when an invalid ``closed`` is provided."""


class SEWatchTableInvalidHeld(SEInvalidWatchTableException):
    """Exception raised when an invalid ``held`` is provided."""


class SEWatchTableInvalidReachable(SEInvalidWatchTableException):
    """Exception raised when an invalid ``reachable`` is provided."""


class SEWatchTableInvalidSetAside(SEInvalidWatchTableException):
    """Exception raised when an invalid ``set_aside`` is provided."""


class SEWatchTableInvalidWatches(SEInvalidWatchTableException):
    """Exception raised when an invalid ``watches`` is provided."""
