from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPlacementNodeException(SEInvalidModelException):
    """Exception raised when an invalid PlacementNode is provided."""


class SEPlacementNodeInvalidFieldValueByName(SEInvalidPlacementNodeException):
    """Exception raised when an invalid ``field_value_by_name`` is provided."""


class SEPlacementNodeInvalidId(SEInvalidPlacementNodeException):
    """Exception raised when an invalid ``id`` is provided."""


class SEPlacementNodeInvalidProject(SEInvalidPlacementNodeException):
    """Exception raised when an invalid ``project`` is provided."""
