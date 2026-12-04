from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.reports.progress.live.run_reader import RunReader
from bootstrap_harness.reports.progress.report.sections.runs_section import RunsSection
from tests.harness.progress.report.helpers import (
    a_repository,
    a_ticket_run,
    gate_done_verify_running,
    returned,
    running_ticket,
    started,
)
from tests.harness.tickets.helpers import a_session


def section_text(main: Path, config: Path) -> str:
    section = RunsSection()
    return "\n".join(section.lines(main, section.live_runs(main, None)))


class TestRunsSection:
    def test_a_rerun_whose_plan_is_integrated_counts_its_waves_done(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = a_repository(tmp_path, monkeypatch)
        running_ticket(main, ["K01", "K02"], ["K01", "K02"])
        a_ticket_run(tmp_path / "config", main, gate_done_verify_running())
        text = section_text(main, tmp_path / "config")
        assert "📶 Steps 🟦🟦🟦🟦🟦▫️▫️▫️▫️▫️ 50% · 2/5 done, now Verify" in text
        assert "🧩 Tasks 🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩 100% · 2/2 plan tasks integrated" in text

    def test_a_fix_task_integrated_does_not_fill_the_tasks_bar(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = a_repository(tmp_path, monkeypatch)
        running_ticket(main, ["K01", "K02"], ["K01", "FIX-tests/test_a.py"])
        a_ticket_run(tmp_path / "config", main, gate_done_verify_running())
        text = section_text(main, tmp_path / "config")
        assert "🧩 Tasks 🟦🟦🟦🟦🟦▫️▫️▫️▫️▫️ 50% · 1/2 plan tasks integrated" in text
        assert "⬜ Waves" in text

    def test_every_agent_is_a_row_and_a_blocked_one_says_why(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = a_repository(tmp_path, monkeypatch)
        running_ticket(main, ["K01"], [])
        blocked = {"status": "blocked", "blocked_by": [{"file": "tests/test_a.py", "problem": "imports a.b"}]}
        events = [started("a1", "K01 implementer", "Waves"), returned("a1", blocked), started("a2", "K02", "Waves")]
        a_ticket_run(tmp_path / "config", main, events)
        text = section_text(main, tmp_path / "config")
        assert "| ⛔ | T9.01 K01 implementer | 🟢 haiku |" in text
        assert "⛔ blocked by tests/test_a.py: imports a.b" in text
        assert "| 🔄 | T9.01 K02 |" in text
        assert "💰 Tokens by model:" in text

    @pytest.mark.parametrize(
        ("events", "age_s"),
        [
            ([*gate_done_verify_running(), {"type": "killed"}], 0),
            (gate_done_verify_running(), 30 * 60),
        ],
        ids=["stopped on purpose", "silent for 30 minutes"],
    )
    def test_a_run_stopped_or_silent_is_not_live(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, events: list, age_s: float
    ) -> None:
        main = a_repository(tmp_path, monkeypatch)
        a_ticket_run(tmp_path / "config", main, events, age_s)
        assert "no workflow run is live" in section_text(main, tmp_path / "config")

    @pytest.mark.parametrize("alive", [True, False], ids=["its session runs", "its session exited"])
    def test_a_run_is_live_only_while_its_session_runs(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, alive: bool
    ) -> None:
        main = a_repository(tmp_path, monkeypatch)
        running_ticket(main, ["K01"], [])
        a_ticket_run(tmp_path / "config", main, gate_done_verify_running())
        a_session(tmp_path / "config", "session", alive)
        text = section_text(main, tmp_path / "config")
        assert ("| 🔄 | T9.01 verifier |" in text) is alive
        assert ("no workflow run is live" in text) is not alive

    def test_a_followed_run_whose_session_exited_shows_it_stopped(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = a_repository(tmp_path, monkeypatch)
        run = a_ticket_run(tmp_path / "config", main, gate_done_verify_running())
        a_session(tmp_path / "config", "session", alive=False)
        live = RunReader().read(run)
        assert live.ended == RunReader.SESSION_EXITED
        assert live.failed
        assert [agent.state for agent in live.agents] == ["✅", "❌"]
