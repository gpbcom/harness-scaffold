from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidInterviewTopicException(SEInvalidModelException):
    """Exception raised when an invalid InterviewTopic is provided."""


class SEInterviewTopicDuplicateAnswer(SEInvalidInterviewTopicException):
    """Exception raised when two answers of a topic share one ``id``."""


class SEInterviewTopicForeignAnswer(SEInvalidInterviewTopicException):
    """Exception raised when an answer belongs to another topic."""


class SEInterviewTopicInvalidAnswers(SEInvalidInterviewTopicException):
    """Exception raised when an invalid ``answers`` is provided."""


class SEInterviewTopicInvalidId(SEInvalidInterviewTopicException):
    """Exception raised when an invalid ``id`` is provided."""


class SEInterviewTopicInvalidPart(SEInvalidInterviewTopicException):
    """Exception raised when an invalid ``part`` is provided."""


class SEInterviewTopicInvalidReason(SEInvalidInterviewTopicException):
    """Exception raised when an invalid ``reason`` is provided."""


class SEInterviewTopicInvalidState(SEInvalidInterviewTopicException):
    """Exception raised when an invalid ``state`` is provided."""


class SEInterviewTopicInvalidTitle(SEInvalidInterviewTopicException):
    """Exception raised when an invalid ``title`` is provided."""


class SEInterviewTopicNoReason(SEInvalidInterviewTopicException):
    """Exception raised when an open or not-applicable topic has no ``reason``."""
