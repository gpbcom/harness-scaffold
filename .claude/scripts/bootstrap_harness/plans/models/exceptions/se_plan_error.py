from __future__ import annotations


class SEPlanError(Exception):
    """Raised when a ``PLAN.md`` cannot be rendered without changing its data."""
