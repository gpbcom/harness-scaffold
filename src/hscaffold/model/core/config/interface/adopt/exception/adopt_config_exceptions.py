from __future__ import annotations

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException


class SEInvalidAdoptConfigException(SEInvalidHarnessConfigException):
    """Base class of every exception raised while validating ``gui.adopt``."""


class SEAdoptConfigInvalidAccounts(SEInvalidAdoptConfigException):
    """Raised when ``gui.adopt.accounts`` is not a list of accounts with distinct names."""


class SEAdoptConfigInvalidBaseUrl(SEInvalidAdoptConfigException):
    """Raised when ``gui.adopt.base-url`` is not an http or https address."""


class SEAdoptConfigInvalidMaxScreens(SEInvalidAdoptConfigException):
    """Raised when ``gui.adopt.max-screens`` is not a whole number of at least one."""


class SEAdoptConfigInvalidStartCommand(SEInvalidAdoptConfigException):
    """Raised when ``gui.adopt.start-command`` is not a non-empty string."""


class SEAdoptConfigInvalidStartTimeoutS(SEInvalidAdoptConfigException):
    """Raised when ``gui.adopt.start-timeout-s`` is not a whole number of at least one."""
