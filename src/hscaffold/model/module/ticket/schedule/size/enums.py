from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class CalibrationRule(StrEnum):
    """How the hours of one size were calibrated (REQ-T04-12).

    Attributes:
        MEDIAN (str): From the median of the measured hours of the size.
        RATIO (str): From the estimate, scaled by the ratio of measured to estimated hours.
    """

    MEDIAN = "median"
    RATIO = "ratio"
