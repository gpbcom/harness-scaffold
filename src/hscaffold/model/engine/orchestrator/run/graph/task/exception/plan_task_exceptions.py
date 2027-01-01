from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidPlanTaskException(SEInvalidModelException):
    """Exception raised when an invalid PlanTask is provided."""


class SEPlanTaskInvalidAgent(SEInvalidPlanTaskException):
    """Exception raised when an invalid ``agent`` is provided."""


class SEPlanTaskInvalidBrief(SEInvalidPlanTaskException):
    """Exception raised when an invalid ``brief`` is provided."""


class SEPlanTaskInvalidChanges(SEInvalidPlanTaskException):
    """Exception raised when an invalid ``changes`` is provided."""


class SEPlanTaskInvalidCovers(SEInvalidPlanTaskException):
    """Exception raised when an invalid ``covers`` is provided."""


class SEPlanTaskInvalidDependsOn(SEInvalidPlanTaskException):
    """Exception raised when an invalid ``depends_on`` is provided."""


class SEPlanTaskInvalidDoneWhen(SEInvalidPlanTaskException):
    """Exception raised when an invalid ``done_when`` is provided."""


class SEPlanTaskInvalidFiles(SEInvalidPlanTaskException):
    """Exception raised when an invalid ``files`` is provided."""


class SEPlanTaskInvalidId(SEInvalidPlanTaskException):
    """Exception raised when an invalid ``id`` is provided."""


class SEPlanTaskInvalidInterface(SEInvalidPlanTaskException):
    """Exception raised when an invalid ``interface`` is provided."""


class SEPlanTaskInvalidTitle(SEInvalidPlanTaskException):
    """Exception raised when an invalid ``title`` is provided."""
