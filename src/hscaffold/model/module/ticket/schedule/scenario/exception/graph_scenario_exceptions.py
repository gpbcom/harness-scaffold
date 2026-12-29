from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidGraphScenarioException(SEInvalidModelException):
    """Exception raised when an invalid GraphScenario is provided."""


class SEGraphScenarioInvalidLanes(SEInvalidGraphScenarioException):
    """Exception raised when an invalid ``lanes`` is provided."""


class SEGraphScenarioInvalidName(SEInvalidGraphScenarioException):
    """Exception raised when an invalid ``name`` is provided."""


class SEGraphScenarioInvalidReviewFactor(SEInvalidGraphScenarioException):
    """Exception raised when an invalid ``review_factor`` is provided."""
