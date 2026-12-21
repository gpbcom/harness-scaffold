from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidRunnerSettingsException(SEInvalidModelException):
    """Exception raised when an invalid RunnerSettings is provided."""


class SERunnerSettingsInvalidCodeExtensions(SEInvalidRunnerSettingsException):
    """Exception raised when an invalid ``code-extensions`` is provided."""


class SERunnerSettingsInvalidCredentialVariables(SEInvalidRunnerSettingsException):
    """Exception raised when an invalid ``credential-variables`` is provided."""


class SERunnerSettingsInvalidDenyRules(SEInvalidRunnerSettingsException):
    """Exception raised when an invalid ``deny-rules`` is provided."""


class SERunnerSettingsInvalidImage(SEInvalidRunnerSettingsException):
    """Exception raised when an invalid ``image`` is provided."""


class SERunnerSettingsInvalidNetwork(SEInvalidRunnerSettingsException):
    """Exception raised when an invalid ``network`` is provided."""


class SERunnerSettingsInvalidProbeTimeout(SEInvalidRunnerSettingsException):
    """Exception raised when an invalid ``probe-timeout-s`` is provided."""


class SERunnerSettingsInvalidRefusedHost(SEInvalidRunnerSettingsException):
    """Exception raised when an invalid ``refused-host`` is provided."""


class SERunnerSettingsInvalidRuntimes(SEInvalidRunnerSettingsException):
    """Exception raised when an invalid ``runtimes`` is provided."""


class SERunnerSettingsInvalidUser(SEInvalidRunnerSettingsException):
    """Exception raised when an invalid ``user`` is provided."""
