from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidSpecChangeContradictionException(SEInvalidModelException):
    """Exception raised when an invalid SpecChangeContradiction is provided."""


class SESpecChangeContradictionInvalidFinding(SEInvalidSpecChangeContradictionException):
    """Exception raised when an invalid ``finding`` is provided."""


class SESpecChangeContradictionInvalidLine(SEInvalidSpecChangeContradictionException):
    """Exception raised when an invalid ``line`` is provided."""


class SESpecChangeContradictionInvalidOptions(SEInvalidSpecChangeContradictionException):
    """Exception raised when an invalid ``options`` is provided."""


class SESpecChangeContradictionInvalidOtherLine(SEInvalidSpecChangeContradictionException):
    """Exception raised when an invalid ``other_line`` is provided."""


class SESpecChangeContradictionInvalidOtherPage(SEInvalidSpecChangeContradictionException):
    """Exception raised when an invalid ``other_page`` is provided."""


class SESpecChangeContradictionInvalidPage(SEInvalidSpecChangeContradictionException):
    """Exception raised when an invalid ``page`` is provided."""
