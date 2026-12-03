from __future__ import annotations

# First-party imports
from bootstrap_harness.reports.gantt.models.exceptions.se_roadmap_error import SERoadmapError


class SERoadmapPhaseError(SERoadmapError):
    """Raised when a phase is not written as ``P0``, ``P1`` and so on."""
