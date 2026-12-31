from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidNotificationException(SEInvalidModelException):
    """Exception raised when an invalid Notification is provided."""


class SENotificationInvalidAddress(SEInvalidNotificationException):
    """Exception raised when an invalid ``address`` is provided."""


class SENotificationInvalidEvent(SEInvalidNotificationException):
    """Exception raised when an invalid ``event`` is provided."""


class SENotificationInvalidId(SEInvalidNotificationException):
    """Exception raised when an invalid ``id`` is provided."""


class SENotificationInvalidPullRequest(SEInvalidNotificationException):
    """Exception raised when an invalid ``pull_request`` is provided."""


class SENotificationInvalidSummary(SEInvalidNotificationException):
    """Exception raised when an invalid ``summary`` is provided."""


class SENotificationInvalidText(SEInvalidNotificationException):
    """Exception raised when an invalid ``project``, ``ticket``, ``skill`` or ``hint`` is provided."""


class SENotificationInvalidTime(SEInvalidNotificationException):
    """Exception raised when an invalid ``time`` is provided."""
