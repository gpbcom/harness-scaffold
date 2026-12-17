from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidItemLinkException(SEInvalidModelException):
    """Exception raised when an invalid ItemLink is provided."""


class SEItemLinkInvalidExact(SEInvalidItemLinkException):
    """Exception raised when an invalid ``exact`` is provided."""


class SEItemLinkInvalidFromId(SEInvalidItemLinkException):
    """Exception raised when an invalid ``from_id`` is provided."""


class SEItemLinkInvalidKind(SEInvalidItemLinkException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEItemLinkInvalidToId(SEInvalidItemLinkException):
    """Exception raised when an invalid ``to_id`` is provided."""


class SEItemLinkInvalidToolLink(SEInvalidItemLinkException):
    """Exception raised when an invalid ``tool_link`` is provided."""
