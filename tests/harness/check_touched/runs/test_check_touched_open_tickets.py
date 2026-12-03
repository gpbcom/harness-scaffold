"""The stop hook sees the other open tickets of the shared checkout, as integrate and the verifier do (TKT-16).

In P0, a folder went over five Python files once two tickets added to it (T0.08, T0.19, T0.24), and a task's file
already owned by another ticket was refused only at integration.
"""

from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict, List

# Third-party imports
from pydantic import JsonValue

# First-party imports
from tests.harness.check_touched.helpers import (
    add_worktree,
    catalogue_text,
    make_repo,
    repository_file,
    run_hook,
    start_ticket_worker,
    write,
)

THEIRS = "T9.98"
FOLDER = "tests/service"
CONVENTIONS = "tests/conventions/helpers.py"
BUILTINS: List[Dict[str, JsonValue]] = [
    {"name": "files of other open tickets", "match": "(?!)", "run": [], "builtin": "ownership"},
    {"name": "folder limit with open tickets", "match": "(?!)", "run": [], "builtin": "structure"},
]


def open_ticket(main: Path, ticket: str, files: Dict[str, str]) -> None:
    """Write ``files`` uncommitted in the main checkout and record them as ``ticket``'s own, as ``integrate`` does."""
    write(main, files)
    state = main / ".git" / "erp" / ticket
    state.mkdir(parents=True)
    paths = [*files, f"docs/tickets/{ticket}/"]
    (state / "state.json").write_text(json.dumps({"ticket": ticket, "paths": paths}), encoding="utf-8")


def python_files(*names: str) -> Dict[str, str]:
    return {f"{FOLDER}/{name}": "x = 1\n" for name in names}


class TestCheckTouchedOpenTickets:
    def test_a_file_another_open_ticket_owns_sends_the_worker_back(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path, catalogue_text(BUILTINS))
        open_ticket(main, THEIRS, {"uv.lock": "theirs\n"})
        worker = start_ticket_worker(main, tmp_path, {})
        write(worker, {"uv.lock": "mine\n"})
        result = run_hook(worker)
        assert result.returncode == 2
        assert f"uv.lock belongs to the open ticket {THEIRS}" in result.stderr

    def test_a_worktree_of_no_ticket_is_not_held_by_the_open_tickets(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path, catalogue_text(BUILTINS))
        open_ticket(main, THEIRS, {"uv.lock": "theirs\n"})
        worker = add_worktree(main, tmp_path)
        write(worker, {"uv.lock": "a harness fix\n"})
        assert run_hook(worker).returncode == 0

    def test_files_no_other_ticket_owns_pass(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path, catalogue_text(BUILTINS))
        open_ticket(main, THEIRS, {"theirs.txt": "theirs\n"})
        worker = start_ticket_worker(main, tmp_path, {})
        write(worker, {"mine.txt": "mine\n"})
        assert run_hook(worker).returncode == 0

    def test_a_folder_over_the_limit_once_the_open_tickets_merge_sends_the_worker_back(self, tmp_path: Path) -> None:
        committed = {CONVENTIONS: repository_file(CONVENTIONS), **python_files("test_a.py", "test_b.py", "test_c.py")}
        main = make_repo(tmp_path, catalogue_text(BUILTINS), committed)
        open_ticket(main, THEIRS, python_files("test_e.py", "test_f.py"))
        worker = start_ticket_worker(main, tmp_path, {})
        write(worker, python_files("test_d.py"))
        result = run_hook(worker)
        assert result.returncode == 2
        assert f"{FOLDER} would hold 6 Python files once the open tickets {THEIRS} are merged" in result.stderr

    def test_a_folder_at_the_limit_with_the_open_tickets_passes(self, tmp_path: Path) -> None:
        committed = {CONVENTIONS: repository_file(CONVENTIONS), **python_files("test_a.py", "test_b.py")}
        main = make_repo(tmp_path, catalogue_text(BUILTINS), committed)
        open_ticket(main, THEIRS, python_files("test_e.py", "test_f.py"))
        worker = start_ticket_worker(main, tmp_path, {})
        write(worker, python_files("test_d.py"))
        assert run_hook(worker).returncode == 0
