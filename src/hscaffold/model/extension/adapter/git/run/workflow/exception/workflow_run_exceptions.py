from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidWorkflowRunException(SEInvalidModelException):
    """Exception raised when an invalid WorkflowRun is provided."""


class SEWorkflowRunInvalidAddress(SEInvalidWorkflowRunException):
    """Exception raised when an invalid ``address`` is provided."""


class SEWorkflowRunInvalidId(SEInvalidWorkflowRunException):
    """Exception raised when an invalid ``id`` is provided."""


class SEWorkflowRunInvalidState(SEInvalidWorkflowRunException):
    """Exception raised when an invalid ``state`` is provided."""


class SEWorkflowRunInvalidWorkflow(SEInvalidWorkflowRunException):
    """Exception raised when an invalid ``workflow`` is provided."""
