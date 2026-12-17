from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidSetupStepException(SEInvalidModelException):
    """Exception raised when an invalid SetupStep is provided."""


class SESetupStepInvalidEndedAt(SEInvalidSetupStepException):
    """Exception raised when an invalid ``ended_at`` is provided."""


class SESetupStepInvalidFiles(SEInvalidSetupStepException):
    """Exception raised when an invalid ``files`` is provided."""


class SESetupStepInvalidId(SEInvalidSetupStepException):
    """Exception raised when an invalid ``id`` is provided."""


class SESetupStepInvalidOrder(SEInvalidSetupStepException):
    """Exception raised when an invalid ``order`` is provided."""


class SESetupStepInvalidReason(SEInvalidSetupStepException):
    """Exception raised when an invalid ``reason`` is provided."""


class SESetupStepInvalidStartedAt(SEInvalidSetupStepException):
    """Exception raised when an invalid ``started_at`` is provided."""


class SESetupStepInvalidState(SEInvalidSetupStepException):
    """Exception raised when an invalid ``state`` is provided."""


class SESetupStepInvalidTitle(SEInvalidSetupStepException):
    """Exception raised when an invalid ``title`` is provided."""
