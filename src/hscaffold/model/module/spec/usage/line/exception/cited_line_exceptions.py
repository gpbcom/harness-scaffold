from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCitedLineException(SEInvalidModelException):
    """Exception raised when an invalid CitedLine is provided."""


class SECitedLineInvalidLine(SEInvalidCitedLineException):
    """Exception raised when an invalid ``line`` is provided."""


class SECitedLineInvalidSpecIds(SEInvalidCitedLineException):
    """Exception raised when invalid ``spec_ids`` are provided."""
