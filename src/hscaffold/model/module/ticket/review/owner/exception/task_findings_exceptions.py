from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidTaskFindingsException(SEInvalidModelException):
    """Exception raised when an invalid TaskFindings is provided."""


class SETaskFindingsInvalidFindings(SEInvalidTaskFindingsException):
    """Exception raised when an invalid ``findings`` is provided."""


class SETaskFindingsInvalidTaskId(SEInvalidTaskFindingsException):
    """Exception raised when an invalid ``task_id`` is provided."""
