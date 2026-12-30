from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEError


class SEHttpError(SEError):
    """Base class for every error of an HTTP exchange."""


class SEHttpUnreachable(SEHttpError):
    """Raised when an HTTP request gets no answer.

    Notes:
        - No connection, no name resolution, a timeout, a cut answer, an unsupported scheme or an invalid address.
    """
