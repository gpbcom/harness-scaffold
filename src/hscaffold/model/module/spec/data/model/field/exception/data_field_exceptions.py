from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidDataFieldException(SEInvalidModelException):
    """Exception raised when an invalid DataField is provided."""


class SEDataFieldInvalidName(SEInvalidDataFieldException):
    """Exception raised when an invalid ``name`` is provided."""


class SEDataFieldInvalidRequired(SEInvalidDataFieldException):
    """Exception raised when an invalid ``required`` is provided."""


class SEDataFieldInvalidRule(SEInvalidDataFieldException):
    """Exception raised when an invalid ``rule`` is provided."""


class SEDataFieldInvalidType(SEInvalidDataFieldException):
    """Exception raised when an invalid ``type`` is provided."""
