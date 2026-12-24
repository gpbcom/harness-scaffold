from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.gitlab.epic.epic import GitLabEpic
from hscaffold.model.extension.adapter.pm.gitlab.epic.exception import SEGitLabEpicInvalidTitle
from hscaffold.model.extension.adapter.pm.gitlab.issue.exception import (
    SEGitLabIssueInvalidAssignees,
    SEGitLabIssueInvalidDescription,
    SEGitLabIssueInvalidEpic,
    SEGitLabIssueInvalidId,
    SEGitLabIssueInvalidIid,
    SEGitLabIssueInvalidLabels,
    SEGitLabIssueInvalidMilestone,
    SEGitLabIssueInvalidProjectId,
    SEGitLabIssueInvalidState,
    SEGitLabIssueInvalidTitle,
    SEGitLabIssueInvalidWebUrl,
    SEInvalidGitLabIssueException,
)
from hscaffold.model.extension.adapter.pm.gitlab.issue.issue import GitLabIssue
from hscaffold.model.extension.adapter.pm.gitlab.milestone.exception import SEGitLabMilestoneInvalidTitle
from hscaffold.model.extension.adapter.pm.gitlab.milestone.milestone import GitLabMilestone
from hscaffold.model.extension.adapter.pm.gitlab.user.exception import SEGitLabUserInvalidUsername
from hscaffold.model.extension.adapter.pm.gitlab.user.user import GitLabUser

REQUIRED: Dict[str, JsonValue] = {
    "id": 101,
    "iid": 7,
    "project_id": 3,
    "title": "Fix the login",
    "state": "opened",
    "web_url": "https://gitlab.example.com/group/project/-/issues/7",
}
VALID: Dict[str, JsonValue] = {
    **REQUIRED,
    "description": "The login fails.",
    "labels": ["bug", "todo"],
    "milestone": {"id": 5, "title": "M1", "state": "active"},
    "epic": {"id": 9, "iid": 2, "title": "Accounts"},
    "assignees": [{"id": 1, "username": "octocat", "name": "The Cat", "state": "active"}],
}


