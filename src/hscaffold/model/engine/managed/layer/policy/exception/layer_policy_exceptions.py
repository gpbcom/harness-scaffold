from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLayerPolicyException(SEInvalidModelException):
    """Exception raised when an invalid LayerPolicy is provided."""


class SELayerPolicyInvalidAppendable(SEInvalidLayerPolicyException):
    """Exception raised when an invalid ``appendable`` is provided."""


class SELayerPolicyInvalidOperations(SEInvalidLayerPolicyException):
    """Exception raised when an invalid ``operations`` is provided."""


class SELayerPolicyInvalidProtected(SEInvalidLayerPolicyException):
    """Exception raised when an invalid ``protected`` is provided."""


class SELayerPolicyInvalidSettings(SEInvalidLayerPolicyException):
    """Exception raised when an invalid ``settings`` is provided."""
