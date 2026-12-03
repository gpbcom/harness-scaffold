"""The stop hook runs its checks in the worker's own worktree, never in a clean tree, under a heavy-work slot (TKT-13).

On 2026-12-01 up to 8 workers' hooks each made a clean tree of about 94,000 files with a new ``.venv`` at every stop,
while the verifiers made theirs: the load reached 100 to 150 on 22 cores and memory and swap filled up. A file the
worktree built but git ignores (T0.15's ``dist/tokens.css``) is still caught by the verifier's clean tree (TKT-6).
"""

from __future__ import annotations

# Standard library imports
import os
import sys
from pathlib import Path
from typing import Dict

# Third-party imports
from pydantic import JsonValue

# First-party imports
from tests.harness.check_touched.helpers import (
    add_worktree,
    catalogue_text,
    make_repo,
    run_hook,
    start_ticket_worker,
    write,
)

HELD_ENV = "HS_HEAVY_SLOT_HELD"
SLOTS_ENV = "HS_HEAVY_SLOTS"
SLOT_HELD = (
    "import fcntl, pathlib, sys\n"
    "slot = pathlib.Path(sys.argv[1])\n"
    "if not slot.is_file():\n"
    "    sys.exit(1)\n"
    "with slot.open('a+') as handle:\n"
    "    try:\n"
    "        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)\n"
    "    except BlockingIOError:\n"
    "        sys.exit(0)\n"
    "sys.exit(1)\n"
)


def exits_when(condition: str) -> Dict[str, JsonValue]:
    """Return a rule on ``.txt`` files that fails when ``condition`` holds in the folder it runs in."""
    code = f"import os, pathlib, sys\nprint(os.getcwd())\nsys.exit(1 if {condition} else 0)"
    return {"name": "probe", "match": r"\.txt$", "run": [sys.executable, "-c", code]}


def no_slot_env(**extra: str) -> Dict[str, str]:
    """Return the environment of a hook that runs under no heavy-work slot, as Claude Code starts it."""
    env = {key: value for key, value in os.environ.items() if key not in (HELD_ENV, SLOTS_ENV)}
    env.update(extra)
    return env


class TestCheckTouchedWorktree:
    def test_the_checks_run_in_the_worker_s_worktree_and_no_clean_tree_is_made(self, tmp_path: Path) -> None:
        seen = tmp_path / "cwd.txt"
        code = f"import os, pathlib\npathlib.Path({str(seen)!r}).write_text(os.getcwd(), encoding='utf-8')"
        rule: Dict[str, JsonValue] = {"name": "where", "match": r"\.txt$", "run": [sys.executable, "-c", code]}
        main = make_repo(tmp_path, catalogue_text([rule]))
        worker = add_worktree(main, tmp_path)
        write(worker, {"a.txt": "a\n"})
        result = run_hook(worker)
        assert result.returncode == 0, result.stderr
        assert Path(seen.read_text(encoding="utf-8")).resolve() == worker.resolve()
        assert not (tmp_path / ".main-erp-checks").exists()

    def test_the_worktree_holds_the_ticket_s_earlier_waves_and_the_worker_s_files(self, tmp_path: Path) -> None:
        rule = exits_when("not (pathlib.Path('earlier.txt').is_file() and pathlib.Path('mine.txt').is_file())")
        main = make_repo(tmp_path, catalogue_text([rule]))
        worker = start_ticket_worker(main, tmp_path, {"earlier.txt": "wave 1\n"})
        write(worker, {"mine.txt": "mine\n"})
        result = run_hook(worker)
        assert result.returncode == 0, result.stderr

    def test_a_failure_names_the_worker_s_folder(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path, catalogue_text([exits_when("True")]))
        worker = add_worktree(main, tmp_path)
        write(worker, {"a.txt": "a\n"})
        result = run_hook(worker)
        assert result.returncode == 2
        assert str(worker) in result.stderr
        assert ".main-erp-checks" not in result.stderr

    def test_the_checks_hold_a_heavy_work_slot_while_they_run(self, tmp_path: Path) -> None:
        slot = tmp_path / "main" / ".git" / "erp" / "locks" / "heavy" / "slot-1.lock"
        probe = [sys.executable, "-c", SLOT_HELD, str(slot)]
        rule: Dict[str, JsonValue] = {"name": "slot", "match": r"\.txt$", "run": list(probe)}
        main = make_repo(tmp_path, catalogue_text([rule]))
        worker = add_worktree(main, tmp_path)
        write(worker, {"a.txt": "a\n"})
        result = run_hook(worker, env=no_slot_env(**{SLOTS_ENV: "1"}))
        assert result.returncode == 0, result.stderr
