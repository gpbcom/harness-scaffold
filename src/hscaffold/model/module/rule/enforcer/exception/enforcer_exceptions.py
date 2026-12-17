from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidEnforcerException(SEInvalidModelException):
    """Exception raised when an invalid Enforcer is provided."""


class SEEnforcerInvalidCommand(SEInvalidEnforcerException):
    """Exception raised when an invalid ``command`` is provided."""


class SEEnforcerInvalidKind(SEInvalidEnforcerException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEEnforcerInvalidPath(SEInvalidEnforcerException):
    """Exception raised when an invalid ``path`` is provided."""


class SEEnforcerInvalidPattern(SEInvalidEnforcerException):
    """Exception raised when an invalid ``pattern`` is provided."""


class SEEnforcerInvalidWhat(SEInvalidEnforcerException):
    """Exception raised when an invalid ``what`` is provided."""


class SEEnforcerMisplacedField(SEInvalidEnforcerException):
    """Exception raised when a ``command`` or a ``pattern`` sits on a kind that does not take it."""


class SEEnforcerNoCommand(SEInvalidEnforcerException):
    """Exception raised when a ``command`` enforcer has no ``command``."""


class SEEnforcerNoPath(SEInvalidEnforcerException):
    """Exception raised when a kind that needs a ``path`` has none."""


class SEEnforcerNoPattern(SEInvalidEnforcerException):
    """Exception raised when a ``pattern`` enforcer has no ``pattern``."""
