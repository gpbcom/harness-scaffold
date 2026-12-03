from __future__ import annotations

# First-party imports
from bootstrap_harness.reports.gantt.models.exceptions.se_roadmap_error import SERoadmapError


class SERoadmapMismatchError(SERoadmapError):
    """Raised when the phase pages and the ticket graph do not describe the same roadmap."""
