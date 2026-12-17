from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Mapping

# First-party imports
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.adapter.lookup.toolset.toolset import Toolset


class FixedToolset(Toolset):
    """A real toolset that hands out the adapters it was given and one templates folder."""

    def __init__(self, adapters: Mapping[str, AiToolAdapter], templates: Path) -> None:
        super().__init__()
        self.given = dict(adapters)
        self.templates = templates

    ############################
    # Internal Helpers Methods #
    ############################

    def _load(self, tool_id: str) -> AiToolAdapter:
        return self.given[tool_id]

    ############################
    # Publicly Exposed Methods #
    ############################

    def templates_folder(self, adapter: AiToolAdapter) -> Path:
        return self.templates
