from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEError


class SEAgentRunError(SEError):
    """Base class for every error raised while running one agent through an AI coding tool.

    Attributes:
        task_id (str): The identifier of the task the run was for.
        tool (str): The display name of the AI coding tool.
    """

    def __init__(self, task_id: str, tool: str, cause: str, action: str) -> None:
        """Create one agent run error.

        Args:
            task_id (str): The identifier of the task the run was for.
            tool (str): The display name of the AI coding tool.
            cause (str): One sentence that names the tool and what went wrong.
            action (str): One sentence that says how to fix it.
        """
        self.task_id = task_id.strip()
        self.tool = tool.strip()
        super().__init__(cause, action)


class SEAgentOutputUnreadable(SEAgentRunError):
    """Raised when the answer of the agent cannot be read."""


class SEAgentTimeout(SEAgentRunError):
    """Raised when the agent ran past its timeout."""


class SEAgentUnavailable(SEAgentRunError):
    """Raised when the tool is missing, has no headless mode, or cannot map the tier."""
