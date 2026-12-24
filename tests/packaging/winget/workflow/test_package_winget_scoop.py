from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Union, cast

import pytest
import yaml

Step = Dict[str, Union[str, bool, Dict[str, Union[str, bool, int]]]]
Job = Dict[str, Union[str, int, Dict[str, Dict[str, str]], List[Step]]]
Workflow = Dict[Union[str, bool], Union[str, Dict[str, Job], Dict[str, Optional[Dict[str, List[str]]]], Dict[str, str]]]


class TestPackageWingetScoopWorkflow:
    WORKFLOW: ClassVar[Path] = Path(__file__).resolve().parents[4] / ".github/workflows/package-winget-scoop.yml"
    PATHS: ClassVar[List[str]] = [
        "packaging/freeze/**",
        "packaging/winget/**",
        "packaging/scoop/**",
        "src/hscaffold/model/core/packaging/**",
        "pyproject.toml",
        "uv.lock",
        ".github/workflows/package-winget-scoop.yml",
    ]
    NAMES: ClassVar[List[str]] = [
        "Install",
        "Freeze",
        "Licences",
        "Archive",
        "Manifests",
        "Tampered",
        "Serve",
        "Set up winget",
        "Validate",
        "Refused by winget",
        "Install with winget",
        "Set up Scoop",
        "Refused by Scoop",
        "Install with Scoop",
    ]

    @pytest.fixture
    def workflow(self) -> Workflow:
        with self.WORKFLOW.open(encoding="utf-8") as handle:
            return yaml.safe_load(handle)

    @pytest.fixture
    def triggers(self, workflow: Workflow) -> Dict[str, Optional[Dict[str, List[str]]]]:
        found = workflow.get("on", workflow.get(True))
        assert isinstance(found, dict)
        return cast(Dict[str, Optional[Dict[str, List[str]]]], found)

    @pytest.fixture
    def jobs(self, workflow: Workflow) -> Dict[str, Job]:
        found = workflow["jobs"]
        assert isinstance(found, dict)
        return cast(Dict[str, Job], found)

    @pytest.fixture
    def job(self, jobs: Dict[str, Job]) -> Job:
        assert list(jobs) == ["windows"]
        return jobs["windows"]

    @pytest.fixture
    def steps(self, job: Job) -> List[Step]:
        found = job["steps"]
        assert isinstance(found, list)
        return found

    def named(self, steps: List[Step], name: str) -> Step:
        matches = [step for step in steps if step.get("name") == name]
        assert len(matches) == 1
        return matches[0]

    def run_of(self, steps: List[Step], name: str) -> str:
        run = self.named(steps, name)["run"]
        assert isinstance(run, str)
        return run

    def test_the_workflow_is_named_package_winget_and_scoop(self, workflow: Workflow) -> None:
        assert workflow["name"] == "Package winget and Scoop"

    def test_the_workflow_has_three_triggers_and_no_pull_request(
        self, triggers: Dict[str, Optional[Dict[str, List[str]]]]
    ) -> None:
        assert set(triggers) == {"push", "workflow_dispatch", "workflow_call"}
        assert "pull_request" not in triggers

    def test_a_push_builds_develop_and_master_only(self, triggers: Dict[str, Optional[Dict[str, List[str]]]]) -> None:
        config = triggers["push"]
        assert config is not None
        assert config["branches"] == ["develop", "master"]

    def test_a_push_watches_the_packaging_paths(self, triggers: Dict[str, Optional[Dict[str, List[str]]]]) -> None:
        config = triggers["push"]
        assert config is not None
        assert config["paths"] == self.PATHS

    @pytest.mark.parametrize("trigger", ["workflow_dispatch", "workflow_call"])
    def test_a_person_or_a_workflow_can_start_it_with_no_input(
        self, triggers: Dict[str, Optional[Dict[str, List[str]]]], trigger: str
    ) -> None:
        assert triggers[trigger] in (None, {})

    def test_the_workflow_only_reads_the_repository(self, workflow: Workflow) -> None:
        assert workflow["permissions"] == {"contents": "read"}

    def test_the_workflow_has_one_job_called_windows(self, jobs: Dict[str, Job]) -> None:
        assert list(jobs) == ["windows"]

    @pytest.mark.parametrize(
        ("key", "expected"),
        [
            ("name", "winget and Scoop · windows-latest"),
            ("runs-on", "windows-latest"),
            ("timeout-minutes", 40),
            ("defaults", {"run": {"shell": "pwsh"}}),
        ],
    )
    def test_the_job_has_its_top_level_keys(
        self, job: Job, key: str, expected: Union[str, int, Dict[str, Dict[str, str]]]
    ) -> None:
        assert job[key] == expected

    def test_the_checkout_comes_first(self, steps: List[Step]) -> None:
        assert steps[0] == {"uses": "actions/checkout@v5"}

    def test_uv_is_set_up_second_with_python_3_11_and_its_cache(self, steps: List[Step]) -> None:
        assert steps[1] == {
            "uses": "astral-sh/setup-uv@v6",
            "with": {"python-version": "3.11", "enable-cache": True},
        }

    def test_the_named_steps_come_in_order(self, steps: List[Step]) -> None:
        assert [step["name"] for step in steps[2:]] == self.NAMES

    def test_only_the_first_two_steps_are_unnamed(self, steps: List[Step]) -> None:
        assert [index for index, step in enumerate(steps) if "name" not in step] == [0, 1]

    @pytest.mark.parametrize(
        ("name", "expected"),
        [
            ("Install", "uv sync --locked --group freeze --no-editable"),
            ("Freeze", "uv run --no-sync python packaging/freeze/freeze_setup.py"),
            ("Licences", "uv run --no-sync python packaging/freeze/bundled_licences.py"),
            ("Archive", "uv run --no-sync python packaging/freeze/build_archive.py"),
        ],
    )
    def test_the_build_steps_run_their_command(self, steps: List[Step], name: str, expected: str) -> None:
        assert self.run_of(steps, name) == expected

    @pytest.mark.parametrize(
        ("name", "step_id"), [("Freeze", "freeze"), ("Archive", "archive"), ("Manifests", "manifests")]
    )
    def test_the_steps_that_others_read_have_their_id(self, steps: List[Step], name: str, step_id: str) -> None:
        assert self.named(steps, name)["id"] == step_id

    def test_the_manifests_step_serves_the_archive_url_and_writes_both_channels(self, steps: List[Step]) -> None:
        assert self.named(steps, "Manifests")["env"] == {
            "HSCAFFOLD_ARCHIVE_FOLDER": "build/archive",
            "HSCAFFOLD_ARCHIVE_BASE_URL": "http://127.0.0.1:8765/archive",
            "HSCAFFOLD_WINGET_FOLDER": "build/winget",
            "HSCAFFOLD_SCOOP_BUCKET": "build/scoop/bucket",
        }

    @pytest.mark.parametrize(
        "script",
        [
            "uv run --no-sync python packaging/winget/manifest.py",
            "uv run --no-sync python packaging/scoop/manifest.py",
        ],
    )
    def test_the_manifests_step_runs_both_scripts(self, steps: List[Step], script: str) -> None:
        assert script in self.run_of(steps, "Manifests")

    def test_the_tampered_step_points_the_refused_manifests_at_the_changed_copy(self, steps: List[Step]) -> None:
        assert self.named(steps, "Tampered")["env"] == {
            "HSCAFFOLD_ARCHIVE_FOLDER": "build/archive",
            "HSCAFFOLD_ARCHIVE_BASE_URL": "http://127.0.0.1:8765/tampered",
            "HSCAFFOLD_WINGET_FOLDER": "build/refused/winget",
            "HSCAFFOLD_SCOOP_BUCKET": "build/refused/scoop/bucket",
        }

    @pytest.mark.parametrize(
        "part",
        [
            "build/tampered",
            "uv run --no-sync python packaging/winget/manifest.py",
            "uv run --no-sync python packaging/scoop/manifest.py",
        ],
    )
    def test_the_tampered_step_changes_a_copy_and_runs_both_scripts(self, steps: List[Step], part: str) -> None:
        assert part in self.run_of(steps, "Tampered")

    @pytest.mark.parametrize("part", ["Start-Process", "http.server 8765", "--bind 127.0.0.1", "--directory build"])
    def test_the_serve_step_starts_a_local_server_of_the_build_folder(self, steps: List[Step], part: str) -> None:
        assert part in self.run_of(steps, "Serve")

    @pytest.mark.parametrize(
        ("name", "part"),
        [
            ("Set up winget", "winget settings --enable LocalManifestFiles"),
            ("Validate", "winget validate --manifest build/winget"),
            ("Refused by winget", "winget install --manifest build/refused/winget"),
            ("Install with winget", "winget install --manifest build/winget"),
            ("Install with winget", "hscaffold --version"),
            ("Set up Scoop", "get.scoop.sh"),
            ("Set up Scoop", "-RunAsAdmin"),
            ("Refused by Scoop", "scoop install build/refused/scoop/bucket/hscaffold.json"),
            ("Install with Scoop", "scoop install build/scoop/bucket/hscaffold.json"),
            ("Install with Scoop", "hscaffold --version"),
        ],
    )
    def test_the_installer_steps_run_their_commands(self, steps: List[Step], name: str, part: str) -> None:
        assert part in self.run_of(steps, name)

    @pytest.mark.parametrize("name", ["Install with winget", "Install with Scoop"])
    def test_an_install_step_reads_the_version_of_the_manifests_step(self, steps: List[Step], name: str) -> None:
        assert self.named(steps, name)["env"] == {"VERSION": "${{ steps.manifests.outputs.version }}"}
