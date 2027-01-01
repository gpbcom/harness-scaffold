from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPackServerEntryException(SEInvalidModelException):
    """Exception raised when an invalid PackServerEntry is provided."""


class SEPackServerEntryInvalidArgs(SEInvalidPackServerEntryException):
    """Exception raised when an invalid ``args`` is provided."""


class SEPackServerEntryInvalidCommand(SEInvalidPackServerEntryException):
    """Exception raised when an invalid ``command`` is provided."""


class SEPackServerEntryInvalidEnv(SEInvalidPackServerEntryException):
    """Exception raised when an invalid ``env`` is provided."""


class SEPackServerEntryInvalidName(SEInvalidPackServerEntryException):
    """Exception raised when an invalid ``name`` is provided."""


class SEPackServerEntryInvalidTools(SEInvalidPackServerEntryException):
    """Exception raised when an invalid ``tools`` is provided."""


class SEPackServerEntryInvalidUrl(SEInvalidPackServerEntryException):
    """Exception raised when an invalid ``url`` is provided."""


class SEPackServerEntryNoTarget(SEInvalidPackServerEntryException):
    """Exception raised when a server does not give exactly one of a command and a URL."""
