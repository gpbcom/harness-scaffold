from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict


class StandInVerdict(BaseModel):
    """The typed answer the limit and factory tests ask the stand-in agent for."""

    model_config = ConfigDict(extra="forbid")

    verdict: str
