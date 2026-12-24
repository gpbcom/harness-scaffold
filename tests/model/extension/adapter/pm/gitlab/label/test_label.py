from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.gitlab.label.exception import (
    SEGitLabLabelInvalidId,
    SEGitLabLabelInvalidName,
    SEInvalidGitLabLabelException,
)
from hscaffold.model.extension.adapter.pm.gitlab.label.label import GitLabLabel

VALID = {"id": 5, "name": "harness"}


class TestGitLabLabel:
    def test_defaults(self) -> None:
        for missing in ("id", "name"):
            data = {key: value for key, value in VALID.items() if key != missing}
            with pytest.raises(ValidationError):
                GitLabLabel.model_validate(data)

    def test_full_valid_construction(self) -> None:
        label = GitLabLabel.model_validate({"id": 5, "name": " harness "})
        assert label.id == 5
        assert label.name == "harness"

    def test_none_becomes_the_default(self) -> None:
        for field, exception in (("id", SEGitLabLabelInvalidId), ("name", SEGitLabLabelInvalidName)):
            with pytest.raises(exception):
                GitLabLabel.model_validate({**VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", 0, SEGitLabLabelInvalidId),
            ("id", -1, SEGitLabLabelInvalidId),
            ("id", True, SEGitLabLabelInvalidId),
            ("id", "5", SEGitLabLabelInvalidId),
            ("name", "", SEGitLabLabelInvalidName),
            ("name", "   ", SEGitLabLabelInvalidName),
            ("name", 3, SEGitLabLabelInvalidName),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            GitLabLabel.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidGitLabLabelException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            GitLabLabel.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        label = GitLabLabel.model_validate(VALID)
        assert GitLabLabel.model_validate(label.model_dump()) == label

    def test_a_gitlab_answer_with_more_keys_is_read_with_extra_ignored(self) -> None:
        answer = {
            **VALID,
            "color": "#428bca",
            "text_color": "#ffffff",
            "description": "Harness work",
            "open_issues_count": 2,
            "is_project_label": True,
        }
        assert GitLabLabel.model_validate(answer, extra="ignore") == GitLabLabel.model_validate(VALID)
