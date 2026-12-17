from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Dict, List, Union

import pytest
import yaml

Step = Dict[str, Union[str, bool, Dict[str, str]]]
Job = Dict[str, Union[str, int, Dict[str, str], Dict[str, Union[bool, Dict[str, str]]], List[Step]]]


class TestKeyringJob:
    WORKFLOW: ClassVar[Path] = Path(__file__).resolve().parents[5] / ".github/workflows/ci.yml"
    SYSTEMS: ClassVar[str] = "${{ fromJSON(needs.scope.outputs.systems) }}"

    @pytest.fixture
    def job(self) -> Job:
        with self.WORKFLOW.open(encoding="utf-8") as handle:
            workflow = yaml.safe_load(handle)
        assert "keyring" in workflow["jobs"]
        return workflow["jobs"]["keyring"]

    @pytest.fixture
    def steps(self, job: Job) -> List[Step]:
        found = job["steps"]
        assert isinstance(found, list)
        return found

    def test_the_job_waits_for_the_scope(self, job: Job) -> None:
        assert job["needs"] == "scope"

    def test_the_job_runs_only_when_code_changed(self, job: Job) -> None:
        assert job["if"] == "needs.scope.outputs.code == 'true'"

    def test_the_job_has_a_timeout(self, job: Job) -> None:
        assert isinstance(job["timeout-minutes"], int)
        assert job["timeout-minutes"] > 0

    def test_the_job_runs_on_the_matrix_system(self, job: Job) -> None:
        assert job["runs-on"] == "${{ matrix.os }}"

    def test_the_matrix_takes_its_systems_from_the_scope(self, job: Job) -> None:
        strategy = job["strategy"]
        assert isinstance(strategy, dict)
        matrix = strategy["matrix"]
        assert isinstance(matrix, dict)
        assert matrix["os"] == self.SYSTEMS

    def test_a_failing_system_does_not_stop_the_others(self, job: Job) -> None:
        strategy = job["strategy"]
        assert isinstance(strategy, dict)
        assert strategy["fail-fast"] is False

    def test_the_real_keyring_switch_is_set(self, job: Job, steps: List[Step]) -> None:
        envs = [job.get("env", {})] + [step.get("env", {}) for step in steps]
        assert any(isinstance(env, dict) and env.get("HSCAFFOLD_REAL_KEYRING") == "1" for env in envs)

    def test_a_step_runs_the_real_keyring_tests(self, steps: List[Step]) -> None:
        assert any("pytest tests/core/credential/real/keyring" in str(step.get("run", "")) for step in steps)

    def test_a_linux_only_step_installs_gnome_keyring(self, steps: List[Step]) -> None:
        linux = [step for step in steps if step.get("if") == "runner.os == 'Linux'"]
        assert any("gnome-keyring" in str(step.get("run", "")) for step in linux)

    def test_the_linux_tests_run_in_a_dbus_session_with_an_unlocked_daemon(self, steps: List[Step]) -> None:
        linux = [step for step in steps if step.get("if") == "runner.os == 'Linux'"]
        runs = "\n".join(str(step.get("run", "")) for step in linux)
        assert "dbus-run-session" in runs
        assert "gnome-keyring-daemon" in runs
        assert "--unlock" in runs
        assert "pytest tests/core/credential/real/keyring" in runs
