from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidForwardedChangeException(SEInvalidModelException):
    """Exception raised when an invalid ForwardedChange is provided."""


class SEForwardedChangeInvalidDiff(SEInvalidForwardedChangeException):
    """Exception raised when an invalid ``diff`` is provided."""


class SEForwardedChangeInvalidFile(SEInvalidForwardedChangeException):
    """Exception raised when an invalid ``file`` is provided."""


class SEForwardedChangeInvalidOwner(SEInvalidForwardedChangeException):
    """Exception raised when an invalid ``owner`` is provided."""


class SEForwardedChangeInvalidTask(SEInvalidForwardedChangeException):
    """Exception raised when an invalid ``task`` is provided."""


class SEForwardedChangeOwnTask(SEInvalidForwardedChangeException):
    """Exception raised when the ``owner`` of a change is its handing ``task``."""
