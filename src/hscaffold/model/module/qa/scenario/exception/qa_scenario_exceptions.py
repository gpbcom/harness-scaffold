from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidQaScenarioException(SEInvalidModelException):
    """Exception raised when an invalid QaScenario is provided."""


class SEQaScenarioInvalidAmbiguity(SEInvalidQaScenarioException):
    """Exception raised when an invalid ``ambiguity`` is provided."""


class SEQaScenarioInvalidClock(SEInvalidQaScenarioException):
    """Exception raised when an invalid ``clock`` is provided."""


class SEQaScenarioInvalidFixtures(SEInvalidQaScenarioException):
    """Exception raised when an invalid ``fixtures`` is provided."""


class SEQaScenarioInvalidGiven(SEInvalidQaScenarioException):
    """Exception raised when an invalid ``given`` is provided."""


class SEQaScenarioInvalidId(SEInvalidQaScenarioException):
    """Exception raised when an invalid ``id`` is provided."""


class SEQaScenarioInvalidKind(SEInvalidQaScenarioException):
    """Exception raised when an invalid ``kind`` is provided."""


class SEQaScenarioInvalidOracle(SEInvalidQaScenarioException):
    """Exception raised when an invalid ``oracle`` is provided."""


class SEQaScenarioInvalidPersona(SEInvalidQaScenarioException):
    """Exception raised when an invalid ``persona`` is provided."""


class SEQaScenarioInvalidRelease(SEInvalidQaScenarioException):
    """Exception raised when an invalid ``release`` is provided."""


class SEQaScenarioInvalidRuleRefs(SEInvalidQaScenarioException):
    """Exception raised when an invalid ``rule-refs`` is provided."""


class SEQaScenarioInvalidScript(SEInvalidQaScenarioException):
    """Exception raised when an invalid ``script`` is provided."""


class SEQaScenarioInvalidSeverityIfFailed(SEInvalidQaScenarioException):
    """Exception raised when an invalid ``severity-if-failed`` is provided."""


class SEQaScenarioInvalidSpecRefs(SEInvalidQaScenarioException):
    """Exception raised when an invalid ``spec-refs`` is provided."""


class SEQaScenarioInvalidStatus(SEInvalidQaScenarioException):
    """Exception raised when an invalid ``status`` is provided."""


class SEQaScenarioInvalidSurface(SEInvalidQaScenarioException):
    """Exception raised when an invalid ``surface`` is provided."""


class SEQaScenarioInvalidThen(SEInvalidQaScenarioException):
    """Exception raised when an invalid ``then`` is provided."""


class SEQaScenarioInvalidTitle(SEInvalidQaScenarioException):
    """Exception raised when an invalid ``title`` is provided."""


class SEQaScenarioInvalidWhen(SEInvalidQaScenarioException):
    """Exception raised when an invalid ``when`` is provided."""


class SEQaScenarioJudgeOutsideUx(SEInvalidQaScenarioException):
    """Raised when a scenario uses the ``judge`` oracle for a kind other than ``ux``."""


class SEQaScenarioNoCitation(SEInvalidQaScenarioException):
    """Raised when a ``then`` line does not end with the citation of the specifications it rests on."""


class SEQaScenarioNoScript(SEInvalidQaScenarioException):
    """Raised when an accepted scenario has no ``script``."""


class SEQaScenarioUnknownSpecRef(SEInvalidQaScenarioException):
    """Raised when a cited specification ID is not one of the known IDs."""
