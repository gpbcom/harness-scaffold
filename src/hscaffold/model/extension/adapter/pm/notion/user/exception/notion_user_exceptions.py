from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidNotionUserException(SEInvalidModelException):
    """Exception raised when an invalid NotionUser is provided."""


class SENotionUserInvalidEmail(SEInvalidNotionUserException):
    """Exception raised when an invalid ``email`` is provided."""


class SENotionUserInvalidId(SEInvalidNotionUserException):
    """Exception raised when an invalid ``id`` is provided."""


class SENotionUserInvalidName(SEInvalidNotionUserException):
    """Exception raised when an invalid ``name`` is provided."""


class SENotionUserInvalidPerson(SEInvalidNotionUserException):
    """Exception raised when an invalid ``person`` is provided."""
