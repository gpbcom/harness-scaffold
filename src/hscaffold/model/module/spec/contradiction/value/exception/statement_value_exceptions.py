from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidStatementValueException(SEInvalidModelException):
    """Exception raised when an invalid StatementValue is provided."""


class SEStatementValueInvalidKind(SEInvalidStatementValueException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEStatementValueInvalidSpan(SEInvalidStatementValueException):
    """Exception raised when an invalid ``span`` is provided."""


class SEStatementValueInvalidUnit(SEInvalidStatementValueException):
    """Exception raised when an invalid ``unit`` is provided."""


class SEStatementValueInvalidValue(SEInvalidStatementValueException):
    """Exception raised when an invalid ``value`` is provided."""
