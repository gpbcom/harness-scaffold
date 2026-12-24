from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidProjectItemNodeException(SEInvalidModelException):
    """Exception raised when an invalid ProjectItemNode is provided."""


class SEProjectItemNodeInvalidContent(SEInvalidProjectItemNodeException):
    """Exception raised when an invalid ``content`` is provided."""


class SEProjectItemNodeInvalidFieldValueByName(SEInvalidProjectItemNodeException):
    """Exception raised when an invalid ``field_value_by_name`` is provided."""


class SEProjectItemNodeInvalidId(SEInvalidProjectItemNodeException):
    """Exception raised when an invalid ``id`` is provided."""
