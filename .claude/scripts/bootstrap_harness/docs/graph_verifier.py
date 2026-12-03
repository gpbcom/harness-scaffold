from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.docs.graph_drawer import GraphDrawer
from bootstrap_harness.docs.models.exceptions import SEReadmeGraphifyFailed
from bootstrap_harness.docs.readme_sources import ReadmeSources


class GraphVerifier:
    """Redraws the committed graphify graphs and compares them byte for byte with what graphify draws (TKT-29).

    Attributes:
        GRAPH_FILES (Tuple[str, ...]): The files of a folder's graph, relative to the folder.
        REDRAW (str): The command that draws a folder's graph, with ``{folder}`` for the folder.
        sources (ReadmeSources): The folders and the code files of the tree.
        drawer (GraphDrawer): Draws a folder's graph with the pinned graphify.
        keep (Optional[Path]): The folder that receives each drawn graph file that differs, or ``None``.
        logger (Logger): Logger instance.

    Notes:
        - **The digest stamp only says the graph was drawn from the code as it is**; it cannot tell a graph edited by
          hand, or drawn by another graphify, from the real one. Redrawing it with the pinned graphify and its pinned
          plotting libraries, and comparing the bytes, can: the drawing is deterministic (the same bytes on every run
          and every machine tried, 2026-12-03), so any difference is a graph that is not the one its code draws.
        - CI runs it on the folders a change reaches (``ci.yml``, job ``graphs``), outside the harness's verifier,
          so a back-end pull request with a stale or edited graph fails CI instead of a review round.
        - **It leaves the tree as it found it**: each graph file is written back as it was after the comparison, so
          running it twice changes nothing (TKT-23).
        - A folder without code has no graph to verify. A folder whose graph files are missing is reported, as the
          README check would.
        - With ``keep``, each drawn file that differs is also written there, under its path from the root, so that
          CI can upload what it drew and a person can compare it with the committed one.
    """

    GRAPH_FILES: ClassVar[Tuple[str, ...]] = (ReadmeSources.GRAPH_SVG, f"{ReadmeSources.GRAPH_FOLDER}/GRAPH_REPORT.md")
    REDRAW: ClassVar[str] = "python3 .claude/scripts/docs/readmes.py graph --folder {folder}"

    def __init__(
        self,
        sources: Optional[ReadmeSources] = None,
        drawer: Optional[GraphDrawer] = None,
        keep: Optional[Path] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the verifier.

        Args:
            sources (Optional[ReadmeSources]): The tree to verify. Defaults to the repository that holds the harness.
            drawer (Optional[GraphDrawer]): Draws the graphs. Defaults to one on the same tree.
            keep (Optional[Path]): The folder that receives each drawn graph file that differs. Defaults to none.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.sources = sources if sources else ReadmeSources(logger=self.logger)
        self.drawer = drawer if drawer else GraphDrawer(self.sources, self.logger)
        self.keep = keep

    ############################
    # Internal Helpers Methods #
    ############################

    def _committed(self, folder: str) -> Dict[str, Optional[bytes]]:
        """Read the graph files of a folder as they are now.

        Args:
            folder (str): The folder, relative to the root.

        Returns:
            Dict[str, Optional[bytes]]: Each graph file, relative to the root, with its bytes, or ``None`` when absent.
        """
        self.logger.debug("Reading the graph files of %s.", folder)
        found: Dict[str, Optional[bytes]] = {}
        for name in self.GRAPH_FILES:
            path = self.sources.root / folder / name
            found[f"{folder}/{name}"] = path.read_bytes() if path.is_file() else None
        return found

    def _restore(self, files: Dict[str, Optional[bytes]]) -> None:
        """Write the graph files back as they were, and remove those that were absent.

        Args:
            files (Dict[str, Optional[bytes]]): Each graph file, relative to the root, with its former bytes.
        """
        for name, content in files.items():
            path = self.sources.root / name
            if content is None:
                path.unlink(missing_ok=True)
            else:
                path.write_bytes(content)

    def _keep(self, name: str, drawn: Optional[bytes]) -> None:
        """Write a drawn graph file into the ``keep`` folder, when there is one.

        Args:
            name (str): The graph file, relative to the root.
            drawn (Optional[bytes]): Its drawn bytes, or ``None`` when graphify drew none.
        """
        if self.keep is None or drawn is None:
            return
        path = self.keep / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(drawn)
        self.logger.info("Kept the drawn %s in %s.", name, self.keep)

    def _verify_folder(self, folder: str, names: List[str]) -> List[str]:
        """Redraw one folder's graph and compare it with the committed one.

        Args:
            folder (str): The folder, relative to the root.
            names (List[str]): The files of the tree.

        Returns:
            List[str]: One line per graph file that differs, none when the graph is the one its code draws.

        Raises:
            SEReadmeGraphifyFailed: When graphify exits with an error.
        """
        if not self.sources.sources(folder, names):
            self.logger.debug("%s holds no code: no graph to verify.", folder)
            return []
        before = self._committed(folder)
        try:
            self.drawer.draw(folder)
            after = self._committed(folder)
        finally:
            self._restore(before)
        redraw = self.REDRAW.format(folder=folder)
        problems: List[str] = []
        for name, content in before.items():
            if content is None:
                problems.append(f"{name}: missing. Run {redraw} and commit it.")
            elif content != after[name]:
                problems.append(f"{name}: not the graph graphify draws from the code. Run {redraw} and commit it.")
                self._keep(name, after[name])
        if problems:
            self.logger.warning("The graph of %s differs from the one its code draws.", folder)
        else:
            self.logger.info("The graph of %s is the one its code draws.", folder)
        return problems

    ############################
    # Publicly Exposed Methods #
    ############################

    def folders_reached(self, changed: List[str]) -> List[str]:
        """Return the README folders whose graph a change may reach: every one above a changed path.

        Args:
            changed (List[str]): The changed paths, relative to the root.

        Returns:
            List[str]: The folders, in the order ``readme_folders`` gives them.

        Notes:
            A file of a graph (``<folder>/.graphify/...``) reaches its own folder only: no graph is drawn from
            another one, so the container folders above it are left out.
        """
        paths = [name.strip() for name in changed if name.strip()]
        graph = f"/{ReadmeSources.GRAPH_FOLDER}/"
        folders = [
            folder
            for folder in self.sources.readme_folders()
            if any(
                path.startswith(f"{folder}/") and (graph not in path or path.startswith(f"{folder}{graph}"))
                for path in paths
            )
        ]
        self.logger.debug("%d changed paths reach %d README folders.", len(paths), len(folders))
        return folders

    def verify(self, folders: List[str]) -> List[str]:
        """Redraw the graph of each folder and compare it with the committed one.

        Args:
            folders (List[str]): The folders, relative to the root.

        Returns:
            List[str]: One line per graph file that differs or is missing, or whose drawing failed.
        """
        names = self.sources.tracked()
        problems: List[str] = []
        for folder in folders:
            try:
                problems += self._verify_folder(folder, names)
            except SEReadmeGraphifyFailed as error:
                self.logger.warning("graphify failed on %s: its graph is reported unverified.", folder)
                problems.append(f"{folder}: graphify failed, so its graph cannot be verified.\n{error}")
        self.logger.info("Verified %d graphs: %d problems.", len(folders), len(problems))
        return problems
