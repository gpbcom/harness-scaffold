from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLinearProjectUpdateAnswerException(SEInvalidModelException):
    """Exception raised when an invalid LinearProjectUpdateAnswer is provided."""


class SELinearProjectUpdateAnswerInvalidProjectUpdate(SEInvalidLinearProjectUpdateAnswerException):
    """Exception raised when an invalid ``project_update`` is provided."""
