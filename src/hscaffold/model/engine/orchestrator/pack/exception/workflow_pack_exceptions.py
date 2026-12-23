from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidWorkflowPackException(SEInvalidModelException):
    """Base class of every exception raised while validating a workflow pack."""


class SEWorkflowPackDuplicateStep(SEInvalidWorkflowPackException):
    """Raised when two steps of a workflow pack share a name."""


class SEWorkflowPackInvalidEngine(SEInvalidWorkflowPackException):
    """Raised when the ``engine`` of a workflow pack is invalid."""


class SEWorkflowPackInvalidName(SEInvalidWorkflowPackException):
    """Raised when the ``name`` of a workflow pack is invalid."""


class SEWorkflowPackInvalidSteps(SEInvalidWorkflowPackException):
    """Raised when the ``steps`` of a workflow pack is invalid."""


class SEWorkflowPackInvalidVersion(SEInvalidWorkflowPackException):
    """Raised when the ``version`` of a workflow pack is invalid."""


class SEWorkflowPackRemovesControl(SEInvalidWorkflowPackException):
    """Raised when the steps of a workflow pack would remove a control of the person."""
