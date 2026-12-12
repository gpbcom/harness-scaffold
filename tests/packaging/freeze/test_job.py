from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Dict, List, Union

import pytest
import yaml

Step = Dict[str, Union[str, bool, Dict[str, Union[str, bool, int]]]]
Job = Dict[str, Union[str, int, Dict[str, Union[bool, Dict[str, List[str]]]], List[Step]]]


class TestFreezeJob:
    WORKFLOW: ClassVar[Path] = Path(__file__).resolve().parents[3] / ".github/workflows/ci.yml"
    SYSTEMS: ClassVar[str] = "${{ fromJSON(needs.scope.outputs.systems) }}"

    @pytest.fixture
    def workflow(self) -> Dict[str, Dict[str, Job]]:
        with self.WORKFLOW.open(encoding="utf-8") as handle:
            return yaml.safe_load(handle)

    @pytest.fixture
    def job(self, workflow: Dict[str, Dict[str, Job]]) -> Job:
        assert "freeze" in workflow["jobs"]
        return workflow["jobs"]["freeze"]

    @pytest.fixture
    def steps(self, job: Job) -> List[Step]:
        found = job["steps"]
        assert isinstance(found, list)
        return found

    def named(self, steps: List[Step], name: str) -> Step:
        matches = [step for step in steps if step.get("name") == name]
        assert len(matches) == 1
        return matches[0]

    @pytest.mark.parametrize("name", ["checks", "harness", "freeze"])
    def test_the_workflow_holds_the_job(self, workflow: Dict[str, Dict[str, Job]], name: str) -> None:
        assert name in workflow["jobs"]

    @pytest.mark.parametrize(
        ("key", "expected"),
        [
            ("name", "Freeze · ${{ matrix.os }}"),
            ("runs-on", "${{ matrix.os }}"),
            ("timeout-minutes", 30),
        ],
    )
    def test_the_job_has_its_top_level_keys(self, job: Job, key: str, expected: Union[str, int]) -> None:
        assert job[key] == expected

    def test_a_failing_runner_does_not_stop_the_others(self, job: Job) -> None:
        strategy = job["strategy"]
        assert isinstance(strategy, dict)
        assert strategy["fail-fast"] is False

    def test_the_matrix_takes_its_runners_from_the_scope(self, job: Job) -> None:
        strategy = job["strategy"]
        assert isinstance(strategy, dict)
        matrix = strategy["matrix"]
        assert isinstance(matrix, dict)
        assert matrix["os"] == self.SYSTEMS

    def test_the_job_has_six_steps(self, steps: List[Step]) -> None:
        assert len(steps) == 6

    def test_the_checkout_comes_first(self, steps: List[Step]) -> None:
        assert steps[0]["uses"] == "actions/checkout@v5"

    def test_uv_is_set_up_second_with_python_3_11_and_its_cache(self, steps: List[Step]) -> None:
        assert steps[1]["uses"] == "astral-sh/setup-uv@v6"
        assert steps[1]["with"] == {"python-version": "3.11", "enable-cache": True}

    def test_the_install_step_syncs_the_locked_freeze_group(self, steps: List[Step]) -> None:
        step = self.named(steps, "Install")
        assert step["run"] == "uv sync --locked --group freeze --no-editable"

    def test_the_freeze_step_runs_the_setup_script(self, steps: List[Step]) -> None:
        step = self.named(steps, "Freeze")
        assert step["id"] == "freeze"
        assert step["run"] == "uv run --no-sync python packaging/freeze/freeze_setup.py"

    def test_the_binary_step_runs_the_freeze_tests_on_the_build(self, steps: List[Step]) -> None:
        step = self.named(steps, "Binary")
        assert step["env"] == {"HSCAFFOLD_FROZEN_BUILD": "build/freeze"}
        assert step["run"] == "uv run --no-sync pytest tests/packaging/freeze"

    def test_the_upload_step_uses_upload_artifact_4(self, steps: List[Step]) -> None:
        assert self.named(steps, "Upload")["uses"] == "actions/upload-artifact@v4"

    def test_the_upload_runs_after_a_failed_binary_test_when_the_scope_asks(self, steps: List[Step]) -> None:
        assert self.named(steps, "Upload")["if"] == (
            "always() && steps.freeze.outcome == 'success' && needs.scope.outputs.upload == 'true'"
        )

    def test_the_upload_sends_the_build_folder_under_a_platform_name_kept_a_week(self, steps: List[Step]) -> None:
        assert self.named(steps, "Upload")["with"] == {
            "name": "hscaffold-${{ runner.os }}-${{ runner.arch }}",
            "path": "build/freeze",
            "if-no-files-found": "error",
            "retention-days": 7,
        }

    def test_the_named_steps_come_in_order(self, steps: List[Step]) -> None:
        names = [step["name"] for step in steps if "name" in step]
        assert names == ["Install", "Freeze", "Binary", "Upload"]
