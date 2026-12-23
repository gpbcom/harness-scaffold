from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCodeModelException(SEInvalidModelException):
    """Exception raised when an invalid CodeModel is provided."""


class SECodeModelInvalidFields(SEInvalidCodeModelException):
    """Exception raised when an invalid ``fields`` is provided."""


class SECodeModelInvalidFile(SEInvalidCodeModelException):
    """Exception raised when an invalid ``file`` is provided."""


class SECodeModelInvalidKind(SEInvalidCodeModelException):
    """Exception raised when an invalid ``kind`` is provided."""


class SECodeModelInvalidLine(SEInvalidCodeModelException):
    """Exception raised when an invalid ``line`` is provided."""


class SECodeModelInvalidName(SEInvalidCodeModelException):
    """Exception raised when an invalid ``name`` is provided."""
