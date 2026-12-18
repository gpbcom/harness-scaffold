from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidClarificationQuestionException(SEInvalidModelException):
    """Exception raised when an invalid ClarificationQuestion is provided."""


class SEClarificationQuestionAnswerIncomplete(SEInvalidClarificationQuestionException):
    """Exception raised when ``answer`` and ``answered_at`` are not given together."""


class SEClarificationQuestionInvalidAnswer(SEInvalidClarificationQuestionException):
    """Exception raised when an invalid ``answer`` is provided."""


class SEClarificationQuestionInvalidAnsweredAt(SEInvalidClarificationQuestionException):
    """Exception raised when an invalid ``answered_at`` is provided."""


class SEClarificationQuestionInvalidApplied(SEInvalidClarificationQuestionException):
    """Exception raised when an invalid ``applied`` is provided."""


class SEClarificationQuestionInvalidId(SEInvalidClarificationQuestionException):
    """Exception raised when an invalid ``id`` is provided."""


class SEClarificationQuestionInvalidMode(SEInvalidClarificationQuestionException):
    """Exception raised when an invalid ``mode`` is provided."""


class SEClarificationQuestionInvalidTextDigest(SEInvalidClarificationQuestionException):
    """Exception raised when an invalid ``text_digest`` is provided."""
