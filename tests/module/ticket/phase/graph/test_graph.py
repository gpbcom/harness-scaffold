from __future__ import annotations

import pytest

from hscaffold.module.ticket.phase.graph.graph import CodeGraphPath


class TestCodeGraphPath:
    def test_the_folder_is_graphify(self) -> None:
        assert CodeGraphPath.FOLDER == ".graphify"

    @pytest.mark.parametrize(
        "path",
        [".graphify/graph.svg", "src/a/.graphify/graph.svg", ".graphify", "src\\a\\.graphify\\graph.svg"],
    )
    def test_a_path_under_a_graphify_folder_is_a_graph(self, path: str) -> None:
        assert CodeGraphPath().is_graph(path) is True

    @pytest.mark.parametrize("path", ["graphify.py", "src/graphify/x.py", "docs/.graphify-notes.md"])
    def test_any_other_path_is_not_a_graph(self, path: str) -> None:
        assert CodeGraphPath().is_graph(path) is False

    def test_graph_paths_keeps_the_order(self) -> None:
        paths = ["b/.graphify/x.svg", "src/a.py", ".graphify/graph.svg", "graphify.py", "a/.graphify"]

        assert CodeGraphPath().graph_paths(paths) == ["b/.graphify/x.svg", ".graphify/graph.svg", "a/.graphify"]

    def test_graph_paths_of_nothing_is_empty(self) -> None:
        assert CodeGraphPath().graph_paths([]) == []
