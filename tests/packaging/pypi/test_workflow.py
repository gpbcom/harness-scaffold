from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Dict, List, Tuple, Union, cast

import pytest
import yaml
from pydantic import JsonValue

Data = Dict[str, JsonValue]
Scalar = Union[str, int, bool]


class TestPackagePypiWorkflow:
    WORKFLOW: ClassVar[Path] = Path(__file__).resolve().parents[3] / ".github/workflows/package-pypi.yml"
    CHECKOUT: ClassVar[Data] = {"uses": "actions/checkout@v5"}
    SETUP_UV: ClassVar[Data] = {
        "uses": "astral-sh/setup-uv@v6",
        "with": {"python-version": "3.11", "enable-cache": True},
    }
    DOWNLOAD: ClassVar[Data] = {
        "uses": "actions/download-artifact@v4",
        "with": {"name": "pypi-dist", "path": "dist"},
    }
    PUBLISH_ACTION: ClassVar[str] = "pypa/gh-action-pypi-publish@release/v1"
    JOB_ORDER: ClassVar[List[str]] = ["build", "install", "test-index", "test-install", "pypi"]
    NAMED_STEPS: ClassVar[Dict[str, List[str]]] = {
        "build": ["Build", "Twine", "Metadata", "Upload"],
        "install": ["Refusal", "Sample pack", "Install with uv", "Install with pipx", "Version", "Registry"],
        "test-index": ["Exists", "Publish"],
        "test-install": ["Install from the test index"],
        "pypi": ["Exists", "Publish"],
    }

    @pytest.fixture
    def workflow(self) -> Data:
        with self.WORKFLOW.open(encoding="utf-8") as handle:
            data = yaml.safe_load(handle)
        assert isinstance(data, dict)
        return cast(Data, data)

    @pytest.fixture
    def triggers(self, workflow: Data) -> Data:
        block = workflow.get("on", workflow.get(cast(str, True)))
        assert isinstance(block, dict)
        return cast(Data, block)

    @pytest.fixture
    def jobs(self, workflow: Data) -> Dict[str, Data]:
        return cast(Dict[str, Data], workflow["jobs"])

    def steps_of(self, jobs: Dict[str, Data], job: str) -> List[Data]:
        return cast(List[Data], jobs[job]["steps"])

    def named(self, jobs: Dict[str, Data], job: str, name: str) -> Data:
        matches = [step for step in self.steps_of(jobs, job) if step.get("name") == name]
        assert len(matches) == 1
        return matches[0]

    def test_the_workflow_is_named_package_pypi(self, workflow: Data) -> None:
        assert workflow["name"] == "package-pypi"

    def test_only_two_triggers_start_the_workflow(self, triggers: Data) -> None:
        assert sorted(triggers) == ["workflow_call", "workflow_dispatch"]

    @pytest.mark.parametrize("trigger", ["workflow_dispatch", "workflow_call"])
    def test_each_trigger_takes_a_boolean_publish_input_off_by_default(self, triggers: Data, trigger: str) -> None:
        inputs = cast(Data, cast(Data, triggers[trigger])["inputs"])
        assert list(inputs) == ["publish", "version"]
        publish = cast(Data, inputs["publish"])
        assert publish["type"] == "boolean"
        assert publish["default"] is False
        assert publish["required"] is False

    @pytest.mark.parametrize("trigger", ["workflow_dispatch", "workflow_call"])
    def test_the_publish_input_is_described_by_a_sentence(self, triggers: Data, trigger: str) -> None:
        inputs = cast(Data, cast(Data, triggers[trigger])["inputs"])
        description = cast(Data, inputs["publish"])["description"]
        assert isinstance(description, str)
        assert description.strip().endswith(".")

    @pytest.mark.parametrize("trigger", ["workflow_dispatch", "workflow_call"])
    def test_each_trigger_takes_a_string_version_input_empty_by_default(self, triggers: Data, trigger: str) -> None:
        inputs = cast(Data, cast(Data, triggers[trigger])["inputs"])
        assert inputs["version"] == {
            "description": "The version the wheel must hold, the tag's when empty.",
            "type": "string",
            "default": "",
            "required": False,
        }

    def test_the_workflow_only_reads_the_contents_at_the_top(self, workflow: Data) -> None:
        assert workflow["permissions"] == {"contents": "read"}

    def test_a_run_in_progress_is_never_cancelled(self, workflow: Data) -> None:
        assert workflow["concurrency"] == {"group": "package-pypi-${{ github.ref }}", "cancel-in-progress": False}

    def test_the_jobs_come_in_order(self, jobs: Dict[str, Data]) -> None:
        assert list(jobs) == self.JOB_ORDER

    @pytest.mark.parametrize("job", JOB_ORDER)
    def test_every_job_has_a_timeout(self, jobs: Dict[str, Data], job: str) -> None:
        assert isinstance(jobs[job]["timeout-minutes"], int)

    @pytest.mark.parametrize(
        ("job", "key", "expected"),
        [
            ("build", "name", "Build"),
            ("build", "runs-on", "ubuntu-latest"),
            ("build", "timeout-minutes", 15),
            ("build", "outputs", {"version": "${{ steps.metadata.outputs.version }}"}),
            ("install", "name", "Install · ${{ matrix.os }} · ${{ matrix.installer }}"),
            ("install", "needs", "build"),
            ("install", "runs-on", "${{ matrix.os }}"),
            ("install", "timeout-minutes", 20),
            (
                "install",
                "strategy",
                {
                    "fail-fast": False,
                    "matrix": {
                        "os": ["ubuntu-latest", "macos-latest", "windows-latest"],
                        "installer": ["uv", "pipx"],
                    },
                },
            ),
            ("install", "defaults", {"run": {"shell": "bash"}}),
            ("test-index", "name", "Test index"),
            ("test-index", "needs", ["build", "install"]),
            ("test-index", "if", "inputs.publish"),
            ("test-index", "runs-on", "ubuntu-latest"),
            ("test-index", "timeout-minutes", 15),
            ("test-index", "environment", "testpypi"),
            ("test-index", "permissions", {"contents": "read", "id-token": "write"}),
            ("pypi", "name", "PyPI"),
            ("test-install", "name", "Test index install"),
            ("test-install", "needs", ["build", "test-index"]),
            ("test-install", "if", "inputs.publish"),
            ("test-install", "runs-on", "ubuntu-latest"),
            ("test-install", "timeout-minutes", 15),
            ("test-install", "permissions", {"contents": "read"}),
            ("pypi", "needs", ["build", "test-index", "test-install"]),
            ("pypi", "if", "inputs.publish && github.ref_type == 'tag'"),
            ("pypi", "runs-on", "ubuntu-latest"),
            ("pypi", "timeout-minutes", 15),
            ("pypi", "environment", "pypi"),
            ("pypi", "permissions", {"contents": "read", "id-token": "write"}),
        ],
    )
    def test_each_job_has_its_top_level_keys(
        self, jobs: Dict[str, Data], job: str, key: str, expected: JsonValue
    ) -> None:
        assert jobs[job][key] == expected

    @pytest.mark.parametrize("job", JOB_ORDER)
    def test_the_named_steps_come_in_order(self, jobs: Dict[str, Data], job: str) -> None:
        names = [str(step["name"]) for step in self.steps_of(jobs, job) if "name" in step]
        assert names == self.NAMED_STEPS[job]

    @pytest.mark.parametrize("job", JOB_ORDER)
    def test_the_unnamed_steps_check_out_and_set_up_uv(self, jobs: Dict[str, Data], job: str) -> None:
        unnamed = [step for step in self.steps_of(jobs, job) if "name" not in step]
        steps = self.steps_of(jobs, job)
        assert steps[0] == self.CHECKOUT
        assert steps[1] == self.SETUP_UV
        expected = (
            [self.CHECKOUT, self.SETUP_UV]
            if job in ("build", "test-install")
            else [self.CHECKOUT, self.SETUP_UV, self.DOWNLOAD]
        )
        assert unnamed == expected

    @pytest.mark.parametrize("job", ["install", "test-index", "pypi"])
    def test_the_wheel_and_sdist_are_downloaded_third(self, jobs: Dict[str, Data], job: str) -> None:
        assert self.steps_of(jobs, job)[2] == self.DOWNLOAD

    @pytest.mark.parametrize(
        ("job", "name", "expected"),
        [
            ("build", "Build", "uv build --out-dir dist"),
            ("build", "Twine", "uvx twine check --strict dist/*"),
            ("build", "Metadata", "uv run --locked --no-dev python packaging/pypi/metadata.py"),
            ("install", "Sample pack", "uv run --no-project python packaging/pypi/sample.py"),
            ("install", "Registry", "uv run --locked --no-dev python packaging/pypi/environment.py"),
            ("test-index", "Exists", "uv run --locked --no-dev python packaging/pypi/index.py"),
            ("pypi", "Exists", "uv run --locked --no-dev python packaging/pypi/index.py"),
        ],
    )
    def test_a_step_runs_its_command(self, jobs: Dict[str, Data], job: str, name: str, expected: str) -> None:
        assert str(self.named(jobs, job, name)["run"]).strip() == expected

    @pytest.mark.parametrize(
        ("job", "name", "expected"),
        [
            (
                "build",
                "Metadata",
                {
                    "HSCAFFOLD_DIST": "dist",
                    "HSCAFFOLD_RELEASE_TAG": (
                        "${{ inputs.version || (github.ref_type == 'tag' && github.ref_name || '') }}"
                    ),
                },
            ),
            ("install", "Refusal", {"INSTALLER": "${{ matrix.installer }}"}),
            ("install", "Sample pack", {"HSCAFFOLD_SAMPLE_FOLDER": "build/sample-pack"}),
            ("install", "Registry", {"HSCAFFOLD_EXPECTED_PACK": "throwaway"}),
            (
                "test-index",
                "Exists",
                {
                    "HSCAFFOLD_PACKAGE_INDEX": "https://test.pypi.org",
                    "HSCAFFOLD_RELEASE_VERSION": "${{ needs.build.outputs.version }}",
                },
            ),
            ("test-install", "Install from the test index", {"VERSION": "${{ needs.build.outputs.version }}"}),
            (
                "pypi",
                "Exists",
                {
                    "HSCAFFOLD_PACKAGE_INDEX": "https://pypi.org",
                    "HSCAFFOLD_RELEASE_VERSION": "${{ needs.build.outputs.version }}",
                },
            ),
        ],
    )
    def test_a_step_has_its_environment(
        self, jobs: Dict[str, Data], job: str, name: str, expected: Dict[str, str]
    ) -> None:
        assert self.named(jobs, job, name)["env"] == expected

    @pytest.mark.parametrize(
        ("job", "name", "step_id"),
        [("build", "Metadata", "metadata"), ("test-index", "Exists", "exists"), ("pypi", "Exists", "exists")],
    )
    def test_a_step_has_its_id(self, jobs: Dict[str, Data], job: str, name: str, step_id: str) -> None:
        assert self.named(jobs, job, name)["id"] == step_id

    def test_the_build_uploads_the_distribution_for_the_other_jobs(self, jobs: Dict[str, Data]) -> None:
        step = self.named(jobs, "build", "Upload")
        assert step["uses"] == "actions/upload-artifact@v4"
        assert step["with"] == {
            "name": "pypi-dist",
            "path": "dist",
            "if-no-files-found": "error",
            "retention-days": 7,
        }

    @pytest.mark.parametrize(("name", "installer"), [("Install with uv", "uv"), ("Install with pipx", "pipx")])
    def test_each_install_step_runs_for_its_own_installer(
        self, jobs: Dict[str, Data], name: str, installer: str
    ) -> None:
        assert self.named(jobs, "install", name)["if"] == f"matrix.installer == '{installer}'"

    @pytest.mark.parametrize(
        ("name", "parts"),
        [
            (
                "Install with uv",
                [
                    "uv tool install",
                    "--with ./build/sample-pack",
                    "GITHUB_PATH",
                    "GITHUB_ENV",
                    "uv tool dir --bin",
                    "HSCAFFOLD_TOOL_FOLDER=$(uv tool dir)/harness-scaffold",
                ],
            ),
            (
                "Install with pipx",
                [
                    "pipx install",
                    "pipx inject harness-scaffold ./build/sample-pack",
                    "GITHUB_PATH",
                    "GITHUB_ENV",
                    "pipx environment --value PIPX_BIN_DIR",
                    "HSCAFFOLD_TOOL_FOLDER=$(pipx environment --value PIPX_LOCAL_VENVS)/harness-scaffold",
                ],
            ),
        ],
    )
    def test_each_install_step_installs_and_exports_the_tool_folder(
        self, jobs: Dict[str, Data], name: str, parts: List[str]
    ) -> None:
        run = str(self.named(jobs, "install", name)["run"])
        for part in parts:
            assert part in run

    @pytest.mark.parametrize(
        "part",
        [
            "3.10",
            ">=3.11",
            "uv python install 3.10",
            "uv tool install --python 3.10",
            'pipx install --python "$(uv python find 3.10)"',
            "uv tool list",
            "pipx list --short",
            "harness-scaffold",
        ],
    )
    def test_the_refusal_step_installs_on_python_3_10_and_expects_a_refusal(
        self, jobs: Dict[str, Data], part: str
    ) -> None:
        assert part in str(self.named(jobs, "install", "Refusal")["run"])

    @pytest.mark.parametrize("part", ["hscaffold --version", "hscaffold --help"])
    def test_the_version_step_runs_the_command(self, jobs: Dict[str, Data], part: str) -> None:
        assert part in str(self.named(jobs, "install", "Version")["run"])

    @pytest.mark.parametrize(
        ("job", "expected"),
        [
            (
                "test-index",
                {"repository-url": "https://test.pypi.org/legacy/", "packages-dir": "dist"},
            ),
            ("pypi", {"packages-dir": "dist"}),
        ],
    )
    def test_each_publish_step_runs_only_when_the_version_is_missing(
        self, jobs: Dict[str, Data], job: str, expected: Dict[str, str]
    ) -> None:
        step = self.named(jobs, job, "Publish")
        assert step["if"] == "steps.exists.outputs.exists == 'false'"
        assert step["uses"] == self.PUBLISH_ACTION
        assert step["with"] == expected

    @pytest.mark.parametrize(
        "part",
        [
            "uvx pip download --no-deps --index-url https://test.pypi.org/simple/",
            "uv tool install testindex/*.whl",
            "hscaffold --version",
        ],
    )
    def test_the_test_index_install_step_installs_and_runs_the_tool(self, jobs: Dict[str, Data], part: str) -> None:
        assert part in str(self.named(jobs, "test-install", "Install from the test index")["run"])

    @pytest.mark.parametrize("part", ["unsafe-best-match", "--default-index", "--extra-index-url", "--index "])
    def test_the_test_index_never_resolves_a_dependency(self, jobs: Dict[str, Data], part: str) -> None:
        assert part not in str(self.named(jobs, "test-install", "Install from the test index")["run"])

    def test_the_job_that_installs_from_the_test_index_cannot_mint_a_token(self, jobs: Dict[str, Data]) -> None:
        assert "id-token" not in cast(Data, jobs["test-install"]["permissions"])
        assert "environment" not in jobs["test-install"]

    def test_only_the_two_publishing_jobs_have_an_environment(self, jobs: Dict[str, Data]) -> None:
        with_environment: List[Tuple[str, Scalar]] = [
            (job, str(body["environment"])) for job, body in jobs.items() if "environment" in body
        ]
        assert with_environment == [("test-index", "testpypi"), ("pypi", "pypi")]
