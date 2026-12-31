from __future__ import annotations

# Standard library imports
import asyncio
import inspect
from pathlib import Path
from typing import Callable, ClassVar, Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.extension.adapter.git.github.github import GitHubAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.extension.adapter.git.approval.approval import Approval
from hscaffold.model.extension.adapter.git.enums import CheckState, GitCaller
from hscaffold.model.extension.adapter.git.exception import SEGitHostNotFoundError
from hscaffold.model.extension.adapter.git.issue.issue import GitIssue
from hscaffold.model.extension.adapter.git.pipeline.file.file import PipelineFile
from hscaffold.model.extension.adapter.git.run.workflow.run import WorkflowRun
from tests.contract.git.host.github.replay.server import GitHubReplay


class TestGitHubTracking:
    REPO: ClassVar[str] = "/repos/octo/demo"

    def _review(self, login: str, state: str, when: str) -> Dict[str, JsonValue]:
        return {"user": {"login": login, "type": "User"}, "state": state, "submitted_at": when}

    def test_approvals_keep_the_latest_review_of_each_account(
        self,
        replay: Callable[[List[Dict[str, JsonValue]]], GitHubReplay],
        exchange: Callable[..., Dict[str, JsonValue]],
        adapter: Callable[..., GitHubAdapter],
    ) -> None:
        reviews: List[JsonValue] = [
            self._review("alice", "APPROVED", "2026-01-01T10:00:00Z"),
            self._review("bob", "APPROVED", "2026-01-01T11:00:00Z"),
            self._review("eve", "CHANGES_REQUESTED", "2026-01-01T12:00:00Z"),
            self._review("alice", "CHANGES_REQUESTED", "2026-01-02T10:00:00Z"),
            self._review("eve", "APPROVED", "2026-01-02T11:00:00Z"),
            self._review("carol", "COMMENTED", "2026-01-02T12:00:00Z"),
        ]
        server = replay([exchange("GET", f"{self.REPO}/pulls/7/reviews", body=reviews)])

        found = asyncio.run(adapter(server.site).approvals(7))

        assert isinstance(found, list)
        assert all(isinstance(approval, Approval) for approval in found)
        assert sorted(approval.account.login for approval in found) == ["bob", "eve"]

    def test_milestones_are_the_titles_of_the_open_ones(
        self,
        replay: Callable[[List[Dict[str, JsonValue]]], GitHubReplay],
        exchange: Callable[..., Dict[str, JsonValue]],
        adapter: Callable[..., GitHubAdapter],
    ) -> None:
        body: List[JsonValue] = [{"number": 3, "title": "v1"}, {"number": 4, "title": "v2"}]
        server = replay([exchange("GET", f"{self.REPO}/milestones", body=body)])

        found = asyncio.run(adapter(server.site).milestones())

        assert found == ["v1", "v2"]
        query = server.requests[0]["query"]
        assert isinstance(query, dict)
        assert query["state"] == "open"

    def test_close_milestone_patches_the_open_milestone_of_that_title(
        self,
        replay: Callable[[List[Dict[str, JsonValue]]], GitHubReplay],
        exchange: Callable[..., Dict[str, JsonValue]],
        adapter: Callable[..., GitHubAdapter],
        calls: Callable[[GitHubReplay], List[str]],
    ) -> None:
        body: List[JsonValue] = [{"number": 3, "title": "v1"}, {"number": 4, "title": "v2"}]
        server = replay(
            [
                exchange("GET", f"{self.REPO}/milestones", body=body),
                exchange("PATCH", f"{self.REPO}/milestones/4", body={"number": 4, "state": "closed"}),
            ]
        )

        done = asyncio.run(adapter(server.site).close_milestone("v2"))

        assert done is None
        assert calls(server)[-1] == f"PATCH {self.REPO}/milestones/4"
        assert server.requests[-1]["body"] == {"state": "closed"}

    def test_closing_a_missing_milestone_is_not_found_and_patches_nothing(
        self,
        replay: Callable[[List[Dict[str, JsonValue]]], GitHubReplay],
        exchange: Callable[..., Dict[str, JsonValue]],
        adapter: Callable[..., GitHubAdapter],
        calls: Callable[[GitHubReplay], List[str]],
    ) -> None:
        server = replay([exchange("GET", f"{self.REPO}/milestones", body=[{"number": 3, "title": "v1"}])])

        with pytest.raises(SEGitHostNotFoundError) as caught:
            asyncio.run(adapter(server.site).close_milestone("v9"))

        assert caught.value.adapter_id == "github"
        assert all(not call.startswith("PATCH") for call in calls(server))

    def test_create_issue_posts_the_title_the_body_and_the_labels(
        self,
        replay: Callable[[List[Dict[str, JsonValue]]], GitHubReplay],
        exchange: Callable[..., Dict[str, JsonValue]],
        adapter: Callable[..., GitHubAdapter],
    ) -> None:
        reply: Dict[str, JsonValue] = {"number": 12, "html_url": "http://example.test/octo/demo/issues/12"}
        server = replay([exchange("POST", f"{self.REPO}/issues", status=201, body=reply)])

        created = asyncio.run(adapter(server.site).create_issue("A bug", "It breaks.", ["bug"]))

        assert isinstance(created, GitIssue)
        assert created.number == 12
        assert created.address == "http://example.test/octo/demo/issues/12"
        assert server.requests[0]["body"] == {"title": "A bug", "body": "It breaks.", "labels": ["bug"]}

    def test_issue_forms_are_the_two_templates_with_no_request(
        self,
        replay: Callable[[List[Dict[str, JsonValue]]], GitHubReplay],
        adapter: Callable[..., GitHubAdapter],
    ) -> None:
        server = replay([])

        files = adapter(server.site).issue_form_files()

        assert isinstance(files, list)
        assert files == [
            PipelineFile(path=".github/ISSUE_TEMPLATE/bug-report.yml", template="form/bug-report.yml"),
            PipelineFile(path=".github/ISSUE_TEMPLATE/feature-request.yml", template="form/feature-request.yml"),
        ]
        templates = AppConfigFile().templates("adapter", "git", "github")
        assert all((templates / file.template).is_file() for file in files)
        assert server.requests == []

    def test_the_pipeline_is_the_one_ci_file_with_no_request(
        self,
        replay: Callable[[List[Dict[str, JsonValue]]], GitHubReplay],
        adapter: Callable[..., GitHubAdapter],
        harness_config: HarnessConfig,
    ) -> None:
        server = replay([])

        found = adapter(server.site).pipeline_files(harness_config)

        assert isinstance(found, list)
        assert found == [PipelineFile(path=".github/workflows/ci.yml", template="pipeline/ci.yml")]
        assert found[0].kind == ManagedFileKind.CI
        assert GitHubAdapter.PIPELINE_PATH == ".github/workflows/ci.yml"
        assert GitHubAdapter.PIPELINE_TEMPLATE == "pipeline/ci.yml"
        templates = AppConfigFile().templates_of(Path(inspect.getfile(GitHubAdapter)))
        assert (templates / found[0].template).is_file()
        assert server.requests == []

    def test_a_person_starts_a_workflow_and_gets_its_run(
        self,
        replay: Callable[[List[Dict[str, JsonValue]]], GitHubReplay],
        exchange: Callable[..., Dict[str, JsonValue]],
        adapter: Callable[..., GitHubAdapter],
        calls: Callable[[GitHubReplay], List[str]],
    ) -> None:
        runs: Dict[str, JsonValue] = {
            "workflow_runs": [
                {"id": 99, "status": "in_progress", "conclusion": None, "html_url": "http://example.test/runs/99"}
            ]
        }
        server = replay(
            [
                exchange("POST", f"{self.REPO}/actions/workflows/ci.yml/dispatches", status=204),
                exchange("GET", f"{self.REPO}/actions/workflows/ci.yml/runs", body=runs),
            ]
        )

        run = asyncio.run(adapter(server.site, GitCaller.PERSON).start_workflow("ci.yml", "fix-typo", {"mode": "full"}))

        assert isinstance(run, WorkflowRun)
        assert run.id == "99"
        assert run.workflow == "ci.yml"
        assert run.state == CheckState.PENDING
        assert run.address == "http://example.test/runs/99"
        assert calls(server) == [
            f"POST {self.REPO}/actions/workflows/ci.yml/dispatches",
            f"GET {self.REPO}/actions/workflows/ci.yml/runs",
        ]
        assert server.requests[0]["body"] == {"ref": "fix-typo", "inputs": {"mode": "full"}}
        assert server.requests[1]["query"] == {"branch": "fix-typo", "event": "workflow_dispatch", "per_page": "1"}

    def test_starting_an_unknown_workflow_is_not_found(
        self,
        replay: Callable[[List[Dict[str, JsonValue]]], GitHubReplay],
        exchange: Callable[..., Dict[str, JsonValue]],
        adapter: Callable[..., GitHubAdapter],
    ) -> None:
        server = replay(
            [
                exchange(
                    "POST",
                    f"{self.REPO}/actions/workflows/none.yml/dispatches",
                    status=404,
                    body={"message": "Not Found"},
                )
            ]
        )

        with pytest.raises(SEGitHostNotFoundError):
            asyncio.run(adapter(server.site, GitCaller.PERSON).start_workflow("none.yml", "fix-typo", {}))

    def test_follow_run_reads_the_state_of_the_run(
        self,
        replay: Callable[[List[Dict[str, JsonValue]]], GitHubReplay],
        exchange: Callable[..., Dict[str, JsonValue]],
        adapter: Callable[..., GitHubAdapter],
    ) -> None:
        body: Dict[str, JsonValue] = {
            "id": 99,
            "status": "completed",
            "conclusion": "success",
            "html_url": "http://example.test/runs/99",
        }
        server = replay([exchange("GET", f"{self.REPO}/actions/runs/99", body=body)])

        run = asyncio.run(adapter(server.site).follow_run(WorkflowRun(id="99", workflow="ci.yml")))

        assert isinstance(run, WorkflowRun)
        assert run.id == "99"
        assert run.state == CheckState.SUCCESS

    def test_following_an_unknown_run_is_not_found(
        self,
        replay: Callable[[List[Dict[str, JsonValue]]], GitHubReplay],
        exchange: Callable[..., Dict[str, JsonValue]],
        adapter: Callable[..., GitHubAdapter],
    ) -> None:
        server = replay([exchange("GET", f"{self.REPO}/actions/runs/404", status=404, body={"message": "Not Found"})])

        with pytest.raises(SEGitHostNotFoundError):
            asyncio.run(adapter(server.site).follow_run(WorkflowRun(id="404", workflow="ci.yml")))

    def test_a_person_creates_a_release_with_the_tag_and_the_notes(
        self,
        replay: Callable[[List[Dict[str, JsonValue]]], GitHubReplay],
        exchange: Callable[..., Dict[str, JsonValue]],
        adapter: Callable[..., GitHubAdapter],
        calls: Callable[[GitHubReplay], List[str]],
    ) -> None:
        server = replay(
            [
                exchange("GET", f"{self.REPO}/releases/tags/v1.0.0", status=404, body={"message": "Not Found"}),
                exchange("POST", f"{self.REPO}/releases", status=201, body={"id": 1, "tag_name": "v1.0.0"}),
            ]
        )

        done = asyncio.run(adapter(server.site, GitCaller.PERSON).create_release("v1.0.0", "First release."))

        assert done is None
        assert calls(server) == [f"GET {self.REPO}/releases/tags/v1.0.0", f"POST {self.REPO}/releases"]
        assert server.requests[1]["body"] == {"tag_name": "v1.0.0", "name": "v1.0.0", "body": "First release."}
