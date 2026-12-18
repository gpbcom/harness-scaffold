from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidScenarioAmbiguityException(SEInvalidModelException):
    """Exception raised when an invalid ScenarioAmbiguity is provided."""


class SEScenarioAmbiguityInvalidOptions(SEInvalidScenarioAmbiguityException):
    """Exception raised when an invalid ``options`` is provided."""


class SEScenarioAmbiguityInvalidQuestion(SEInvalidScenarioAmbiguityException):
    """Exception raised when an invalid ``question`` is provided."""


class SEScenarioAmbiguityInvalidSpecRefs(SEInvalidScenarioAmbiguityException):
    """Exception raised when an invalid ``spec-refs`` is provided."""
