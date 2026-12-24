from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidSetStatusAnswerException(SEInvalidModelException):
    """Exception raised when an invalid SetStatusAnswer is provided."""


class SESetStatusAnswerInvalidUpdateProjectV2ItemFieldValue(SEInvalidSetStatusAnswerException):
    """Exception raised when an invalid ``update_project_v2_item_field_value`` is provided."""
