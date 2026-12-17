from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidModelEntryException(SEInvalidModelException):
    """Exception raised when an invalid ModelEntry is provided."""


class SEModelEntryInvalidContextTokens(SEInvalidModelEntryException):
    """Exception raised when an invalid ``context_tokens`` is provided."""


class SEModelEntryInvalidName(SEInvalidModelEntryException):
    """Exception raised when an invalid ``name`` is provided."""


class SEModelEntryInvalidPrice(SEInvalidModelEntryException):
    """Exception raised when an invalid price per token is provided."""


class SEModelEntryInvalidTurnLimit(SEInvalidModelEntryException):
    """Exception raised when an invalid ``turn_limit`` is provided."""
