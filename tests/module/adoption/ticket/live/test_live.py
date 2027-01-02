from __future__ import annotations

# Standard library imports
import os
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import ClassVar, Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.model.engine.orchestrator.run.journal.event.enums import JournalEventKind
from hscaffold.model.module.adoption.ticket.enums import CarrySource
from hscaffold.module.adoption.ticket.live.live import LiveRunProbe


class TestLiveRunProbe:
    NOW: ClassVar[datetime] = datetime(2027, 1, 1, 12, 0, tzinfo=UTC)
    TASKS: ClassVar[List[Dict[str, JsonValue]]] = [{"id": "K01", "title": "One", "brief": "Build K01."}]

    def _probe(self, git_dir: Path, source: CarrySource = CarrySource.BOOTSTRAP) -> LiveRunProbe:
        return LiveRunProbe(git_dir, source, clock=lambda: self.NOW)

    def _state_file(self, git_dir: Path, age: timedelta, ticket: str = "T1.01", name: str = "state.json") -> Path:
        path = git_dir / "erp" / ticket / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("{}", encoding="utf-8")
        seconds = (self.NOW - age).timestamp()
        os.utime(path, (seconds, seconds))
        return path

    def _journal(self, git_dir: Path, kinds: List[JournalEventKind], ticket: str = "T1.01") -> JournalRecorder:
        recorder = JournalRecorder(git_dir, ticket, clock=lambda: self.NOW)
        recorder.begin(["src"], self.TASKS)
        for kind in kinds:
            recorder.record_event(kind)
        return recorder

    @pytest.mark.parametrize(
        ("age", "live"),
        [
            (timedelta(minutes=5), True),
            (timedelta(seconds=1199), True),
            (timedelta(seconds=1200), False),
            (timedelta(minutes=30), False),
        ],
    )
    def test_a_run_state_is_live_while_it_changed_recently(self, tmp_path: Path, age: timedelta, live: bool) -> None:
        self._state_file(tmp_path, age)
        assert len(self._probe(tmp_path).live(["T1.01"])) == int(live)

    @pytest.mark.parametrize("source", list(CarrySource))
    def test_a_live_run_names_its_ticket_folder_and_newest_change(self, tmp_path: Path, source: CarrySource) -> None:
        self._state_file(tmp_path, timedelta(minutes=30))
        self._state_file(tmp_path, timedelta(minutes=5), name="integrated.patch")
        runs = self._probe(tmp_path, source).live(["T1.01"])
        assert len(runs) == 1
        assert runs[0].ticket == "T1.01"
        assert runs[0].source == source
        assert runs[0].run == (tmp_path / "erp" / "T1.01").as_posix()
        assert runs[0].changed == self.NOW - timedelta(minutes=5)
        assert runs[0].changed.utcoffset() == timedelta(0)

    def test_only_the_live_tickets_are_listed_in_ticket_order(self, tmp_path: Path) -> None:
        self._state_file(tmp_path, timedelta(minutes=5), ticket="T1.01")
        self._state_file(tmp_path, timedelta(minutes=30), ticket="T1.02")
        self._state_file(tmp_path, timedelta(minutes=1), ticket="T1.03")
        runs = self._probe(tmp_path).live(["T1.01", "T1.02", "T1.03", "T1.04"])
        assert [run.ticket for run in runs] == ["T1.01", "T1.03"]

    @pytest.mark.parametrize(
        ("kinds", "live"),
        [
            ([JournalEventKind.LAUNCH], True),
            ([JournalEventKind.LAUNCH, JournalEventKind.START], True),
            ([JournalEventKind.START, JournalEventKind.STOP], False),
            ([JournalEventKind.START, JournalEventKind.END], False),
            ([], False),
        ],
    )
    def test_an_engine_journal_is_live_by_its_last_event(
        self, tmp_path: Path, kinds: List[JournalEventKind], live: bool
    ) -> None:
        self._journal(tmp_path, kinds)
        runs = self._probe(tmp_path).live(["T1.01"])
        assert [run.ticket for run in runs] == (["T1.01"] if live else [])

    def test_an_unreadable_journal_counts_as_live(self, tmp_path: Path) -> None:
        recorder = self._journal(tmp_path, [JournalEventKind.END])
        recorder.location().write_text("{not json", encoding="utf-8")
        assert [run.ticket for run in self._probe(tmp_path).live(["T1.01"])] == ["T1.01"]

    def test_there_is_no_live_run_without_any_state(self, tmp_path: Path) -> None:
        assert self._probe(tmp_path).live(["T1.01"]) == []

    def test_the_clock_is_the_current_time_unless_one_is_given(self, tmp_path: Path) -> None:
        path = tmp_path / "erp" / "T1.01" / "state.json"
        path.parent.mkdir(parents=True)
        path.write_text("{}", encoding="utf-8")
        probe = LiveRunProbe(tmp_path, CarrySource.BOOTSTRAP)
        assert [run.ticket for run in probe.live(["T1.01"])] == ["T1.01"]
