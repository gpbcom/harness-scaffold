"""``ticket_tree.py unchanged`` tells which blamed files the ticket left as its base has them (TKT-19, L-135).

In T6.06 K07 blamed ``verdict.py``, unchanged from ``origin/develop``, for a convention failure that the home did not
have, and the file was given to it. ``ticket-run.js`` now asks this command first: a file in ``HEAD`` of the home, with
no change there, none of the ticket's own files and in no pending hand-off is unchanged, and the workflow then runs the
check the worker named before it gives the file.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

from tests.harness.ticket_tree.helpers import git, make_repo, run, worker_writes

BLAMED = "src/model/verdict.py"
OTHER = "src/model/other.py"


def blamed_repo(tmp_path: Path) -> Path:
    main = make_repo(tmp_path)
    for name in (BLAMED, OTHER):
        (main / name).parent.mkdir(parents=True, exist_ok=True)
        (main / name).write_text("VERDICT = 1\n", encoding="utf-8")
    git(main, "add", "--", BLAMED, OTHER)
    git(main, "commit", "-q", "-m", "model")
    assert run(main, "prepare").returncode == 0
    return main


def unchanged(main: Path, *paths: str) -> subprocess.CompletedProcess[str]:
    return run(main, "unchanged", *[argument for path in paths for argument in ("--path", path)])


class TestTicketTreeUnchanged:
    def test_a_file_the_ticket_never_touched_is_unchanged(self, tmp_path: Path) -> None:
        result = unchanged(blamed_repo(tmp_path), BLAMED)
        assert result.returncode == 0, result.stderr
        assert json.loads(result.stdout) == {"unchanged": [BLAMED], "changed": []}

    def test_a_file_changed_in_the_home_is_changed(self, tmp_path: Path) -> None:
        main = blamed_repo(tmp_path)
        (main / BLAMED).write_text("VERDICT = 2\n", encoding="utf-8")
        result = unchanged(main, BLAMED, OTHER)
        assert result.returncode == 0
        assert json.loads(result.stdout) == {"unchanged": [OTHER], "changed": [BLAMED]}

    def test_a_file_a_pending_hand_off_changes_is_changed(self, tmp_path: Path) -> None:
        main = blamed_repo(tmp_path)
        worker_writes(main, "w1", "K01", {BLAMED: "VERDICT = 3\n"})
        result = unchanged(main, BLAMED)
        assert result.returncode == 1
        assert json.loads(result.stdout) == {"unchanged": [], "changed": [BLAMED]}

    def test_a_file_not_in_head_is_changed(self, tmp_path: Path) -> None:
        main = blamed_repo(tmp_path)
        (main / "src/model/new.py").write_text("NEW = 1\n", encoding="utf-8")
        result = unchanged(main, "src/model/new.py", "src/model/absent.py")
        assert result.returncode == 1
        assert json.loads(result.stdout) == {"unchanged": [], "changed": ["src/model/absent.py", "src/model/new.py"]}

    def test_a_file_integrated_for_the_ticket_is_changed(self, tmp_path: Path) -> None:
        main = blamed_repo(tmp_path)
        worker_writes(main, "w1", "K01", {BLAMED: "VERDICT = 4\n"})
        assert run(main, "integrate", "--task", "K01").returncode == 0
        assert json.loads(unchanged(main, BLAMED).stdout)["changed"] == [BLAMED]
