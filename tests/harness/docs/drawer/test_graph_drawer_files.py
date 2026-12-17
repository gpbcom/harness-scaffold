"""Drawing a graph leaves its picture and no Markdown report beside the code (TKT-29)."""

from __future__ import annotations

from pathlib import Path

import pytest

from bootstrap_harness.docs.commands.readmes_command import ReadmesCommand
from bootstrap_harness.docs.graph_drawer import GraphDrawer
from tests.harness.docs.helpers import CODE, FOLDER, repository, sources
from tests.harness.tidy_staged.helpers import with_fake_uvx


class TestGraphDrawerFiles:
    def test_a_drawing_leaves_the_picture_only_and_removes_an_older_report(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        root = repository(tmp_path / "root", {**CODE, f"{FOLDER}/.graphify/GRAPH_REPORT.md": "# An older report\n"})
        monkeypatch.setenv("PATH", with_fake_uvx(tmp_path))
        drawer = GraphDrawer(sources(root))
        assert drawer.draw(FOLDER) == root / FOLDER / ".graphify/graph.svg"
        assert [path.name for path in (root / FOLDER / ".graphify").iterdir()] == ["graph.svg"]
        assert drawer.most_connected == ["Store (12 edges)", "Outbox (1 edges)"]

    def test_the_command_prints_the_most_connected_nodes_for_the_readme(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        root = repository(tmp_path / "root", CODE)
        monkeypatch.setenv("PATH", with_fake_uvx(tmp_path))
        assert ReadmesCommand(sources(root)).handle(["graph", "--folder", FOLDER]) == 0
        assert "most connected: Store (12 edges), Outbox (1 edges)" in capsys.readouterr().out
