from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEError


class SEThrottleError(SEError):
    """Base class for every error raised while the agents of the machine are throttled."""


class SEThrottleFolderError(SEThrottleError):
    """Raised when the throttle folder or a ledger file cannot be created, read or written, or is invalid."""
