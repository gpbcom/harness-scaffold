from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEError


class SERoutingError(SEError):
    """Base class for every error raised while routing an agent kind to a tool."""


class SERoutingToolMissingError(SERoutingError):
    """Raised when ``ai-tools`` lists no tool, or the tool of an agent kind has no adapter."""


class SERoutingToolUnavailableError(SERoutingError):
    """Raised when the tool of an agent kind is not installed or has no headless mode.

    Attributes:
        kind (str): The agent kind routed to the tool.
        tool (str): The name of the tool.
    """

    def __init__(self, kind: str, tool: str, cause: str, action: str) -> None:
        """Create the error of one kind and its tool.

        Args:
            kind (str): The agent kind routed to the tool.
            tool (str): The name of the tool.
            cause (str): One sentence that names what went wrong, ending with a full stop.
            action (str): One sentence that says what to do next, ending with a full stop.
        """
        self.kind = kind.strip()
        self.tool = tool.strip()
        super().__init__(cause, action)
