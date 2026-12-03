from __future__ import annotations

# First-party imports
from bootstrap_harness.reports.gantt.models.exceptions.se_roadmap_error import SERoadmapError


class SERoadmapCalibrationError(SERoadmapError):
    """Raised when no merged ticket of a phase has its agent time measured."""
