from __future__ import annotations

# Standard library imports
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Callable, ClassVar, Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from tests.module.ticket.run.helpers import a_task


class TestJournalRecorderAdoption:
    TICKET: ClassVar[str] = "T9.99"
    OWN_FILES: ClassVar[List[str]] = ["src/k01.py", "src/k02.py"]

    def _plan(self) -> List[Dict[str, JsonValue]]:
        return [a_task(task_id).model_dump(mode="json", by_alias=True) for task_id in ("K01", "K02")]

    def _reworded(self) -> List[Dict[str, JsonValue]]:
        first, second = self._plan()
        return [{**first, "title": "The same work, reworded", "brief": "Do K01, said otherwise."}, second]

    def _stepping_clock(self) -> Callable[[], datetime]:
        ticks = {"count": 0}

        def clock() -> datetime:
            ticks["count"] += 1
            return datetime(2026, 12, 3, 9, 0, 0, tzinfo=UTC) + timedelta(minutes=ticks["count"])

        return clock

    def _recorder(self, root: Path) -> JournalRecorder:
        git_dir = root / ".git"
        git_dir.mkdir()
        return JournalRecorder(git_dir, self.TICKET, clock=self._stepping_clock())

    def _integrated_first(self, root: Path) -> JournalRecorder:
        recorder = self._recorder(root)
        recorder.begin(self.OWN_FILES, self._plan())
        recorder.task_started("K01", tool="claude-code")
        recorder.task_ended("K01", JournalTaskState.HANDED_OFF, handoff="pending/K01.patch")
        recorder.task_integrated("K01")
        return recorder

    def _entry(self, recorder: JournalRecorder, task_id: str) -> Dict[str, JsonValue]:
        journal = recorder.journal()
        assert journal is not None
        task = journal.task(task_id)
        assert task is not None
        return task.model_dump(mode="json", by_alias=True, exclude_none=True)

    def _strip_definitions(self, recorder: JournalRecorder) -> None:
        path = recorder.location()
        data = json.loads(path.read_text(encoding="utf-8"))
        for task in data["tasks"]:
            assert "definition" in task
            del task["definition"]
        path.write_text(json.dumps(data), encoding="utf-8")

    def _digest(self, recorder: JournalRecorder, plan: List[Dict[str, JsonValue]]) -> str:
        return recorder.planner.task_digests(plan)[0].digest

    def test_begin_records_the_definition_of_every_task(self, tmp_path: Path) -> None:
        recorder = self._recorder(tmp_path)

        recorder.begin(self.OWN_FILES, self._plan())

        for task in self._plan():
            assert self._entry(recorder, str(task["id"]))["definition"] == recorder.planner.definition(task)

    def test_starting_ending_and_integrating_a_task_keep_its_definition(self, tmp_path: Path) -> None:
        recorder = self._recorder(tmp_path)
        recorder.begin(self.OWN_FILES, self._plan())
        expected = recorder.planner.definition(self._plan()[0])
        seen: List[JsonValue] = []

        recorder.task_started("K01")
        seen.append(self._entry(recorder, "K01").get("definition"))
        recorder.task_ended("K01", JournalTaskState.HANDED_OFF, handoff="pending/K01.patch")
        seen.append(self._entry(recorder, "K01").get("definition"))
        recorder.task_integrated("K01")
        seen.append(self._entry(recorder, "K01").get("definition"))

        assert seen == [expected, expected, expected]

    def test_a_reworded_integrated_task_stays_integrated_and_takes_the_new_digest(self, tmp_path: Path) -> None:
        recorder = self._integrated_first(tmp_path)
        before = self._entry(recorder, "K01")
        reworded = self._reworded()

        recorder.adopt_plan(self.OWN_FILES, reworded)

        after = self._entry(recorder, "K01")
        assert after["state"] == "integrated"
        assert after["digest"] == self._digest(recorder, reworded)
        assert after["digest"] != before["digest"]
        assert {key: value for key, value in after.items() if key != "digest"} == {
            key: value for key, value in before.items() if key != "digest"
        }
        assert recorder.begin(self.OWN_FILES, reworded) == recorder.journal()

    @pytest.mark.parametrize(
        ("key", "value"),
        [("files", ["src/k01.py", "src/k01_more.py"]), ("done-when", "The work of K01 is done and checked.")],
        ids=["files", "done-when"],
    )
    def test_a_materially_changed_integrated_task_becomes_pending(
        self, tmp_path: Path, key: str, value: JsonValue
    ) -> None:
        recorder = self._integrated_first(tmp_path)
        first, second = self._plan()
        changed = [{**first, key: value}, second]

        recorder.adopt_plan(self.OWN_FILES, changed)

        assert self._entry(recorder, "K01") == {
            "id": "K01",
            "state": "pending",
            "digest": self._digest(recorder, changed),
            "definition": recorder.planner.definition(changed[0]),
        }

    def test_an_integrated_task_with_no_recorded_definition_becomes_pending(self, tmp_path: Path) -> None:
        recorder = self._integrated_first(tmp_path)
        self._strip_definitions(recorder)
        reworded = self._reworded()

        recorder.adopt_plan(self.OWN_FILES, reworded)

        entry = self._entry(recorder, "K01")
        assert entry["state"] == "pending"
        assert entry["definition"] == recorder.planner.definition(reworded[0])
        assert "handoff" not in entry

    def test_an_unchanged_task_not_integrated_is_kept_and_its_definition_filled_in(self, tmp_path: Path) -> None:
        recorder = self._recorder(tmp_path)
        recorder.begin(self.OWN_FILES, self._plan())
        recorder.task_started("K02")
        self._strip_definitions(recorder)
        before = self._entry(recorder, "K02")

        recorder.adopt_plan(self.OWN_FILES, self._reworded())

        assert self._entry(recorder, "K02") == {
            **before,
            "definition": recorder.planner.definition(self._plan()[1]),
        }

    def test_begin_on_an_unchanged_plan_leaves_a_journal_without_definitions_as_it_is(self, tmp_path: Path) -> None:
        recorder = self._integrated_first(tmp_path)
        self._strip_definitions(recorder)
        before_journal = recorder.journal()
        before_bytes = recorder.location().read_bytes()

        journal = recorder.begin(self.OWN_FILES, self._plan())

        assert journal == before_journal
        assert recorder.location().read_bytes() == before_bytes
