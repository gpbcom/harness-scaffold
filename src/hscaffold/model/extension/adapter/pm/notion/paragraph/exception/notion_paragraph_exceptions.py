from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidNotionParagraphException(SEInvalidModelException):
    """Exception raised when an invalid NotionParagraph is provided."""


class SENotionParagraphInvalidChunks(SEInvalidNotionParagraphException):
    """Exception raised when an invalid ``chunks`` is provided."""
