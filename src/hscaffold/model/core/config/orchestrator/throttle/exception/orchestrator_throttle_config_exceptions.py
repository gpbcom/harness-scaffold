from __future__ import annotations

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException


class SEInvalidOrchestratorThrottleConfigException(SEInvalidHarnessConfigException):
    """Base class of every exception raised while validating ``orchestrator.throttle``."""


class SEOrchestratorThrottleConfigInvalidMaxHold(SEInvalidOrchestratorThrottleConfigException):
    """Raised when ``orchestrator.throttle.max-hold-s`` is not an integer of at least 1."""


class SEOrchestratorThrottleConfigInvalidMaxRunning(SEInvalidOrchestratorThrottleConfigException):
    """Raised when ``orchestrator.throttle.max-running`` is not an integer of at least 0."""


class SEOrchestratorThrottleConfigInvalidMaxStartsPerMinute(SEInvalidOrchestratorThrottleConfigException):
    """Raised when ``orchestrator.throttle.max-starts-per-minute`` is not an integer of at least 0."""


class SEOrchestratorThrottleConfigInvalidStartWindow(SEInvalidOrchestratorThrottleConfigException):
    """Raised when ``orchestrator.throttle.start-window-s`` is not an integer of at least 1."""


class SEOrchestratorThrottleConfigInvalidWaitLimit(SEInvalidOrchestratorThrottleConfigException):
    """Raised when ``orchestrator.throttle.wait-limit-s`` is not an integer of at least 1."""
