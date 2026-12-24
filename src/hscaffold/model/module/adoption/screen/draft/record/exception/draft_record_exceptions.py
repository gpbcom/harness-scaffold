from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidDraftRecordException(SEInvalidModelException):
    """Exception raised when an invalid DraftRecord is provided."""


class SEDraftRecordDuplicateEntry(SEInvalidDraftRecordException):
    """Exception raised when two entries have the same interface and route."""


class SEDraftRecordInvalidEntries(SEInvalidDraftRecordException):
    """Exception raised when an invalid ``entries`` is provided."""


class SEDraftRecordInvalidVersion(SEInvalidDraftRecordException):
    """Exception raised when an invalid ``version`` is provided."""
