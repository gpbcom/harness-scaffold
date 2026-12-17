from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Mapping, Optional

# First-party imports
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.registry.registry import Registry


class FixedLookup(AdapterLookup):
    """A real lookup that hands out the AI tools it was given and one templates folder."""

    def __init__(
        self, adapters: Mapping[str, AiToolAdapter], templates: Path, registry: Optional[Registry] = None
    ) -> None:
        super().__init__(registry)
        self.given = dict(adapters)
        self.templates = templates

    ############################
    # Internal Helpers Methods #
    ############################

    def _ai_tool(self, tool_id: str) -> AiToolAdapter:
        return self.given[tool_id]

    ############################
    # Publicly Exposed Methods #
    ############################

    def templates_folder(self, adapter: AiToolAdapter) -> Path:
        return self.templates
