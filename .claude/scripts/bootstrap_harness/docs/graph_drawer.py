from __future__ import annotations

# Standard library imports
import json
import os
import platform
import re
import signal
import subprocess
import tempfile
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.docs.models.drawn_graph import DrawnGraph
from bootstrap_harness.docs.models.exceptions import SEReadmeGraphifyFailed
from bootstrap_harness.docs.readme_checker import ReadmeChecker
from bootstrap_harness.docs.readme_sources import ReadmeSources


class GraphDrawer:
    """Draws the graphify graph of a folder's code into ``<folder>/.graphify/``, when a phase ends (TKT-29).

    Attributes:
        MATPLOTLIB (str): The pinned matplotlib that draws the SVG.
        SCIPY (str): The pinned SciPy: ``spring_layout`` needs it past 500 nodes.
        NETWORKX (str): The pinned NetworkX that draws the layout.
        NUMPY (str): The pinned NumPy that computes the layout.
        NUMPY_DISPATCH (str): The CPU features the pinned NumPy picks at run time on x86-64, all turned off.
        X86_64 (Tuple[str, ...]): The names ``platform.machine()`` gives an x86-64 machine.
        PINNED_MATHS (Dict[str, str]): The environment that holds the maths to one code on every x86-64 machine.
        GOD_NODE (re.Pattern[str]): A line of the most connected nodes in graphify's report.
        MATPLOTLIBRC (str): The matplotlib settings that make a graph drawn twice the same.
        TIMEOUT_S_MIN (int): The least time a graphify run is given, in seconds.
        UPDATE_TIMEOUT_PER_FILE_S (int): The time ``graphify update`` is given per source file, past the least.
        EXPORT_TIMEOUT_PER_NODE_PAIR_US (float): The time ``graphify export svg`` is given per pair of nodes, in
            microseconds.
        sources (ReadmeSources): The folders and the code files of the tree.
        most_connected (List[str]): The most connected nodes of the last graph drawn, such as ``Store (12 edges)``.
        logger (Logger): Logger instance.

    Notes:
        - **A graph drawn twice is the same**: the tools are pinned, the date of the SVG is removed and the SVG carries
          the digest of its sources, so that a graph tells when it has gone stale.
        - **Only the SVG is kept.** graphify also writes a Markdown report, ``GRAPH_REPORT.md``: no Markdown file but a
          README sits beside the code, so its most connected nodes are read for the README and the report is dropped.
          One an older drawing left is removed.
        - The code is copied to a temporary folder without its tests, drawn there and removed with it (TKT-27). Each
          file is copied as ``ReadmeSources.content`` gives it, the bytes its digest is made of, so that the graph
          is drawn from exactly what the stamp covers.
        - **A graph drawn on two machines is the same**: from 500 nodes, ``spring_layout`` minimises an energy with
          SciPy's L-BFGS-B, and turns the last bit of any rounding into another picture (``backend``, 6,367 nodes,
          drew otherwise on a GitHub runner, 2026-12-03). The machine changes that bit three ways, each pinned:
          NumPy picks its SIMD kernels from the CPU (every dispatched feature off, so it runs its ``X86_V2``
          baseline), OpenBLAS picks its kernel from the CPU (held to ``Nehalem``, which every x86-64-v2 CPU runs),
          and OpenBLAS splits a sum over as many threads as the machine has (held to one). Two machines then draw
          the same bytes.
        - On another architecture (an ARM laptop), the baseline is another code: its graphs may differ from CI's, and
          the drawer warns.
        - **No ticket draws a graph** (TKT-29, L-144): only ``readmes.py graph``, run when a phase ends
          (``MilestoneGraphs``) or by the person, uses the drawer.
        - **Each graphify run is stopped past a time that grows with its graph**, its whole process group killed, and
          the graph is then not drawn (``SEReadmeGraphifyFailed``). The layout of ``export svg`` takes a time that
          grows with the square of the nodes: ``src/hscaffold``'s 36,599 took 77 minutes on 2026-12-24, about 3.5 us
          a pair, so ``EXPORT_TIMEOUT_PER_NODE_PAIR_US`` gives some six times that, and no slow machine loses a
          graph. ``update`` reads the files once, so its time grows with their number.
        - ``draw_graph`` keeps nothing on the drawer, so that several graphs are drawn at once by one drawer.
    """

    MATPLOTLIB: ClassVar[str] = "matplotlib==3.10.7"
    SCIPY: ClassVar[str] = "scipy==1.18.1"
    NETWORKX: ClassVar[str] = "networkx==3.7"
    NUMPY: ClassVar[str] = "numpy==2.5.5"
    NUMPY_DISPATCH: ClassVar[str] = "X86_V3 X86_V4 AVX512_ICL AVX512_SPR"
    X86_64: ClassVar[Tuple[str, ...]] = ("x86_64", "AMD64")
    PINNED_MATHS: ClassVar[Dict[str, str]] = {
        "NPY_DISABLE_CPU_FEATURES": NUMPY_DISPATCH,
        "OPENBLAS_CORETYPE": "Nehalem",
        "OPENBLAS_NUM_THREADS": "1",
        "OMP_NUM_THREADS": "1",
    }
    GOD_NODE: ClassVar[re.Pattern[str]] = re.compile(r"^\d+\. `([^`]+)` - (\d+) edges?$", re.M)
    MATPLOTLIBRC: ClassVar[str] = "svg.hashsalt: simpleerp\nsvg.fonttype: none\n"
    TIMEOUT_S_MIN: ClassVar[int] = 900
    UPDATE_TIMEOUT_PER_FILE_S: ClassVar[int] = 2
    EXPORT_TIMEOUT_PER_NODE_PAIR_US: ClassVar[float] = 20.0

    def __init__(self, sources: Optional[ReadmeSources] = None, logger: Optional[Logger] = None) -> None:
        """Create the drawer.

        Args:
            sources (Optional[ReadmeSources]): The tree to draw from. Defaults to the repository that holds the harness.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.sources = sources if sources else ReadmeSources(logger=self.logger)
        self.most_connected: List[str] = []

    ############################
    # Internal Helpers Methods #
    ############################

    def _graphify(self, arguments: List[str], cwd: Path, env: Dict[str, str], timeout_s: int) -> None:
        """Run graphify with its pinned tools.

        Args:
            arguments (List[str]): The graphify command line arguments.
            cwd (Path): The folder graphify runs in.
            env (Dict[str, str]): The environment variables graphify runs with.
            timeout_s (int): The time graphify is given, in seconds.

        Raises:
            SEReadmeGraphifyFailed: When graphify exits with an error or runs past its time.

        Notes:
            graphify runs in a session of its own, so that a run past its time is killed with every process it
            started (``uvx`` runs graphify as its child), and none is left drawing (TKT-27).
        """
        command = [
            "uvx",
            "--quiet",
            "--from",
            ReadmeSources.GRAPHIFY,
            "--with",
            self.MATPLOTLIB,
            "--with",
            self.SCIPY,
            "--with",
            self.NETWORKX,
            "--with",
            self.NUMPY,
            "graphify",
        ]
        command += arguments
        process = subprocess.Popen(
            command,
            cwd=cwd,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            start_new_session=True,
        )
        try:
            stdout, stderr = process.communicate(timeout=timeout_s)
        except subprocess.TimeoutExpired as error:
            os.killpg(process.pid, signal.SIGKILL)
            process.communicate()
            self.logger.error("graphify %s ran past its %d s.", arguments[0], timeout_s)
            raise SEReadmeGraphifyFailed(
                f"graphify {' '.join(arguments)} ran past its limit of {timeout_s} s and was stopped."
            ) from error
        if process.returncode != 0:
            self.logger.error("graphify %s exited with %d.", " ".join(arguments), process.returncode)
            raise SEReadmeGraphifyFailed(f"graphify {' '.join(arguments)} failed:\n{stdout[-2000:]}\n{stderr[-2000:]}")

    def _nodes(self, out: Path) -> int:
        """Count the nodes of the graph graphify wrote.

        Args:
            out (Path): The folder graphify wrote its output to.

        Returns:
            int: The number of nodes of ``graph.json``.
        """
        nodes = len(json.loads((out / "graph.json").read_text(encoding="utf-8")).get("nodes", []))
        self.logger.debug("The graph has %d nodes.", nodes)
        return nodes

    def _write_svg(self, folder: str, files: List[str], out: Path, target: Path, nodes: int) -> None:
        """Write the graph of a folder, stamped with the digest of its sources and its node count.

        Args:
            folder (str): The folder whose graph is drawn.
            files (List[str]): The source files of the folder, without their tests.
            out (Path): The folder graphify wrote its output to.
            target (Path): The path of the SVG to write.
            nodes (int): The number of nodes of the graph.
        """
        svg = (out / "graph.svg").read_text(encoding="utf-8")
        svg = re.sub(r"\s*<dc:date>[^<]*</dc:date>", "", svg)
        stamp = f"<!-- graphify sources sha256:{self.sources.digest(folder, files)} nodes:{nodes} -->"
        svg = re.sub(r"^(<\?xml[^>]*\?>\n)", lambda match: f"{match.group(1)}{stamp}\n", svg, count=1)
        if not ReadmeChecker.STAMP.search(svg[: ReadmeChecker.STAMP_WINDOW]):
            svg = f"{stamp}\n{svg}"
        (target / "graph.svg").write_text(svg, encoding="utf-8")
        self.logger.debug("Wrote the graph of %s with %d nodes.", folder, nodes)

    def _god_nodes(self, out: Path) -> List[str]:
        """Read the most connected nodes of a graph in graphify's report.

        Args:
            out (Path): The folder graphify wrote its output to.

        Returns:
            List[str]: Each node with its number of edges, the most connected first, empty without a report.
        """
        report = out / "GRAPH_REPORT.md"
        text = report.read_text(encoding="utf-8") if report.is_file() else ""
        nodes = [f"{name} ({edges} edges)" for name, edges in self.GOD_NODE.findall(text)]
        self.logger.debug("Read %d most connected nodes.", len(nodes))
        return nodes

    ############################
    # Publicly Exposed Methods #
    ############################

    def update_timeout_s(self, files: int) -> int:
        """Return the time ``graphify update`` is given to read a folder.

        Args:
            files (int): The number of source files of the folder.

        Returns:
            int: ``TIMEOUT_S_MIN``, and ``UPDATE_TIMEOUT_PER_FILE_S`` more per file, in seconds.
        """
        return self.TIMEOUT_S_MIN + files * self.UPDATE_TIMEOUT_PER_FILE_S

    def export_timeout_s(self, nodes: int) -> int:
        """Return the time ``graphify export svg`` is given to lay a graph out.

        Args:
            nodes (int): The number of nodes of the graph.

        Returns:
            int: ``EXPORT_TIMEOUT_PER_NODE_PAIR_US`` per pair of nodes, ``TIMEOUT_S_MIN`` at least, in seconds.
        """
        return max(self.TIMEOUT_S_MIN, int(nodes * nodes * self.EXPORT_TIMEOUT_PER_NODE_PAIR_US / 1_000_000))

    def environment(self, config: Path, machine: Optional[str] = None) -> Dict[str, str]:
        """Return the environment graphify draws with: the same bytes on every x86-64 machine.

        Args:
            config (Path): The folder that holds the ``matplotlibrc`` of the drawing.
            machine (Optional[str]): The machine's architecture. Defaults to ``platform.machine()``.

        Returns:
            Dict[str, str]: The environment, with matplotlib's settings and the maths held to ``PINNED_MATHS``.
        """
        machine = machine if machine else platform.machine()
        env = {**os.environ, "MPLCONFIGDIR": str(config)}
        if machine in self.X86_64:
            env.update(self.PINNED_MATHS)
        else:
            self.logger.warning("Drawing on %s, not x86-64: the graph may differ from the one CI draws.", machine)
        return env

    def draw_graph(self, folder: str) -> DrawnGraph:
        """Draw the graph of a folder into ``<folder>/.graphify/``, keeping nothing on the drawer.

        Args:
            folder (str): The folder, relative to the root.

        Returns:
            DrawnGraph: The SVG, ``None`` when the folder holds no code, and the graph's most connected nodes.

        Raises:
            SEReadmeGraphifyFailed: When graphify exits with an error or runs past its time.
        """
        files = self.sources.sources(folder)
        if not files:
            self.logger.debug("No code to draw in %s.", folder)
            return DrawnGraph(None, [])
        root = self.sources.root
        graph = root / folder / ReadmeSources.GRAPH_FOLDER
        with tempfile.TemporaryDirectory(prefix="erp-readme-graph-") as temp:
            corpus = Path(temp) / (Path(folder).name or "repository")
            for name in files:
                target = corpus / name[len(folder) + 1 :]
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(self.sources.content(name))
            config = Path(temp) / "matplotlib"
            config.mkdir()
            (config / "matplotlibrc").write_text(self.MATPLOTLIBRC, encoding="utf-8")
            env = self.environment(config)
            self._graphify(["update", str(corpus), "--force"], Path(temp), env, self.update_timeout_s(len(files)))
            out = corpus / "graphify-out"
            nodes = self._nodes(out)
            export = ["export", "svg", "--graph", str(out / "graph.json")]
            self._graphify(export, Path(temp), env, self.export_timeout_s(nodes))
            graph.mkdir(parents=True, exist_ok=True)
            self._write_svg(folder, files, out, graph, nodes)
            (graph / "GRAPH_REPORT.md").unlink(missing_ok=True)
            most_connected = self._god_nodes(out)
        self.logger.info("Drew the graph of %s.", folder)
        return DrawnGraph(root / folder / ReadmeSources.GRAPH_SVG, most_connected)

    def draw(self, folder: str) -> Optional[Path]:
        """Draw the graph of a folder into ``<folder>/.graphify/``, and keep its most connected nodes.

        Args:
            folder (str): The folder, relative to the root.

        Returns:
            Optional[Path]: The SVG, ``None`` when the folder holds no code.

        Raises:
            SEReadmeGraphifyFailed: When graphify exits with an error or runs past its time.
        """
        drawn = self.draw_graph(folder)
        self.most_connected = drawn.most_connected
        self.logger.debug("Kept %d most connected nodes of %s.", len(drawn.most_connected), folder)
        return drawn.svg
