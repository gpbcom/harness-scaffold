from __future__ import annotations

from typing import Dict

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.node.project.exception import (
    SEInvalidProjectNodeException,
    SEProjectNodeInvalidField,
    SEProjectNodeInvalidId,
    SEProjectNodeInvalidTitle,
    SEProjectNodeInvalidUrl,
)
from hscaffold.model.extension.adapter.pm.github.node.project.project import ProjectNode
from tests.model.extension.adapter.pm.github.helpers import a_project


class TestProjectNode:
    def test_defaults(self) -> None:
        data = {key: value for key, value in a_project().items() if key != "field"}
        assert ProjectNode.model_validate(data).field is None
        for missing in ("id", "title", "url"):
            partial = {key: value for key, value in a_project().items() if key != missing}
            with pytest.raises(ValidationError):
                ProjectNode.model_validate(partial)

    def test_full_valid_construction(self) -> None:
        data = {
            **a_project(),
            "id": " project-1 ",
            "title": " Roadmap ",
            "url": " https://github.com/orgs/octo-org/projects/1 ",
        }
        project = ProjectNode.model_validate(data)
        assert project.id == "project-1"
        assert project.title == "Roadmap"
        assert project.url == "https://github.com/orgs/octo-org/projects/1"
        assert project.field is not None
        assert project.field.id == "status-field"
        assert [option.name for option in project.field.options] == ["Backlog", "Ready"]

    def test_none_becomes_the_default(self) -> None:
        assert ProjectNode.model_validate({**a_project(), "field": None}).field is None

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("id", SEProjectNodeInvalidId),
            ("title", SEProjectNodeInvalidTitle),
            ("url", SEProjectNodeInvalidUrl),
        ],
    )
    def test_none_for_a_required_field_is_refused(self, field: str, exception: type) -> None:
        with pytest.raises(exception):
            ProjectNode.model_validate({**a_project(), field: None})

    def test_a_status_field_that_is_no_single_select_field_becomes_none(self) -> None:
        assert ProjectNode.model_validate({**a_project(), "field": {}}).field is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "", SEProjectNodeInvalidId),
            ("id", "   ", SEProjectNodeInvalidId),
            ("id", 3, SEProjectNodeInvalidId),
            ("title", "", SEProjectNodeInvalidTitle),
            ("title", "   ", SEProjectNodeInvalidTitle),
            ("title", 3, SEProjectNodeInvalidTitle),
            ("url", "", SEProjectNodeInvalidUrl),
            ("url", "   ", SEProjectNodeInvalidUrl),
            ("url", 3, SEProjectNodeInvalidUrl),
            ("field", "Status", SEProjectNodeInvalidField),
            ("field", [], SEProjectNodeInvalidField),
            ("field", 3, SEProjectNodeInvalidField),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            ProjectNode.model_validate({**a_project(), field: value})
        assert isinstance(raised.value, SEInvalidProjectNodeException)
        assert isinstance(raised.value, SEInvalidModelException)

    @pytest.mark.parametrize(
        "extra",
        [
            {"number": 1},
            {"field": {"id": "status-field", "options": [], "name": "Status"}},
            {"field": {"id": "status-field", "options": [{"id": "option-0", "name": "Backlog", "color": "GRAY"}]}},
        ],
    )
    def test_rejects_unknown_keys(self, extra: Dict[str, JsonValue]) -> None:
        with pytest.raises(ValidationError):
            ProjectNode.model_validate({**a_project(), **extra})

    def test_round_trip(self) -> None:
        project = ProjectNode.model_validate(a_project())
        assert project.model_dump() == a_project()
        assert ProjectNode.model_validate(project.model_dump()) == project
        assert ProjectNode.model_validate_json(project.model_dump_json()) == project
