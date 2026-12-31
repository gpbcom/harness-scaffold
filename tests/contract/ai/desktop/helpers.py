from __future__ import annotations

# Standard library imports
from typing import List

# First-party imports
from hscaffold.extension.adapter.ai.tool import AiToolAdapter


def desktop_failures(adapter: AiToolAdapter) -> List[str]:
    """Name each desktop capability that the adapter neither has nor reports, or declares wrongly."""
    five = ("plugin-bundle", "mcp-client", "notify", "scheduled-run", "conversation")
    gaps = [*adapter.capability_gaps(), *adapter.desktop_gaps()]
    return list(dict.fromkeys(f"{adapter.ID}: {gap.value}" for gap in gaps if gap.value in five))
