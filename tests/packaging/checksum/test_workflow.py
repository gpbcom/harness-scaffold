from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Dict, List, cast

import pytest
import yaml
from pydantic import JsonValue

Data = Dict[str, JsonValue]


class TestPackageChecksumsWorkflow:
    WORKFLOW: ClassVar[Path] = Path(__file__).resolve().parents[3] / ".github/workflows/package-checksums.yml"
    CHECKOUT: ClassVar[Data] = {"uses": "actions/checkout@v5"}
    SETUP_UV: ClassVar[Data] = {
        "uses": "astral-sh/setup-uv@v6",
        "with": {"python-version": "3.11", "enable-cache": True},
    }
    JOB_ORDER: ClassVar[List[str]] = ["checksums", "verify"]
    RUN_ID: ClassVar[str] = "${{ inputs.run-id || github.run_id }}"
    TOKEN: ClassVar[str] = "${{ github.token }}"
    NAMED_STEPS: ClassVar[Dict[str, List[str]]] = {
        "checksums": ["Archives", "Wheel and source package", "Sums", "Secrets", "Provenance", "Upload"],
        "verify": ["Linux", "macOS", "Windows", "Tampered"],
    }

    @pytest.fixture
    def text(self) -> str:
        return self.WORKFLOW.read_text(encoding="utf-8")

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

    def test_the_workflow_is_named_package_checksums(self, workflow: Data) -> None:
        assert workflow["name"] == "package-checksums"

    def test_only_two_triggers_start_the_workflow(self, triggers: Data) -> None:
        assert sorted(triggers) == ["workflow_call", "workflow_dispatch"]

    @pytest.mark.parametrize("trigger", ["workflow_dispatch", "workflow_call"])
    def test_each_trigger_takes_a_string_run_id_input_empty_by_default(self, triggers: Data, trigger: str) -> None:
        inputs = cast(Data, cast(Data, triggers[trigger])["inputs"])
        assert list(inputs) == ["run-id"]
        run_id = cast(Data, inputs["run-id"])
        assert run_id == {
            "description": "The run whose artefacts are summed, this run when empty.",
            "type": "string",
            "default": "",
            "required": False,
        }

    def test_the_workflow_only_reads_the_contents_at_the_top(self, workflow: Data) -> None:
        assert workflow["permissions"] == {"contents": "read"}

    def test_a_run_in_progress_is_never_cancelled(self, workflow: Data) -> None:
        assert workflow["concurrency"] == {"group": "package-checksums-${{ github.ref }}", "cancel-in-progress": False}

    def test_the_jobs_come_in_order(self, jobs: Dict[str, Data]) -> None:
        assert list(jobs) == self.JOB_ORDER

    @pytest.mark.parametrize(
        ("job", "keys"),
        [
            ("checksums", ["name", "permissions", "runs-on", "steps", "timeout-minutes"]),
            ("verify", ["name", "needs", "permissions", "runs-on", "steps", "strategy", "timeout-minutes"]),
        ],
    )
    def test_each_job_has_exactly_its_top_level_keys(self, jobs: Dict[str, Data], job: str, keys: List[str]) -> None:
        assert sorted(jobs[job]) == keys

    @pytest.mark.parametrize(
        ("job", "key", "expected"),
        [
            ("checksums", "name", "Checksums"),
            ("checksums", "runs-on", "ubuntu-latest"),
            ("checksums", "timeout-minutes", 15),
            (
                "checksums",
                "permissions",
                {"contents": "read", "actions": "read", "id-token": "write", "attestations": "write"},
            ),
            ("verify", "name", "Verify · ${{ matrix.os }}"),
            ("verify", "needs", "checksums"),
            ("verify", "runs-on", "${{ matrix.os }}"),
            ("verify", "timeout-minutes", 15),
            ("verify", "permissions", {"contents": "read"}),
            (
                "verify",
                "strategy",
                {"fail-fast": False, "matrix": {"os": ["ubuntu-latest", "macos-latest", "windows-latest"]}},
            ),
        ],
    )
    def test_each_job_key_has_its_value(self, jobs: Dict[str, Data], job: str, key: str, expected: JsonValue) -> None:
        assert jobs[job][key] == expected

    @pytest.mark.parametrize("job", ["checksums", "verify"])
    def test_the_two_unnamed_steps_open_each_job(self, jobs: Dict[str, Data], job: str) -> None:
        steps = self.steps_of(jobs, job)
        assert steps[0] == self.CHECKOUT
        if job == "checksums":
            assert steps[1] == self.SETUP_UV
        else:
            assert steps[1] == {
                "uses": "actions/download-artifact@v4",
                "with": {"name": "release-checksums", "path": "release"},
            }

    @pytest.mark.parametrize("job", ["checksums", "verify"])
    def test_the_named_steps_come_in_order(self, jobs: Dict[str, Data], job: str) -> None:
        names = [step["name"] for step in self.steps_of(jobs, job) if "name" in step]
        assert names == self.NAMED_STEPS[job]

    @pytest.mark.parametrize(("job", "count"), [("checksums", 8), ("verify", 6)])
    def test_each_job_has_its_number_of_steps(self, jobs: Dict[str, Data], job: str, count: int) -> None:
        assert len(self.steps_of(jobs, job)) == count

    @pytest.mark.parametrize(
        ("name", "uses", "with_"),
        [
            (
                "Archives",
                "actions/download-artifact@v4",
                {
                    "pattern": "hscaffold-*",
                    "merge-multiple": True,
                    "path": "release",
                    "run-id": RUN_ID,
                    "github-token": TOKEN,
                },
            ),
            (
                "Wheel and source package",
                "actions/download-artifact@v4",
                {"name": "pypi-dist", "path": "release", "run-id": RUN_ID, "github-token": TOKEN},
            ),
            (
                "Provenance",
                "actions/attest-build-provenance@v2",
                {"subject-checksums": "release/SHA256SUMS"},
            ),
            (
                "Upload",
                "actions/upload-artifact@v4",
                {"name": "release-checksums", "path": "release", "if-no-files-found": "error", "retention-days": 7},
            ),
        ],
    )
    def test_each_action_step_uses_its_action_with_its_inputs(
        self, jobs: Dict[str, Data], name: str, uses: str, with_: Data
    ) -> None:
        step = self.named(jobs, "checksums", name)
        assert step["uses"] == uses
        assert step["with"] == with_

    @pytest.mark.parametrize(
        ("name", "run"),
        [
            ("Sums", "uv run --no-project python packaging/checksums/sums.py"),
            ("Secrets", "uv run --no-project python packaging/checksums/scan.py"),
        ],
    )
    def test_the_sums_and_secrets_steps_run_their_script_on_the_release_folder(
        self, jobs: Dict[str, Data], name: str, run: str
    ) -> None:
        step = self.named(jobs, "checksums", name)
        assert step["env"] == {"HSCAFFOLD_RELEASE_FOLDER": "release"}
        assert step["run"] == run

    @pytest.mark.parametrize(
        ("name", "condition", "shell", "working_directory", "run"),
        [
            ("Linux", "runner.os == 'Linux'", "bash", "release", "sha256sum -c SHA256SUMS"),
            ("macOS", "runner.os == 'macOS'", "bash", "release", "shasum -a 256 -c SHA256SUMS"),
            (
                "Windows",
                "runner.os == 'Windows'",
                "pwsh",
                None,
                "./packaging/checksums/verify.ps1 -Folder release",
            ),
        ],
    )
    def test_each_system_checks_the_sums_with_its_own_tool(
        self,
        jobs: Dict[str, Data],
        name: str,
        condition: str,
        shell: str,
        working_directory: str,
        run: str,
    ) -> None:
        step = self.named(jobs, "verify", name)
        assert step["if"] == condition
        assert step["shell"] == shell
        assert step.get("working-directory") == working_directory
        assert step["run"] == run

    @pytest.mark.parametrize(
        "part",
        [
            "tampered",
            "RUNNER_OS",
            "sha256sum -c",
            "shasum -a 256 -c",
            "verify.ps1",
            "SHA256SUMS",
            "pwsh -NoProfile -File packaging/checksums/verify.ps1 -Folder tampered",
            "exit 1",
        ],
    )
    def test_the_tampered_step_holds_its_parts(self, jobs: Dict[str, Data], part: str) -> None:
        assert part in str(self.named(jobs, "verify", "Tampered")["run"])

    def test_the_tampered_step_runs_in_bash(self, jobs: Dict[str, Data]) -> None:
        assert self.named(jobs, "verify", "Tampered")["shell"] == "bash"

    def test_the_file_holds_no_secret_reference(self, text: str) -> None:
        assert "secrets." not in text

    @pytest.mark.parametrize("tool", ["codesign", "notarytool", "signtool", "Set-AuthenticodeSignature"])
    def test_no_platform_signing_is_done_while_q4_is_open(self, text: str, tool: str) -> None:
        assert tool not in text

    def test_only_the_checksums_job_may_mint_an_id_token(self, jobs: Dict[str, Data]) -> None:
        minting = [job for job, body in jobs.items() if "id-token" in cast(Data, body.get("permissions", {}))]
        assert minting == ["checksums"]

    def test_the_verify_job_only_reads_the_contents(self, jobs: Dict[str, Data]) -> None:
        assert jobs["verify"]["permissions"] == {"contents": "read"}
