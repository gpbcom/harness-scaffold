"""A phase whose tickets are all done has its milestone closed by the sync, once (TKT-17)."""

from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import List, Tuple

# Third-party imports
import pytest

# First-party imports
from tests.harness.board.test_board_move import board_state
from tests.harness.roadmap_gantt.helpers import git, make_roadmap_repo, run_script


def logging_gh(tmp_path: Path) -> Tuple[str, Path]:
    """Write a ``gh`` stand-in that logs the arguments of every call and answers an empty GraphQL result."""
    folder = tmp_path / "bin"
    folder.mkdir()
    calls = tmp_path / "calls.log"
    gh = folder / "gh"
    gh.write_text(f'#!/bin/sh\necho "$*" >> {calls}\ncat > /dev/null\necho \'{{"data": {{}}}}\'\n', encoding="utf-8")
    gh.chmod(0o755)
    return str(folder), calls


def milestone_closes(calls: Path) -> List[str]:
    lines = calls.read_text(encoding="utf-8").splitlines() if calls.is_file() else []
    return [line for line in lines if "PATCH" in line and "/milestones/" in line]


def merge(repo: Path, *tickets: str) -> None:
    for ticket in tickets:
        folder = repo / "docs" / "tickets" / ticket
        folder.mkdir(parents=True)
        (folder / "EXPLAIN.md").write_text("# Explain\n", encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "merged")


def with_milestones(repo: Path) -> None:
    path = repo / ".claude" / "github.json"
    state = json.loads(path.read_text(encoding="utf-8"))
    state["milestones"] = {"P0": 1, "P1": 2}
    path.write_text(json.dumps(state, indent=1, sort_keys=True) + "\n", encoding="utf-8")


class TestBoardSync:
    @pytest.fixture(autouse=True)
    def fast_and_offline(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("HS_BOARD_PAUSE_S", "0")
        monkeypatch.setenv("HS_CLOSED_ISSUES", "")

    def test_the_milestone_of_a_phase_whose_tickets_are_all_done_is_closed(self, tmp_path: Path) -> None:
        repo = make_roadmap_repo(tmp_path)
        merge(repo, "T0.02", "T0.03")
        board_state(repo, {})
        with_milestones(repo)
        path, calls = logging_gh(tmp_path)
        result = run_script("github/board.py", repo, "sync", path=path)
        assert result.returncode == 0, result.stderr
        assert [line.split()[3] for line in milestone_closes(calls)] == ["repos/gpbcom/harness-scaffold/milestones/1"]

    def test_the_milestone_of_a_phase_with_a_ticket_left_stays_open(self, tmp_path: Path) -> None:
        repo = make_roadmap_repo(tmp_path)
        merge(repo, "T0.02")
        board_state(repo, {})
        with_milestones(repo)
        path, calls = logging_gh(tmp_path)
        assert run_script("github/board.py", repo, "sync", path=path).returncode == 0
        assert not milestone_closes(calls)

    def test_a_milestone_is_closed_once_whatever_the_number_of_syncs(self, tmp_path: Path) -> None:
        repo = make_roadmap_repo(tmp_path)
        merge(repo, "T0.02", "T0.03")
        board_state(repo, {})
        with_milestones(repo)
        path, calls = logging_gh(tmp_path)
        assert run_script("github/board.py", repo, "sync", path=path).returncode == 0
        assert run_script("github/board.py", repo, "sync", path=path).returncode == 0
        assert len(milestone_closes(calls)) == 1

    def test_an_epic_whose_tickets_only_wait_is_never_running(self, tmp_path: Path) -> None:
        repo = make_roadmap_repo(tmp_path)
        merge(repo, "T0.02", "T0.03")
        board_state(repo, {})
        path, _ = logging_gh(tmp_path)
        assert run_script("github/board.py", repo, "sync", path=path).returncode == 0
        cache = json.loads((repo / ".git" / "erp" / "board.json").read_text(encoding="utf-8"))
        assert cache["status"]["T1.01"] == "ready"
        assert cache["status"]["E1.1"] == "ready"
        assert cache["status"]["P1"] == "ready"
        assert cache["status"]["E3.1"] == "backlog"
