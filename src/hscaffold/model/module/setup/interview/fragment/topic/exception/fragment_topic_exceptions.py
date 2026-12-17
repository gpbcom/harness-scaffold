from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidFragmentTopicException(SEInvalidModelException):
    """Exception raised when an invalid FragmentTopic is provided."""


class SEFragmentTopicEmpty(SEInvalidFragmentTopicException):
    """Exception raised when a fragment topic adds no option and no question."""


class SEFragmentTopicInvalidOptions(SEInvalidFragmentTopicException):
    """Exception raised when invalid ``options`` are provided."""


class SEFragmentTopicInvalidQuestions(SEInvalidFragmentTopicException):
    """Exception raised when invalid ``questions`` are provided."""


class SEFragmentTopicInvalidTopic(SEInvalidFragmentTopicException):
    """Exception raised when an invalid ``topic`` is provided."""
