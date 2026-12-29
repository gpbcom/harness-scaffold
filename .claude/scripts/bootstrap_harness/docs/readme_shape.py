from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.docs.readme_sources import ReadmeSources


class ReadmeShape:
    """The shape every README of a folder has, the shape of the root ``README.md`` (TKT-29).

    Attributes:
        SECTIONS (Tuple[str, ...]): The level-2 sections, in order, without their emoji.
        NO_GRAPH (str): What a README says, instead of the image, when its graph is empty or not drawn yet.
        logger (Logger): Logger instance.

    Notes:
        - ``How it works`` holds a Mermaid diagram, ``Code graph`` shows ``.graphify/graph.svg`` once it is drawn and
          ``Structure`` holds a fenced tree.
        - A folder whose graph is empty, or not drawn yet since the graphs are drawn only when a phase ends (TKT-29),
          says why on a line that starts with ``NO_GRAPH``.
        - **A README that says ``NO_GRAPH`` passes even when a graph is drawn**: no ticket touches the Code graph
          paragraph, so a graph drawn when an earlier phase ended, beside a README that a ticket rewrote, stays
          unshown until ``readmes.py graph --all`` writes that paragraph again when the phase ends (L-198).
    """

    SECTIONS: ClassVar[Tuple[str, ...]] = (
        "Table of contents",
        "Overview",
        "Business logic",
        "How it works",
        "Code graph",
        "Structure",
    )
    NO_GRAPH: ClassVar[str] = "> No code graph:"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the checker.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def sections(self, text: str) -> List[Tuple[str, str]]:
        """Return the level-2 sections of a README.

        Args:
            text (str): The README.

        Returns:
            List[Tuple[str, str]]: Each title without its emoji, with its body. A ``##`` line in a fenced block is no
                title.
        """
        found: List[Tuple[str, str]] = []
        fenced = False
        title: Optional[str] = None
        body: List[str] = []
        for line in text.splitlines():
            if line.startswith("```"):
                fenced = not fenced
            if not fenced and line.startswith("## "):
                if title is not None:
                    found.append((title, "\n".join(body)))
                title = re.sub(r"^[^A-Za-z]+", "", line[3:]).strip()
                body = []
            elif title is not None:
                body.append(line)
        if title is not None:
            found.append((title, "\n".join(body)))
        self.logger.debug("Found %d sections in a README.", len(found))
        return found

    def problems(self, folder: str, text: str, has_graph: bool) -> List[str]:
        """Return what the README of a folder lacks of the shape.

        Args:
            folder (str): The folder, relative to the root.
            text (str): Its README.
            has_graph (bool): Whether its graph is drawn, with at least one node.

        Returns:
            List[str]: One line per missing section, wrong order, missing diagram, graph image or tree.
        """
        problems: List[str] = []
        found = self.sections(text)
        titles = [title for title, _ in found]
        missing = [section for section in self.SECTIONS if section not in titles]
        for section in missing:
            problems.append(f"{folder}/README.md: no section '{section}'")
        present = [title for title in titles if title in self.SECTIONS]
        if not missing and present != [section for section in self.SECTIONS if section in present]:
            problems.append(f"{folder}/README.md: the sections are not in the order {', '.join(self.SECTIONS)}")
        bodies: Dict[str, str] = dict(found)
        if "```mermaid" not in bodies.get("How it works", ""):
            problems.append(f"{folder}/README.md: no Mermaid diagram in 'How it works'")
        graph = bodies.get("Code graph", "")
        if has_graph and f"]({ReadmeSources.GRAPH_SVG})" not in graph and self.NO_GRAPH not in graph:
            problems.append(f"{folder}/README.md: 'Code graph' does not show {ReadmeSources.GRAPH_SVG}")
        if not has_graph and self.NO_GRAPH not in graph:
            problems.append(
                f"{folder}/README.md: its graph is empty or not drawn yet, and 'Code graph' does not say why "
                f"('{self.NO_GRAPH} ...')"
            )
        if not re.search(r"^```(text)?\s*$", bodies.get("Structure", ""), re.M):
            problems.append(f"{folder}/README.md: 'Structure' has no fenced tree")
        self.logger.debug("The README of %s has %d problems of shape.", folder, len(problems))
        return problems
