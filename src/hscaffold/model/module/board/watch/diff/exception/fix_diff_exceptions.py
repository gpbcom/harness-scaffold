from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidFixDiffException(SEInvalidModelException):
    """Exception raised when an invalid FixDiff is provided."""


class SEFixDiffInvalidFiles(SEInvalidFixDiffException):
    """Exception raised when an invalid ``files`` is provided."""


class SEFixDiffInvalidLines(SEInvalidFixDiffException):
    """Exception raised when an invalid ``lines`` is provided."""
