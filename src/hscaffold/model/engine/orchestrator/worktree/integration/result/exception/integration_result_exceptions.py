from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidIntegrationResultException(SEInvalidModelException):
    """Exception raised when an invalid IntegrationResult is provided."""


class SEIntegrationResultConflictWithoutTask(SEInvalidIntegrationResultException):
    """Exception raised when a conflict is described without a ``conflict_task``."""


class SEIntegrationResultInvalidAppended(SEInvalidIntegrationResultException):
    """Exception raised when an invalid ``appended`` is provided."""


class SEIntegrationResultInvalidConflictOwners(SEInvalidIntegrationResultException):
    """Exception raised when an invalid ``conflict_owners`` is provided."""


class SEIntegrationResultInvalidConflictTask(SEInvalidIntegrationResultException):
    """Exception raised when an invalid ``conflict_task`` is provided."""


class SEIntegrationResultInvalidForwarded(SEInvalidIntegrationResultException):
    """Exception raised when an invalid ``forwarded`` is provided."""


class SEIntegrationResultInvalidIntegrated(SEInvalidIntegrationResultException):
    """Exception raised when an invalid ``integrated`` is provided."""


class SEIntegrationResultInvalidPending(SEInvalidIntegrationResultException):
    """Exception raised when an invalid ``pending`` is provided."""


class SEIntegrationResultInvalidRefused(SEInvalidIntegrationResultException):
    """Exception raised when an invalid ``refused`` is provided."""
