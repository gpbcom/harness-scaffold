from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidEnforcerCommandException(SEInvalidModelException):
    """Exception raised when an invalid EnforcerCommand is provided."""


class SEEnforcerCommandInvalidFileKey(SEInvalidEnforcerCommandException):
    """Exception raised when an invalid ``file_key`` is provided."""


class SEEnforcerCommandInvalidFilePattern(SEInvalidEnforcerCommandException):
    """Exception raised when an invalid ``file_pattern`` is provided."""


class SEEnforcerCommandInvalidLine(SEInvalidEnforcerCommandException):
    """Exception raised when an invalid ``line`` is provided."""


class SEEnforcerCommandInvalidOutput(SEInvalidEnforcerCommandException):
    """Exception raised when an invalid ``output`` is provided."""


class SEEnforcerCommandNoFileKey(SEInvalidEnforcerCommandException):
    """Exception raised when the ``json`` output has no ``file_key``."""


class SEEnforcerCommandNoFilePattern(SEInvalidEnforcerCommandException):
    """Exception raised when the ``line`` output has no ``file_pattern``."""
