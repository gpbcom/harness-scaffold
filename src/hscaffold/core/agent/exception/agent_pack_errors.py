from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEError


class SEAgentPackError(SEError):
    """Base class for every error raised while reading an agent pack."""


class SEAgentPackBodyMissing(SEAgentPackError):
    """Raised when a kind of the ``agent-pack`` section has no body file that can be read."""


class SEAgentPackFileInvalid(SEAgentPackError):
    """Raised when the text of an agent, or the pack of a folder, is invalid."""


class SEAgentPackFileUnreadable(SEAgentPackError):
    """Raised when the folder of a pack, or a file in it, cannot be read."""


class SEAgentPackSectionInvalid(SEAgentPackError):
    """Raised when the ``agent-pack`` section is missing, is not a mapping or holds an invalid definition."""
