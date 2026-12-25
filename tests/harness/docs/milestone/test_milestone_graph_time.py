"""``readmes.py graph --all`` ends about when its largest graph is drawn: the graphs are drawn several at once, the
largest first, and each graphify run is stopped past a time that grows with its graph (TKT-29, P6's run of
2026-12-24, whose ``src/hscaffold`` graph alone took 77 minutes after every other folder had been drawn one by one)."""

from __future__ import annotations

import sys
import time
from pathlib import Path

import pytest

from bootstrap_harness.docs.graph_drawer import GraphDrawer
from bootstrap_harness.docs.milestone_graphs import MilestoneGraphs
from bootstrap_harness.docs.readme_sources import ReadmeSources
from tests.harness.docs.helpers import GOOD_README, repository
from tests.harness.docs.milestone.quick_drawer import QuickDrawer
from tests.harness.tidy_staged.helpers import UVX_LOG, uvx_runs

TOGETHER = "FAKE_UVX_TOGETHER"
HANG = "FAKE_UVX_HANG"
AT_ONCE = 3
WAIT_S = 15
# A stand-in for ``uvx ... graphify``, as tidy_staged's, with two more behaviours. With ``FAKE_UVX_TOGETHER``, an
# ``export`` leaves a mark in that folder and waits for AT_ONCE marks, failing past WAIT_S: it only succeeds when the
# graphs are drawn at once. With ``FAKE_UVX_HANG``, the ``export`` of the corpus of that name never ends.
STAND_IN = f"""#!{sys.executable}
import json, os, pathlib, sys, time, uuid
if os.environ.get("{UVX_LOG}"):
    with open(os.environ["{UVX_LOG}"], "a", encoding="utf-8") as log:
        log.write(" ".join(sys.argv[1:]) + "\\n")
args = sys.argv[sys.argv.index("graphify") + 1 :]
if args[0] == "update":
    out = pathlib.Path(args[1]) / "graphify-out"
    out.mkdir(parents=True, exist_ok=True)
    (out / "graph.json").write_text(json.dumps({{"nodes": [{{"id": "a"}}]}}), encoding="utf-8")
    (out / "GRAPH_REPORT.md").write_text("# Graph Report\\n\\n1. `Store` - 12 edges\\n", encoding="utf-8")
elif args[0] == "export":
    graph = pathlib.Path(args[args.index("--graph") + 1])
    if os.environ.get("{HANG}") and graph.parent.parent.name == os.environ["{HANG}"]:
        time.sleep(600)
    together = os.environ.get("{TOGETHER}")
    if together:
        pathlib.Path(together, uuid.uuid4().hex).touch()
        deadline = time.monotonic() + {WAIT_S}
        while len(os.listdir(together)) < {AT_ONCE} and time.monotonic() < deadline:
            time.sleep(0.05)
        if len(os.listdir(together)) < {AT_ONCE}:
            sys.exit(1)
    (graph.parent / "graph.svg").write_text('<?xml version="1.0"?>\\n<svg></svg>\\n', encoding="utf-8")
else:
    sys.exit(2)
"""
SMALL, MIDDLE, LARGE = "backend/shared/audit", "backend/shared/ledger", "backend/shared/outbox"
CONNECTED = "  most connected: Store (12 edges)"


def three_folders(root: Path) -> Path:
    """Return a tree of three README folders whose graphs are not drawn yet, of three sizes of code."""
    files = {}
    for folder, classes in ((SMALL, 1), (MIDDLE, 20), (LARGE, 200)):
        files[f"{folder}/README.md"] = GOOD_README
        files[f"{folder}/src/code.py"] = "".join(f"class Part{n}:\n    pass\n\n\n" for n in range(classes))
    return repository(root, files)


def stand_in_path(base: Path) -> str:
    """Return a ``PATH`` that finds the stand-in ``uvx`` first."""
    tools = base / "stand-in"
    tools.mkdir()
    (tools / "uvx").write_text(STAND_IN, encoding="utf-8")
    (tools / "uvx").chmod(0o755)
    return f"{tools}:{Path(sys.executable).parent}:/usr/bin:/bin"


class TestMilestoneGraphTime:
    def test_the_graphs_are_drawn_at_once(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        root = three_folders(tmp_path / "tree")
        monkeypatch.setenv("PATH", stand_in_path(tmp_path))
        (tmp_path / "together").mkdir()
        monkeypatch.setenv(TOGETHER, str(tmp_path / "together"))
        lines, failures = MilestoneGraphs(ReadmeSources(root), workers=AT_ONCE).draw()
        assert failures == []
        assert [line for line in lines if line.endswith(": drawn")] == [f"{f}: drawn" for f in (SMALL, MIDDLE, LARGE)]

    def test_the_largest_graph_is_drawn_first(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        root = three_folders(tmp_path / "tree")
        monkeypatch.setenv("PATH", stand_in_path(tmp_path))
        monkeypatch.setenv(UVX_LOG, str(tmp_path / "uvx.log"))
        lines, failures = MilestoneGraphs(ReadmeSources(root), workers=1).draw()
        assert failures == []
        updates = [run.split()[-2] for run in uvx_runs(tmp_path / "uvx.log") if " graphify update " in run]
        assert [Path(corpus).name for corpus in updates] == ["outbox", "ledger", "audit"]
        assert lines == [line for folder in (SMALL, MIDDLE, LARGE) for line in (f"{folder}: drawn", CONNECTED)]

    def test_a_hung_graphify_is_stopped_and_named_and_the_others_are_drawn(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        root = three_folders(tmp_path / "tree")
        monkeypatch.setenv("PATH", stand_in_path(tmp_path))
        monkeypatch.setenv(HANG, "ledger")
        sources = ReadmeSources(root)
        started = time.monotonic()
        lines, failures = MilestoneGraphs(sources, drawer=QuickDrawer(sources), workers=1).draw()
        assert time.monotonic() - started < 60
        assert [failure.splitlines()[0] for failure in failures] == [
            f"{MIDDLE}: graphify failed, so its graph is not drawn."
        ]
        assert "ran past its limit of 2 s" in failures[0]
        assert [line for line in lines if line.endswith(": drawn")] == [f"{SMALL}: drawn", f"{LARGE}: drawn"]
        assert not (root / MIDDLE / ReadmeSources.GRAPH_SVG).exists()

    def test_the_time_a_graph_may_take_grows_with_its_size(self) -> None:
        drawer = GraphDrawer(ReadmeSources(Path.cwd()))
        assert drawer.export_timeout_s(10) == GraphDrawer.TIMEOUT_S_MIN
        assert drawer.update_timeout_s(1) == GraphDrawer.TIMEOUT_S_MIN + 1 * GraphDrawer.UPDATE_TIMEOUT_PER_FILE_S
        # src/hscaffold's 36,599 nodes took 77 minutes on 2026-12-24: their limit leaves room for a slower machine.
        assert drawer.export_timeout_s(36599) > 4 * 77 * 60
        assert drawer.export_timeout_s(2 * 36599) > 3 * drawer.export_timeout_s(36599)
