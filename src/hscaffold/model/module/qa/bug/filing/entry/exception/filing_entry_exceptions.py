from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidFilingEntryException(SEInvalidModelException):
    """Exception raised when an invalid FilingEntry is provided."""


class SEFilingEntryInvalidFingerprint(SEInvalidFilingEntryException):
    """Exception raised when an invalid ``fingerprint`` is provided."""


class SEFilingEntryInvalidKind(SEInvalidFilingEntryException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEFilingEntryInvalidRemote(SEInvalidFilingEntryException):
    """Exception raised when an invalid ``remote`` is provided."""


class SEFilingEntryInvalidReplay(SEInvalidFilingEntryException):
    """Exception raised when an invalid ``replay`` is provided."""


class SEFilingEntryInvalidSeverity(SEInvalidFilingEntryException):
    """Exception raised when an invalid ``severity`` is provided."""


class SEFilingEntryInvalidSpecRef(SEInvalidFilingEntryException):
    """Exception raised when an invalid ``spec_ref`` is provided."""


class SEFilingEntryInvalidStatus(SEInvalidFilingEntryException):
    """Exception raised when an invalid ``status`` is provided."""


class SEFilingEntryInvalidTitle(SEInvalidFilingEntryException):
    """Exception raised when an invalid ``title`` is provided."""


class SEFilingEntryReplayMismatch(SEInvalidFilingEntryException):
    """Exception raised when the ``replay`` does not hold the ``fingerprint``."""
