from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPanelTechniqueBriefsException(SEInvalidModelException):
    """Exception raised when an invalid PanelTechniqueBriefs is provided."""


class SEPanelTechniqueBriefsInvalidBrief(SEInvalidPanelTechniqueBriefsException):
    """Exception raised when an invalid ``brief`` is provided."""
