from __future__ import annotations

# First-party imports
from hscaffold.core.exception import SEInvalidModelException


class SEInvalidHarnessConfigException(SEInvalidModelException):
    """Base class of every exception raised while validating harness.yaml."""


class SEHarnessConfigCredential(SEInvalidHarnessConfigException):
    """Raised when harness.yaml holds a credential instead of a keyring entry name."""


class SEHarnessConfigInvalidAiTools(SEInvalidHarnessConfigException):
    """Raised when the ``ai-tools`` of harness.yaml is invalid."""


class SEHarnessConfigInvalidExtends(SEInvalidHarnessConfigException):
    """Raised when the ``extends`` of harness.yaml is invalid."""


class SEHarnessConfigInvalidLanguages(SEInvalidHarnessConfigException):
    """Raised when the ``languages`` of harness.yaml is invalid."""


class SEHarnessConfigInvalidSection(SEInvalidHarnessConfigException):
    """Raised when a section of harness.yaml is not a mapping."""


class SEHarnessConfigInvalidTelemetry(SEInvalidHarnessConfigException):
    """Raised when the ``telemetry`` of harness.yaml is not true or false."""


class SEHarnessConfigMissingKey(SEInvalidHarnessConfigException):
    """Raised when a required key of harness.yaml is absent."""


class SEHarnessConfigUnknownKey(SEInvalidHarnessConfigException):
    """Raised when harness.yaml holds a key the schema does not know."""
