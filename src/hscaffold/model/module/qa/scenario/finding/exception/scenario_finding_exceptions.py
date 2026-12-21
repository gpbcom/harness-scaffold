from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidScenarioFindingException(SEInvalidModelException):
    """Exception raised when an invalid ScenarioFinding is provided."""


class SEScenarioFindingInvalidKind(SEInvalidScenarioFindingException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEScenarioFindingInvalidQuestion(SEInvalidScenarioFindingException):
    """Exception raised when an invalid ``question`` is provided."""


class SEScenarioFindingInvalidScenarios(SEInvalidScenarioFindingException):
    """Exception raised when an invalid ``scenarios`` is provided."""


class SEScenarioFindingInvalidSpecId(SEInvalidScenarioFindingException):
    """Exception raised when an invalid ``spec-id`` is provided."""
