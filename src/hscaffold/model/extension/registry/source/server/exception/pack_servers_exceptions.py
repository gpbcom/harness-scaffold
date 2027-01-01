from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPackServersException(SEInvalidModelException):
    """Exception raised when an invalid PackServers is provided."""


class SEPackServersDuplicateName(SEInvalidPackServersException):
    """Exception raised when two servers of a pack share one name."""


class SEPackServersInvalidServers(SEInvalidPackServersException):
    """Exception raised when an invalid ``servers`` is provided."""
