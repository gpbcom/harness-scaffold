from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidGenerationEntryException(SEInvalidModelException):
    """Exception raised when an invalid GenerationEntry is provided."""


class SEGenerationEntryInvalidDigest(SEInvalidGenerationEntryException):
    """Exception raised when an invalid ``digest`` is provided."""


class SEGenerationEntryInvalidItemId(SEInvalidGenerationEntryException):
    """Exception raised when an invalid ``item_id`` is provided."""


class SEGenerationEntryInvalidPath(SEInvalidGenerationEntryException):
    """Exception raised when an invalid ``path`` is provided."""


class SEGenerationEntryInvalidSpecId(SEInvalidGenerationEntryException):
    """Exception raised when an invalid ``spec_id`` is provided."""
