from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.docs.graph_verifier import GraphVerifier
from bootstrap_harness.layout.derived_files import DerivedFiles
from bootstrap_harness.tickets.tree.models.scope_verdict import ScopeVerdict


class ReadmeGraphs:
    """The graph files that go with each README given to a task: both are given, or neither (TKT-29, L-92).

    Attributes:
        README (str): What ends the path of a folder's README.
        GRAPH_FILES (Tuple[str, ...]): The files of a README folder's graph, relative to the folder.
        derived (DerivedFiles): Finds the README folders and the container folders.
        logger (Logger): Logger instance.

    Notes:
        - ``check_plan.py`` refuses a plan whose task owns a project's README and not its graph. ``adopt`` gave a
          blocked task the README alone, so the push run of T2.13, then the one of T5.16, stopped at its gate for a
          plan change, after the waves, the checks and the person's review.
        - A container folder's graph is derived and belongs to no ticket (TKT-16): its README is given alone.
    """

    README: ClassVar[str] = "/README.md"
    GRAPH_FILES: ClassVar[Tuple[str, ...]] = GraphVerifier.GRAPH_FILES

    def __init__(self, derived: Optional[DerivedFiles] = None, logger: Optional[Logger] = None) -> None:
        """Create the pairs of a README and its graph.

        Args:
            derived (Optional[DerivedFiles]): Finds the README and container folders. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.derived = derived if derived else DerivedFiles()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def graphs_of(self, top: Path, names: List[str]) -> Dict[str, List[str]]:
        """Return the graph files of each README among some files.

        Args:
            top (Path): The ticket's home.
            names (List[str]): The files a task needs.

        Returns:
            Dict[str, List[str]]: Each README of a folder that has a graph of its own, with its graph's files.
        """
        containers = self.derived.container_folders(top)
        found: Dict[str, List[str]] = {}
        for name in names:
            folder = name.removesuffix(self.README)
            if folder == name or folder in containers or folder not in self.derived.graph_folders([name], top):
                continue
            found[name] = [f"{folder}/{file}" for file in self.GRAPH_FILES]
        self.logger.debug("%d of %d files are READMEs with a graph of their own.", len(found), len(names))
        return found

    def together(self, verdict: ScopeVerdict, graphs: Dict[str, List[str]], asked: List[str]) -> ScopeVerdict:
        """Return the judgement of an adoption where a README and its graph are given together, or not at all.

        Args:
            verdict (ScopeVerdict): The judgement of each file on its own.
            graphs (Dict[str, List[str]]): Each README with its graph's files.
            asked (List[str]): The files the task asked for: a graph file it did not ask for is never refused alone.

        Returns:
            ScopeVerdict: The judgement, with a README refused when one of its graph's files is, for the same owner.
        """
        added, refused, reasons = dict(verdict.added), dict(verdict.refused), dict(verdict.reasons)
        for readme, files in graphs.items():
            held = next((name for name in files if name in verdict.refused), "")
            if held and readme in added:
                self.logger.info("%s is not given: its graph's file %s is refused.", readme, held)
                del added[readme]
                refused[readme] = verdict.refused[held]
                reasons[readme] = f"its graph goes with it, and {held} is {verdict.reasons[held]} (TKT-29)"
            for name in files:
                if readme in refused:
                    added.pop(name, None)
                if name not in asked:
                    refused.pop(name, None)
                    reasons.pop(name, None)
        return ScopeVerdict(added=added, refused=refused, sent=dict(verdict.sent), reasons=reasons)
