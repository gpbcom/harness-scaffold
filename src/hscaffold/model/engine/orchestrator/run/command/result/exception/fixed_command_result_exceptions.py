from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidFixedCommandResultException(SEInvalidModelException):
    """Exception raised when an invalid FixedCommandResult is provided."""


class SEFixedCommandResultInvalidArgv(SEInvalidFixedCommandResultException):
    """Exception raised when an invalid ``argv`` is provided."""


class SEFixedCommandResultInvalidExitCode(SEInvalidFixedCommandResultException):
    """Exception raised when an invalid ``exit_code`` is provided."""


class SEFixedCommandResultInvalidOutput(SEInvalidFixedCommandResultException):
    """Exception raised when an invalid ``output`` is provided."""
