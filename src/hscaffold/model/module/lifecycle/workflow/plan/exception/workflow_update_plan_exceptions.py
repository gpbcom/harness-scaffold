from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidWorkflowUpdatePlanException(SEInvalidModelException):
    """Exception raised when an invalid WorkflowUpdatePlan is provided."""


class SEWorkflowUpdatePlanDuplicateChange(SEInvalidWorkflowUpdatePlanException):
    """Exception raised when two changes update the same pack."""


class SEWorkflowUpdatePlanInvalidChanges(SEInvalidWorkflowUpdatePlanException):
    """Exception raised when an invalid ``changes`` is provided."""


class SEWorkflowUpdatePlanInvalidMerges(SEInvalidWorkflowUpdatePlanException):
    """Exception raised when an invalid ``merges`` is provided."""


class SEWorkflowUpdatePlanInvalidRefusals(SEInvalidWorkflowUpdatePlanException):
    """Exception raised when an invalid ``refusals`` is provided."""
