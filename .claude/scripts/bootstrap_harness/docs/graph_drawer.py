from __future__ import annotations

# Standard library imports
import json
import os
import platform
import re
import subprocess
import tempfile
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.docs.models.exceptions import SEReadmeGraphifyFailed
from bootstrap_harness.docs.readme_checker import ReadmeChecker
from bootstrap_harness.docs.readme_sources import ReadmeSources


class GraphDrawer:
    """Draws the graphify graph of a folder's code into ``<folder>/.graphify/`` (TKT-29).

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
        sources (ReadmeSources): The folders and the code files of the tree.
        drawn (Optional[Dict[str, Tuple[bytes, List[str]]]]): The graphs already drawn in this process, by folder and
            digest of their sources, each SVG with its most connected nodes; ``None`` when nothing is kept.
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
          and OpenBLAS splits a sum over as many threads as the machine has (held to one). A laptop and CI then draw
          the same bytes (``readmes.py verify``).
        - On another architecture (an ARM laptop), the baseline is another code: its graphs may differ from CI's, and
          the drawer warns.
        - **A graph already drawn from the same sources is written again, never drawn twice** (``drawn``, L-142): the
          SVG is a function of the folder and the digest of its sources, so the bytes kept are the bytes graphify
          would draw. ``finish`` and ``refresh`` in the main checkout draw their graphs before they take
          ``finish.lock``, then write them from ``drawn`` under it, so that a redraw never holds another ticket.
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

    def __init__(
        self,
        sources: Optional[ReadmeSources] = None,
        drawn: Optional[Dict[str, Tuple[bytes, List[str]]]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the drawer.

        Args:
            sources (Optional[ReadmeSources]): The tree to draw from. Defaults to the repository that holds the harness.
            drawn (Optional[Dict[str, Tuple[bytes, List[str]]]]): The graphs already drawn, filled as graphs are
                drawn. Defaults to none kept.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.sources = sources if sources else ReadmeSources(logger=self.logger)
        self.drawn = drawn
        self.most_connected: List[str] = []

    ############################
    # Internal Helpers Methods #
    ############################

    def _graphify(self, arguments: List[str], cwd: Path, env: Dict[str, str]) -> None:
        """Run graphify with its pinned tools.

        Args:
            arguments (List[str]): The graphify command line arguments.
            cwd (Path): The folder graphify runs in.
            env (Dict[str, str]): The environment variables graphify runs with.

        Raises:
            SEReadmeGraphifyFailed: When graphify exits with an error.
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
        result = subprocess.run(command, cwd=cwd, env=env, capture_output=True, text=True, check=False)
        if result.returncode != 0:
            self.logger.error("graphify %s exited with %d.", " ".join(arguments), result.returncode)
            raise SEReadmeGraphifyFailed(
                f"graphify {' '.join(arguments)} failed:\n{result.stdout[-2000:]}\n{result.stderr[-2000:]}"
            )

    def _write_svg(self, folder: str, files: List[str], out: Path, target: Path) -> None:
        """Write the graph of a folder, stamped with the digest of its sources and its node count.

        Args:
            folder (str): The folder whose graph is drawn.
            files (List[str]): The source files of the folder, without their tests.
            out (Path): The folder graphify wrote its output to.
            target (Path): The path of the SVG to write.
        """
        svg = (out / "graph.svg").read_text(encoding="utf-8")
        svg = re.sub(r"\s*<dc:date>[^<]*</dc:date>", "", svg)
        nodes = len(json.loads((out / "graph.json").read_text(encoding="utf-8")).get("nodes", []))
        stamp = f"<!-- graphify sources sha256:{self.sources.digest(folder, files)} nodes:{nodes} -->"
        svg = re.sub(r"^(<\?xml[^>]*\?>\n)", lambda match: f"{match.group(1)}{stamp}\n", svg, count=1)
        if not ReadmeChecker.STAMP.search(svg[: ReadmeChecker.STAMP_WINDOW]):
            svg = f"{stamp}\n{svg}"
        (target / "graph.svg").write_text(svg, encoding="utf-8")
        self.logger.debug("Wrote the graph of %s with %d nodes.", folder, nodes)

    def _take_drawn(self, folder: str, key: str, target: Path) -> bool:
        """Write a graph already drawn from the same sources, as ``draw`` would write it.

        Args:
            folder (str): The folder whose graph is written.
            key (str): The folder and the digest of its sources.
            target (Path): The folder of the graph, ``<folder>/.graphify/``.

        Returns:
            bool: ``True`` when the graph was already drawn and is written, ``False`` when it must be drawn.
        """
        if self.drawn is None or key not in self.drawn:
            self.logger.debug("The graph of %s was not drawn from these sources yet.", folder)
            return False
        svg, nodes = self.drawn[key]
        target.mkdir(parents=True, exist_ok=True)
        (target / "graph.svg").write_bytes(svg)
        (target / "GRAPH_REPORT.md").unlink(missing_ok=True)
        self.most_connected = list(nodes)
        self.logger.info("Wrote the graph of %s already drawn from the same sources.", folder)
        return True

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

    def draw(self, folder: str) -> Optional[Path]:
        """Draw the graph of a folder into ``<folder>/.graphify/``.

        Args:
            folder (str): The folder, relative to the root.

        Returns:
            Optional[Path]: The SVG, ``None`` when the folder holds no code.

        Raises:
            SEReadmeGraphifyFailed: When graphify exits with an error.
        """
        files = self.sources.sources(folder)
        if not files:
            self.logger.debug("No code to draw in %s.", folder)
            return None
        root = self.sources.root
        graph = root / folder / ReadmeSources.GRAPH_FOLDER
        key = f"{folder}\0{self.sources.digest(folder, files)}"
        if self._take_drawn(folder, key, graph):
            return root / folder / ReadmeSources.GRAPH_SVG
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
            self._graphify(["update", str(corpus), "--force"], Path(temp), env)
            out = corpus / "graphify-out"
            self._graphify(["export", "svg", "--graph", str(out / "graph.json")], Path(temp), env)
            graph.mkdir(parents=True, exist_ok=True)
            self._write_svg(folder, files, out, graph)
            (graph / "GRAPH_REPORT.md").unlink(missing_ok=True)
            self.most_connected = self._god_nodes(out)
        if self.drawn is not None:
            self.drawn[key] = ((graph / "graph.svg").read_bytes(), list(self.most_connected))
        self.logger.info("Drew the graph of %s.", folder)
        return root / folder / ReadmeSources.GRAPH_SVG
