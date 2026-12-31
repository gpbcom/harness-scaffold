from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPanelAnswerException(SEInvalidModelException):
    """Exception raised when an invalid PanelAnswer is provided."""


class SEPanelAnswerInvalidProposals(SEInvalidPanelAnswerException):
    """Exception raised when an invalid ``proposals`` is provided."""
