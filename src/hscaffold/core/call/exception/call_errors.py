from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEError


class SECallError(SEError):
    """Base class for every error of the call guards."""


class SECallPolicyInvalid(SECallError):
    """Raised when the ``call-retry`` section is missing, unreadable or invalid, or a key names no policy."""
