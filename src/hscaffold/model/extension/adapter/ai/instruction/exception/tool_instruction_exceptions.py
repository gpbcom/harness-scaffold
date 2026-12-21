from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidToolInstructionException(SEInvalidModelException):
    """Exception raised when an invalid ToolInstruction is provided."""


class SEToolInstructionInvalidEnforcers(SEInvalidToolInstructionException):
    """Exception raised when an invalid ``enforcers`` is provided."""


class SEToolInstructionInvalidKind(SEInvalidToolInstructionException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEToolInstructionInvalidLineEnd(SEInvalidToolInstructionException):
    """Exception raised when an invalid ``line-end`` is provided."""


class SEToolInstructionInvalidLineStart(SEInvalidToolInstructionException):
    """Exception raised when an invalid ``line-start`` is provided."""


class SEToolInstructionInvalidPath(SEInvalidToolInstructionException):
    """Exception raised when an invalid ``path`` is provided."""


class SEToolInstructionInvalidReadBy(SEInvalidToolInstructionException):
    """Exception raised when an invalid ``read-by`` is provided."""


class SEToolInstructionInvalidText(SEInvalidToolInstructionException):
    """Exception raised when an invalid ``text`` is provided."""
