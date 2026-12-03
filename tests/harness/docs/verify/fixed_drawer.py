from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional

from bootstrap_harness.docs.graph_drawer import GraphDrawer
from bootstrap_harness.docs.models.exceptions import SEReadmeGraphifyFailed
from bootstrap_harness.docs.readme_sources import ReadmeSources


class FixedDrawer(GraphDrawer):
    """A drawer that writes given graph files instead of running graphify, and records the folders it drew."""

    def __init__(self, sources: ReadmeSources, drawn: Dict[str, str], fails: bool = False) -> None:
        super().__init__(sources)
        self.drawn = drawn
        self.fails = fails
        self.folders: List[str] = []

    def draw(self, folder: str) -> Optional[Path]:
        self.folders.append(folder)
        if self.fails:
            raise SEReadmeGraphifyFailed("graphify update failed:\nno network")
        for name, text in self.drawn.items():
            path = self.sources.root / folder / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        return self.sources.root / folder / ReadmeSources.GRAPH_SVG
