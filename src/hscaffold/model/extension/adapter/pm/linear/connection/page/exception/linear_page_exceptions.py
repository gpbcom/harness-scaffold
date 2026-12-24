from __future__ import annotations

from hscaffold.model.extension.adapter.pm.linear.connection.exception import SEInvalidLinearConnectionException


class SEInvalidLinearPageException(SEInvalidLinearConnectionException):
    """Exception raised when an invalid LinearPage is provided."""


class SELinearPageInvalidPageInfo(SEInvalidLinearPageException):
    """Exception raised when an invalid ``page_info`` is provided."""
