from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidNotifySinkConfigException(SEInvalidModelException):
    """Base class of every exception raised while validating one sink of ``orchestrator.notify``."""


class SENotifySinkConfigInvalidCommand(SEInvalidNotifySinkConfigException):
    """Raised when ``command`` is not a non-empty list of non-empty strings."""


class SENotifySinkConfigInvalidEvents(SEInvalidNotifySinkConfigException):
    """Raised when ``events`` is not a non-empty list of distinct notify events."""


class SENotifySinkConfigInvalidKind(SEInvalidNotifySinkConfigException):
    """Raised when ``kind`` is not a sink kind."""


class SENotifySinkConfigInvalidUrlKey(SEInvalidNotifySinkConfigException):
    """Raised when ``url-key`` is not the name of a keyring entry."""


class SENotifySinkConfigKindMismatch(SEInvalidNotifySinkConfigException):
    """Raised when the keys of a sink do not match its kind."""
