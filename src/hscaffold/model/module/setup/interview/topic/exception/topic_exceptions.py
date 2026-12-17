from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidTopicException(SEInvalidModelException):
    """Exception raised when an invalid Topic is provided."""


class SETopicInvalidBecomes(SEInvalidTopicException):
    """Exception raised when an invalid ``becomes`` is provided."""


class SETopicInvalidCondition(SEInvalidTopicException):
    """Exception raised when an invalid ``condition`` is provided."""


class SETopicInvalidGroup(SEInvalidTopicException):
    """Exception raised when an invalid ``group`` is provided."""


class SETopicInvalidId(SEInvalidTopicException):
    """Exception raised when an invalid ``id`` is provided."""


class SETopicInvalidPart(SEInvalidTopicException):
    """Exception raised when an invalid ``part`` is provided."""


class SETopicInvalidQuestions(SEInvalidTopicException):
    """Exception raised when invalid ``questions`` are provided."""


class SETopicInvalidSets(SEInvalidTopicException):
    """Exception raised when invalid ``sets`` are provided."""


class SETopicInvalidTitle(SEInvalidTopicException):
    """Exception raised when an invalid ``title`` is provided."""
