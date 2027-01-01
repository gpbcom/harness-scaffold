from __future__ import annotations

import re
from pathlib import Path
from typing import ClassVar, Dict, List, cast

import pytest
import yaml
from pydantic import JsonValue

from tests.extension.adapter.git.pipeline.host_schema import HostSchema

Data = Dict[str, JsonValue]


class TestReleaseWorkflowTrigger:
    WORKFLOW: ClassVar[Path] = Path(__file__).resolve().parents[4] / ".github/workflows/release.yml"
    JOB_ORDER: ClassVar[List[str]] = [
        "plan",
        "binaries",
        "pypi",
        "homebrew",
        "winget-scoop",
        "demo",
        "benchmark",
        "site",
        "checksums",
        "verify",
        "manifests",
        "publish-pypi",
        "publish-release",
        "publish-tap",
        "publish-winget",
        "publish-scoop",
        "publish-site",
        "test-site",
        "links",
        "summary",
    ]

    @pytest.fixture
    def text(self) -> str:
        return self.WORKFLOW.read_text(encoding="utf-8")

    @pytest.fixture
    def workflow(self, text: str) -> Data:
        data = yaml.safe_load(text)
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

    def runs_of(self, jobs: Dict[str, Data]) -> List[str]:
        return [str(step["run"]) for body in jobs.values() for step in self.steps_of(body) if "run" in step]

    def steps_of(self, body: Data) -> List[Data]:
        return cast(List[Data], body.get("steps", []))

    def holders(self, jobs: Dict[str, Data], scope: str) -> List[str]:
        return [job for job, body in jobs.items() if cast(Data, body.get("permissions", {})).get(scope) == "write"]

    def test_the_workflow_is_named_release(self, workflow: Data) -> None:
        assert workflow["name"] == "release"

    def test_only_a_version_tag_and_a_dispatch_start_the_workflow(self, triggers: Data) -> None:
        assert sorted(triggers) == ["push", "workflow_dispatch"]

    def test_a_push_starts_it_only_for_a_version_tag(self, triggers: Data) -> None:
        assert triggers["push"] == {"tags": ["v*"]}

    def test_a_dispatch_takes_a_dry_run_input_true_by_default(self, triggers: Data) -> None:
        assert triggers["workflow_dispatch"] == {
            "inputs": {
                "dry-run": {
                    "description": "Build and verify every channel, and publish nothing.",
                    "type": "boolean",
                    "default": True,
                    "required": False,
                }
            }
        }

    def test_the_workflow_only_reads_the_contents_at_the_top(self, workflow: Data) -> None:
        assert workflow["permissions"] == {"contents": "read"}

    def test_a_release_in_progress_is_never_cancelled(self, workflow: Data) -> None:
        assert workflow["concurrency"] == {"group": "release-${{ github.ref }}", "cancel-in-progress": False}

    def test_the_jobs_come_in_order(self, jobs: Dict[str, Data]) -> None:
        assert list(jobs) == self.JOB_ORDER

    def test_the_file_passes_the_github_workflow_schema(self, text: str) -> None:
        assert HostSchema("github").problems(text) == []

    def test_no_call_inherits_every_secret(self, text: str, jobs: Dict[str, Data]) -> None:
        assert "secrets: inherit" not in text
        assert [job for job, body in jobs.items() if body.get("secrets") == "inherit"] == []

    def test_no_run_reads_a_secret_expression(self, jobs: Dict[str, Data]) -> None:
        assert [run for run in self.runs_of(jobs) if re.search(r"\$\{\{\s*secrets\.", run)] == []

    def test_no_shell_traces_its_commands(self, text: str) -> None:
        assert re.search(r"\bset\s+-[a-zA-Z]*x|\bset\s+-o\s+xtrace", text) is None

    @pytest.mark.parametrize("tool", ["codesign", "notarytool", "signtool", "Set-AuthenticodeSignature"])
    def test_no_platform_signing_is_done_while_q4_is_open(self, text: str, tool: str) -> None:
        assert tool not in text

    def test_only_the_named_jobs_may_mint_an_id_token(self, jobs: Dict[str, Data]) -> None:
        assert self.holders(jobs, "id-token") == ["pypi", "checksums", "publish-pypi", "publish-site"]

    def test_only_the_site_job_may_write_the_pages(self, jobs: Dict[str, Data]) -> None:
        assert self.holders(jobs, "pages") == ["publish-site"]

    def test_only_the_release_job_may_write_the_contents(self, jobs: Dict[str, Data]) -> None:
        assert self.holders(jobs, "contents") == ["publish-release"]

    def test_every_job_that_calls_no_workflow_has_a_timeout(self, jobs: Dict[str, Data]) -> None:
        assert [job for job, body in jobs.items() if "uses" not in body and "timeout-minutes" not in body] == []
