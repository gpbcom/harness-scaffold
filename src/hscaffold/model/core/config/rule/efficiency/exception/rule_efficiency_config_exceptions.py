from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRuleEfficiencyConfigException(SEInvalidModelException):
    """Base class of every exception raised while validating ``rules.efficiency``."""


class SERuleEfficiencyConfigInvalidRequiredBeforeNextPhase(SEInvalidRuleEfficiencyConfigException):
    """Raised when ``rules.efficiency.required-before-next-phase`` is not a boolean."""
