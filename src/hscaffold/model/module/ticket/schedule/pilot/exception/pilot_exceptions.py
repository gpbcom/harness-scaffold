from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPilotException(SEInvalidModelException):
    """Exception raised when an invalid Pilot is provided."""


class SEPilotInvalidAreas(SEInvalidPilotException):
    """Exception raised when an invalid ``areas`` is provided."""


class SEPilotInvalidKind(SEInvalidPilotException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEPilotInvalidLabel(SEInvalidPilotException):
    """Exception raised when an invalid ``label`` is provided."""


class SEPilotInvalidOthers(SEInvalidPilotException):
    """Exception raised when an invalid ``others`` is provided."""


class SEPilotInvalidPilot(SEInvalidPilotException):
    """Exception raised when an invalid ``pilot`` is provided."""
