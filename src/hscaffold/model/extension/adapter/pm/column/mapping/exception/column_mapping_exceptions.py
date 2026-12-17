from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidColumnMappingException(SEInvalidModelException):
    """Exception raised when an invalid ColumnMapping is provided."""


class SEColumnMappingInvalidBacklog(SEInvalidColumnMappingException):
    """Exception raised when an invalid ``backlog`` is provided."""


class SEColumnMappingInvalidDone(SEInvalidColumnMappingException):
    """Exception raised when an invalid ``done`` is provided."""


class SEColumnMappingInvalidInReview(SEInvalidColumnMappingException):
    """Exception raised when an invalid ``in_review`` is provided."""


class SEColumnMappingInvalidPlanned(SEInvalidColumnMappingException):
    """Exception raised when an invalid ``planned`` is provided."""


class SEColumnMappingInvalidReady(SEInvalidColumnMappingException):
    """Exception raised when an invalid ``ready`` is provided."""


class SEColumnMappingInvalidRunning(SEInvalidColumnMappingException):
    """Exception raised when an invalid ``running`` is provided."""
