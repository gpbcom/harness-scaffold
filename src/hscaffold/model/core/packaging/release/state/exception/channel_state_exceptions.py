from __future__ import annotations

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException


class SEInvalidChannelStateException(SEInvalidModelException):
    """Base class of every exception raised while validating a channel state."""


class SEChannelStateInvalidChannel(SEInvalidChannelStateException):
    """Raised when ``channel`` is invalid."""


class SEChannelStateInvalidState(SEInvalidChannelStateException):
    """Raised when ``state`` is invalid."""
