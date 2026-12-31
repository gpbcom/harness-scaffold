from __future__ import annotations

# Standard library imports
import asyncio
import logging
from typing import Callable, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.git.gitlab.gitlab import GitLabAdapter
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.exception import SEGitHostNotFoundError
from hscaffold.model.extension.adapter.git.issue.issue import GitIssue
from hscaffold.model.extension.adapter.git.pipeline.file.file import PipelineFile
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection
from tests.contract.git.host.gitlab.recorded.server import RecordedGitLab


class TestGitLabAdapterIssues:
    def test_an_issue_is_created_with_its_labels_joined_by_commas(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
        sent: Callable[[RecordedGitLab], List[JsonValue]],
    ) -> None:
        server = serve("issue")

        issue = asyncio.run(adapter(server).create_issue("A bug", "It breaks.", ["bug", "ui"]))

        assert isinstance(issue, GitIssue)
        assert issue.number == 12
        assert issue.address == "http://gitlab.example/hscaffold/demo/-/issues/12"
        assert {"title": "A bug", "description": "It breaks.", "labels": "bug,ui"} in sent(server)

    def test_the_issue_forms_are_markdown_templates(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
    ) -> None:
        server = serve("issue")

        files = adapter(server).issue_form_files()

        assert isinstance(files, list)
        assert files == [
            PipelineFile(path=".gitlab/issue_templates/bug.md", template="issue/bug.md"),
            PipelineFile(path=".gitlab/issue_templates/feature.md", template="issue/feature.md"),
        ]

    def test_the_issue_forms_degradation_is_logged_at_warning(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        server = serve("issue")

        with caplog.at_level(logging.DEBUG):
            adapter(server).issue_form_files()

        warnings = [record for record in caplog.records if record.levelno == logging.WARNING]
        assert any("issue_form_files" in record.getMessage() for record in warnings)

    def test_the_degradations_of_gitlab_are_listed_in_order(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
    ) -> None:
        server = serve("issue")

        listed = adapter(server).degradations()

        assert [item.operation for item in listed] == ["issue_form_files", "read_branch_protection"]
        assert all(isinstance(item, Degradation) and item.reason and item.instead for item in listed)
        assert ".gitlab/issue_templates/" in listed[0].instead
        assert "pipeline_files" not in [item.operation for item in listed]

    def test_the_degraded_operations_are_the_ones_that_may_return_a_degradation(self) -> None:
        assert "pipeline_files" not in GitLabAdapter.DEGRADED_OPERATIONS
        assert GitLabAdapter.DEGRADED_OPERATIONS == (
            "check_access",
            "delete_branch",
            "enable_automerge",
            "issue_form_files",
            "read_branch_protection",
            "set_branch_protection",
        )

    def test_the_active_milestones_are_listed_by_title(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
    ) -> None:
        server = serve("issue")

        assert asyncio.run(adapter(server).milestones()) == ["v1", "v2"]

    def test_a_milestone_is_closed_by_its_title(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
        paths: Callable[[RecordedGitLab], List[str]],
        sent: Callable[[RecordedGitLab], List[JsonValue]],
        project: str,
    ) -> None:
        server = serve("issue")

        done = asyncio.run(adapter(server).close_milestone("v1"))

        assert done is None
        assert f"PUT {project}/milestones/3" in paths(server)
        assert {"state_event": "close"} in sent(server)

    def test_closing_an_unknown_milestone_is_not_found(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
        paths: Callable[[RecordedGitLab], List[str]],
    ) -> None:
        server = serve("issue")

        with pytest.raises(SEGitHostNotFoundError):
            asyncio.run(adapter(server).close_milestone("nope"))

        assert not any(entry.startswith("PUT ") for entry in paths(server))

    def test_a_free_tier_project_is_read_with_a_note_for_each_field_gitlab_lacks(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
    ) -> None:
        server = serve("issue")

        found = asyncio.run(adapter(server).read_branch_protection("develop"))

        assert isinstance(found, BranchProtection)
        assert found.required_approvals == 0
        assert found.signed_commits is False
        assert found.force_push_allowed is False
        assert len(found.notes) >= 2
