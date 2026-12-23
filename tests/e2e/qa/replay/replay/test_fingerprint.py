from __future__ import annotations

from pathlib import Path
from typing import List

from hscaffold.core.exception.enums import ExitCode
from tests.e2e.qa.replay.replay.helpers import (
    BUILD,
    FIXED_FLAG,
    a_project,
    a_replay,
    a_report,
    recorded_replays,
    without_run_number,
)


class TestFingerprint:
    LOCAL = "Warning: the script runs on this machine, outside the isolated runner."
    DEGRADED = "Degraded: no test-environment contract, the script ran against a fresh data set."

    def _failure_lines(self) -> List[str]:
        fingerprint = a_report().fingerprint
        return [
            self.LOCAL,
            self.DEGRADED,
            f"Reproduced {fingerprint} on build {BUILD}.",
            "Failed: The new line is refused (UC-A1-04)",
            'Specification (UC-A1-04): "A closed order refuses new lines"',
            f"Evidence: qa/runs/replay-{fingerprint}-N/response.txt",
        ]

    def test_two_replays_on_the_same_build_fail_the_same_way(self, tmp_path: Path) -> None:
        project = a_project(tmp_path / "project")
        first_code, first = a_replay(project, fingerprint=a_report().fingerprint)
        second_code, second = a_replay(project, fingerprint=a_report().fingerprint)
        assert first_code == second_code == ExitCode.FAILURE
        assert without_run_number(first) == self._failure_lines()
        assert without_run_number(second) == self._failure_lines()

    def test_a_fixed_build_is_not_reproduced_and_a_passing_replay_is_recorded(self, tmp_path: Path) -> None:
        project = a_project(tmp_path / "project")
        (project / FIXED_FLAG).write_text("fixed\n", encoding="utf-8")
        code, lines = a_replay(project, fingerprint=a_report().fingerprint)
        assert code == ExitCode.SUCCESS
        assert f"Not reproduced on this build: {BUILD}." in lines
        assert [(entry["build"], entry["outcome"]) for entry in recorded_replays(project)] == [
            (BUILD, "not-reproduced")
        ]

    def test_the_lines_of_two_projects_differ_only_in_paths(self, tmp_path: Path) -> None:
        one = a_project(tmp_path / "one")
        two = a_project(tmp_path / "a-longer-folder" / "two")
        _, first = a_replay(one, fingerprint=a_report().fingerprint)
        _, second = a_replay(two, fingerprint=a_report().fingerprint)
        assert first == second
        assert not any("\\" in line or str(tmp_path) in line for line in first)

    def test_a_replay_with_the_default_runner_is_degraded(self, tmp_path: Path) -> None:
        project = a_project(tmp_path / "project")
        _, lines = a_replay(project, fingerprint=a_report().fingerprint)
        assert lines[:2] == [self.LOCAL, self.DEGRADED]
        assert recorded_replays(project)[-1]["degraded"] is True
