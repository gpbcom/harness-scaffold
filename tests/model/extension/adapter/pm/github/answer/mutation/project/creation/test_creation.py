from __future__ import annotations

from typing import Dict

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.project.creation.creation import CreateProjectAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.project.creation.exception import (
    SECreateProjectAnswerInvalidCreateProjectV2,
    SEInvalidCreateProjectAnswerException,
)
from hscaffold.model.extension.adapter.pm.github.payload.project.project import ProjectPayload
from tests.model.extension.adapter.pm.github.helpers import a_project


class TestCreateProjectAnswer:
    def test_defaults(self) -> None:
        assert CreateProjectAnswer.DOCUMENT == "CreateProject"
        assert issubclass(CreateProjectAnswer, GitHubAnswer)

        with pytest.raises(ValidationError):
            CreateProjectAnswer.model_validate({})

    def test_full_valid_construction(self) -> None:
        answer = CreateProjectAnswer.model_validate({"createProjectV2": {"projectV2": a_project()}})

        payload = answer.create_project_v2
        assert isinstance(payload, ProjectPayload)
        assert payload.project_v2.id == "project-1"
        assert payload.project_v2.field is not None
        assert [option.name for option in payload.project_v2.field.options] == ["Backlog", "Ready"]

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SECreateProjectAnswerInvalidCreateProjectV2):
            CreateProjectAnswer.model_validate({"createProjectV2": None})

    @pytest.mark.parametrize("value", [None, True, 1, "payload", []])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SECreateProjectAnswerInvalidCreateProjectV2) as raised:
            CreateProjectAnswer.model_validate({"createProjectV2": value})

        assert isinstance(raised.value, SEInvalidCreateProjectAnswerException)
        assert isinstance(raised.value, SEInvalidModelException)

    @pytest.mark.parametrize(
        "wire",
        [
            {"createProjectV2": {"projectV2": a_project()}, "extra": 1},
            {"createProjectV2": {"projectV2": a_project(), "extra": 1}},
        ],
    )
    def test_rejects_unknown_keys(self, wire: Dict[str, JsonValue]) -> None:
        with pytest.raises(ValidationError):
            CreateProjectAnswer.model_validate(wire)

    def test_round_trip(self) -> None:
        answer = CreateProjectAnswer.model_validate({"createProjectV2": {"projectV2": a_project()}})

        expected = {"createProjectV2": {"projectV2": a_project()}}
        assert answer.model_dump() == expected
        assert CreateProjectAnswer.model_validate(answer.model_dump()) == answer
        assert CreateProjectAnswer.model_validate_json(answer.model_dump_json()) == answer
