from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field

# First-party imports
from tests.module.mcp.answer.item import SampleItem


class ItemListing(BaseModel):
    """A real output model of a tool, a list of items with one field dumped under an alias."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    name: str
    items: List[SampleItem]
    total_count: int = Field(default=0, alias="total-count")
