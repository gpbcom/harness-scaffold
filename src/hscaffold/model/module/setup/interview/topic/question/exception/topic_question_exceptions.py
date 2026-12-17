from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidTopicQuestionException(SEInvalidModelException):
    """Exception raised when an invalid TopicQuestion is provided."""


class SETopicQuestionInvalidAddedBy(SEInvalidTopicQuestionException):
    """Exception raised when an invalid ``added-by`` is provided."""


class SETopicQuestionInvalidCondition(SEInvalidTopicQuestionException):
    """Exception raised when an invalid ``condition`` is provided."""


class SETopicQuestionInvalidId(SEInvalidTopicQuestionException):
    """Exception raised when an invalid ``id`` is provided."""


class SETopicQuestionInvalidOptions(SEInvalidTopicQuestionException):
    """Exception raised when invalid ``options`` are provided."""


class SETopicQuestionInvalidOwnAnswer(SEInvalidTopicQuestionException):
    """Exception raised when an invalid ``own-answer`` is provided."""


class SETopicQuestionInvalidText(SEInvalidTopicQuestionException):
    """Exception raised when an invalid ``text`` is provided."""
