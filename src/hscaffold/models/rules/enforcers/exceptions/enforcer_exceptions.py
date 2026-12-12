from __future__ import annotations

from hscaffold.exceptions import SEInvalidModelException


class SEInvalidEnforcerException(SEInvalidModelException):
    """Exception raised when an invalid Enforcer is provided."""


class SEEnforcerInvalidKind(SEInvalidEnforcerException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEEnforcerInvalidPath(SEInvalidEnforcerException):
    """Exception raised when an invalid ``path`` is provided."""


class SEEnforcerInvalidWhat(SEInvalidEnforcerException):
    """Exception raised when an invalid ``what`` is provided."""
