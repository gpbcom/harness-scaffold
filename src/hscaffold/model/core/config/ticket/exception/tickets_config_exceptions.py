from __future__ import annotations

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException


class SEInvalidTicketsConfigException(SEInvalidModelException):
    """Base class of every exception raised while validating ``tickets``."""


class SETicketsConfigInvalidMaxRunning(SEInvalidTicketsConfigException):
    """Raised when ``tickets.max-running`` is not an integer of at least its minimum."""


class SETicketsConfigInvalidPilots(SEInvalidTicketsConfigException):
    """Raised when ``tickets.pilots`` is not true or false."""
