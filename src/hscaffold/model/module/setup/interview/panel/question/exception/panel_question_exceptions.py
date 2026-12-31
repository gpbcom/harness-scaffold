from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPanelQuestionException(SEInvalidModelException):
    """Exception raised when an invalid PanelQuestion is provided."""


class SEPanelQuestionInvalidOptions(SEInvalidPanelQuestionException):
    """Exception raised when an invalid ``options`` is provided."""


class SEPanelQuestionInvalidQuestion(SEInvalidPanelQuestionException):
    """Exception raised when an invalid ``question`` is provided."""


class SEPanelQuestionInvalidReason(SEInvalidPanelQuestionException):
    """Exception raised when an invalid ``reason`` is provided."""
