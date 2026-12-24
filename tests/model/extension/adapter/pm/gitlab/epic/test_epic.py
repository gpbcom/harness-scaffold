from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.gitlab.epic.epic import GitLabEpic
from hscaffold.model.extension.adapter.pm.gitlab.epic.exception import (
    SEGitLabEpicInvalidDescription,
    SEGitLabEpicInvalidId,
    SEGitLabEpicInvalidIid,
    SEGitLabEpicInvalidTitle,
    SEInvalidGitLabEpicException,
)

VALID = {"id": 30, "iid": 4, "title": "Project boards", "description": "Read the boards."}


class TestGitLabEpic:
    def test_defaults(self) -> None:
        assert GitLabEpic(id=30, iid=4, title="Project boards").description is None
        for missing in ("id", "iid", "title"):
            data = {key: value for key, value in VALID.items() if key != missing}
            with pytest.raises(ValidationError):
                GitLabEpic.model_validate(data)

    def test_full_valid_construction(self) -> None:
        epic = GitLabEpic.model_validate(
            {"id": 30, "iid": 4, "title": " Project boards ", "description": " Read the boards. "}
        )
        assert epic.id == 30
        assert epic.iid == 4
        assert epic.title == "Project boards"
        assert epic.description == "Read the boards."

    def test_none_becomes_the_default(self) -> None:
        assert GitLabEpic.model_validate({**VALID, "description": None}).description is None
        assert GitLabEpic.model_validate({**VALID, "description": "   "}).description is None
        for field, exception in (
            ("id", SEGitLabEpicInvalidId),
            ("iid", SEGitLabEpicInvalidIid),
            ("title", SEGitLabEpicInvalidTitle),
        ):
            with pytest.raises(exception):
                GitLabEpic.model_validate({**VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", 0, SEGitLabEpicInvalidId),
            ("id", -1, SEGitLabEpicInvalidId),
            ("id", True, SEGitLabEpicInvalidId),
            ("id", "30", SEGitLabEpicInvalidId),
            ("iid", 0, SEGitLabEpicInvalidIid),
            ("iid", -1, SEGitLabEpicInvalidIid),
            ("iid", True, SEGitLabEpicInvalidIid),
            ("iid", "4", SEGitLabEpicInvalidIid),
            ("title", "", SEGitLabEpicInvalidTitle),
            ("title", "   ", SEGitLabEpicInvalidTitle),
            ("title", 3, SEGitLabEpicInvalidTitle),
            ("description", 3, SEGitLabEpicInvalidDescription),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            GitLabEpic.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidGitLabEpicException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            GitLabEpic.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        epic = GitLabEpic.model_validate(VALID)
        assert GitLabEpic.model_validate(epic.model_dump()) == epic

    def test_a_gitlab_answer_with_more_keys_is_read_with_extra_ignored(self) -> None:
        answer = {
            **VALID,
            "group_id": 9,
            "state": "opened",
            "color": "#1068bf",
            "created_at": "2026-01-05T09:30:00.000Z",
            "web_url": "https://gitlab.example.com/groups/group/-/epics/4",
        }
        assert GitLabEpic.model_validate(answer, extra="ignore") == GitLabEpic.model_validate(VALID)
