from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidSetupStateException(SEInvalidModelException):
    """Exception raised when an invalid SetupState is provided."""


class SESetupStateDuplicateId(SEInvalidSetupStateException):
    """Exception raised when two entries of ``steps`` share one ``id``."""


class SESetupStateDuplicateOrder(SEInvalidSetupStateException):
    """Exception raised when two entries of ``steps`` share one ``order``."""


class SESetupStateInvalidConfigHash(SEInvalidSetupStateException):
    """Exception raised when an invalid ``config_hash`` is provided."""


class SESetupStateInvalidEngineVersion(SEInvalidSetupStateException):
    """Exception raised when an invalid ``engine_version`` is provided."""


class SESetupStateInvalidSteps(SEInvalidSetupStateException):
    """Exception raised when an invalid ``steps`` is provided."""


class SESetupStateUnknownStep(SEInvalidSetupStateException):
    """Exception raised when a step to replace is not in ``steps``."""
