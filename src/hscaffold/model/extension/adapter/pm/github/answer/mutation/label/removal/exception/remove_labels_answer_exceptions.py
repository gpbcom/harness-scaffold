from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRemoveLabelsAnswerException(SEInvalidModelException):
    """Exception raised when an invalid RemoveLabelsAnswer is provided."""


class SERemoveLabelsAnswerInvalidRemoveLabelsFromLabelable(SEInvalidRemoveLabelsAnswerException):
    """Exception raised when an invalid ``remove_labels_from_labelable`` is provided."""
