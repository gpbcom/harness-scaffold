from __future__ import annotations

# Standard library imports
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from tests.harness.progress.report.helpers import RUN_ID, a_repository, a_ticket_run, returned, started
from tests.harness.progress.test_progress import main_checkout
from tests.harness.throttle.helpers import a_session, alive, kill_holders, pid_of, throttle_env

REPOSITORY = Path(__file__).resolve().parents[3]
SCRIPT = REPOSITORY / ".claude" / "scripts" / "reports" / "progress.py"
STOP_USAGE = "usage: progress.py stop --run <run id> [--reason <text>]"
REASON = "person stopped it"


def stop(*arguments: str) -> subprocess.CompletedProcess[str]:
    command: List[str] = [sys.executable, str(SCRIPT), "stop", *arguments]
    env = {**os.environ, "HS_HARNESS_LOG_LEVEL": "INFO"}
    return subprocess.run(command, capture_output=True, text=True, env=env, check=False)


def a_run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, events: Optional[List[JsonTypes.Object]] = None) -> Path:
    a_repository(tmp_path, monkeypatch)
    monkeypatch.setenv("HS_THROTTLE_DIR", str(tmp_path / "throttle" / "state"))
    journal = events or [started("k1", "probe", "Gate")]
    return a_ticket_run(tmp_path / "config", main_checkout(), journal)


def holders_of(tmp_path: Path, agent_ids: List[str]) -> Dict[str, subprocess.Popen[str]]:
    env = throttle_env(tmp_path / "throttle", max_running=4)
    return {agent_id: a_session(env, agent_id) for agent_id in agent_ids}


def gone(pid: int, within_s: float = 10) -> bool:
    deadline = time.monotonic() + within_s
    while time.monotonic() < deadline:
        if not alive(pid):
            return True
        time.sleep(0.05)
    return False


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

    def test_stop_gives_back_the_throttle_slots_of_the_run_s_unfinished_agents_only(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        events = [
            started("k1", "gate runner", "Gate", "a1"),
            returned("k1", {"status": "done"}),
            started("k2", "implementer K01", "Waves", "a2"),
            started("k3", "implementer K02", "Waves", "a3"),
        ]
        a_run(tmp_path, monkeypatch, events)
        sessions = holders_of(tmp_path, ["a2", "a3", "other-run-agent"])
        try:
            pids = {agent_id: pid_of(tmp_path / "throttle", agent_id) for agent_id in sessions}
            assert all(pids.values()), pids
            result = stop("--run", RUN_ID, "--reason", REASON)
            assert result.returncode == 0, result.stdout + result.stderr
            assert gone(int(pids["a2"] or 0)), "the slot of the unfinished agent a2 is still held"
            assert gone(int(pids["a3"] or 0)), "the slot of the unfinished agent a3 is still held"
            assert alive(int(pids["other-run-agent"] or 0))
            assert "Released 2 running slots of the agents of run" in result.stderr
            again = stop("--run", RUN_ID, "--reason", REASON)
            assert again.returncode == 0, again.stdout + again.stderr
            assert "already recorded" in again.stdout
            assert "Released 0 running slots of the agents of run" in again.stderr
            assert alive(int(pids["other-run-agent"] or 0))
        finally:
            for session in sessions.values():
                session.kill()
                session.wait()
            kill_holders(tmp_path / "throttle")

    def test_stop_without_any_throttle_state_releases_nothing_and_succeeds(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        a_run(tmp_path, monkeypatch, [started("k2", "implementer K01", "Waves", "a2")])
        result = stop("--run", RUN_ID)
        assert result.returncode == 0, result.stdout + result.stderr
        assert f"recorded the stop of run {RUN_ID}" in result.stdout
        assert "Released 0 running slots of the agents of run" in result.stderr
