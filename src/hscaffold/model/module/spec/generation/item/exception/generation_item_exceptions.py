from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidGenerationItemException(SEInvalidModelException):
    """Exception raised when an invalid GenerationItem is provided."""


class SEGenerationItemInvalidDigest(SEInvalidGenerationItemException):
    """Exception raised when an invalid ``digest`` is provided."""


class SEGenerationItemInvalidItemId(SEInvalidGenerationItemException):
    """Exception raised when an invalid ``item_id`` is provided."""


class SEGenerationItemInvalidKind(SEInvalidGenerationItemException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEGenerationItemInvalidTitle(SEInvalidGenerationItemException):
    """Exception raised when an invalid ``title`` is provided."""


class SEGenerationItemInvalidTopicId(SEInvalidGenerationItemException):
    """Exception raised when an invalid ``topic_id`` is provided."""
