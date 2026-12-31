from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidNotifyLedgerException(SEInvalidModelException):
    """Exception raised when an invalid NotifyLedger is provided."""


class SENotifyLedgerInvalidIds(SEInvalidNotifyLedgerException):
    """Exception raised when an invalid ``sent`` or ``dropped`` is provided."""


class SENotifyLedgerInvalidRetry(SEInvalidNotifyLedgerException):
    """Exception raised when an invalid ``retry`` is provided."""


class SENotifyLedgerOverlap(SEInvalidNotifyLedgerException):
    """Exception raised when an id is in two of ``sent``, ``dropped`` and ``retry``."""
