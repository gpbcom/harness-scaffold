from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidContradictionStatementException(SEInvalidModelException):
    """Exception raised when an invalid ContradictionStatement is provided."""


class SEContradictionStatementInvalidIds(SEInvalidContradictionStatementException):
    """Exception raised when invalid ``ids`` are provided."""


class SEContradictionStatementInvalidLine(SEInvalidContradictionStatementException):
    """Exception raised when an invalid ``line`` is provided."""


class SEContradictionStatementInvalidPage(SEInvalidContradictionStatementException):
    """Exception raised when an invalid ``page`` is provided."""


class SEContradictionStatementInvalidText(SEInvalidContradictionStatementException):
    """Exception raised when an invalid ``text`` is provided."""


class SEContradictionStatementInvalidValues(SEInvalidContradictionStatementException):
    """Exception raised when invalid ``values`` are provided."""
