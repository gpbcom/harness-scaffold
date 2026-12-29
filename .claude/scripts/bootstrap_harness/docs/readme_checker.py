from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from bootstrap_harness.docs.readme_shape import ReadmeShape
from bootstrap_harness.docs.readme_sources import ReadmeSources


class ReadmeChecker:
    """Checks the README of each folder: its shape, its Mermaid diagram and the image of its graph (TKT-29).

    Attributes:
        STAMP (re.Pattern[str]): The comment a graph carries: the digest of its sources and its node count.
        STAMP_WINDOW (int): The characters at the start of a graph where the stamp is looked for.
        ROOT_FOLDERS (Tuple[str, ...]): The names ``--folder`` gives the root, whose README has the root shape.
        sources (ReadmeSources): The folders and the code files of the tree.
        shape (ReadmeShape): The shape of a README.
        logger (Logger): Logger instance.

    Notes:
        - **The checker never runs graphify**: a graph is stale when the digest of its folder's sources differs from
          the one it carries.
        - **``check`` never asks for a fresh graph** (TKT-29, L-144): the graphs are drawn only when a phase ends
          (``MilestoneGraphs``), so a ticket's change leaves them stale until then. It checks the shape only: a folder
          whose graph is drawn shows it, and one whose graph is not drawn yet, or empty, says why.
        - ``graph_problems`` tells which graphs ``MilestoneGraphs`` draws again.
    """

    STAMP: ClassVar[re.Pattern[str]] = re.compile(r"<!-- graphify sources sha256:([0-9a-f]{64}) nodes:(\d+) -->")
    STAMP_WINDOW: ClassVar[int] = 4000
    ROOT_FOLDERS: ClassVar[Tuple[str, ...]] = ("", ".")

    def __init__(
        self,
        sources: Optional[ReadmeSources] = None,
        shape: Optional[ReadmeShape] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the checker.

        Args:
            sources (Optional[ReadmeSources]): The tree to check. Defaults to the repository that holds the harness.
            shape (Optional[ReadmeShape]): The shape of a README. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.sources = sources if sources else ReadmeSources(logger=self.logger)
        self.shape = shape if shape else ReadmeShape(self.logger)

    ############################
    # Internal Helpers Methods #
    ############################

    def _head(self, svg: Path) -> str:
        """Return the start of a graph, where its stamp is.

        Args:
            svg (Path): The path of the graph.

        Returns:
            str: The first characters of the graph.
        """
        return svg.read_text(encoding="utf-8", errors="replace")[: self.STAMP_WINDOW]

    ############################
    # Publicly Exposed Methods #
    ############################

    def drawn_nodes(self, folder: str) -> int:
        """Return the number of nodes the graph of a folder holds.

        Args:
            folder (str): The folder, relative to the root.

        Returns:
            int: The count of its stamp, 0 when it has none or no graph.
        """
        svg = self.sources.root / folder / ReadmeSources.GRAPH_SVG
        stamp = self.STAMP.search(self._head(svg)) if svg.is_file() else None
        nodes = int(stamp.group(2)) if stamp else 0
        self.logger.debug("The graph of %s draws %d nodes.", folder, nodes)
        return nodes

    def graph_problems(self, folder: str, files: List[str]) -> List[str]:
        """Return why the graph of a folder is missing or stale, if it is.

        Args:
            folder (str): The folder, relative to the root.
            files (List[str]): Its code files.

        Returns:
            List[str]: One line, with the command that draws it again, or none when it is fresh or the folder has no
                code.

        Notes:
            Only ``MilestoneGraphs`` asks, when a phase ends: no check of a ticket wants a fresh graph (L-144).
        """
        if not files:
            self.logger.debug("%s has no code, so no graph to check.", folder)
            return []
        svg = self.sources.root / folder / ReadmeSources.GRAPH_SVG
        command = f"python3 .claude/scripts/docs/readmes.py graph --folder {folder}"
        if not svg.is_file():
            self.logger.warning("The graph of %s is missing.", folder)
            return [f"{folder}/{ReadmeSources.GRAPH_SVG}: missing, run: {command}"]
        stamp = self.STAMP.search(self._head(svg))
        if not stamp or stamp.group(1) != self.sources.digest(folder, files):
            self.logger.warning("The graph of %s is stale.", folder)
            return [f"{folder}/{ReadmeSources.GRAPH_SVG}: stale, run: {command}"]
        self.logger.debug("The graph of %s is fresh.", folder)
        return []

    def check(self, folders: List[str]) -> List[str]:
        """Return every problem of the READMEs of some folders.

        Args:
            folders (List[str]): The folders, relative to the root.

        Returns:
            List[str]: One line per problem, none when every README is in shape.

        Notes:
            - **The root ``README.md`` is never judged by the folder shape**: it has the root shape (Architecture,
              Project structure, no Business logic), which ``tests/layout/documentation/readme/`` checks, so
              ``--folder .`` checks nothing (L-199).
        """
        problems: List[str] = []
        for folder in folders:
            if folder in self.ROOT_FOLDERS:
                self.logger.info("The root README has its own shape, checked by its layout test, not by this check.")
                continue
            readme = self.sources.root / folder / "README.md"
            if not readme.is_file():
                self.logger.warning("%s has no README.", folder)
                problems.append(f"{folder}/README.md: missing")
                continue
            problems += self.shape.problems(folder, readme.read_text(encoding="utf-8"), self.drawn_nodes(folder) > 0)
        self.logger.info("Checked the READMEs of %d folders and found %d problems.", len(folders), len(problems))
        return problems
