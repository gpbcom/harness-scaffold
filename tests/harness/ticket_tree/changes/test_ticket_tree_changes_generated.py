from __future__ import annotations

from pathlib import Path

import pytest

from bootstrap_harness.tickets.tree.documents.changes_table import ChangesTable
from tests.harness.ticket_tree.helpers import documents_problems, git, make_repo, run, run_json, worker_writes

GRAPH = "backend/.graphify/graph.svg"
MANY = "many.txt"
LINE_COUNT = 60


def changed_every_other_line() -> str:
    """Return ``many.txt`` with every other line changed, so that each change is a hunk of its own."""
    return "".join(f"changed {n}\n" if n % 2 else f"line {n}\n" for n in range(1, LINE_COUNT + 1))


class TestTicketTreeChangesGenerated:
    @pytest.mark.parametrize("path", ["uv.lock", "frontend/pnpm-lock.yaml"])
    def test_a_generated_file_gets_one_link_and_no_line_ranges(self, tmp_path: Path, path: str) -> None:
        main = make_repo(tmp_path)
        run_json(main, "prepare")
        worker_writes(main, "w1", "K01", {path: "<svg>\n<g/>\n<g/>\n</svg>\n"})
        run_json(main, "integrate", "--task", "K01")
        table = run(main, "changes").stdout
        row = next(line for line in table.splitlines() if f"`{path}`" in line)
        assert row == f"| [`{path}`](../../../{path}) | Added | 🔄 generated | +4 | {ChangesTable.MINUS}0 |"

    def test_a_generated_file_passes_the_docs_check(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        run_json(main, "prepare")
        worker_writes(main, "w1", "K01", {"uv.lock": "a\nb\n", "a.txt": "a\nB\nc\n"})
        run_json(main, "integrate", "--task", "K01")
        assert documents_problems(main, "", "") == ""
        assert "#L" not in next(line for line in run(main, "changes").stdout.splitlines() if "uv.lock" in line)

    def test_a_graph_is_left_out_of_the_table_as_finish_leaves_it_out_of_the_commit(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        run_json(main, "prepare")
        worker_writes(main, "w1", "K01", {"a.txt": "a\nB\nc\n"})
        run_json(main, "integrate", "--task", "K01")
        (main / GRAPH).parent.mkdir(parents=True)
        (main / GRAPH).write_text("<svg>\n</svg>\n", encoding="utf-8")
        assert run(main, "track", "--path", "backend").returncode == 0
        table = run(main, "changes").stdout
        assert GRAPH not in table
        assert "`a.txt`" in table
        assert documents_problems(main, "", "") == ""

    def test_a_lines_cell_shows_twenty_ranges_then_counts_the_others(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        (main / MANY).write_text("".join(f"line {n}\n" for n in range(1, LINE_COUNT + 1)), encoding="utf-8")
        git(main, "add", MANY)
        git(main, "commit", "-m", "many lines")
        run_json(main, "prepare")
        worker_writes(main, "w1", "K01", {MANY: changed_every_other_line()})
        run_json(main, "integrate", "--task", "K01")
        row = next(line for line in run(main, "changes").stdout.splitlines() if f"`{MANY}`" in line)
        assert f"[39](../../../{MANY}#L39) … and 10 more |" in row
        assert "#L41)" not in row
        assert row.count("#L") == 20
        assert documents_problems(main, "", "") == ""

    def test_a_folder_named_like_a_lock_file_is_not_generated(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        run_json(main, "prepare")
        worker_writes(main, "w1", "K01", {"uv.lock/notes.txt": "x\n"})
        run_json(main, "integrate", "--task", "K01")
        assert "[1](../../../uv.lock/notes.txt#L1)" in run(main, "changes").stdout
