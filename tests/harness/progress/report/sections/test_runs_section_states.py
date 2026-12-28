from __future__ import annotations

# Standard library imports
import json
import time
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.reports.progress.live.run_journal import RunJournal
from bootstrap_harness.reports.progress.live.run_reader import RunReader
from bootstrap_harness.reports.progress.live.turn_limits import TurnLimits
from bootstrap_harness.reports.progress.report.sections.runs_section import RunsSection
from tests.harness.progress.live.helpers import a_row, a_state_run, a_tool_result, a_tool_use, agent_limits
from tests.harness.progress.report.helpers import TICKET, a_repository, returned, running_ticket, started
from tests.harness.tickets.helpers import APPROVED

AGENTS_LINE = "- 👥 Agents: ✅ 1 done · 🔄 1 working · ⛔ 0 blocked"


def blocked_by(path: str) -> JsonTypes.Object:
    return {"status": "blocked", "blocked_by": [{"file": path, "problem": "needs it"}]}


def a_plan(main: Path) -> None:
    tasks = [
        {"id": "K01", "title": "K01", "agent": "implementer", "depends_on": [], "files": ["src/a.py"]},
        {"id": "K02", "title": "K02", "agent": "implementer", "depends_on": [], "files": ["src/b.py"]},
    ]
    plan = main / "docs" / "tickets" / TICKET / "PLAN.md"
    plan.write_text(f"# {TICKET}: Plan\n\n{APPROVED}\n\n```json\n{json.dumps(tasks)}\n```\n", encoding="utf-8")


