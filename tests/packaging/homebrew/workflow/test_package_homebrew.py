from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Union, cast

import pytest
import yaml

Step = Dict[str, Union[str, bool, Dict[str, Union[str, bool, int]]]]
Job = Dict[str, Union[str, int, Dict[str, Union[bool, Dict[str, List[str]]]], List[Step]]]
Workflow = Dict[Union[str, bool], Union[str, Dict[str, Job], Dict[str, Optional[Dict[str, List[str]]]], Dict[str, str]]]


class TestPackageHomebrewWorkflow:
    WORKFLOW: ClassVar[Path] = Path(__file__).resolve().parents[4] / ".github/workflows/package-homebrew.yml"
    PATHS: ClassVar[List[str]] = [
        "packaging/**",
        "src/**",
        "tests/packaging/**",
        "pyproject.toml",
        "uv.lock",
        ".github/workflows/package-homebrew.yml",
    ]

    @pytest.fixture
    def workflow(self) -> Workflow:
        with self.WORKFLOW.open(encoding="utf-8") as handle:
            return yaml.safe_load(handle)

    @pytest.fixture
    def job(self, workflow: Workflow) -> Job:
        jobs = workflow["jobs"]
        assert isinstance(jobs, dict)
        assert list(jobs) == ["scope", "formula"]
        found = jobs["formula"]
        assert isinstance(found, dict)
        return cast(Job, found)

    @pytest.fixture
    def steps(self, job: Job) -> List[Step]:
        found = job["steps"]
        assert isinstance(found, list)
        return found

    def named(self, steps: List[Step], name: str) -> Step:
        matches = [step for step in steps if step.get("name") == name]
        assert len(matches) == 1
        return matches[0]

    def triggers(self, workflow: Workflow) -> Dict[str, Optional[Dict[str, List[str]]]]:
        found = workflow.get("on", workflow.get(True))
        assert isinstance(found, dict)
        return cast(Dict[str, Optional[Dict[str, List[str]]]], found)

    def test_the_workflow_is_named_package_homebrew(self, workflow: Workflow) -> None:
        assert workflow["name"] == "Package Homebrew"

    def test_the_workflow_has_four_triggers(self, workflow: Workflow) -> None:
        assert set(self.triggers(workflow)) == {"pull_request", "push", "workflow_dispatch", "workflow_call"}

    @pytest.mark.parametrize("trigger", ["pull_request", "push"])
    def test_a_pull_request_and_a_push_watch_the_packaging_paths(self, workflow: Workflow, trigger: str) -> None:
        config = self.triggers(workflow)[trigger]
        assert config is not None
        assert config["paths"] == self.PATHS

    def test_a_push_builds_develop_and_master_only(self, workflow: Workflow) -> None:
        config = self.triggers(workflow)["push"]
        assert config is not None
        assert config["branches"] == ["develop", "master"]

    def test_a_person_can_start_the_workflow_by_hand(self, workflow: Workflow) -> None:
        assert self.triggers(workflow)["workflow_dispatch"] in (None, {})

    def test_a_workflow_can_call_the_workflow_with_no_input(self, workflow: Workflow) -> None:
        assert self.triggers(workflow)["workflow_call"] in (None, {})

    def test_the_workflow_only_reads_the_repository(self, workflow: Workflow) -> None:
        assert workflow["permissions"] == {"contents": "read"}

    @pytest.mark.parametrize(
        ("key", "expected"),
        [
            ("name", "Homebrew · ${{ matrix.os }}"),
            ("runs-on", "${{ matrix.os }}"),
            ("timeout-minutes", 45),
        ],
    )
    def test_the_job_has_its_top_level_keys(self, job: Job, key: str, expected: Union[str, int]) -> None:
        assert job[key] == expected

    def test_a_failing_runner_does_not_stop_the_others(self, job: Job) -> None:
        strategy = job["strategy"]
        assert isinstance(strategy, dict)
        assert strategy["fail-fast"] is False

    def test_the_matrix_takes_its_systems_from_the_scope(self, job: Job) -> None:
        strategy = job["strategy"]
        assert isinstance(strategy, dict)
        assert job["needs"] == "scope"
        assert strategy["matrix"] == {"os": "${{ fromJSON(needs.scope.outputs.systems) }}"}

    def test_the_scope_builds_on_linux_and_macos_only(self, workflow: Workflow) -> None:
        jobs = cast(Dict[str, Dict[str, List[Step]]], workflow["jobs"])
        env = self.named(jobs["scope"]["steps"], "Scope")["env"]
        assert isinstance(env, dict)
        assert env["SYSTEMS"] == '["ubuntu-latest", "macos-latest"]'

    def test_the_job_has_eight_steps(self, steps: List[Step]) -> None:
        assert len(steps) == 8

    def test_the_checkout_comes_first(self, steps: List[Step]) -> None:
        assert steps[0] == {"uses": "actions/checkout@v5"}

    def test_uv_is_set_up_second_with_python_3_11_and_its_cache(self, steps: List[Step]) -> None:
        assert steps[1] == {
            "uses": "astral-sh/setup-uv@v6",
            "with": {"python-version": "3.11", "enable-cache": True},
        }

    def test_the_homebrew_path_step_runs_on_linux_only(self, steps: List[Step]) -> None:
        step = self.named(steps, "Homebrew path")
        assert step["if"] == "runner.os == 'Linux'"
        assert step["run"] == 'echo "/home/linuxbrew/.linuxbrew/bin" >> "$GITHUB_PATH"'

    def test_the_install_step_syncs_the_locked_freeze_group(self, steps: List[Step]) -> None:
        assert self.named(steps, "Install")["run"] == "uv sync --locked --group freeze --no-editable"

    def test_the_freeze_step_runs_the_setup_script(self, steps: List[Step]) -> None:
        step = self.named(steps, "Freeze")
        assert step["id"] == "freeze"
        assert step["run"] == "uv run --no-sync python packaging/freeze/freeze_setup.py"

    def test_the_licences_step_bundles_the_licences(self, steps: List[Step]) -> None:
        step = self.named(steps, "Licences")
        assert step["run"] == "uv run --no-sync python packaging/freeze/bundled_licences.py"

    def test_the_archive_step_builds_the_archive(self, steps: List[Step]) -> None:
        step = self.named(steps, "Archive")
        assert step["id"] == "archive"
        assert step["run"] == "uv run --no-sync python packaging/freeze/build_archive.py"

    def test_the_formula_step_runs_the_homebrew_tests(self, steps: List[Step]) -> None:
        assert self.named(steps, "Formula")["run"] == "uv run --no-sync pytest tests/packaging/homebrew"

    def test_the_formula_step_points_homebrew_at_the_archive_and_a_local_tap(self, steps: List[Step]) -> None:
        assert self.named(steps, "Formula")["env"] == {
            "HSCAFFOLD_FROZEN_ARCHIVE": "build/archive",
            "HSCAFFOLD_BREW_TAP": "hscaffold-test/local",
            "HOMEBREW_NO_AUTO_UPDATE": "1",
            "HOMEBREW_NO_ANALYTICS": "1",
            "HOMEBREW_NO_ENV_HINTS": "1",
            "HOMEBREW_NO_INSTALL_CLEANUP": "1",
        }

    @pytest.mark.parametrize("word", ["upload", "publish", "commit", "pull-request", "gh pr"])
    def test_no_step_uploads_publishes_commits_or_opens_a_pull_request(self, steps: List[Step], word: str) -> None:
        assert not [step for step in steps if word in str(step.get("uses", "")) + str(step.get("run", ""))]

    def test_the_named_steps_come_in_order(self, steps: List[Step]) -> None:
        names = [step["name"] for step in steps if "name" in step]
        assert names == ["Homebrew path", "Install", "Freeze", "Licences", "Archive", "Formula"]
