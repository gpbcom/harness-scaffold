from __future__ import annotations

# Standard library imports
import time
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from tests.harness.progress.live.helpers import a_row, a_state_run, a_tool_result, a_tool_use
from tests.harness.progress.report.helpers import RUN_ID, a_repository, started
from tests.harness.progress.watch.watch_probe import WatchProbe

MIN = 60
EVERY_S = WatchProbe.STALL_S + MIN
HEADER = "# 📋 "
STALLED = "⚠️ No progress for 5 min: the workflow may be stalled or waiting for an approval."
GOES_ON = "but the run is still working (T9.01 verifier): the watch goes on."


def a_verifier_run(tmp_path: Path, main: Path, rows: List[JsonTypes.Object]) -> Path:
    events = [started("a1", "verifier", "Verify")]
    return a_state_run(tmp_path / "config", main, events, {"a1": rows}, age_s=WatchProbe.STALL_S + MIN)


def watch(main: Path, run: Path) -> int:
    probe = WatchProbe(main, run / "journal.jsonl", end_after=3)
    return probe.handle(["watch", "--every", str(EVERY_S), "--run", RUN_ID])


class TestProgressWatch:
    def test_a_quiet_journal_while_an_agent_is_inside_a_long_call_is_no_stall(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        main = a_repository(tmp_path, monkeypatch)
        call = a_row(time.time() - EVERY_S, "m1", [a_tool_use("t1", "Bash", 60 * MIN * 1000)])
        code = watch(main, a_verifier_run(tmp_path, main, [call]))
        out = capsys.readouterr().out
        assert code == 0, out
        assert STALLED not in out
        assert out.count(HEADER) == 4
        assert out.count(GOES_ON) == 2
        assert "⏳ Bash call running for" in out

    def test_a_quiet_journal_with_no_agent_working_still_stalls(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        main = a_repository(tmp_path, monkeypatch)
        now = time.time()
        rows = [
            a_row(now - 30 * MIN, "m1", [a_tool_use("t1", "Bash", 60 * MIN * 1000)]),
            a_row(now - 25 * MIN, "m2", [a_tool_result("t1")]),
        ]
        code = watch(main, a_verifier_run(tmp_path, main, rows))
        out = capsys.readouterr().out
        assert code == 1, out
        assert STALLED in out
        assert GOES_ON not in out
        assert out.count(HEADER) == 2
        assert "🔇 silent for" in out
