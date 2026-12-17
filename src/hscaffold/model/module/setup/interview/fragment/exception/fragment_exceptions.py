from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidFragmentException(SEInvalidModelException):
    """Exception raised when an invalid Fragment is provided."""


class SEFragmentDuplicateTopic(SEInvalidFragmentException):
    """Exception raised when a topic is named twice in one fragment."""


class SEFragmentInvalidTopics(SEInvalidFragmentException):
    """Exception raised when invalid ``topics`` are provided."""
