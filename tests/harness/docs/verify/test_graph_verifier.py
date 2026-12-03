"""CI redraws the graphs a change reaches and fails on one that is not what graphify draws from its code (TKT-29).

The stamp only proves a graph was drawn from the code as it is; a graph edited by hand, or drawn by another graphify,
carries a good stamp. ``FixedDrawer`` stands in for graphify, which needs the network.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import Dict

from bootstrap_harness.docs.graph_verifier import GraphVerifier
from tests.harness.docs.helpers import CODE, FOLDER, SCRIPT, repository, sources, write
from tests.harness.docs.verify.fixed_drawer import FixedDrawer

SVG = ".graphify/graph.svg"
REPORT = ".graphify/GRAPH_REPORT.md"
GRAPH = {SVG: "<svg>drawn</svg>\n", REPORT: "# Graph report\n"}
COMMITTED = {f"{FOLDER}/{name}": text for name, text in GRAPH.items()}


def a_tree(tmp_path: Path, graph: Dict[str, str]) -> Path:
    return repository(tmp_path / "root", {**CODE, f"{FOLDER}/README.md": "# Outbox\n", **graph})


class TestGraphVerifier:
    def test_a_graph_that_is_the_one_its_code_draws_passes_and_stays_as_it_was(self, tmp_path: Path) -> None:
        root = a_tree(tmp_path, COMMITTED)
        tree = sources(root)
        assert GraphVerifier(tree, FixedDrawer(tree, GRAPH)).verify([FOLDER]) == []
        assert (root / FOLDER / SVG).read_text(encoding="utf-8") == GRAPH[SVG]

    def test_a_graph_edited_by_hand_fails_names_the_command_and_is_written_back(self, tmp_path: Path) -> None:
        edited = {**COMMITTED, f"{FOLDER}/{SVG}": "<svg>edited</svg>\n"}
        root = a_tree(tmp_path, edited)
        tree = sources(root)
        problems = GraphVerifier(tree, FixedDrawer(tree, GRAPH)).verify([FOLDER])
        assert problems == [
            f"{FOLDER}/{SVG}: not the graph graphify draws from the code. "
            f"Run python3 .claude/scripts/docs/readmes.py graph --folder {FOLDER} and commit it."
        ]
        assert (root / FOLDER / SVG).read_text(encoding="utf-8") == "<svg>edited</svg>\n"

    def test_a_graph_that_differs_is_kept_as_drawn_for_ci_to_upload(self, tmp_path: Path) -> None:
        edited = {**COMMITTED, f"{FOLDER}/{SVG}": "<svg>edited</svg>\n"}
        root = a_tree(tmp_path, edited)
        tree = sources(root)
        keep = tmp_path / "kept"
        GraphVerifier(tree, FixedDrawer(tree, GRAPH), keep=keep).verify([FOLDER])
        assert (keep / FOLDER / SVG).read_text(encoding="utf-8") == GRAPH[SVG]
        assert not (keep / FOLDER / REPORT).exists()

    def test_a_missing_graph_is_reported_and_the_drawn_one_is_removed(self, tmp_path: Path) -> None:
        root = a_tree(tmp_path, {})
        tree = sources(root)
        problems = GraphVerifier(tree, FixedDrawer(tree, GRAPH)).verify([FOLDER])
        assert [problem.split(":")[0] for problem in problems] == [f"{FOLDER}/{SVG}", f"{FOLDER}/{REPORT}"]
        assert not (root / FOLDER / SVG).exists()

    def test_a_folder_without_code_is_not_drawn(self, tmp_path: Path) -> None:
        root = repository(tmp_path / "root", {"packs/countries/README.md": "# Countries\n"})
        tree = sources(root)
        drawer = FixedDrawer(tree, GRAPH)
        assert GraphVerifier(tree, drawer).verify(["packs/countries"]) == []
        assert drawer.folders == []

    def test_a_failed_drawing_is_a_problem_and_leaves_the_graph_as_it_was(self, tmp_path: Path) -> None:
        root = a_tree(tmp_path, COMMITTED)
        tree = sources(root)
        problems = GraphVerifier(tree, FixedDrawer(tree, GRAPH, fails=True)).verify([FOLDER])
        assert len(problems) == 1
        assert problems[0].startswith(f"{FOLDER}: graphify failed")
        assert (root / FOLDER / SVG).read_text(encoding="utf-8") == GRAPH[SVG]

    def test_a_change_reaches_every_readme_folder_above_it_and_no_other(self, tmp_path: Path) -> None:
        root = a_tree(tmp_path, COMMITTED)
        write(root, {"backend/README.md": "# Back end\n", "frontend/README.md": "# Front end\n"})
        verifier = GraphVerifier(sources(root))
        changed = [next(iter(CODE)), "docs/specs/x.md", ""]
        assert sorted(verifier.folders_reached(changed)) == ["backend", FOLDER]
        assert verifier.folders_reached([f"{FOLDER}/{SVG}"]) == [FOLDER]

    def test_the_command_verifies_nothing_when_no_folder_is_reached(self) -> None:
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "verify", "--changed"],
            input="docs/specs/x.md\n",
            capture_output=True,
            text=True,
            check=False,
        )
        assert (result.returncode, result.stdout) == (0, "")
