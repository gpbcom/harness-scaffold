"""``refresh`` never discards the person's uncommitted change of a file that no running ticket owns (TKT-16, L-179).

A README graph is a generated file: when ``develop`` changed it too, the shared branch's move took ``develop``'s copy
without a word, and the graph the person had drawn again by hand, uncommitted, was lost.
"""

from __future__ import annotations

# Standard library imports
import json
from pathlib import Path

# First-party imports
from tests.harness.ticket_tree.helpers import TICKET, git, run, state_path
from tests.harness.ticket_tree.refresh.helpers import SHARED_FILE, develop_moves, snapshot, tickets_at_work

GRAPH = "pkg/.graphify/graph.svg"
LOCK = "uv.lock"


def owns(main: Path, name: str) -> None:
    """Record ``name`` among the running ticket's own files, as ``integrate`` does."""
    path = state_path(main, TICKET)
    state = json.loads(path.read_text(encoding="utf-8"))
    state["paths"] = sorted({*state.get("paths", []), name})
    path.write_text(json.dumps(state), encoding="utf-8")


class TestTicketTreePersonFiles:
    def test_the_person_s_redrawn_graph_is_kept_over_develop_s_and_named(self, tmp_path: Path) -> None:
        main, _ = tickets_at_work(tmp_path, {GRAPH: "<svg>base</svg>\n"})
        (main / GRAPH).write_text("<svg>drawn again by the person</svg>\n", encoding="utf-8")
        target = develop_moves(tmp_path, {GRAPH: "<svg>develop</svg>\n", "harness.txt": "fixed\n"})
        result = run(main, "refresh")
        assert result.returncode == 0, result.stderr
        moved = json.loads(result.stdout)
        assert moved["moved"] is True
        assert git(main, "rev-parse", "HEAD") == target
        assert (main / GRAPH).read_text(encoding="utf-8") == "<svg>drawn again by the person</svg>\n"
        assert (main / "harness.txt").read_text(encoding="utf-8") == "fixed\n"
        assert moved["person_kept_over_develop"] == [GRAPH]
        assert isinstance(moved["person_kept"], list)
        assert GRAPH in moved["person_kept"]
        assert GRAPH in result.stderr

    def test_the_person_s_graph_develop_deleted_stays(self, tmp_path: Path) -> None:
        main, _ = tickets_at_work(tmp_path, {GRAPH: "<svg>base</svg>\n"})
        (main / GRAPH).write_text("<svg>drawn again by the person</svg>\n", encoding="utf-8")
        other = tmp_path / "other"
        git(tmp_path, "clone", "-q", "-b", "develop", str(tmp_path / "remote.git"), str(other))
        git(other, "rm", "-q", GRAPH)
        git(other, "commit", "-q", "-m", "the graph is gone")
        git(other, "push", "-q", "origin", "develop")
        moved = json.loads(run(main, "refresh").stdout)
        assert moved["moved"] is True
        assert (main / GRAPH).read_text(encoding="utf-8") == "<svg>drawn again by the person</svg>\n"
        assert moved["person_kept_over_develop"] == [GRAPH]

    def test_a_lock_file_a_running_ticket_owns_still_takes_develop_s_version(self, tmp_path: Path) -> None:
        main, _ = tickets_at_work(tmp_path, {LOCK: "base lock\n"})
        owns(main, LOCK)
        (main / LOCK).write_text("the ticket's lock\n", encoding="utf-8")
        develop_moves(tmp_path, {LOCK: "develop's lock\n"})
        result = run(main, "refresh")
        assert result.returncode == 0, result.stderr
        moved = json.loads(result.stdout)
        assert (main / LOCK).read_text(encoding="utf-8") == "develop's lock\n"
        assert moved["person_kept_over_develop"] == []
        assert LOCK not in moved["person_kept"]

    def test_every_uncommitted_file_of_no_running_ticket_is_listed_and_the_ticket_s_are_not(
        self, tmp_path: Path
    ) -> None:
        main, _ = tickets_at_work(tmp_path)
        owns(main, "mine.txt")
        develop_moves(tmp_path, {"harness.txt": "fixed\n", "a.txt": "a\nb\nC\n"})
        moved = json.loads(run(main, "refresh").stdout)
        assert moved["moved"] is True
        assert moved["person_kept"] == ["a.txt"]
        assert (main / "a.txt").read_text(encoding="utf-8") == "A\nb\nC\n"
        assert (main / "mine.txt").is_file()

    def test_a_file_of_the_person_that_conflicts_is_refused_and_named_as_theirs(self, tmp_path: Path) -> None:
        main, _ = tickets_at_work(tmp_path)
        (main / SHARED_FILE).write_text("ONE\ntwo\nthree\n", encoding="utf-8")
        develop_moves(tmp_path, {SHARED_FILE: "uno\ntwo\nthree\n"})
        before = snapshot(main)
        result = run(main, "refresh")
        assert result.returncode == 1
        assert f"belong to no running ticket: {SHARED_FILE}." in result.stderr
        assert snapshot(main) == before
        assert (main / SHARED_FILE).read_text(encoding="utf-8") == "ONE\ntwo\nthree\n"
