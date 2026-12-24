from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.linear.answer.project.exception import (
    SEInvalidLinearProjectsAnswerException,
    SELinearProjectsAnswerInvalidProjects,
)
from hscaffold.model.extension.adapter.pm.linear.answer.project.project import LinearProjectsAnswer
from hscaffold.model.extension.adapter.pm.linear.connection.page.page import LinearPage
from hscaffold.model.extension.adapter.pm.linear.project.project import LinearProject

VALID = {
    "projects": {
        "nodes": [{"id": "p1", "name": "P7", "state": "planned"}],
        "pageInfo": {"hasNextPage": True, "endCursor": "c1"},
    }
}


class TestLinearProjectsAnswer:
    def test_defaults(self) -> None:
        with pytest.raises((SEInvalidLinearProjectsAnswerException, ValidationError)):
            LinearProjectsAnswer.model_validate({})

    def test_full_valid_construction(self) -> None:
        answer = LinearProjectsAnswer.model_validate(VALID)
        assert [node.id for node in answer.projects.nodes] == ["p1"]
        assert answer.projects.nodes[0].name == "P7"
        assert answer.projects.nodes[0].state == "planned"
        assert answer.projects.page_info.has_next_page is True
        assert answer.projects.page_info.end_cursor == "c1"
        page = LinearPage[LinearProject].model_validate(VALID["projects"])
        assert LinearProjectsAnswer(projects=page) == answer
        assert LinearProjectsAnswer(projects=answer.projects) == answer

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SELinearProjectsAnswerInvalidProjects):
            LinearProjectsAnswer.model_validate({"projects": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("projects", "", SELinearProjectsAnswerInvalidProjects),
            ("projects", "text", SELinearProjectsAnswerInvalidProjects),
            ("projects", 3, SELinearProjectsAnswerInvalidProjects),
            ("projects", True, SELinearProjectsAnswerInvalidProjects),
            ("projects", [], SELinearProjectsAnswerInvalidProjects),
            ("projects", None, SELinearProjectsAnswerInvalidProjects),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            LinearProjectsAnswer.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidLinearProjectsAnswerException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidLinearProjectsAnswerException, ValidationError)):
            LinearProjectsAnswer.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        answer = LinearProjectsAnswer.model_validate(VALID)
        assert set(answer.model_dump()) == {"projects"}
        assert LinearProjectsAnswer.model_validate(answer.model_dump()) == answer
        assert LinearProjectsAnswer.model_validate_json(answer.model_dump_json()) == answer

    def test_the_model_is_frozen(self) -> None:
        answer = LinearProjectsAnswer.model_validate(VALID)
        with pytest.raises(ValidationError):
            answer.projects = answer.projects
