from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidInstructionGapException(SEInvalidModelException):
    """Exception raised when an invalid InstructionGap is provided."""


class SEInstructionGapInvalidLine(SEInvalidInstructionGapException):
    """Exception raised when an invalid ``line`` is provided."""


class SEInstructionGapInvalidPath(SEInvalidInstructionGapException):
    """Exception raised when an invalid ``path`` is provided."""


class SEInstructionGapInvalidReadBy(SEInvalidInstructionGapException):
    """Exception raised when an invalid ``read-by`` is provided."""


class SEInstructionGapInvalidReason(SEInvalidInstructionGapException):
    """Exception raised when an invalid ``reason`` is provided."""


class SEInstructionGapInvalidSizeBytes(SEInvalidInstructionGapException):
    """Exception raised when an invalid ``size-bytes`` is provided."""


class SEInstructionGapInvalidTarget(SEInvalidInstructionGapException):
    """Exception raised when an invalid ``target`` is provided."""
