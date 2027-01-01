from __future__ import annotations

# First-party imports
from hscaffold.engine.orchestrator.run.graph.exception import SEGraphError


class SEPlanImporterError(SEGraphError):
    """Base class for every error raised while checking the importers of a plan."""


class SEPlanImporterUnownedError(SEPlanImporterError):
    """Raised when a file inside the ticket's areas imports a changed name and no task owns it."""
