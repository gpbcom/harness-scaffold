from __future__ import annotations

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException


class SEInvalidAccountConfigException(SEInvalidHarnessConfigException):
    """Base class of every exception raised while validating an account of ``gui.adopt.accounts``."""


class SEAccountConfigInvalidCredentialKey(SEInvalidAccountConfigException):
    """Raised when ``credential-key`` is not the name of a keyring entry or variable."""


class SEAccountConfigInvalidKind(SEInvalidAccountConfigException):
    """Raised when ``kind`` is neither ``real`` nor ``test``."""


class SEAccountConfigInvalidName(SEInvalidAccountConfigException):
    """Raised when ``name`` is not an account name."""


class SEAccountConfigInvalidRole(SEInvalidAccountConfigException):
    """Raised when ``role`` is not a non-empty string."""
