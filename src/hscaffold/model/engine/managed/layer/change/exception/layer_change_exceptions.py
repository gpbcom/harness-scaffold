from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLayerChangeException(SEInvalidModelException):
    """Exception raised when an invalid LayerChange is provided."""


class SELayerChangeInvalidAfter(SEInvalidLayerChangeException):
    """Exception raised when an invalid ``after`` is provided."""


class SELayerChangeInvalidFields(SEInvalidLayerChangeException):
    """Exception raised when an invalid ``fields`` is provided."""


class SELayerChangeInvalidKey(SEInvalidLayerChangeException):
    """Exception raised when an invalid ``key`` is provided."""


class SELayerChangeInvalidOperation(SEInvalidLayerChangeException):
    """Exception raised when an invalid ``operation`` is provided."""


class SELayerChangeInvalidReason(SEInvalidLayerChangeException):
    """Exception raised when an invalid ``reason`` is provided."""
