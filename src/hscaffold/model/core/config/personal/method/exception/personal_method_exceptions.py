from __future__ import annotations

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException


class SEInvalidPersonalMethodException(SEInvalidHarnessConfigException):
    """Base class of every exception raised while validating the personal ``method`` section."""


class SEPersonalMethodInvalidOverridesDir(SEInvalidPersonalMethodException):
    """Raised when ``method.overrides-dir`` is invalid."""


class SEPersonalMethodInvalidRules(SEInvalidPersonalMethodException):
    """Raised when ``method.rules`` is invalid."""


class SEPersonalMethodInvalidWorkflow(SEInvalidPersonalMethodException):
    """Raised when ``method.workflow`` is invalid."""
