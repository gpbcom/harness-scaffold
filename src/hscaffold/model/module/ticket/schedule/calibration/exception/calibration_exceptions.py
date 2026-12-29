from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidCalibrationException(SEInvalidModelException):
    """Exception raised when an invalid Calibration is provided."""


class SECalibrationInvalidAgent(SEInvalidCalibrationException):
    """Exception raised when an invalid ``agent`` is provided."""


class SECalibrationInvalidEstimatedH(SEInvalidCalibrationException):
    """Exception raised when an invalid ``estimated_h`` is provided."""


class SECalibrationInvalidMeasuredH(SEInvalidCalibrationException):
    """Exception raised when an invalid ``measured_h`` is provided."""


class SECalibrationInvalidPhase(SEInvalidCalibrationException):
    """Exception raised when an invalid ``phase`` is provided."""


class SECalibrationInvalidRatio(SEInvalidCalibrationException):
    """Exception raised when an invalid ``ratio`` is provided."""


class SECalibrationInvalidSizes(SEInvalidCalibrationException):
    """Exception raised when an invalid ``sizes`` is provided."""


class SECalibrationInvalidTickets(SEInvalidCalibrationException):
    """Exception raised when an invalid ``tickets`` is provided."""
