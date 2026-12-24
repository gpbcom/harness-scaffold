from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.gitlab.milestone.exception import (
    SEGitLabMilestoneInvalidId,
    SEGitLabMilestoneInvalidState,
    SEGitLabMilestoneInvalidTitle,
    SEInvalidGitLabMilestoneException,
)
from hscaffold.model.extension.adapter.pm.gitlab.milestone.milestone import GitLabMilestone

VALID = {"id": 12, "title": "Sprint 3", "state": "active"}


class TestGitLabMilestone:
    def test_defaults(self) -> None:
        assert GitLabMilestone(id=12, title="Sprint 3").state is None
        for missing in ("id", "title"):
            data = {key: value for key, value in VALID.items() if key != missing}
            with pytest.raises(ValidationError):
                GitLabMilestone.model_validate(data)

    def test_full_valid_construction(self) -> None:
        milestone = GitLabMilestone.model_validate({"id": 12, "title": " Sprint 3 ", "state": " closed "})
        assert milestone.id == 12
        assert milestone.title == "Sprint 3"
        assert milestone.state == "closed"

    def test_none_becomes_the_default(self) -> None:
        assert GitLabMilestone.model_validate({**VALID, "state": None}).state is None
        for field, exception in (("id", SEGitLabMilestoneInvalidId), ("title", SEGitLabMilestoneInvalidTitle)):
            with pytest.raises(exception):
                GitLabMilestone.model_validate({**VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", 0, SEGitLabMilestoneInvalidId),
            ("id", -1, SEGitLabMilestoneInvalidId),
            ("id", True, SEGitLabMilestoneInvalidId),
            ("id", "12", SEGitLabMilestoneInvalidId),
            ("title", "", SEGitLabMilestoneInvalidTitle),
            ("title", "   ", SEGitLabMilestoneInvalidTitle),
            ("title", 3, SEGitLabMilestoneInvalidTitle),
            ("state", "", SEGitLabMilestoneInvalidState),
            ("state", "   ", SEGitLabMilestoneInvalidState),
            ("state", 3, SEGitLabMilestoneInvalidState),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            GitLabMilestone.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidGitLabMilestoneException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            GitLabMilestone.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        milestone = GitLabMilestone.model_validate(VALID)
        assert GitLabMilestone.model_validate(milestone.model_dump()) == milestone

    def test_a_gitlab_answer_with_more_keys_is_read_with_extra_ignored(self) -> None:
        answer = {
            **VALID,
            "iid": 3,
            "project_id": 42,
            "description": "Third sprint",
            "due_date": "2026-02-13",
            "created_at": "2026-01-05T09:30:00.000Z",
            "web_url": "https://gitlab.example.com/group/project/-/milestones/3",
        }
        assert GitLabMilestone.model_validate(answer, extra="ignore") == GitLabMilestone.model_validate(VALID)
