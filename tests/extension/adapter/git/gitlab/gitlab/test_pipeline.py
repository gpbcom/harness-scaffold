from __future__ import annotations

# Standard library imports
import asyncio
import inspect
from pathlib import Path
from typing import Callable, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.extension.adapter.git.gitlab.gitlab import GitLabAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.extension.adapter.git.enums import CheckState, GitCaller
from hscaffold.model.extension.adapter.git.exception import SEGitHostReservedError
from hscaffold.model.extension.adapter.git.pipeline.file.file import PipelineFile
from hscaffold.model.extension.adapter.git.run.workflow.run import WorkflowRun
from tests.contract.git.host.gitlab.recorded.server import RecordedGitLab


class TestGitLabAdapterPipelines:
    def test_the_checks_of_a_branch_are_the_jobs_of_its_latest_pipeline(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
        paths: Callable[[RecordedGitLab], List[str]],
        project: str,
    ) -> None:
        server = serve("pipeline")

        checks = asyncio.run(adapter(server).check_status("feature-a"))

        assert isinstance(checks, list)
        assert {check.name for check in checks} == {"lint", "test"}
        assert f"GET {project}/pipelines/601/jobs" in paths(server)
        assert f"GET {project}/pipelines/600/jobs" not in paths(server)

    def test_a_retried_job_gives_its_latest_run(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
    ) -> None:
        server = serve("pipeline")

        checks = asyncio.run(adapter(server).check_status("feature-a"))

        assert isinstance(checks, list)
        assert [check.name for check in checks].count("test") == 1
        assert {check.name: check.state for check in checks}["test"] == CheckState.SUCCESS

    def test_the_checks_of_a_sha_are_the_jobs_of_its_latest_pipeline(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
    ) -> None:
        server = serve("pipeline")

        checks = asyncio.run(adapter(server).check_status("c" * 40))

        assert isinstance(checks, list)
        assert [(check.name, check.state) for check in checks] == [("build", CheckState.FAILURE)]

    def test_the_checks_of_a_merge_request_number_are_the_jobs_of_its_latest_pipeline(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
        paths: Callable[[RecordedGitLab], List[str]],
        project: str,
    ) -> None:
        server = serve("pipeline")

        checks = asyncio.run(adapter(server).check_status("7"))

        assert isinstance(checks, list)
        assert [(check.name, check.state) for check in checks] == [("deploy", CheckState.PENDING)]
        assert paths(server)[0] == f"GET {project}/merge_requests/7/pipelines"

    def test_a_branch_without_a_pipeline_has_no_checks(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
    ) -> None:
        server = serve("pipeline")

        assert asyncio.run(adapter(server).check_status("feature-empty")) == []

    def test_a_person_starts_a_pipeline_with_its_inputs_as_sorted_variables(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
        sent: Callable[[RecordedGitLab], List[JsonValue]],
    ) -> None:
        server = serve("pipeline")

        run = asyncio.run(
            adapter(server, GitCaller.PERSON).start_workflow("release", "main", {"zeta": "2", "alpha": "1"})
        )

        assert isinstance(run, WorkflowRun)
        assert (run.id, run.workflow) == ("700", "release")
        assert {
            "ref": "main",
            "variables": [{"key": "alpha", "value": "1"}, {"key": "zeta", "value": "2"}],
        } in sent(server)

    def test_a_run_is_followed_to_its_state(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
        paths: Callable[[RecordedGitLab], List[str]],
        project: str,
    ) -> None:
        server = serve("pipeline")

        followed = asyncio.run(adapter(server, GitCaller.PERSON).follow_run(WorkflowRun(id="701", workflow="release")))

        assert isinstance(followed, WorkflowRun)
        assert (followed.id, followed.workflow, followed.state) == ("701", "release", CheckState.SUCCESS)
        assert paths(server) == [f"GET {project}/pipelines/701"]

    def test_the_pipeline_files_are_the_one_ci_file_of_gitlab(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
        harness_config: HarnessConfig,
    ) -> None:
        server = serve("pipeline")

        done = adapter(server).pipeline_files(harness_config)

        assert done == [PipelineFile(path=".gitlab-ci.yml", template="pipeline/ci.yml")]
        assert isinstance(done, list)
        assert done[0].kind == ManagedFileKind.CI
        assert GitLabAdapter.PIPELINE_PATH == ".gitlab-ci.yml"
        assert GitLabAdapter.PIPELINE_TEMPLATE == "pipeline/ci.yml"
        assert server.received == []

    def test_the_template_of_the_pipeline_exists_in_the_templates_of_the_adapter(self) -> None:
        folder = AppConfigFile().templates_of(Path(inspect.getfile(GitLabAdapter)))

        assert (folder / GitLabAdapter.PIPELINE_TEMPLATE).is_file()

    def test_a_pipeline_started_by_an_agent_is_refused_before_any_request(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
    ) -> None:
        server = serve("pipeline")

        with pytest.raises(SEGitHostReservedError):
            asyncio.run(adapter(server).start_workflow("release", "main", {}))

        assert server.received == []
