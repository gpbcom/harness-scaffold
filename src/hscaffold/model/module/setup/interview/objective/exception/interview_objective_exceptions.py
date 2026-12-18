from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidInterviewObjectiveException(SEInvalidModelException):
    """Exception raised when an invalid InterviewObjective is provided."""


class SEInterviewObjectiveInvalidBand(SEInvalidInterviewObjectiveException):
    """Exception raised when an invalid ``passable``, ``good`` or ``excellent`` is provided."""


class SEInterviewObjectiveInvalidName(SEInvalidInterviewObjectiveException):
    """Exception raised when an invalid ``name`` is provided."""


class SEInterviewObjectiveInvalidScaled(SEInvalidInterviewObjectiveException):
    """Exception raised when an invalid ``scaled`` is provided."""


class SEInterviewObjectiveNoValue(SEInvalidInterviewObjectiveException):
    """Exception raised when an objective has no value in any band."""
