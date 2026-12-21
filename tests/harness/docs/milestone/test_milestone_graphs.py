"""``readmes.py graph --all`` draws every missing or stale README graph of the repository at once, when a phase ends,
and removes the graphs no README shows (TKT-29, L-144)."""

from __future__ import annotations

from pathlib import Path

import pytest

from bootstrap_harness.docs.commands.readmes_command import ReadmesCommand
from bootstrap_harness.docs.milestone_graphs import MilestoneGraphs
from bootstrap_harness.docs.readme_sources import ReadmeSources
from tests.harness.docs.helpers import CODE, FOLDER, GOOD_README, checker, repository, sources, write
from tests.harness.tidy_staged.helpers import UVX_LOG, only_git, uvx_runs, with_fake_uvx

IMAGE = "![graphify graph of backend/shared/outbox](.graphify/graph.svg)\n"
EMPTY = "plugins"
SHOWN = "tests/e2e"
GONE = "backend/gone"
GRAPH = f"{FOLDER}/{ReadmeSources.GRAPH_SVG}"


def a_phase_ended(root: Path) -> Path:
    """Return a tree as a phase leaves it: a README folder whose graph is not drawn yet, one without code, a test
    folder that shows a graph beside its README, and the graph of a package deleted with its README."""
    repository(
        root,
        {
            **CODE,
            f"{FOLDER}/README.md": GOOD_README,
            f"{EMPTY}/README.md": GOOD_README.replace(IMAGE, "> No code graph: this folder holds no code yet.\n"),
            f"{SHOWN}/README.md": GOOD_README,
            f"{SHOWN}/journey.py": "class Journey:\n    pass\n",
            f"{SHOWN}/{ReadmeSources.GRAPH_SVG}": "<svg/>\n",
            f"{GONE}/{ReadmeSources.GRAPH_SVG}": "<svg/>\n",
        },
    )
    return root


class TestMilestoneGraphs:
    def test_every_missing_or_stale_graph_is_drawn_with_its_most_connected_nodes(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        root = a_phase_ended(tmp_path / "tree")
        monkeypatch.setenv("PATH", with_fake_uvx(tmp_path))
        lines, failures = MilestoneGraphs(ReadmeSources(root)).draw()
        assert failures == []
        assert lines == [
            f"{GONE}/.graphify: removed, its folder has no README",
            f"{FOLDER}: drawn",
            "  most connected: Store (12 edges), Outbox (1 edges)",
            f"{EMPTY}: no code",
            f"{SHOWN}: drawn",
            "  most connected: Store (12 edges), Outbox (1 edges)",
        ]
        for folder in (FOLDER, SHOWN):
            assert checker(root).graph_problems(folder, sources(root).sources(folder)) == []
        assert not (root / GONE / ReadmeSources.GRAPH_FOLDER).exists()
        assert checker(root).check([FOLDER, EMPTY]) == []

    def test_a_fresh_graph_is_not_drawn_again(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        root = a_phase_ended(tmp_path / "tree")
        monkeypatch.setenv("PATH", with_fake_uvx(tmp_path))
        MilestoneGraphs(ReadmeSources(root)).draw()
        drawn = (root / GRAPH).read_bytes()
        log = tmp_path / "uvx.log"
        monkeypatch.setenv(UVX_LOG, str(log))
        lines, failures = MilestoneGraphs(ReadmeSources(root)).draw()
        assert (lines, failures) == ([f"{FOLDER}: fresh", f"{EMPTY}: no code", f"{SHOWN}: fresh"], [])
        assert uvx_runs(log) == []
        assert (root / GRAPH).read_bytes() == drawn

    def test_the_graph_of_a_folder_whose_code_is_gone_is_removed(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        root = a_phase_ended(tmp_path / "tree")
        write(root, {f"{EMPTY}/{ReadmeSources.GRAPH_SVG}": "<svg/>\n"})
        monkeypatch.setenv("PATH", with_fake_uvx(tmp_path))
        lines, _ = MilestoneGraphs(ReadmeSources(root)).draw()
        assert f"{EMPTY}/.graphify: removed, its folder holds no code" in lines
        assert not (root / EMPTY / ReadmeSources.GRAPH_FOLDER).exists()

    def test_without_uvx_nothing_is_drawn_and_the_command_fails(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        root = a_phase_ended(tmp_path / "tree")
        monkeypatch.setenv("PATH", only_git(tmp_path))
        assert ReadmesCommand(ReadmeSources(root)).handle(["graph", "--all"]) == 1
        assert capsys.readouterr().out == "uvx is not installed: no graph is drawn.\n"
        assert not (root / GRAPH).exists()
        assert (root / GONE / ReadmeSources.GRAPH_SVG).is_file()

    def test_the_command_prints_every_line_and_exits_0(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        root = a_phase_ended(tmp_path / "tree")
        monkeypatch.setenv("PATH", with_fake_uvx(tmp_path))
        assert ReadmesCommand(ReadmeSources(root)).handle(["graph", "--all"]) == 0
        out = capsys.readouterr().out.splitlines()
        assert f"{FOLDER}: drawn" in out
        assert f"{GONE}/.graphify: removed, its folder has no README" in out