class TestRunsSectionStates:
    def setup_method(self) -> None:
        self.now = time.time()

    def text(self, main: Path, base: Path, limits: Optional[Dict[str, int]] = None) -> str:
        section = RunsSection(
            runs=RunReader(limits=TurnLimits(agent_limits(base, limits or {})), clock=lambda: self.now)
        )
        return "\n".join(section.lines(main, section.live_runs(main, None)))

    def run(
        self,
        base: Path,
        main: Path,
        events: List[JsonTypes.Object],
        transcripts: Optional[Dict[str, List[JsonTypes.Object]]] = None,
        agent_types: Optional[Dict[str, str]] = None,
        age_s: float = 0,
    ) -> Path:
        return a_state_run(base / "config", main, events, transcripts or {}, agent_types, age_s)

    def test_a_run_waiting_on_a_long_call_is_live(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        main = a_repository(tmp_path, monkeypatch)
        running_ticket(main, ["K01"], [])
        call = a_row(self.now - 1800, "m1", [a_tool_use("t1", "Bash", 45 * 60 * 1000)])
        self.run(tmp_path, main, [started("a1", "K01", "Waves")], {"a1": [call]}, age_s=1800)
        assert "### ⏳" in self.text(main, tmp_path)

    def test_the_same_run_without_the_pending_call_is_not_live(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = a_repository(tmp_path, monkeypatch)
        running_ticket(main, ["K01"], [])
        rows = [
            a_row(self.now - 1800, "m1", [a_tool_use("t1", "Bash", 45 * 60 * 1000)]),
            a_row(self.now - 1790, "m2", [a_tool_result("t1")]),
        ]
        self.run(tmp_path, main, [started("a1", "K01", "Waves")], {"a1": rows}, age_s=1800)
        assert "no workflow run is live" in self.text(main, tmp_path)

    def test_a_run_stopped_by_hand_is_listed_as_stopped(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        main = a_repository(tmp_path, monkeypatch)
        running_ticket(main, ["K01"], [])
        events = [started("a1", "K01", "Waves"), {"type": "stopped-by-hand"}]
        self.run(tmp_path, main, events, {"a1": [a_row(self.now - 5, "m1")]})
        text = self.text(main, tmp_path)
        assert "### ⏹️" in text
        assert "ended: stopped by hand: stopped by the person" in text
        assert "| ⏹️ |" in text
        assert "· ⏹️ 1 stopped" in text

    def test_a_run_resumed_after_a_hand_stop_is_listed_as_running(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = a_repository(tmp_path, monkeypatch)
        running_ticket(main, ["K01"], [])
        events = [started("a1", "K01", "Waves"), {"type": "stopped-by-hand"}, started("a1", "K01", "Waves")]
        self.run(tmp_path, main, events, {"a1": [a_row(self.now - 5, "m1")]})
        text = self.text(main, tmp_path)
        assert "### ⏳" in text
        assert "### ⏹️" not in text
        assert "stopped by hand" not in text
        assert "| ⏹️ |" not in text
        assert "· 🔄 1 working" in text
        assert text.count("| T9.01 K01 |") == 1

    def test_a_run_recorded_as_stopped_shows_its_reason_and_no_agent_working(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = a_repository(tmp_path, monkeypatch)
        running_ticket(main, ["K01", "K02"], [])
        events = [
            started("g1", "gate runner", "Gate"),
            returned("g1", {"status": "done"}),
            started("a1", "K01", "Waves"),
            started("a2", "K02", "Waves"),
        ]
        call = a_row(self.now - 30, "m1", [a_tool_use("t1", "Bash", 10 * 60 * 1000)])
        rows = {"g1": [a_row(self.now - 60, "m0")], "a1": [call], "a2": [a_row(self.now - 5, "m2")]}
        run = self.run(tmp_path, main, events, rows)
        assert RunJournal().record_stop(run, "K01 improvised an interface nobody approved")
        text = self.text(main, tmp_path)
        assert "### ⏹️" in text
        assert "### ⏳" not in text
        assert "ended: stopped by hand: K01 improvised an interface nobody approved" in text
        assert "· 🔄 0 working" in text
        assert "· ⏹️ 2 stopped" in text
        assert "| 🔄 |" not in text
        assert "call running for" not in text
        assert "✅ Gate ▸ ⏹️ Waves ▸ ⬜ Verify" in text
        assert "1/5 done" in text

    def test_one_failed_agent_marks_the_agent_and_never_the_run(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = a_repository(tmp_path, monkeypatch)
        running_ticket(main, ["K01", "K02"], [])
        events = [started("a1", "K01", "Waves"), started("a2", "K02", "Waves"), {"type": "error", "key": "a1"}]
        rows = {"a1": [a_row(self.now - 5, "m1")], "a2": [a_row(self.now - 5, "m2")]}
        self.run(tmp_path, main, events, rows)
        text = self.text(main, tmp_path)
        assert "### ⏳" in text
        assert "### ❌" not in text
        assert "| ❌ |" in text
        assert "· ❌ 1 failed" in text

    def test_one_agent_returning_failed_marks_the_agent_and_never_the_run(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = a_repository(tmp_path, monkeypatch)
        running_ticket(main, ["K01", "K02"], [])
        events = [
            started("a1", "K01", "Waves"),
            started("a2", "K02", "Waves"),
            returned("a1", {"status": "failed", "note": "ended without its result twice"}),
        ]
        rows = {"a1": [a_row(self.now - 5, "m1")], "a2": [a_row(self.now - 5, "m2")]}
        self.run(tmp_path, main, events, rows)
        text = self.text(main, tmp_path)
        assert "### ⏳" in text
        assert "### ❌" not in text
        assert "| ❌ |" in text
        assert "❌ failed: ended without its result twice" in text
        assert "· ❌ 1 failed" in text

    def test_agents_that_block_each_other_are_deadlocked(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        main = a_repository(tmp_path, monkeypatch)
        running_ticket(main, ["K01", "K02"], [])
        a_plan(main)
        events = [
            started("a1", "K01", "Waves"),
            started("a2", "K02", "Waves"),
            returned("a1", blocked_by("src/b.py")),
            returned("a2", blocked_by("src/a.py")),
        ]
        self.run(tmp_path, main, events, {"a1": [a_row(self.now - 5, "m1")], "a2": [a_row(self.now - 5, "m2")]})
        text = self.text(main, tmp_path)
        assert "| 🪢 | T9.01 K01" in text
        assert "| 🪢 | T9.01 K02" in text
        assert "🪢 deadlocked with K02" in text
        assert "· 🪢 2 deadlocked" in text
        assert "⛔ 0 blocked" in text

    def test_a_one_way_block_stays_blocked(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        main = a_repository(tmp_path, monkeypatch)
        running_ticket(main, ["K01", "K02"], [])
        a_plan(main)
        events = [
            started("a1", "K01", "Waves"),
            started("a2", "K02", "Waves"),
            returned("a1", blocked_by("src/b.py")),
        ]
        self.run(tmp_path, main, events, {"a1": [a_row(self.now - 5, "m1")], "a2": [a_row(self.now - 5, "m2")]})
        text = self.text(main, tmp_path)
        assert "| ⛔ | T9.01 K01" in text
        assert "🪢" not in text

    def test_an_agent_at_its_turn_limit_is_capped(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        main = a_repository(tmp_path, monkeypatch)
        running_ticket(main, ["K01"], [])
        rows = [a_row(self.now - 20, "m1"), a_row(self.now - 10, "m2")]
        self.run(tmp_path, main, [started("a1", "K01", "Waves")], {"a1": rows}, {"a1": "implementer"})
        assert "· 🧢 1 capped" in self.text(main, tmp_path, {"implementer": 2})

    def test_an_agent_that_has_not_written_for_long_is_silent(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = a_repository(tmp_path, monkeypatch)
        running_ticket(main, ["K01", "K02"], [])
        events = [started("a1", "K01", "Waves"), started("a2", "K02", "Waves")]
        rows = {"a1": [a_row(self.now - 3000, "m1")], "a2": [a_row(self.now - 5, "m2")]}
        self.run(tmp_path, main, events, rows)
        assert "· 🔇 1 silent" in self.text(main, tmp_path)

    def test_a_run_with_none_of_the_new_states_is_unchanged(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = a_repository(tmp_path, monkeypatch)
        running_ticket(main, ["K01", "K02"], [])
        events = [started("a1", "K01", "Waves"), returned("a1", {"status": "done"}), started("a2", "K02", "Waves")]
        self.run(tmp_path, main, events, {"a1": [a_row(self.now - 5, "m1")], "a2": [a_row(self.now - 5, "m2")]})
        text = self.text(main, tmp_path)
        assert AGENTS_LINE in text.splitlines()
        for icon in ("🪢", "🧢", "🔇", "⏹️"):
            assert icon not in text
