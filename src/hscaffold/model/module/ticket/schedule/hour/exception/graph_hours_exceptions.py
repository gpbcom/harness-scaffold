from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidGraphHoursException(SEInvalidModelException):
    """Exception raised when an invalid GraphHours is provided."""


class SEGraphHoursInvalidAgent(SEInvalidGraphHoursException):
    """Exception raised when an invalid ``agent`` is provided."""


class SEGraphHoursInvalidCalibration(SEInvalidGraphHoursException):
    """Exception raised when an invalid ``calibration`` is provided."""


class SEGraphHoursInvalidHuman(SEInvalidGraphHoursException):
    """Exception raised when an invalid ``human`` is provided."""


class SEGraphHoursInvalidPerDayH(SEInvalidGraphHoursException):
    """Exception raised when an invalid ``per_day_h`` is provided."""


class SEGraphHoursSizesDiffer(SEInvalidGraphHoursException):
    """Exception raised when the agent and human hours name different sizes."""
