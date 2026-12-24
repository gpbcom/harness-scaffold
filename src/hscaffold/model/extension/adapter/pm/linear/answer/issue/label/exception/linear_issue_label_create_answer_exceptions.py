from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidLinearIssueLabelCreateAnswerException(SEInvalidModelException):
    """Exception raised when an invalid LinearIssueLabelCreateAnswer is provided."""


class SELinearIssueLabelCreateAnswerInvalidIssueLabelCreate(SEInvalidLinearIssueLabelCreateAnswerException):
    """Exception raised when an invalid ``issue_label_create`` is provided."""
