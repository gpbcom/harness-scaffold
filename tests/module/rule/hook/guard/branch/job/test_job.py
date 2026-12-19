from __future__ import annotations

import asyncio
import logging
import sys
import time
from pathlib import Path
from typing import List

import pytest

from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.module.rule.hook.guard.branch.job.job import BranchSyncJob

SCRIPT = (
    "import pathlib, sys, time\n"
    "print('child-stdout-text')\n"
    "print('child-stderr-text', file=sys.stderr)\n"
    "gate = pathlib.Path(sys.argv[1])\n"
    "deadline = time.monotonic() + 60\n"
    "while not gate.exists() and time.monotonic() < deadline:\n"
    "    time.sleep(0.05)\n"
    "pathlib.Path('synced.marker').write_text('done', encoding='utf-8')\n"
)


def a_command(root: Path) -> List[str]:
    script = root / "sync.py"
    script.write_text(SCRIPT, encoding="utf-8")
    return [sys.executable, str(script), str(root / "gate")]


def wait_for(path: Path, limit_s: float = 30.0) -> bool:
    deadline = time.monotonic() + limit_s
    while time.monotonic() < deadline:
        if path.exists():
            return True
        time.sleep(0.05)
    return path.exists()


class TestBranchSyncJob:
    def test_the_job_is_an_async_runnable_not_yet_started(self, tmp_path: Path) -> None:
        job = BranchSyncJob(a_command(tmp_path), tmp_path)

        assert isinstance(job, AsyncRunnable)
        assert job.started is False

    def test_initialize_checks_and_starts_nothing(self, tmp_path: Path) -> None:
        job = BranchSyncJob(a_command(tmp_path), tmp_path)

        asyncio.run(job.initialize())

        assert job.started is False

    def test_execute_starts_the_command_in_the_folder_and_does_not_wait(self, tmp_path: Path) -> None:
        job = BranchSyncJob(a_command(tmp_path), tmp_path)

        asyncio.run(job.execute())

        assert job.started is True
        assert not (tmp_path / "synced.marker").exists()
        (tmp_path / "gate").write_text("go", encoding="utf-8")
        assert wait_for(tmp_path / "synced.marker")

    def test_close_never_stops_the_child(self, tmp_path: Path) -> None:
        job = BranchSyncJob(a_command(tmp_path), tmp_path)
        asyncio.run(job.execute())

        asyncio.run(job.close())
        (tmp_path / "gate").write_text("go", encoding="utf-8")

        assert wait_for(tmp_path / "synced.marker")

    def test_close_is_safe_before_any_initialize(self, tmp_path: Path) -> None:
        job = BranchSyncJob(a_command(tmp_path), tmp_path)

        asyncio.run(job.close())

        assert job.started is False

    def test_the_child_output_reaches_neither_stdout_nor_stderr(
        self, tmp_path: Path, capfd: pytest.CaptureFixture[str]
    ) -> None:
        (tmp_path / "gate").write_text("go", encoding="utf-8")
        asyncio.run(BranchSyncJob(a_command(tmp_path), tmp_path).execute())
        assert wait_for(tmp_path / "synced.marker")

        captured = capfd.readouterr()
        assert "child-stdout-text" not in captured.out + captured.err
        assert "child-stderr-text" not in captured.out + captured.err

    def test_a_command_that_cannot_start_is_a_warning_with_its_type_name_and_leaves_started_false(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        job = BranchSyncJob([str(tmp_path / "no-such-program")], tmp_path)

        with caplog.at_level(logging.DEBUG):
            asyncio.run(job.execute())

        warnings = [record.getMessage() for record in caplog.records if record.levelno == logging.WARNING]
        assert job.started is False
        assert len(warnings) == 1
        assert "FileNotFoundError" in warnings[0]
