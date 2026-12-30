from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidStepShapingException(SEInvalidModelException):
    """Exception raised when an invalid StepShaping is provided."""


class SEStepShapingInvalidCompanySource(SEInvalidStepShapingException):
    """Exception raised when an invalid ``company_source`` is provided."""


class SEStepShapingInvalidCompanyVersion(SEInvalidStepShapingException):
    """Exception raised when an invalid ``company_version`` is provided."""


class SEStepShapingInvalidInputs(SEInvalidStepShapingException):
    """Exception raised when an invalid ``inputs`` is provided."""


class SEStepShapingInvalidRefusals(SEInvalidStepShapingException):
    """Exception raised when an invalid ``refusals`` is provided."""


class SEStepShapingInvalidToolCalls(SEInvalidStepShapingException):
    """Exception raised when an invalid ``tool_calls`` is provided."""
