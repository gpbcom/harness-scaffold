from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidImportItemException(SEInvalidModelException):
    """Exception raised when an invalid ImportItem is provided."""


class SEImportItemInvalidFile(SEInvalidImportItemException):
    """Exception raised when an invalid ``file`` is provided."""


class SEImportItemInvalidKind(SEInvalidImportItemException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEImportItemInvalidLine(SEInvalidImportItemException):
    """Exception raised when an invalid ``line`` is provided."""


class SEImportItemInvalidOwner(SEInvalidImportItemException):
    """Exception raised when an invalid ``owner`` is provided."""


class SEImportItemInvalidReason(SEInvalidImportItemException):
    """Exception raised when an invalid ``reason`` is provided."""


class SEImportItemInvalidSourceId(SEInvalidImportItemException):
    """Exception raised when an invalid ``source-id`` is provided."""


class SEImportItemInvalidText(SEInvalidImportItemException):
    """Exception raised when an invalid ``text`` is provided."""


class SEImportItemInvalidTitle(SEInvalidImportItemException):
    """Exception raised when an invalid ``title`` is provided."""


class SEImportItemNoReason(SEInvalidImportItemException):
    """Exception raised when an item has neither a kind nor a reason."""
