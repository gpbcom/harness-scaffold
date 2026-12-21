from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidInstructionIncludeException(SEInvalidModelException):
    """Exception raised when an invalid InstructionInclude is provided."""


class SEInstructionIncludeInvalidLine(SEInvalidInstructionIncludeException):
    """Exception raised when an invalid ``line`` is provided."""


class SEInstructionIncludeInvalidTarget(SEInvalidInstructionIncludeException):
    """Exception raised when an invalid ``target`` is provided."""
