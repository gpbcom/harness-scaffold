from __future__ import annotations

from typing import Dict

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.node.project.owner.exception import (
    SEInvalidProjectOwnerNodeException,
    SEProjectOwnerNodeInvalidProjectsV2,
)
from hscaffold.model.extension.adapter.pm.github.node.project.owner.owner import ProjectOwnerNode
from tests.model.extension.adapter.pm.github.helpers import a_page, a_project


def valid() -> Dict[str, JsonValue]:
    return {"projectsV2": a_page([a_project()])}


class TestProjectOwnerNode:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            ProjectOwnerNode.model_validate({})

    def test_full_valid_construction(self) -> None:
        by_key = ProjectOwnerNode.model_validate(valid())
        by_name = ProjectOwnerNode(projects_v2=by_key.projects_v2)
        assert by_key == by_name
        assert by_key.projects_v2.page_info.has_next_page is False
        assert by_key.projects_v2.page_info.end_cursor == "1"
        assert [project.id for project in by_key.projects_v2.nodes] == ["project-1"]

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEProjectOwnerNodeInvalidProjectsV2):
            ProjectOwnerNode.model_validate({"projectsV2": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("projectsV2", None, SEProjectOwnerNodeInvalidProjectsV2),
            ("projectsV2", "x", SEProjectOwnerNodeInvalidProjectsV2),
            ("projectsV2", 3, SEProjectOwnerNodeInvalidProjectsV2),
            ("projectsV2", True, SEProjectOwnerNodeInvalidProjectsV2),
            ("projectsV2", [], SEProjectOwnerNodeInvalidProjectsV2),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            ProjectOwnerNode.model_validate({**valid(), field: value})
        assert isinstance(raised.value, SEInvalidProjectOwnerNodeException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ProjectOwnerNode.model_validate({**valid(), "colour": "red"})
        with pytest.raises(ValidationError):
            ProjectOwnerNode.model_validate({"projectsV2": {**a_page([a_project()]), "colour": "red"}})
        with pytest.raises(ValidationError):
            ProjectOwnerNode.model_validate({"projectsV2": a_page([{**a_project(), "colour": "red"}])})

    def test_round_trip(self) -> None:
        model = ProjectOwnerNode.model_validate(valid())
        assert model.model_dump() == valid()
        assert ProjectOwnerNode.model_validate(model.model_dump()) == model
        assert ProjectOwnerNode.model_validate_json(model.model_dump_json()) == model
