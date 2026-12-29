from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidGanttSettingsException(SEInvalidModelException):
    """Exception raised when an invalid GanttSettings is provided."""


class SEGanttSettingsDuplicateKind(SEInvalidGanttSettingsException):
    """Exception raised when two area kinds have the same ``kind``."""


class SEGanttSettingsInvalidAreaKinds(SEInvalidGanttSettingsException):
    """Exception raised when an invalid ``area_kinds`` is provided."""


class SEGanttSettingsInvalidCalendarDays(SEInvalidGanttSettingsException):
    """Exception raised when an invalid ``calendar_days`` is provided."""


class SEGanttSettingsInvalidCalibrationMinTickets(SEInvalidGanttSettingsException):
    """Exception raised when an invalid ``calibration_min_tickets`` is provided."""


class SEGanttSettingsInvalidUnlockedLanes(SEInvalidGanttSettingsException):
    """Exception raised when an invalid ``unlocked_lanes`` is provided."""
