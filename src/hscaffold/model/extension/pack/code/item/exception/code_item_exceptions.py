from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCodeItemException(SEInvalidModelException):
    """Exception raised when an invalid CodeItem is provided."""


class SECodeItemInvalidFile(SEInvalidCodeItemException):
    """Exception raised when an invalid ``file`` is provided."""


class SECodeItemInvalidKind(SEInvalidCodeItemException):
    """Exception raised when an invalid ``kind`` is provided."""


class SECodeItemInvalidLastLine(SEInvalidCodeItemException):
    """Exception raised when an invalid ``last_line`` is provided."""


class SECodeItemInvalidLine(SEInvalidCodeItemException):
    """Exception raised when an invalid ``line`` is provided."""


class SECodeItemInvalidName(SEInvalidCodeItemException):
    """Exception raised when an invalid ``name`` is provided."""
