from __future__ import annotations

# Standard library imports
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from tests.harness.progress.report.helpers import RUN_ID, a_repository, a_ticket_run, started
from tests.harness.progress.test_progress import main_checkout

REPOSITORY = Path(__file__).resolve().parents[3]
SCRIPT = REPOSITORY / ".claude" / "scripts" / "reports" / "progress.py"
STOP_USAGE = "usage: progress.py stop --run <run id> [--reason <text>]"
REASON = "person stopped it"


def stop(*arguments: str) -> subprocess.CompletedProcess[str]:
    command: List[str] = [sys.executable, str(SCRIPT), "stop", *arguments]
    return subprocess.run(command, capture_output=True, text=True, env=dict(os.environ), check=False)


def a_run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    a_repository(tmp_path, monkeypatch)
    return a_ticket_run(tmp_path / "config", main_checkout(), [started("k1", "probe", "Gate")])


class TestProgressStop:
    def test_stop_without_a_run_prints_the_usage_and_exits_2(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        a_run(tmp_path, monkeypatch)
        result = stop()
        assert result.returncode == 2
        assert STOP_USAGE in result.stderr

    def test_stop_of_an_unknown_run_prints_the_warning_and_exits_1(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        a_run(tmp_path, monkeypatch)
        result = stop("--run", "wf_unknown")
        assert result.returncode == 1
        assert "⚠️ No workflow run wf_unknown found for this project." in result.stdout

    def test_stop_records_the_stop_in_the_journal(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        run = a_run(tmp_path, monkeypatch)
        result = stop("--run", RUN_ID, "--reason", REASON)
        assert result.returncode == 0, result.stdout + result.stderr
        assert f"recorded the stop of run {RUN_ID}" in result.stdout
        last = json.loads((run / "journal.jsonl").read_text(encoding="utf-8").splitlines()[-1])
        assert last["type"] == "stopped-by-hand"
        assert last["reason"] == REASON

    def test_stop_again_says_already_recorded_and_adds_nothing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        run = a_run(tmp_path, monkeypatch)
        stop("--run", RUN_ID, "--reason", REASON)
        before = (run / "journal.jsonl").read_bytes()
        result = stop("--run", RUN_ID, "--reason", REASON)
        assert result.returncode == 0, result.stdout + result.stderr
        assert "already recorded" in result.stdout
        assert (run / "journal.jsonl").read_bytes() == before
