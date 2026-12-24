from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPageSectionException(SEInvalidModelException):
    """Exception raised when an invalid PageSection is provided."""


class SEPageSectionInvalidHeading(SEInvalidPageSectionException):
    """Exception raised when an invalid ``heading`` is provided."""


class SEPageSectionInvalidLines(SEInvalidPageSectionException):
    """Exception raised when an invalid ``lines`` is provided."""
