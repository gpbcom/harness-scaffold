from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLinearLabelHolderException(SEInvalidModelException):
    """Exception raised when an invalid LinearLabelHolder is provided."""


class SELinearLabelHolderInvalidLabels(SEInvalidLinearLabelHolderException):
    """Exception raised when an invalid ``labels`` is provided."""
