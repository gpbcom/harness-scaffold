from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPanelRoleBriefsException(SEInvalidModelException):
    """Exception raised when an invalid PanelRoleBriefs is provided."""


class SEPanelRoleBriefsInvalidBrief(SEInvalidPanelRoleBriefsException):
    """Exception raised when an invalid ``brief`` is provided."""
