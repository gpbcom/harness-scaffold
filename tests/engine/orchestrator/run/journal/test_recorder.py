from __future__ import annotations

# Standard library imports
import json
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Callable, ClassVar, Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.run.journal.exception import (
    SEJournalMissing,
    SEJournalPlanChanged,
    SEJournalTaskIntegrated,
    SEJournalTransitionRefused,
    SEJournalUnknownTask,
    SEJournalUnreadable,
)
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.engine.orchestrator.run.journal.state_file import JournalStateFile
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from tests.engine.orchestrator.run.journal.stand_in_run import JournalStandInRun


class TestJournalRecorder:
    TICKET: ClassVar[str] = "T9.99"
    WAVES: ClassVar[List[List[str]]] = [["K01", "K02"], ["K03", "K04"]]
    OWN_FILES: ClassVar[List[str]] = ["src/a.py"]
    REPOSITORY_ROOT: ClassVar[Path] = Path(__file__).resolve().parents[5]

    def _plan(self, k03_brief: str = "Build K03.") -> List[Dict[str, JsonValue]]:
        return [
            {"id": "K01", "title": "One", "brief": "Build K01."},
            {"id": "K02", "title": "Two", "brief": "Build K02."},
            {"id": "K03", "title": "Three", "brief": k03_brief},
            {"id": "K04", "title": "Four", "brief": "Build K04."},
        ]

    def _stepping_clock(self) -> Callable[[], datetime]:
        ticks = {"count": 0}

        def clock() -> datetime:
            ticks["count"] += 1
            return datetime(2026, 12, 3, 9, 0, 0, tzinfo=UTC) + timedelta(minutes=ticks["count"])

        return clock

    def _git_dir(self, root: Path) -> Path:
        root.mkdir(parents=True, exist_ok=True)
        git_dir = root / ".git"
        git_dir.mkdir()
        return git_dir

    def _recorder(self, git_dir: Path) -> JournalRecorder:
        return JournalRecorder(git_dir, self.TICKET, clock=self._stepping_clock())

    def _task(self, git_dir: Path, task_id: str) -> Dict[str, JsonValue]:
        journal = JournalStateFile().read(git_dir, self.TICKET)
        assert journal is not None
        task = journal.task(task_id)
        assert task is not None
        return task.model_dump(mode="json", by_alias=True, exclude_none=True)

    def _without_times(self, git_dir: Path) -> Dict[str, JsonValue]:
        journal = JournalStateFile().read(git_dir, self.TICKET)
        assert journal is not None
        data = journal.model_dump(mode="json", by_alias=True, exclude_none=True)
        tasks = data["tasks"]
        assert isinstance(tasks, list)
        for task in tasks:
            assert isinstance(task, dict)
            task.pop("started", None)
            task.pop("ended", None)
        return data

    def _child(self, git_dir: Path, log: Path, stop_before: Optional[str]) -> subprocess.CompletedProcess[str]:
        arguments = {
            "git_dir": str(git_dir),
            "ticket": self.TICKET,
            "tasks": self._plan(),
            "waves": self.WAVES,
            "log": str(log),
            "stop_before": stop_before,
        }
        code = (
            "import json, sys\n"
            "from pathlib import Path\n"
            "from tests.engine.orchestrator.run.journal.stand_in_run import JournalStandInRun\n"
            "a = json.loads(sys.argv[1])\n"
            "JournalStandInRun(Path(a['git_dir']), a['ticket'], a['tasks'], a['waves'], Path(a['log']),"
            " stop_before=a['stop_before']).run()\n"
        )
        return subprocess.run(
            [sys.executable, "-c", code, json.dumps(arguments)],
            cwd=self.REPOSITORY_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )

    def _stand_in(self, git_dir: Path, log: Path) -> JournalStandInRun:
        return JournalStandInRun(git_dir, self.TICKET, self._plan(), self.WAVES, log)

    def _integrate_first(self, recorder: JournalRecorder) -> None:
        recorder.task_started("K01")
        recorder.task_ended("K01", JournalTaskState.HANDED_OFF, handoff="pending/K01.patch")
        recorder.task_integrated("K01")

    def test_begin_creates_every_task_pending_in_plan_order(self, tmp_path: Path) -> None:
        git_dir = self._git_dir(tmp_path)
        self._recorder(git_dir).begin(self.OWN_FILES, self._plan())
        journal = JournalStateFile().read(git_dir, self.TICKET)
        assert journal is not None
        assert [task.id for task in journal.tasks] == ["K01", "K02", "K03", "K04"]
        assert {task.state for task in journal.tasks} == {JournalTaskState.PENDING}
        assert journal.own_files == self.OWN_FILES

    def test_task_started_writes_running_and_the_utc_started(self, tmp_path: Path) -> None:
        git_dir = self._git_dir(tmp_path)
        recorder = self._recorder(git_dir)
        recorder.begin(self.OWN_FILES, self._plan())
        recorder.task_started("K01")
        task = self._task(git_dir, "K01")
        assert task["state"] == "running"
        assert task["started"] == "2026-12-03T09:01:00Z"

    def test_task_ended_writes_handed_off_ended_and_the_handoff(self, tmp_path: Path) -> None:
        git_dir = self._git_dir(tmp_path)
        recorder = self._recorder(git_dir)
        recorder.begin(self.OWN_FILES, self._plan())
        recorder.task_started("K01")
        recorder.task_ended("K01", JournalTaskState.HANDED_OFF, handoff="pending/K01.patch")
        task = self._task(git_dir, "K01")
        assert task["state"] == "handed-off"
        assert task["ended"] == "2026-12-03T09:02:00Z"
        assert task["handoff"] == "pending/K01.patch"

    def test_task_integrated_writes_integrated_and_keeps_the_rest(self, tmp_path: Path) -> None:
        git_dir = self._git_dir(tmp_path)
        recorder = self._recorder(git_dir)
        recorder.begin(self.OWN_FILES, self._plan())
        recorder.task_started("K01")
        recorder.task_ended("K01", JournalTaskState.HANDED_OFF, handoff="pending/K01.patch")
        before = self._task(git_dir, "K01")
        recorder.task_integrated("K01")
        after = self._task(git_dir, "K01")
        assert after["state"] == "integrated"
        assert {key: value for key, value in after.items() if key != "state"} == {
            key: value for key, value in before.items() if key != "state"
        }

    def test_a_fresh_read_shows_each_change_as_it_is_made(self, tmp_path: Path) -> None:
        git_dir = self._git_dir(tmp_path)
        recorder = self._recorder(git_dir)
        seen: List[JsonValue] = []
        recorder.begin(self.OWN_FILES, self._plan())
        seen.append(self._task(git_dir, "K01")["state"])
        recorder.task_started("K01")
        seen.append(self._task(git_dir, "K01")["state"])
        recorder.task_ended("K01", JournalTaskState.HANDED_OFF, handoff="pending/K01.patch")
        seen.append(self._task(git_dir, "K01")["state"])
        recorder.task_integrated("K01")
        seen.append(self._task(git_dir, "K01")["state"])
        assert seen == ["pending", "running", "handed-off", "integrated"]

    def test_ending_as_handed_off_without_a_handoff_is_refused(self, tmp_path: Path) -> None:
        recorder = self._recorder(self._git_dir(tmp_path))
        recorder.begin(self.OWN_FILES, self._plan())
        recorder.task_started("K01")
        with pytest.raises(SEJournalTransitionRefused):
            recorder.task_ended("K01", JournalTaskState.HANDED_OFF)

    def test_ending_a_task_that_is_not_running_is_refused(self, tmp_path: Path) -> None:
        recorder = self._recorder(self._git_dir(tmp_path))
        recorder.begin(self.OWN_FILES, self._plan())
        with pytest.raises(SEJournalTransitionRefused):
            recorder.task_ended("K01", JournalTaskState.HANDED_OFF, handoff="pending/K01.patch")

    def test_integrating_a_pending_task_is_refused(self, tmp_path: Path) -> None:
        recorder = self._recorder(self._git_dir(tmp_path))
        recorder.begin(self.OWN_FILES, self._plan())
        with pytest.raises(SEJournalTransitionRefused):
            recorder.task_integrated("K01")

    def test_starting_an_integrated_task_is_refused(self, tmp_path: Path) -> None:
        recorder = self._recorder(self._git_dir(tmp_path))
        recorder.begin(self.OWN_FILES, self._plan())
        self._integrate_first(recorder)
        with pytest.raises(SEJournalTaskIntegrated):
            recorder.task_started("K01")

    def test_an_unknown_task_id_is_refused(self, tmp_path: Path) -> None:
        recorder = self._recorder(self._git_dir(tmp_path))
        recorder.begin(self.OWN_FILES, self._plan())
        with pytest.raises(SEJournalUnknownTask):
            recorder.task_started("K99")

    def test_a_transition_with_no_journal_is_refused(self, tmp_path: Path) -> None:
        recorder = self._recorder(self._git_dir(tmp_path))
        with pytest.raises(SEJournalMissing):
            recorder.task_started("K01")

    def test_an_unreadable_journal_makes_begin_fail(self, tmp_path: Path) -> None:
        git_dir = self._git_dir(tmp_path)
        recorder = self._recorder(git_dir)
        recorder.begin(self.OWN_FILES, self._plan())
        path = JournalStateFile().location(git_dir, self.TICKET)
        path.write_bytes(path.read_bytes()[:40])
        with pytest.raises(SEJournalUnreadable):
            recorder.begin(self.OWN_FILES, self._plan())

    @pytest.mark.parametrize(
        ("stop_before", "expected_log"),
        [
            ("K01", ["K01", "K02", "K03", "K04"]),
            ("K02", ["K01", "K01", "K02", "K03", "K04"]),
            ("K03", ["K01", "K02", "K03", "K04"]),
            ("K04", ["K01", "K02", "K03", "K03", "K04"]),
        ],
    )
    def test_a_killed_run_resumes_to_the_journal_of_an_uninterrupted_run(
        self, tmp_path: Path, stop_before: str, expected_log: List[str]
    ) -> None:
        killed_git = self._git_dir(tmp_path / "killed")
        killed_log = tmp_path / "killed" / "log.txt"
        whole_git = self._git_dir(tmp_path / "whole")
        self._stand_in(whole_git, tmp_path / "whole" / "log.txt").run()
        done = self._child(killed_git, killed_log, stop_before)
        assert done.returncode == 1, done.stderr
        self._stand_in(killed_git, killed_log).run()
        assert killed_log.read_text(encoding="utf-8").split() == expected_log
        assert self._without_times(killed_git) == self._without_times(whole_git)

    def test_wave_one_is_not_redone_when_the_run_is_killed_before_k04(self, tmp_path: Path) -> None:
        git_dir = self._git_dir(tmp_path)
        log = tmp_path / "log.txt"
        done = self._child(git_dir, log, "K04")
        assert done.returncode == 1, done.stderr
        self._stand_in(git_dir, log).run()
        lines = log.read_text(encoding="utf-8").split()
        assert lines.count("K01") == 1
        assert lines.count("K02") == 1

    def test_running_a_finished_run_again_starts_nothing_and_leaves_the_bytes(self, tmp_path: Path) -> None:
        git_dir = self._git_dir(tmp_path)
        log = tmp_path / "log.txt"
        self._stand_in(git_dir, log).run()
        path = JournalStateFile().location(git_dir, self.TICKET)
        before_bytes = path.read_bytes()
        before_log = log.read_bytes()
        started = self._stand_in(git_dir, log).run()
        assert started == []
        assert log.read_bytes() == before_log
        assert path.read_bytes() == before_bytes

    def test_integrating_twice_writes_nothing_the_second_time(self, tmp_path: Path) -> None:
        git_dir = self._git_dir(tmp_path)
        recorder = self._recorder(git_dir)
        recorder.begin(self.OWN_FILES, self._plan())
        self._integrate_first(recorder)
        path = JournalStateFile().location(git_dir, self.TICKET)
        before = path.read_bytes()
        recorder.task_integrated("K01")
        assert path.read_bytes() == before
        assert JournalStateFile().leftovers(git_dir, self.TICKET) == []

    def test_a_changed_plan_is_refused_and_names_the_task(self, tmp_path: Path) -> None:
        recorder = self._recorder(self._git_dir(tmp_path))
        recorder.begin(self.OWN_FILES, self._plan())
        with pytest.raises(SEJournalPlanChanged) as raised:
            recorder.begin(self.OWN_FILES, self._plan(k03_brief="Build K03 differently."))
        assert raised.value.task_ids == ["K03"]
        assert "K03" in str(raised.value)

    def test_an_adopted_plan_passes_and_resets_only_the_changed_task(self, tmp_path: Path) -> None:
        git_dir = self._git_dir(tmp_path)
        recorder = self._recorder(git_dir)
        recorder.begin(self.OWN_FILES, self._plan())
        self._integrate_first(recorder)
        recorder.task_started("K03")
        recorder.task_ended("K03", JournalTaskState.HANDED_OFF, handoff="pending/K03.patch")
        kept = self._task(git_dir, "K01")
        edited = self._plan(k03_brief="Build K03 differently.")
        recorder.adopt_plan(self.OWN_FILES, edited)
        recorder.begin(self.OWN_FILES, edited)
        assert self._task(git_dir, "K01") == kept
        assert self._task(git_dir, "K03")["state"] == "pending"
        assert set(self._task(git_dir, "K03")) == {"id", "digest", "state"}
