from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.query.project.exception import (
    SEInvalidProjectsAnswerException,
    SEProjectsAnswerInvalidRepositoryOwner,
)
from hscaffold.model.extension.adapter.pm.github.answer.query.project.project import ProjectsAnswer
from hscaffold.model.extension.adapter.pm.github.node.project.owner.owner import ProjectOwnerNode
from tests.model.extension.adapter.pm.github.helpers import a_page, a_project

VALID = {"repositoryOwner": {"projectsV2": a_page([a_project()])}}


class TestProjectsAnswer:
    def test_it_is_the_answer_to_the_projects_document(self) -> None:
        assert ProjectsAnswer.DOCUMENT == "Projects"
        assert issubclass(ProjectsAnswer, GitHubAnswer)

    def test_defaults(self) -> None:
        assert ProjectsAnswer().repository_owner is None
        assert ProjectsAnswer.model_validate({}).repository_owner is None

    def test_full_valid_construction(self) -> None:
        by_key = ProjectsAnswer.model_validate(VALID)
        by_name = ProjectsAnswer(repository_owner=ProjectOwnerNode.model_validate(VALID["repositoryOwner"]))
        assert by_key == by_name
        assert by_key.repository_owner is not None
        page = by_key.repository_owner.projects_v2
        assert page.page_info.has_next_page is False
        assert page.page_info.end_cursor == "1"
        assert [project.id for project in page.nodes] == ["project-1"]
        assert page.nodes[0].title == "Roadmap"

    def test_none_becomes_the_default(self) -> None:
        assert ProjectsAnswer.model_validate({"repositoryOwner": None}).repository_owner is None

    def test_an_empty_object_becomes_none(self) -> None:
        assert ProjectsAnswer.model_validate({"repositoryOwner": {}}).repository_owner is None

    @pytest.mark.parametrize("value", [[], "x", 3, True])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEProjectsAnswerInvalidRepositoryOwner) as raised:
            ProjectsAnswer.model_validate({"repositoryOwner": value})
        assert isinstance(raised.value, SEInvalidProjectsAnswerException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ProjectsAnswer.model_validate({**VALID, "colour": "red"})
        with pytest.raises(ValidationError):
            ProjectsAnswer.model_validate({"repositoryOwner": {**VALID["repositoryOwner"], "colour": "red"}})
        with pytest.raises(ValidationError):
            ProjectsAnswer.model_validate(
                {"repositoryOwner": {"projectsV2": a_page([{**a_project(), "colour": "red"}])}}
            )

    def test_round_trip(self) -> None:
        answer = ProjectsAnswer.model_validate(VALID)
        assert answer.model_dump() == VALID
        assert ProjectsAnswer.model_validate(answer.model_dump()) == answer
        assert ProjectsAnswer.model_validate_json(answer.model_dump_json()) == answer
        empty = ProjectsAnswer()
        assert empty.model_dump() == {"repositoryOwner": None}
        assert ProjectsAnswer.model_validate(empty.model_dump()) == empty
