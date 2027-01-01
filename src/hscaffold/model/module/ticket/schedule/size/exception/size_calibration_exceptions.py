from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidSizeCalibrationException(SEInvalidModelException):
    """Exception raised when an invalid SizeCalibration is provided."""


class SESizeCalibrationInvalidEstimateH(SEInvalidSizeCalibrationException):
    """Exception raised when an invalid ``estimate_h`` is provided."""


class SESizeCalibrationInvalidMedianH(SEInvalidSizeCalibrationException):
    """Exception raised when an invalid ``median_h`` is provided."""


class SESizeCalibrationInvalidRule(SEInvalidSizeCalibrationException):
    """Exception raised when an invalid ``rule`` is provided."""


class SESizeCalibrationInvalidSize(SEInvalidSizeCalibrationException):
    """Exception raised when an invalid ``size`` is provided."""


class SESizeCalibrationInvalidTickets(SEInvalidSizeCalibrationException):
    """Exception raised when an invalid ``tickets`` is provided."""
