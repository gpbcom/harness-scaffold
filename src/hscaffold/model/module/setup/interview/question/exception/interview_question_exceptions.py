from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidInterviewQuestionException(SEInvalidModelException):
    """Exception raised when an invalid InterviewQuestion is provided."""


class SEInterviewQuestionDuplicateOption(SEInvalidInterviewQuestionException):
    """Exception raised when two options share one ``id``."""


class SEInterviewQuestionInvalidHarnessKey(SEInvalidInterviewQuestionException):
    """Exception raised when an invalid ``harness_key`` is provided."""


class SEInterviewQuestionInvalidId(SEInvalidInterviewQuestionException):
    """Exception raised when an invalid ``id`` is provided."""


class SEInterviewQuestionInvalidOptions(SEInvalidInterviewQuestionException):
    """Exception raised when an invalid ``options`` is provided."""


class SEInterviewQuestionInvalidPart(SEInvalidInterviewQuestionException):
    """Exception raised when an invalid ``part`` is provided."""


class SEInterviewQuestionInvalidPosition(SEInvalidInterviewQuestionException):
    """Exception raised when an invalid ``position`` is provided."""


class SEInterviewQuestionInvalidText(SEInvalidInterviewQuestionException):
    """Exception raised when an invalid ``text`` is provided."""


class SEInterviewQuestionInvalidTopicId(SEInvalidInterviewQuestionException):
    """Exception raised when an invalid ``topic_id`` is provided."""


class SEInterviewQuestionInvalidTopicTitle(SEInvalidInterviewQuestionException):
    """Exception raised when an invalid ``topic_title`` is provided."""


class SEInterviewQuestionInvalidTotal(SEInvalidInterviewQuestionException):
    """Exception raised when an invalid ``total`` is provided."""


class SEInterviewQuestionOptionCount(SEInvalidInterviewQuestionException):
    """Exception raised when the number of options is neither zero nor within the bounds."""


class SEInterviewQuestionOptionOrder(SEInvalidInterviewQuestionException):
    """Exception raised when the recommended or proposed options are misplaced or repeated."""
