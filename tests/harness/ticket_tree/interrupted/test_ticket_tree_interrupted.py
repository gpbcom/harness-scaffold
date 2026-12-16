from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

from tests.harness.ticket_tree.helpers import (
    TICKET,
    environment,
    git,
    make_repo,
    run,
    run_json,
    script_path,
    state_path,
    worker_writes,
)

IMPORTERS = "backend/models/importers.yaml"
CODE = "backend/shared/mine/src/erp_mine/mine.py"
OTHER_CODE = "backend/shared/mine/src/erp_mine/other.py"
STARTED = "writer-started"
# A stand-in for the slow part of an integration, the derived files: it says that it started, then never ends while
# the file ``hang`` is beside the checkout.
WRITER = f"""#!{sys.executable}
import pathlib, sys, time
root = pathlib.Path(sys.argv[sys.argv.index("--root") + 1])
(root.parent / "{STARTED}").write_text("", encoding="utf-8")
while (root.parent / "hang").exists():
    time.sleep(0.05)
(root / "{IMPORTERS}").write_text("modules:\\n  # written again\\n", encoding="utf-8")
"""


class TestTicketTreeInterrupted:
    """TKT-11: an integration cut off while the derived files are written again lost nothing, and is run again as it is.

    A T4.14 runner set no timeout: its integration was cut off while a graph was redrawn, with K08 applied and recorded
    nowhere, and integrating K08 again refused with "No hand-off for K08".
    """

    def checkout(self, tmp_path: Path) -> Path:
        main = make_repo(tmp_path)
        texts = {
            ".github/scripts/models/importers.py": WRITER,
            "backend/models/src/erp_models/__init__.py": "",
            IMPORTERS: "modules:\n",
        }
        for relative, text in texts.items():
            (main / relative).parent.mkdir(parents=True, exist_ok=True)
            (main / relative).write_text(text, encoding="utf-8")
        git(main, "add", "-A", "--", ".github", "backend")
        git(main, "commit", "-q", "-m", "models")
        assert run(main, "prepare").returncode == 0
        worker_writes(main, "w1", "K01", {CODE: "MINE = 1\n"})
        return main

    def cut_off(self, main: Path, *tasks: str) -> None:
        (main.parent / "hang").write_text("", encoding="utf-8")
        args = [part for task in tasks for part in ("--task", task)]
        running = subprocess.Popen(
            [sys.executable, str(script_path()), "integrate", *args, "--ticket", TICKET],
            cwd=main,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            env=environment(),
            start_new_session=True,
        )
        limit = time.monotonic() + 60
        while not (main.parent / STARTED).exists():
            assert running.poll() is None, "the integration ended before its derived files"
            assert time.monotonic() < limit, "the integration never reached its derived files"
            time.sleep(0.05)
        os.killpg(running.pid, signal.SIGKILL)
        running.wait(timeout=30)
        (main.parent / "hang").unlink()

    def test_a_task_applied_before_the_cut_is_recorded_with_its_files_and_its_tree(self, tmp_path: Path) -> None:
        main = self.checkout(tmp_path)
        self.cut_off(main, "K01")
        status = run_json(main, "status")
        assert status["integrated"] == ["K01"]
        assert isinstance(status["paths"], list)
        assert CODE in status["paths"]
        assert git(main, "show", f"{status['tree']}:{CODE}") == "MINE = 1"

    def test_the_same_integration_run_again_ends_and_writes_the_derived_files(self, tmp_path: Path) -> None:
        main = self.checkout(tmp_path)
        self.cut_off(main, "K01")
        result = run_json(main, "integrate", "--task", "K01")
        assert result["integrated"] == ["K01"]
        assert result["derived"] == [IMPORTERS]
        assert "written again" in (main / IMPORTERS).read_text(encoding="utf-8")
        assert run_json(main, "status")["integrated"] == ["K01"]
        assert "unrefreshed" not in json.loads(state_path(main, TICKET).read_text(encoding="utf-8"))

    def test_the_next_wave_writes_the_derived_files_the_cut_left(self, tmp_path: Path) -> None:
        main = self.checkout(tmp_path)
        self.cut_off(main, "K01")
        worker_writes(main, "w2", "K02", {"b.txt": "b\n"})
        result = run_json(main, "integrate", "--task", "K02")
        assert result["integrated"] == ["K02"]
        assert result["derived"] == [IMPORTERS]
        assert run_json(main, "status")["integrated"] == ["K01", "K02"]

    def test_a_new_hand_off_of_a_task_already_applied_is_still_applied(self, tmp_path: Path) -> None:
        main = self.checkout(tmp_path)
        self.cut_off(main, "K01")
        worker_writes(main, "w2", "K01", {OTHER_CODE: "OTHER = 1\n"})
        assert run_json(main, "integrate", "--task", "K01")["integrated"] == ["K01"]
        assert (main / OTHER_CODE).is_file()

    def test_a_task_integrated_to_the_end_without_a_new_hand_off_is_still_refused(self, tmp_path: Path) -> None:
        main = self.checkout(tmp_path)
        run_json(main, "integrate", "--task", "K01")
        again = run(main, "integrate", "--task", "K01")
        assert again.returncode != 0
        assert "No hand-off for K01" in again.stderr

    def test_resolved_speaks_of_the_first_task_only_and_the_next_one_is_applied(self, tmp_path: Path) -> None:
        main = self.checkout(tmp_path)
        worker_writes(main, "w2", "K02", {"b.txt": "b\n"})
        (main / CODE).parent.mkdir(parents=True, exist_ok=True)
        (main / CODE).write_text("MINE = 2\n", encoding="utf-8")
        result = run_json(main, "integrate", "--task", "K01", "--task", "K02", "--resolved")
        assert result["integrated"] == ["K01", "K02"]
        assert (main / CODE).read_text(encoding="utf-8") == "MINE = 2\n"
        assert (main / "b.txt").read_text(encoding="utf-8") == "b\n"
