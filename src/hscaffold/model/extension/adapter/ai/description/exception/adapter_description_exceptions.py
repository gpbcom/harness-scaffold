from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidAdapterDescriptionException(SEInvalidModelException):
    """Exception raised when an invalid AdapterDescription is provided."""


class SEAdapterDescriptionInvalidCapabilities(SEInvalidAdapterDescriptionException):
    """Exception raised when invalid ``capabilities`` are provided."""


class SEAdapterDescriptionInvalidId(SEInvalidAdapterDescriptionException):
    """Exception raised when an invalid ``id`` is provided."""


class SEAdapterDescriptionInvalidName(SEInvalidAdapterDescriptionException):
    """Exception raised when an invalid ``name`` is provided."""


class SEAdapterDescriptionInvalidScopes(SEInvalidAdapterDescriptionException):
    """Exception raised when invalid ``scopes`` are provided."""
