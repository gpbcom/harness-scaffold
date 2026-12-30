from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEError


class SENotifyError(SEError):
    """Base class for every error raised while the engine tells the person."""


class SENotifyLedgerUnreadableError(SENotifyError):
    """Raised when the ledger of the notifications cannot be read or is invalid."""


class SENotifySinkFailedError(SENotifyError):
    """Raised when a sink cannot deliver a notification."""
