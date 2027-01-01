from __future__ import annotations

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException


class SEInvalidOrchestratorConfigException(SEInvalidHarnessConfigException):
    """Base class of every exception raised while validating the orchestrator section of harness.yaml."""


class SEOrchestratorConfigInvalidCiRoles(SEInvalidOrchestratorConfigException):
    """Raised when the ``orchestrator.ci-roles`` of harness.yaml is invalid."""


class SEOrchestratorConfigInvalidCredit(SEInvalidOrchestratorConfigException):
    """Exception raised when an invalid ``credit`` is provided."""


class SEOrchestratorConfigInvalidHandBackWait(SEInvalidOrchestratorConfigException):
    """Raised when the ``orchestrator.hand-back-wait-s`` of harness.yaml is invalid."""


class SEOrchestratorConfigInvalidMaxAgents(SEInvalidOrchestratorConfigException):
    """Raised when the ``orchestrator.max-agents`` of harness.yaml is invalid."""


class SEOrchestratorConfigInvalidMaxCpuPercent(SEInvalidOrchestratorConfigException):
    """Raised when the ``orchestrator.max-cpu-percent`` of harness.yaml is invalid."""


class SEOrchestratorConfigInvalidMaxMemoryPercent(SEInvalidOrchestratorConfigException):
    """Raised when the ``orchestrator.max-memory-percent`` of harness.yaml is invalid."""


class SEOrchestratorConfigInvalidReportInterval(SEInvalidOrchestratorConfigException):
    """Raised when the ``orchestrator.report-interval-s`` of harness.yaml is invalid."""


class SEOrchestratorConfigInvalidRouting(SEInvalidOrchestratorConfigException):
    """Raised when the ``orchestrator.routing`` of harness.yaml is invalid."""


class SEOrchestratorConfigInvalidSandbox(SEInvalidOrchestratorConfigException):
    """Raised when the ``orchestrator.sandbox`` of harness.yaml is invalid."""


class SEOrchestratorConfigInvalidStallAfter(SEInvalidOrchestratorConfigException):
    """Raised when the ``orchestrator.stall-after-s`` of harness.yaml is invalid."""


class SEOrchestratorConfigInvalidThrottle(SEInvalidOrchestratorConfigException):
    """Raised when the ``orchestrator.throttle`` of harness.yaml is no mapping."""


class SEOrchestratorConfigInvalidWorkflow(SEInvalidOrchestratorConfigException):
    """Raised when the ``orchestrator.workflow`` of harness.yaml is invalid."""
