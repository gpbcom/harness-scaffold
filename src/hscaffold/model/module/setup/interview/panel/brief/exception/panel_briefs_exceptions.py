from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPanelBriefsException(SEInvalidModelException):
    """Exception raised when an invalid PanelBriefs is provided."""


class SEPanelBriefsInvalidRoles(SEInvalidPanelBriefsException):
    """Exception raised when an invalid ``roles`` is provided."""


class SEPanelBriefsInvalidTechniques(SEInvalidPanelBriefsException):
    """Exception raised when an invalid ``techniques`` is provided."""
