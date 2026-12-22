from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidGenerationLedgerException(SEInvalidModelException):
    """Exception raised when an invalid GenerationLedger is provided."""


class SEGenerationLedgerDuplicateEntry(SEInvalidGenerationLedgerException):
    """Exception raised when two entries of a ledger share an ``item_id`` or a ``spec_id``."""


class SEGenerationLedgerInvalidEntries(SEInvalidGenerationLedgerException):
    """Exception raised when an invalid ``entries`` is provided."""


class SEGenerationLedgerInvalidRecord(SEInvalidGenerationLedgerException):
    """Exception raised when an invalid ``record`` is provided."""
