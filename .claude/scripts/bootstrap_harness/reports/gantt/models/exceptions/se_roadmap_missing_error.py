from __future__ import annotations

# First-party imports
from bootstrap_harness.reports.gantt.models.exceptions.se_roadmap_error import SERoadmapError


class SERoadmapMissingError(SERoadmapError):
    """Raised when the roadmap has no phase page or no ticket graph yet."""