class TestGitLabIssue:
    def test_defaults(self) -> None:
        issue = GitLabIssue.model_validate(REQUIRED)
        assert issue.description is None
        assert issue.labels == []
        assert issue.milestone is None
        assert issue.epic is None
        assert issue.assignees == []
        for missing in REQUIRED:
            data = {key: value for key, value in REQUIRED.items() if key != missing}
            with pytest.raises(ValidationError):
                GitLabIssue.model_validate(data)

    def test_full_valid_construction(self) -> None:
        issue = GitLabIssue.model_validate(
            {
                **VALID,
                "title": " Fix the login ",
                "state": " opened ",
                "web_url": " https://gitlab.example.com/i/7 ",
                "description": " The login fails. ",
                "labels": [" bug ", "todo"],
            }
        )
        assert (issue.id, issue.iid, issue.project_id) == (101, 7, 3)
        assert issue.title == "Fix the login"
        assert issue.state == "opened"
        assert issue.web_url == "https://gitlab.example.com/i/7"
        assert issue.description == "The login fails."
        assert issue.labels == ["bug", "todo"]
        assert issue.milestone == GitLabMilestone(id=5, title="M1", state="active")
        assert issue.epic == GitLabEpic(id=9, iid=2, title="Accounts")
        assert issue.assignees == [GitLabUser(id=1, username="octocat", name="The Cat", state="active")]

    def test_nested_models_are_accepted_as_instances(self) -> None:
        milestone = GitLabMilestone(id=5, title="M1")
        epic = GitLabEpic(id=9, iid=2, title="Accounts")
        user = GitLabUser(id=1, username="octocat")
        issue = GitLabIssue.model_validate({**REQUIRED, "milestone": milestone, "epic": epic, "assignees": [user]})
        assert issue.milestone == milestone
        assert issue.epic == epic
        assert issue.assignees == [user]

    def test_none_becomes_the_default(self) -> None:
        issue = GitLabIssue.model_validate(
            {**REQUIRED, "description": None, "labels": None, "milestone": None, "epic": None, "assignees": None}
        )
        assert issue == GitLabIssue.model_validate(REQUIRED)

    @pytest.mark.parametrize("description", ["", "   "])
    def test_a_blank_description_becomes_none(self, description: str) -> None:
        assert GitLabIssue.model_validate({**REQUIRED, "description": description}).description is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", 0, SEGitLabIssueInvalidId),
            ("id", True, SEGitLabIssueInvalidId),
            ("id", "x", SEGitLabIssueInvalidId),
            ("id", None, SEGitLabIssueInvalidId),
            ("iid", 0, SEGitLabIssueInvalidIid),
            ("iid", True, SEGitLabIssueInvalidIid),
            ("iid", "x", SEGitLabIssueInvalidIid),
            ("project_id", 0, SEGitLabIssueInvalidProjectId),
            ("project_id", True, SEGitLabIssueInvalidProjectId),
            ("project_id", "x", SEGitLabIssueInvalidProjectId),
            ("title", "   ", SEGitLabIssueInvalidTitle),
            ("title", 3, SEGitLabIssueInvalidTitle),
            ("title", None, SEGitLabIssueInvalidTitle),
            ("description", 3, SEGitLabIssueInvalidDescription),
            ("state", "", SEGitLabIssueInvalidState),
            ("state", 3, SEGitLabIssueInvalidState),
            ("web_url", "   ", SEGitLabIssueInvalidWebUrl),
            ("web_url", 3, SEGitLabIssueInvalidWebUrl),
            ("labels", "bug", SEGitLabIssueInvalidLabels),
            ("labels", ["  "], SEGitLabIssueInvalidLabels),
            ("labels", [3], SEGitLabIssueInvalidLabels),
            ("milestone", "M1", SEGitLabIssueInvalidMilestone),
            ("milestone", 3, SEGitLabIssueInvalidMilestone),
            ("epic", "Accounts", SEGitLabIssueInvalidEpic),
            ("epic", 3, SEGitLabIssueInvalidEpic),
            ("assignees", "octocat", SEGitLabIssueInvalidAssignees),
            ("assignees", 3, SEGitLabIssueInvalidAssignees),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            GitLabIssue.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidGitLabIssueException)
        assert isinstance(raised.value, SEInvalidModelException)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("milestone", {"id": 5, "title": "  "}, SEGitLabMilestoneInvalidTitle),
            ("epic", {"id": 9, "iid": 2, "title": "  "}, SEGitLabEpicInvalidTitle),
            ("assignees", [{"id": 1, "username": "  "}], SEGitLabUserInvalidUsername),
        ],
    )
    def test_a_bad_nested_value_raises_the_nested_exception(
        self, field: str, value: JsonValue, exception: type
    ) -> None:
        with pytest.raises(exception):
            GitLabIssue.model_validate({**VALID, field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            GitLabIssue.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        issue = GitLabIssue.model_validate(VALID)
        assert GitLabIssue.model_validate(issue.model_dump()) == issue

    def test_a_gitlab_answer_with_more_keys_is_read_with_extra_ignored(self) -> None:
        answer: Dict[str, JsonValue] = {
            **VALID,
            "created_at": "2026-01-02T03:04:05.000Z",
            "confidential": False,
            "author": {"id": 2, "username": "hubot"},
            "milestone": {"id": 5, "title": "M1", "state": "active", "due_date": "2026-02-01"},
            "epic": {"id": 9, "iid": 2, "title": "Accounts", "url": "/groups/g/-/epics/2"},
            "assignees": [{"id": 1, "username": "octocat", "avatar_url": "https://example.com/a.png"}],
        }
        issue = GitLabIssue.model_validate(answer, extra="ignore")
        assert issue.milestone == GitLabMilestone(id=5, title="M1", state="active")
        assert issue.epic == GitLabEpic(id=9, iid=2, title="Accounts")
        assert issue.assignees == [GitLabUser(id=1, username="octocat")]
