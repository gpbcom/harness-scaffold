from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidTopicOptionException(SEInvalidModelException):
    """Exception raised when an invalid TopicOption is provided."""


class SETopicOptionInvalidAddedBy(SEInvalidTopicOptionException):
    """Exception raised when an invalid ``added-by`` is provided."""


class SETopicOptionInvalidLabel(SEInvalidTopicOptionException):
    """Exception raised when an invalid ``label`` is provided."""


class SETopicOptionInvalidRecommended(SEInvalidTopicOptionException):
    """Exception raised when an invalid ``recommended`` is provided."""
