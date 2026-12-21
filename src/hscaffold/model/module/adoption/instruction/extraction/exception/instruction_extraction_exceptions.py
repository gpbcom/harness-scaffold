from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidInstructionExtractionException(SEInvalidModelException):
    """Exception raised when an invalid InstructionExtraction is provided."""


class SEInstructionExtractionInvalidContext(SEInvalidInstructionExtractionException):
    """Exception raised when an invalid ``context`` is provided."""


class SEInstructionExtractionInvalidFilesRead(SEInvalidInstructionExtractionException):
    """Exception raised when an invalid ``files-read`` is provided."""


class SEInstructionExtractionInvalidGaps(SEInvalidInstructionExtractionException):
    """Exception raised when an invalid ``gaps`` is provided."""


class SEInstructionExtractionInvalidRules(SEInvalidInstructionExtractionException):
    """Exception raised when an invalid ``rules`` is provided."""
