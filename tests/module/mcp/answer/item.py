from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict


class SampleItem(BaseModel):
    """One listed item, whose title and assignee come from outside the engine."""

    model_config = ConfigDict(extra="forbid")

    identifier: str
    title: Optional[str] = None
    assignee: Optional[str] = None
