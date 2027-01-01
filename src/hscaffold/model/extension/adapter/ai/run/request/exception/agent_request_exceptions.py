from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidAgentRequestException(SEInvalidModelException):
    """Exception raised when an invalid AgentRequest is provided."""


class SEAgentRequestInvalidAgentKind(SEInvalidAgentRequestException):
    """Exception raised when an invalid ``agent_kind`` is provided."""


class SEAgentRequestInvalidMaxTurns(SEInvalidAgentRequestException):
    """Exception raised when an invalid ``max_turns`` is provided."""


class SEAgentRequestInvalidPrompt(SEInvalidAgentRequestException):
    """Exception raised when an invalid ``prompt`` is provided."""


class SEAgentRequestInvalidReasoning(SEInvalidAgentRequestException):
    """Exception raised when an invalid ``reasoning`` is provided."""


class SEAgentRequestInvalidSandbox(SEInvalidAgentRequestException):
    """Exception raised when an invalid ``sandbox`` is provided."""


class SEAgentRequestInvalidSettingsFile(SEInvalidAgentRequestException):
    """Exception raised when an invalid ``settings_file`` is provided."""


class SEAgentRequestInvalidTaskId(SEInvalidAgentRequestException):
    """Exception raised when an invalid ``task_id`` is provided."""


class SEAgentRequestInvalidTier(SEInvalidAgentRequestException):
    """Exception raised when an invalid ``tier`` is provided."""


class SEAgentRequestInvalidTimeout(SEInvalidAgentRequestException):
    """Exception raised when an invalid ``timeout_s`` is provided."""


class SEAgentRequestInvalidTools(SEInvalidAgentRequestException):
    """Exception raised when an invalid ``tools`` is provided."""


class SEAgentRequestInvalidWorktree(SEInvalidAgentRequestException):
    """Exception raised when an invalid ``worktree`` is provided."""
