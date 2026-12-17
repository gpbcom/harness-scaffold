from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidInterviewAnswerException(SEInvalidModelException):
    """Exception raised when an invalid InterviewAnswer is provided."""


class SEInterviewAnswerInvalidAnswer(SEInvalidInterviewAnswerException):
    """Exception raised when an invalid ``answer`` is provided."""


class SEInterviewAnswerInvalidGivenBy(SEInvalidInterviewAnswerException):
    """Exception raised when an invalid ``given_by`` is provided."""


class SEInterviewAnswerInvalidHarnessKey(SEInvalidInterviewAnswerException):
    """Exception raised when an invalid ``harness_key`` is provided."""


class SEInterviewAnswerInvalidHistory(SEInvalidInterviewAnswerException):
    """Exception raised when an invalid ``history`` is provided."""


class SEInterviewAnswerInvalidId(SEInvalidInterviewAnswerException):
    """Exception raised when an invalid ``id`` is provided."""


class SEInterviewAnswerInvalidOn(SEInvalidInterviewAnswerException):
    """Exception raised when an invalid ``on`` is provided."""


class SEInterviewAnswerInvalidOption(SEInvalidInterviewAnswerException):
    """Exception raised when an invalid ``option`` is provided."""


class SEInterviewAnswerInvalidProposedBy(SEInvalidInterviewAnswerException):
    """Exception raised when an invalid ``proposed_by`` is provided."""


class SEInterviewAnswerInvalidQuestion(SEInvalidInterviewAnswerException):
    """Exception raised when an invalid ``question`` is provided."""


class SEInterviewAnswerInvalidReason(SEInvalidInterviewAnswerException):
    """Exception raised when an invalid ``reason`` is provided."""


class SEInterviewAnswerInvalidSource(SEInvalidInterviewAnswerException):
    """Exception raised when an invalid ``source`` is provided."""


class SEInterviewAnswerInvalidState(SEInvalidInterviewAnswerException):
    """Exception raised when an invalid ``state`` is provided."""


class SEInterviewAnswerNoAuthor(SEInvalidInterviewAnswerException):
    """Exception raised when an answered answer has no ``given_by``."""


class SEInterviewAnswerNoReason(SEInvalidInterviewAnswerException):
    """Exception raised when an open or not-applicable answer has no ``reason``."""


class SEInterviewAnswerNoSource(SEInvalidInterviewAnswerException):
    """Exception raised when a proposed answer has no ``proposed_by``."""


class SEInterviewAnswerNoText(SEInvalidInterviewAnswerException):
    """Exception raised when an answered or proposed answer has no ``answer``."""
