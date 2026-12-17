from __future__ import annotations

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException


class SEInvalidRuleHooksConfigException(SEInvalidHarnessConfigException):
    """Base class of every exception raised while validating ``rules.hooks``."""


class SERuleHooksConfigInvalidCheck(SEInvalidRuleHooksConfigException):
    """Raised when ``rules.hooks.check`` is not a boolean."""


class SERuleHooksConfigInvalidFixRounds(SEInvalidRuleHooksConfigException):
    """Raised when ``rules.hooks.max-fix-rounds`` is not an integer within its bounds."""


class SERuleHooksConfigInvalidFormat(SEInvalidRuleHooksConfigException):
    """Raised when ``rules.hooks.format`` is not a boolean."""
