"""Git never merges nor diffs the lines of a README graph: ``.gitattributes`` makes every ``.graphify/`` file binary
(TKT-29, D57, L-145).

A refresh replays a ticket's commit on ``origin/develop`` with ``git cherry-pick --no-commit``. When both had changed a
``graph.svg`` of some 700,000 lines, git merged it line by line for more than 5 minutes per ticket, though the harness
keeps ``develop``'s copy of every graph anyway.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from bootstrap_harness.tickets.tree.rebuild.branch_rebuild import BranchRebuild
from tests.harness.ticket_tree.branch_rebuild.helpers import OWN_FILE, commit_own, develop_moves, main_with_remote
from tests.harness.ticket_tree.helpers import git

ROOT = Path(__file__).resolve().parents[4]
GRAPH = "pkg/.graphify/graph.svg"
NODES = 2000


def graph(first: str, last: str) -> str:
    """Return a graph whose first and last comments are ``first`` and ``last``, far apart, so that a line-by-line
    merge of two versions changing one each would merge cleanly."""
    nodes = "".join(f'<g id="node-{number}"></g>\n' for number in range(NODES))
    return f"<svg>\n<!-- {first} -->\n{nodes}<!-- {last} -->\n</svg>\n"


class TestGraphBinaryMerge:
    @pytest.mark.parametrize(
        "path", [".graphify/graph.svg", "src/hscaffold/.graphify/graph.svg", "tests/e2e/.graphify/graph.json"]
    )
    def test_every_file_of_a_graph_folder_is_binary_to_git(self, path: str) -> None:
        found = git(ROOT, "check-attr", "merge", "diff", "--", path).splitlines()
        assert found == [f"{path}: merge: binary", f"{path}: diff: unset"]

    def test_a_file_outside_a_graph_folder_keeps_its_line_merge(self) -> None:
        found = git(ROOT, "check-attr", "merge", "diff", "--", "src/hscaffold/README.md").splitlines()
        assert found == ["src/hscaffold/README.md: merge: unspecified", "src/hscaffold/README.md: diff: unspecified"]

    def test_a_replay_keeps_develop_s_graph_without_merging_its_lines(self, tmp_path: Path) -> None:
        attributes = (ROOT / ".gitattributes").read_text(encoding="utf-8")
        main = main_with_remote(tmp_path, {".gitattributes": attributes, GRAPH: graph("base", "base")})
        commit_own(main, {OWN_FILE: "own\n", GRAPH: graph("base", "ticket")})
        develop_moves(tmp_path, {GRAPH: graph("develop", "base")})
        result = BranchRebuild([]).rebuild(main)
        assert result["moved"] is True
        assert git(main, "show", f"HEAD:{GRAPH}") == git(main, "show", f"origin/develop:{GRAPH}")
        assert git(main, "show", "--name-only", "--format=", "HEAD").splitlines() == [OWN_FILE]
        assert "Binary files" in git(main, "diff", "origin/develop~1", "origin/develop", "--", GRAPH)
