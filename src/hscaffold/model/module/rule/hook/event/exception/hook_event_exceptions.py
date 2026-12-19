from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidHookEventException(SEInvalidModelException):
    """Exception raised when an invalid HookEvent is provided."""


class SEHookEventInvalidAgentId(SEInvalidHookEventException):
    """Exception raised when an invalid ``agent_id`` is provided."""


class SEHookEventInvalidCommand(SEInvalidHookEventException):
    """Exception raised when an invalid ``command`` is provided."""


class SEHookEventInvalidCwd(SEInvalidHookEventException):
    """Exception raised when an invalid ``cwd`` is provided."""


class SEHookEventInvalidMode(SEInvalidHookEventException):
    """Exception raised when an invalid ``mode`` is provided."""


class SEHookEventInvalidName(SEInvalidHookEventException):
    """Exception raised when an invalid ``name`` is provided."""


class SEHookEventInvalidPaths(SEInvalidHookEventException):
    """Exception raised when an invalid ``paths`` is provided."""


class SEHookEventInvalidTool(SEInvalidHookEventException):
    """Exception raised when an invalid ``tool`` is provided."""


class SEHookEventInvalidToolName(SEInvalidHookEventException):
    """Exception raised when an invalid ``tool_name`` is provided."""
